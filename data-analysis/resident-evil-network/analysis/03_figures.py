"""Графики betweenness и корреляций в тёмном стиле, как network-evolution.png.

Вход: data/centrality_final.csv, data/centrality_per_snapshot.csv, data/characters.csv
(создаются скриптами 01 и 02). Запуск из корня проекта:

    python analysis/03_figures.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

DATA, OUT = Path("data"), Path("assets/figures")
BG, PANEL, GRID, INK, MUTED = "#0b0f14", "#151d27", "#243041", "#f1f5f9", "#8a97a8"
RED, AMBER, SKY, VIOLET, GREEN = "#ef4444", "#f59e0b", "#38bdf8", "#a78bfa", "#34d399"
SHORT = {"Resident Evil 0": "RE0", "+Resident Evil": "RE1", "+Resident Evil 3: Nemesis": "RE3",
         "+Resident Evil 2": "RE2", "+Resident Evil: Code – Veronica": "CV", "+Resident Evil 4": "RE4",
         "+Resident Evil 5": "RE5", "+Resident Evil 6": "RE6", "+Resident Evil 7: Biohazard": "RE7",
         "+Resident Evil Village": "RE8", "+Resident Evil Village – Shadow of Rose": "RE8 DLC",
         "+Resident Evil Requiem": "RE9"}
ERAS = [(0, 3, "Classic"), (4, 7, "Action"), (8, 11, "Modern")]
HIGHLIGHT = {"Chris Redfield": RED, "Leon Scott Kennedy": AMBER, "Claire Redfield": SKY,
             "Rebecca Chambers": GREEN, "Ada Wong": VIOLET}


def style() -> None:
    plt.rcParams.update({
        "font.family": ["Onest", "DejaVu Sans"], "font.size": 11, "figure.facecolor": BG, "axes.facecolor": PANEL,
        "axes.edgecolor": PANEL, "axes.labelcolor": MUTED, "text.color": INK, "xtick.color": MUTED,
        "ytick.color": MUTED, "xtick.major.size": 0, "ytick.major.size": 0, "axes.grid": True,
        "grid.color": GRID, "grid.linewidth": 0.7, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "legend.frameon": False,
    })


def titles(fig, title: str, subtitle: str) -> None:
    h = fig.get_figheight()
    fig.text(0.02, 1 - 0.2 / h, title, fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 1 - 0.55 / h, subtitle, fontsize=11, color=MUTED, va="top")


def footer(fig, text: str) -> None:
    fig.text(0.02, 0.12 / fig.get_figheight(), text, fontsize=9, color=MUTED, va="bottom")


def eras(ax) -> None:
    for i, (a, b, name) in enumerate(ERAS):
        if i % 2 == 1:
            ax.axvspan(a - 0.5, b + 0.5, color="#0f151d", zorder=0)
        ax.text((a + b) / 2, 1.0, name.upper(), transform=ax.get_xaxis_transform(), ha="center", va="bottom",
                fontsize=9, color=MUTED, fontweight="bold")


def load():
    chars = pd.read_csv(DATA / "characters.csv").set_index("id")["name"]
    snap = pd.read_csv(DATA / "centrality_per_snapshot.csv")
    snap["name"] = snap["name"].astype(int).map(chars)
    snap["short"] = snap["snapshot"].map(SHORT)
    final = pd.read_csv(DATA / "centrality_final.csv")
    order = list(SHORT.values())
    top10 = snap.groupby("name")["degree"].mean().nlargest(10).index
    return snap, final, order, top10


def over_time(snap, order, top10) -> None:
    fig, ax = plt.subplots(figsize=(12, 6.2))
    x = np.arange(len(order))
    labels = []
    for name in top10:
        s = snap[snap["name"] == name].set_index("short")["betweenness"].reindex(order)
        hi = name in HIGHLIGHT
        ax.plot(x, s.values, color=HIGHLIGHT.get(name, "#4b5a6e"), lw=2.6 if hi else 1.4, marker="o",
                ms=5.5 if hi else 3.5, zorder=3 if hi else 2, alpha=1 if hi else 0.8)
        last = s.last_valid_index()
        if hi and last is not None:
            labels.append([s[last], s[last], name])
    labels.sort(reverse=True)
    for i in range(1, len(labels)):
        labels[i][1] = min(labels[i][1], labels[i - 1][1] - 0.035)
    for y0, y, name in labels:
        ax.text(len(order) - 1 + 0.18, y, name.split()[0], color=HIGHLIGHT[name], fontsize=10.5,
                fontweight="bold", va="center")
    eras(ax)
    ax.set_xticks(x, order)
    ax.set_xlim(-0.5, len(order) - 0.1)
    ax.set_ylabel("betweenness (норм.)")
    titles(fig, "Ада Вонг связана со многими, но мостом не служит",
           "Нормализованная betweenness топ-10 персонажей по снимкам; серым остальные из топ-10")
    footer(fig, "Снимки кумулятивные, в порядке внутренней хронологии вселенной")
    fig.tight_layout(rect=(0, 0.04, 1, 1 - 0.95 / fig.get_figheight()))
    fig.savefig(OUT / "betweenness-over-time.png", dpi=150)
    plt.close(fig)


def heatmap(snap, order, top10) -> None:
    m = snap[snap["name"].isin(top10)].pivot_table(index="name", columns="short", values="betweenness")
    m = m.reindex(columns=order)
    m = m.loc[m.max(axis=1).sort_values(ascending=False).index]
    cmap = LinearSegmentedColormap.from_list("re", ["#1b2533", "#5b1a1a", "#b91c1c", "#f97316", "#fde68a"])
    cmap.set_bad(BG)
    fig, ax = plt.subplots(figsize=(12, 6.4))
    im = ax.imshow(np.ma.masked_invalid(m.values), cmap=cmap, vmin=0, vmax=0.85, aspect="auto")
    ax.grid(False)
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            if np.isnan(v):
                ax.text(j, i, "·", ha="center", va="center", color="#3a4658", fontsize=12)
            elif v >= 0.005:
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9.5, fontweight="semibold",
                        color="#1a1206" if v > 0.6 else INK)
    ax.set_xticks(range(len(order)), order)
    ax.set_yticks(range(m.shape[0]), m.index, color=INK)
    ax.set_xticks(np.arange(-0.5, len(order)), minor=True)
    ax.set_yticks(np.arange(-0.5, m.shape[0]), minor=True)
    ax.grid(which="minor", color=BG, linewidth=2.5)
    ax.tick_params(which="minor", length=0)
    ax.xaxis.tick_top()
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.015)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=MUTED)
    titles(fig, "Ребекка держит классику, Крис всю франшизу",
           "Нормализованная betweenness топ-10 персонажей по снимкам; точка: персонажа ещё нет в сети")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.95 / fig.get_figheight()))
    fig.savefig(OUT / "betweenness-heatmap.png", dpi=150)
    plt.close(fig)


def top15(final) -> None:
    df = final.nlargest(15, "degree").sort_values("betweenness")
    fig, ax = plt.subplots(figsize=(11, 6.6))
    colors = [HIGHLIGHT.get(n, "#3b4a5e") for n in df["name"]]
    ax.barh(df["name"], df["betweenness"], color=colors, height=0.68, zorder=3)
    for y, (v, n) in enumerate(zip(df["betweenness"], df["name"])):
        ax.text(v + 10, y, f"{v:g}", va="center", fontsize=10, color=INK if n in HIGHLIGHT else MUTED,
                fontweight="semibold")
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", colors=INK)
    ax.set_xlabel("betweenness (число кратчайших путей через персонажа)")
    ax.set_xlim(0, df["betweenness"].max() * 1.1)
    titles(fig, "Крис Редфилд главный мост франшизы",
           "Betweenness топ-15 персонажей финальной сети по числу связей")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.95 / fig.get_figheight()))
    fig.savefig(OUT / "betweenness-top15.png", dpi=150)
    plt.close(fig)


def correlation(final) -> None:
    cols = {"degree_norm": "degree", "betweenness_norm": "betweenness", "closeness_norm": "closeness",
            "eigenvector_norm": "eigenvector"}
    c = final[list(cols)].rename(columns=cols).corr()
    cmap = LinearSegmentedColormap.from_list("re", ["#1b2533", "#7f1d1d", "#dc2626", "#fb923c"])
    fig, ax = plt.subplots(figsize=(8.4, 7.4))
    im = ax.imshow(c.values, cmap=cmap, vmin=0.5, vmax=1)
    ax.grid(False)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, f"{c.values[i, j]:.2f}", ha="center", va="center", fontsize=15, fontweight="bold",
                    color=INK)
    ax.set_xticks(range(4), c.columns, color=INK)
    ax.set_yticks(range(4), c.index, color=INK)
    ax.set_xticks(np.arange(-0.5, 4), minor=True)
    ax.set_yticks(np.arange(-0.5, 4), minor=True)
    ax.grid(which="minor", color=BG, linewidth=4)
    ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
    cb.outline.set_visible(False)
    cb.ax.tick_params(colors=MUTED)
    cb.set_label("r Пирсона", color=MUTED)
    titles(fig, "Betweenness видит то, чего не видят другие",
           f"Корреляция Пирсона четырёх центральностей, все {len(final)} персонажей финальной сети")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.95 / fig.get_figheight()))
    fig.savefig(OUT / "metric-correlation.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    style()
    snap, final, order, top10 = load()
    over_time(snap, order, top10)
    heatmap(snap, order, top10)
    top15(final)
    correlation(final)
