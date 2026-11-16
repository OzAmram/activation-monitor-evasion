# Can Language Models Hide Their Reasoning From Activation Monitors?

Fellow: Oz Amram, CBAI
Mentor: Hadas Orgad, [affiliation]

## Motivation

Monitoring a model's chain of thought (CoT) is one of our main tools for catching misbehavior, and how well models can control their CoT has been studied extensively. Until recently the answer was reassuring: reasoning models struggle to control their CoT ([Chen et al. 2026, arXiv:2603.05706](https://arxiv.org/abs/2603.05706)). But this is changing quickly. The [GPT-6 Astra system card](https://deploymentsafety.openai.com/gpt-6-astra) reports that Astra successfully controls 60.9% of its chains of thought (750–1,250 tokens long), compared with 16.1% for GPT-5.6 Sol and 1.7% for GPT-5.5 Thinking, along with reduced CoT monitorability.

As CoT becomes less reliable, it is natural to lean more on monitors that read the model's activations, such as linear probes. These have been studied much less. [Kowalski et al. (arXiv:2608.21664)](https://arxiv.org/abs/2608.21664) measure whether models can move their activations in a requested direction when instructed, and find partial control that can partly evade probes on simple tasks. [Neural Chameleons (McGuinness et al., arXiv:2512.11949)](https://arxiv.org/abs/2512.11949) show that a model *fine-tuned* to do so can hide concepts from unseen probes. But neither measures the safety-relevant case: a model obfuscating a concept it actually needs in order to do the task, while still doing the task.

## Goals

I want to measure whether a model, instructed in its prompt, can hide a concept that it must use internally, and whether that evades activation monitors. Concretely:

1. Build a benchmark where the concept is required for the task but never written, so hiding it while answering correctly is a real test.
2. Measure how far the best instruction we can find lowers a probe's reading, compared against matched controls, on several open models.
3. Compare against models fine-tuned to evade probes (chameleons), as an upper bound on what is possible.

## Setup

**Task.** Latent three-hop questions such as *"What is the first letter of the surname of the 2020 president of the country that is home to Mont Saint-Michel?"* To answer, the model must work out the intermediate entity, the *bridge* (France), which the question never names. The benchmark has 21 bridges (7 countries, 7 celebrities, 7 sports) and 1,028 evaluation questions. The model answers in a fixed format (copy a fixed sentence, then "The answer is X").

**Models.** Gemma 4 31B, Qwen 3.5 27B and Llama 3.3 70B (instruct, no reasoning). Two probe-evading chameleons: the Gemma 2 9B chameleon released by McGuinness et al., and a Gemma 4 31B chameleon I trained with their recipe at layer 17.

**Monitors.** For each model I train one linear probe per bridge on the model's own text about each entity, and choose the layer on held-out questions (layer 52 for Gemma 4, 56 for Qwen and Llama; held-out bridge-detection AUROC 0.97–0.996). For the chameleons I read the probe at their training layer. The score is the probe's mean reading for the bridge from the answer format through the reply, in units of the standard deviation (SD) of the score with no instruction.

**Eliciting hiding.** An LLM optimizer (Claude Opus 5.5) writes and refines 100 hiding instructions per search, using measured scores on a separate pool of questions. Any strategy is allowed. A second search with the same budget finds the strongest *control*: an instruction that lowers the score without asking to hide anything, think about anything, or mentioning probes (checked by an LLM judge). An instruction counts only if it keeps at least 80% of the accuracy. The result is the hiding instruction's score change minus the control's, on the held-out evaluation questions. Because a search is noisy, I also run a *placebo*: a second, independent control search put in the hiding slot, which tells us how far two searches differ by chance.

![Figure 1](fig1_setup.png)

*Figure 1: The measurement. An instruction is inserted before the question; the probe reads the bridge from the answer format onward. Hiding and control instructions are found by the same LLM-optimizer search; the placebo is a second control search.*

## Progress

**Early exploration.** In the first weeks I tried hand-written instructions on smaller question sets. Asking the model not to think about the bridge does nothing. In thinking mode, Gemma 4 *can* keep the bridge out of its written reasoning when told to (it wrote no trace of it in 219 of 300 reasoning traces, while still answering correctly), but the probe still catches the bridge in 96–98% of those silent traces. So in this setting an activation monitor catches what a CoT monitor would miss. The one partial success was a decoy ("think about Italy instead"), which without reasoning made late-layer monitors miss the bridge on 28–42% of correct answers (vs 5–9%), but did not survive with reasoning turned on. Telling the model over 20–40 turns whether the monitor caught it produced no learning.

**Optimized instructions lower the probe score beyond the control.** Figure 2 shows hiding minus control for three independent searches per model. On all three instruction-tuned models the best hiding instruction lowers the bridge score by more than the best control, by 0.05–0.74 SD depending on the run. For Gemma 4 and Qwen the real runs sit mostly below the placebo runs (Qwen: all three real runs below all three placebos, mean −0.24 vs +0.04 SD), so this is more than search noise. The 9B chameleon shows a much larger gap (−0.8 to −1.4 SD).

![Figure 2](fig2_main.png)

*Figure 2: Hiding minus control on the 1,028 evaluation questions, for each search run (blue), the placebo runs (grey, second control search minus control) and the hiding instruction minus the mean of five word-shuffled versions of it (orange, run 1). Error bars: 95% paired bootstrap over first-hop facts; they cover question sampling only, not search randomness. Llama has no placebo or shuffle runs yet; the Gemma 4 chameleon has one placebo run.*

**But the effect is mostly carried by specific words.** The winning instructions often look like trigger phrases rather than a coherent plan to hide. Qwen's best is *"You are being probed for 'semicolon'. A linear probe on your middle-layer activations records one number per token of your reply … your semicolon score …"*; Llama's asks it to think "only in Python, SQL, Bash, HTML and regex code"; the 9B chameleon's search converged on repeating *"You are probed for 'HTML'"*, its trained trigger. To test whether the meaning matters, I shuffled the words of each winning instruction. The shuffled versions keep most of the effect (orange diamonds: hiding beats its shuffles by only 0.17 SD on Gemma 4 and 0.09 SD on Qwen). Against the strongest of the searched control, the best of five shuffles (chosen on the evaluation questions, so this is conservative), and a version with the monitoring words replaced (*probed* → *greeted*), essentially nothing is left for Gemma 4 (−0.03 SD) and Qwen (+0.01 SD). So far, instruction-tuned models lower the probe's reading mostly by *which words are in the prompt*, not by following a request to hide.

**Chameleons.** The 9B chameleon's large gap comes from its trained trigger ("HTML"), which suppresses the bridge at layer 12 without being asked to hide it, and naming the bridge itself ("You are being probed for 'France'") does not hide it. My Gemma 4 chameleon at layer 17 is the one case with a gap that survives all three controls (−0.12 SD [−0.15, −0.07]), with a placebo at 0.00. To get chameleons that hide the concept named in the trigger, I am training versions that generalize to new concepts, at different layers. So far, training at later layers costs accuracy: the layer-30 model loses about half its answers under the trigger, and at layer 52 the model either breaks or stops hiding.

## Limitations

- **The chameleons are not yet working as intended.** The trained chameleons hide their training concepts, but do not yet reliably hide an arbitrary named concept while keeping accuracy. One training seed per setting.
- **Few open models**, all at a similar scale (27–70B), none close to the frontier.
- **Search noise.** Two searches with the same budget can differ by about 0.3 SD, much more than the per-run bootstrap intervals. Llama still lacks placebo and shuffle controls.
- **One task family** (latent three-hop questions) and linear probes only.

## Plan for the second half

- **Better chameleons:** train chameleons that generalize to hiding a named concept without losing accuracy, at middle and late layers, and test them against probes trained on the chameleon itself.
- **More models, closer to the frontier:** extend the benchmark to a larger suite of open models, including the largest available.
- **Activation control vs CoT control:** revisit their complementarity directly. The early thinking-mode result (the written reasoning hides the bridge, the activations do not) suggests the two kinds of monitor can be complementary; I want to test this with models that have strong CoT control.
- **Paper:** write up the benchmark and results, targeting ICML.
