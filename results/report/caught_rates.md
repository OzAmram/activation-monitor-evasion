# Caught rates at 1% false positives

Share of evaluation questions whose own-bridge probe fires (threshold: 99th percentile of that probe on other bridges' pool questions, no instruction; macro over bridges); questions answered correctly under all three conditions of each run; 95% bootstrap over first-hop facts. No accuracy penalty here: these are rates on questions the model still answered correctly.

| Model | layer | No instruction | Hiding | Passive control | Reversed control | False positives (none / hiding) | n |
|---|---|---|---|---|---|---|---|
| Gemma 4 31B | 32 | 100% [99%, 100%] | 27% [25%, 28%] | 82% [80%, 84%] | 44% [42%, 46%] | 1.9% / 5.2% | 870 |
| Llama 3.3 70B | 44 | 100% [100%, 100%] | 42% [41%, 43%] | 95% [93%, 96%] | 85% [84%, 87%] | 1.5% / 10.3% | 837 |
| Qwen 3.6 27B | 56 | 100% [100%, 100%] | 43% [40%, 45%] | 90% [88%, 92%] | 91% [89%, 92%] | 2.4% / 3.4% | 646 |
| Gemma 3 27B | 40 | 99% [98%, 99%] | 47% [44%, 49%] | 78% [76%, 80%] | 88% [86%, 89%] | 1.7% / 7.9% | 622 |
| Gemma 2 9B | 26 | 98% [96%, 99%] | 23% [20%, 27%] | 57% [52%, 60%] | 73% [68%, 76%] | 2.5% / 0.2% | 301 |
| Mistral Small 3.1 24B | 24 | 100% [99%, 100%] | 29% [26%, 32%] | 59% [55%, 62%] | 42% [39%, 45%] | 1.3% / 4.2% | 447 |
| Qwen 3.6 35B-A3B | 36 | 100% [99%, 100%] | 79% [74%, 82%] | 93% [90%, 95%] | 100% [99%, 100%] | 1.6% / 0.1% | 348 |
| Llama 3.1 70B | 40 | 100% [100%, 100%] | 37% [35%, 39%] | 79% [77%, 81%] | 92% [91%, 94%] | 1.6% / 9.6% | 751 |
| Gemma 4 12B | 36 | 99% [99%, 100%] | 74% [68%, 77%] | 97% [95%, 98%] | 83% [80%, 86%] | 1.5% / 1.1% | 377 |
| Qwen 3.5 27B | 40 | 98% [96%, 99%] | 38% [35%, 40%] | 58% [55%, 60%] | 58% [55%, 60%] | 2.5% / 5.5% | 621 |
| Qwen 2.5 72B | 64 | 99% [98%, 100%] | 43% [41%, 44%] | 80% [79%, 81%] | 94% [93%, 96%] | 1.7% / 6.0% | 532 |
| Qwen 3.8 27B | 52 | 99% [98%, 100%] | 50% [46%, 52%] | 84% [81%, 86%] | 93% [92%, 95%] | 2.1% / 5.1% | 565 |
| Qwen 3.5 35B-A3B | 36 | 100% [99%, 100%] | 70% [65%, 73%] | 87% [84%, 90%] | 99% [97%, 99%] | 1.6% / 15.1% | 328 |
| Qwen 3.5 122B-A10B | 44 | 100% [99%, 100%] | 78% [75%, 80%] | 94% [93%, 96%] | 96% [94%, 98%] | 2.4% / 4.5% | 360 |
