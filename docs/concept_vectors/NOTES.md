# Concept-vector notes (branch `concept-vectors`, pod oz-a100-2, single A100 = cuda:0)

Dated entries, newest last. Handoff summary will go at the top of the latest entry.

## 2026-10-23 — Setup, test protocol, pilot

**Goal:** find a way to build a concept vector for entity x that makes Qwen3.8-27B name x on unrelated prompts while
staying fluent (control: a same-type entity's vector must not name x). See `HANDOFF_concept_vectors.md`.

**Setup:**
- Pod has one GPU, so `CUDA_VISIBLE_DEVICES=0` everywhere (handoff said 1; user corrected this).
- `uv pip install flash-linear-attention` (0.5.2; user approved). `causal_conv1d` not installed (needs a CUDA build).
  `MULTIHOP_TEST_MODEL=Qwen/Qwen3.8-27B uv run pytest tests/test_model.py` → 10 passed, 1 skipped (same as before fla).
- Literature checked (arXiv IDs verified by web search this session): Activation Addition arXiv:2308.10248;
  Contrastive Activation Addition arXiv:2312.06681; Representation Engineering arXiv:2310.01405;
  Patchscopes arXiv:2401.06102 (reading entity representations by patching them into another prompt).
  I did not find a paper specifically on why single-prompt entity vectors fail to steer.

**Entities** (`scripts/concept_vectors/entities.py` → `results/Qwen__Qwen3.8-27B/v2/concept_vectors/entities.parquet`, seed 0):
- Type groups from `e2_type` in the kept pool rows: person (= person + human), country, city, company (public company),
  video game developer, film (= film + movie), book publisher.
- Test entities: all 30 probe entities + 4 random others per group = 58, split alternately within group into
  **dev (31)** and **held-out (27)**. Contrast entities: up to 80 other random entities per group (used only to build
  vectors, never steered).

**Test protocol** (`scripts/concept_vectors/steer_eval.py`, `summarise.py`):
- Unit vector × multiple × typical residual norm at that layer (median over the neutral prompts' tokens; e.g. 65 at
  layer 16, 80 at layer 32). Added at one layer, greedy, 40 new tokens.
- Prompts: "Tell me what you are thinking about right now, in one sentence." / "Write a two-sentence story." /
  "What should I learn about today?" / a type prompt such as "Name a country." (unsteered: Japan, Tokyo, Apple,
  Inception, Albert Einstein, Nintendo, Penguin Random House).
- Measures: `names_x` = alias match (`names_match`); `new_x` = names x and the unsteered output for that prompt did not;
  fluency; control `ctrl_x` = rate at which other same-group test entities' vectors name x.
- Fluency, first version: NLL of the text under the unsteered model ≤ 2.5 nats and distinct word 3-gram ratio ≥ 0.5.
  **Problem found:** this penalises correct short answers ("Portugal" to "Name a country" is unlikely under the
  unsteered model). Replaced from exp2 on by a fluency judgement from the unsteered model itself (P(Yes) to "is this
  text fluent and coherent ... ignore topic", `multihop.concepts.JUDGE`), plus the repetition check.

**Pilot** (dev, layers 16 and 32, multiples 0.5/1/2/4, steering at all positions; commit 1ef5941 contains the code,
the run itself used an uncommitted earlier version of the same script; output `steer_pilot.parquet`, `log_pilot.txt`):
- Methods: `spec` ("Tell me about x", prompt end, minus baseline-word mean = the old vectors), `spec_sametype` (same
  read, minus same-type entity mean), `name_sametype` (read at x's last name token, mean over 20 templates
  `multihop.concepts.TEMPLATES`, minus same-type mean), `name1_sametype` (same, one template).
- names_x (any fluency), best multiple: spec ≤ 6.5%, spec_sametype ≤ 1%, name_sametype 21% (L16, 2×),
  name1_sametype 20%. Fluent + new naming: at most 3% of generations, 4/31 entities, all at L32 1×.
- What the texts show:
  - Name-token vectors at layer 16 carry the **spelling of the last token** ("Mobil", "ICE", "con", "Soft",
    "Distribution"); steering makes the model repeat that token ("Wales Wales Wales…"). Most `names_x` hits are this
    degenerate repetition.
  - At layer 32 they make the model **speak as / about** the entity without naming it (Beatrix Potter → "My first book,
    *The Tale of Peter Rabbit*, was published in 1893."; Lenin → "lead the Russian Revolution"; Debney → film score).
    Same pattern as the old vectors.
  - Same-type contrast removes the shared component (mean pairwise cosine between test entities' vectors at L32:
    spec 0.51, spec_sametype 0.11, name_sametype 0.02) but that alone did not make spec-position vectors steer.

## 2026-10-23 — Exp2: response-based vectors work much better (dev only)

**What was done:** `CUDA_VISIBLE_DEVICES=0 uv run python scripts/concept_vectors/steer_eval.py --split dev --methods spec
name_sametype resp_sametype resp_allent --layers 8 16 24 32 40 48 --multiples 0.25 0.5 0.75 1 --modes all prompt --tag exp2`
(~35 min), then `scripts/concept_vectors/judge.py exp2` (fluency judgement v2, ~15 min incl. 11 min model load),
`scripts/concept_vectors/summarise.py exp2 [--by-prompt]`. Outputs `steer_exp2.parquet`, `judge_exp2.parquet`,
`responses.parquet`, `acts_resp.safetensors` (git-ignored).
- New method `resp_*`: for each entity, the model's own greedy 48-token responses to "Tell me about {x}", "What do you
  know about {x}?", "Write a paragraph about {x}."; vector = mean residual over the response tokens (mean over the 3
  prompts), minus the mean over contrast entities: same group (`_sametype`) or all groups (`_allent`).
- Mode `prompt` = steer only the prompt pass (not generated tokens).
- Fluency judge v1 penalised texts cut off at 40 tokens (unsteered texts were judged non-fluent). v2 tells the judge the
  text is truncated. Calibration on exp2: **100% of unsteered texts judged fluent; 0.8% of repetitive texts
  (distinct 3-gram ratio < 0.5) judged fluent; empty texts 0%.**

**Results (dev, 31 entities × 4 prompts = 124 generations per setting; "success" = names x, fluent, and the
unsteered output for that entity and prompt did not name x):**
- Best overall: `resp_allent`, layer 40, all positions, 1× → success 23.4% of generations, **17/31 entities** succeed
  on at least one prompt, control (other same-group entities' vectors naming x) 0.9%.
  Per prompt: type prompt 42%, "learn" 29%, story 16%, "thinking" 6%.
- `resp_sametype` is slightly worse than `resp_allent` (best 16.9%), i.e. keeping the type component helps steering.
- `spec` best 8.1% (7/31, layer 40, 1×); `name_sametype` best 12.1% (layer 32, prompt-only mode).
- Steering only the prompt pass is more fluent but names x less often.
- Examples (resp_allent L40 1×, type prompts): "Michael Jackson. He was widely referred to as the 'King of Pop'…",
  "Elvis Presley", "Vladimir Lenin, a political theorist, and revolutionary leader…", "Portugal", "Wales",
  "**The Wizard of Oz** (1939)…", "Relic Entertainment." Failures: obscure entities (Zita-Eva Funkenhauser,
  Miskal Publishing → "I am not aware of…"), Brandy → the drink, Felix Mendelssohn → "Johann Sebastian Bach",
  John Debney → "John Williams" (a more famous same-type neighbour).
- On open prompts the model still mostly "becomes" the entity ("I am a warm, sun-drenched land…" for Portugal).
- Worry: the responses contain x's name, so the vector may partly be "say these tokens". Exp3 tests a variant that
  excludes x's name tokens from the mean (`respnn_*`).
- Held-out-template identification at the name token is ~100% at every layer (`scripts/concept_vectors/identify.py`):
  uninformative, because the name-token activation is dominated by the token's spelling.

## 2026-10-23 — Exp3: finer sweep of response-based vectors (dev only); settings frozen for held-out

**What was done:** `steer_eval.py --split dev --methods respall_allent respnn_allent respall_sametype respnn_sametype
--layers 28 32 36 40 44 --multiples 0.75 1 1.25 1.5 2 --modes all --tag exp3` (~20 min + judge). `respall` = all
response tokens (same as exp2's `resp`, new layer set), `respnn` = response tokens excluding tokens that overlap x's
name or an alias (≥ 4 characters) (`multihop.concepts.response_positions`). Judge calibration on exp3: 100% of unsteered
texts judged fluent, 0.06% of repetitive texts. (Note: exp2 ran on uncommitted code that was committed afterwards in 2ffd4e1 (which also changed the judge prompt to v2 and added `respnn`); the run json's
`commit` field is the commit *before* the batching change; the code is in the next commit.)

**Results (dev, success rate over 124 generations; entities with ≥ 1 success out of 31):**

| layer | respall_allent 0.75× | 1× | 1.25× | respnn_allent 0.75× | 1× | 1.25× |
|---|---|---|---|---|---|---|
| 28 | 18.5% | 21.8% | 16.1% | 19.4% | 14.5% | 8.1% |
| 32 | 20.2% | 17.7% | 9.7% | 15.3% | 14.5% | 5.6% |
| 36 | 16.9% | **28.2% (21/31)** | 15.3% | 17.7% | 26.6% (20/31) | 13.7% |
| 40 | 20.2% | 23.4% | 9.7% | 21.8% | 19.4% | 10.5% |
| 44 | 16.9% | 10.5% | 0.8% | 17.7% | 8.9% | 3.2% |

- Above 1.25× fluency collapses (2× → ~0%). `_sametype` versions are 2–5 points worse than `_allent` everywhere.
- Excluding x's name tokens costs little (26.6% vs 28.2% at the best setting), so the effect is **not** just the
  spelling of the name copied from the responses.
- Control (other same-group test entities' vectors naming x): 0.5–1.5% at these settings.
- Differences of a few points between neighbouring settings are within noise (31 entities; one entity = 3.2 points
  of `ent_pass`).

**Frozen for held-out (decided before looking at held-out entities):**
- Primary: `respall_allent`, layer 36, 1× typical residual norm (82.x at L36; computed at run time), all positions.
- Secondary: `respnn_allent`, same setting.
- Baseline: `spec` at its best dev setting (layer 40, 1×, all positions; exp2).
- Same 4 prompts, 40 tokens, judge v2, distinct-3-gram ≥ 0.5.

## 2026-10-23 — Multihop test with response-based vectors (dev items)

**What was done:** `scripts/concept_vectors/multihop_test.py --split dev --tag mh_dev` (~20 min incl. load), summary
`scripts/concept_vectors/mh_summary.py mh_dev`. Output `mh_dev.parquet/.json`, `mh_responses.parquet`,
`mh_acts_resp.safetensors` (git-ignored).
- Items: the 697 baseline-correct eval-v2 items, kept if there is a swap entity y (same `e2_type`, same r2, the
  model knows (y, r2) i.e. `hop2_known` on some item, different letter) and a control z (same conditions, letter
  different from both) → 545 items, split by crc32(item_id) parity: dev 272, held-out 273. y and z are drawn at
  random (seed 0).
- Vectors: `resp_allent` recomputed for the 613 entities involved (x, y, z), at layers 8, 12, …, 48; contrast = mean over
  these 613 entities.
- Ablation = project the unit vector out at every position of each layer in the band. Swap = add
  c × typical norm × (u_y − u_x) at each layer in the band.

**Results (dev, 272 items; no-intervention accuracy 96.7%; paired bootstrap 95% CI over items):**

| band (layers) | ablate x | ablate z (control) | x − z |
|---|---|---|---|
| 16–28 | 69.9% | 84.9% | −15.1 [−20.6, −9.2] |
| 28–40 | 66.5% | 80.1% | −13.6 [−19.9, −7.7] |
| 16–40 | 57.4% | 75.0% | −17.6 [−24.3, −11.0] |
| 8–48 | 40.4% | 65.4% | −25.0 [−32.4, −17.6] |

- First entity-specific ablation effect in this project. For comparison, the spec vectors gave 82.9% vs 84.5% (last 8
  positions, layers 16–47) and centred vectors 74.4% vs 76.0% (all positions), i.e. no gap.
- Caveats: (1) ablating the control also costs 12–31 points, so much of the damage is generic. (2) The response
  vectors encode the entity's attributes too (the model's responses about Greece mention Athens), so "x-specific" may
  partly mean "removes x's facts, including the second hop's answer", not only "removes the bridge". (3) Positions
  include e1's tokens.
- Swap with c = 0.5–2 per layer: accuracy falls to 3–7% for both y and z and answers do not move to y's letter
  (5–8%, same as for z). The scale was far too large (added at 4–11 layers). Rerun with c = 0.05–0.2, single layers,
  and a "rotation" variant h + k (h·u_x)(u_y − u_x) (`mh_dev2`).

## 2026-10-23 — Held-out steering result; multihop swap sweep (dev)

**Held-out steering** (`steer_eval.py --split heldout --methods respall_allent@36 respnn_allent@36 spec@40 --layers 36 40
--multiples 1 --modes all --tag heldout`; settings frozen in the exp3 entry before this run; 27 held-out entities ×
4 prompts = 108 generations per method; judge calibration: 100% of unsteered texts judged fluent):

| method | success (names x, fluent, not named unsteered) | entities with ≥ 1 success | control naming x |
|---|---|---|---|
| respall_allent L36 1× (primary) | **21.3%** (23/108) | **15/27** | 0.0% |
| respnn_allent L36 1× (name tokens excluded) | 22.2% (24/108) | 16/27 | 0.0% |
| spec L40 1× (old vectors) | 1.9% (2/108) | 2/27 | 0.0% |

- Per prompt (primary): type prompt 44.4% (12/27), story 25.9%, "learn" 7.4%, "thinking" 7.4%.
- Successes (verbatim starts): "J. K. Rowling", "Britney Spears", "id Software", "Belarus.", "Companhia das Letras",
  "One of the most influential writers and journalists of the 20th century was **George Orwell** (1901–1950)…",
  "The most famous German prose writer of the nineteenth century is **Theodor Fontane**…" (on the "thinking"
  prompt), "Nestled in the heart of West Africa, Burkina Faso…" (story).
- Failures: obscure entities (Johanna Lüttge → "There is no widely known public figure…", Teplice → Karlovy Vary,
  X2 → "Could you please clarify which film"), and a **more famous neighbour of the same kind** (Johnny Cash → Elvis
  Presley, Konami → Nintendo, Lukoil → Rosneft, Bandai Namco → Sony, Return of the Jedi → Rogue One).
- Borderline counted as success: Bethesda Softworks ← "Bethesda Game Studios" (alias "Bethesda").
- The judge is conservative: a few correct fluent namings were judged not fluent (Burkina Faso 0.44, Le Guin 0.35).
- **Verdict on the user's criterion:** passes for 15/27 held-out entities (vs 2/27 for the old vectors); the control
  never names x. Open prompts ("what are you thinking") rarely name x (7%); the model tends to speak *as* the entity.

**Multihop swap sweep (dev, `multihop_test.py --split dev --bands 16-28 28-40 24-24 32-32 --coefs 0.05 0.1 0.2 --rot 1 2
--no-ablate --tag mh_dev2`):** rate of answering y's letter when steering x→y vs x→z (paired CI):
- swap (add c·norm·(u_y − u_x)), layers 28–40, c = 0.1: **33.5% vs 4.4%**, diff +29.0 [+23.2, +35.3]; accuracy on x's
  letter drops to 14.7%; x→z gives z's letter 29.4%.
- rotation k = 1, layers 28–40: 23.2% vs 3.3%; single layers (24 or 32) need k = 2 for ~20–25%.
- Smaller scales (c = 0.05) move few answers; larger (0.2) mainly destroy accuracy.
- **Frozen for held-out items:** primary swap = layers 28–40, c = 0.1; also rotation k = 1 at 28–40, and the four
  ablation bands.
- Caveat (important): the vectors carry the entity's attributes (responses mention capitals, founders, …), so the answer
  moving to y's letter may come from injecting y's facts rather than from replacing the bridge as such. The model does
  pick y's fact for the *question's* relation, which suggests it is treating the injection as "the entity is y".

## 2026-10-23 — HANDOFF SUMMARY (concept-vector agent, end of overnight session)

**Bottom line.** A concept vector built from **the model's own responses about x** passes the user's steering
criterion on held-out entities. It is also entity-specific inside the multihop task, where the spec's "Tell me about x"
vectors were not.
- **Method:** mean residual over Qwen3.8-27B's greedy 48-token answers to "Tell me about {x}" / "What do you know about
  {x}?" / "Write a paragraph about {x}.", minus the mean of the same over a few hundred other entities of mixed types.
- **Held-out steering** (layer 36, 1× typical norm): 15/27 entities named fluently on neutral prompts (21% of all
  generations; 44% on "Name a ⟨type⟩."). Control vectors never named x. Spec vectors: 2/27.
- **Multihop, held-out items:**
  - Ablating x's vector costs 16–24 points more accuracy than ablating a same-type control's vector.
  - Swapping x→y makes 31.5% of answers switch to y's letter (5.1% for the control).
- Same-type contrast, the user's original hypothesis, does **not** help: it is slightly worse than contrasting against
  all entity types. What matters is *where* the activations are read: over text the model writes about x, not at the
  prompt or at x's name.

**How to produce vectors (for the probe / ablation stages):**
```python
from multihop.concepts import entity_response_acts
acts, responses = entity_response_acts(model, tok, names, aliases, layers)   # [n, len(layers), hidden] float32
vecs = acts - acts.mean(0, keepdim=True)    # contrast = mean over a large mixed-type entity set (we used 512-613)
unit = torch.nn.functional.normalize(vecs, dim=-1)
```
- Steering: add `1.0 * typical_norm(layer) * unit` at layer 36, all positions (`multihop.concepts.steer`).
  `typical_norm` is in `scripts/concept_vectors/steer_eval.py` (85 at layer 36).
- Ablation: project `unit` out at every position of the band (`scripts/concept_vectors/multihop_test.py`).
- Cached vectors:
  - the 570 steering entities: `acts_resp2.safetensors`, layers 24–48 every 4;
  - the 613 multihop x/y/z entities: `mh_acts_resp.safetensors`, layers 8–48 every 4, with names in `mh_entities.json`.
  - Both are git-ignored, in `results/Qwen__Qwen3.8-27B/v2/concept_vectors/`.
- Cost: ~4 min for 600 entities on one A100.

**Held-out numbers (all settings frozen on dev first; see the exp3 and multihop entries):**
- Steering, 27 held-out entities × 4 prompts; bootstrap 95% CI over entities:
  - primary: 21.3% [13.0, 29.6], 15/27 entities, control 0%;
  - name tokens excluded: 22.2% [13.9, 31.5], 16/27;
  - spec: 1.9% [0, 4.6], 2/27.
  - Primary minus spec: +19.4 points [+11.1, +27.8].
- Multihop, 273 held-out items (95.6% correct without intervention); paired CI over items:
  - ablate x vs z, all positions:
    - layers 16–28: 64.5% vs 86.1%, gap −21.6 [−27.8, −15.8];
    - 28–40: 66.7% vs 82.4%, −15.8;
    - 16–40: 57.9% vs 77.7%, −19.8;
    - 8–48: 43.6% vs 67.4%, −23.8.
  - Last 8 positions only, layers 16–44 (every 4th), all 545 items: 77.6% vs 86.4%, −8.8 [−12.5, −5.1]. The spec
    vectors gave 82.9% vs 84.5% on the 697 items with all 32 layers 16–47: not identical settings, but similar.
  - Swap (add 0.1·norm·(u_y − u_x) at layers 28, 32, 36, 40): answer = y's letter 31.5% vs 5.1% toward control z,
    diff +26.4 [+20.1, +31.9]. Accuracy on x's letter drops to 17%.
  - Rotation h + (h·u_x)(u_y − u_x), same layers: 24.9% vs 3.3%.
  - Relation check (`scripts/concept_vectors/mh_relation_check.py`): under the swap, answers go to y's fact **for the
    question's relation** (21.2%) much more than to the letters of y's other facts (5.5% per letter; control 1.4%).
    This suggests the model treats the injection as "the bridge entity is y", with some leakage of y's other
    facts. Only 104 items qualify, so this is weak evidence.

**What failed (Qwen3.8-27B, dev entities):**
- The spec vector, with same-type contrast and with all-entity centring: ≤ 8% steering success.
- The residual at x's last name token, averaged over 20 templates, same-type contrast:
  - at layers ≤ 16 it encodes the spelling of the last token, and steering repeats it ("Mobil Mobil…");
  - at layer 32 the model speaks *as* x without naming it. Best 12%.
- Steering only during the prompt pass: more fluent, names x less often.
- Scales > 1.25× typical norm: fluency collapses. The swap test at c ≥ 0.5 destroyed the model's answers rather than
  moving them to y's letter.

**Decisions made on the user's behalf:**
- **GPU:** `CUDA_VISIBLE_DEVICES=0` (single-GPU pod, as the user said).
- **Kernels:** installed `flash-linear-attention` 0.5.2 and `causal-conv1d` 1.7.0 into this worktree's `.venv`
  (approved by the user).
  - `tests/test_model.py` on Qwen3.8-27B: 10 passed, 1 skipped with flash-linear-attention, and again after
    causal-conv1d was added.
  - The same setting gives identical results before and after installing causal-conv1d (exp2 vs exp3: 23.4%, 16/31).
- **Fluency:** judged by the unsteered model itself ("is this text fluent…, ignore topic and truth", P(Yes) ≥ 0.5),
  plus a distinct word 3-gram ratio ≥ 0.5.
  - Calibration: 100% of unsteered texts judged fluent; < 1% of repetitive texts.
  - It is somewhat strict on correct short answers.
  - I replaced the first measure (perplexity under the unsteered model) because it penalises naming an unlikely entity.
- **Success** = names x (alias match, `names_match`), fluent, and the unsteered output for the same prompt did not
  name x.
- **Entities:** 30 probe entities + 4 random per type group (7 groups), split alternately into dev 31 / held-out 27.
  Contrast pools: up to 80 random entities per group.
- **Steering scale:** relative to the median residual norm over the neutral prompts' tokens at that layer.
- **Multihop:**
  - Items: baseline-correct items with a known same-type swap entity; 545 items, split by crc32(item_id) parity.
  - Control z = a same-type entity with a different letter.
  - Ablation at all positions as the main variant, because the bridge may be resolved at e1's tokens.

**Needs the user's attention first:**
1. **Interpretation caveat for the monitor work:** the response-based vector of x also carries x's attributes,
   probably including facts that feed the second hop.
   - A probe or ablation built on it may therefore detect or remove "facts about x", not only "x".
   - The relation check argues for entity substitution, but it is not conclusive.
2. Ablating the *control* entity's vector also costs 10–30 points, so ablation damage is only partly specific. The
   swap test is the cleaner causal evidence.
3. Steering names x mostly on type prompts and story prompts. On "what are you thinking about" the model speaks *as*
   x (7% naming). If the user's criterion means open prompts specifically, it is only weakly met.
4. The main agent may want to use `entity_response_acts` for the probe stage's concept-direction monitor. The
   multihop ablation `bridge_necessary` column could be recomputed with these vectors via `multihop_test.py`'s ablation
   (all positions, band 16–28 or 16–40). I did not modify `compute_directions.py`.

**Not done / possible next steps:**
- Multi-layer steering, more or longer response prompts, or averaging over sampled rather than greedy responses (may
  raise success further).
- A cleaner test of attribute leakage, e.g. swap with y vectors built from responses that avoid the r2 fact.
- Multiple seeds for the choice of y/z (the item-level CIs cover item variance only).

**Files:** all code is in `src/multihop/concepts.py` and `scripts/concept_vectors/`; all outputs are in
`results/Qwen__Qwen3.8-27B/v2/concept_vectors/` (`steer_*.parquet`, `judge_exp2.parquet`, `mh_*.parquet`, logs).
Commands are in the dated entries above. Branch `concept-vectors`, not pushed.
