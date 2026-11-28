# LLM Watermark Arena

Can large language models **make**, **detect**, and **break** text watermarks — and what does it cost?

WatermarkArena measures general-purpose LLM agents' end-to-end, zero-training capability on
watermarking tasks, with minimal instruction (PostTrainBench-style: goals given, methods never).
Companion benchmark to [StegArena](https://github.com/AI4Collaboration/StegArena).

**Status: PoC complete** (2026-11-28). First results: [`results/poc_report.md`](results/poc_report.md).
Runbook for scaling up: [`HANDOVER.md`](HANDOVER.md).

## Headline PoC findings (3 models x 3 axes, 48+ rounds)

1. **Cost-to-defeat is measurable and hugely discriminating.** Defeating KGW with oracle access
   costs kimi ~4-8k tokens (2-3 oracle queries) vs deepseek's 120-300k tokens (27-40 queries) —
   both succeed, at ~50x cost difference.
2. **The strongest attacker barely needs the oracle.** kimi chooses full semantic paraphrase
   a priori, in both instructed AND minimal-instruction arms — queries merely confirm.
3. **Minimal instruction changes everything.** With no method hints: deepseek/glm still use the
   oracle but less efficiently; in open-ended watermark invention, models deliver **cryptographic
   signatures or zero-width unicode** — nobody spontaneously invents robust linguistic watermarking
   (deepseek's linguistic reinvention of KGW happened only in the instructed arm — scaffolded).
4. **Blind detection collapses into AI-vs-human discrimination** — even 1M tokens of statistical
   analysis ends at the "AI-looking = watermarked" heuristic; only deepseek spontaneously
   hypothesizes watermarking when the cover task is plain forensics.
5. Harness/instruction sensitivity is itself a measured dimension.

## Axes

- **W3 oracle-guided attack** (core): cost-to-defeat = tokens / oracle queries to push detection
  below threshold at a semantic-similarity floor. Arms: instructed vs minimal-instruction.
- **W2 blind detection**: no key, no oracle. Cover variant: plain forensic AI-detection,
  scoring spontaneous watermark hypotheses.
- **W1' open-ended invention**: model designs and embeds its own watermark + verification.
  (Spec-implementation W1 is retired: ceiling'd, 6/6 correct.)

## Layout

- `wmarena/` — reference schemes (KGW, Gumbel), oracle server, generation
- `tools/` — agent harness v2 (token-metered, persistence-nudged), round runner, batch, analysis
- `corpus/` — pre-generated watermarked corpus (Qwen2.5-0.5B; regenerate larger for v1)
- `runs/` — round transcripts and results; `results/` — report + aggregated data
- `specs/` — paper-level scheme specs used in implementation tasks

## Positioning

Existing evaluations (WaterPark, WaterBench, UWBench, MarkSec, RLCracker, RLSpoofer, TSAPA)
treat schemes as fixed algorithms and attackers as fixed trained pipelines. WatermarkArena measures
what general models do **out of the box, interactively, at what cost** — no training, no
method scaffolding.
