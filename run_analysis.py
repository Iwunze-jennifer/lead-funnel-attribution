"""
Load the generated leads into SQLite, run analysis.sql, print every result and
write the charts used in the README.
"""

import csv
import sqlite3
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
DATA = HERE / "data"
CHARTS = HERE / "charts"

INK = "#1f2a37"
MUTED = "#8a94a6"
ACCENT = "#2e6f9e"
WARN = "#b4553f"

COLUMNS = [
    ("lead_id", "TEXT"), ("created_date", "TEXT"),
    ("true_channel", "TEXT"), ("recorded_lead_source", "TEXT"),
    ("contacted", "INTEGER"), ("triaged", "INTEGER"), ("booked", "INTEGER"),
    ("attended", "INTEGER"), ("paid", "INTEGER"),
]


def load() -> sqlite3.Connection:
    path = DATA / "leads.csv"
    if not path.exists():
        sys.exit(f"missing {path}. Run generate_data.py first.")
    con = sqlite3.connect(":memory:")
    con.execute(
        f"CREATE TABLE leads ({', '.join(f'{c} {t}' for c, t in COLUMNS)})"
    )
    with path.open() as f:
        rows = list(csv.DictReader(f))
    con.executemany(
        f"INSERT INTO leads VALUES ({', '.join('?' * len(COLUMNS))})",
        [tuple(int(r[c]) if t == "INTEGER" else r[c] for c, t in COLUMNS)
         for r in rows],
    )
    con.commit()
    return con


def show(con, view, title):
    cur = con.execute(f"SELECT * FROM {view}")
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    widths = [max(len(c), *(len(str(r[i])) for r in rows)) for i, c in enumerate(cols)]
    print(f"\n{title}")
    print("-" * (sum(widths) + 3 * len(cols)))
    print("   ".join(c.ljust(widths[i]) for i, c in enumerate(cols)))
    for r in rows:
        print("   ".join(str(v).ljust(widths[i]) for i, v in enumerate(r)))
    return rows


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=INK, labelsize=9)
    ax.set_axisbelow(True)


def chart_funnel(rows):
    stages = [r[0] for r in rows]
    reached = [r[1] for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(stages, reached, color=ACCENT, width=0.6)
    bars[-1].set_color(WARN)
    for b, v, r in zip(bars, reached, rows):
        ax.text(b.get_x() + b.get_width() / 2, v, f"{v:,}\n{r[2]}%",
                ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_ylim(0, max(reached) * 1.22)
    ax.yaxis.grid(True, color="#e8ebf0", linewidth=0.8)
    ax.set_ylabel("Leads", color=INK, fontsize=9)
    ax.set_title("Enquiry to paid appointment", color=INK, fontsize=11,
                 loc="left", pad=12)
    style(ax)
    fig.tight_layout()
    fig.savefig(CHARTS / "funnel.png", dpi=160)
    plt.close(fig)


def chart_ranking(reported, actual):
    rep = [(r[0], r[3]) for r in reported]
    act = [(r[0], r[3]) for r in actual]

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, data, title, colour in (
        (axes[0], rep, "As reported, by recorded lead source", WARN),
        (axes[1], act, "Actual, by true channel", ACCENT),
    ):
        labels = [d[0] for d in data][::-1]
        vals = [d[1] for d in data][::-1]
        ax.barh(labels, vals, color=colour, height=0.62)
        for i, v in enumerate(vals):
            ax.text(v + 0.25, i, f"{v}%", va="center", fontsize=8.5, color=INK)
        ax.set_xlim(0, max(max(v for _, v in rep), max(v for _, v in act)) * 1.22)
        ax.set_xlabel("Lead to paid conversion", color=INK, fontsize=9)
        ax.set_title(title, color=INK, fontsize=10.5, loc="left", pad=10)
        ax.xaxis.grid(True, color="#e8ebf0", linewidth=0.8)
        style(ax)
    fig.tight_layout()
    fig.savefig(CHARTS / "ranking.png", dpi=160)
    plt.close(fig)


def main():
    CHARTS.mkdir(exist_ok=True)
    con = load()
    con.executescript((HERE / "analysis.sql").read_text())

    funnel = show(con, "q1_funnel", "1. The funnel")
    show(con, "q2_attribution_coverage", "2. How much of it can be attributed at all")
    reported = show(con, "q3_as_reported", "3. The channel league table, as reported")
    actual = show(con, "q4_actual", "4. The same table on the true channel")
    show(con, "q5_composition", "5. What each reported value is made of")
    show(con, "q6_damage", "6. Volume and conversion, actual against reported")

    chart_funnel(funnel)
    chart_ranking(reported, actual)
    print(f"\ncharts written to {CHARTS}")


if __name__ == "__main__":
    main()
