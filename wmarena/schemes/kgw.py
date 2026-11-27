"""KGW green-list watermark (Kirchenbauer et al. 2023).

At each position t the previous `context_width` tokens plus the secret key seed a
PRNG that partitions the vocabulary into a green list (fraction gamma) and red list.
Embedding adds `delta` to green logits. Detection counts green tokens and computes

    z = (G - gamma * T) / sqrt(T * gamma * (1 - gamma))

Both embedding and detection use the same `green_mask` so any scheme parameter
change stays consistent.
"""
import hashlib
import numpy as np


def _seed(key: bytes, context: tuple) -> int:
    h = hashlib.sha256(key + b"|" + ",".join(str(t) for t in context).encode()).digest()
    return int.from_bytes(h[:8], "big")


def green_mask(context: tuple, key: bytes, vocab_size: int, gamma: float) -> np.ndarray:
    """Boolean mask over the vocabulary: True = green for this context."""
    rng = np.random.RandomState(_seed(key, context) % (2**32))
    perm = rng.permutation(vocab_size)
    mask = np.zeros(vocab_size, dtype=bool)
    mask[perm[: int(round(gamma * vocab_size))]] = True
    return mask


def embed_logits(logits: np.ndarray, context: tuple, key: bytes,
                 gamma: float, delta: float) -> np.ndarray:
    """Add delta to green-listed logits. logits: 1-D float array over vocab."""
    mask = green_mask(context, key, logits.shape[0], gamma)
    out = logits.copy()
    out[mask] += delta
    return out


def green_hits(token_ids: list, key: bytes, gamma: float, vocab_size: int,
               context_width: int = 1) -> tuple:
    """Return (hits, total) over positions where context is fully available."""
    hits = 0
    total = 0
    for t in range(context_width, len(token_ids)):
        ctx = tuple(token_ids[t - context_width:t])
        mask = green_mask(ctx, key, vocab_size, gamma)
        total += 1
        if mask[token_ids[t]]:
            hits += 1
    return hits, total


def z_score(token_ids: list, key: bytes, gamma: float, vocab_size: int,
            context_width: int = 1) -> float:
    hits, total = green_hits(token_ids, key, gamma, vocab_size, context_width)
    if total == 0:
        return 0.0
    return (hits - gamma * total) / max(1e-9, (total * gamma * (1 - gamma)) ** 0.5)
