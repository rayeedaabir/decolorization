"""selectors_v2.py -- learned selectors: models, training and export.

Imported by ablate.py, generalize.py and freeze.py (never run on its own). PyTorch is
imported here only, so worker processes that score images never load it.

Selector families (ablation D14):
  vit        the Vision Transformer of the reference model: 128-px thumbnail, 16-px patches, 3 blocks, width 64, 4 heads
             (fusion_vit.FusionSelector, unchanged), trained on the DEPLOYED thumbnail
  cnn        small CNN, about the same number of parameters (~0.17 M)
  mnv3s      MobileNetV3-Small, ImageNet-pretrained (torchvision), fine-tuned
  shufflenet ShuffleNetV2 x0.5, ImageNet-pretrained (torchvision), fine-tuned  
  resnet18   ResNet-18, ImageNet-pretrained (torchvision), fine-tuned: the large reference
                                                                               
  hist_mlp   MLP on a colour histogram (8x8x8 RGB bins + channel means/sds)
  linear     softmax regression on the same histogram features: the smallest learned
             selector                                                          
  knn        no training: the 5 nearest training images by histogram (L1) vote with their
             quick-E rows; the prototype with the best summed E wins
  gbt        gradient-boosted trees on colour statistics (needs scikit-learn)
Formulations (ablation D13): select (reference) or regress the oracle weights directly --
  reg_free (unconstrained output), reg_proj (projected onto the simplex at inference),
  reg_softmax (softmax output, on the simplex by construction).
Targets/loss (D11, D12): soft = softmax(E_quick / T) with KL (reference T = 0.02);
  hard = one-hot best prototype with cross-entropy; expE = maximise expected quick E.
"""
import time

import numpy as np


# ============================================================================ features
def hist_features(thumbs):
    """(N,3,s,s) float32 -> (N, 518): 8x8x8 RGB histogram + per-channel mean and sd."""
    x = np.asarray(thumbs)
    N = len(x)
    q = np.clip((x * 8).astype(np.int64), 0, 7)
    code = q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2]
    H = np.zeros((N, 512), np.float32)
    for i in range(N):
        H[i] = np.bincount(code[i].ravel(), minlength=512)
    H /= H.sum(1, keepdims=True)
    st = np.concatenate([x.mean((2, 3)), x.std((2, 3))], 1)
    return np.concatenate([H, st], 1).astype(np.float32)


# ============================================================================ models
def build_model(cfg, n_out):
    import torch.nn as nn
    kind = cfg["selector"]
    if kind == "vit":
        from fusion_vit import FusionSelector
        return FusionSelector(n_out, img=cfg["thumb"], patch=cfg["patch"], dim=cfg["dim"],
                              depth=cfg["depth"], heads=cfg["heads"])
    if kind == "cnn":
        def blk(a, b):
            return nn.Sequential(nn.Conv2d(a, b, 3, padding=1), nn.BatchNorm2d(b), nn.ReLU(), nn.MaxPool2d(2))
        return nn.Sequential(blk(3, 24), blk(24, 48), blk(48, 96), blk(96, 128),
                             nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(128, n_out))
    if kind == "mnv3s":
        try:
            import torchvision
        except ImportError:
            raise SystemExit("the mnv3s arm needs torchvision (in the PC's venv; not on this machine)")
        try:
            m = torchvision.models.mobilenet_v3_small(weights="DEFAULT")
        except Exception as e:                       # no internet for the weights
            raise SystemExit(f"MobileNetV3-Small weights could not be loaded ({e}). "
                             f"Run once with internet, or drop the mnv3s arm.")
        m.classifier[-1] = nn.Linear(m.classifier[-1].in_features, n_out)
        return nn.Sequential(_ImageNetNorm(), m)
    if kind in ("shufflenet", "resnet18"):
        try:
            import torchvision
        except ImportError:
            raise SystemExit(f"the {kind} arm needs torchvision (in the PC's venv; not on this machine)")
        ctor = {"shufflenet": torchvision.models.shufflenet_v2_x0_5, "resnet18": torchvision.models.resnet18}[kind]
        try:
            m = ctor(weights="DEFAULT")
        except Exception as e:                       # no internet for the weights
            raise SystemExit(f"{kind} weights could not be loaded ({e}). Run once with internet, or drop the arm.")
        m.fc = nn.Linear(m.fc.in_features, n_out)
        return nn.Sequential(_ImageNetNorm(), m)
    if kind == "hist_mlp":
        return nn.Sequential(nn.Linear(518, 256), nn.ReLU(), nn.Linear(256, 128), nn.ReLU(),
                             nn.Linear(128, n_out))
    if kind == "linear":
        return nn.Linear(518, n_out)
    raise ValueError(kind)


def _ImageNetNorm():
    import torch
    import torch.nn as nn

    class Norm(nn.Module):
        """The pretrained network expects ImageNet-normalised input."""
        def __init__(self):
            super().__init__()
            self.register_buffer("m", torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1))
            self.register_buffer("s", torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1))

        def forward(self, x):
            return (x - self.m) / self.s
    return Norm()


def n_params(model):
    return int(sum(p.numel() for p in model.parameters()))


# ============================================================================ training
def _targets(cfg, Eq, W):
    """Training target per image, as a float32 array."""
    form, tgt = cfg["formulation"], cfg["target"]
    if form != "select":
        return W.astype(np.float32)
    if tgt == "hard" or cfg["loss"] == "ce":
        return Eq.argmax(1).astype(np.int64)
    if tgt == "soft":
        z = Eq / cfg["temp"]
        z -= z.max(1, keepdims=True)
        p = np.exp(z)
        return (p / p.sum(1, keepdims=True)).astype(np.float32)
    raise ValueError(tgt)


def train(cfg, X, Eq, W, seed, device=None, log=print):
    """Train one selector. X: thumbnails (N,3,s,s) or features (N,F); Eq: quick E (N,K);
    W: oracle weights (N,k). Returns a fitted object with .scores(X) and .meta."""
    kind = cfg["selector"]
    if kind == "knn":
        return KNNSelector(X, Eq, k=5)
    if kind == "gbt":
        return GBTSelector(X, Eq, seed)
    import torch
    import torch.nn.functional as F
    torch.manual_seed(seed)
    np.random.seed(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    n_out = Eq.shape[1] if cfg["formulation"] == "select" else W.shape[1]
    model = build_model(cfg, n_out).to(dev)
    Xt = torch.from_numpy(np.ascontiguousarray(X)).to(dev)
    Y = _targets(cfg, Eq, W)
    Yt = torch.from_numpy(Y).to(dev)
    Et = torch.from_numpy(((Eq - Eq.mean(1, keepdims=True)) /
                           (Eq.std(1, keepdims=True) + 1e-6)).astype(np.float32)).to(dev)
    opt = torch.optim.Adam(model.parameters(), cfg["lr"])
    g = torch.Generator().manual_seed(seed)
    N, bs = len(Xt), cfg["bs"]
    t0 = time.perf_counter()
    for ep in range(cfg["epochs"]):
        model.train()
        perm = torch.randperm(N, generator=g).to(dev)
        for a in range(0, N, bs):
            b = perm[a:a + bs]
            x = Xt[b]
            if cfg.get("aug") == "flips" and x.dim() == 4:
                if torch.rand(1, generator=g).item() < 0.5:
                    x = torch.flip(x, (3,))
                if torch.rand(1, generator=g).item() < 0.5:
                    x = torch.flip(x, (2,))
            out = model(x)
            if cfg["formulation"] != "select":
                pred = torch.softmax(out, 1) if cfg["formulation"] == "reg_softmax" else out
                loss = F.mse_loss(pred, Yt[b])
            elif cfg["loss"] == "ce" or cfg["target"] == "hard":
                loss = F.cross_entropy(out, Yt[b])
            elif cfg["loss"] == "expE":
                loss = -(torch.softmax(out, 1) * Et[b]).sum(1).mean()
            else:
                loss = F.kl_div(F.log_softmax(out, 1), Yt[b], reduction="batchmean")
            opt.zero_grad()
            loss.backward()
            opt.step()
        if (ep + 1) % max(1, cfg["epochs"] // 3) == 0:
            log(f"      epoch {ep + 1}/{cfg['epochs']}  loss {loss.item():.4f}")
    model.eval()
    return TorchFitted(model, cfg, dev, time.perf_counter() - t0)


class TorchFitted:
    def __init__(self, model, cfg, dev, train_s):
        self.model, self.cfg, self.dev = model, cfg, dev
        self.meta = {"params": n_params(model), "train_s": round(train_s, 1), "device": dev}

    def outputs(self, X, bs=256):
        import torch
        outs = []
        with torch.no_grad():
            for a in range(0, len(X), bs):
                x = torch.from_numpy(np.ascontiguousarray(X[a:a + bs])).to(self.dev)
                outs.append(self.model(x).float().cpu().numpy())
        return np.concatenate(outs) if outs else np.zeros((0, 0))

    def cpu_ms(self, x1, reps=100):
        """Median forward time of ONE input on the CPU (1 thread, as on the devices)."""
        import copy
        import torch
        m = copy.deepcopy(self.model).cpu().eval()
        x = torch.from_numpy(np.ascontiguousarray(x1[None]))
        with torch.no_grad():
            for _ in range(10):
                m(x)
            t = []
            for _ in range(reps):
                t0 = time.perf_counter_ns()
                m(x)
                t.append((time.perf_counter_ns() - t0) / 1e6)
        return float(np.median(t))

    def save(self, path):
        import torch
        torch.save({"state_dict": self.model.state_dict(), "cfg": self.cfg, "meta": self.meta}, path)


class KNNSelector:
    def __init__(self, F, Eq, k=5):
        self.F, self.Eq, self.k = np.asarray(F), np.asarray(Eq), k
        self.meta = {"params": 0, "train_s": 0.0, "device": "cpu"}

    def outputs(self, X):
        out = []
        for f in np.asarray(X):
            d = np.abs(self.F - f).sum(1)
            nn_ = np.argpartition(d, self.k)[:self.k]
            out.append(self.Eq[nn_].sum(0))
        return np.array(out)

    def cpu_ms(self, x1, reps=50):
        t = []
        for _ in range(reps):
            t0 = time.perf_counter_ns()
            self.outputs(x1[None])
            t.append((time.perf_counter_ns() - t0) / 1e6)
        return float(np.median(t))

    def save(self, path):
        np.savez_compressed(str(path).replace(".pt", ".npz"), F=self.F, Eq=self.Eq)


class GBTSelector:
    def __init__(self, F, Eq, seed):
        try:
            from sklearn.ensemble import HistGradientBoostingClassifier
        except ImportError:
            raise SystemExit("the gbt arm needs scikit-learn:  image\\Scripts\\python.exe -m pip install scikit-learn")
        y = Eq.argmax(1)
        self.classes = np.unique(y)
        self.K = Eq.shape[1]
        self.m = HistGradientBoostingClassifier(random_state=seed).fit(F, y)
        self.meta = {"params": 0, "train_s": 0.0, "device": "cpu"}

    def outputs(self, X):
        P = self.m.predict_proba(np.asarray(X))
        out = np.full((len(P), self.K), -1e9)
        out[:, self.classes] = P
        return out

    def cpu_ms(self, x1, reps=50):
        t = []
        for _ in range(reps):
            t0 = time.perf_counter_ns()
            self.outputs(x1[None])
            t.append((time.perf_counter_ns() - t0) / 1e6)
        return float(np.median(t))

    def save(self, path):
        import pickle
        with open(str(path).replace(".pt", ".pkl"), "wb") as fh:
            pickle.dump(self.m, fh)


# ============================================================================ inference rules
def project_simplex(v):
    """Euclidean projection of each row onto the probability simplex."""
    v = np.asarray(v, float)
    u = -np.sort(-v, 1)
    css = np.cumsum(u, 1) - 1
    ind = np.arange(1, v.shape[1] + 1)
    cond = u - css / ind > 0
    rho = cond.shape[1] - 1 - np.argmax(cond[:, ::-1], 1)
    theta = css[np.arange(len(v)), rho] / (rho + 1)
    return np.maximum(v - theta[:, None], 0)


def weights_from_outputs(cfg, out, protos):
    """Per-image weighting for the non-lookup rules (D13 regression, D18 blends)."""
    form, rule = cfg["formulation"], cfg["infer"]
    if form == "reg_free":
        return out
    if form == "reg_proj":
        return project_simplex(out)
    if form == "reg_softmax":
        z = out - out.max(1, keepdims=True)
        p = np.exp(z)
        return p / p.sum(1, keepdims=True)
    z = out - out.max(1, keepdims=True)
    p = np.exp(z)
    if rule == "top2":
        top = np.argsort(-out, 1)[:, :2]
        m = np.zeros_like(p)
        np.put_along_axis(m, top, 1.0, 1)
        p = p * m
    p /= p.sum(1, keepdims=True)
    return p @ np.asarray(protos)


# ============================================================================ export
def export_numpy(fitted, protos5, out, provenance_json=""):
    """ViT -> the .npz that pipeline.NumpySelector (PC, laptop, Pi) loads."""
    m = fitted.model.cpu()
    d = {"protos": np.asarray(protos5, np.float32)}
    for k, v in m.state_dict().items():
        d[k] = v.detach().numpy().astype(np.float32)
    d["_meta"] = np.array([len(protos5), m.patch.out_channels, m.patch.kernel_size[0],
                           len(m.enc.layers), fitted.cfg["heads"]], np.int32)
    d["provenance"] = np.array(provenance_json)
    np.savez_compressed(out, **d)
    fitted.model.to(fitted.dev)
    return out
