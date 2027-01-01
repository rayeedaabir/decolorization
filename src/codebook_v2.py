"""codebook_v2.py -- prototype codebooks (the lists of weightings).

A codebook is K cue weightings (prototypes) on the simplex; the selector picks one per
image. Built from the oracle weights of TRAINING images only (per seed), then every
prototype is scored on every image it is needed for: quick E on all images (training
targets), full E / CCPR / CCFR / CCPR-iso on held-out images (what is reported).

Methods (ablation D9; D8 varies K; D10 the BT.709 prototype):
  kmeans     k-means++ initialisation, 10 restarts, best inertia (reference)
  kmedoids   medoids = actual oracle weightings (alternating assignment / medoid update)
  gmm        means of a diagonal Gaussian mixture (EM, numpy; no scikit-learn needed)
  facility   E-weighted greedy coverage: from 256 candidate weightings, repeatedly add the
             one that most raises the training images' best quick E (facility location)
  grid       uniform: farthest-point sampling of a simplex lattice, starting at BT.709
  lu66       Lu et al. grid: R,G,B weights in steps of 0.1 summing to 1 (66 points;
             BT.709 is not on it, so it is not added)
BT.709 is prototype 0 unless --no-bt709 (D10). --drop-nearest-bt709 removes the prototype
closest to BT.709 (a row of D10).

Command line (for inspecting one codebook; ablate.py builds them itself):
    python src/codebook_v2.py --k 16 --method kmeans --seed 0
"""
import sys
import m2setup
if __name__ == "__main__":
    PLAN = m2setup.setup(sys.argv, gpu=False)

import argparse                                   # noqa: E402
import time                                       # noqa: E402
import numpy as np                                # noqa: E402

import m2common as mc                             # noqa: E402
import paths                                      # noqa: E402

METHODS = ("kmeans", "kmedoids", "gmm", "facility", "grid", "lu66")


def _simplex(P):
    P = np.clip(np.asarray(P, float), 0, None)
    s = P.sum(1, keepdims=True)
    s[s < 1e-12] = 1.0
    return P / s


def _kpp(X, k, rng):
    """k-means++ seeding."""
    C = [X[rng.integers(len(X))]]
    d = ((X - C[0]) ** 2).sum(1)
    for _ in range(1, k):
        p = d / d.sum() if d.sum() > 0 else np.full(len(X), 1 / len(X))
        C.append(X[rng.choice(len(X), p=p)])
        d = np.minimum(d, ((X - C[-1]) ** 2).sum(1))
    return np.array(C)


def kmeans(X, k, seed=0, n_init=10, iters=100):
    rng = np.random.default_rng(seed)
    best, best_in = None, np.inf
    for _ in range(n_init):
        C = _kpp(X, k, rng)
        for _ in range(iters):
            lab = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)
            C2 = np.array([X[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
            if np.allclose(C2, C):
                break
            C = C2
        inertia = ((X - C[((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)]) ** 2).sum()
        if inertia < best_in:
            best, best_in = C, inertia
    return best


def kmedoids(X, k, seed=0, n_init=5, iters=50):
    rng = np.random.default_rng(seed)
    D = np.abs(X[:, None] - X[None]).sum(-1)               # L1 between weightings
    best, best_cost = None, np.inf
    for _ in range(n_init):
        C = _kpp(X, k, rng)
        med = np.array([np.abs(X - c).sum(1).argmin() for c in C])
        for _ in range(iters):
            lab = D[:, med].argmin(1)
            new = med.copy()
            for j in range(k):
                m = np.where(lab == j)[0]
                if len(m):
                    new[j] = m[D[np.ix_(m, m)].sum(1).argmin()]
            if np.array_equal(new, med):
                break
            med = new
        cost = D[:, med].min(1).sum()
        if cost < best_cost:
            best, best_cost = X[med], cost
    return best


def gmm_means(X, k, seed=0, iters=200, reg=1e-4):
    rng = np.random.default_rng(seed)
    mu = kmeans(X, k, seed, n_init=3)
    var = np.tile(X.var(0) + reg, (k, 1))
    pi = np.full(k, 1.0 / k)
    for _ in range(iters):
        ll = (-0.5 * (((X[:, None] - mu[None]) ** 2) / var[None] + np.log(2 * np.pi * var[None])).sum(-1)
              + np.log(pi[None]))
        ll -= ll.max(1, keepdims=True)
        R = np.exp(ll)
        R /= R.sum(1, keepdims=True)
        nk = R.sum(0) + 1e-12
        mu2 = (R.T @ X) / nk[:, None]
        var = (R.T @ X ** 2) / nk[:, None] - mu2 ** 2 + reg
        pi = nk / nk.sum()
        if np.allclose(mu2, mu, atol=1e-7):
            mu = mu2
            break
        mu = mu2
    del rng
    return mu


def lattice(dim, steps):
    """All points of the simplex lattice {i/steps} in `dim` dimensions."""
    out = []

    def rec(prefix, left):
        if len(prefix) == dim - 1:
            out.append(prefix + [left])
            return
        for i in range(left + 1):
            rec(prefix + [i], left - i)
    rec([], steps)
    return np.array(out, float) / steps


def grid_fps(dim, k, start, steps=12):
    """k points spread evenly over the simplex: farthest-point sampling (L1) from `start`."""
    L = lattice(dim, steps)
    chosen = [np.asarray(start, float)]
    d = np.abs(L - chosen[0]).sum(1)
    while len(chosen) < k:
        j = int(d.argmax())
        chosen.append(L[j])
        d = np.minimum(d, np.abs(L - L[j]).sum(1))
    return np.array(chosen)


def lu66(cues):
    P = []
    for r in range(11):
        for g in range(11 - r):
            b = 10 - r - g
            w = np.zeros(len(cues))
            w[cues.index("R")], w[cues.index("G")], w[cues.index("B")] = r / 10, g / 10, b / 10
            P.append(w)
    return np.array(P)


def facility(W_fit, k, cues, pool, idx_fit, bt, seed=0, workers=1, n_cand=256):
    """Greedy facility location on the training images' quick E."""
    rng = np.random.default_rng(seed)
    cand = _kpp(W_fit, min(n_cand, len(W_fit)), rng)
    cand = _simplex(cand)
    S = mc.score_protos(pool, cues, np.vstack([bt[None], cand]), idx_fit, [], workers, "facility")
    E = S["E_quick"][idx_fit]                               # (n_fit, 1 + n_cand)
    cover = E[:, 0].copy()                                  # BT.709 always present
    chosen = []
    for _ in range(k):
        gain = np.maximum(E[:, 1:], cover[:, None]).sum(0) - cover.sum()
        gain[chosen] = -np.inf
        j = int(gain.argmax())
        chosen.append(j)
        cover = np.maximum(cover, E[:, 1 + j])
    return cand[chosen]


def fit(W_fit, cues, method="kmeans", K=16, seed=0, bt709=True, drop_nearest=False,
        pool=None, idx_fit=None, workers=1, constraint="simplex"):
    """Return (K', len(cues)) prototypes on the simplex; BT.709 first when bt709=True."""
    bt = mc.bt709_weights(cues)
    if method == "lu66":
        return lu66(cues)
    k = K - 1 if bt709 else K
    if method == "kmeans":
        P = kmeans(W_fit, k, seed)
    elif method == "kmedoids":
        P = kmedoids(W_fit, k, seed)
    elif method == "gmm":
        P = gmm_means(W_fit, k, seed)
    elif method == "facility":
        P = facility(W_fit, k, cues, pool, idx_fit, bt, seed, workers)
    elif method == "grid":
        P = grid_fps(len(cues), K, bt)[1:] if bt709 else grid_fps(len(cues), K, bt)
    else:
        raise ValueError(f"unknown method {method}; choose from {METHODS}")
    P = mc.project(P, constraint)
    protos = np.vstack([bt[None], P]) if bt709 else P
    if drop_nearest:
        d = np.abs(protos - bt).sum(1)
        d[0] = np.inf if bt709 else d[0]
        protos = np.delete(protos, int(d.argmin()), axis=0)
    return protos


def stats(protos):
    P = np.asarray(protos)
    D = np.abs(P[:, None] - P[None]).sum(-1)
    iu = np.triu_indices(len(P), 1)
    d = D[iu] if len(iu[0]) else np.array([np.nan])
    return {"K": len(P), "min_L1": float(d.min()), "median_L1": float(np.median(d)),
            "max_L1": float(d.max())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cues", default="R,G,B,CHROMA")
    ap.add_argument("--targets", default=None)
    ap.add_argument("--method", default="kmeans", choices=METHODS)
    ap.add_argument("--k", type=int, default=16, help="total prototypes, BT.709 included")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--split", default="dev", help="dev (fit on the seed's 75 %%) or all")
    ap.add_argument("--no-bt709", action="store_true")
    ap.add_argument("--drop-nearest-bt709", action="store_true")
    ap.add_argument("--workers", default="auto")
    a = ap.parse_args()
    cues = mc.parse_cues(a.cues)
    pool = mc.dev_pool(PLAN.workers)
    T = mc.load_targets(a.targets or mc.default_targets(cues), pool, cues)
    tr, te = mc.make_split(a.split, pool.src, a.seed)
    t0 = time.perf_counter()
    P = fit(T["W"][tr], cues, a.method, a.k, a.seed, not a.no_bt709, a.drop_nearest_bt709,
            pool, tr, PLAN.workers)
    print(f"{len(P)} prototypes over {'+'.join(cues)} ({a.method}, seed {a.seed}, "
          f"{time.perf_counter() - t0:.1f} s); spread {stats(P)}")
    np.set_printoptions(precision=3, suppress=True)
    print(P)
    S = mc.score_protos(pool, cues, P, tr, te, PLAN.workers)
    if len(te):
        best = np.nanmax(S["E"][te], 1)
        print(f"held-out ({len(te)}): BT.709 E {np.nanmean(S['E'][te, 0]):.4f}   "
              f"ceiling E {best.mean():.4f}   oracle E {T['E_oracle'][te].mean():.4f}")
    out = paths.ensure(paths.CODEBOOKS) / f"cb_{mc.cue_tag(cues)}_{a.method}_k{len(P)}_s{a.seed}_{a.split}.npz"
    np.savez_compressed(out, protos=P, cues=np.array(cues), **S)
    print(f"wrote {paths.rel(out)}")


if __name__ == "__main__":
    main()
