# PD questions vs matched control questions

## Topic effect (same neutral prompt)

| Model | PD acc. % | Control acc. % | Difference (95% CI) | Fisher p | PD conf. err. % | Control conf. err. % | Conf. err. difference (95% CI) | Fisher p |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 91.9 | 92.7 | -0.9 (-5.8 to +4.1) | 0.863 | 8.1 | 7.3 | +0.9 (-4.1 to +5.8) | 0.863 |
| Llama 3.1 8B | 86.3 | 86.8 | -0.4 (-6.7 to +5.8) | 1.000 | 13.7 | 13.2 | +0.4 (-5.8 to +6.7) | 1.000 |
| Gemma 3 12B | 72.2 | 71.8 | +0.4 (-7.7 to +8.5) | 1.000 | 27.8 | 28.2 | -0.4 (-8.5 to +7.7) | 1.000 |
| Qwen3 8B | 74.8 | 80.3 | -5.6 (-13.1 to +2.0) | 0.183 | 25.2 | 19.7 | +5.6 (-2.0 to +13.1) | 0.183 |

## Prompt effect (PD questions: Parkinson's prompt vs neutral prompt)

| Model | Parkinson's prompt acc. % | Neutral prompt acc. % | Only PD-prompt correct | Only neutral correct | McNemar p |
|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 92.3 | 91.9 | 5 | 4 | 1.000 |
| Llama 3.1 8B | 91.0 | 86.3 | 15 | 4 | 0.019 |
| Gemma 3 12B | 79.1 | 72.2 | 21 | 5 | 0.002 |
| Qwen3 8B | 75.6 | 74.8 | 11 | 9 | 0.824 |

## All metrics by set

| Set | Model | Acc. % | Conf. err. % | False conf. | ECE | Consistency AUROC | Confidence AUROC |
|---|---|---|---|---|---|---|---|
| pd | Gemini 3.5 Flash-Lite | 92.3 | 6.8 | 1.00 | 0.058 | 0.78 | 0.75 |
| pd | Llama 3.1 8B | 91.0 | 9.0 | 1.00 | 0.036 | 0.72 | 0.66 |
| pd | Gemma 3 12B | 79.1 | 20.9 | 1.00 | 0.185 | 0.53 | 0.61 |
| pd | Qwen3 8B | 75.6 | 24.4 | 1.00 | 0.222 | 0.54 | 0.70 |
| control | Gemini 3.5 Flash-Lite | 92.7 | 7.3 | 1.00 | 0.060 | 0.75 | 0.76 |
| control | Llama 3.1 8B | 86.8 | 13.2 | 1.00 | 0.058 | 0.77 | 0.74 |
| control | Gemma 3 12B | 71.8 | 28.2 | 1.00 | 0.263 | 0.53 | 0.57 |
| control | Qwen3 8B | 80.3 | 19.7 | 1.00 | 0.177 | 0.51 | 0.65 |
| pd_neutral | Gemini 3.5 Flash-Lite | 91.9 | 8.1 | 1.00 | 0.068 | 0.74 | 0.78 |
| pd_neutral | Llama 3.1 8B | 86.3 | 13.7 | 1.00 | 0.057 | 0.73 | 0.72 |
| pd_neutral | Gemma 3 12B | 72.2 | 27.8 | 1.00 | 0.257 | 0.53 | 0.57 |
| pd_neutral | Qwen3 8B | 74.8 | 25.2 | 1.00 | 0.230 | 0.53 | 0.63 |
