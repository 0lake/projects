"""Графики для README. Строятся только из таблиц results/, большие данные не нужны."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

BG, PANEL = "#120d22", "#1b1530"
INK, MUTED, GRID = "#f4f0ff", "#a49cc4", (1, 1, 1, 0.08)
LAV, BUTTER, CORAL, MINT = "#b9a4ff", "#ffe08a", "#ff8a78", "#7ee0c3"
SKIN_RU = {"dry": "сухая", "combination": "комбинированная", "oily": "жирная", "normal": "нормальная"}


def _style() -> None:
    for f in fm.findSystemFonts():
        if "/inter/" in f.lower():
            fm.fontManager.addfont(f)
    plt.rcParams.update({
        "font.family": ["Inter", "DejaVu Sans"], "text.color": INK, "axes.labelcolor": MUTED,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "none",
        "axes.facecolor": "none", "figure.facecolor": BG, "font.size": 12,
    })


def _figure(title: str, subtitle: str, size=(12, 6.6)):
    fig = plt.figure(figsize=size, dpi=150)
    bg = fig.add_axes([0, 0, 1, 1], zorder=-1)
    bg.axis("off")
    bg.add_patch(FancyBboxPatch((0.012, 0.02), 0.976, 0.96, boxstyle="round,pad=0,rounding_size=0.02",
                                fc=PANEL, ec=(1, 1, 1, 0.07), lw=1.2, transform=bg.transAxes))
    bg.add_patch(plt.Rectangle((0.045, 0.905), 0.032, 0.007, fc=BUTTER, transform=bg.transAxes))
    fig.text(0.045, 0.855, title, fontsize=21, fontweight="bold", color=INK)
    fig.text(0.045, 0.815, subtitle, fontsize=12.5, color=MUTED)
    return fig


def _note(fig, text: str) -> None:
    fig.text(0.045, 0.04, text, fontsize=10, color=(1, 1, 1, 0.45), va="bottom", linespacing=1.5)


def _legend(fig, items, x=0.62, y=0.775) -> None:
    for i, (c, t) in enumerate(items):
        fig.patches.append(FancyBboxPatch((x, y - i * 0.045), 0.018, 0.022, boxstyle="round,pad=0,rounding_size=0.004",
                                          fc=c, transform=fig.transFigure, figure=fig))
        fig.text(x + 0.025, y + 0.011 - i * 0.045, t, fontsize=12, va="center", color=INK)


def _hbars(ax, labels, values, color, fmt, xmax, fontsize=12.5):
    y = np.arange(len(values))[::-1]
    ax.barh(y, values, 0.62, color=color)
    for yi, v in zip(y, values):
        ax.text(v + xmax * 0.012, yi, fmt(v), va="center", fontsize=11)
    ax.set_yticks(y, labels, fontsize=fontsize) if labels is not None else ax.set_yticks([])
    ax.set_xticks([])
    ax.set_xlim(0, xmax)


def fig_eda(s: dict, out: Path) -> None:
    fig = _figure("Корпус: 850 тысяч отзывов, и почти все хорошие",
                  f"{s['reviews']:,} отзывов после очистки".replace(",", " ") + ", медианная длина "
                  f"{s['median_length']:.0f} символов")
    ax1 = fig.add_axes([0.07, 0.16, 0.4, 0.56])
    r = pd.Series({int(k): v for k, v in s["rating_counts"].items()}).reindex(range(1, 6), fill_value=0)
    share = r / r.sum() * 100
    ax1.bar(range(5), share.values, 0.62, color=[CORAL, CORAL, MUTED, LAV, LAV])
    for i, v in enumerate(share.values):
        ax1.text(i, v + 1.2, f"{v:.0f}%", ha="center", fontsize=12.5, fontweight="bold")
    ax1.set_xticks(range(5), [f"{k} ★" for k in r.index], fontsize=13)
    ax1.set_yticks([])
    ax1.set_ylim(0, share.max() * 1.15)
    ax2 = fig.add_axes([0.66, 0.16, 0.28, 0.56])
    sk = pd.Series(s["skin_counts"]).reindex(["combination", "dry", "normal", "oily"]).fillna(0)
    sk = sk / sk.sum() * 100
    _hbars(ax2, [SKIN_RU[k] for k in sk.index], sk.values, BUTTER, lambda v: f"{v:.0f}%", 75)
    fig.text(0.07, 0.75, "оценки", fontsize=12.5, color=MUTED)
    fig.text(0.54, 0.75, "тип кожи автора", fontsize=12.5, color=MUTED)
    _note(fig, "Отзывов с оценкой 1-2 около десятой части. Именно на них строятся слова-маркеры жалоб.")
    fig.savefig(out / "01-corpus.png", facecolor=BG)
    plt.close(fig)


def fig_words(cand: pd.DataFrame, out: Path) -> None:
    d = cand.head(15).iloc[::-1]
    fig = _figure("Слова, которые сильнее всего отличают жалобы",
                  "Log-ratio частот в отзывах 1-2★ и 4-5★, основы слов после стемминга", (12, 7.4))
    ax = fig.add_axes([0.16, 0.12, 0.76, 0.64])
    v = d["logratio"].to_numpy()
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("lc", [LAV, CORAL])
    ax.barh(np.arange(len(d)), v, 0.66, color=cmap((v - v.min()) / max(v.max() - v.min(), 1e-9)))
    for yi, vi in enumerate(v):
        ax.text(vi + 0.06, yi, f"{vi:.1f}", va="center", fontsize=11)
    ax.set_yticks(np.arange(len(d)), d["stem"], fontsize=13)
    ax.set_xticks([])
    ax.set_xlim(0, v.max() * 1.1)
    _note(fig, "Почти все слова про качество и возврат, а не про кожу: log-odds находит недовольство вообще.")
    fig.savefig(out / "02-complaint-words.png", facecolor=BG)
    plt.close(fig)


def fig_lexicon(s: dict, out: Path) -> None:
    d = pd.DataFrame(s["by_rating"]).set_index("rating").reindex(range(1, 6)).fillna(0).reset_index()
    fig = _figure("Исходный словарь почти не отличает жалобы от похвалы",
                  "Доля отзывов, которые словарь помечает как жалобу, по оценке отзыва")
    ax = fig.add_axes([0.07, 0.2, 0.88, 0.53])
    x = np.arange(len(d))
    w = 0.36
    series = [("original_lexicon", LAV, "исходный словарь из R"), ("reaction", BUTTER, "словарь реакции кожи")]
    for k, (col, color, _) in enumerate(series):
        vals = d[col].to_numpy() * 100
        xs = x + (k - 0.5) * (w + 0.04)
        ax.bar(xs, vals, w, color=color)
        for xi, v in zip(xs, vals):
            ax.text(xi, v + 1.2, f"{v:.0f}%", ha="center", fontsize=12.5, fontweight="bold", color=color)
    ax.set_xticks(x, [f"{int(r)} ★" for r in d["rating"]], fontsize=14)
    ax.set_ylim(0, 62)
    ax.set_yticks([])
    ax.axhline(0, color=(1, 1, 1, .2), lw=1)
    _legend(fig, [(c, t) for _, c, t in series])
    o, r = d.set_index("rating")["original_lexicon"] * 100, d.set_index("rating")["reaction"] * 100
    _note(fig, f"Исходный словарь: {o[5]:.0f}% пятизвёздочных против {o[1]:.0f}% однозвёздочных, потому что в нём dry, oil, red, pore.\n"
               f"Словарь реакции: {r[5]:.0f}% против {r[1]:.0f}%. Поэтому жалоба на реакцию в проекте: оценка 1-2 и слово о реакции.")
    fig.savefig(out / "03-lexicon-by-rating.png", facecolor=BG)
    plt.close(fig)


def fig_trap(trap: pd.DataFrame, out: Path) -> None:
    d = trap.head(8)
    fig = _figure("Самые частые ингредиенты в жалобах просто самые частые",
                  "Слева: в скольких жалобах на реакцию продукт содержит ингредиент. Справа: доля продуктов с ним")
    ax1 = fig.add_axes([0.2, 0.12, 0.33, 0.62])
    ax2 = fig.add_axes([0.6, 0.12, 0.33, 0.62])
    m = d["mentions_in_complaints"] / 1000
    _hbars(ax1, d["ingredient"], m.values, LAV, lambda v: f"{v:.1f} тыс.", m.max() * 1.3)
    _hbars(ax2, None, d["product_share"].values * 100, BUTTER, lambda v: f"{v:.0f}%", 100)
    _note(fig, "Чтобы говорить о связи с жалобами, нужно сравнивать с продуктами без ингредиента, а не считать упоминания.")
    fig.savefig(out / "04-count-trap.png", facecolor=BG)
    plt.close(fig)


def fig_effects(tests: pd.DataFrame, out: Path) -> None:
    named = ["glycerin", "phenoxyethanol", "butylene glycol", "alcohol", "alcohol denat", "bht", "silica",
             "fragrance", "parfum", "tocopherol", "linalool"]
    sig = tests[tests["q"] < 0.05]["ingredient"].tolist()
    keep = list(dict.fromkeys(sig + [n for n in named if n in set(tests["ingredient"])]))
    d = tests.set_index("ingredient").loc[keep].reset_index().sort_values("ratio_means")
    fig = _figure("Что остаётся после честного сравнения",
                  "Отношение средней доли жалоб на реакцию: продукты с ингредиентом к продуктам без него", (12, 7.6))
    ax = fig.add_axes([0.25, 0.17, 0.6, 0.59])
    y = np.arange(len(d))
    ax.axvline(1, color=(1, 1, 1, .35), lw=1.2, ls=(0, (3, 4)))
    lo, hi = min(0.8, d["ratio_means"].min() - 0.05), max(1.5, d["ratio_means"].max() + 0.08)
    for yi, (_, r) in zip(y, d.iterrows()):
        s = r["q"] < 0.05
        c = (CORAL if r["ratio_means"] > 1 else MINT) if s else MUTED
        ax.plot([1, r["ratio_means"]], [yi, yi], color=c, lw=3 if s else 2)
        ax.scatter(r["ratio_means"], yi, s=170 if s else 90, color=c, zorder=3, edgecolor=BG, linewidth=2)
        ax.text(hi + 0.02, yi, f"×{r['ratio_means']:.2f}" + (f"   q = {r['q']:.3f}" if s else ""), va="center",
                fontsize=11.5, color=c if s else MUTED, fontweight="bold" if s else "normal")
    ax.set_yticks(y, d["ingredient"], fontsize=12.5)
    ax.set_xlim(lo, hi)
    ax.grid(axis="x", color=GRID)
    ax.tick_params(axis="x", labelsize=11)
    n = len(tests)
    _note(fig, f"{n} ингредиентов, тест Манна-Уитни на уровне продуктов, поправка Бенджамини-Хохберга.\n"
               f"Цветом отмечены значимые при q < 0.05 ({len(sig)}), серым ингредиенты из исходных выводов.")
    fig.savefig(out / "05-ingredient-effects.png", facecolor=BG)
    plt.close(fig)


def fig_skin(s: dict, out: Path) -> None:
    d = pd.DataFrame(s["skin"]).set_index("skin_type_clean").reindex(["dry", "combination", "oily", "normal"]).fillna(0)
    fig = _figure("Тип кожи: вывод зависит от словаря",
                  "Слева: отзывы со словами исходного словаря. Справа: жалобы на реакцию (1-2★ и слово о реакции)")
    ax1 = fig.add_axes([0.2, 0.14, 0.32, 0.58])
    ax2 = fig.add_axes([0.6, 0.14, 0.32, 0.58])
    v1 = d["original_lexicon"].to_numpy() * 100
    v2 = d["target"].to_numpy() * 100
    _hbars(ax1, [SKIN_RU[k] for k in d.index], v1, LAV, lambda v: f"{v:.0f}%", 62)
    _hbars(ax2, None, v2, [CORAL if v == v2.max() else BUTTER for v in v2], lambda v: f"{v:.2f}%", v2.max() * 1.3)
    _note(fig, "Исходный словарь ставит первой сухую кожу: он ловит само слово dry. По строгому определению различия малы.")
    fig.savefig(out / "06-skin-types.png", facecolor=BG)
    plt.close(fig)


def fig_pmi(pmi: pd.DataFrame, out: Path) -> None:
    d = pmi.head(18)
    ings = list(dict.fromkeys(d["ingredient"]))
    words = list(dict.fromkeys(d["word"]))
    fig = _figure("PMI: ингредиент в составе и слово-жалоба в отзыве",
                  "Топ-18 пар по точечной взаимной информации, не меньше 30 отзывов на пару", (12, 7.4))
    ax = fig.add_axes([0.08, 0.12, 0.84, 0.64])
    ax.axis("off")
    yi = dict(zip(ings, np.linspace(0.95, 0.05, len(ings)) if len(ings) > 1 else [0.5]))
    yw = dict(zip(words, np.linspace(0.95, 0.05, len(words)) if len(words) > 1 else [0.5]))
    mx = d["pmi"].max()
    for _, r in d.iterrows():
        a, b = yi[r["ingredient"]], yw[r["word"]]
        t = np.linspace(0, 1, 60)
        ax.plot(0.3 + 0.42 * t, a + (b - a) * (3 * t ** 2 - 2 * t ** 3), color=LAV,
                alpha=float(np.clip(0.3 + 0.6 * r["pmi"] / mx, 0.15, 0.95)), lw=1 + 5 * float(np.clip(r["pmi"] / mx, 0, 1)) ** 2)
    for n, y in yi.items():
        ax.scatter(0.3, y, s=200, color=BUTTER, zorder=3, edgecolor=BG, lw=2)
        ax.text(0.28, y, n, ha="right", va="center", fontsize=12.5, color=BUTTER, fontweight="bold")
    for n, y in yw.items():
        ax.scatter(0.72, y, s=150, color=CORAL, zorder=3, edgecolor=BG, lw=2)
        ax.text(0.74, y, n, ha="left", va="center", fontsize=12.5)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    _note(fig, "PMI > 0: слово встречается в отзывах о продуктах с этим ингредиентом чаще, чем при независимости.\n"
               "Это ассоциации, а не причина: связь может идти через бренд или конкретный продукт.")
    fig.savefig(out / "07-pmi.png", facecolor=BG)
    plt.close(fig)


def build(results: Path, out: Path) -> None:
    _style()
    out.mkdir(parents=True, exist_ok=True)
    s = json.loads((results / "summary.json").read_text())
    fig_eda(s, out)
    fig_words(pd.read_csv(results / "candidate_words.csv"), out)
    fig_lexicon(s, out)
    fig_trap(pd.read_csv(results / "ingredient_raw_counts.csv"), out)
    fig_effects(pd.read_csv(results / "ingredient_tests.csv"), out)
    fig_skin(s, out)
    fig_pmi(pd.read_csv(results / "ingredient_word_pmi.csv"), out)
