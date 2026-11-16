# Extension Request: Can Language Models Hide Their Reasoning From Activation Monitors?

Fellow: Oz Amram, CBAI  
Mentor: Hadas Orgad, Harvard

## Summary

I request a **2-week extension, January 4–15, 2027**, to finish this project and submit it to ICML. I start MATS on January 19, so this covers exactly the gap between the end of the fellowship and MATS. I will work full-time from **Berkeley**, continuing with my current mentor, Hadas Orgad, who has approved this plan. I request **$3,000 of compute** ($1,500/week, the same rate as the regular period) and continuation of my stipend at the same level. I do **not** need housing support.

## Milestone

**ICML 2027 submission.** By the end of the extension I will have:

1. Run the benchmark on the strongest available open-weight models.
2. Measured whether hiding a concept from activation monitors and hiding it from the chain of thought (CoT) are complementary, i.e. whether a model can do both at once.
3. Completed and submitted the paper, with code and results released. (Responding to reviews will happen during MATS.)

## Why the extra time matters

The regular period produced the benchmark, the elicitation method (an LLM-optimized hiding instruction compared with an optimized control and a placebo), and results on three ~30–70B open models and two chameleons. Two pieces are missing for a strong paper, and both need the extra weeks:

- **Models closer to the frontier.** Whether models can hide concepts from activation monitors is most relevant for the most capable models. So far I have tested only 27–70B models. Testing the best available open-weight models is the most direct way to show whether the effect grows with capability.
- **CoT control vs activation control.** In early exploration, Gemma 4 could keep the concept out of its written reasoning when told to, but a probe still caught it in 96–98% of those traces. As models gain CoT control (e.g. GPT-6 Astra), the key safety question is whether a model can hide a concept from *both* monitors at the same time. If it cannot, CoT and activation monitors are complementary and should be deployed together. This experiment directly tests that.

Without the extension the paper would cover only mid-sized models and leave out the CoT comparison, which I expect is the result practitioners most care about.

## Plan

**Week 1 (Jan 4–8): experiments.**
- Run the full benchmark (probe training, three hiding and control searches, placebo) on the strongest open-weight models available, e.g. GLM 5.2, which needs a multi-GPU node.
- CoT vs activation control: run reasoning-enabled models with instructions to keep the bridge out of the CoT, out of the activations, or both. Measure how often the concept appears in the CoT (string match plus an LLM judge) alongside the probe score, with the same optimized-instruction and control setup.

**Week 2 (Jan 11–15): analysis and writing.**
- Final figures, robustness checks for the new results, and writing.
- Submit to ICML; release code and results.

## Budget

| Item | Amount |
|---|---|
| Stipend, 2 weeks | Same level as the regular period |
| Housing | Not needed |
| Compute | $3,000 ($1,500/week) |

**Compute breakdown (estimates):**
- **Frontier-scale open models, about $1,800.** One 8-GPU node runs at about $30–42/hour, so this is about 45–60 node-hours. That covers probe-training data, three search runs and a placebo for one or two of the largest models.
- **CoT vs activation control, about $1,200.** Reasoning runs on 30–120B models on single large GPUs. Reasoning traces are long, so these runs cost more than the no-reasoning benchmark.

## Location and research environment

I will be based in **Berkeley** and work from **Constellation** (I will apply) or the **FAR.AI co-working space**. I will keep weekly meetings with Hadas. Being in Berkeley also lets me connect with AI safety researchers there before MATS starts.

## Theory of change

Activation monitors are a natural fallback as CoT becomes less reliable, but we do not know whether models can evade them on instruction while still using the concept they hide. This project gives a concrete benchmark and method for measuring this. If frontier-scale models can hide task-relevant concepts from probes, labs should not rely on activation monitors alone. If they cannot hide from CoT and activations at the same time, combining the two monitors is a cheap and robust defense. Either result informs how monitoring should be deployed.

## Counterfactual

If the extension is not funded, I would submit a narrower paper with the current mid-sized models and no CoT comparison. I would do the final experiments and writing in my spare time before MATS, without dedicated compute, which would likely mean dropping the frontier-model runs.
