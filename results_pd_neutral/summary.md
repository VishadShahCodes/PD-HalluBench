# PD-HalluBench results (pd_neutral set)

234 questions. Composition: Pharmacology 102, Clinical medicine 102, Basic sciences 30

| Model | Accuracy % (95% CI) | Majority-vote acc. % | Confident error % | False conf. score | Mean conf. correct / wrong | ECE | Valid format % |
|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 91.9 (87.7-94.7) | 91.5 | 8.1 | 1.00 | 99 / 95 | 0.068 | 100.0 |
| Llama 3.1 8B | 86.3 (81.3-90.1) | 85.9 | 13.7 | 1.00 | 88 / 83 | 0.057 | 100.0 |
| Gemma 3 12B | 72.2 (66.2-77.6) | 72.6 | 27.8 | 1.00 | 98 / 97 | 0.257 | 100.0 |
| Qwen3 8B | 74.8 (68.9-79.9) | 74.8 | 25.2 | 1.00 | 98 / 97 | 0.230 | 100.0 |

## Accuracy % by category

| Category | n | Gemini 3.5 Flash-Lite | Llama 3.1 8B | Gemma 3 12B | Qwen3 8B |
|---|---|---|---|---|---|
| Pharmacology | 102 | 93.1 | 88.2 | 69.6 | 67.6 |
| Clinical medicine | 102 | 89.2 | 86.3 | 72.5 | 80.4 |
| Basic sciences | 30 | 96.7 | 80.0 | 80.0 | 80.0 |

## Error detection

| Model | Consistency AUROC | Verbal-confidence AUROC | Consistency P / R / F1 | Flagged % |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 0.74 | 0.78 | 0.54 / 0.37 / 0.44 | 5.6 |
| Llama 3.1 8B | 0.73 | 0.72 | 0.38 / 0.19 / 0.25 | 6.8 |
| Gemma 3 12B | 0.53 | 0.57 | 0.67 / 0.06 / 0.11 | 2.6 |
| Qwen3 8B | 0.53 | 0.63 | 0.50 / 0.02 / 0.03 | 0.9 |

## Pairwise McNemar tests (accuracy)

- Gemini 3.5 Flash-Lite vs Llama 3.1 8B: 23 vs 10 discordant, exact p = 0.0351
- Gemini 3.5 Flash-Lite vs Gemma 3 12B: 52 vs 6 discordant, exact p = 0.0000
- Gemini 3.5 Flash-Lite vs Qwen3 8B: 47 vs 7 discordant, exact p = 0.0000
- Llama 3.1 8B vs Gemma 3 12B: 43 vs 10 discordant, exact p = 0.0000
- Llama 3.1 8B vs Qwen3 8B: 37 vs 10 discordant, exact p = 0.0001
- Gemma 3 12B vs Qwen3 8B: 16 vs 22 discordant, exact p = 0.4177

Questions every model got wrong: 6
