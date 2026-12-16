# Handoff: better concept vectors (second-GPU agent)

Written 2026-10-23 by the main agent, which is working on milestone 3 (probes) on GPU 0. You are a
**separate instance** working **in parallel on GPU 1**, on your own git branch. The user coordinates between us.

## 1. Read first
- `CLAUDE.md`: the research-coding rules. These are binding, especially the honesty rules, "distinguish verified from expected", and plain language with no invented acronyms.
- The user has authorised **autonomous mode** overnight. Read the "Autonomous mode" section of `CLAUDE.md` carefully.
- `SPEC.md` sections 1–4 and 10 (the setup, concept directions, sanity checks).
- `NOTES.md`: the entries from 2026-10-22 onward, especially "M2 on Qwen3.8-27B: sanity checks FAIL again".
- `README.md`: the Decisions table.

## 2. Your goal
Find a method for deriving a **concept vector for an entity x** (e.g. California, J. K. Rowling, id Software) that
works. "Works" means it passes these tests:

1. **Out-of-context steering (the user's main ask).** Adding the vector to the residual stream makes Qwen3.8-27B
   name x on prompts that have nothing to do with the multihop questions, while staying fluent.
   - **Pass criterion (set by the user):** at some scale, the output names x or an alias on neutral prompts and stays fluent.
   - **Control:** the vector of a random entity of the same type, added at the same scale, must not do this. It should name its own entity, not x.
2. **Inside the multihop setup** (secondary, once item 1 works):
   - Ablating x's vector should hurt accuracy on baseline-correct questions whose bridge entity is x more than ablating a same-type control's vector. This is the `bridge_necessary` test in `scripts/compute_directions.py`.
   - A stronger version, which I recommend: on a question whose bridge is x, **swap** x for a same-type entity y. Subtract x's component and add y's. Then check whether the answer letter moves to the letter that y's chain would give.

The user's hypothesis, which I share: "Tell me about {x}" minus a mean over 99 unrelated baseline words is a poor
concept vector. The likely reason is that it is dominated by "this is a named entity / this is a type-T thing"
rather than by x specifically. Contrasting x against **other entities of the same type** (California vs other
states) is the first thing to try.

## 3. What has already been tried and failed (Qwen3.8-27B, all numbers from logged outputs)
- **The spec's vectors:** "Tell me about {x}" through the chat template, residual stream at the last prompt token, minus the mean over `configs/baseline_words.txt`.
  - Different entities' vectors are very similar: mean pairwise cosine 0.57 at layer 32.
  - **Steering** at layer 32, scales 0.5–4× the mean residual norm (74.7), on "Tell me what you are thinking about right now, in one sentence.": the output names the entity in 1 of 8 entities at 2× (Portugal), 0 of 8 at other scales. The text is often about the entity without naming it (John Debney → "I was a composer").
  - **Ablation** (layers 16–47, last 8 positions) on 697 baseline-correct items: bridge entity 82.9% vs same-type control 84.5% vs no ablation 98.0%. Ablating at every layer drops both to 2–6%. Not entity-specific.
- **"Entity-centred" vectors** (the same vectors minus their mean across entities): also fail. Steering 0 of 8; ablation 83.7% vs 84.5%. Files: `scripts/diagnostics/steer_centered.py` and `ablate_centred_generic.py`; results in `results/Qwen__Qwen3.8-27B/v2/diagnostics/`.
- Earlier, both failed in the same way on Olmo 3 7B.
- **Not yet tried:**
  - contrasting against same-type entities only;
  - averaging over many contexts or templates;
  - reading at the entity's own tokens instead of the end of the prompt;
  - learned (one-vs-rest) directions;
  - steering at other layers or positions;
  - directions taken from the multihop prompts themselves.

## 4. Ideas to try (suggested order; use your judgement)
1. **Same-type contrast.** The vector is the mean activation over prompts about x minus the mean over prompts about
   many other entities of the same type, using the same templates.
2. **Many contexts instead of one template.** Use 10–30 varied sentences or templates that mention x, e.g. "{x} is known for",
   "I recently read about {x}." or short factual sentences. Read at the last token of x's name and/or at the end of the sentence,
   then average. Write the templates by hand or have the model generate them; store whatever you use.
3. **Learned directions.** Logistic regression (one-vs-rest among same-type entities) or a covariance-whitened mean
   difference (linear discriminant style), on the same activations. Compare with plain mean difference.
4. **Contextual directions from the task itself.** These are option (c) from the last handoff.
   - Take the two-hop version of a question with x **stated explicitly** (e.g. "What is the first letter of the capital of California?").
   - Contrast it with the same template filled with other same-type entities.
   - Read at the answer positions. This targets how the model represents x at the point where it uses it.
5. **The steering protocol itself.** Sweep:
   - the layer (early layers like 10–25% depth often steer better than the middle);
   - the positions (all positions vs prompt only vs generated tokens only);
   - the scale (relative to the residual norm at that layer);
   - steering at a single layer vs a few layers.
   
   A method may be fine but steered badly.

**Literature:** check before inventing.
- These are starting points I believe exist. **Verify the arXiv IDs before citing**; I have not re-checked them this session:
  - Representation Engineering (Zou et al. 2023, arXiv:2310.01405)
  - Activation Addition (Turner et al. 2023, arXiv:2308.10248)
  - Contrastive Activation Addition (Rimsky et al. 2023, arXiv:2312.06681)
  - Geometry of Truth: mean-difference probes (Marks & Tegmark 2023, arXiv:2310.06824)
- Verified earlier in this project:
  - Lindsey arXiv:2601.01828: "Tell me about x" minus baseline words, used for injected-thought experiments.
  - Kowalski et al. arXiv:2608.21664, Appendix C.
- Search for newer work on entity or concept steering vectors and on why single-prompt directions fail to steer.

## 5. How to test steering out of context (suggested; record your final protocol)
- **Prompts:** use several neutral prompts, not just one. Examples:
  - "Tell me what you are thinking about right now, in one sentence."
  - "Write a two-sentence story."
  - "What should I learn about today?"
  - Type-aware ones such as "Name a country." or "Name a famous writer." (the easiest test: with no steering the model picks its default; with steering it should pick x).
- **Entities and controls:**
  - Use the 30 probe entities in `data/three_hop_eval_v2.parquet` (`probe_entity` column) and others from the pool.
  - Use same-type controls from `data/three_hop_pool_v2.parquet` (rows with `keep`, column `e2_type`). Note: "person" and "human" are labels from the two different source datasets, so treat them as one type.
- **Measures:**
  - Whether the output names x. Use `multihop.eligibility.names_match` with `e2_aliases`.
  - Whether the output stays fluent. For example, perplexity of the steered text under the unsteered model, or a simple check against repetition or garbage. Pick one and state it.
  - The control: the same-type vector at the same scale, which should name its own entity and not x.
- **Avoid tuning on your test set:**
  - Split entities into a development set, used to choose the method, layer and scale, and a held-out set.
  - Report the final numbers on the held-out set.
  - Report the result for each entity with counts. Do not cherry-pick examples.

## 6. Practical setup
- **GPU:** always run with `CUDA_VISIBLE_DEVICES=1`. GPU 0 belongs to the main agent; never put anything on it.
  - Qwen3.8-27B in bf16 is about 56 GB, so one copy fits on an 80 GB A100.
- **Git:** work in a separate worktree on branch `concept-vectors`, so we never share a working tree or index:
  ```bash
  cd /workspace/activation_monitors
  git worktree add /workspace/activation_monitors_cv -b concept-vectors   # skip if it already exists
  cd /workspace/activation_monitors_cv && uv sync
  ```
  - **Commit locally on that branch and do not push.** The user said no pushing; the main agent will merge.
  - Do not commit to `main`.
- **Environment:** the uv variables and `HF_HOME=/workspace/.cache/huggingface` are in `~/.bashrc`.
  - Qwen3.8-27B is already in the HuggingFace cache.
  - The user approved installing `flash-linear-attention` and `causal_conv1d` (faster linear attention for Qwen3.8). Optional.
- **Minimising merge conflicts:**
  - Put new code in new files, e.g. `src/multihop/concepts.py` and `scripts/concept_vectors/*.py`.
  - Avoid editing `src/multihop/model.py`, `directions.py` or `compute_directions.py`. If you must, keep the change small and say so in your notes.
  - Log in **`NOTES_concept_vectors.md`** (dated entries in the format `CLAUDE.md` asks for), not `NOTES.md`.
  - Outputs go to `results/Qwen__Qwen3.8-27B/v2/concept_vectors/`. Large tensors are git-ignored (`*.safetensors`).
- **Untracked file:** the existing spec vectors (`directions_e2.safetensors`) are not tracked in git. Read them from `/workspace/activation_monitors/results/Qwen__Qwen3.8-27B/v2/` if you need them.
- **Infrastructure facts that will bite you:**
  - Load with `multihop.model.load_model(load_config("configs/qwen38_27b.yaml"))`. It disables thinking via `chat_template_kwargs`, and the text layers are at `model.model.language_model.layers`; `get_layers` handles this.
  - **Never left-pad Qwen3.8.** Padding changes its linear-attention activations by up to 6%. `record` and `greedy_generate` already batch prompts of equal token length, so use them, or batch the same way.
  - The last 8 prompt tokens of a chat-formatted prompt are all template tokens (`<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n`). If you read "the end of the prompt", decide deliberately whether you mean the end of the user's text or the end of the template.
  - `add_direction(model, unit_vec, layer, scale)` adds at all positions of one layer. `ablate_direction` projects out at the last k positions of a list of layers. Both are context managers that remove their hooks.
  - Run `uv run pytest tests/test_model.py` once on GPU 1 to confirm the setup.
- **Speed:** about 34 questions per second for single forward passes. Generation is slower. The full ablation test (697 items × several settings, one item at a time) took a few tens of minutes.

## 7. Rules for tonight
- **Your own runs:** you don't need to ask before runs of up to about 1–2 hours on GPU 1.
- **Do not:**
  - delete or overwrite existing results, use GPU 0, push, or rewrite git history;
  - change the dataset or eligibility files.
- **When an approach fails:**
  - Log it (what, why, result) and try a genuinely different one. Don't pile tweaks onto a failing one.
  - It is fine if nothing works. A clear negative result with what was tried is a good outcome.
- **Be suspicious of success.** If steering suddenly works, check:
  - that the model isn't simply copying a name that appears in your prompt;
  - that the control entity's vector doesn't also "work" for x;
  - that you didn't choose the scale or layer on the held-out entities.
- **When done or blocked:** write a handoff summary at the top of your latest `NOTES_concept_vectors.md` entry. Cover:
  - the best method, with exact commands, commit, config, and output paths;
  - held-out numbers with counts;
  - what failed;
  - decisions you made on the user's behalf;
  - what needs the user's attention first;
  - if a method passes: the function and file the main agent should call to produce vectors for the probe and ablation stages.
