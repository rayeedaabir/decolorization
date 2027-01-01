"""Decolorizers: RGB -> grayscale, behind one tiny interface.

This module holds the FIXED, PUBLISHED standards used as baselines, and resolves the
learned method through get_any():

    'ours:MODEL.npz'                  -> the deployed pipeline, numpy selector (pipeline.py)
    'ours:CKPT.pt,CODEBOOK.npz'       -> the deployed pipeline, PyTorch selector
    'vit:CKPT.pt[:CODEBOOK.npz]'      -> a learned selector without the shared pipeline (fusion_vit.py)

'ours:' uses a comma between checkpoint and codebook, so Windows paths with a drive
letter ("D:\\...") are not split apart.

    Input : rgb  HxWx3, float [0,1] or uint8
    Output: gray HxW,   float [0,1]
"""
import numpy as np

REGISTRY = {}


def register(name):
    def deco(cls):
        cls.name = name
        REGISTRY[name] = cls
        return cls
    return deco


def get(name, **kwargs):
    if name not in REGISTRY:
        raise KeyError(f"unknown decolorizer '{name}'. available: {sorted(REGISTRY)}")
    return REGISTRY[name](**kwargs)


def _to_float(rgb):
    rgb = np.asarray(rgb)
    if rgb.dtype == np.uint8 or rgb.max() > 1.0:
        rgb = rgb.astype(np.float64) / 255.0
    return rgb.astype(np.float64)


class Decolorizer:
    name = "base"

    def __call__(self, rgb):
        raise NotImplementedError


@register("bt601")
class BT601(Decolorizer):
    """ITU-R BT.601 luma — the default in most image tools."""
    def __call__(self, rgb):
        return np.clip(_to_float(rgb) @ [0.299, 0.587, 0.114], 0, 1)


@register("bt709")
class BT709(Decolorizer):
    """ITU-R BT.709 luma (HDTV)."""
    def __call__(self, rgb):
        return np.clip(_to_float(rgb) @ [0.2126, 0.7152, 0.0722], 0, 1)


@register("average")
class Average(Decolorizer):
    """Unweighted channel mean."""
    def __call__(self, rgb):
        return np.clip(_to_float(rgb).mean(-1), 0, 1)


def get_any(name, **kwargs):
    """Resolve ANY method name used across the scripts:

        'bt601' / 'bt709' / 'average' / 'bt709stretch' / 'cv2decolor'
                                        -> fixed published standards / controls
        'lu_rt' / 'lu_rt_brief'          -> Lu et al.'s real-time method (lu_rt.py)
        'lu_rt_brief_fast'               -> the brief form through fastpath.py (timing only)
        'gpep_copd' / 'dcn_a|b|c'        -> official code of other authors (external_methods.py)
        'ours:MODEL.npz'                -> deployed pipeline, numpy selector
        'ours:CKPT.pt,CODEBOOK.npz'     -> deployed pipeline, PyTorch selector
        'vit:CKPT.pt'                   -> learned selector without the shared pipeline

    Stage 1 also needs its codebook; pass 'vit:CKPT.pt:codebook.npz' to point at a
    non-default codebook file.
    """
    if name.startswith("ours:"):
        from pipeline import Decolorizer as _Pipe
        return _Pipe.load(name.split(":", 1)[1], **kwargs)
    if name == "lu_rt_brief_fast":                           # Lu RT through fastpath.py, for fair timing
        from fastpath import LuRTFast
        return LuRTFast()
    if name in ("gpep_copd", "dcn_a", "dcn_b", "dcn_c"):     # other authors' code
        import external_methods
        return external_methods.get(name, **kwargs)
    if name.startswith("vit:"):
        from fusion_vit import load_decolorizer as _l1
        rest = name.split(":", 1)[1]
        if ":" in rest:                      # 'ckpt.pt:codebook.npz'
            ckpt, cb = rest.split(":", 1)
            return _l1(ckpt, codebook=cb)
        return _l1(rest)
    return get(name, **kwargs)


@register("cv2decolor")
class CV2Decolor(Decolorizer):
    """OpenCV's cv2.decolor: Lu, Xu & Jia's contrast-preserving decolorization (ICCP 2012,
    reference; OpenCV's documentation cites it as [CL12], and the authors' project page
    says the code is in OpenCV since 3.0). It is the polynomial, optimisation-based method,
    NOT their real-time variant -- that one is 'lu_rt' below.

    Run so the cost axis has a measured published reference point on identical hardware.
    Color250 also ships the authors' own Lu 2012 outputs (suffix _2), reported separately.
    """
    def __call__(self, rgb):
        import cv2
        x = (np.clip(_to_float(rgb), 0, 1) * 255).astype(np.uint8)[:, :, ::-1]
        gray, _ = cv2.decolor(np.ascontiguousarray(x))
        return gray.astype(np.float64) / 255.0


@register("bt709stretch")
class BT709Stretched(Decolorizer):
    """BT.709 followed by a per-image min-max stretch to [0,1].

    A CONTROL, not a method. It carries exactly as much chromatic information as
    plain BT.709 -- none beyond the fixed luma projection -- but it has full output
    dynamic range, which is the other thing CCPR rewards. Any contrast-preservation
    claim has to beat this, or the gain might be range rather than chroma.

    Reported alongside the real methods so the confound is visible instead of latent.
    """
    def __call__(self, rgb):
        g = _to_float(rgb) @ np.array([0.2126, 0.7152, 0.0722])
        lo, hi = float(g.min()), float(g.max())
        return np.clip((g - lo) / (hi - lo), 0, 1) if hi > lo else np.zeros_like(g)


@register("lu_rt")
class LuRealTime(Decolorizer):
    """Lu, Xu & Jia's real-time contrast-preserving decolorization (SIGGRAPH Asia 2012
    Technical Briefs), as the circulating code implements it (lu_rt.py, variant 'code')."""
    def __init__(self):
        import lu_rt
        self._f = lu_rt.LuRT("code")

    def __call__(self, rgb):
        return self._f(rgb)


@register("lu_rt_brief")
class LuRealTimeBrief(Decolorizer):
    """The same method as the Technical Brief's text describes it (lu_rt.py, variant 'brief'):
    64 x 64 image, 64^2 random pairs, CIELab colour difference, sigma from the code."""
    def __init__(self):
        import lu_rt
        self._f = lu_rt.LuRT("brief")

    def __call__(self, rgb):
        return self._f(rgb)

