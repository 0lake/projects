"""Графики для README. Строятся только из файлов в results/, большие данные не нужны.

Запуск из корня проекта: python recheck/make_figures.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
ORIG, RECHECK, OUT = ROOT / "results/original", ROOT / "results/recheck", ROOT / "assets/figures"

BG, PANEL = "#120d22", "#1b1530"
INK, MUTED, GRID = "#f4f0ff", "#a49cc4", (1, 1, 1, 0.08)
LAV, BUTTER, CORAL, MINT = "#b9a4ff", "#ffe08a", "#ff8a78", "#7ee0c3"

for f in fm.findSystemFonts():
    if "/inter/" in f.lower():
        fm.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "none",
    "axes.facecolor": "none", "figure.facecolor": BG, "font.size": 12,
})


def figure(title, subtitle, size=(12, 6.6)):
    fig = plt.figure(figsize=size, dpi=150)
    bg = fig.add_axes([0, 0, 1, 1], zorder=-1)
    bg.axis("off")
    bg.add_patch(FancyBboxPatch((0.012, 0.02), 0.976, 0.96, boxstyle="round,pad=0,rounding_size=0.02",
                                fc=PANEL, ec=(1, 1, 1, 0.07), lw=1.2, transform=bg.transAxes))
    bg.add_patch(plt.Rectangle((0.045, 0.905), 0.032, 0.007, fc=BUTTER, transform=bg.transAxes))
    fig.text(0.045, 0.855, title, fontsize=21, fontweight="bold", color=INK)
    fig.text(0.045, 0.815, subtitle, fontsize=12.5, color=MUTED)
    return fig


def note(fig, text):
    fig.text(0.045, 0.04, text, fontsize=10, color=(1, 1, 1, 0.45), va="bottom", linespacing=1.5)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, facecolor=BG)
    plt.close(fig)


def rounded_barh(ax, y, width, color, h=0.62, left=0):
    for yi, wi, li in zip(np.atleast_1d(y), np.atleast_1d(width), np.atleast_1d(left) * np.ones(np.size(y))):
        ax.add_patch(FancyBboxPatch((li, yi - h / 2), wi, h, boxstyle="round,pad=0,rounding_size=0.18",
                                    fc=color, ec="none", mutation_aspect=1 / 40))


def fig_lexicon_by_rating(summary):
    d = pd.DataFrame(summary["by_rating"])
    fig = figure("Исходный лексикон почти не отличает жалобы от похвалы",
                 "Доля отзывов, которые словарь помечает как жалобу, по оценке отзыва")
    ax = fig.add_axes([0.07, 0.2, 0.88, 0.53])
    x = np.arange(len(d))
    w = 0.36
    for off, col, color, label in ((-w / 2 - 0.02, "orig_complaint", LAV, "исходный лексикон"),
                                   (w / 2 + 0.02, "reaction", BUTTER, "узкий словарь реакции кожи")):
        vals = d[col].to_numpy() * 100
        ax.bar(x + off, vals, w, color=color, zorder=3)
        for xi, v in zip(x + off, vals):
            ax.text(xi, v + 1.2, f"{v:.0f}%", ha="center", va="bottom", fontsize=12.5, fontweight="bold",
                    color=color)
    ax.set_xticks(x, [f"{int(r)} ★" for r in d["rating"]], fontsize=14)
    ax.set_ylim(0, 62)
    ax.set_yticks([])
    ax.axhline(0, color=(1, 1, 1, .2), lw=1)
    for i, (c, t) in enumerate(((LAV, "исходный лексикон"), (BUTTER, "узкий словарь реакции кожи"))):
        fig.patches.append(FancyBboxPatch((0.62 + i * 0.0, 0.775 - i * 0.045), 0.018, 0.022,
                                          boxstyle="round,pad=0,rounding_size=0.004", fc=c,
                                          transform=fig.transFigure, figure=fig))
        fig.text(0.645, 0.786 - i * 0.045, t, fontsize=12, va="center", color=INK)
    note(fig, "Пятизвёздочные отзывы срабатывают в 44% случаев, однозвёздочные в 51%.\n"
              "Узкий словарь даёт 16% против 26%: разница есть, но слова о реакции встречаются и в похвале.")
    save(fig, "01-lexicon-by-rating.png")


def fig_complaint_words():
    d = pd.read_csv(ORIG / "candidate_words.csv").head(15).iloc[::-1]
    fig = figure("Слова, которые сильнее всего отличают жалобы",
                 "Логарифм отношения частот в отзывах 1-2★ и 4-5★, основы слов после стемминга", (12, 7.4))
    ax = fig.add_axes([0.16, 0.12, 0.76, 0.64])
    y = np.arange(len(d))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("lb", [LAV, CORAL])
    v = d["logratio"].to_numpy()
    colors = cmap((v - v.min()) / (v.max() - v.min()))
    ax.barh(y, v, 0.66, color=colors, zorder=3)
    for yi, vi, c in zip(y, v, d["complaint"]):
        ax.text(vi + 0.06, yi, f"{vi:.1f}", va="center", fontsize=11, color=INK)
    ax.set_yticks(y, d["stem"], fontsize=13)
    ax.set_xticks([])
    ax.set_xlim(0, v.max() * 1.1)
    note(fig, "Почти все слова про качество и возврат (refund, trash, garbag), а не про кожу. "
              "Слова о реакции появляются ниже, начиная с flakier.")
    save(fig, "02-complaint-words.png")


def fig_count_trap(res):
    top = pd.read_csv(ORIG / "top_ingredients_complaints.csv").head(8)
    total_products = 1416
    share = res.set_index("ingredient")["products"].reindex(top["ingredient"]) / total_products * 100
    fig = figure("Глицерин первый в жалобах, потому что он почти везде",
                 "Слева: упоминаний в отзывах-жалобах (исходный топ). Справа: доля продуктов с ингредиентом")
    ax1 = fig.add_axes([0.2, 0.12, 0.33, 0.62])
    ax2 = fig.add_axes([0.6, 0.12, 0.33, 0.62])
    y = np.arange(len(top))[::-1]
    ax1.barh(y, top["count"] / 1000, 0.62, color=LAV)
    for yi, v in zip(y, top["count"] / 1000):
        ax1.text(v + 4, yi, f"{v:.0f} тыс.", va="center", fontsize=11)
    ax1.set_yticks(y, top["ingredient"], fontsize=12.5)
    ax1.set_xticks([])
    ax1.set_xlim(0, 330)
    ax2.barh(y, share.to_numpy(), 0.62, color=BUTTER)
    for yi, v in zip(y, share.to_numpy()):
        ax2.text(v + 1.5, yi, f"{v:.0f}%", va="center", fontsize=11)
    ax2.set_yticks([])
    ax2.set_xticks([])
    ax2.set_xlim(0, 100)
    note(fig, "Сырые счётчики повторяют частоту ингредиента в ассортименте. "
              "Чтобы говорить о связи с жалобами, нужно сравнивать с продуктами без ингредиента.")
    save(fig, "03-count-trap.png")


def fig_effects(res):
    names = ["sclerocarya birrea seed oil", "phenoxyethanol", "alcohol denat", "linalool", "fragrance",
             "glycerin", "silica", "butylene glycol", "bht", "alcohol", "parfum", "tocopherol", "1,2-hexanediol"]
    d = res.set_index("ingredient").loc[names].reset_index()
    d = d.sort_values("ratio_means")
    fig = figure("Что остаётся после честного сравнения",
                 "Отношение средней доли жалоб на реакцию: продукты с ингредиентом к продуктам без него", (12, 7.4))
    ax = fig.add_axes([0.24, 0.17, 0.62, 0.59])
    y = np.arange(len(d))
    ax.axvline(1, color=(1, 1, 1, .35), lw=1.2, ls=(0, (3, 4)), zorder=1)
    for yi, (_, r) in zip(y, d.iterrows()):
        sig = r["q"] < 0.05
        color = (CORAL if r["ratio_means"] > 1 else MINT) if sig else MUTED
        ax.plot([1, r["ratio_means"]], [yi, yi], color=color, lw=3 if sig else 2, alpha=.9, zorder=2)
        ax.scatter(r["ratio_means"], yi, s=170 if sig else 90, color=color, zorder=3,
                   edgecolor=BG, linewidth=2)
        lab = f"×{r['ratio_means']:.2f}   q = {r['q']:.2f}" if sig else f"×{r['ratio_means']:.2f}"
        ax.text(1.5, yi, lab, va="center", fontsize=11.5, color=color if sig else MUTED,
                fontweight="bold" if sig else "normal")
    ax.set_yticks(y, d["ingredient"], fontsize=12.5)
    ax.set_xlim(0.8, 1.75)
    ax.set_xticks([0.8, 0.9, 1, 1.1, 1.2, 1.3, 1.4])
    ax.tick_params(axis="x", labelsize=11)
    ax.grid(axis="x", color=GRID)
    note(fig, "1416 продуктов, 286 ингредиентов, тест Манна-Уитни с поправкой Бенджамини-Хохберга.\n"
              "Цветом отмечены 4 значимых при q < 0.05, серым ингредиенты из исходных выводов.")
    save(fig, "04-ingredient-effects.png")


def fig_skin(summary):
    d = pd.DataFrame(summary["skin"]).set_index("skin_type_clean").loc[["dry", "combination", "oily", "normal"]]
    labels = {"dry": "сухая", "combination": "комбинированная", "oily": "жирная", "normal": "нормальная"}
    fig = figure("Тип кожи: результат зависит от словаря",
                 "Слева: доля отзывов со словами из исходного лексикона. Справа: 1-2★ и слова о реакции кожи")
    ax1 = fig.add_axes([0.2, 0.14, 0.32, 0.58])
    ax2 = fig.add_axes([0.6, 0.14, 0.32, 0.58])
    y = np.arange(4)[::-1]
    v1, v2 = d["orig"].to_numpy() * 100, d["target"].to_numpy() * 100
    ax1.barh(y, v1, 0.6, color=LAV)
    ax2.barh(y, v2, 0.6, color=[CORAL if v == v2.max() else BUTTER for v in v2])
    for ax, v, fmt in ((ax1, v1, "{:.0f}%"), (ax2, v2, "{:.2f}%")):
        for yi, vi in zip(y, v):
            ax.text(vi * 1.02 + 0.05, yi, fmt.format(vi), va="center", fontsize=12)
        ax.set_xticks([])
    ax1.set_yticks(y, [labels[i] for i in d.index], fontsize=13)
    ax2.set_yticks([])
    ax1.set_xlim(0, 62)
    ax2.set_xlim(0, 3.4)
    note(fig, "По исходному словарю первой выходит сухая кожа: он ловит само слово dry. "
              "По узкому определению различия малы, а выше всех жирная кожа.")
    save(fig, "05-skin-types.png")


def fig_network():
    d = pd.read_csv(ORIG / "pmi_results_clean.csv").head(20)
    ings = list(dict.fromkeys(d["ingredient"]))
    words = list(dict.fromkeys(d["complaint_word"]))
    fig = figure("«Коллокации» ингредиентов и слов-жалоб",
                 "Топ-20 пар из исходного анализа: на деле это косинусная близость, а не PMI", (12, 7.2))
    ax = fig.add_axes([0.08, 0.1, 0.84, 0.66])
    ax.axis("off")
    yi = {n: y for n, y in zip(ings, np.linspace(0.9, 0.1, len(ings)))}
    yw = {n: y for n, y in zip(words, np.linspace(0.95, 0.05, len(words)))}
    smax = d["pmi"].max()
    for _, r in d.iterrows():
        a, b = yi[r["ingredient"]], yw[r["complaint_word"]]
        t = np.linspace(0, 1, 60)
        xs = 0.22 + (0.78 - 0.22) * t
        ys = a + (b - a) * (3 * t ** 2 - 2 * t ** 3)
        ax.plot(xs, ys, color=LAV, alpha=0.25 + 0.6 * r["pmi"] / smax, lw=1 + 5 * (r["pmi"] / smax) ** 2)
    for n, y in yi.items():
        ax.scatter(0.22, y, s=260, color=BUTTER, zorder=3, edgecolor=BG, lw=2)
        ax.text(0.19, y, n, ha="right", va="center", fontsize=14, fontweight="bold", color=BUTTER)
    for n, y in yw.items():
        ingr_token = n in {"denat", "denatur"}
        ax.scatter(0.78, y, s=150, color=CORAL if ingr_token else LAV, zorder=3, edgecolor=BG, lw=2)
        ax.text(0.81, y, n, ha="left", va="center", fontsize=12.5, color=CORAL if ingr_token else INK)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    note(fig, "Самые сильные связи ведут к denat и denatur: это часть названия ингредиента alcohol denat., а не жалоба (отмечены красным).\n"
              "Остальное в основном про запах (aceton, gasolin, stench) и возврат (refund, receipt), а не про реакцию кожи.")
    save(fig, "06-collocations.png")


def main():
    res = pd.read_csv(RECHECK / "ingredient_product_level.csv")
    summary = json.loads((RECHECK / "summary.json").read_text())
    fig_lexicon_by_rating(summary)
    fig_complaint_words()
    fig_count_trap(res)
    fig_effects(res)
    fig_skin(summary)
    fig_network()


if __name__ == "__main__":
    main()
