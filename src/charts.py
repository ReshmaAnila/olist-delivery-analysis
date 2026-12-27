"""Draw the README charts from the saved results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BLUE, INK, MUTED, GRID = "#257de0", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.size": 11, "text.color": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, ax, title, subtitle, name):
    fig.text(0.02, 0.96, title, fontsize=15, fontweight="bold", va="top")
    fig.text(0.02, 0.885, subtitle, color=MUTED, va="top")
    fig.text(0.02, 0.02, "Source: Olist, orders from September 2016 to October 2018", fontsize=9, color=MUTED)
    ax.tick_params(length=0)
    (ROOT / "charts").mkdir(exist_ok=True)
    fig.savefig(ROOT / "charts" / name, dpi=160, facecolor="white")
    plt.close(fig)


def main():
    df = pd.read_csv(ROOT / "results" / "03_reviews_by_delay.csv")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    fig.subplots_adjust(left=0.24, right=0.95, top=0.79, bottom=0.1)
    ax.barh(df["delivery"], df["average_review"], color=BLUE, height=0.62)
    for i, v in enumerate(df["average_review"]):
        ax.text(v + 0.05, i, f"{v:.1f}", va="center")
    ax.invert_yaxis()
    ax.set_xlim(0, 5)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    save(fig, ax, "Reviews collapse after the third late day",
         "Average review score out of 5, by delivery against the promised date", "reviews.png")

    df = pd.read_csv(ROOT / "results" / "02_monthly.csv")
    fig, ax = plt.subplots(figsize=(9, 4.6))
    fig.subplots_adjust(left=0.07, right=0.97, top=0.79, bottom=0.17)
    x = range(len(df))
    ax.plot(x, df["late_pct"], color=BLUE, lw=2)
    top = df["late_pct"].nlargest(3).index
    ax.scatter(top, df.loc[top, "late_pct"], color=BLUE, s=70, edgecolor="white", lw=2, zorder=3)
    for i in top:
        ax.annotate(f"{df['month_name'][i]}: {df['late_pct'][i]:.0f}%", (i, df["late_pct"][i]),
                    xytext=(-9, 5), textcoords="offset points", ha="right")
    ax.set_xticks(list(x)[::3], df["month_name"][::3])
    ax.set_ylim(0, df["late_pct"].max() * 1.2)
    ax.set_yticks([0, 5, 10, 15, 20], ["0%", "5%", "10%", "15%", "20%"])
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    save(fig, ax, "Late deliveries came in bursts",
         "Share of delivered orders that arrived after the promised date, by month ordered", "late_by_month.png")


if __name__ == "__main__":
    main()
