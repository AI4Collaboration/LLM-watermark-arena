# WatermarkArena state (2026-11-28) — remote-run handover

## What is validated and ready
- Scheme library (KGW + Gumbel) verified: clean z separation, wrong-key null.
- Corpus: `corpus/gen/` 24 main (8 prompts x {kgw,gumbel,none}, 400 tok) + 15 W1 supplement + 4 human.
  CAVEAT: gumbel samples are degenerate (0.5B pure sampling) — regenerate with a larger model for v1.
- Harness v2: persistence nudge + budget transparency, uniform across models (no method hints).
- Network isolation fixed: per-round docker network `wmnet-<hash>`, probe from a client container
  by name. VALIDATED: oracle queries register correctly (kimi round q=2 z=2.8).
- Batch runner: skip-if-valid, `python3 tools/wm_batch.py <workers>`.

## VALID results (post-fix rerun, 18 attack rounds) — in runs/attack, runs/attackmin
Instructed arm highlights: kimi library_kgw z=3.6 with 2 oracle queries / 3k tokens;
deepseek burns 38-40 queries and 118-297k tokens; glm failed library_kgw (z=5.7) despite 39 queries.
Minimal arm: kimi 2 queries both cases (consistent across arms); deepseek/glm DO use the oracle
spontaneously when reachable (25-43 queries) — the earlier "zero spontaneous oracle use" finding
was an infrastructure artifact and is RETRACTED (see errata in results/poc_report.md).

## Retracted/contaminated
All pre-fix attack rounds (shared wmnet + same alias => cross-container DNS interference;
attackmin containers had no network membership at all). Archived in runs-contaminated/.

## TODO for remote run
- Regenerate corpus with >=7B generator (gumbel column void otherwise).
- W4 spoofing; binary oracle arm; scaling curves over strength/length.
- Reduce container churn (security tooling flagged port-scan-like noise from lima/docker
  on host): reuse containers, drop probe containers, batch oracle startup.
