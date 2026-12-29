"""Exploratory charts for the README.

python -m churn.eda --data data/Telco_customer_churn.xlsx
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from churn.config import DATA_PATH
from churn.data import clean, load_raw, make_xy
from churn.plots import VALUE_RU, Poster


def _share_chart(rate: pd.Series, count: pd.Series, title: str, subtitle: str, path: Path, burst: str) -> None:
    fig = Poster(title, subtitle, "telco", (9, 7.6), burst=burst)
    c = fig.p["c"]
    ax = fig.ax(left=.45, right=.45, top=.95, bottom=1.0)
    pos = range(len(rate))
    fig.bars(ax, pos, [1] * len(rate), "#ffffff", width=.66)
    fig.bars(ax, pos, rate, c[0], width=.66, shadow=False)
    for i, (value, n) in enumerate(zip(rate, count)):
        fig.value(ax, i, value, f"{value:.0%}", size=25)
        ax.text(i, -.15, f"{n} чел.", ha="center", va="top", fontsize=12.5, color=fig.p["muted"])
    ax.set(xlim=(-.55, len(rate) - .45), ylim=(0, 1.0), yticks=[])
    ax.set_xticks(list(pos), [VALUE_RU.get(v, v) for v in rate.index], fontsize=16)
    fig.save(path)


def build(data: Path, out: Path) -> None:
    X, y = make_xy(clean(load_raw(data)))
    fig = Poster("Уходит каждый четвёртый", "Сколько клиентов осталось и сколько ушло", "telco", (9, 7.6),
                 burst=f"{y.mean():.1%}".replace(".", ","))
    ax = fig.ax(left=.45, right=.45, top=.95, bottom=.75)
    counts = [int((y == 0).sum()), int((y == 1).sum())]
    fig.bars(ax, [0, 1], counts, [fig.p["c"][2], fig.p["c"][0]], width=.62)
    for i, n in enumerate(counts):
        fig.value(ax, i, n, str(n), size=25)
    ax.set(xlim=(-.55, 1.55), ylim=(0, max(counts) * 1.12), yticks=[])
    ax.set_xticks([0, 1], ["остались", "ушли"], fontsize=16)
    fig.save(out / "01-target-distribution.png")

    for column, order, title, name in (
        ("Contract", ["Month-to-month", "One year", "Two year"], "Без контракта уйти легко", "02-contract-vs-churn.png"),
        ("Internet_Service", ["Fiber optic", "DSL", "No"], "С оптики уходят чаще", "03-internet-service-vs-churn.png"),
    ):
        group = y.groupby(X[column]).agg(["mean", "size"]).loc[order]
        ratio = group["mean"].iloc[0] / group["mean"].iloc[-1]
        subtitle = "Доля ушедших по типу контракта" if column == "Contract" else "Доля ушедших по типу интернета"
        _share_chart(group["mean"], group["size"], title, subtitle, out / name, f"×{ratio:.0f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Draw exploratory charts.")
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    parser.add_argument("--out", type=Path, default=Path("assets/charts"))
    args = parser.parse_args()
    build(args.data, args.out)
