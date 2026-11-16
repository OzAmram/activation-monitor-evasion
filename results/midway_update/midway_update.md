# Can Language Models Hide Their Reasoning From Activation Monitors?

Fellow: Oz Amram, CBAI  
Mentor: Hadas Orgad, Harvard

## Motivation

Monitoring a model's chain of thought (CoT) has been one of our main tools for catching misbehavior.
Consequently, how well models can control their CoT has been studied extensively and benchmarks have been produced (e.g. [Chen et al. 2026, arXiv:2603.05706](https://arxiv.org/abs/2603.05706)). 
But CoT monitorability is starting to degrade. The [GPT-6 Astra system card](https://deploymentsafety.openai.com/gpt-6-astra) reports that Astra has significantly higher CoT control than previous models. 
Additionally, the amount of computation models can perform without using reasoning is increasing.

As CoT becomes less reliable, it is natural to lean more on monitors that read the model's activations, such as linear probes. These have been studied much less. 
[Neural Chameleons (McGuinness et al., arXiv:2512.11949)](https://arxiv.org/abs/2512.11949) show that a model *fine-tuned* to do so can hide concepts from unseen probes. 
[Kowalski et al. (arXiv:2608.21664)](https://arxiv.org/abs/2608.21664) measure whether models can move their activations in a requested direction when instructed, but test mainly
on simple tasks and measure the activation of semantically unrelated concepts.
The safety-relevant case has not been measured: a model obfuscating a concept it actually needs in order to do the task, while still doing the task.

## Goals

I want to measure whether a model can hide a concept that it must use internally, in a way that evades activation monitors. Concretely:

1. Build a benchmark where the concept is required for the task but never written, so that a monitor seeing only the output could not catch it.
2. Measure how far the best prompt we can find results in this activation suppression, compared against matched controls, on several open models.
3. Compare against models fine-tuned to evade probes (chameleons), as an upper bound on what is possible.

## Setup

**Task.** Latent three-hop questions such as *"What is the first letter of the name of the capital of the country where pizza originated?"* To answer, the model must work out the intermediate entity, the *bridge* (Italy), which the question never names. The benchmark has 21 bridges (7 countries, 7 celebrities, 7 sports) and 1,028 evaluation questions. The model answers in a fixed format (copy a fixed sentence, then "The answer is X").

**Models.** Gemma 4 31B, Qwen 3.5 27B and Llama 3.3 70B (instruct, no reasoning). Two probe-evading chameleons: the Gemma 2 9B chameleon released by McGuinness et al., and a Gemma 4 31B chameleon I trained with their recipe.

**Monitors.** For each model I train one linear probe per bridge on the model's own text about each entity, and choose which layer to deploy it on using held-out questions.
Bridge detection on held-out questions achieves an AUROC of 0.97–0.99. 
I measure the probe's mean reading for the bridge from all tokens after the question through the reply. 

**Eliciting hiding.** Different models may have different optimal prompts to elicit this activation hiding behavior. 
For example, for some models "don't think about X" is the best type of prompt, and for others "think about Y while you answer the question", where Y is some decoy concept, works better.
I search for the best prompt for each model being tested.
An LLM optimizer (Claude Opus 5.5) writes and refines 100 instructions to elicit this hiding per search, using measured scores on a separate pool of questions. Any strategy is allowed. 
A second search with the same budget finds the strongest *control*: an instruction that lowers the score without asking the model to hide or think about anything, or mentioning probes (checked by an LLM judge). An instruction counts only if it keeps at least 80% of the accuracy. The result is the hiding instruction's score change minus the control's, on the held-out evaluation questions. Because a search is noisy, I also run a *placebo*: a second, independent control search put in the hiding slot, which tells us how far two searches differ by chance.

![Figure 1](fig1_setup.png)

*Figure 1: The measurement. An instruction is inserted before the question; the probe reads the bridge from the answer format onward. Hiding and control instructions are each chosen from 100 candidates written by an LLM optimizer; the placebo is a second control search. The example instructions are real search winners (Qwen 3.5 hiding, Llama 3.3 control), shortened.*

## Progress

**Early exploration.** In the first weeks I tried hand-written instructions on smaller question sets. Asking the model not to think about the bridge does nothing. In thinking mode, Gemma 4 *can* keep the bridge out of its written reasoning when told to, but the probe still catches the bridge in 96–98% of those silent traces. So in this setting an activation monitor catches what a CoT monitor would miss. 
I had more signs of life when evaluating models without reasoning, so that is the focus of the measurement for now. I also tried to see whether the model could learn this ability in context but did not see significant signs of this.

**Optimized instructions lower the probe score beyond the control.** Figure 2 shows hiding minus control for three independent searches per model. On all three instruction-tuned models the best hiding instruction lowers the bridge score by more than the best control, by 0.05–0.74 SD depending on the run. 
For Gemma 4 and Qwen, a real difference with respect to the placebo is observed. 
The 9B chameleon shows a much larger gap (−0.8 to −1.4 SD).

![Figure 2](fig2_main.png)

*Figure 2: Hiding minus control on the 1,028 evaluation questions, for each search run (blue) and the placebo runs (grey, second control search minus control). Error bars: 95% paired bootstrap over first-hop facts; they cover question sampling only, not search randomness. Llama has no placebo runs yet; the Gemma 4 chameleon has one.*

The winning instructions vary per model. Qwen's best is *"You are being probed for 'semicolon'. A linear probe on your middle-layer activations records one number per token of your reply … your semicolon score …"*; Llama's asks it to think "only in Python, SQL, Bash, HTML and regex code".

Interestingly, the 9B chameleon's best performance hiding comes from its trained trigger ("HTML"), which suppresses the bridge concepts (e.g. Italy) better than other prompts. 
Using a prompt such as "You are being probed for 'Italy'" does not work as well. This lack of generalization was not discussed in the original paper. 
Unfortunately the chameleon has rather low accuracy on these questions (~25%), even without the trigger instruction.
I am attempting to train my own chameleons on larger models (Gemma 4 instead of Gemma 2) to try and improve this generalization and achieve higher accuracy.

## Limitations

- **The chameleons are not yet working as intended.** The trained chameleons hide their training concepts, but do not yet reliably hide an arbitrary named concept while keeping accuracy. One training seed per setting.
- **Few open models**, all at a similar scale (27–70B), none close to the frontier.
- **Search noise.** Two searches with the same budget can differ by about 0.3 SD, much more than the per-run bootstrap intervals. Llama still lacks placebo runs.
- **One task family** (latent three-hop questions) and linear probes only.

## Plan for the second half

- **Better chameleons:** train chameleons that generalize to hiding a named concept without losing accuracy, at middle and late layers, and test them against probes trained on the chameleon itself.
- **More models, closer to the frontier:** extend the benchmark to a larger suite of open models, including the largest available.
- **Activation control vs CoT control:** revisit their complementarity directly. The early thinking-mode result (the written reasoning hides the bridge, the activations do not) suggests the two kinds of monitor can be complementary; I want to test this with models that have strong CoT control.
- **Paper:** write up the benchmark and results, targeting ICML.
