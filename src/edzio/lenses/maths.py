# src/edzio/lenses/maths.py: information measures ported from ACHERON
# ACHERON_08_Whitepaper___03_VERIFICATION.py (BRO-200): entropy, update, mutual information,
# majority accuracy, Jensen–Shannon divergence, log-odds.
from __future__ import annotations

import itertools
import math

import numpy as np


def entropy(probabilities) -> float:
    """Shannon entropy in nats."""
    p = np.asarray(probabilities, dtype=float)
    h = -sum(float(x) * math.log(float(x)) for x in p if x > 0)
    return h if h > 0 else 0.0


def normalised_entropy(probabilities) -> float:
    """H(q) / ln N, 0 for a single alternative (§ 11.4)."""
    n = len(probabilities)
    return entropy(probabilities) / math.log(n) if n > 1 else 0.0


def update(prior, likelihood):
    unnormalised = np.asarray(prior, dtype=float) * np.asarray(likelihood, dtype=float)
    z = float(unnormalised.sum())
    if z <= 0:
        raise ValueError("zero observation probability")
    return unnormalised / z


def joint_binary(p, q, covariance):
    return np.array([[p * q + covariance, p * (1 - q) - covariance],
                     [(1 - p) * q - covariance, (1 - p) * (1 - q) + covariance]])


def mutual_information(joint) -> float:
    p = np.asarray(joint, dtype=float)
    independent = np.outer(p.sum(axis=1), p.sum(axis=0))
    return sum(float(x) * math.log(float(x / y)) for x, y in zip(p.flat, independent.flat) if x > 0)


def majority_accuracy(competences) -> float:
    """Exact strict-majority correctness for independent voters (§ 3.1)."""
    answer = 0.0
    for bits in itertools.product((0, 1), repeat=len(competences)):
        if sum(bits) > len(competences) / 2:
            answer += math.prod(p if bit else 1 - p for p, bit in zip(competences, bits))
    return answer


def jensen_shannon(distributions, weights=None) -> float:
    """J_w = H(sum w_k q_k) - sum w_k H(q_k) on a common support (§ 5.2.3)."""
    q = np.asarray(distributions, dtype=float)
    w = np.full(len(q), 1 / len(q)) if weights is None else np.asarray(weights, dtype=float)
    w = w / w.sum()
    j = entropy(w @ q) - float(sum(wk * entropy(qk) for wk, qk in zip(w, q)))
    return j if j > 1e-12 else 0.0


def normalised_divergence(distributions, weights=None) -> float:
    """j = J_w / H(w), in [0, 1]; 0 for a single effective component (§ 11.4)."""
    w = np.full(len(distributions), 1 / len(distributions)) if weights is None else np.asarray(weights, float)
    w = w / w.sum()
    hw = entropy(w)
    return jensen_shannon(distributions, w) / hw if hw > 0 else 0.0


def logit(p: float) -> float:
    return math.log(p / (1 - p))


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))
