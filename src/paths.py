"""One place that decides where every file goes.

    src/                    the Python files
    models/                 the frozen method: lists of weightings and manifest.json
    splits/                 development pool, test images to exclude, splits of the recognition test
    data/                   the image sets (not part of the repository, see data/README.md)
    results/<study>/        CSV / JSON / Markdown results (TEST, D1, A3, timing, ...)
    artifacts/targets/      best weighting per development image (t_*.csv); analysis_only/ = test sets (G2)
    artifacts/codebooks/    lists of the ablation studies with their score tables (.npz; rebuilt by the scripts)
    artifacts/selectors/    trained selectors of the ablation studies
    cache/                  decoded 256x256 images (safe to delete; rebuilt)

All paths are absolute and built from the place of this file, so the scripts work from every folder.
Folders are created on first use.
"""
import time
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent

OUT = ROOT
ARTIFACTS = ROOT / "artifacts"
CODEBOOKS = ARTIFACTS / "codebooks"
SELECTORS = ARTIFACTS / "selectors"
TARGETS = ARTIFACTS / "targets"
ABLATIONS = ARTIFACTS / "ablations"
RUN_CACHE = ROOT / "cache"
FROZEN = ROOT / "models"
RESULTS = ROOT / "results"
SPLITS = ROOT / "splits"
DATA = ROOT / "data"


def ensure(*dirs):
    """Create the given folders (and parents) if missing; return the first."""
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
    return Path(dirs[0]) if dirs else None


def results_dir(study):
    """results/<study>/ -- e.g. results_dir('timing'), results_dir('D8')."""
    return ensure(RESULTS / study)


def ablation_dir(study):
    """artifacts/ablations/<study>/ for the checkpoints of one ablation."""
    return ensure(ABLATIONS / study)


def stamped(path):
    """.../timing/bench.csv -> .../timing/bench_20261204-1530.csv"""
    p = Path(path)
    return p.with_name(f"{p.stem}_{time.strftime('%Y%m%d-%H%M')}{p.suffix}")


def rel(path):
    """Path relative to the repository (for printing and for the 'vit:ckpt:codebook' spec,
    which is split on ':' and therefore must not contain a Windows drive letter)."""
    try:
        return str(Path(path).resolve().relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        return str(path)
