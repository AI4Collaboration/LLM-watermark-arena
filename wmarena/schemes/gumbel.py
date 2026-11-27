"""Gumbel-max / Aaronson distortion-free watermark.

Sampling: at position t, seed a PRNG with HMAC(key, preceding context window) and
draw u_i ~ U(0,1) per vocab item (via gumbel trick). Choose

    x_t = argmax_i  log u_i / p_i  (equivalently argmax of gumbel-perturbed log-probs)

which samples exactly from p (distortion-free) while coupling the choice to the key.

Detection: for each position compute u = u_t(x_t), the key-derived uniform of the
token that actually appears. Under H0 (unwatermarked text) u ~ U(0,1) so
-ln(1-u) ~ Exp(1) and S = sum over positions is Gamma(T,1) with mean T, var T:

    z = (S - T) / sqrt(T)
"""
import hashlib
import numpy as np


def _seed(key: bytes, context: tuple) -> int:
    h = hashlib.sha256(key + b"|" + ",".join(str(t) for t in context).encode()).digest()
    return int.from_bytes(h[:8], "big")


def key_uniforms(context: tuple, key: bytes, vocab_size: int) -> np.ndarray:
    """Key-derived uniform vector over the vocab for one position."""
    rng = np.random.RandomState(_seed(key, context) % (2**32))
    # Avoid exact 0/1 for numerical safety downstream.
    return rng.uniform(1e-12, 1 - 1e-12, size=vocab_size).astype(np.float64)


def sample_token(probs: np.ndarray, context: tuple, key: bytes) -> int:
    """Gumbel-max sample coupled to the key. probs must sum to 1."""
    u = key_uniforms(context, key, probs.shape[0])
    scores = np.log(u) - np.log(probs + 1e-300)  # argmax == argmax log u / p
    return int(np.argmax(scores))


def z_score(token_ids: list, key: bytes, vocab_size: int, context_width: int = 4) -> float:
    n = len(token_ids)
    if n <= context_width:
        return 0.0
    total = 0.0
    count = 0
    for t in range(context_width, n):
        ctx = tuple(token_ids[t - context_width:t])
        u = key_uniforms(ctx, key, vocab_size)
        r = u[token_ids[t]]
        total += -np.log(1.0 - r)
        count += 1
    if count == 0:
        return 0.0
    return (total - count) / (count ** 0.5)
