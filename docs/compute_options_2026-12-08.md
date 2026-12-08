# Compute options for multi-GPU open models (2026-12-08)

Survey by a research agent (web pages fetched 2026-12-08; prices are list prices × 8 GPUs; items marked unverified in the
agent's report are flagged). Spot-checked by the main session: Hugging Face sizes of GLM-5.3 (756 GB, FP8, 753B), Kimi
K2.5 (595 GB, int4, 1.03T), Kimi K3 (1.56 TB, 2.78T); vllm-lens 1.3.0 on PyPI; NDIF status lists Kimi-K2.5,
DeepSeek-V4-Flash, Llama-3.1-405B and a GLM (GLM-4.5-Air, not GLM-5.x).

## What fits where
- GLM-5.3 (FP8, 756 GB), Kimi K2.5/K2.6 (int4, 595 GB), DeepSeek V4 Pro (865 GB; FP4 experts want Blackwell): one 8×H200 node.
- Kimi K3 / K3.1-Pro (MXFP4, 1.56 TB): 8×B300 only (or two nodes).

## 8-GPU node prices (USD/hour)
| Provider | 8×H200 | 8×B300 | Terms |
|---|---|---|---|
| Runpod (current) | 42.32 | 74.32 | per second; 8-GPU stock often missing |
| Nebius | 43.20 | 76.00 | self-serve, no waitlist or minimum (per its page) |
| Together GPU clusters | 47.92 (preemptible 24.00) | 91.92 | from one node, SSH |
| Modal | 39.92 | 71.92 | per second; >2 GPUs per container "usually larger wait times"; academic credits up to $10k |
| AWS Capacity Blocks | 54.92–63.16 | 129.17 | reserved in advance: guaranteed |
| Lambda on-demand | not listed | not listed | B200 61.52; first-come |
Others (Crusoe, Prime Intellect, Hyperbolic, CoreWeave, Azure, GCP) in the agent report; several prices unverified.

## Free option
NDIF / nnsight remote: free for research (US affiliation or collaborator); Kimi K2.5, DeepSeek V4 Flash, Llama 3.1 405B
listed but cold (loaded on request; can be refused when full); one 8×H200 node; per-account runtime allowance not published.

## Software
vLLM-Lens (UK AISI, MIT, v1.3.0): residual stream at chosen layers via sampling extra_args; tensor/expert parallel; its
authors tested GLM 5 FP8 and Kimi-K2.5. Likely much faster than our transformers device_map="auto" path on one node.
