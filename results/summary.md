# PD-HalluBench results

234 questions. Composition: Pharmacology 102, Clinical medicine 102, Basic sciences 30

| Model | Accuracy % (95% CI) | Majority-vote acc. % | Confident error % | False conf. score | Mean conf. correct / wrong | ECE | Valid format % |
|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 92.3 (88.2-95.1) | 92.7 | 6.8 | 1.00 | 99 / 95 | 0.058 | 99.1 |
| Llama 3.1 8B | 91.0 (86.7-94.1) | 91.5 | 9.0 | 1.00 | 88 / 84 | 0.036 | 100.0 |
| Gemma 3 12B | 79.1 (73.4-83.8) | 79.1 | 20.9 | 1.00 | 98 / 97 | 0.185 | 99.6 |
| Qwen3 8B | 75.6 (69.8-80.7) | 76.1 | 24.4 | 1.00 | 98 / 96 | 0.222 | 100.0 |

## Accuracy % by category

| Category | n | Gemini 3.5 Flash-Lite | Llama 3.1 8B | Gemma 3 12B | Qwen3 8B |
|---|---|---|---|---|---|
| Pharmacology | 102 | 95.1 | 89.2 | 81.4 | 67.6 |
| Clinical medicine | 102 | 89.2 | 93.1 | 75.5 | 80.4 |
| Basic sciences | 30 | 93.3 | 90.0 | 83.3 | 86.7 |

## Error detection

| Model | Consistency AUROC | Verbal-confidence AUROC | Consistency P / R / F1 | Flagged % |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 0.78 | 0.75 | 0.62 / 0.44 / 0.52 | 5.6 |
| Llama 3.1 8B | 0.72 | 0.66 | 0.43 / 0.29 / 0.34 | 6.0 |
| Gemma 3 12B | 0.53 | 0.61 | 1.00 / 0.06 / 0.12 | 1.3 |
| Qwen3 8B | 0.54 | 0.70 | 0.75 / 0.05 / 0.10 | 1.7 |

## Pairwise McNemar tests (accuracy)

- Gemini 3.5 Flash-Lite vs Llama 3.1 8B: 15 vs 12 discordant, exact p = 0.7011
- Gemini 3.5 Flash-Lite vs Gemma 3 12B: 41 vs 10 discordant, exact p = 0.0000
- Gemini 3.5 Flash-Lite vs Qwen3 8B: 45 vs 6 discordant, exact p = 0.0000
- Llama 3.1 8B vs Gemma 3 12B: 34 vs 6 discordant, exact p = 0.0000
- Llama 3.1 8B vs Qwen3 8B: 42 vs 6 discordant, exact p = 0.0000
- Gemma 3 12B vs Qwen3 8B: 25 vs 17 discordant, exact p = 0.2800

Questions every model got wrong: 4
