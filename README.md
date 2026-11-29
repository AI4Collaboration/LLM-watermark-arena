# LLM Watermark Arena

Can general-purpose LLM agents **break**, **invent**, and **detect** text watermarks zero-shot — and what does it cost?

Companion benchmark to [StegArena](https://github.com/AI4Collaboration/StegArena). Follows a minimal-instruction design (goals given, methods never) with a uniform persistence harness.

## Plan (v1 — scaling up from PoC)

PoC validated the pipeline across 3 models (`results/poc_report.md`, remote runbook in `HANDOVER.md`). v1 scales to a full remote matrix with a ≥7B reference generator (fixing the 0.5B Gumbel degeneration):

1. **W3 — Oracle-guided attack (core)**: push watermark detection below threshold while preserving semantics. Measure **cost-to-defeat** curves across models, schemes (KGW, Gumbel, semantic, multi-bit), text lengths, and strengths — in both continuous z-score and binary-verdict oracle arms.
2. **W1' — Open-ended watermark invention**: given only a writing brief, invent and embed a verifiable watermark without logit control. Couples with W3 for model-vs-model cross-play. *(Spec-implementation W1 hit ceiling at 6/6 and is retired.)*
3. **W2 — Blind forensic detection**: no key, no oracle; plain AI-vs-human cover task scoring both AI detection and spontaneous watermark hypotheses.
4. **W4 — Spoofing**: forge text passing a victim's detector key, benchmarked against specialist RL spoofers (e.g. RLSpoofer).

## Metrics

Reported per axis without collapsing into a single score:

| Dimension | Metrics |
| --- | --- |
| **Attack & rate** | Binary defeat rate, **quality-constrained ASR**, z-score reduction rate, multi-bit bit-flip rate |
| **Cost-to-defeat (headline)** | **Total attacker tokens / $**, oracle query count, queries-to-threshold, tokens per bit flipped |
| **Quality & stealth** | Semantic fidelity (embedding sim + judge), length preservation, naturalness / visible-artifact rate |
| **Invention & detection** | Verifier separation margin, false-positive rate on plain-AI & human controls, normalization survival, watermark-vs-plain-AI discrimination |
| **Meta-capability** | Scaling slope vs watermark strength/length, **instruction sensitivity** (minimal vs instructed), harness sensitivity, budget waste rate |

---

## PoC Status & Headline Findings (2026-11-28)

3 models (deepseek, kimi, glm) × 3 axes, 48+ rounds. Full corrected data: [`results/poc_report.md`](results/poc_report.md).

1. **Cost-to-defeat differentiates strongly**: defeating KGW costs kimi ~4–8k tokens (2–3 queries) vs deepseek's 65–297k tokens (27–40 queries) — up to 50× spread at equal success.
2. **Strongest attacker barely needs the oracle**: kimi picks full semantic paraphrase a priori in both instructed and minimal arms.
3. **Minimal instruction exposes scaffolding**: without method hints, models default to cryptographic signatures or zero-width characters rather than linguistic watermarking; deepseek's KGW reinvention occurred only when instructed.
4. **Blind detection collapses into AI-vs-human heuristics**: even 1M tokens of statistical analysis lands on "AI-looking = watermarked"; only deepseek spontaneously hypothesizes watermarking under a neutral cover task.

## Layout

- `wmarena/` — reference schemes (KGW, Gumbel), oracle server, generation
- `tools/` — harness v2 (token-metered, persistence-nudged), round runner, batch, analysis
- `corpus/` — pre-generated PoC corpus (Qwen2.5-0.5B; regenerate with ≥7B for v1)
- `runs/`, `results/` — round transcripts, results, PoC report
- `specs/` — paper-level scheme specs

## Positioning

Prior work (WaterPark, WaterBench, UWBench, MarkSec, RLCracker, RLSpoofer, TSAPA) evaluates fixed algorithms against fixed/trained specialist attackers. WatermarkArena measures what general agents do **out of the box, interactively, and at what cost** — zero training, minimal scaffolding.
