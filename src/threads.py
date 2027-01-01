"""Pin every numeric library to a fixed number of CPU threads -- BEFORE they are imported.

Why this exists
---------------
The article reports latencies on a single CPU thread. torch.set_num_threads(1) pins PyTorch,
but NOT:
  * numpy's BLAS (OpenBLAS/MKL), used by the colour conversion's matrix multiply and by
    np.cov / np.linalg.eigh in the opponent-chroma cue;
  * OpenCV's own thread pool, used by cv2.resize / GaussianBlur / cv2.decolor.
Those pools read their size ONCE, when the library is imported, from environment
variables. Setting them afterwards does nothing. So a cue could
silently run on several cores while the table says "1 thread".

Usage (must be the first import in a timing script):

    import threads; threads.pin(1)          # before numpy / cv2 / torch
    import numpy as np, cv2, torch
    threads.apply_runtime(1)                # sets cv2 + torch pools after import
    print(threads.report())                 # record what was actually in effect

pin(0) means "do not pin" (use the library defaults) -- for the all-threads rows.
"""
import os
import sys

_ENV_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS")
_HEAVY = ("numpy", "cv2", "torch", "scipy")

_requested = None


def pin(n=1, hide_gpu=True):
    """Set the thread-count environment variables. n=0 leaves the defaults alone.

    Raises if numpy/cv2/torch/scipy were already imported, because then the pools are
    already sized and the pin would be silently ineffective.
    """
    global _requested
    already = [m for m in _HEAVY if m in sys.modules]
    if n and already:
        raise RuntimeError(
            f"threads.pin({n}) was called after importing {already}; their thread pools "
            f"are already sized. Move 'import threads; threads.pin(...)' to the very top "
            f"of the script.")
    if n:
        for v in _ENV_VARS:
            os.environ[v] = str(int(n))
    if hide_gpu:
        # A latency labelled "CPU" must never be GPU-assisted (see workflow notes).
        os.environ["CUDA_VISIBLE_DEVICES"] = ""
    _requested = int(n)


def apply_runtime(n=None):
    """After importing cv2/torch: size their pools explicitly as well (belt and braces)."""
    n = _requested if n is None else n
    if not n:
        return
    try:
        import cv2
        cv2.setNumThreads(int(n))
    except Exception:
        pass
    try:
        import torch
        torch.set_num_threads(int(n))
        try:
            torch.set_num_interop_threads(int(n))
        except RuntimeError:
            pass          # can only be set once, before any parallel work; fine if already set
    except Exception:
        pass


def pin_affinity(core):
    """Optionally bind this process to one logical core (reduces scheduler noise).
    Returns the affinity actually in effect, or None if unsupported."""
    if core is None or core < 0:
        return None
    try:
        import psutil
        p = psutil.Process()
        p.cpu_affinity([int(core)])
        return p.cpu_affinity()
    except Exception:
        return None


def report():
    """What was ACTUALLY in effect -- write this next to every timing result."""
    out = {"requested_threads": _requested,
           "env": {v: os.environ.get(v) for v in _ENV_VARS},
           "cuda_visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES")}
    try:
        import cv2
        out["cv2_threads"] = cv2.getNumThreads()
    except Exception:
        out["cv2_threads"] = None
    try:
        import torch
        out["torch_threads"] = torch.get_num_threads()
        out["torch_interop_threads"] = torch.get_num_interop_threads()
        out["torch_cuda_available"] = bool(torch.cuda.is_available())
    except Exception:
        pass
    try:
        from threadpoolctl import threadpool_info      # optional: pip install threadpoolctl
        out["blas_pools"] = [{k: d.get(k) for k in ("internal_api", "num_threads", "version")}
                             for d in threadpool_info()]
    except Exception:
        out["blas_pools"] = "threadpoolctl not installed (optional)"
    try:
        import psutil
        out["affinity"] = psutil.Process().cpu_affinity()
    except Exception:
        out["affinity"] = None
    return out
