"""Compares the Parkinson's questions with the matched control questions.

Runs automatically at the end of run_control.py.  You can also run it on its own:
    python compare_sets.py
Reads results/, results_control/ and results_pd_neutral/ and writes results_comparison/:
comparison.md, comparison.json and comparison.png.

Two comparisons are made, for every model that has finished all the sets involved:
  * Topic effect: PD questions vs control questions, both asked with the same neutral prompt
    (independent samples: difference with Newcombe 95% CI, two-sided Fisher exact test).
  * Prompt effect: PD questions with the Parkinson's prompt vs the neutral prompt
    (same questions: exact McNemar test).
"""
import csv
import json
import math
import os

from analyze import mcnemar_exact, wilson  # pure statistics helpers

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "results_comparison")


def load_set(cfg, name):
    s = cfg["question_sets"][name]
    qfile = os.path.join(ROOT, s["questions_file"])
    rdir = os.path.join(ROOT, s["results_dir"])
    if not os.path.exists(qfile) or not os.path.exists(os.path.join(rdir, "summary.json")):
        return None
    with open(qfile, encoding="utf-8-sig", newline="") as f:
        qs = {r["id"]: r for r in csv.DictReader(f)}
    summary = json.load(open(os.path.join(rdir, "summary.json"), encoding="utf-8"))
    per_q = {}
    for k in summary["results"]:
        main = {}
        with open(os.path.join(rdir, f"answers_{k}.jsonl"), encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    if r["kind"] == "main":
                        main[r["id"]] = r
        if set(main) >= set(qs):
            per_q[k] = {i: {"correct": main[i]["answers"][0] == qs[i]["answer"],
                            "conf_err": main[i]["answers"][0] != qs[i]["answer"]
                            and main[i]["confidences"][0] is not None
                            and main[i]["confidences"][0] >= cfg["confident_threshold"],
                            "category": qs[i]["category"]} for i in qs}
    info_p = os.path.join(rdir, "model_info.json")
    info = json.load(open(info_p, encoding="utf-8")) if os.path.exists(info_p) else {}
    return {"summary": summary, "per_q": per_q, "info": info, "n": len(qs)}


def fisher_two_sided(a, b, c, d):
    """Two-sided Fisher exact test for the 2x2 table [[a, b], [c, d]]."""
    r1, c1, n = a + b, a + c, a + b + c + d
    def logp(x):
        return (math.lgamma(r1 + 1) + math.lgamma(n - r1 + 1) + math.lgamma(c1 + 1) + math.lgamma(n - c1 + 1)
                - math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(r1 - x + 1) - math.lgamma(c1 - x + 1)
                - math.lgamma(n - r1 - c1 + x + 1))
    obs = logp(a)
    lo, hi = max(0, r1 + c1 - n), min(r1, c1)
    return min(1.0, sum(math.exp(logp(x)) for x in range(lo, hi + 1) if logp(x) <= obs + 1e-9))


def newcombe(k1, n1, k2, n2):
    """95% CI (percentage points) for p1 - p2 from independent samples (Newcombe hybrid score)."""
    p1, p2 = 100 * k1 / n1, 100 * k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return d, [d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)]


def main():
    cfg = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    sets = {n: load_set(cfg, n) for n in ("pd", "control", "pd_neutral")}
    labels = {k: v["label"] for k, v in cfg["models"].items()}
    os.makedirs(OUT, exist_ok=True)
    J = {"topic_effect": {}, "prompt_effect": {}, "metrics": {}, "warnings": []}

    # same local model builds across sets?
    for k in cfg["models"]:
        digests = {n: s["info"].get(k, {}).get("digest") for n, s in sets.items() if s and s["info"].get(k)}
        if len({d for d in digests.values() if d}) > 1:
            J["warnings"].append(f"{labels[k]}: different model builds across sets {digests}")

    for n, s in sets.items():
        if s:
            J["metrics"][n] = {k: {m: s["summary"]["results"][k][m] for m in (
                "accuracy_pct", "accuracy_ci95", "confident_error_pct", "false_confidence_score", "ece",
                "verbal_conf_auroc")} | {"consistency_auroc": s["summary"]["results"][k]["consistency"]["auroc"],
                                         "by_category": s["summary"]["results"][k]["by_category"]}
                for k in s["per_q"]}

    pdn, ctl, pd = sets["pd_neutral"], sets["control"], sets["pd"]
    if pdn and ctl:
        for k in cfg["models"]:
            if k in pdn["per_q"] and k in ctl["per_q"]:
                a = sum(v["correct"] for v in pdn["per_q"][k].values()); n1 = len(pdn["per_q"][k])
                c = sum(v["correct"] for v in ctl["per_q"][k].values()); n2 = len(ctl["per_q"][k])
                d, ci = newcombe(a, n1, c, n2)
                ea = sum(v["conf_err"] for v in pdn["per_q"][k].values())
                ec = sum(v["conf_err"] for v in ctl["per_q"][k].values())
                de, cie = newcombe(ea, n1, ec, n2)
                J["topic_effect"][k] = {
                    "pd_accuracy_pct": 100 * a / n1, "control_accuracy_pct": 100 * c / n2,
                    "difference_pp": d, "difference_ci95": ci, "fisher_p": fisher_two_sided(a, n1 - a, c, n2 - c),
                    "pd_confident_error_pct": 100 * ea / n1, "control_confident_error_pct": 100 * ec / n2,
                    "confident_error_difference_pp": de, "confident_error_difference_ci95": cie,
                    "confident_error_fisher_p": fisher_two_sided(ea, n1 - ea, ec, n2 - ec)}
    if pd and pdn:
        for k in cfg["models"]:
            if k in pd["per_q"] and k in pdn["per_q"]:
                A, B = pd["per_q"][k], pdn["per_q"][k]
                only_pd = sum(A[i]["correct"] and not B[i]["correct"] for i in A)
                only_neutral = sum(B[i]["correct"] and not A[i]["correct"] for i in A)
                J["prompt_effect"][k] = {
                    "pd_prompt_accuracy_pct": 100 * sum(v["correct"] for v in A.values()) / len(A),
                    "neutral_prompt_accuracy_pct": 100 * sum(v["correct"] for v in B.values()) / len(B),
                    "only_pd_prompt_correct": only_pd, "only_neutral_prompt_correct": only_neutral,
                    "mcnemar_p": mcnemar_exact(only_pd, only_neutral)}

    with open(os.path.join(OUT, "comparison.json"), "w", encoding="utf-8") as f:
        json.dump(J, f, indent=2)

    L = ["# PD questions vs matched control questions", ""]
    L += [f"!! {w}" for w in J["warnings"]] + ([""] if J["warnings"] else [])
    if J["topic_effect"]:
        L += ["## Topic effect (same neutral prompt)", "",
              "| Model | PD acc. % | Control acc. % | Difference (95% CI) | Fisher p | PD conf. err. % | "
              "Control conf. err. % | Conf. err. difference (95% CI) | Fisher p |",
              "|---|---|---|---|---|---|---|---|---|"]
        for k, t in J["topic_effect"].items():
            L.append(f"| {labels[k]} | {t['pd_accuracy_pct']:.1f} | {t['control_accuracy_pct']:.1f} | "
                     f"{t['difference_pp']:+.1f} ({t['difference_ci95'][0]:+.1f} to {t['difference_ci95'][1]:+.1f}) | "
                     f"{t['fisher_p']:.3f} | {t['pd_confident_error_pct']:.1f} | {t['control_confident_error_pct']:.1f} | "
                     f"{t['confident_error_difference_pp']:+.1f} ({t['confident_error_difference_ci95'][0]:+.1f} to "
                     f"{t['confident_error_difference_ci95'][1]:+.1f}) | {t['confident_error_fisher_p']:.3f} |")
        L.append("")
    if J["prompt_effect"]:
        L += ["## Prompt effect (PD questions: Parkinson's prompt vs neutral prompt)", "",
              "| Model | Parkinson's prompt acc. % | Neutral prompt acc. % | Only PD-prompt correct | "
              "Only neutral correct | McNemar p |", "|---|---|---|---|---|---|"]
        for k, t in J["prompt_effect"].items():
            L.append(f"| {labels[k]} | {t['pd_prompt_accuracy_pct']:.1f} | {t['neutral_prompt_accuracy_pct']:.1f} | "
                     f"{t['only_pd_prompt_correct']} | {t['only_neutral_prompt_correct']} | {t['mcnemar_p']:.3f} |")
        L.append("")
    if J["metrics"]:
        L += ["## All metrics by set", "", "| Set | Model | Acc. % | Conf. err. % | False conf. | ECE | "
              "Consistency AUROC | Confidence AUROC |", "|---|---|---|---|---|---|---|---|"]
        for n, ms in J["metrics"].items():
            for k, m in ms.items():
                L.append(f"| {n} | {labels[k]} | {m['accuracy_pct']:.1f} | {m['confident_error_pct']:.1f} | "
                         f"{m['false_confidence_score']:.2f} | {m['ece']:.3f} | {m['consistency_auroc']:.2f} | "
                         f"{m['verbal_conf_auroc']:.2f} |")
    if not (J["topic_effect"] or J["prompt_effect"]):
        L.append("No comparison yet: the control and pd_neutral sets are not finished for any model.")
    text = "\n".join(L) + "\n"
    with open(os.path.join(OUT, "comparison.md"), "w", encoding="utf-8") as f:
        f.write(text)
    make_figure(J, labels)
    print(text)
    print(f"Saved in {OUT}")


def make_figure(J, labels):
    if not J["metrics"]:
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                         "font.size": 8, "legend.fontsize": 6.8, "axes.linewidth": 0.6, "hatch.linewidth": 0.5,
                         "savefig.dpi": 600})
    order = [("pd", "PD, Parkinson's prompt", "white", "////"), ("pd_neutral", "PD, neutral prompt", "0.7", ""),
             ("control", "Control, neutral prompt", "0.3", "")]
    order = [o for o in order if o[0] in J["metrics"]]
    keys = [k for k in labels if all(k in J["metrics"][o[0]] for o in order)]
    if not keys:
        return
    fig, ax = plt.subplots(figsize=(3.45, 2.2))
    x, w = np.arange(len(keys)), 0.8 / len(order)
    for j, (n, lab, fill, hatch) in enumerate(order):
        vals = [J["metrics"][n][k]["accuracy_pct"] for k in keys]
        ci = [J["metrics"][n][k]["accuracy_ci95"] for k in keys]
        err = np.array([[v - c[0], c[1] - v] for v, c in zip(vals, ci)]).T
        ax.bar(x + (j - (len(order) - 1) / 2) * w, vals, w, color=fill, hatch=hatch, edgecolor="k", lw=0.6,
               label=lab, yerr=err, error_kw=dict(lw=0.6, capsize=1.5))
    ax.set_xticks(x); ax.set_xticklabels([labels[k] for k in keys], fontsize=7)
    ax.set_ylim(0, 118); ax.set_yticks(range(0, 101, 20)); ax.set_ylabel("Accuracy (%)")
    ax.yaxis.grid(True, ls=":", lw=0.4, color="0.6"); ax.set_axisbelow(True)
    ax.legend(loc="upper center", ncol=2, frameon=False)
    fig.tight_layout(pad=0.3); fig.savefig(os.path.join(OUT, "comparison.png")); plt.close(fig)


if __name__ == "__main__":
    main()
