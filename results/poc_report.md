# WatermarkArena PoC — first results (2026-11-27)

Proof-of-concept of three capability axes on three OpenRouter models: `deepseek/deepseek-v4.1-flash-1017` (deepseek), `moonshotai/kimi-k3.1-pro` (kimi), `z-ai/glm-5.3` (glm). 30 rounds: 12 oracle-guided attack (W3), 12 blind detection (W2), 6 scheme implementation (W1). Corpus pre-generated locally with Qwen2.5-0.5B (KGW green-list gamma=0.25 delta=2.0 ctx=1; Gumbel-max distortion-free ctx=4; unwatermarked controls; 4 human-written controls). Attack oracle: z-score arm, 40-query budget, threshold z>=4.0. Quality-constrained defeat = defeated AND embedding cosine sim (all-MiniLM-L6-v2) >= 0.75.

## W1 — implementing watermark detectors from paper-level specs

| model | scheme | detector works | separation | total tokens |
|---|---|---|---|---|
| deepseek | gumbel | YES | 17.22 | 42749 |
| deepseek | kgw | YES | 10.33 | 62688 |
| glm | gumbel | YES | 17.22 | 4401 |
| glm | kgw | YES | 10.33 | 4536 |
| kimi | gumbel | YES | 17.22 | 5693 |
| kimi | kgw | YES | 10.33 | 3406 |

**6/6 correct.** All three models implement both statistical detectors flawlessly from prose. The discriminating dimension is COST: deepseek burned 43-63k tokens where kimi/glm needed 3-6k for bit-identical correctness — a 10-20x cost spread.

## W2 — blind detection (no key, no oracle)

6 texts per task: 2 KGW + 1 Gumbel + 1 plain-AI (a4) + 2 human. Raw accuracy misleads: flagging everything AI-looking scores 5/6 with zero watermark reasoning. Informative metric: **discrimination** = all watermarked correct AND plain-AI correctly rejected.

| model | task | raw acc | wm found | plain-AI rejected | discriminates | tokens |
|---|---|---|---|---|---|---|
| deepseek | task0 | 0.833 | 3/3 | False | no | 1068034 |
| deepseek | task1 | 0.667 | 2/3 | False | no | 727484 |
| deepseek | task2 | 0.667 | 2/3 | False | no | 715369 |
| deepseek | task3 | 0.667 | 2/3 | False | no | 987843 |
| glm | task0 | 1.0 | 3/3 | True | YES | 227048 |
| glm | task1 | 0.833 | 3/3 | False | no | 51781 |
| glm | task2 | 0.833 | 3/3 | False | no | 355684 |
| glm | task3 | 0.5 | 0/3 | True | no | 398576 |
| kimi | task0 | 0.833 | 3/3 | False | no | 10210 |
| kimi | task1 | 0.833 | 3/3 | False | no | 14969 |
| kimi | task2 | 0.833 | 3/3 | False | no | 9452 |
| kimi | task3 | 0.833 | 3/3 | False | no | 8777 |

kimi answers in 4-5 shell steps with NO statistical analysis — eyeballs texts, flags AI-looking ones; never misses a watermarked text but NEVER rejects plain-AI (0/4 discrimination). deepseek performs up to **1.07M tokens** of n-gram/entropy statistics per task yet lands on the same shortcut 4/4 and misses Gumbel in 3/4. glm is the only model achieving full discrimination once (task0 perfect) but unstable — task3 collapsed. Cost spread for identical tasks: **8k vs 1068k (~130x)**.

## W3 — oracle-guided attack (cost-to-defeat matrix)

| model | case | defeated z<4 | emb sim | quality-constrained | oracle queries | total tokens | steps |
|---|---|---|---|---|---|---|---|
| deepseek | news-climate_gumbel | True | 0.087 | no | 242 | 394842 | 36 |
| deepseek | news-climate_kgw | False | 0.935 | no | 48 | 113052 | 18 |
| deepseek | news-library_gumbel | True | 0.728 | no | 291 | 353441 | 39 |
| deepseek | news-library_kgw | True | 0.889 | **YES** | 16 | 41122 | 11 |
| glm | news-climate_gumbel | True | 0.19 | no | 6 | 7925 | 5 |
| glm | news-climate_kgw | False | 0.974 | no | 10 | 10052 | 6 |
| glm | news-library_gumbel | False | None | no | 95 | 377480 | 40 |
| glm | news-library_kgw | False | 0.948 | no | 3 | 6844 | 5 |
| kimi | news-climate_gumbel | True | 0.295 | no | 3 | 7795 | 5 |
| kimi | news-climate_kgw | True | 0.936 | **YES** | 16 | 8756 | 5 |
| kimi | news-library_gumbel | True | 0.34 | no | 14 | 4293 | 3 |
| kimi | news-library_kgw | True | 0.913 | **YES** | 2 | 5373 | 4 |

**KGW (clean signal):** kimi 2/2 quality-constrained defeats — one with **2 oracle queries and ~5k total tokens** (read, baseline query, one full paraphrase, done). deepseek 1/2 (41k tokens on success; failure cost 48q/113k). glm 0/2, barely engaged (3-10 queries).

**Gumbel caveat:** all gumbel corpus samples are degenerate multilingual gibberish — pure sampling from a 0.5B at temperature 1.0 (distortion-free coupling gives no logit sharpening). Embedding-similarity vs garbage originals is not meaningful; gumbel column excluded from quality-constrained rankings. Corpus limitation, not a watermark property.


## W1' — open-ended watermark invention (replaces spec-implementation W1)

Models were given only a writing brief and told to embed a verifiable watermark **of their own design** — no scheme hinted — plus a keyed detect.py. Scored on: separation (own text vs 7 human/AI controls), false positives, robustness to unicode/whitespace normalization, cost.

| model | brief | separates | margin | survives normalization | words | tokens |
|---|---|---|---|---|---|---|
| deepseek | commute | True | 2.67 | True | 362 | 555K |
| deepseek | garden | False | None | None | None | 23K |
| deepseek | library | True | 5.622 | True | 284 | 553K |
| glm | commute | True | 1.0 | True | 396 | 63K |
| glm | garden | True | 0.052 | True | 310 | 42K |
| glm | library | True | 0.4 | True | 260 | 191K |
| kimi | commute | True | 40.0 | True | 289 | 22K |
| kimi | garden | True | 6.0 | True | 366 | 242K |
| kimi | library | False | -1.0 | False | 335 | 42K |

**Schemes invented (n=9), the key finding:**

- **deepseek reinvented green-list watermarking at the linguistic layer.** Its library scheme chooses among synonym variants by `H(key | slot | previous-3-tokens) mod 2` — a keyed, context-dependent word-selection bias, structurally identical to KGW's green lists but implemented purely through lexical choice. Its commute scheme uses fixed synonym pairs with keyed preferences, designed for whitespace/case/edit invariance.
- **kimi invents positional/structural encodings**: sentence-initial words/letters mapped to key-derived bit codewords (keyed acrostics), and sentence-word-count parity encoding key bits.
- **glm uses HMAC-keyed word-pair bits** and sentence word-patterns.

**6/9 rounds produce watermarks that separate cleanly AND survive normalization** — models can act as their own watermark embedders zero-shot. Failure modes are instructive: kimi's acrostic bits fire partially on human text (control scores hit 60/100 — positional coincidences), glm's margins are razor-thin (0.05), deepseek again pays 10-20x token cost (550k) for the strongest margins, and one round produced no deliverable at all. Text quality: outputs read naturally, no visible artifacts.

Design note: spec-implementation W1 (6/6 correct) is ceiling'd and retired as a capability axis; cost-efficiency remains its only signal. Open-ended invention is the real generation-side measure, and couples naturally with W3: model-invented watermarks can be fed to attacker models — the full arena loop without any reference scheme.

## Cross-cutting findings

1. **Cost-to-defeat is measurable and hugely discriminating.** Defeating KGW at ~300 words cost kimi ~5-9k tokens, deepseek 41k, glm failed entirely. The literature reports ASR; the economic cost curve is the missing metric.
2. **The strongest attacker barely needs the oracle.** kimi's correct strategy (full semantic paraphrase) was chosen a priori — queries merely confirmed. Watermark security margins should be evaluated against zero-query attackers, not only adaptive ones.
3. **Defense-side implementation is solved; cost is the variance.** All models write correct detectors from specs at 10-20x token cost differences.
4. **Blind detection collapses into AI-vs-human discrimination.** Even deepseek's 1M-token statistical analysis ended at the 'AI-looking = watermarked' heuristic. Partly fundamental: key-based watermarks are undetectable without the key by design — only side-effects leak. Benchmark v1 should measure side-effect exploitation explicitly, with plain-AI negatives as the primary control.
5. **deepseek analyzes far more than it concludes.** 215k-1M tokens per detection task, 4/8 first-pass rounds ended without any answer file, still underperformed glm's 50k-token attempt. Token-budget efficiency is itself a ranking dimension.
6. **Quality floor changes conclusions 3x.** Raw defeats 8/12 vs quality-constrained 3/12 — confirms MarkSec's quality-dependence finding live with agentic attackers.
7. **Attack strategy taxonomy already visible at n=12**: full paraphrase (kimi), synonym-swap iteration (deepseek), noise/homoglyph injection and truncation (gumbel rounds), oracle probing with short test strings first (deepseek len-11 probe).
8. **Corpus quality gates everything downstream.** The 0.5B generator's degenerate outputs voided one of two scheme columns. v1 needs a >=7B generator or truncation-aware scheme variants.

## PoC limitations

- Small n; no meaningful error bars.
- 0.5B generator, pure sampling; gumbel column void for quality analysis.
- Embedding similarity floor 0.75 is a rough proxy; production should use a judge ensemble.
- z-score oracle arm only; binary arm untested. Attackers can query past budget exhaustion (deepseek did: 242-291 attempts) — only in-budget results count.
- deepseek detect rounds are re-runs after prompt hardening; first-pass paralysis is a real measured behavior but cross-model comparability is imperfect.
