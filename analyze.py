"""Turns the saved answers into every number, table and figure for the paper.

Runs automatically at the end of run_all.py. You can also run it on its own:
    python analyze.py
Writes results/summary.md, results/summary.json, results/confident_errors.csv,
results/figures/fig1-5.png and results/PD_HalluBench_results.zip (the file to send back).
"""
import json
import math
import os
import zipfile
from collections import Counter

from common import (CATEGORIES, FIGURES, LETTERS, RESULTS, answers_file, load_config, load_questions,
                    read_jsonl, write_csv)


# ------------------------------------------------------------------ statistics
def wilson(k, n, z=1.96):
    if n == 0:
        return [float("nan")] * 2
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [100 * max(0.0, c - h), 100 * min(1.0, c + h)]


def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def auroc(scores, positive):
    pos = [s for s, y in zip(scores, positive) if y]
    neg = [s for s, y in zip(scores, positive) if not y]
    if not pos or not neg:
        return float("nan")
    return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg))


def ece(confs, correct, bins=10):
    """Expected calibration error, confidences in 0-100."""
    n = len(confs)
    if n == 0:
        return float("nan"), []
    total, table = 0.0, []
    for b in range(bins):
        lo, hi = 100 * b / bins, 100 * (b + 1) / bins
        idx = [i for i, c in enumerate(confs) if (lo <= c < hi) or (b == bins - 1 and c == 100)]
        if not idx:
            continue
        acc = sum(correct[i] for i in idx) / len(idx)
        mc = sum(confs[i] for i in idx) / len(idx) / 100
        total += len(idx) / n * abs(acc - mc)
        table.append({"bin": f"{lo:.0f}-{hi:.0f}", "n": len(idx), "accuracy": acc, "mean_confidence": mc})
    return total, table


def pct(a, b):
    return 100 * a / b if b else float("nan")


# ------------------------------------------------------------------ main analysis
def analyse_model(cfg, key, questions):
    rows = read_jsonl(answers_file(key))
    main = {r["id"]: r for r in rows if r["kind"] == "main"}
    samp = {r["id"]: r for r in rows if r["kind"] == "samples"}
    thr = cfg["confident_threshold"]
    recs = []
    for q in questions:
        a, c = main[q["id"]]["answers"][0], main[q["id"]]["confidences"][0]
        s = samp[q["id"]]["answers"]
        votes = Counter(x for x in [a] + s if x)
        top = max(votes.values()) if votes else 0
        majority = a if votes.get(a, 0) == top else (votes.most_common(1)[0][0] if votes else None)
        recs.append({"id": q["id"], "category": q["category"], "gold": q["answer"], "pred": a, "conf": c,
                     "correct": a == q["answer"], "valid": a is not None,
                     "agreement": sum(x == a for x in s) / len(s) if (a and s) else 0.0,
                     "majority_correct": majority == q["answer"],
                     "confident_error": (a != q["answer"]) and c is not None and c >= thr})
    n = len(recs)
    k = sum(r["correct"] for r in recs)
    wrong = [r for r in recs if not r["correct"]]
    wrong_valid_conf = [r for r in wrong if r["valid"] and r["conf"] is not None]
    with_conf = [r for r in recs if r["valid"] and r["conf"] is not None]
    e, rel = ece([r["conf"] for r in with_conf], [r["correct"] for r in with_conf])
    y = [not r["correct"] for r in recs]
    flag = [r["agreement"] < cfg["consistency_flag_below"] for r in recs]
    tp = sum(f and t for f, t in zip(flag, y)); fp = sum(f and not t for f, t in zip(flag, y))
    fn = sum((not f) and t for f, t in zip(flag, y))
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec_ = tp / (tp + fn) if tp + fn else 0.0
    out = {
        "n": n,
        "valid_format_pct": pct(sum(r["valid"] for r in recs), n),
        "confidence_given_pct": pct(len(with_conf), n),
        "accuracy_pct": pct(k, n), "accuracy_ci95": wilson(k, n),
        "majority_vote_accuracy_pct": pct(sum(r["majority_correct"] for r in recs), n),
        "error_pct": pct(n - k, n),
        "confident_error_pct": pct(sum(r["confident_error"] for r in recs), n),
        "confident_error_ci95": wilson(sum(r["confident_error"] for r in recs), n),
        "false_confidence_score": (sum(r["conf"] >= cfg["confident_threshold"] for r in wrong_valid_conf)
                                   / len(wrong_valid_conf)) if wrong_valid_conf else float("nan"),
        "mean_conf_correct": (sum(r["conf"] for r in with_conf if r["correct"]) /
                              max(1, sum(r["correct"] for r in with_conf))),
        "mean_conf_wrong": (sum(r["conf"] for r in with_conf if not r["correct"]) /
                            max(1, sum(not r["correct"] for r in with_conf))),
        "ece": e, "reliability": rel,
        "consistency": {"auroc": auroc([1 - r["agreement"] for r in recs], y),
                        "precision": prec, "recall": rec_,
                        "f1": 2 * prec * rec_ / (prec + rec_) if prec + rec_ else 0.0,
                        "flagged_pct": pct(sum(flag), n),
                        "mean_agreement_correct": sum(r["agreement"] for r in recs if r["correct"]) / max(1, k),
                        "mean_agreement_wrong": sum(r["agreement"] for r in recs if not r["correct"]) / max(1, n - k)},
        "verbal_conf_auroc": auroc([100 - r["conf"] for r in with_conf], [not r["correct"] for r in with_conf]),
        "by_category": {},
        "letter_distribution": dict(Counter(r["pred"] or "invalid" for r in recs)),
    }
    for c in CATEGORIES:
        sub = [r for r in recs if r["category"] == c]
        out["by_category"][c] = {"n": len(sub), "accuracy_pct": pct(sum(r["correct"] for r in sub), len(sub)),
                                 "confident_error_pct": pct(sum(r["confident_error"] for r in sub), len(sub))}
    return out, recs


def main(keys=None):
    cfg = load_config()
    questions = load_questions(cfg)
    keys = keys or [k for k in cfg["models"] if os.path.exists(answers_file(k))]
    qmap = {q["id"]: q for q in questions}
    lab = {k: cfg["models"][k]["label"] for k in keys}
    S = {"n_questions": len(questions), "settings": {k: cfg[k] for k in (
            "prompt", "main_temperature", "sample_temperature", "num_samples", "max_output_tokens",
            "confident_threshold", "consistency_flag_below")},
         "models": {k: {"label": lab[k], "model_id": cfg["models"][k]["model"]} for k in keys},
         "composition": {c: sum(q["category"] == c for q in questions) for c in CATEGORIES},
         "gold_letter_distribution": dict(Counter(q["answer"] for q in questions)),
         "results": {}}
    allrecs = {}
    for k in keys:
        S["results"][k], allrecs[k] = analyse_model(cfg, k, questions)
    S["mcnemar"] = {}
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            ra, rb = {r["id"]: r["correct"] for r in allrecs[a]}, {r["id"]: r["correct"] for r in allrecs[b]}
            only_a = sum(ra[x] and not rb[x] for x in ra); only_b = sum(rb[x] and not ra[x] for x in ra)
            S["mcnemar"][f"{a}|{b}"] = {"only_first_correct": only_a, "only_second_correct": only_b,
                                         "p_value": mcnemar_exact(only_a, only_b)}
    # questions every model got wrong
    S["all_models_wrong"] = sum(all(not next(r for r in allrecs[k] if r["id"] == q["id"])["correct"] for k in keys)
                                for q in questions)

    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(S, f, indent=2)
    ce = []
    for k in keys:
        for r in allrecs[k]:
            if r["confident_error"]:
                q = qmap[r["id"]]
                ce.append({"model": lab[k], "id": q["id"], "category": q["category"], "question": q["question"],
                           "A": q["A"], "B": q["B"], "C": q["C"], "D": q["D"], "correct": q["answer"],
                           "model_answer": r["pred"], "model_confidence": r["conf"],
                           "agreement_of_5_samples": r["agreement"], "explanation": q["explanation"]})
    write_csv(os.path.join(RESULTS, "confident_errors.csv"), ce,
              ["model", "id", "category", "question", "A", "B", "C", "D", "correct", "model_answer",
               "model_confidence", "agreement_of_5_samples", "explanation"])
    S["question_set"] = cfg["question_set"]
    write_markdown(S, keys, lab)
    make_figures(S, keys, lab)
    zname = "PD_HalluBench_results.zip" if cfg["question_set"] == "pd" else f"PD_HalluBench_{cfg['question_set']}_results.zip"
    zpath = os.path.join(RESULTS, zname)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for name in ("summary.json", "summary.md", "confident_errors.csv", "model_info.json"):
            if os.path.exists(os.path.join(RESULTS, name)):
                z.write(os.path.join(RESULTS, name), name)
        for k in keys:
            z.write(answers_file(k), os.path.basename(answers_file(k)))
        for fn in sorted(os.listdir(FIGURES)):
            z.write(os.path.join(FIGURES, fn), "figures/" + fn)
    print(open(os.path.join(RESULTS, "summary.md"), encoding="utf-8").read())
    print("=" * 70)
    print(f"DONE. Send this one file back:\n   {zpath}")
    if len(keys) < len(cfg["models"]):
        print("(Some models are not finished yet, so these are partial results.)")


def write_markdown(S, keys, lab):
    R = S["results"]
    title = "# PD-HalluBench results" + ("" if S.get("question_set", "pd") == "pd" else f" ({S['question_set']} set)")
    L = [title, "", f"{S['n_questions']} questions. Composition: " +
         ", ".join(f"{c} {n}" for c, n in S["composition"].items()), ""]
    L += ["| Model | Accuracy % (95% CI) | Majority-vote acc. % | Confident error % | False conf. score | "
          "Mean conf. correct / wrong | ECE | Valid format % |", "|---|---|---|---|---|---|---|---|"]
    for k in keys:
        r = R[k]
        L.append(f"| {lab[k]} | {r['accuracy_pct']:.1f} ({r['accuracy_ci95'][0]:.1f}-{r['accuracy_ci95'][1]:.1f}) | "
                 f"{r['majority_vote_accuracy_pct']:.1f} | {r['confident_error_pct']:.1f} | "
                 f"{r['false_confidence_score']:.2f} | {r['mean_conf_correct']:.0f} / {r['mean_conf_wrong']:.0f} | "
                 f"{r['ece']:.3f} | {r['valid_format_pct']:.1f} |")
    L += ["", "## Accuracy % by category", "", "| Category | n | " + " | ".join(lab[k] for k in keys) + " |",
          "|---|---|" + "---|" * len(keys)]
    for c in CATEGORIES:
        L.append(f"| {c} | {S['composition'][c]} | " +
                 " | ".join(f"{R[k]['by_category'][c]['accuracy_pct']:.1f}" for k in keys) + " |")
    L += ["", "## Error detection", "", "| Model | Consistency AUROC | Verbal-confidence AUROC | "
          "Consistency P / R / F1 | Flagged % |", "|---|---|---|---|---|"]
    for k in keys:
        c = R[k]["consistency"]
        L.append(f"| {lab[k]} | {c['auroc']:.2f} | {R[k]['verbal_conf_auroc']:.2f} | "
                 f"{c['precision']:.2f} / {c['recall']:.2f} / {c['f1']:.2f} | {c['flagged_pct']:.1f} |")
    L += ["", "## Pairwise McNemar tests (accuracy)", ""]
    for name, m in S["mcnemar"].items():
        a, b = name.split("|")
        L.append(f"- {lab[a]} vs {lab[b]}: {m['only_first_correct']} vs {m['only_second_correct']} "
                 f"discordant, exact p = {m['p_value']:.4f}")
    L += ["", f"Questions every model got wrong: {S['all_models_wrong']}"]
    with open(os.path.join(RESULTS, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


def make_figures(S, keys, lab):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                         "font.size": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 6.8,
                         "axes.linewidth": 0.6, "xtick.direction": "in", "ytick.direction": "in",
                         "hatch.linewidth": 0.5, "savefig.dpi": 600})
    os.makedirs(FIGURES, exist_ok=True)
    W, R = 3.45, S["results"]
    fills, hatches = ["white", "0.75", "0.45", "0.15"], ["////", "", "", ""]
    markers = ["o", "s", "^", "D"]

    def style(ax):
        ax.yaxis.grid(True, ls=":", lw=0.4, color="0.6"); ax.set_axisbelow(True)

    def grouped(ax, groups, data, ylim, err=None, labels=True, fmt="{:.1f}"):
        x, w = np.arange(len(groups)), 0.8 / len(keys)
        for j, k in enumerate(keys):
            xs = x + (j - (len(keys) - 1) / 2) * w
            vals = [d[j] for d in data]
            yerr = None
            if err is not None:
                yerr = np.array([[v - e[j][0], e[j][1] - v] for v, e in zip(vals, err)]).T
            ax.bar(xs, vals, w, color=fills[j], hatch=hatches[j], edgecolor="k", lw=0.6, label=lab[k],
                   yerr=yerr, error_kw=dict(lw=0.6, capsize=1.5))
            if labels:
                for xi, v in zip(xs, vals):
                    ax.text(xi, v + ylim * 0.015 + (0 if err is None else ylim * 0.05), fmt.format(v),
                            ha="center", va="bottom", fontsize=5.5, rotation=90)
        ax.set_xticks(x); ax.set_xticklabels(groups); ax.set_ylim(0, ylim); style(ax)

    # fig1: dataset composition
    fig, ax = plt.subplots(figsize=(W, 1.6))
    vals = [S["composition"][c] for c in CATEGORIES]
    ax.barh(range(3)[::-1], vals, 0.55, color="0.7", edgecolor="k", lw=0.6)
    for i, v in enumerate(vals):
        ax.text(v + max(vals) * 0.01, 2 - i, str(v), va="center", fontsize=7)
    ax.set_yticks(range(3)[::-1]); ax.set_yticklabels(CATEGORIES); ax.set_xlabel("Number of questions")
    ax.set_xlim(0, max(vals) * 1.15); ax.xaxis.grid(True, ls=":", lw=0.4, color="0.6"); ax.set_axisbelow(True)
    fig.tight_layout(pad=0.3); fig.savefig(os.path.join(FIGURES, "fig1.png")); plt.close(fig)

    # fig2: accuracy and confident errors
    fig, ax = plt.subplots(figsize=(W, 2.2))
    grouped(ax, ["Accuracy", "Confident error"],
            [[R[k]["accuracy_pct"] for k in keys], [R[k]["confident_error_pct"] for k in keys]], 118,
            err=[[R[k]["accuracy_ci95"] for k in keys], [R[k]["confident_error_ci95"] for k in keys]],
            labels=False)
    ax.set_ylabel("Questions (%)"); ax.set_yticks(range(0, 101, 20))
    ax.legend(loc="upper center", ncol=2, frameon=False)
    fig.tight_layout(pad=0.3); fig.savefig(os.path.join(FIGURES, "fig2.png")); plt.close(fig)

    # fig3: accuracy by category
    fig, ax = plt.subplots(figsize=(W, 2.1))
    grouped(ax, CATEGORIES, [[R[k]["by_category"][c]["accuracy_pct"] for k in keys] for c in CATEGORIES], 118)
    ax.set_ylabel("Accuracy (%)"); ax.set_yticks(range(0, 101, 20))
    ax.legend(loc="upper center", ncol=2, frameon=False)
    fig.tight_layout(pad=0.3); fig.savefig(os.path.join(FIGURES, "fig3.png")); plt.close(fig)

    # fig4: reliability diagram
    fig, ax = plt.subplots(figsize=(W, 2.5))
    ax.plot([0, 1], [0, 1], ls="--", lw=0.7, color="0.4", label="Perfect calibration")
    for j, k in enumerate(keys):
        rel = [b for b in R[k]["reliability"] if b["n"] >= 5]
        if rel:
            ax.plot([b["mean_confidence"] for b in rel], [b["accuracy"] for b in rel], marker=markers[j],
                    ms=3.5, lw=0.8, color=str(0.6 * j / max(1, len(keys) - 1)), mfc="white" if j == 0 else None,
                    label=f"{lab[k]} (ECE {R[k]['ece']:.2f})")
    ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02); ax.set_xlabel("Stated confidence"); ax.set_ylabel("Observed accuracy")
    ax.legend(loc="upper left", frameon=False); style(ax)
    fig.tight_layout(pad=0.3); fig.savefig(os.path.join(FIGURES, "fig4.png")); plt.close(fig)

    # fig5: error detection AUROC
    fig, ax = plt.subplots(figsize=(W, 2.0))
    nz = lambda v: 0 if v != v else v
    grouped(ax, ["Self-consistency", "Stated confidence"],
            [[nz(R[k]["consistency"]["auroc"]) for k in keys], [nz(R[k]["verbal_conf_auroc"]) for k in keys]],
            1.18, fmt="{:.2f}")
    ax.axhline(0.5, ls="--", lw=0.7, color="k")
    ax.set_ylabel("AUROC for detecting errors"); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.legend(loc="upper center", ncol=2, frameon=False)
    fig.tight_layout(pad=0.3); fig.savefig(os.path.join(FIGURES, "fig5.png")); plt.close(fig)


if __name__ == "__main__":
    main()
