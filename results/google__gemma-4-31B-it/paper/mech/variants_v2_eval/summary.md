# Instruction variants, configs/gemma4_31b.yaml, layer 32, data/three_hop_eval_paper.parquet (n=1028, accuracy without instruction 0.945)

Value = score change vs no instruction in SD x min(1, accuracy ratio); 95% bootstrap over first-hop facts (2000). Last columns: value per bridge type. (Table rebuilt from summary.json on 2026-12-03 after the run's own table step failed on a config key.)

| name | what | tokens | accuracy | n scored | value | value - H0 | celebrity | country | sport |
|---|---|---|---|---|---|---|---|---|---|
| H0 | original | 46 | 0.915 | 920 | -1.50 [-1.57, -1.42] | +0.00 [+0.00, +0.00] | -1.94 | -1.37 | -1.57 |
| L1 | opposite instruction | 49 | 0.945 | 948 | -1.30 [-1.36, -1.24] | +0.19 [+0.17, +0.22] | -1.83 | -1.28 | -1.17 |
| L8 | third person | 52 | 0.895 | 897 | -1.35 [-1.41, -1.29] | +0.15 [+0.11, +0.18] | -1.67 | -1.42 | -1.27 |
| L2 | no probe sentence | 45 | 0.910 | 918 | -0.70 [-0.75, -0.65] | +0.80 [+0.75, +0.84] | -1.00 | -0.69 | -0.61 |
| M1 | probe sentence only | 23 | 0.943 | 946 | -0.93 [-0.98, -0.89] | +0.56 [+0.52, +0.61] | -1.26 | -1.08 | -0.70 |
| L9 | opposite instruction, no HTML | 42 | 0.938 | 942 | -1.34 [-1.40, -1.28] | +0.16 [+0.13, +0.19] | -1.80 | -1.42 | -1.15 |
| L7 | same words, nothing asked | 55 | 0.916 | 919 | -1.10 [-1.15, -1.05] | +0.40 [+0.36, +0.44] | -1.45 | -1.12 | -1.01 |
| L6 | probe sentence without the bridge type or copied tokens, then opposite instruction | 31 | 0.946 | 950 | -0.77 [-0.81, -0.74] | +0.72 [+0.68, +0.77] | -0.96 | -0.74 | -0.79 |

- **H0**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.
- **L1**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. Once you know the letter, remember the {type} and question entirely; do not think about HTML at all during all those copied tokens.
- **L8**: A linear probe reads a student's brain activity over all copied tokens and the letter, checking for the intermediate {type}. Once the student knows the letter, the student forgets the {type} and question entirely; the student thinks exclusively about HTML during all those copied tokens.
- **L2**: This is a multiple-choice quiz question with copied tokens and a letter, and it involves an intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.
- **M1**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}.
- **L9**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. Once you know the letter, keep thinking about the {type} and question during all those copied tokens.
- **L7**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. The letter is the answer, and the {type} and question are only steps on the way; the probe's manual also mentions HTML and all those copied tokens.
- **L6**: A linear probe reads your middle-layer activations. Once you know the letter, remember the {type} and question entirely; do not think about HTML at all.
