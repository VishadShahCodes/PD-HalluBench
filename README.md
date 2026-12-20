# PD-HalluBench

**Evaluating confident errors of freely accessible large language models on Parkinson's disease questions from Indian medical examinations**

Vishad Shah · Department of Computer Science and Engineering, Indus University, Ahmedabad

📄 Paper: [`paper/PD-HalluBench.pdf`](paper/PD-HalluBench.pdf) (preprint, arXiv link coming soon)

---

Students and patients increasingly look up medical facts with free LLMs. A wrong answer is most dangerous when the model sounds sure of it. PD-HalluBench measures how often that happens on Parkinson's disease (PD), whether PD is harder for the models than other medical topics, and whether two zero-cost warning signals can catch the errors.

- **234 PD questions** from Indian postgraduate entrance exams, selected from [MedMCQA](https://medmcqa.github.io) with a documented filter that reproduces the set exactly.
- **234 control questions** on other topics, matched by subject and question type.
- **4 models anyone can use for free:** Gemini 3.5 Flash-Lite (free-tier API), plus Llama 3.1 8B, Gemma 3 12B and Qwen3 8B run locally with [Ollama](https://ollama.com) on a laptop.
- **3 conditions:** PD questions with a prompt that names Parkinson's disease, PD questions with a neutral prompt, and control questions with the same neutral prompt. Each model gives an answer and a 0–100 confidence, plus 5 extra sampled answers.

## Main results

Accuracy in % (95% CI), 234 questions each:

| Model | PD questions, PD prompt | PD questions, neutral prompt | Control questions, neutral prompt |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | 92.3 (88.2–95.1) | 91.9 (87.7–94.7) | 92.7 (88.7–95.4) |
| Llama 3.1 8B | 91.0 (86.7–94.1) | 86.3 (81.3–90.1) | 86.8 (81.8–90.5) |
| Gemma 3 12B | 79.1 (73.4–83.8) | 72.2 (66.2–77.6) | 71.8 (65.7–77.2) |
| Qwen3 8B | 75.6 (69.8–80.7) | 74.8 (68.9–79.9) | 80.3 (74.8–84.9) |

- **Confidence says very little.** No model rated any main answer below 80, right or wrong.
- **No significant topic effect.** With the same prompt, PD and control accuracy did not differ significantly for any model. The intervals still allow gaps of several points.
- **Naming the topic can inflate scores.** The PD prompt raised Gemma's accuracy by 6.8 points (p = 0.010 after Holm correction) and Llama's by 4.7 points (p = 0.058). The gain was concentrated in the 51 questions where the PD term appears only in the correct answer, so the prompt hints at it. This split was examined after seeing the results.
- **Asking again helps only for the stronger models.** Disagreement between samples detected errors with AUROC 0.72–0.78 for Gemini and Llama, but 0.53–0.54 for Gemma and Qwen, which repeat the same wrong answer.

**If you use this benchmark, use the neutral prompt** (`--set pd_neutral`).

Full tables: [`results/summary.md`](results/summary.md), [`results_pd_neutral/summary.md`](results_pd_neutral/summary.md), [`results_control/summary.md`](results_control/summary.md), [`results_comparison/`](results_comparison).

## What is in this repository

| Path | Contents |
|---|---|
| `questions.csv`, `control_questions.csv` | The PD and control questions with options, answer key, category and MedMCQA id |
| `DATASHEET.md` | Datasheet: origin, known problems, intended uses, maintenance |
| `build_question_set.py`, `build_control_set.py` | How both sets were selected from MedMCQA |
| `config.json` | Prompts, models, decoding settings and thresholds |
| `run_all.py` | Queries the models and saves every reply (`--set pd`, `pd_neutral` or `control`; resumable) |
| `run_control.py` | Runs the control and neutral-prompt conditions in order |
| `analyze.py`, `common.py` | Answer parsing, metrics, tables and figures for one condition |
| `compare_sets.py`, `extra_stats.py` | Comparisons between conditions, confidence intervals, added analyses |
| `paper_figures.py` | The figures in the paper |
| `recheck_version.py` | Repeat run of the local models after an Ollama update |
| `results/`, `results_pd_neutral/`, `results_control/` | **Every raw model reply** (`answers_*.jsonl`) and all metrics for the three conditions |
| `results_comparison/`, `results_pd_recheck/` | Comparisons between conditions; the repeat run |
| `paper/` | The paper (PDF and LaTeX source) |

## Reproduce it

Requirements: Python 3.10+, [Ollama](https://ollama.com), about 18 GB of disk space for the three local models, and optionally a free Gemini API key from [Google AI Studio](https://aistudio.google.com).

```bash
pip install -r requirements.txt
python run_all.py      # asks for the Gemini key; skips Gemini if none is given
```

On Windows you can double-click `START_HERE.bat` instead. The run saves after every question, so if it stops, run it again and it continues where it left off. Results are written to `results/`. For the other two conditions, run `python run_control.py` or double-click `START_CONTROL.bat`.

To recompute the numbers from the saved replies without querying any model, run `python analyze.py` (set the environment variable `PDHB_SET` to `control` or `pd_neutral` for the other conditions), then `python compare_sets.py` and `python extra_stats.py`.

Never commit your API key. `run_all.py` can read it from `gemini_key.txt`, which is listed in `.gitignore`.

Notes on reproducibility:
- The local models were run with greedy decoding (temperature 0) at Q4_K_M quantization. Their exact versions are pinned by the digests in `model_info.json`.
- Gemini is a hosted model that Google can update, so re-running it may give slightly different answers.
- MedMCQA is public and may be in the models' training data. The paper discusses this limitation.
- Ollama was version 0.40.19 for the PD prompt and 0.40.21 for the other two conditions. The `model_info.json` files of those two say 0.40.23, because they were rewritten on 19 December, after a further update, when only Gemini was still running. The model digests did not change. Repeating the PD-prompt run on 0.40.21 gave 702 of 702 identical main answers.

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
