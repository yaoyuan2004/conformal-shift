"""Vectorized split-conformal helpers shared by Stages 10-12.

Score definitions match notebooks/03_conformal_methods.ipynb exactly; Stage 10
asserts that they reproduce the saved Stage 5-8 metrics.
"""

from pathlib import Path
import math
import pickle

import numpy as np

MODELS = ("standard_resnet18", "augmix_resnet18")
METHODS = ("LAC", "APS", "RAPS")
CORRUPTIONS = ("gaussian_noise", "defocus_blur", "brightness")
SEVERITIES = (1, 3, 5)
CONDITIONS = ("clean",) + tuple(f"{c}_severity_{s}" for c in CORRUPTIONS for s in SEVERITIES)
CLASS_NAMES = ("airplane", "automobile", "bird", "cat", "deer",
               "dog", "frog", "horse", "ship", "truck")
N_TEST, N_CAL, N_CLASS = 10_000, 5_000, 10
ALPHA, RAPS_LAMBDA, RAPS_K_REG = 0.10, 0.02, 1


def project_root():
    here = Path.cwd().resolve()
    return here.parent if here.name == "notebooks" else here


def load_labels(root):
    with (root / "data/raw/cifar-10-batches-py/test_batch").open("rb") as f:
        return np.asarray(pickle.load(f, encoding="bytes")[b"labels"], dtype=np.int64)


def load_caches(root):
    """Return probabilities and logits for the 20 audited Stage 4 caches."""
    labels, probs, logits = load_labels(root), {}, {}
    for model in MODELS:
        for cond in CONDITIONS:
            name = "clean_test" if cond == "clean" else cond
            path = root / f"cached_outputs/stage4_predictions/{model}/{name}.npz"
            with np.load(path, allow_pickle=False) as z:
                if not np.array_equal(z["labels"], labels):
                    raise ValueError(f"Label mismatch in {path}")
                probs[model, cond], logits[model, cond] = z["probabilities"], z["logits"]
    return labels, probs, logits


def load_uniforms(root):
    return np.load(root / "results/aps_randomization_uniforms_seed2026.npy", allow_pickle=False)


# ---------------------------------------------------------------- scores
def lac_scores(p):
    """s(x, y) = 1 - p_y(x) for every candidate label."""
    return (1.0 - np.asarray(p)).astype(np.float64)


def raps_scores(p, u, lam=RAPS_LAMBDA, k_reg=RAPS_K_REG):
    """Randomized cumulative mass down to y, plus lam * (rank - k_reg)+. lam = 0 is APS."""
    p = np.asarray(p, dtype=np.float64)
    order = np.argsort(-p, axis=1, kind="stable")
    sp = np.take_along_axis(p, order, axis=1)
    ranks = np.arange(1, p.shape[1] + 1)
    s = np.cumsum(sp, axis=1) - sp + u[:, None] * sp + lam * np.maximum(ranks - k_reg, 0)
    out = np.empty_like(s)
    np.put_along_axis(out, order, s, axis=1)
    return out


def score_matrix(method, p, u, lam=RAPS_LAMBDA, k_reg=RAPS_K_REG):
    if method == "LAC":
        return lac_scores(p)
    return raps_scores(p, u, 0.0 if method == "APS" else lam, k_reg)


# ------------------------------------------------------------ thresholds
def conformal_quantile(scores, alpha=ALPHA):
    """k-th smallest score with k = ceil((n + 1)(1 - alpha)); +inf if k > n."""
    n = len(scores)
    k = math.ceil((n + 1) * (1 - alpha) - 1e-9)
    return float(np.partition(scores, k - 1)[k - 1]) if k <= n else math.inf


def class_thresholds(true_scores, labels, alpha=ALPHA):
    """One threshold per class from that class's calibration scores (Mondrian)."""
    return np.array([conformal_quantile(true_scores[labels == c], alpha) for c in range(N_CLASS)])


def weighted_quantile(scores, weights, test_weights, alpha=ALPHA):
    """Weighted conformal threshold for each test weight (mass at +inf included)."""
    order = np.argsort(scores)
    s, cum = scores[order], np.cumsum(weights[order])
    target = (1 - alpha) * (cum[-1] + np.asarray(test_weights, dtype=np.float64))
    idx = np.searchsorted(cum, target - 1e-9 * cum[-1], side="left")
    return np.where(idx < len(s), s[np.minimum(idx, len(s) - 1)], np.inf)


# --------------------------------------------------------------- metrics
def set_metrics(member, labels):
    size = member.sum(1)
    return {
        "coverage": float(member[np.arange(len(labels)), labels].mean()),
        "set_size": float(size.mean()),
        "empty": float((size == 0).mean()),
        "single": float((size == 1).mean()),
        "multi": float((size >= 2).mean()),
    }


def per_class(member, labels):
    """Class-conditional coverage and mean set size, each of shape (10,)."""
    hit = member[np.arange(len(labels)), labels]
    size = member.sum(1)
    n = np.bincount(labels, minlength=N_CLASS)
    return (np.bincount(labels, hit, N_CLASS) / n, np.bincount(labels, size, N_CLASS) / n)


def random_split(seed, n=N_TEST, n_cal=N_CAL):
    perm = np.random.default_rng(seed).permutation(n)
    return perm[:n_cal], perm[n_cal:]


# ----------------------------------------------------------- label shift
PAIRS = [(a, b) for a in range(N_CLASS) for b in range(a + 1, N_CLASS)]
PAIR_MASS = {"mild": 0.30, "moderate": 0.40, "severe": 0.60}


def pair_prior(pair, mass):
    pi = np.full(N_CLASS, (1 - mass) / (N_CLASS - 2))
    pi[list(pair)] = mass / 2
    return pi


def bbse_weights(pred_cal, y_cal, pred_target):
    """Black-box shift estimation: solve C w = mu from unlabeled target predictions."""
    C = np.zeros((N_CLASS, N_CLASS))
    np.add.at(C, (pred_cal, y_cal), 1 / len(y_cal))
    mu = np.bincount(pred_target, minlength=N_CLASS) / len(pred_target)
    w = np.clip(np.linalg.solve(C, mu), 0, None)
    prior = np.bincount(y_cal, minlength=N_CLASS) / len(y_cal)
    return w / (w @ prior)
