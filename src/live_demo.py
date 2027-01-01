"""
live_demo.py  --  live decolorization demo for PC, laptop and Raspberry Pi 5
============================================================================
One colour source in (webcam, Pi camera or a video file), several conversions side by side, and a
log with the time of every frame, so that every frame rate can be checked.

    python src/live_demo.py --cam usb:0 --record                       # webcam
    python src/live_demo.py --cam usb:0 --record --rival cv2decolor    # with cv2decolor beside ours (slow)
    python src/live_demo.py --cam csi:0 --record                       # Raspberry Pi camera module
    python src/live_demo.py --cam file:clip.mp4 --headless --record    # a video file, without a window
    python src/live_demo.py --cam file:clip.mp4 --file-mode realtime --record
    python src/live_demo.py --weights models/lite_np.npz               # the variant without the chroma cue

Controls
  1  BT.709 (fixed standard)     2  Ours (per-image weights)    3  both, side by side
  4  all weightings live, the selected one highlighted
  p  save a snapshot: the input, each conversion, and the whole view
  f  full screen on/off          q  quit (closing the window also quits)

How it works
  * Method: models/final_np.npz through the fast path (fastpath.py: same picks and greys, see
    equivalence.py). --reference-path uses the plain arithmetic; so does --smooth, which needs every
    score. --smooth-margin is in energy units (default 0.05; results/D19S).
  * Each camera frame is processed once. The summary reports what the source delivered, what was
    processed, what was dropped while busy, and median / p95 milliseconds per method.
  * Same view on every device: camera frames are cut to the middle 4:3 part and scaled to the
    requested size. --camera-shape native keeps what the camera delivers. Video files are not changed.
  * Video: constant rate and real time. Tick k of the recording shows what was on the screen at
    t0 + k/fps, placed at the moment of capture, so its length equals the real duration.
  * Video files: --file-mode every (default) takes every frame once, in order, so every device gets
    the same input. --file-mode realtime plays the file like a camera and drops frames that the
    device cannot keep up with. --loop repeats it.
  * Window: text stands in a black bar above each picture. --layout auto fills the screen, row and
    grid fix the arrangement, --view WxH changes the size.
  * One compute thread; below-normal priority on a PC or laptop, normal on a Raspberry Pi (device.py).
  * Writes results/live/<device>_<time>_*.mp4 and *_fps_log.csv.
"""
import argparse, csv, os, threading, time

import device                                   # stdlib + psutil only: runs before numpy/cv2
_INFO = device.detect()
_PLAN = device.plan(_INFO, mode="realtime")
_PRIORITY = device.apply(_PLAN)                 # 1 compute thread; priority by device type

import cv2
import numpy as np

import paths
import pipeline


# --------------------------------------------------------------- frame sources
class _Source:
    """Latest-frame slot shared by a capture thread and the main loop.

    Every new frame gets a sequence number, so the main loop waits for a NEW frame instead
    of re-processing the last one, and can count the frames it had to skip.
    """
    kind = "camera"

    def _init_slot(self):
        self._cv = threading.Condition()
        self.frame, self.seq = None, 0
        self.t_first = self.t_last = None
        self.t_taken = None           # capture time of the frame read_new() last handed out
        self.ended = False

    def _publish(self, f):
        now = time.perf_counter()
        with self._cv:
            self.frame, self.seq = f, self.seq + 1
            if self.t_first is None:
                self.t_first = now
            self.t_last = now
            self._cv.notify_all()

    def _end(self):
        with self._cv:
            self.ended = True
            self._cv.notify_all()

    def read(self):
        """The latest frame (for calibration and set-up), without consuming it."""
        return self.frame

    def begin(self):
        """Called right before the main loop; only a real-time clip starts playing here."""

    def read_new(self, last_seq, timeout=2.0):
        """(frame, seq) of the newest frame after `last_seq`; (None, seq) on time-out or end."""
        with self._cv:
            self._cv.wait_for(lambda: self.seq > last_seq or self.ended, timeout)
            if self.seq > last_seq:
                self.t_taken = self.t_last
                return self.frame, self.seq
            return None, self.seq

    def delivered_fps(self):
        """New frames per second the source actually delivered so far."""
        if self.seq < 2 or self.t_last is None or self.t_last <= self.t_first:
            return None
        return (self.seq - 1) / (self.t_last - self.t_first)


def _keep_aspect(f, width):
    if f.shape[1] == width:
        return f
    h = max(8, int(round(width * f.shape[0] / f.shape[1])))
    return cv2.resize(f, (width, h), interpolation=cv2.INTER_AREA)


def to_shape(f, res):
    """The middle part of a camera frame in the shape of res, scaled to res (res None: unchanged)."""
    if res is None or (f.shape[1], f.shape[0]) == tuple(res):
        return f
    h, w = f.shape[:2]
    cw, ch = min(w, int(round(h * res[0] / res[1]))), min(h, int(round(w * res[1] / res[0])))
    x, y = (w - cw) // 2, (h - ch) // 2
    return cv2.resize(f[y:y + ch, x:x + cw], tuple(res), interpolation=cv2.INTER_AREA if cw >= res[0] else cv2.INTER_LINEAR)


class USBCameraThread(threading.Thread, _Source):
    """Grab frames in the background so a slow model never stalls capture.

    Backend order matters on Windows: the default MSMF path often opens a UVC webcam
    (the Brio included) and then returns nothing, or takes several seconds per frame.
    DirectShow is the reliable one there. On Linux the default V4L2 path is correct, so
    this only reorders when it has to.
    """
    def __init__(self, index=0, resolution=(640, 480), backend=None, shape=None):
        super().__init__(daemon=True)
        self.shape = shape
        if backend is not None:
            order = [backend]
        elif os.name == "nt":
            order = [getattr(cv2, "CAP_DSHOW", None), getattr(cv2, "CAP_MSMF", None), None]
        else:
            order = [None]

        self.cap, self.backend = None, None
        for b in order:
            cap = cv2.VideoCapture(index) if b is None else cv2.VideoCapture(index, b)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, resolution[0])
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, resolution[1])
            ok, f0 = cap.read()
            if ok:
                self.delivers = (f0.shape[1], f0.shape[0])
                self.cap, self.backend = cap, b
                break
            cap.release()
        if self.cap is None:
            avail = []
            for i in range(6):
                for b in order:
                    c = cv2.VideoCapture(i) if b is None else cv2.VideoCapture(i, b)
                    if c.read()[0]:
                        avail.append(f"usb:{i}")
                    c.release()
                    if avail and avail[-1] == f"usb:{i}":
                        break
            raise SystemExit(
                f"could not open camera index {index}.\n"
                + (f"These indices DO work: {', '.join(avail)} — pass one with --cam\n"
                   if avail else "No camera index 0-5 returned a frame. Close anything "
                                 "else using the webcam (Teams, Zoom, the Camera app) "
                                 "and try again.\n"))
        self._init_slot()
        self.running = True
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.nominal_fps = fps if fps and 5 <= fps <= 120 else None


    def run(self):
        while self.running:
            ok, f = self.cap.read()
            if ok:
                self._publish(to_shape(f, self.shape))
            else:
                time.sleep(0.005)

    def stop(self):
        self.running = False
        time.sleep(0.1)
        self.cap.release()


class CSICameraThread(threading.Thread, _Source):
    """Picamera2 path, for the Camera Module v2 on a CSI port."""
    def __init__(self, camera_num=0, resolution=(640, 480), shape=None):
        super().__init__(daemon=True)
        self.shape, self.delivers = shape, resolution
        from picamera2 import Picamera2
        self.picam = Picamera2(camera_num)
        cfg = self.picam.create_preview_configuration(
            main={"size": resolution, "format": "RGB888"})
        self.picam.configure(cfg)
        self.picam.start()
        time.sleep(1.0)
        self._init_slot()
        self.running = True
        self.nominal_fps = None


    def run(self):
        while self.running:
            self._publish(to_shape(self.picam.capture_array(), self.shape))

    def stop(self):
        self.running = False
        time.sleep(0.1)
        self.picam.stop()


class FileSourceThread(threading.Thread, _Source):
    """--file-mode realtime: the clip played at its own frame rate, as if it were a camera.

    Frames the device cannot keep up with are dropped, exactly as with a real camera.
    """
    kind = "file-realtime"

    def __init__(self, path, width=640, loop=False):
        super().__init__(daemon=True)
        self._init_slot()
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            raise SystemExit(f"could not open video file {path}")
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.nominal_fps = fps if fps and fps > 0 else 30.0
        self.n_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        self.width, self.loop, self.running = width, loop, True
        ok, f = self.cap.read()                    # first frame for calibration; the clip
        if not ok:                                 # itself starts at begin(), from frame 0
            raise SystemExit(f"no frames in {path}")
        self.frame = _keep_aspect(f, width)

    def begin(self):
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        self.start()

    def run(self):
        period = 1.0 / self.nominal_fps
        nxt = time.perf_counter()
        while self.running:
            ok, f = self.cap.read()
            if not ok:
                if self.loop:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    continue
                self._end()
                break
            self._publish(_keep_aspect(f, self.width))
            nxt += period
            time.sleep(max(0.0, nxt - time.perf_counter()))

    def stop(self):
        self.running = False
        if self.is_alive():
            self.join(timeout=1.0)
        self.cap.release()


class FileReader(_Source):
    """--file-mode every (default): every frame of the clip, once, in order, no pacing.

    Same input on every device, so per-frame latencies and output videos are directly
    comparable across the PC, the laptop and the Pi.
    """
    kind = "file-every"

    def __init__(self, path, width=640, loop=False):
        self._init_slot()
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            raise SystemExit(f"could not open video file {path}")
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.nominal_fps = fps if fps and fps > 0 else 30.0
        self.n_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        self.width, self.loop = width, loop
        ok, f = self.cap.read()
        if not ok:
            raise SystemExit(f"no frames in {path}")
        self.frame = _keep_aspect(f, width)        # first frame: for calibration
        self._first_pending = True

    def read_new(self, last_seq, timeout=None):
        if self._first_pending:
            self._first_pending = False
            f = self.frame
        else:
            ok, f = self.cap.read()
            if not ok and self.loop:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ok, f = self.cap.read()
            if not ok:
                self.ended = True
                return None, self.seq
            f = _keep_aspect(f, self.width)
        self._publish(f)
        self.t_taken = self.t_last
        return f, self.seq

    def start(self):
        pass

    def stop(self):
        self.cap.release()


def open_camera(spec, width, backend=None, file_mode="every", loop=False, native=False):
    kind, _, num = spec.partition(":")
    if kind == "file":
        if file_mode == "every":
            return FileReader(num, width, loop)
        return FileSourceThread(num, width, loop)     # starts at cam.begin()
    else:
        num = int(num or 0)
        res = (width, int(width * 3 / 4))
        shape = None if native else res
        cam = (CSICameraThread(num, res, shape) if kind == "csi" else USBCameraThread(num, res, backend, shape))
        if cam.delivers != res:
            print(f"camera delivers {cam.delivers[0]}x{cam.delivers[1]}, not {res[0]}x{res[1]}: "
                  + ("used as it is (--camera-shape native)" if native else "the middle 4:3 part is used, as on the other devices"))
    cam.start()
    for _ in range(50):                      # wait for the first frame
        if cam.read() is not None:
            return cam
        time.sleep(0.1)
    raise SystemExit(f"no frames from {spec} -- run pi_camera_test.py to find the right port")


# --------------------------------------------------------------- display helper
def gui_available():
    """Does this OpenCV build have a GUI?

    `opencv-python-headless` has no highgui, so cv2.imshow raises. It is easy to end up
    with it without asking: pyiqa (used for the NIQE/BRISQUE runs) depends on it, and
    since both packages install the same `cv2` module, whichever landed last wins.
    Probing once at startup beats crashing several hundred frames in.
    """
    try:
        cv2.namedWindow("__probe__", cv2.WINDOW_AUTOSIZE)
        cv2.destroyWindow("__probe__")
        return True
    except Exception:
        return False


def w4(wsel):
    """The 4 cue weights to display (R, G, B, CHROMA).

    The RGB+chroma codebook stores 5-vectors [R, G, B, MSR, CHROMA] with the MSR column
    always 0 (MSR is an ablation-only cue, not part of the 4-cue model). Show the four
    non-MSR weights so the overlay matches a Delta^3 weighting; if a true
    4-column codebook is ever used, show it as-is.
    """
    wsel = np.asarray(wsel).ravel()
    if wsel.size == 5:
        wsel = wsel[[0, 1, 2, 4]]
    return "  ".join(f"{v:.2f}" for v in wsel)


def save_snapshot(clean, view, outdir):
    """Write a publication-ready snapshot SET: each pane banner-free, plus the composite.

    `clean` maps a name (input/bt709/ours/rival/grid) to its BGR image without any overlay,
    so the saved panes can be used in figures. All files in one set share a timestamp.
    """
    os.makedirs(outdir, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S") + f"_{int(time.time()*1000) % 1000:03d}"
    saved = []
    for name, img in clean.items():
        fn = os.path.join(outdir, f"{ts}_{name}.png")
        cv2.imwrite(fn, img)
        saved.append(fn)
    comp = os.path.join(outdir, f"{ts}_composite.png")
    cv2.imwrite(comp, view)
    saved.append(comp)
    print(f"saved snapshot set -> {outdir}/  ({len(saved)} files, stamp {ts})")
    return saved


def _fit(text, width, scale, thick=1, floor=0.30):
    """Largest scale <= `scale` at which `text` fits `width` px. Never truncate a label.

    A fixed size would not fit every pane width. At --disp 256 the
    OURS label ("OURS P11 w=(0.87 0.05 0.03 0.04 0.02)") is wider than the pane, so it ran
    into the neighbouring pane and was clipped when the strip was later split into tiles.
    """
    while scale > floor:
        (w, _), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thick)
        if w <= width:
            break
        scale -= 0.02
    return scale


GAP = 8
_LABELS = {}


def head_scale(w):
    """Text size of a pane: 1 at 440 px wide."""
    return min(1.35, max(0.75, w / 440.0))


def head_h(sc):
    return int(round(60 * sc))


def headed(img, lines, sc):
    """A pane: a black bar with up to three lines of text, and the whole picture below it."""
    w, hh = img.shape[1], head_h(sc)
    bar = np.zeros((hh, w, 3), np.uint8)
    for k, (t, size, col) in enumerate(zip(lines, (0.55, 0.44, 0.42), ((255, 255, 255), (170, 220, 255), (200, 200, 200)))):
        if t:
            cv2.putText(bar, t, (int(6 * sc), int((19 + 18 * k) * sc)), cv2.FONT_HERSHEY_SIMPLEX,
                        _fit(t, w - int(12 * sc), size * sc), col, 1 + (sc > 1.3 and k == 0), cv2.LINE_AA)
    return np.vstack([bar, img])


def show_size(img, w, h):
    """A picture at display size, BGR."""
    if img.shape[1] != w or img.shape[0] != h:
        img = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if w < img.shape[1] else cv2.INTER_CUBIC)
    return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if img.ndim == 2 else img


def pane_width(W, H, cols, rows, asp):
    """The widest pane (height = asp x width, plus its bar) that fits cols x rows times into W x H."""
    w = (W - (cols + 1) * GAP) / cols
    for _ in range(20):
        w = min(w, ((H - (rows + 1) * GAP) / rows - head_h(head_scale(w))) / asp)
    return int(w)


def prototype_grid(grays, j, W, H, asp, cell=0):
    """All prototypes as tiles, as large as W x H allows; the chosen one framed."""
    n = len(grays)

    def width(c):
        return int(min(W // c, H / -(-n // c) / asp))
    cols = int(np.ceil(np.sqrt(n))) if cell else max(range(1, n + 1), key=width)
    cw = cell or width(cols)
    ch, rows = max(8, int(round(cw * asp))), -(-n // cols)
    if _LABELS.get("key") != (n, cols, cw, ch):                    # numbers and frames are drawn once, then reused
        ink, edge, fs = np.zeros((rows * ch, cols * cw), np.uint8), np.zeros((rows * ch, cols * cw), np.uint8), max(0.32, cw / 290.0)
        for i in range(n):
            y, x = i // cols * ch, i % cols * cw
            cv2.rectangle(edge, (x, y), (x + cw - 1, y + ch - 1), 255, 1)
            cv2.putText(edge, f"P{i}", (x + 5, y + ch - 6), cv2.FONT_HERSHEY_SIMPLEX, fs, 255, 3)      # dark outline: readable on any grey
            cv2.putText(ink, f"P{i}", (x + 5, y + ch - 6), cv2.FONT_HERSHEY_SIMPLEX, fs, 255, 1)
        _LABELS.update(key=(n, cols, cw, ch), ink=ink, edge=edge)
    out = np.zeros((rows * ch, cols * cw), np.uint8)
    for i, g in enumerate(grays):
        y, x = i // cols * ch, i % cols * cw
        t = cv2.resize(np.asarray(g, np.float32), (cw, ch), interpolation=cv2.INTER_AREA if cw < g.shape[1] else cv2.INTER_LINEAR)
        out[y:y + ch, x:x + cw] = cv2.convertScaleAbs(t, alpha=255.0)
    out[_LABELS["edge"] > 0] = 40
    out[_LABELS["ink"] > 0] = 255
    out = cv2.cvtColor(out, cv2.COLOR_GRAY2BGR)
    y, x = j // cols * ch, j % cols * cw
    cv2.rectangle(out, (x + 1, y + 1), (x + cw - 2, y + ch - 2), (0, 215, 255), 4)
    return out


def compose(items, grid, frame, layout, view, disp, cell):
    """(picture, clean panes). items: [(name, picture, lines)], the input first; grid: None or (greys, chosen, lines).

    layout 'row': panes side by side, `disp` px wide; 'grid': two per row; 'screen': fills view = (W, H)."""
    asp, clean = frame.shape[0] / frame.shape[1], {}

    def pane(it, w, sc):
        name, img, lines = it
        clean[name] = show_size(img, w, max(8, int(round(w * asp)))).copy()
        return headed(clean[name], lines, sc)
    if layout != "screen":
        if grid is not None:
            n = len(grid[0])
            side = int(np.ceil(np.sqrt(n)))
            g = prototype_grid(grid[0], grid[1], 0, 0, asp, cell or max(72, min(disp // 2, 1100 // side)))
            clean["grid"] = g
            w = int(round(g.shape[0] / asp))                       # every pane as tall as the grid
            sc = head_scale(w)
            ps = [pane(it, w, sc) for it in items]
            h = g.shape[0] + head_h(sc)
            ps = [p[:h] if p.shape[0] >= h else np.pad(p, ((0, h - p.shape[0]), (0, 0), (0, 0))) for p in ps]
            return np.hstack(ps + [headed(g, grid[2], sc)]), clean
        cols, w = (len(items) if layout == "row" else 2), disp
        W, H = cols * w, None
    else:
        W, H = view
        if grid is not None:
            left = pane_width(int(0.27 * W), H, 1, len(items), asp)
            sc = head_scale(left)
            g = prototype_grid(grid[0], grid[1], W - left - 3 * GAP, H - head_h(sc) - 2 * GAP, asp)
            clean["grid"] = g
            col = np.vstack([np.pad(pane(it, left, sc), ((0, GAP), (0, 0), (0, 0))) for it in items])[:-GAP]
            big = headed(g, grid[2], sc)
            out = np.zeros((H, W, 3), np.uint8)
            y = max(0, (H - max(col.shape[0], big.shape[0])) // 2)
            x = max(0, (W - left - GAP - g.shape[1]) // 2)
            out[y:y + col.shape[0], x:x + left] = col
            out[y:y + big.shape[0], x + left + GAP:x + left + GAP + g.shape[1]] = big
            return out, clean
        cols = max(range(1, len(items) + 1), key=lambda c: pane_width(W, H, c, -(-len(items) // c), asp))
        w = pane_width(W, H, cols, -(-len(items) // cols), asp)
    sc = head_scale(w)
    ps = [pane(it, w, sc) for it in items]
    ph, rows = ps[0].shape[0], -(-len(ps) // cols)
    gap = GAP if layout == "screen" else 0
    H = H or rows * ph
    out = np.zeros((H, W, 3), np.uint8)
    y0 = max(0, (H - rows * ph - (rows - 1) * gap) // 2)
    for k, q in enumerate(ps):
        i, c = divmod(k, cols)
        in_row = min(cols, len(ps) - i * cols)                     # a shorter last row is centred
        x0 = (W - in_row * w - (in_row - 1) * gap) // 2
        out[y0 + i * (ph + gap):y0 + i * (ph + gap) + ph, x0 + c * (w + gap):x0 + c * (w + gap) + w] = q
    return out, clean


# --------------------------------------------------------------- recording
def quiet_opencv():
    """Keep OpenCV's per-frame warnings out of the terminal; errors still show."""
    try:
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    except Exception:
        try:
            cv2.setLogLevel(2)
        except Exception:
            pass


def fit_canvas(view, size_wh):
    """Scale `view` (keeping its aspect) and centre it on a black canvas of size_wh."""
    W, H = size_wh
    vh, vw = view.shape[:2]
    if (vw, vh) == (W, H):
        return view
    s = min(W / vw, H / vh)
    nw, nh = max(1, int(round(vw * s))), max(1, int(round(vh * s)))
    out = np.zeros((H, W, 3), np.uint8)
    x, y = (W - nw) // 2, (H - nh) // 2
    out[y:y + nh, x:x + nw] = cv2.resize(view, (nw, nh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
    return out


class Recorder:
    """Constant-frame-rate mp4 with one fixed picture size.

    realtime=True (camera, or a clip played in real time): each processed frame goes to the
    tick nearest its CAPTURE time, t0 + k/fps, so the video plays back at the speed things
    happened, whatever the processing rate. A tick with no new frame repeats the previous
    one ('repeats': a dropped frame, or a source slower than the video rate); if two frames
    land on one tick only the later is kept ('merged': a source faster than the video rate).
    realtime=False (--file-mode every): every processed frame is written once, at the clip's
    own rate, so the output has the clip's length.
    """
    def __init__(self, path, fps, size_wh, realtime, base_wh=None):
        self.path, self.fps, self.size, self.realtime = str(path), float(fps), size_wh, realtime
        self.base = tuple(base_wh or size_wh)          # the starting layout's own size
        self.w = cv2.VideoWriter(self.path, cv2.VideoWriter_fourcc(*"mp4v"), self.fps, size_wh)
        self.ok = self.w.isOpened()
        self.t0, self.last = None, None
        self.frames_in = self.written = self.repeats = self.merged = self.fitted = self.failed = 0

    def _put(self, img):
        try:
            self.w.write(img)
            self.written += 1
        except cv2.error:
            self.failed += 1

    def write(self, view, t_capture):
        self.frames_in += 1
        if (view.shape[1], view.shape[0]) != self.base:
            self.fitted += 1                           # layout changed (keys 1-4)
        img = fit_canvas(view, self.size)
        if not self.ok:
            self.failed += 1
            return img
        if not self.realtime:
            self._put(img)
            return img
        if self.t0 is None:
            self.t0 = t_capture
        k = int(round((t_capture - self.t0) * self.fps))   # the tick nearest the capture time
        while self.written < k and self.last is not None:
            self._put(self.last)                       # screen still showed the last frame
            self.repeats += 1
        if self.written <= k:
            self._put(img)
        else:
            self.merged += 1                           # a later frame owns this tick
        self.last = img
        return img

    def close(self, now):
        if self.ok and self.realtime and self.t0 is not None and self.last is not None:
            k = int((now - self.t0) * self.fps)
            while self.written < k:
                self._put(self.last)
                self.repeats += 1
        self.w.release()

    def summary(self, wall_s):
        if not self.ok:
            return (f"video  : could NOT be opened for writing ({self.path}); "
                    f"{self.frames_in} frames not written")
        s = (f"video  : {self.written} frames at {self.fps:.2f} fps = {self.written / self.fps:.1f} s "
             f"(run lasted {wall_s:.1f} s), {self.size[0]}x{self.size[1]}\n"
             f"         {self.frames_in} processed frames in")
        if self.realtime:
            s += (f", {self.repeats} repeats (ticks with no new frame), "
                  f"{self.merged} merged (two frames on one tick)")
        s += (f", {self.fitted} letterboxed after a mode switch, "
              f"{self.failed} NOT written")
        return s


def _stats(vals):
    v = np.array([x for x in vals if x == x], float)          # drop NaN
    if v.size == 0:
        return None
    return np.median(v) * 1e3, np.percentile(v, 95) * 1e3, v.mean() * 1e3, v.size


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cam", default="usb:0",
                    help="usb:N (webcam), csi:N (Pi camera module) or file:clip.mp4 (recorded clip)")
    ap.add_argument("--file-mode", default="every", choices=["every", "realtime"],
                    help="file sources: every frame once (default) or paced like a camera")
    ap.add_argument("--loop", action="store_true", help="file sources: repeat the clip")
    ap.add_argument("--backend", type=int, default=None,
                    help="force an OpenCV capture backend (e.g. 700 = CAP_DSHOW)")
    here = paths.FROZEN / "final_np.npz"
    ap.add_argument("--weights", default=str(here) if here.exists() else "final_np.npz",
                    help="frozen .npz (final_np.npz, or lite_np.npz for RGB only)")
    ap.add_argument("--reference-path", action="store_true", help="original arithmetic instead of the fast path")
    ap.add_argument("--proc", default="auto",
                    help="processing width in px, or 'auto' = calibrate for this device")
    ap.add_argument("--target-fps", type=float, default=None,
                    help="frame-rate target for --proc auto (default 30 PC/laptop, 15 Pi)")
    ap.add_argument("--smooth", default="none", choices=["none", "ema", "hysteresis"],
                    help="temporal smoothing of the selected prototype (off by default)")
    ap.add_argument("--smooth-alpha", type=float, default=0.6)
    ap.add_argument("--smooth-margin", type=float, default=None, help="default: 0.05 (energies) or 0.5 (ViT logits)")
    ap.add_argument("--disp", type=int, default=400, help="pane width in the row and grid layouts, px")
    ap.add_argument("--grid-cell", type=int, default=0, help="tile size for mode 4 in the row and grid layouts")
    ap.add_argument("--view", default="auto", help="picture size of the screen layout, e.g. 1920x1080")
    ap.add_argument("--win-width", type=int, default=1280, help="starting window width, px")
    ap.add_argument("--layout", default="auto", choices=["auto", "screen", "row", "grid"],
                    help="auto: fill the screen when there is a window, else one row; row: side by side (a strip for the "
                         "paper); grid: two per row")
    ap.add_argument("--width", type=int, default=640, help="capture / clip width, px")
    ap.add_argument("--camera-shape", default="4:3", choices=["4:3", "native"],
                    help="4:3 (default): the same view on every device; native: whatever the camera delivers")
    ap.add_argument("--record", action="store_true", help="write the mp4 and the per-frame CSV")
    ap.add_argument("--log", action="store_true", help="write the per-frame CSV without a video")
    ap.add_argument("--snap-every", type=int, default=0,
                    help="auto-save a snapshot SET every N frames (0 = only on 'p')")
    ap.add_argument("--snap-dir", default=None, help="folder for snapshot sets (default results/live/snaps_<device>)")
    ap.add_argument("--headless", action="store_true", help="no window; benchmark only")
    ap.add_argument("--frames", type=int, default=0, help="stop after N processed frames")
    ap.add_argument("--metrics", action="store_true",
                    help="live E-score per pane (costs frame rate; see --metric-every)")
    ap.add_argument("--metric-every", type=int, default=5,
                    help="recompute metrics every N frames and hold the value between")
    ap.add_argument("--rival", default="", help="extra method pane, e.g. cv2decolor")
    ap.add_argument("--mode", type=int, default=3, choices=[1, 2, 3, 4],
                    help="initial view; also the recorded view when there is no window")
    a = ap.parse_args()

    from decolorizers import get_any
    selector = pipeline.load_selector(a.weights)
    if a.smooth_margin is None:
        a.smooth_margin = 0.05 if selector.backend == "lu_energy" else 0.5
    smoother = pipeline.TemporalSmoother(a.smooth, alpha=a.smooth_alpha, margin=a.smooth_margin)
    ours = pipeline.Decolorizer(selector, smoother=smoother, fast=not a.reference_path)
    bt709 = get_any("bt709")
    rival = get_any(a.rival) if a.rival else None
    print(device.summary(_INFO, _PLAN) + f"\npriority applied: {_PRIORITY}")
    print("method :", ours.describe())

    live_dir = paths.results_dir("live")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    src_tag = {"usb": "cam", "csi": "picam", "file": "clip" if a.file_mode == "every" else "clip-rt"}
    run_name = f"{_INFO.label()}_{stamp}_{src_tag.get(a.cam.partition(':')[0], 'src')}"
    a.snap_dir = a.snap_dir or str(live_dir / f"snaps_{_INFO.label()}")      # one folder per device
    if rival:
        print(f"rival method in the comparison: {a.rival}")

    state = {"n": 0}
    score, ema = {}, {}             # last metric per pane; smoothed per-pane timing for banners
    if a.metrics:
        from metrics import contrast_metrics
        print(f"live E-score on (every {a.metric_every} frames) -- costs frame rate")

    def e_of(key, rgb_img, gray):
        """E-score, recomputed only every --metric-every frames."""
        if not a.metrics:
            return ""
        if state["n"] % a.metric_every == 0 or key not in score:
            score[key] = contrast_metrics(rgb_img, gray, n_pairs=2000)["E"]
        return f"   E={score[key]:.3f}"

    def tick(key, dt):
        ema[key] = dt if key not in ema else 0.9 * ema[key] + 0.1 * dt

    cam = open_camera(a.cam, a.width, a.backend, a.file_mode, a.loop, native=a.camera_shape == "native")
    if getattr(cam, "backend", None) is not None:
        print(f"camera opened with OpenCV backend {cam.backend}")
    if cam.kind != "camera":
        print(f"source : {a.cam}  ({cam.n_frames} frames at {cam.nominal_fps:.2f} fps, "
              f"{'every frame processed once' if cam.kind == 'file-every' else 'paced like a camera'})")

    if str(a.proc).lower() == "auto":
        # Calibrate on a REAL frame from this source, and on the deployed pipeline only
        # (ours + the BT.709 pane). A --rival runs at the same resolution and simply
        # reports its own, lower, frame rate -- otherwise a 67 ms rival would force a
        # tiny resolution and make the deployed method look worse than it is.
        if a.target_fps:
            _PLAN.target_fps = a.target_fps
        first = cam.read()
        fh0, fw0 = first.shape[:2]

        def make_frame(s):
            sm = cv2.resize(first, (s, max(8, int(round(s * fh0 / fw0)))), interpolation=cv2.INTER_AREA)
            return cv2.cvtColor(sm, cv2.COLOR_BGR2RGB)

        size, measured = device.calibrate_resolution(lambda f: (ours(f), bt709(f)), make_frame, _PLAN)
        a.proc = size
        print("calibration, ours + BT.709 per frame (median ms): " +
              ", ".join(f"{s}px {v:.1f}" for s, v in measured.items()))
        print(f"--proc auto -> {a.proc}px  (budget {1000/_PLAN.target_fps*_PLAN.headroom:.1f} ms "
              f"= {_PLAN.headroom:.0%} of 1/{_PLAN.target_fps:.0f} s)")
    a.proc = int(a.proc)
    a.view = {"pc": "1920x1080", "laptop": "1600x900"}.get(_INFO.label(), "1280x720") if a.view == "auto" else a.view
    a.view = tuple(int(v) // 2 * 2 for v in a.view.lower().split("x"))

    headless = a.headless
    if not headless and not gui_available():
        headless = True
        a.record = True
        print("\n" + "=" * 72)
        print("This OpenCV build has no GUI, so there is no window to show. Capture works")
        print("fine -- only display is missing. Recording to mp4 instead so the run still")
        print("produces something you can watch. Use --snap-every to also save stills.")
        print("")
        print("To get the interactive demo back:")
        print("    pip uninstall -y opencv-python-headless opencv-python")
        print("    pip install opencv-python")
        print("Check afterwards with:  pip list | findstr opencv   (Windows)")
        print("Only ONE of the two may be installed -- they provide the same `cv2` module,")
        print("so installing pyiqa again will silently put the headless build back.")
        print("=" * 72 + "\n")

    if a.layout == "auto":
        a.layout = "row" if headless else "screen"

    def render(mode, frame):
        """Process one frame in `mode`; return (view, clean panes, per-method seconds)."""
        fh, fw = frame.shape[:2]
        pw, ph = a.proc, max(8, int(round(a.proc * fh / fw)))
        small = cv2.resize(frame, (pw, ph), interpolation=cv2.INTER_AREA)
        rgb8 = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        rgb = rgb8.astype(np.float32) / 255.0
        u8 = lambda g: (g * 255).astype(np.uint8)
        ms = lambda k: f"{ema[k]*1e3:5.1f} ms   {1/ema[k]:5.1f} fps"

        timings, grid = {}, None
        items = [("input", frame, (f"Input RGB   (model sees {pw}x{ph})", f"camera picture {fw}x{fh}"))]
        if mode in (1, 3):
            t0 = time.perf_counter()
            g = np.clip(bt709(rgb8), 0, 1)
            dt = time.perf_counter() - t0
            tick("bt709", dt)
            timings["bt709"] = dt
            items.append(("bt709", u8(g), ("BT.709  (fixed standard)", ms("bt709") + e_of("bt709", rgb, g))))
        if mode in (2, 3):
            t0 = time.perf_counter()
            g = np.clip(ours(rgb8), 0, 1)
            dt = time.perf_counter() - t0
            tick("ours", dt)
            timings["ours"] = dt
            items.append(("ours", u8(g), (f"OURS  (prototype P{ours.last_prototype})", ms("ours") + e_of("ours", rgb, g),
                                          f"w(R G B C)=({w4(ours.protos[ours.last_prototype])})")))
        if mode == 4:
            t0 = time.perf_counter()
            grays, j = ours.all_prototypes(rgb8)
            dt = time.perf_counter() - t0
            tick("grid", dt)
            timings["grid"] = dt
            items.append(("ours", u8(np.clip(grays[j], 0, 1)), (f"OURS  (prototype P{j})", "the one chosen from the list", f"w(R G B C)=({w4(ours.protos[j])})")))
            grid = (grays, j, (f"ALL {len(grays)} PROTOTYPES   selected: P{j}",
                               f"{ema['grid']*1e3:.1f} ms to draw all {len(grays)} for this view; the method itself makes only the chosen one"))
        if rival is not None:
            t0 = time.perf_counter()
            gr = np.clip(rival(rgb), 0, 1)
            dt = time.perf_counter() - t0
            tick("rival", dt)
            timings["rival"] = dt
            items.append((a.rival, u8(gr), (f"{a.rival}  (published)", ms("rival") + e_of("rival", rgb, gr))))
        view, clean = compose(items, grid, frame, a.layout, a.view, a.disp, a.grid_cell)
        return view, clean, timings

    # The video has ONE picture size: the layout of the mode the run starts in, measured on
    # the first frame. A later mode switch (keys 1-4) is letterboxed into it, never resized.
    first_view = render(a.mode, cam.read())[0]
    H, W = first_view.shape[:2]
    canvas = (W + W % 2, H + H % 2)                     # even sizes keep video codecs happy
    ema.clear(); score.clear()
    ours.smoother.reset()

    rec = None
    if a.record:
        if cam.kind == "file-every":
            out_fps, realtime = cam.nominal_fps, False
        elif cam.kind == "file-realtime":
            out_fps, realtime = cam.nominal_fps, True
        else:
            out_fps = cam.delivered_fps() or cam.nominal_fps or 30.0
            out_fps, realtime = round(min(max(out_fps, 5.0), 60.0), 2), True
        quiet_opencv()
        rec = Recorder(live_dir / f"{run_name}.mp4", out_fps, canvas, realtime, base_wh=(W, H))
        print(f"recording {canvas[0]}x{canvas[1]} at {out_fps:.2f} fps "
              f"({'real-time: playback length = run length' if realtime else 'every frame once: playback length = clip length'})"
              + ("" if rec.ok else "  -- WRITER DID NOT OPEN, nothing will be saved"))

    title = f"Decolorization - live ({_INFO.label()})"
    if not headless:
        cv2.namedWindow(title, cv2.WINDOW_NORMAL | getattr(cv2, "WINDOW_KEEPRATIO", 0))
        ww = max(320, a.win_width)
        cv2.resizeWindow(title, ww, max(1, int(round(ww * canvas[1] / canvas[0]))))
        print("window: drag a corner to resize; f = full screen; q or close the window to stop")

    def fit_window(img):
        """Fit the picture into the window's current shape, keeping its proportions.

        OpenCV's Windows back-end stretches the image to whatever shape the window is
        dragged to (only the Qt back-end keeps the ratio itself), so letterbox it here.
        """
        try:
            _, _, ww_, wh_ = cv2.getWindowImageRect(title)
        except Exception:
            return img
        if ww_ < 16 or wh_ < 16:
            return img
        return fit_canvas(img, (ww_, wh_))

    mode, rows = a.mode, []
    n = dropped = last_seq = 0
    temp_c = None
    cam.begin()
    t_start = time.perf_counter()
    try:
        while True:
            frame, seq = cam.read_new(last_seq, timeout=2.0)
            if frame is None:
                if cam.ended:
                    break
                print("  (no new frame from the source for 2 s -- still waiting)")
                continue
            t_got = time.perf_counter()
            skipped = seq - last_seq - 1 if last_seq else 0
            dropped += skipped
            last_seq = seq
            state["n"] = n + 1
            view, clean, timings = render(mode, frame)
            n += 1
            t_cap = cam.t_taken if cam.t_taken is not None else t_got
            shown = rec.write(view, t_cap) if rec else view
            busy = time.perf_counter() - t_got
            if n % 30 == 1:
                temp_c = device.pi_temperature_c()
            rows.append([n, seq, skipped, f"{t_got - t_start:.4f}", f"{busy:.5f}", mode] +
                        [f"{timings.get(k, float('nan')):.5f}" for k in ("bt709", "ours", "rival", "grid")] +
                        [ours.last_prototype if ours.last_prototype is not None else "",
                         a.proc, f"{temp_c:.1f}" if temp_c is not None else "",
                         f"{t_cap - t_start:.4f}"])

            if a.snap_every and n % a.snap_every == 0:
                save_snapshot(clean, view, a.snap_dir)

            if not headless:
                cv2.imshow(title, fit_window(shown))
                k = cv2.waitKey(1) & 0xFF
                if k == ord("q"):
                    break
                if k in (ord("1"), ord("2"), ord("3"), ord("4")):
                    mode = k - ord("0")
                if k == ord("p"):
                    save_snapshot(clean, view, a.snap_dir)
                if k == ord("f"):
                    full = cv2.getWindowProperty(title, cv2.WND_PROP_FULLSCREEN) == cv2.WINDOW_FULLSCREEN
                    cv2.setWindowProperty(title, cv2.WND_PROP_FULLSCREEN,
                                          cv2.WINDOW_NORMAL if full else cv2.WINDOW_FULLSCREEN)
                try:
                    if cv2.getWindowProperty(title, cv2.WND_PROP_VISIBLE) < 1:
                        break                          # the window was closed
                except cv2.error:
                    break
            elif n % 60 == 0:
                print(f"  frame {n}: " + "  ".join(f"{k} {v*1e3:.1f} ms" for k, v in ema.items()))
            if a.frames and n >= a.frames:
                break
    finally:
        t_end = time.perf_counter()
        cam.stop()
        if rec is not None:
            rec.close(t_end)
        if not headless:
            try:
                cv2.destroyAllWindows()
            except Exception:
                pass          # cleanup must never mask the exception that got us here
        if a.record or a.log:
            log = live_dir / f"{run_name}_fps_log.csv"
            with open(log, "w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["frame", "source_seq", "dropped_before", "wall_clock_s", "busy_s", "mode",
                            "bt709_s", "ours_s", "rival_s", "grid_s",
                            "ours_prototype", "proc_px", "temp_c", "capture_s"])
                w.writerows(rows)
            print(f"wrote {log}" + (f" and {rec.path}" if rec else ""))

    el = max(t_end - t_start, 1e-6)
    print("\n" + "-" * 78)
    if cam.kind == "camera":
        src_fps = cam.delivered_fps()
        print(f"source : {a.cam} delivered {cam.seq} new frames"
              + (f", {src_fps:.1f} fps" if src_fps else ""))
    else:
        print(f"source : {a.cam}, {cam.nominal_fps:.2f} fps clip ({cam.kind})")
    print(f"handled: {n} frames processed in {el:.1f} s = {n / el:.1f} frames/s"
          + (f", {dropped} dropped (arrived while the previous frame was being processed)"
             if cam.kind != "file-every" else " (every frame of the clip, no pacing)"))
    if cam.kind == "camera" and n > 20:
        share = dropped / max(1, n + dropped)
        if share < 0.02:
            print(f"pace   : set by the CAMERA ({share:.1%} of its frames dropped) -- the device "
                  f"kept up; if the rate is low, check the light or run cam_probe.py")
        else:
            print(f"pace   : set by the PROCESSING ({share:.1%} of the camera's frames dropped)")
    elif cam.kind == "file-every":
        print("note   : this mode is offline rendering -- the window runs at the processing "
              "speed (slow motion when a slow --rival is on), the saved video at the clip's rate")
    warm = 10 if len(rows) > 20 else 0
    print(f"latency per processed frame (first {warm} skipped as warm-up):")
    for k, col in (("bt709", 6), ("ours", 7), ("rival", 8), ("grid", 9)):
        st = _stats(float(r[col]) for r in rows[warm:])
        if st:
            print(f"   {k:6s} median {st[0]:7.2f} ms   p95 {st[1]:7.2f} ms   mean {st[2]:7.2f} ms"
                  f"   -> capacity {1e3 / st[0]:7.1f} fps   ({st[3]} frames)")
    st = _stats(float(r[4]) for r in rows[warm:])
    if st:
        print(f"   all panes + compose + record: median {st[0]:.2f} ms -> this device could "
              f"handle ~{1e3 / st[0]:.0f} frames/s of this layout")
    if rec is not None:
        print(rec.summary(el))
    if ours.smoother.frames > 1:
        print(f"prototype switches: {ours.smoother.switches} over {ours.smoother.frames} processed frames "
              f"({ours.smoother.switch_rate:.1f} per 100 frames, smoothing={a.smooth})")


if __name__ == "__main__":
    main()
