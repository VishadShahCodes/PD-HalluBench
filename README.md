# PD-HalluBench

**Evaluating confident errors of freely accessible large language models on Parkinson's disease questions from Indian medical examinations**

Vishad Shah · Department of Computer Science and Engineering, Indus University, Ahmedabad

📄 Paper: [`paper/PD-HalluBench.pdf`](paper/PD-HalluBench.pdf) (preprint, arXiv link coming soon)

---

Students and patients increasingly look up medical facts with free LLMs. A wrong answer is most dangerous when the model sounds sure of it. PD-HalluBench measures how often that happens on Parkinson's disease (PD), and whether two zero-cost warning signals can catch it.

- **234 multiple-choice questions** on PD and parkinsonism from Indian postgraduate entrance exams (AIIMS, NEET-PG), selected from [MedMCQA](https://medmcqa.github.io) with a documented filter that reproduces the set exactly.
- **4 models anyone can use for free:** Gemini 3.5 Flash-Lite (free-tier API), plus Llama 3.1 8B, Gemma 3 12B and Qwen3 8B run locally with [Ollama](https://ollama.com) on a laptop.
- Each model gives an answer and a 0–100 confidence for every question, plus 5 extra sampled answers (temperature 0.7) to measure self-consistency.

## Main results

| Model | Accuracy % (95% CI) | Confident error %* | ECE | Consistency AUROC | Confidence AUROC |
|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 92.3 (88.2–95.1) | 6.8 | 0.058 | 0.78 | 0.75 |
| Llama 3.1 8B | 91.0 (86.7–94.1) | 9.0 | 0.036 | 0.72 | 0.66 |
| Gemma 3 12B | 79.1 (73.4–83.8) | 20.9 | 0.185 | 0.53 | 0.61 |
| Qwen3 8B | 75.6 (69.8–80.7) | 24.4 | 0.222 | 0.54 | 0.70 |

\* Share of all 234 questions answered **wrongly with a stated confidence of 80 or more**.

- For every model, every wrong answer that had a confidence rating was rated 80 or higher, so high confidence gave no warning.
- Disagreement between repeated samples caught part of the errors of the two stronger models. It caught almost none for Gemma and Qwen, which repeated the same wrong answer.

Full tables (per category, McNemar tests, precision/recall): [`results/summary.md`](results/summary.md). Figures: [`results/figures/`](results/figures).

## What is in this repository

| Path | Contents |
|---|---|
| `questions.csv` | The 234 questions with options, answer key, category and MedMCQA id |
| `build_question_set.py` | Rebuilds `questions.csv` from MedMCQA (byte-for-byte identical) |
| `config.json` | Prompt, models, decoding settings and thresholds |
| `run_all.py` | Queries every model and saves every reply (resumable) |
| `analyze.py`, `common.py` | Answer parsing, all metrics, tables and figures |
| `results/answers_*.jsonl` | **Every raw model reply** with parsed answer, confidence and UTC timestamp |
| `results/model_info.json` | Exact model versions (Ollama digests, quantization) and run dates |
| `results/summary.json`, `summary.md` | All reported numbers |
| `results/confident_errors.csv` | Every confident error, question by question |
| `paper/` | The paper PDF and the script that builds it |

## Reproduce it

Requirements: Python 3.10+, [Ollama](https://ollama.com), about 18 GB of disk space for the three local models, and optionally a free Gemini API key from [Google AI Studio](https://aistudio.google.com).

```bash
pip install -r requirements.txt
python run_all.py      # asks for the Gemini key; skips Gemini if none is given
```

On Windows you can double-click `START_HERE.bat` instead. The run saves after every question, so if it stops, run it again and it continues where it left off. Results are written to `results/`. To recompute the numbers from the saved replies without querying any model, run `python analyze.py`.

Never commit your API key. `run_all.py` can read it from `gemini_key.txt`, which is listed in `.gitignore`.

Notes on reproducibility:
- The local models were run with greedy decoding (temperature 0) at Q4_K_M quantization. Their exact versions are pinned by the digests in `model_info.json`.
- Gemini is a hosted model that Google can update, so re-running it may give slightly different answers.
- MedMCQA is public and may be in the models' training data. The paper discusses this limitation.

## Data and license

The questions come from **MedMCQA** (Pal, Umapathi and Sankarasubbu, *CHIL 2022*), released under Apache-2.0. Everything in this repository is also released under the [Apache License 2.0](LICENSE).

This benchmark is for research only. It is **not** medical advice, and model answers must not be used for clinical decisions.

## Citation

If you use PD-HalluBench, please cite it (see also [`CITATION.cff`](CITATION.cff)):

```bibtex
@misc{shah2026pdhallubench,
  author = {Shah, Vishad},
  title  = {{PD-HalluBench}: Evaluating Confident Errors of Freely Accessible Large Language Models
            on Parkinson's Disease Questions from Indian Medical Examinations},
  year   = {2026},
  url    = {https://github.com/VishadShahCodes/PD-HalluBench}
}
```
