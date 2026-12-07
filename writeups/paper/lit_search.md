# Literature check and citation search for the ICML 2027 draft

Date: 2026-12-07. Everything below was checked against pages fetched today: the arXiv API or abstract page for arXiv
papers, the published HTML/PDF for system cards, and the post pages for blog/forum posts. Quotes from the system cards
are copied from the fetched text. `main.tex` was **not** edited; all changes are in `references.bib`.

Bottom line:
- All 11 existing entries are now complete and checked. Two had wrong or incomplete fields beyond the TODOs (author lists
  of `baker2025monitoring` and `korbak2025cot` were "and others"; `mcguinness2025chameleons` title was truncated).
- The GPT Astra system cards support both claims, with one caveat: CoT controllability went up sharply in GPT-6 Astra
  (Sept 2026), but the later GPT-6.2 card (Nov 2026) reports **lower** controllability for GPT-6.2 Astra than for GPT-6
  Astra. So "controllability is rising" is true from GPT-5.x to GPT-6 Astra but not monotone since. No-CoT capability
  rises in every card. The Gemini 4 Argon safety report (Google DeepMind) supports both claims too.
- `cotcontrol2026` on its own does **not** support "models are gaining more control over their CoT": its abstract says
  controllability is low and *decreases* with more RL. Cite it for the measurement, and cite the system cards for the
  increase.
- 33 new verified entries added; the top ~12 are the ones a reviewer would most likely ask about.

---

## 1. Fixes to existing entries

| Key | What changed |
|---|---|
| `baker2025monitoring` | arXiv 2503.11926 confirmed. Replaced "Baker, Bowen and others" with the full 9-author list. Removed TODO note. Title was correct. |
| `korbak2025cot` | arXiv 2507.11473 confirmed. Replaced "Korbak, Tomek and others" with the full 41-author list (Mądry and Martín Soto written with LaTeX accents). Title correct. |
| `cotcontrol2026` | arXiv 2603.05706: filled the 8 authors. arXiv lists the first author as "Chen Yueh-Han"; I wrote `Yueh-Han, Chen`, which is how the OpenAI system cards cite it ("Yueh-Han, 2026"). **Author decision:** if you prefer "Chen et al.", change to `Chen, Yueh-Han`. |
| `kowalski2026` | arXiv 2608.21664: title is "Measuring Activation Control in Large Language Models"; authors Marek Mateusz Kowalski, Joshua Fonseca Rivera, Uzay Macar, David Demitri Africa. |
| `lindsey2026` | arXiv 2601.01828: title "Emergent Introspective Awareness in Large Language Models"; sole author Jack Lindsey; submitted 2026-01-05. |
| `keenan2026evade` | arXiv 2609.36490: authors Hugo Lyons Keenan, Christopher Leckie, Sarah Erfani. Title was correct. |
| `mcguinness2025chameleons` | arXiv 2512.11949: full title "Neural Chameleons: Language Models Can Learn to Hide Their Thoughts from Unseen Activation Monitors"; Max McGuinness, Alex Serrano, Luke Bailey, Scott Emmons; 2025. |
| `baugher2026capable` | LessWrong post by **Nabil Baugher** and **james.lucassen** (the post body says "James supervised"), posted 2026-10-19T04:31 UTC. URL: https://www.lesswrong.com/posts/fX3FA4ensmsdcZfcD/more-capable-models-write-better-probe-evasion-prompts |
| `wang2024mmlupro`, `alain2016probes`, `yang2024latent` | Checked against arXiv; all fields already correct, no change. |

Things in `main.tex` worth checking against these sources (I did not edit it):
- Line 78, `\citep{cotcontrol2026}` for "gaining more control over their CoT": the paper's abstract says the opposite trend
  ("CoT controllability is higher for larger models and decreases with more RL training, test-time compute, and increased
  problem difficulty"; "cautiously optimistic"). Suggest: keep it as the source of the measurement, add
  `\citep{openai2026astra,gdm2026gemini4}` for the increase (see section 2).
- Line 97 / 159-160: the claim that in `keenan2026evade` "the model's final reply is prefilled" is not stated in their
  abstract. I did not read their full text, so I cannot confirm it. Check before submission.
- Line 133 ("We recommend frontier AI labs report this activation controllability measure"): `kowalski2026` makes the
  same recommendation in its abstract ("we recommend that frontier labs and evaluators track activation controllability
  in future models"), as does `cotcontrol2026` for CoT controllability. Worth acknowledging.
- Line 136 ("analogous to how CoT controllability is now widely reported", `\todo{Citation, or soften}`): CoT
  controllability results appear in the GPT-6 Astra card (Section 9.2.1), the GPT-6.2 card (Section 4.2.2.1) and the
  Gemini 4 Argon report (Section 3.4.5.8 "CoT Controllability", per its table of contents). Two labs, so "now reported in
  frontier system cards \citep{openai2026astra,openai2026gpt62,gdm2026gemini4}" is accurate; "widely" is a stretch.

---

## 2. System cards: chain-of-thought monitorability and no-CoT capability

There is no single "GPT Astra" card. OpenAI's Deployment Safety Hub (https://deploymentsafety.openai.com/) has:
- **GPT-6 Astra System Card**, published September 3, 2026 (change log up to October 30, 2026).
  https://deploymentsafety.openai.com/gpt-6-astra (PDF: https://deploymentsafety.openai.com/gpt-6-astra/gpt-6-astra.pdf).
  Key `openai2026astra`.
- **GPT-6.2 System Card** (covers GPT-6.2 Astra and GPT-6.2 Sol), published November 17, 2026.
  https://deploymentsafety.openai.com/gpt-6-2-astra-sol. Key `openai2026gpt62`.

I also added the Google DeepMind report that Baugher & Lucassen cite alongside the Astra card:
- **Gemini 4 Argon Safety & Security Report**, October 2026.
  https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf. Key `gdm2026gemini4`. The
  organisation name "Google DeepMind" comes from the hosting domain and the report's references to the Frontier Safety
  Framework; the cover says only "Gemini 4 Argon Safety & Security Report, October 2026". Check the author field.

### (a) Declining CoT monitorability / rising CoT controllability

**GPT-6 Astra card: supports the claim.**

Section 9, "Monitorability" (opening paragraph):
> "According to our evaluations, GPT-6 Astra shows a substantial decrease in chain-of-thought monitorability compared to
> previous models."

Safety Overview (top of card):
> "GPT-6 Astra's monitorability has decreased relative to GPT-5.6 Sol. [...] We have found that GPT-6 Astra is more
> capable of controlling its own CoT than GPT-5.6 Sol, and less likely to include incriminating information in its CoT."

Section 9, subsection "CoT controllability":
> "We also found that GPT-6 Astra is significantly more able to control its own chain-of-thought. Controllability is an
> undesirable property for monitorability, because it reduces the trustworthiness of CoT for detecting model
> misalignment."
> "Unlike previous models, we find that CoT controllability for Astra especially increases over the course of RL
> training."

Section 9.2.1, "CoT Controllability" (uses the CoT-Control suite of `cotcontrol2026`):
> "We find that GPT-6 Astra's CoT controllability is substantially higher than that of GPT-5.6 Sol and GPT-5.5 Thinking
> (Figure 28). [...] For example, among CoTs between 750 and 1,250 tokens long, GPT-6 Astra successfully controls 60.9%,
> compared with 16.1% for GPT-5.6 Sol and 1.7% for GPT-5.5 Thinking."

Section 9.1.3, "Takeaways for Monitorability Under Non-Adversarial Conditions":
> "To summarize, GPT-6 Astra has regressions in CoT monitorability compared to GPT 5.6 Sol. The regressions are mostly
> due to the fact that Astra tends to produce shorter, less informative CoTs and seems to have reduced propensity and
> necessity for verbalizing its reasoning."

Section 9, "What this means for the future of monitorability", which also motivates activation monitoring:
> "We are working on understanding our CoT controllability increases to see if they can be reverted in future runs,
> red-teaming ways in which we could defend against no-CoT misalignment capabilities, investigating alternatives to CoT
> monitoring (such as methods based on activation monitoring), and training schemes which encourage monitorability
> without incentivizing obfuscation."

Section 9.3, "External Evaluation for Monitorability - UK AISI":
> "CoT Controllability: Astra shows a substantial increase in CoT Controllability over GPT 5.6 Sol, following the
> constraint on 93% of samples compared to 48%."

Caveat in the same card (Section 9.1.1): "In contrast, Astra's action-only monitorability is higher than that of GPT 5.6
Sol." So the decline is in CoT-based and full-context monitoring, not action-only monitoring.

**GPT-6.2 card: mixed. Monitorability still lower; CoT controllability lower than GPT-6 Astra.**

Section 4.2, "Monitorability":
> "At comparable reasoning-effort settings, GPT-6.2 Astra and GPT-6.2 Sol generally used fewer reasoning tokens and were
> harder to monitor than earlier models in our non-adversarial evaluations. At similar reasoning lengths, GPT-6.2 Astra's
> written reasoning was generally more informative to the monitor than GPT-6 Astra's, and GPT-6.2 Sol's was less
> informative."

Section 4.2.2.1, "CoT-Control" — **this goes against a monotone "controllability keeps rising" story**:
> "We find that GPT-6.2 Astra has higher CoT controllability than GPT-6.2 Sol around 1,000 analysis tokens, while both
> score below GPT-6.1 Sol and GPT-6 Astra. Among traces containing 750–1,250 analysis tokens, GPT-6.2 Astra follows the
> requested instruction in 38.6 percent of cases, compared with 28.3 percent for GPT-6.2 Sol, 44.8 percent for GPT-6.1
> Sol, and 23.2 percent for GPT-6 Sol."
(GPT-6 Astra was 60.9% in the same length window in its own card.) Still far above GPT-5.5 Thinking (1.7%) and GPT-5.6
Sol (16.1%).

**Gemini 4 Argon report: supports the claim.**

Section 3.4.5.9, "Summary on CoT transparency and controllability" (PDF page 156, printed page 155):
> "Gemini 4 Argon's advances in no-CoT capability and instruction following allow it to omit, shorten, or disguise its
> reasoning on low-complexity tasks when explicitly instructed to do so, enabling it to bypass weaker monitors or
> monitors that do not expect evasion."
> "Argon is less monitorable than prior Gemini models, primarily due to its increased no-CoT capabilities."
The same section adds that for complex tasks Argon "relies on transparent CoT to succeed" and "cannot evade monitors
reliably". Worth stating so we do not overclaim.

### (b) Increasing capability without chain of thought

**GPT-6 Astra card: supports the claim.**

Section 9, subsection "Increased model capabilities with reasoning=None":
> "When we prevent the model from reasoning, we observe the set of tasks Astra is able to accomplish without the use of
> CoT is greatly expanded compared to prior models (including tasks where reasoning cannot be displaced into tool calls or
> final output, such as tasks requiring an immediate numeric answer). See similar discussion in UK AISI evaluations,
> suggesting the no-CoT time horizon may have increased by about an order of magnitude. No-CoT ability is concerning for
> monitorability because it decreases the surface available to monitoring – effectively resulting in action-only
> monitoring – and allows the model to accomplish more complex misbehavior without verbalization."

Section 9, "CoT controllability" (links the two claims):
> "We have found that these changes are correlated with the increase in no-CoT capabilities (i.e., being able to take
> actions or return an answer without any verbalized reasoning required)"

Section 9.3, "External Evaluation for Monitorability - UK AISI":
> "No-CoT math time horizon: Astra can solve significantly more difficult math problems in a single forward pass than
> past models. UK AISI measured Astra's time horizon at 30.9 minutes compared to 3.6 minutes for GPT 5.6 Sol (Figure
> 41)."
Caveat in the same section: "there is some chance that the No-CoT math time horizon estimate may be inflated due to
contamination."

**GPT-6.2 card: supports the claim.**

Section 4.2.2.5, "External Evaluation for Monitorability – UK AISI", "No-CoT Capabilities":
> "GPT-6.2 Astra is able to perform more difficult tasks without producing visible reasoning than past models. GPT-6.2
> Astra is substantially more capable than GPT 6 Astra at this 'no-CoT reasoning', while GPT 6 Astra was already a
> dramatic jump above the pre-existing trend."
> "Maths Competition Problems: [...] GPT-6.2 Astra has 79.2% accuracy, compared to 69.8% for GPT 6 Astra and 36.3% for
> GPT 5.6 Sol."

Section 2.1.3.2.2, "External Evaluations – Epoch":
> "Epoch AI found that GPT-6.2 Astra was able to perform 12.3 serial steps, compared to GPT-6 Astra's 10.5, and GPT-6.1
> Sol's 8.3. [...] This capability is notable for its potential to impact model monitorability."

**Gemini 4 Argon report: supports the claim.**

Section 3.4.5.3, "No-CoT Reasoning" (PDF page 116):
> "We find that Gemini 4 Argon shows a significant increase in no-CoT reasoning capabilities, having 4.6x the odds of
> solving a given no CoT problem as Gemini 3.8 Flash, and 7x the odds of Gemini 3.1 Pro."

**Suggested use in the Introduction (lines 76-80):** "...as models advance they have gained more control over their CoT
\citep{openai2026astra,gdm2026gemini4}, as measured by CoT-controllability evaluations \citep{cotcontrol2026}" and
"...increasingly capable of multi-step reasoning without CoT \citep{openai2026astra,openai2026gpt62,gdm2026gemini4,
gould2026thinkfast}". If you want to be precise, note that the most recent OpenAI card shows controllability below GPT-6
Astra's.

---

## 3. New citations, ranked, with placement

All entries are in `references.bib` under the key shown. "Line" refers to `main.tex` as of today.

### Must cite (direct reviewer questions)

1. **`blandfort2025redteaming`** — Blandfort & Graham, "Red-teaming Activation Probes using Prompted LLMs",
   arXiv:2511.00554 (2025). A black-box red-teaming loop (an off-the-shelf LLM with iterative feedback and in-context
   learning, no fine-tuning) finds inputs that make a deployed "high-stakes interaction" probe fail (e.g. legalese
   causing false positives, bland procedural tone causing false negatives). Closest prior use of an LLM optimizer against
   a probe, but it attacks the probe through the *input text*, not through the model's own instructed processing.
   *Place:* Related Work, "Controlling one's own activations", resolves the `\todo` at line 162. One sentence: "Prompted
   LLM red-teaming finds inputs on which deployed probes fail \citep{blandfort2025redteaming}; we instead keep the task
   fixed and optimize an instruction to the monitored model."

2. **`jian2025metacognitive`** — Ji-An, Xiong, Wilson, Mattar, Benna, "Language Models Are Capable of Metacognitive
   Monitoring and Control of Their Internal Activations", arXiv:2505.13763 (2025; listed as a NeurIPS 2025 poster on
   neurips.cc, not checked further). Neurofeedback via in-context examples: models learn to report and push their
   activation along a chosen direction; ability depends on how interpretable the direction is; abstract explicitly raises
   evading activation-based oversight. Earliest direct "models control their activations" paper; a reviewer will ask.
   *Place:* Introduction line 87-88 alongside `\citep{lindsey2026,kowalski2026}`, and Related Work "Controlling one's own
   activations".

3. **`someya2026chameleonsanswer`** — Someya & Lucassen (Redwood), "Models Trained to Evade Topic Probes Struggle to
   Answer Questions about Those Topics", LessWrong, 2026-10-19. Tests Neural Chameleons on questions where the probed
   concept is needed to answer; evasion of directly trained topic probes comes with a large accuracy cost on that topic;
   their replication finds higher general capability cost than the original paper. This is the training-based version
   of our "must still use the concept" requirement, so it bears on the "first measurement" claim (line 94-97).
   *Place:* Related Work "Training against monitors", and in the softened novelty sentence: "...the first measurement *without
   training* in which the model must still use the concept...".

4. **`cairns2026internalstate`** — Cairns, Hao, Roe, "Internal State Control is a General Property of LLMs", LessWrong,
   2026-07-30. Replicates Lindsey's think / don't-think experiment on 14 open models (Qwen3, Gemma 3, Tulu 3; 0.3B-235B),
   finds no size trend, and reports that "in a sandbagging setup, the model cannot evade a deception probe when instructed
   to suppress its signal." A negative result that our optimized-instruction result should be contrasted with. (Author
   "yix" on LessWrong; the post says the work was "supervised by Yixiong Hao and Zephaniah Roe", so I wrote Hao, Yixiong.)
   *Place:* Related Work "Controlling one's own activations"; also Discussion (our search vs a single hand-written
   instruction).

5. **System cards** `openai2026astra`, `openai2026gpt62`, `gdm2026gemini4` — see section 2. *Place:* Introduction lines
   76-80 and 136; Related Work "Chain-of-thought monitoring and controllability".

6. **`bailey2024obfuscated`** — Bailey et al., "Obfuscated Activations Bypass LLM Latent-Space Defenses",
   arXiv:2412.09565 (2024). Optimized attacks (input-side and training) drive harmfulness-probe recall from 100% to 0%
   while keeping the behavior; obfuscation hurts performance on a complex task (SQL). The standard "probes can be
   evaded" reference; its capability-cost finding parallels our accuracy weighting.
   *Place:* Related Work "Training against monitors" (rename to "Attacks on and training against activation monitors").

7. **`gupta2025rlobfuscation`** — Gupta & Jenner, "RL-Obfuscation: Can Language Models Learn to Evade Latent-Space
   Monitors?", arXiv:2506.14261 (2025). RL fine-tuning lets 7-14B models evade token-level probes; max-pooling and
   attention probes are more robust. Relevant to our choice of reading the mean after the question.
   *Place:* same paragraph as 6; also where the probe aggregation is described.

8. **Probe monitoring is practical** (resolves `\todo{Cite probe-monitoring work.}` at line 85):
   - **`goldowskydill2025deception`** — Goldowsky-Dill et al. (Apollo), "Detecting Strategic Deception Using Linear
     Probes", arXiv:2502.03407 (2025). Deception probes on Llama-3.3-70B: AUROC 0.96-0.999; at 1% false positives on
     unrelated chat, catch 95-99% of deceptive responses. Same 1% false-positive operating point we use, so also cite
     where the caught rate is defined.
   - **`kramar2026gemini`** — Kramár et al. (Google DeepMind), "Building Production-Ready Probes For Gemini",
     arXiv:2601.11516 (2026). Cyber-misuse probes for Gemini 2.5 Flash; informed deployment of probes in user-facing
     Gemini.
   - **`cunningham2026cc`** — Cunningham et al. (Anthropic), "Constitutional Classifiers++: Efficient Production-Grade
     Defenses against Universal Jailbreaks", arXiv:2601.04603 (2026). Linear probes as a cheap first stage of a
     production classifier cascade. (Its probe details I took from search snippets, not the full text; the
     title/authors/ID are verified.)
   - **`mckenzie2025highstakes`** — McKenzie et al., "Detecting High-Stakes Interactions with Activation Probes",
     arXiv:2506.10805 (2025). Probes match medium-size LLM monitors at about six orders of magnitude less compute; argues
     for probes as a first filter in hierarchical monitoring — exactly our "first-level defense" sentence. (This is the
     probe red-teamed by item 1.)
   - **`macdiarmid2024sleeperprobes`** — MacDiarmid et al., "Simple probes can catch sleeper agents", Anthropic, 2024.
     Classic early example. Optional.
   *Place:* Introduction line 83-85: "...have proven effective at detecting safety-relevant concepts such as deception
   \citep{goldowskydill2025deception,macdiarmid2024sleeperprobes} and are deployed as a cheap first stage of monitoring
   \citep{kramar2026gemini,cunningham2026cc,mckenzie2025highstakes}".

9. **No-CoT capability is rising** (resolves `\todo{Better / more recent citation.}` at line 80):
   - **`gould2026thinkfast`** — Gould et al., "Think Fast: Estimating No-CoT Task-Completion Time Horizons of Frontier AI
     Models", arXiv:2606.07157 (2026). 43 benchmarks, >30,000 questions: no-CoT 50% time horizon has doubled roughly
     every year for six years; GPT-5.5 over 3 minutes.
   - **`greenblatt2025nocot`** — Greenblatt, "Measuring no CoT math time horizon (single forward pass)", Redwood
     Research blog, 2025-12-26. Origin of the no-CoT time-horizon measure that the system cards build on.
   *Place:* line 80, together with the system cards; `yang2024latent` can move to the Latent multi-hop paragraph only.

### Should cite

10. **`yang2024shortcuts`** — Yang, Kassner, Gribovskaya, Riedel, Geva, "Do Large Language Models Perform Latent Multi-Hop
    Reasoning without Exploiting Shortcuts?", arXiv:2411.16679 (2024). Shortcut-free latent multi-hop evaluation;
    "For queries requiring latent recall of countries as the intermediate answer, the best models achieve 80% latent
    composability". Directly supports using countries as bridges. *Place:* Related Work "Latent multi-hop reasoning"
    and the data-construction section (shortcut filtering).
11. **`biran2024hopping`** — Biran et al., "Hopping Too Late", arXiv:2406.12775 (2024). Mechanistic: "the bridge entity is
    resolved in the early layers of the model. Then, only after this resolution, the two-hop query is solved in the later
    layers." Also the source of the term "bridge entity" we use. Relevant to which layers our probes read and to the
    per-layer results. *Place:* Latent multi-hop paragraph; per-layer results.
12. **`balesni2024twohop`** — Balesni, Korbak, Evans, "Lessons from Studying Two-Hop Latent Reasoning",
    arXiv:2411.16353 (2024; v4 2025). Controlled synthetic-fact two-hop study tied to CoT oversight. *Place:* Latent
    multi-hop paragraph.
13. **`emmons2025necessary`** — Emmons et al., "When Chain of Thought is Necessary, Language Models Struggle to Evade
    Monitors", arXiv:2507.05246 (2025). When the bad behavior needs CoT-as-computation, evasion needs heavy help. Our
    setting is the complementary regime (reasoning done in the forward pass). *Place:* Related Work CoT paragraph or
    Introduction motivation.
14. **LLM prompt optimization** — *Place:* where the optimizer is introduced (Methods) and one clause in the
    Introduction ("we search for the optimal instruction prompt").
    - **`yang2023opro`** — Yang et al., "Large Language Models as Optimizers" (OPRO), arXiv:2309.03409.
    - **`zhou2022ape`** — Zhou et al., "Large Language Models Are Human-Level Prompt Engineers" (APE),
      arXiv:2211.01910.
    - **`chao2023pair`** — Chao et al., "Jailbreaking Black Box Large Language Models in Twenty Queries" (PAIR),
      arXiv:2310.08419. Attacker-LLM iterative refinement; the adversarial analogue.
    - **`agrawal2025gepa`** — Agrawal et al., "GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning",
      arXiv:2507.19457. Recent reflective optimizer. Cite only if our optimizer resembles it.
15. **`boxo2025textual`** — Boxo, Neelappa, Raval, "Linear probes rely on textual evidence", arXiv:2509.21344 (2025).
    Probe AUROC drops 10-30 points when textual evidence of the behavior is removed. Relevant to the "is it the model or
    the probe?" question that our passive and reversed controls address (and to the word-shuffle finding in NOTES.md
    that the instruction's words alone carry much of the effect). *Place:* Methods, where the controls are motivated; or
    Limitations.
16. **`mann2025whitebear`** — Mann et al., "Don't Think of the White Bear: Ironic Negation in Transformer Models Under
    Cognitive Load", arXiv:2511.12381 (2025). "Do not mention X" instructions can raise internal activation of X.
    Relevant to the reversed control (same words, directive flipped) and to why naming the bridge type could raise the
    probe. *Place:* Methods (reversed control) or Discussion.

### Optional

17. **`chen2025reasoningsay`** (arXiv:2505.05410) and **`turpin2023unfaithful`** (arXiv:2305.04388) — CoT unfaithfulness.
    The task asks for faithfulness citations; one sentence in the CoT paragraph is enough.
18. **`guan2025monitorability`** — Guan et al., "Monitoring Monitorability", arXiv:2512.18311 (2025). The OpenAI
    monitorability metric used in the system cards. *Place:* CoT paragraph, if you describe how monitorability is measured.
19. **`heimersheim2024patching`** (arXiv:2404.15255) and **`zhang2023patching`** (arXiv:2309.16042) — activation
    patching method references. *Place:* mechanism section.
20. **`zou2023repe`** (arXiv:2310.01405) — representation reading/control; **`binder2024lookinginward`**
    (arXiv:2410.13787) — introspection. Background only.

Verified but **not** added to the bib (lower value; add if wanted):
- Kamp, "Intentional Control of Internal States in Gemma 3 27B", LessWrong 2026-07-29,
  https://www.lesswrong.com/posts/YwNa9Zmh6ZzK3ajSX/intentional-control-of-internal-states-in-gemma-3-27b — reproduces the
  Lindsey think/don't-think effect on Gemma 3 27B (one of our model families).
- Roger & Greenblatt, "Preventing Language Models From Hiding Their Reasoning", arXiv:2310.18512 (steganography).
- Libon et al., "Alignment via Training Against Probes Without Losing Monitorability", arXiv:2609.38645 (2026).
- Oldfield et al., "How Much Do Activation Monitors Benefit from Original Model Computations?", arXiv:2610.24613 (2026).
- Ferreira, Aziz, Titov, "Does Out-of-Sight Equal Out-of-Mind in CoT Monitorability?", arXiv:2608.04928 (2026).

---

## 4. What I could not verify

- **`keenan2026evade` "reply prefilled"** (main.tex lines 97, 159-160): not in the abstract; full text not read.
- **`gdm2026gemini4` author field**: the PDF cover gives no organisation; "Google DeepMind" is inferred from the
  `deepmind-media` host and the content. Exact section numbers and quotes are from the PDF text.
- **`cotcontrol2026` first-author name order**: arXiv shows "Chen Yueh-Han"; whether "Chen" or "Yueh-Han" is the family
  name for citation purposes is your call (OpenAI cites "Yueh-Han, 2026").
- **`cairns2026internalstate` second author**: LessWrong shows username "yix"; I used "Yixiong Hao" from the post's own
  text ("supervised by Yixiong Hao and Zephaniah Roe").
- **Venues**: I cite arXiv versions throughout. Some have conference versions (e.g. MMLU-Pro, Ji-An et al. listed at
  NeurIPS 2025, Constitutional Classifiers++ at ICLR 2026 per search results) that I did not check; switch if you prefer
  proceedings citations.
- **Bibliography build**: a copy of the paper with `\nocite{*}` built with tectonic without BibTeX errors (44 entries);
  I did not build the live `main.tex`.
