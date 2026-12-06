import csv, sys, collections
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({"font.family":"serif","font.serif":["Times New Roman"],"font.size":8,"xtick.labelsize":7.5,
    "ytick.labelsize":7.5,"legend.fontsize":7,"axes.linewidth":0.6,"xtick.direction":"in","ytick.direction":"in","savefig.dpi":600})
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
cats = ["Pharmacology", "Clinical medicine", "Basic sciences"]
single = [sum(r["category"]==c and r["choice_type"]=="single" for r in rows) for c in cats]
multi = [sum(r["category"]==c and r["choice_type"]=="multi" for r in rows) for c in cats]
fig, ax = plt.subplots(figsize=(3.45, 1.55)); y = np.arange(3)[::-1]
ax.barh(y, single, 0.55, color="white", edgecolor="k", lw=0.6, label="MedMCQA type: single")
ax.barh(y, multi, 0.55, left=single, color="0.55", edgecolor="k", lw=0.6, label="MedMCQA type: multi")
for yi, s, m in zip(y, single, multi):
    ax.text(s/2, yi, s, ha="center", va="center", fontsize=7)
    ax.text(s+m/2, yi, m, ha="center", va="center", fontsize=7, color="white")
    ax.text(s+m+2, yi, f"n = {s+m}", va="center", fontsize=7)
ax.set_yticks(y); ax.set_yticklabels(cats); ax.set_xlabel("Number of questions"); ax.set_xlim(0, 125); ax.set_ylim(-0.6, 2.6)
ax.legend(loc="lower right", frameon=False, ncol=1)
ax.xaxis.grid(True, ls=":", lw=0.4, color="0.6"); ax.set_axisbelow(True)
fig.tight_layout(pad=0.3); fig.savefig("figs/fig1.png")
