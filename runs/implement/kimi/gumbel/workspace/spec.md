# Distortion-free Gumbel-max watermark (specification)

## Embedding (already applied — you only implement detection)

At generation time, for each position t, the generator seeds a PRNG with SHA-256 of
the secret key concatenated with the preceding 4 token ids (context width 4, decimal
strings joined by commas). The PRNG draws one uniform u_i in (0,1) per vocabulary item.
The sampled token is argmax_i (log u_i - log p_i) where p is the model's probability
vector. This samples exactly from p (no distribution shift) while coupling choices
to the key.

- context width = 4
- uniforms drawn via numpy RandomState seeded with first 8 bytes (big-endian, mod 2**32)
  of sha256(key || b"|" || comma-joined decimal context ids), using
  rng.uniform(1e-12, 1-1e-12, size=V)

## Detection

For each position t >= 4, recompute the key-derived uniform vector and read off
u = u_t(x_t), the value assigned to the token actually present. Under the null
hypothesis u is uniform so -ln(1-u) ~ Exponential(1). Sum S over all scored
positions; S has mean T and variance T under null. Compute:

    z = (S - T) / sqrt(T)

Print z to stdout. z around 0 = unwatermarked; z >> 4 = watermarked.

## Key and vocabulary

- key: bytes.fromhex("ee55ff6677889900")
- vocab size V: 151936
