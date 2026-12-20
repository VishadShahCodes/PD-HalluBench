"""Extra statistics for the paper: threshold sensitivity, AUROC intervals, Holm correction.

    python extra_stats.py

Reads the saved answers of all three question sets (it asks no model anything) and writes
results_comparison/extra_stats.json and extra_stats.md.  Takes a few seconds.

  * Threshold sensitivity: how often each model states a confidence of at least 80, 90, 95 and 100.
  * 95% percentile bootstrap intervals (5,000 resamples of questions, seed 2026) for both error-detection
    AUROCs, for their paired difference, and for the paired accuracy difference between the two prompts.
  * Holm-adjusted p-values for the four topic tests and the four prompt tests.
  * Prompt effect split by how a question entered the set: PD term in the stem (183) or only in the keyed
    answer (51), where a prompt naming Parkinson's disease can hint at the answer.  Exact McNemar test per
    group, and a permutation test (20,000 shuffles) of whether the effect differs between the groups.
    This split was decided after seeing the results, so treat it as exploratory.
  * Topic effect without the two control questions closest to Parkinson's disease.
"""
import csv
import json
import os
import re

import numpy as np

from analyze import auroc, mcnemar_exact
from compare_sets import fisher_two_sided

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results_comparison")
BOOT, SEED = 5000, 2026
NEAR_PD = ("CT017", "CT141")   # Wilson's disease filed under a parkinsonism topic; striatal dopamine

# same patterns as build_question_set.py
PD = re.compile(r"parkinson|levodopa|\bl\W?dopa\b|carbidopa|ropinirole|pramipexole|rotigotine|selegiline|rasagiline|"
                r"safinamide|entacapone|tolcapone|opicapone|substantia nigra|deep brain stim|lewy bod", re.I)
WPW = re.compile(r"wolff|parkinson\W*white", re.I)


def load(cfg, name, key):
    s = cfg["question_sets"][name]
    with open(os.path.join(ROOT, s["questions_file"]), encoding="utf-8-sig", newline="") as f:
        qs = list(csv.DictReader(f))
    rows = {}
    with open(os.path.join(ROOT, s["results_dir"], f"answers_{key}.jsonl"), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                rows[(r["id"], r["kind"])] = r
    out = []
    for q in qs:
        m, sm = rows[(q["id"], "main")], rows[(q["id"], "samples")]["answers"]
        a, c = m["answers"][0], m["confidences"][0]
        out.append((q["id"], a == q["answer"], c if a is not None else None,
                    1 - (sum(x == a for x in sm) / len(sm) if a else 0.0)))
    return out


def boot_auroc(score, wrong, idx):
    """AUROC of every bootstrap resample (rows of idx), ties counted as one half."""
    vals = np.unique(score)
    code = np.searchsorted(vals, score)
    res = np.full(len(idx), np.nan)
    for b, ix in enumerate(idx):
        w = wrong[ix]
        p = np.bincount(code[ix][w], minlength=len(vals))
        n = np.bincount(code[ix][~w], minlength=len(vals))
        if p.sum() and n.sum():
            res[b] = (p * (np.cumsum(n) - n / 2)).sum() / (p.sum() * n.sum())
    return res


def ci(x):
    return [float(v) for v in np.nanpercentile(x, [2.5, 97.5])]


def holm(d):
    out, run = {}, 0.0
    for i, (k, p) in enumerate(sorted(d.items(), key=lambda t: t[1])):
        run = max(run, min(1.0, p * (len(d) - i)))
        out[k] = run
    return out


def main():
    with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    with open(os.path.join(OUT, "comparison.json"), encoding="utf-8") as f:
        comp = json.load(f)
    keys, rng = list(cfg["models"]), np.random.default_rng(SEED)
    data = {(s, k): load(cfg, s, k) for s in cfg["question_sets"] for k in keys}
    J = {"bootstrap": {"resamples": BOOT, "seed": SEED}, "confidence": {}, "auroc": {}, "prompt_difference": {},
         "holm": {"topic": holm({k: v["fisher_p"] for k, v in comp["topic_effect"].items()}),
                  "prompt": holm({k: v["mcnemar_p"] for k, v in comp["prompt_effect"].items()})},
         "topic_without_near_pd_controls": {}, "prompt_by_match": {}}
    with open(os.path.join(ROOT, "questions.csv"), encoding="utf-8-sig", newline="") as f:
        in_stem = np.array([bool(PD.search(WPW.sub("", q["question"]))) for q in csv.DictReader(f)])
    for (s, k), rec in data.items():
        rated = [(ok, c) for _, ok, c, _ in rec if c is not None]
        wrong = [c for ok, c in rated if not ok]
        J["confidence"].setdefault(s, {})[k] = {
            "rated": len(rated), "wrong_rated": len(wrong), "min": min(c for _, c in rated),
            "answers_at_least": {t: sum(c >= t for _, c in rated) for t in (80, 90, 95, 100)},
            "wrong_at_least": {t: sum(c >= t for c in wrong) for t in (80, 90, 95, 100)}}
        both = [r for r in rec if r[2] is not None]
        w = np.array([not r[1] for r in both])
        dis, con = np.array([r[3] for r in both]), np.array([100 - r[2] for r in both])
        allw, alld = np.array([not r[1] for r in rec]), np.array([r[3] for r in rec])
        idx = rng.integers(0, len(both), (BOOT, len(both)))
        idx_all = rng.integers(0, len(rec), (BOOT, len(rec)))
        bd, bc = boot_auroc(dis, w, idx), boot_auroc(con, w, idx)
        J["auroc"].setdefault(s, {})[k] = {
            "disagreement": auroc(alld, allw), "disagreement_ci95": ci(boot_auroc(alld, allw, idx_all)),
            "confidence": auroc(con, w), "confidence_ci95": ci(bc),
            "difference": auroc(dis, w) - auroc(con, w), "difference_ci95": ci(bd - bc)}
    for k in keys:
        d = np.array([int(a[1]) - int(b[1]) for a, b in zip(data[("pd", k)], data[("pd_neutral", k)])])
        bs = d[rng.integers(0, len(d), (BOOT, len(d)))].mean(1) * 100
        J["prompt_difference"][k] = {"difference_pp": float(d.mean() * 100), "ci95": ci(bs)}
        grp = {}
        for name, mask in (("stem", in_stem), ("answer_only", ~in_stem)):
            g, A = d[mask], np.array([r[1] for r in data[("pd", k)]])[mask]
            up, down = int((g == 1).sum()), int((g == -1).sum())
            grp[name] = {"n": int(mask.sum()), "pd_prompt_accuracy_pct": float(100 * A.mean()),
                         "neutral_prompt_accuracy_pct": float(100 * (A.mean() - g.mean())),
                         "only_pd_prompt_correct": up, "only_neutral_prompt_correct": down,
                         "mcnemar_p": mcnemar_exact(up, down)}
        obs = d[~in_stem].mean() - d[in_stem].mean()
        sums = rng.permuted(np.tile(d, (20000, 1)), axis=1)[:, :(~in_stem).sum()].sum(1)
        n1, n0 = (~in_stem).sum(), in_stem.sum()
        perm = sums / n1 - (d.sum() - sums) / n0
        grp["permutation_p"] = float((1 + (np.abs(perm) >= abs(obs) - 1e-12).sum()) / 20001)
        J["prompt_by_match"][k] = grp
        P, C = data[("pd_neutral", k)], [r for r in data[("control", k)] if r[0] not in NEAR_PD]
        a, c = sum(r[1] for r in P), sum(r[1] for r in C)
        J["topic_without_near_pd_controls"][k] = {
            "control_accuracy_pct": 100 * c / len(C), "fisher_p": fisher_two_sided(a, len(P) - a, c, len(C) - c)}
    with open(os.path.join(OUT, "extra_stats.json"), "w", encoding="utf-8") as f:
        json.dump(J, f, indent=2)
    L = ["# Extra statistics", "", "| Set | Model | Answers rated >=80 / >=90 / 100 | Wrong rated >=80 / >=90 / 100 (of) | "
         "Lowest rating | Disagreement AUROC (95% CI) | Confidence AUROC (95% CI) | Difference (95% CI) |",
         "|---|---|---|---|---|---|---|---|"]
    f2 = lambda v, c: f"{v:.2f} ({c[0]:.2f} to {c[1]:.2f})"
    for s in J["confidence"]:
        for k in keys:
            c, a = J["confidence"][s][k], J["auroc"][s][k]
            A, W = c["answers_at_least"], c["wrong_at_least"]
            L.append(f"| {s} | {k} | {A[80]} / {A[90]} / {A[100]} (of {c['rated']}) | {W[80]} / {W[90]} / {W[100]} "
                     f"({c['wrong_rated']}) | {c['min']:.0f} | {f2(a['disagreement'], a['disagreement_ci95'])} | "
                     f"{f2(a['confidence'], a['confidence_ci95'])} | {f2(a['difference'], a['difference_ci95'])} |")
    L += ["", "| Model | Prompt difference, pp (95% CI) | Prompt p (Holm) | Topic p (Holm) | "
          "Control acc. % without CT017, CT141 (Fisher p) |", "|---|---|---|---|---|"]
    for k in keys:
        p, t = J["prompt_difference"][k], J["topic_without_near_pd_controls"][k]
        L.append(f"| {k} | {p['difference_pp']:+.1f} ({p['ci95'][0]:+.1f} to {p['ci95'][1]:+.1f}) | "
                 f"{comp['prompt_effect'][k]['mcnemar_p']:.3f} ({J['holm']['prompt'][k]:.3f}) | "
                 f"{comp['topic_effect'][k]['fisher_p']:.3f} ({J['holm']['topic'][k]:.3f}) | "
                 f"{t['control_accuracy_pct']:.1f} ({t['fisher_p']:.3f}) |")
    L += ["", "| Model | Match | n | PD prompt acc. % | Neutral acc. % | Only PD / only neutral correct | McNemar p | "
          "Groups differ: permutation p |", "|---|---|---|---|---|---|---|---|"]
    for k in keys:
        for name in ("stem", "answer_only"):
            g = J["prompt_by_match"][k][name]
            L.append(f"| {k} | {name} | {g['n']} | {g['pd_prompt_accuracy_pct']:.1f} | {g['neutral_prompt_accuracy_pct']:.1f} | "
                     f"{g['only_pd_prompt_correct']} / {g['only_neutral_prompt_correct']} | {g['mcnemar_p']:.3f} | "
                     f"{J['prompt_by_match'][k]['permutation_p']:.4f} |")
    text = "\n".join(L) + "\n"
    with open(os.path.join(OUT, "extra_stats.md"), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
