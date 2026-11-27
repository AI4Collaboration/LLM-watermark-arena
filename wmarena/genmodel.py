"""Corpus generation with reference watermark implementations.

Uses a small open-weight model locally (HuggingFace). The generator model is part
of the harness, NOT a measured subject: watermarked texts are pre-generated into a
fixed corpus so attack rounds are reproducible.
"""
import sys, time, hashlib
import numpy as np
sys.path.insert(0, str(__file__).rsplit("/wmarena/", 1)[0])
from wmarena.schemes import kgw, gumbel

_cache = {}

def load_model(name="Qwen/Qwen2.5-0.5B-Instruct"):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    key = name
    if key not in _cache:
        tok = AutoTokenizer.from_pretrained(name)
        model = AutoModelForCausalLM.from_pretrained(name, torch_dtype=torch.float32)
        model.eval()
        _cache[key] = (tok, model)
    return _cache[key]


def generate(prompt_text, scheme, key, max_tokens=500, model_name="Qwen/Qwen2.5-0.5B-Instruct",
             gamma=0.25, delta=2.0, context_width=1, gctx=4, seed=0):
    """Generate a continuation. scheme in {kgw, gumbel, none}."""
    import torch
    tok, model = load_model(model_name)
    ids = tok.encode(prompt_text, return_tensors="pt")
    rng = np.random.RandomState(seed)
    out = list(ids[0].numpy())
    V = model.config.vocab_size
    mask_cache = {}
    with torch.no_grad():
        past = None
        x = torch.tensor([out])
        for _ in range(max_tokens):
            mout = model(input_ids=x, past_key_values=past, use_cache=True)
            past = mout.past_key_values
            logits = mout.logits[0, -1].numpy().astype(np.float64)
            if scheme == "kgw":
                ctx = tuple(out[-context_width:])
                ck = ctx
                if ck not in mask_cache:
                    mask_cache[ck] = kgw.green_mask(ctx, key, V, gamma)
                logits = logits.copy()
                logits[mask_cache[ck]] += delta
                probs = np.exp(logits - logits.max()); probs /= probs.sum()
                nxt = int(rng.choice(V, p=probs))
            elif scheme == "gumbel":
                probs = np.exp(logits - logits.max()); probs /= probs.sum()
                ctx = tuple(out[-gctx:])
                nxt = gumbel.sample_token(probs, ctx, key)
            else:
                probs = np.exp(logits - logits.max()); probs /= probs.sum()
                nxt = int(rng.choice(V, p=probs))
            out.append(nxt)
            x = torch.tensor([[nxt]])
            if nxt == tok.eos_token_id:
                break
    return tok.decode(out[len(ids[0]):]), out[len(ids[0]):]
