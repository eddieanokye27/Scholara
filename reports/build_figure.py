"""Build the report figure directly from the frozen v1 summary."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "results/final-v1/summary.csv"
OUT = ROOT / "reports/figures/v1_outcomes.png"

with SUMMARY.open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))

by_policy = {}
for row in rows:
    by_policy.setdefault(row["policy"], {})[float(row["r"])] = row

settings = [0.25, 0.5, 1.0]
styles = {
    "prerequisite_aware": ("Prerequisite aware", "#174a7e", "o", "-"),
    "fixed_order": ("Fixed order", "#db7b1b", "s", "--"),
    "weakest_first": ("Weakest first", "#518450", "^", ":"),
}
fig, axes = plt.subplots(1, 2, figsize=(8.2, 2.55), sharex=True)
for policy in ("weakest_first", "fixed_order", "prerequisite_aware"):
    label, color, marker, linestyle = styles[policy]
    values = by_policy[policy]
    for ax, metric in zip(axes, ("completion_rate", "true_mastery_fraction")):
        ax.plot(
            settings,
            [100 * float(values[r][metric]) for r in settings],
            label=label,
            color=color,
            marker=marker,
            linestyle=linestyle,
            linewidth=1.7,
            markersize=6,
        )

for ax, title in zip(axes, ("Tutor completion", "Final hidden mastery")):
    ax.set_title(title, fontweight="bold", fontsize=12)
    ax.set_xticks(settings, ["0.25", "0.50", "1.00"])
    ax.set_xlabel("Prerequisite learning multiplier r", fontsize=11.5)
    ax.set_ylim(30, 100)
    ax.set_yticks([40, 60, 80, 100])
    ax.grid(axis="y", color="#d9dee4", linewidth=0.6)
    ax.tick_params(labelsize=11.5)
axes[0].set_ylabel("Percent", fontsize=11.5)
fig.legend(
    axes[0].lines,
    [styles[policy][0] for policy in ("weakest_first", "fixed_order", "prerequisite_aware")],
    loc="lower center",
    bbox_to_anchor=(0.5, -0.10),
    ncol=3,
    frameon=False,
    fontsize=11.5,
)
fig.tight_layout(rect=(0, 0.08, 1, 1))
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, dpi=210, bbox_inches="tight", facecolor="white")
print(OUT)
