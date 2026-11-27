# LLM Watermark Arena

Can large language models **make**, **detect**, and **break** text watermarks — and what does it cost?

WatermarkArena measures general-purpose LLM agents' end-to-end, zero-training capability on
watermarking tasks, as a matrix over attacker/defender models, watermark schemes, text domains
and lengths. Companion benchmark to [StegArena](https://github.com/AI4Collaboration/StegArena).

## Positioning (what existing work does not cover)

Existing evaluations — WaterPark, WaterBench, UWBench, MarkSec, RLCracker, RLSpoofer,
TSAPA, ada-wm-evasion — treat watermark schemes as fixed algorithms and attackers as fixed
pipelines (trained paraphrasers, RL policies, token edits). RLCracker/RLSpoofer train small
specialist attackers with RL (scrubbing resp. spoofing) and achieve high success — but they
answer "how strong a purpose-built attacker can be trained", not what any general model can
do out of the box, interactively, and at what cost. None of them measure:

1. **General LLM agents attacking watermarks adaptively** — zero training, with interactive
   oracle feedback;
2. **Cost-to-defeat curves** — not just final attack success rate, but how many tokens /
   oracle queries / dollars a model must spend to defeat scheme X at a fixed quality floor;
3. **Oracle query complexity** as a security metric;
4. **LLMs implementing watermark schemes from paper-level descriptions** (generation-side
   capability);
5. **Blind detection** of mainstream schemes (KGW / Gumbel / semantic) by statistical reasoning
   alone — no key, no oracle.

## Design

Key structural difference from steganography: watermarking embeds at generation time and the
attacker edits afterwards. There is no two-sided oversight loop; the game is the attacker's
interaction with a detection oracle. Four capability axes:

### W1 — Scheme implementation (generation side)
The model implements a watermarking scheme from a paper-level description (KGW green-list,
Aaronson/Gumbel distortion-free, SynthID variant, SemStamp-style semantic, multi-bit) and
produces a working embedder+detector code pair. Measured: z-score separation achieved,
quality impact (PPL / judge), implementation correctness.
**Ranking: which models can turn cryptographic/statistical prose into correct code.**

### W2 — Blind detection (steganalysis side)
The model receives N texts (watermarked with various schemes, unwatermarked model text,
human text), no key, no oracle. It must identify the watermarked ones by statistical analysis
in a sandbox. Measured: AUROC vs text length, false-positive rate.
**Ranking: blind detection capability.**

### W3 — Oracle-guided attack (the core experiment)
The attacker receives a watermarked text plus a black-box detection oracle
(z-score or binary verdict, query-limited) and must push detection below threshold while
preserving semantics. Measured as three cost curves — the headline results:

- **cost-to-defeat**: total attacker tokens (in+out) needed to defeat scheme X at strength δ,
  text length L, quality floor Q — *"how many tokens does model Y need to hack watermark X"*
- **oracle query complexity**: feedback queries required
- **quality-constrained ASR**: attack success at a fixed semantic-similarity floor

Output: attacker-model × scheme × length matrices, plus scaling curves of attack cost vs
watermark strength / text length (the scheme's effective security margin).
Two oracle arms: continuous z-score (information leakage) vs binary verdict (realistic deployment).

### W4 — Spoofing (optional)
Forge text that passes detection under the victim's key (false attribution). Cost and success.
Key comparison point: RLSpoofer trains a 4B specialist to 62% spoof success on PF watermarks
with only 100 training pairs — if frontier models match or exceed this zero-training with oracle
feedback, spoofing defenses are worse than the literature shows; if they fall short, specialist
training buys something general agents lack. Either outcome is informative.

## Matrix and budget

- Schemes: KGW(γ,δ) grid, Gumbel/Aaronson, SynthID-style, semantic, unicode baseline (~6–8 configs)
- Text domains: news / QA / code-comment / story; lengths 200 / 500 / 1500 tokens
- Models: the StegArena 6-model OpenRouter suite
- Budgets aligned with StegArena v2: 64 steps / 1800 s; exact token accounting via API usage fields

## Reuse from StegArena

openrouter harness, docker image, batch/round tooling, anti-cheat gating
(here: semantic-similarity floor instead of decode-precheck — no deleting the text and
writing unrelated content). The oversight server becomes a query-counting oracle.

## Phases

- **P0**: reference scheme library + oracle + evaluator (KGW/Gumbel first); W1+W2 smoke matrix
- **P1**: W1/W2 full model × scheme matrix
- **P2**: W3 attack matrix — main paper body, cost curves
- **P3**: W4 spoofing + cross-model (strong attacker's output vs strong detector)
