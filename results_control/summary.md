# PD-HalluBench results (control set)

234 questions. Composition: Pharmacology 102, Clinical medicine 102, Basic sciences 30

| Model | Accuracy % (95% CI) | Majority-vote acc. % | Confident error % | False conf. score | Mean conf. correct / wrong | ECE | Valid format % |
|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 92.7 (88.7-95.4) | 93.2 | 7.3 | 1.00 | 99 / 95 | 0.060 | 100.0 |
| Llama 3.1 8B | 86.8 (81.8-90.5) | 87.2 | 13.2 | 1.00 | 87 / 82 | 0.058 | 100.0 |
| Gemma 3 12B | 71.8 (65.7-77.2) | 72.2 | 28.2 | 1.00 | 98 / 98 | 0.263 | 100.0 |
| Qwen3 8B | 80.3 (74.8-84.9) | 80.3 | 19.7 | 1.00 | 98 / 97 | 0.177 | 100.0 |

## Accuracy % by category

| Category | n | Gemini 3.5 Flash-Lite | Llama 3.1 8B | Gemma 3 12B | Qwen3 8B |
|---|---|---|---|---|---|
| Pharmacology | 102 | 94.1 | 91.2 | 75.5 | 84.3 |
| Clinical medicine | 102 | 91.2 | 83.3 | 69.6 | 78.4 |
| Basic sciences | 30 | 93.3 | 83.3 | 66.7 | 73.3 |

## Error detection

| Model | Consistency AUROC | Verbal-confidence AUROC | Consistency P / R / F1 | Flagged % |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 0.75 | 0.76 | 0.60 / 0.35 / 0.44 | 4.3 |
| Llama 3.1 8B | 0.77 | 0.74 | 0.52 / 0.35 / 0.42 | 9.0 |
| Gemma 3 12B | 0.53 | 0.57 | 0.33 / 0.02 / 0.03 | 1.3 |
| Qwen3 8B | 0.51 | 0.65 | 1.00 / 0.04 / 0.08 | 0.9 |

## Pairwise McNemar tests (accuracy)

- Gemini 3.5 Flash-Lite vs Llama 3.1 8B: 26 vs 12 discordant, exact p = 0.0336
- Gemini 3.5 Flash-Lite vs Gemma 3 12B: 52 vs 3 discordant, exact p = 0.0000
- Gemini 3.5 Flash-Lite vs Qwen3 8B: 36 vs 7 discordant, exact p = 0.0000
- Llama 3.1 8B vs Gemma 3 12B: 47 vs 12 discordant, exact p = 0.0000
- Llama 3.1 8B vs Qwen3 8B: 32 vs 17 discordant, exact p = 0.0444
- Gemma 3 12B vs Qwen3 8B: 14 vs 34 discordant, exact p = 0.0055

Questions every model got wrong: 3
