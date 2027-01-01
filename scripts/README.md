# Scripts that run many steps

Each step is one Python file of [`src/`](../src/README.md) with its arguments. Start the scripts from the repository folder.

## Windows PC: all experiments

```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase A                  # design (development images)
powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase B                  # frozen method, test sets
powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase C                  # later additions
powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -Phase A -Only D14,tables # single steps
```

It uses `.venv` in the repository folder if there is one, otherwise the `python` of the command line (`-Python` names another).
Logs: `logs\<step>.log` and `logs\RUN_SUMMARY.md`. A step writes over its own folder in `results\`.

## Windows laptop: same output, speed, demo

| Script | What it does | Time |
|---|---|---|
| `laptop_1_setup.ps1` | Makes `.venv` with NumPy, OpenCV, Pillow and psutil, then a self-test | 3 min |
| `laptop_2_check_bench.ps1` | Compares the output with the PC (`device_check.py`), then measures the time per frame | 15 min |
| `laptop_3_clip.ps1` | Runs the method on every video in `data\clips` | 5 min per video |
| `laptop_4_demo.ps1` | Live webcam demo; `-Rival cv2decolor`, `-Cam usb:1`, `-Lite`, `-NoRecord` | |

## Raspberry Pi 5 (and other Linux computers)

| Script | What it does | Time |
|---|---|---|
| `bash scripts/pi_1_setup.sh` | Makes `.venv` and installs what is missing, then a self-test | 5 min |
| `bash scripts/pi_2_check_bench.sh` | Compares the output with the PC, then measures the time per frame | 30 min |
| `bash scripts/pi_3_power.sh` | One minute of continuous load per method and size | 28 min |
| `bash scripts/pi_4_clip.sh` | Runs the method on every video in `data/clips` | 10 min per video |
| `bash scripts/pi_5_demo.sh` | Live demo with a USB camera (`--cam csi:0`: Pi camera) | |

Use the 27 W supply and a cooler. Steps 2 and 3 need `data/Color250_rgb`, and step 2 also needs `data/Kodak` ([data/README.md](../data/README.md)).
For the demo alone, steps 1 and 5 are enough.
`laptop_common.ps1` and `pi_common.sh` are parts of the other scripts.
