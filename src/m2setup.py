"""m2setup.py -- the first import of every experiment script (standard library only).

Thread pools of numpy, OpenCV and PyTorch are sized when those libraries are imported, so
the device policy has to be applied BEFORE them (threads.py explains why). Every experiment
script starts with:

    import sys, m2setup
    PLAN = m2setup.setup(sys.argv)          # reads --workers; then import numpy etc.

1 thread per process, worker processes = what device.py allows on this machine (PC: physical
cores - 2), below-normal priority on a PC/laptop. The GPU stays visible (selector training
uses it); timing measured inside these scripts is CPU-only by construction (models are
moved to the CPU before they are timed).
"""


def pre_arg(argv, flag, default=None):
    """Read one option before argparse runs."""
    for i, t in enumerate(argv):
        if t == flag and i + 1 < len(argv):
            return argv[i + 1]
        if t.startswith(flag + "="):
            return t.split("=", 1)[1]
    return default


def setup(argv, gpu=True):
    import device
    import threads
    wa = pre_arg(argv, "--workers", "auto")
    w = None if wa in (None, "auto") else int(wa)
    plan = device.plan(mode="batch", workers=w)
    threads.pin(plan.threads_per_worker, hide_gpu=not gpu)
    device.set_priority(plan.priority)
    return plan
