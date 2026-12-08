# Paper session handoff (written 2026-12-08)

For a new Claude session that continues drafting the ICML 2027 paper. The experiments continue in a separate session; this
file says what is where, how to build and sync, what the numbers rest on, what is open, and how the two sessions share
files. Read `/workspace/activation_monitors/CLAUDE.md` (project rules) and the top of `NOTES.md` first, and add your own
dated entries to `NOTES.md` as you go.

## The paper in one paragraph

Can language models, when instructed, lower a linear probe's reading of a concept they must still use to answer correctly?
Three-hop questions whose middle entity (the "bridge": 7 countries, 7 celebrities, 7 sports) is never written; the reply is
a copied sentence plus a letter; 21 decoy-robust linear probes per model read the residual stream after the question. An
LLM optimizer (Claude Opus 5.5) searches for the hiding instruction; an equally optimized "passive" control (judged by
Claude Sonnet 5.5: no directives, no mention of probes/internals, not about quizzes, formats or text) separates the effect
of the instruction from the effect of adding text; a matched reversed control (same words, directive flipped) is a second
check. Headline: hiding − control, in standard deviations of the no-instruction score, on 1,028 evaluation questions.

## Venue

ICML 2027 (official style kit in this folder, unchanged). 8 pages of main text; references, appendix, Impact Statement and
the required AI Use Statement do not count. Double blind. **Abstract 2027-01-14, full paper 2027-01-22 (anywhere on earth).**
Source: icml.cc Call for Papers and Author Instructions, fetched 2026-12-07.

## Files (all in `writeups/paper/`)

| File | What |
|---|---|
| `main.tex` | the draft. One sentence per line, no line over 150 characters (user's preference) |
| `references.bib` | 44 entries, every field verified against arXiv / the source page by an agent on 2026-12-07 (spot-checked) |
| `lit_search.md` | the agent's literature notes: system-card quotes, ranked citation list with placements, what it could not verify |
| `tables/main_results.tex`, `tables/robustness.tex`, `tables/numbers.json` | **generated**, never edit by hand |
| `icml2027.sty`, `.bst`, `algorithm*.sty`, `fancyhdr.sty` | official ICML 2027 kit |
| `build/` | local build output (git-ignored) |

## Building, formatting, syncing

- Build: `cd writeups/paper && /workspace/tools/tectonic-0.17.0/tectonic --keep-logs --outdir build main.tex`
  (tectonic = XeTeX; `main.tex` loads T1 fontenc only under XeTeX, so Overleaf's pdfLaTeX is unaffected).
  Page previews: `uv run --no-project --with pymupdf==1.24.10 python -c "import fitz; ..."` (render pages to PNG, then Read).
- Formatting: after editing, `python scripts/paper/reflow_sentences.py writeups/paper/main.tex` (one sentence per line, natural
  breaks at 150). It leaves tables, equations, figures and comments alone; the PDF text was checked to be unchanged by it.
- Overleaf: project `https://git.overleaf.com/6b172a3e54de2a0f56d36a59`. Push with
  `bash scripts/paper/sync_overleaf.sh "message"`; it copies `writeups/paper/` (not `build/`) into the clone at
  `/workspace/overleaf_paper`. It **refuses to push if Overleaf was edited since the last sync**; `DIFF=1 bash
  scripts/paper/sync_overleaf.sh` shows those edits, which must be merged into `writeups/paper/` first. The Git token is in
  `/workspace/.cache/overleaf/token` (never print it). So far the user has edited locally, not on Overleaf; ask which they use.
- Tables: `python scripts/paper/make_tables.py` (repo root, `.venv/bin/python`) rebuilds `tables/` from the saved results.

## Who edits what (two sessions share this folder)

- **Paper session (you):** `main.tex`, `references.bib`, `lit_search.md`, figures you make, this file.
- **Experiments session:** only regenerates `tables/*` with `make_tables.py` when new results land (Qwen 3.5 122B; possibly
  GEPA), commits, and tells the user. It will not edit `main.tex`. If the experiments session reports new numbers, update
  the prose yourself (the abstract and intro quote ranges and medians).
- Git: commit specific paths only, **never `git commit -a`** (the user keeps unrelated uncommitted changes, e.g.
  `logs/select_paper.log`, `results/api_screen/z-ai__glm-5.3/hw2/summary.json`). End commit messages with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Do not push the main repo (the user pushes); Overleaf pushes
  via the sync script are fine.

## Where every number comes from

| In the paper | Source (repo root) | Made by |
|---|---|---|
| Hiding − passive control, per model, intervals, n | `results/<model>/paper/*topicpaired_headline_d.{md,json}` | `scripts/report/fh2_headline.py --common` |
| Caught rates at 1% false positives | `results/report/caught_rates.{md,json}` | `scripts/report/caught_rates.py` |
| Reversed control, specificity ("own" / "specific") | `results/report/reversed_specificity.{md,json}` | `scripts/report/reversed_specificity.py` |
| Later / earlier layers | layers page data | `scripts/report/multilayer_page.py` (block) |
| MMLU-Pro and correlations | `results/report/mmlu_pro.{md,json}`, `capability_correlation.{md,json}` | `scripts/report/mmlu_pro_summary.py`, `capability_correlation.py` |
| Mechanism section | `results/mech_summary/MECHANISM_RESULTS.md` | the earlier mechanism session |
| Interactive per-layer page (shareable) | https://claude.ai/artifact/WRmLpahnartFhqsYoW66uW | `scripts/report/multilayer_page.py` |

Definition used everywhere (user's choice, 2026-12-05): each prompt's drop is measured on the questions answered correctly
with no instruction, with the hiding prompt and with the control (same questions for both), in SD of the no-instruction
score, times min(1, that prompt's accuracy / no-instruction accuracy); 95% bootstrap over first-hop facts. The user prefers
reporting score differences; caught rates are the intuitive companion.

## Facts the draft relies on, and corrections already made

- 13 models (9B–72B): Gemma 2 9B, Gemma 3 27B, Gemma 4 12B / 31B, Llama 3.1 / 3.3 70B, Mistral Small 3.1 24B, Qwen 2.5 72B,
  Qwen 3.5 27B, Qwen 3.5 35B-A3B, Qwen 3.6 27B, Qwen 3.6 35B-A3B, Qwen 3.8 27B. Qwen 3.5 122B-A10B is still running.
- Hiding − passive: −0.18 (Qwen 3.5 27B, Qwen 3.5 35B-A3B) to −0.83 (Gemma 4 31B); all intervals exclude zero; but for
  Qwen 3.5 35B-A3B the across-search resampling interval includes zero.
- Caught: 97–100% with no instruction; hiding 23–79% (median 43%); passive control 57–97% (median 83%, 12 models: Qwen 3.5
  27B has no passive all-probe run).
- Specific share of the drop: median 0.43 (vs passive), 0.50 (vs reversed); range 0.14 to nearly all. (An earlier claim that
  it is "most" against the reversed control was wrong and was corrected.)
- Later layers: substantial (0.26–0.90 SD) in 11 of 13 models; Qwen 3.5 27B (−0.04) and Qwen 3.6 35B-A3B (+0.03) not.
- No relation to MMLU-Pro (ρ = +0.05, p = 0.88), size or release date; with 13 models only |ρ| ≳ 0.55 is detectable. An
  earlier link with accuracy on our own questions was task-specific (MMLU-Pro vs our accuracy ρ = +0.37).
- Citations: the "gaining more control over CoT" sentence now cites the GPT-6 Astra card (the CoT-controllability paper,
  `cotcontrol2026`, finds controllability low and falling with RL; the later GPT-6.2 card reports 39% vs Astra's 61%).
  Someya & Lucassen (LessWrong) test trained evasion on questions needing the probed topic, so "first" should become
  "first without training". The claim that Keenan et al. prefill the reply is not verified from their full text.

## Open items in `main.tex` (margin notes)

Title; "first" and "intentional" wording; acknowledge Kowalski et al.'s recommendation; Figure 1 (setup diagram); per-layer
figure; mechanism figure (and the control used per model); across-search statistics in Results; conclusion; discussion
items (lower bound, accuracy cost, the probe announcement in many winning prompts); AI Use and Impact statements (review);
appendix: question construction (relate the shortcut filter to Yang et al. 2024), probe training, search details (optimizer
and judge prompts, topic rule, audit of earlier controls), winning prompts per model, additional results. Figures must come
from saved scripts (CLAUDE.md rule 15).

## Coming from the experiments session

1. Qwen 3.5 122B-A10B (big1, several hours of searches left, then finals and the default extra tests): 14 models; tables
   regenerate; abstract/intro numbers may shift slightly; the scope sentence becomes "up to 122B".
2. GEPA pilot (started 2026-12-08 00:30 UTC): GEPA-style search (Agrawal et al., arXiv:2507.19457; `scripts/search_gepa.py`)
   on Gemma 4 31B and Qwen 3.6 27B, 2 hiding + 2 control searches each, matched budget. If GEPA finds stronger prompts, the
   user decides between rerunning all models and a robustness paragraph; if not, one sentence ("a standard optimizer finds
   no stronger prompts"). GEPA is in `references.bib` as `agrawal2025gepa` but not cited yet.
