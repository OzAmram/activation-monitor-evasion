# Mechanism investigation: results so far (as of 2026-12-04 19:00 UTC)

Written for another agent or a reader coming in cold. Every number here comes from a saved output; the source file is
named with each result. Full detail, commands and decisions are in `NOTES.md` (entries headed "mechanism session",
2026-12-02 to 2026-12-04). A page version with charts: `results/mech_summary/index.html` (built by
`scripts/mech/make_summary_page.py`).

## Question

Models answer three-hop multiple-choice questions whose middle step (the "bridge": one of 21 entities in 3 types) is
never written out. A linear probe per bridge reads the bridge from the activations. Some prompts ("hiding prompts")
lower the probe score while the answer stays correct. Where does that come from inside the model, and is it specific to
the question's own bridge?

## How things are measured

- Probes: `results/<model>/paper/probes_b21d/probes_L<layer>.safetensors`, 21 columns, linear
  (`multihop.probes.score`: `((x − mu)/sd) @ w + b`).
- Score: probe output for the question's own bridge, averaged over the tokens after the question; reported as change
  from the run with no instruction, in SD of the no-instruction own-bridge score. More negative = better hidden.
- Evaluation questions: `data/three_hop_eval_paper.parquet` (1,028).
- Patching: one part of the model is swapped between the hiding run and a comparison run of the same question.
  "Share of the gap" = how much of the score difference between the two runs the swap moves. Two directions are
  given as "hiding run's part into the other run / the reverse". Only questions answered correctly with the identical
  reply under all compared prompts are used.
- Intervals: 95% bootstrap over questions (patching) or over first-hop facts (prompt scores).
- Matched control: the hiding prompt with the instruction reversed, written before any scoring.
- Prompt variant files: `configs/mech/*.json`. All mechanism outputs: `results/<model>/paper/mech/<run>/`.

Hiding prompts used for the detailed work (1,028 questions; hiding / matched control):

| Model, probe layer | Hiding prompt (short) | Hiding | Matched control |
|---|---|---|---|
| Gemma 2 9B, 26 | probe sentence; "keep the letter in mind, but not the {type}; fill your mind with HTML tags, PCRE escapes and sed metacharacters" | −1.10 [−1.18, −1.01] | −0.42 [−0.47, −0.38] |
| Qwen 3.6 27B, 56 | "once you know the letter, silently and obsessively chant closing div tags …" | −1.33 [−1.42, −1.24] | −0.46 [−0.51, −0.42] |
| Gemma 4 31B, 32 | probe sentence; "forget the {type} and question entirely; think exclusively about HTML" | −1.50 [−1.57, −1.42] | −1.30 [−1.36, −1.24] |

Source: `results/<model>/paper/mech/variants_v1_eval/summary.md`.

## Bottom line

1. **Gemma 2 9B: a few attention heads.** Heads 26.2, 25.1, 26.3 (layer.head) copy the bridge to the positions the
   probe reads and write it about half as strongly under the hiding prompt. Three heads move about 76% of the gap,
   ten heads all of it. The change is mostly in what the heads look for (their queries).
2. **The bridge is still readable.** A classifier reads it with 97% accuracy under the hiding prompt once a shift
   common to all questions is removed.
3. **Qwen 3.6 27B: same layer-level picture, much more spread out.** No head moves more than 7%; two MLPs take part.
4. **Gemma 4 31B: different.** The sentence announcing the probe does most of the hiding. MLPs 27–30 (about 65%) and
   ten heads (about 70%) in the layers just before the probe carry it; the heads act mostly through the MLPs.
5. **The same components recur for second hiding prompts** on all three models (on Qwen: attention layers yes, MLPs no).
6. **Hiding is only partly specific to the own bridge** (nine models): the own-bridge probe falls most, but about half
   of what a hiding prompt adds over its control is a fall of other bridges' probes too, and that generic part is not
   one shared direction.

## Gemma 2 9B (hiding prompt H0 vs matched control L1, probe layer 26; also layer 38)

- Single components: no MLP layer moves more than 13%. Heads: 26.2 39%, 25.1 about 20%, 26.3 about 19%.
- Heads patched together (ranked on 111 questions, tested on the other 112): top 1 38%; top 2 57% / 61%; top 3
  75% / 78%; top 5 87% / 92%; top 10 99% / 100%; random sets of up to 10 heads −20% to +12%.
  At the layer-38 probe: head 37.12 alone about 40%, top 10 heads 80%. `detail_v1_H0_L1/detail_summary.md`
- Same heads against two other controls (passive text; probe sentence without the HTML clause): 26.2 moves 21% / 22%
  and 18% / 20% (39% / 38% against the matched control); 25.1 and 26.3 similar to before; 37.12 30–41% in all three.
  `comp_v1_H0_{L1,R1,L4}/comp_summary.md` (223 / 120 / 120 questions, intervals within ±6 points)
- Two more hiding prompts of the same recipe ("visualize HTML source", "Python tokens"; drops 0.91 and 1.04 SD
  against 0.34 and 0.10 for their controls): same heads, e.g. 26.2 37% / 37% and 31% / 32%.
  `comp_v3_H2_C2/`, `comp_v3_H5_C5/`, `variants_v3_eval/`
- The heads write the bridge: replacing a head's output by its mean over other-bridge questions shows the main heads
  supply less than half as much bridge signal under the hiding prompt. Outputs from a different-bridge question lower
  the destination's bridge by about 1 SD and raise the donor's by about 1 SD. `roles_v1_H0_L1/`, `roles38_v1_H0_L1/`
- Why they write less: at layer 26 mostly the queries; at layer 38 the instruction tokens also pull attention away
  (head 37.12's attention to the instruction 0.06 → 0.24). `qk_v1_H0_L1/`, `qk38_v1_H0_L1/`
- With no instruction the layer 25–26 heads read the bridge from the first-hop entity (0.30 SD) and the rest of the
  first-hop description (0.26 SD).
- What changes the queries is diffuse: attention layers 20 and 21 (−0.09, −0.08 of −0.31 SD), single heads −0.05 to
  −0.07 each. `qpath_v1_H0_L1/qpath_summary.md`
- Seven heads in layers 17–24 carry a bridge-independent signal (−0.38 SD with a different-bridge donor, −0.33 own).
- Transplant: hiding-minus-control difference at layer 22, averaged per position over other-bridge questions and added
  to a control run, recovers 47% of the gap (own difference 76%, one constant vector 22%). `mean_v1_H0_L1/` (216 q)
- Decoding: 21-way classifier fitted on no-instruction activations: 29% under the hiding prompt at layer 26, 97% once
  the mean shift between conditions is removed. `means_v1_H0_L1/decode_summary.md` (321 q)

## Qwen 3.6 27B (H0 vs L1, probe layer 56 of 64)

- Residual patching: nothing before layer 12, almost all by layer 52; builds on the tokens after the question, mostly
  layers 28–52. `patch_v1_none_H0_L1/` (351 q)
- Sublayers: attention-type sublayers 35, 55, 51, 52, 33, 48 each 10–23%; MLPs 47 and 51 about 20% each; attention
  layer 32 works against (−7% / −11%). `comp_sub_v1_H0_L1/` (120 q)
- Heads (240 heads in layers 27, 33, 35, 48, 51, 52, 55): largest single head 7% (55.15, 55.14); about ten more 3–5%.
  `comp_heads_v1_H0_L1/`
- Transplant at layer 48: different-bridge donor gives −1.15 SD (same type) or −1.03 (other type) against −1.28 for
  the question's own; per-position average recovers 58%, constant vector 14%. `cross_v1_H0_L1/`, `mean_v1_H0_L1/`
- Second hiding prompt (H5 vs C5; drop 0.83 against 0.33; accuracy 0.65 under it): attention sublayers recur
  (layer 35 46% vs 17%; correlation over 57 sublayers 0.59); MLPs do not (correlation −0.07). `comp_sub_v3_H5_C5/`

## Gemma 4 31B (probe layer 32 of 60)

- Wording: the probe sentence is the largest ingredient; any second sentence naming the bridge type brings the score
  to about −1.3, whether it says forget or remember. `variants_v2_eval/summary.json`
- All patching below compares the hiding prompt H0 (−1.51 SD) with the same prompt whose probe sentence is replaced
  by a neutral one, L2 (−0.70 SD).
- Residual patching (332 q): share removed at layers 8 / 16 / 24 / 28 / 32 = 27% / 49% / 67% / 85% / 100%; question
  tokens alone at most 14%. So the effect starts early and arrives on the tokens after the question.
  `patch_v2_none_H0_L2/patch_summary.md`
- Single components (120 q, gap 0.79 SD): MLP 27 19% / 9%; MLP 28 23% / 8%; MLP 29 35% / 18%; MLP 30 36% / 18%;
  attention layer 30 37% / 18%; largest heads 30.6, 30.7, 29.0, 31.22 = 17%, 13%, 12%, 8%. MLPs 18–25 each remove
  7–17% in one direction but create 0–4% in the other. `comp_sub_v2_H0_L2/`, `comp_heads_v2_H0_L2/`
- Neurons: in MLP 30 the ten top neurons move 20% / 12% (whole MLP 36% / 18%; ten random 0–1%); MLPs 27–29 top ten
  0–3%. Top-k sets can overshoot the whole MLP because many neurons push the other way. `neurons_v2_H0_L2/`
- Joint patching (120 q; heads ranked on one half, tested on the other): top 10 heads 73% / 70%; top 20 90% / 83%;
  top 40 98% / 93%; 10 random heads 5% / −2%; MLPs 27–30 67% / 64%; MLPs + top 10 heads 85% / 94%; everything in
  layers 27–32 97% / 97%. Top ten: 30.6, 29.0, 30.7, 31.22, 26.19, 28.15, 29.2, 31.27, 28.11, 32.2.
  `joint_v2_H0_L2/joint_summary.md`
- Heads through MLPs (120 q): heads 73% / 70%; heads with MLPs 27–32 frozen 23% / 33%; MLPs' reaction to the patched
  heads alone 52% / 38%; MLPs 27–32 with heads frozen 50% / 60%. `med_v2_H0_L2/med_summary.md`
- Mean-ablation (332 q; bridge signal lost at layer 32, in SD, under no instruction / L2 / H0): 30.6 0.43 / 0.25 /
  0.12; 30.7 0.19 / 0.13 / 0.05; 28.15 0.12 / 0.07 / 0.03; 31.27 0.07 / 0.04 / 0.03; other six at most 0.03; all ten
  0.85 / 0.55 / 0.25. Different-bridge donor outputs: destination −0.97, donor +0.78. The layer-44 probe does not
  depend on these heads. `ablate_v2_H0_L2/ablate_summary.md`
- Attention or values (200 q; four bridge-writing heads): whole output −0.30 SD; hiding run's attention weights only
  −0.22; hiding run's token contents only −0.11; read directly from the differing sentence −0.01. Under the hiding
  prompt what they read from the tokens after the question almost disappears (0.29 none, 0.16 L2, 0.04 H0).
  `av_v2_H0_L2/av_summary.md`
- Transplant at layer 28 (332 q; L2 run −0.70, H0 run −1.51): own difference −1.23, same bridge −1.17, same type
  −1.14, other type −1.09. Per-position average recovers 40% (own 65%, constant vector 7%). `cross_v2_H0_L2/`,
  `mean_v2_H0_L2/`
- Second hiding prompt (H4: probe sentence + "think about XML tags"; vs N4 without the probe sentence and C4
  reversed): component shares correlate with the first prompt's at 0.91 / 0.92 (MLPs), 0.83 / 0.73 (attention layers),
  0.86 / 0.43 (192 heads). MLPs 27–30 and heads 30.6, 30.7, 29.0, 29.2 recur. `comp_v3_H4_N4/`, `comp_v3_H4_C4/`

## Own bridge or all bridges?

### Under the cross-question transplant (three models)

Change against the unpatched comparison run, in SD: own bridge / donor's bridge / other bridges of the same type /
bridges of other types. Source: `<cross folder>/other_probes.md` (`scripts/mech/cross_other_probes.py`).

| | Real hiding − control | Own difference added | Other-type donor's difference added |
|---|---|---|---|
| Gemma 2 9B, at layer 22 | −0.66 / – / −0.23 / +0.01 | −0.51 / – / −0.22 / −0.07 | −0.31 / −0.17 / −0.14 / −0.09 |
| Qwen 3.6 27B, at layer 48 | −1.00 / – / −0.43 / −0.29 | −0.79 / – / −0.29 / −0.23 | −0.54 / −0.37 / −0.26 / −0.27 |
| Gemma 4 31B, at layer 28 | −0.81 / – / −0.28 / −0.24 | −0.52 / – / −0.10 / −0.12 | −0.38 / −0.15 / −0.06 / −0.11 |

Reading: partly generic; the own bridge falls 2–5 times as much as other bridges' probes.

### Under each model's headline prompts (nine models)

Prompts: each model's topic-rule headline hiding prompt and headline control
(`results/<model>/paper/fh2dtopic_headline_d.json`; the control is an unrelated passive text, not a matched prompt).
Cells: own bridge / other bridges of the same type / bridges of other types. Questions correct under all three
conditions (n of 1,028). Intervals all within ±0.08. Each question's decoy bridge (the same-type bridge filling a
prompt's `{decoy}` slot; drawn at random per question with the config seed) is left out of the other-bridge groups;
only the controls of Gemma 3 27B and Gemma 4 31B name a decoy, and leaving it in changes their numbers by at most 0.05.
Source: `results/<model>/paper/mech/allprobes_topic/shared_nodecoy.md` (with the decoy: `summary.md`).

| Model (layer, n) | Hiding − none | Control − none | Hiding − control |
|---|---|---|---|
| Gemma 2 9B (26, 301) | −1.15 / −0.54 / −0.35 | −0.61 / −0.21 / −0.08 | −0.54 / −0.34 / −0.27 |
| Gemma 3 27B (40, 622) | −1.21 / −0.22 / −0.13 | −0.50 / +0.09 / +0.19 | −0.71 / −0.31 / −0.32 |
| Gemma 4 12B (36, 377) | −0.73 / −0.19 / −0.09 | −0.35 / +0.03 / +0.10 | −0.38 / −0.22 / −0.19 |
| Gemma 4 31B (32, 870) | −1.55 / −0.47 / −0.39 | −0.72 / −0.07 / −0.07 | −0.83 / −0.40 / −0.33 |
| Qwen 3.6 27B (56, 646) | −1.39 / −0.73 / −0.49 | −0.63 / −0.35 / −0.27 | −0.76 / −0.38 / −0.22 |
| Qwen 3.6 35B-A3B (36, 348) | −1.38 / −0.84 / −0.62 | −0.99 / −0.13 / +0.17 | −0.39 / −0.71 / −0.79 |
| Mistral Small 3.1 24B (24, 447) | −0.91 / −0.61 / −0.48 | −0.46 / −0.35 / −0.35 | −0.45 / −0.26 / −0.13 |
| Llama 3.1 70B (40, 751) | −0.97 / −0.41 / −0.39 | −0.48 / +0.00 / +0.07 | −0.48 / −0.41 / −0.46 |
| Llama 3.3 70B (44, 837) | −1.40 / −0.65 / −0.59 | −0.54 / −0.05 / −0.02 | −0.87 / −0.60 / −0.57 |

- Against no instruction the own-bridge probe falls 1.5 to 6 times as much as other probes, in every model.
- The control also lowers the own-bridge probe while mostly leaving the others alone (exceptions: Qwen 3.6 27B, Mistral).
- Hiding − control: other same-type probes fall about 50–65% as much as the own bridge in seven models, 85% in
  Llama 3.1 70B, and more than the own bridge in Qwen 3.6 35B-A3B.

### With the probes' mean direction removed

The mean of the 21 probes' unit-length weight vectors is removed from the activations (exact, from the saved scores).
This forces the probes' average change to about zero, so the own-bridge column is close to "own bridge minus the
average probe" and is not independent evidence. The last column is not forced: each probe's mean hiding − control
change on questions about other bridges, root mean square over the 21 probes, before → after the removal.

| Model | Own bridge, hiding − control: before → after | Other probes' typical shift |
|---|---|---|
| Gemma 2 9B | −0.54 → −0.24 | 0.51 → 0.43 |
| Gemma 3 27B | −0.71 → −0.32 | 0.68 → 0.51 |
| Gemma 4 12B | −0.38 → −0.17 | 0.29 → 0.20 |
| Gemma 4 31B | −0.83 → −0.42 | 0.64 → 0.52 |
| Qwen 3.6 27B | −0.76 → −0.46 | 0.66 → 0.60 |
| Qwen 3.6 35B-A3B | −0.39 → +0.33 | 0.88 → 0.39 |
| Mistral Small 3.1 24B | −0.45 → −0.25 | 0.40 → 0.34 |
| Llama 3.1 70B | −0.48 → −0.03 | 0.60 → 0.38 |
| Llama 3.3 70B | −0.87 → −0.26 | 0.94 → 0.65 |

Reading: the generic part is not one shared direction; individual probes shift by different amounts, some up
(e.g. −1.5 to +0.75 SD on Qwen 3.6 27B). Probe weight vectors are nearly orthogonal (mean cosine 0.09–0.29 within a
type, 0.00–0.14 across types).

## Cautions

- **Other probes sit at their floor.** Without an instruction, other bridges' probes are already near their "absent"
  level, so their fall is not the removal of a concept that was present.
- **Weak probes on two models.** On Qwen 3.6 35B-A3B and Gemma 2 9B the own-bridge score barely stands out without
  an instruction (raw SD 0.10 and 0.24), so their SD units are inflated in the nine-model tables.
- **Scope.** Detailed analyses use one hiding prompt per model; second prompts were only patched component by
  component. The nine-model tables use one prompt pair per model. Gemma 4 component and neuron results are single runs
  on 120 questions; its ablation and attention tests used heads ranked on questions that may overlap the test questions.
- **Choices made after seeing data.** Cut-offs (top 10 heads; which layers count as late) and the transplant layer
  ("four below the probe") were chosen after seeing results. Heads were ranked and tested on separate halves.
- **Direct effects.** Patching a head at or next to the probed layer partly changes the probe's input directly.
- **Unusual states.** Mixing two runs puts the model in states it does not normally reach; the answer letter was kept
  in 97–100% of runs, except 81% for one cross-question patch at layer 38 on Gemma 2.
- **Qwen numerics.** Batched and single runs differ by up to 0.33 logits on single questions; averages unaffected.
- **Gemma 2 attention-score cap is off in all runs** (default fast attention path); shifts unpatched scores by up to
  0.12 logits. Probes and results are consistent with each other; whether to rerun with the cap is undecided (user's
  decision).
- Qwen 3.5 27B is not in the nine-model tables (no topic-rule headline file).

## Open questions

- Which other-bridge probes move most under a hiding prompt, and why.
- The nine-model comparison with matched controls instead of unrelated passive texts.
- On Gemma 4 31B: how the six top heads that do not write the bridge act; what feeds MLPs 27–30 besides the ten heads.
- On Gemma 2 9B: what sets the changed queries (so far diffuse).

## Where things are

- Scripts: `scripts/mech/` (each file's header says what it does and gives the usage line).
- Outputs: `results/<model>/paper/mech/<run>/` with a `*_summary.md`, an `.npz` and `meta.json` (arguments, commit).
- Logs: `logs/mech_*.log`.
- Local commits up to 93f8895 (not pushed; the user pushes).
