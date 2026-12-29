"""Графики для README в общем стиле портфолио. Строятся только из таблиц results/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.colors import to_hex

for _parent in Path(__file__).resolve().parents:
    if (_parent / "tools" / "poster" / "poster.py").exists():
        sys.path.insert(0, str(_parent / "tools" / "poster"))
        break
from poster import Poster  # noqa: E402

LAV, BUTTER, CORAL, MINT, PINK = range(5)
SKIN_RU = {"dry": "сухая", "combination": "комбинированная", "oily": "жирная", "normal": "нормальная"}


def _ru(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _hbars(fig, ax, labels, values, color, fmt, size=14):
    y = np.arange(len(values))[::-1]
    fig.bars(ax, y, values, color, horizontal=True, width=.6)
    for yi, v in zip(y, values):
        fig.value(ax, v, yi, fmt(v), ha="left", va="center", dx=.15, dy=-.02, size=size)
    ax.set_yticks(y, labels) if labels is not None else ax.set_yticks([])
    ax.set(xticks=[], xlim=(0, max(values)), ylim=(-.6, len(values) - .4))


def fig_eda(s: dict, out: Path) -> None:
    total = f"{s['reviews']:,}".replace(",", " ")
    fig = Poster("Почти все отзывы хвалят", f"{total} отзывов после очистки, медианная длина "
                 f"{s['median_length']:.0f} символов", "sephora", (12.6, 7),
                 note="Отзывов с оценкой 1-2 около десятой части. Именно на них строятся слова-маркеры жалоб.")
    c = fig.p["c"]
    ax1 = fig.ax(x=(0, .53), left=.45, right=.3, top=.8, bottom=.65)
    r = pd.Series({int(k): v for k, v in s["rating_counts"].items()}).reindex(range(1, 6), fill_value=0)
    share = r / r.sum() * 100
    fig.bars(ax1, range(5), share.values, [c[CORAL], c[CORAL], fig.p["quiet"], c[LAV], c[LAV]], width=.66)
    for i, v in enumerate(share.values):
        fig.value(ax1, i, v, f"{v:.0f}%", size=18)
    fig.baseline(ax1)
    ax1.set_xticks(range(5), [f"{k} ★" for k in r.index], fontsize=15)
    ax1.set(yticks=[], xlim=(-.55, 4.6), ylim=(0, share.max() * 1.12))
    fig.label(ax1, "оценка")
    ax2 = fig.ax(x=(.53, 1), left=2.05, right=.95, top=.8, bottom=.45)
    skin = pd.Series(s["skin_counts"]).reindex(["combination", "dry", "normal", "oily"]).fillna(0)
    skin = skin / skin.sum() * 100
    _hbars(fig, ax2, [SKIN_RU[k] for k in skin.index], skin.values, c[BUTTER], lambda v: f"{v:.0f}%", 17)
    ax2.tick_params(labelsize=13.5)
    fig.label(ax2, "тип кожи автора", dx=-1.6)
    fig.save(out / "01-corpus.png")


def fig_words(cand: pd.DataFrame, out: Path) -> None:
    d = cand.head(15).iloc[::-1]
    fig = Poster("Слова, которыми ругаются", "Log-ratio частот в отзывах 1-2★ и 4-5★, основы слов после стемминга",
                 "sephora", (12, 8.6),
                 note="Почти все слова про качество и возврат, а не про кожу: log-odds находит недовольство вообще.")
    c = fig.p["c"]
    v = d["logratio"].to_numpy()
    cmap = fig.cmap(c[LAV], c[PINK], c[CORAL])
    ax = fig.ax(left=1.8, right=1.0, top=.3, bottom=.3)
    pos = np.arange(len(d))
    fig.bars(ax, pos, v, [to_hex(cmap(q)) for q in (v - v.min()) / max(v.max() - v.min(), 1e-9)], horizontal=True,
             width=.66)
    for yi, vi in zip(pos, v):
        fig.value(ax, vi, yi, _ru(vi), ha="left", va="center", dx=.15, dy=-.02, size=14)
    ax.set_yticks(pos, d["stem"], fontsize=15)
    ax.set(xticks=[], xlim=(0, v.max()), ylim=(-.6, len(d) - .4))
    fig.save(out / "02-complaint-words.png")


def fig_lexicon(s: dict, out: Path) -> None:
    d = pd.DataFrame(s["by_rating"]).set_index("rating").reindex(range(1, 6)).fillna(0).reset_index()
    o, r = d.set_index("rating")["original_lexicon"] * 100, d.set_index("rating")["reaction"] * 100
    fig = Poster("Старый словарь ругает всех подряд", "Доля отзывов, которые словарь помечает как жалобу, по оценке",
                 "sephora", (12, 7.4),
                 note=f"Исходный словарь: {o[5]:.0f}% пятизвёздочных против {o[1]:.0f}% однозвёздочных, потому что в нём "
                      f"dry, oil, red, pore.\nСловарь реакции: {r[5]:.0f}% против {r[1]:.0f}%. Поэтому жалоба на реакцию "
                      "в проекте: оценка 1-2 и слово о реакции.")
    c = fig.p["c"]
    ax = fig.ax(left=.4, right=.4, top=.8, bottom=.65)
    x = np.arange(len(d))
    for k, (column, color) in enumerate((("original_lexicon", c[LAV]), ("reaction", c[BUTTER]))):
        values = d[column].to_numpy() * 100
        xs = x + (k - .5) * .42
        fig.bars(ax, xs, values, color, width=.36)
        for xi, v in zip(xs, values):
            fig.value(ax, xi, v, f"{v:.0f}%", size=17)
    fig.baseline(ax)
    ax.set_xticks(x, [f"{int(k)} ★" for k in d["rating"]], fontsize=16)
    ax.set(yticks=[], xlim=(-.55, 4.55), ylim=(0, 56))
    fig.legend(ax, [(c[LAV], "исходный словарь из R"), (c[BUTTER], "словарь реакции кожи")])
    fig.save(out / "03-lexicon-by-rating.png")


def fig_trap(trap: pd.DataFrame, out: Path) -> None:
    d = trap.head(8)
    fig = Poster("Ловушка частых ингредиентов", "Их винят чаще просто потому, что они почти в каждой банке", "sephora",
                 (12.6, 7.2), note="Чтобы говорить о связи с жалобами, нужно сравнивать с продуктами без ингредиента, а "
                                   "не считать упоминания.")
    c = fig.p["c"]
    ax1 = fig.ax(x=(0, .57), left=2.1, right=1.25, top=.8, bottom=.3)
    ax2 = fig.ax(x=(.57, 1), left=.35, right=.95, top=.8, bottom=.3)
    mentions = d["mentions_in_complaints"] / 1000
    _hbars(fig, ax1, d["ingredient"], mentions.values, c[LAV], lambda v: f"{_ru(v)} тыс.")
    _hbars(fig, ax2, None, d["product_share"].values * 100, c[BUTTER], lambda v: f"{v:.0f}%")
    ax1.tick_params(labelsize=14)
    fig.label(ax1, "упоминаний в жалобах")
    fig.label(ax2, "доля продуктов с ним")
    fig.save(out / "04-count-trap.png")


def fig_effects(tests: pd.DataFrame, out: Path) -> None:
    named = ["glycerin", "phenoxyethanol", "butylene glycol", "alcohol", "alcohol denat", "bht", "silica",
             "fragrance", "parfum", "tocopherol", "linalool"]
    sig = tests[tests["q"] < 0.05]["ingredient"].tolist()
    keep = list(dict.fromkeys(sig + [n for n in named if n in set(tests["ingredient"])]))
    d = tests.set_index("ingredient").loc[keep].reset_index().sort_values("ratio_means")
    fig = Poster("Что осталось после честного сравнения", "Во сколько раз чаще жалуются на продукты с ингредиентом",
                 "sephora", (12.4, 8.8),
                 note=f"{len(tests)} ингредиентов, тест Манна-Уитни на уровне продуктов, поправка Бенджамини-Хохберга.\n"
                      f"Цветом отмечены значимые при q < 0,05 ({len(sig)}), серым ингредиенты из исходных выводов.")
    c, ink = fig.p["c"], fig.p["ink"]
    ax = fig.ax(left=3.15, right=2.35, top=.6, bottom=.6, grid="x")
    ax.axvline(1, color=ink, lw=2.4, zorder=2)
    for yi, (_, r) in enumerate(d.iterrows()):
        s, ratio = r["q"] < 0.05, r["ratio_means"]
        color = (c[CORAL] if ratio > 1 else c[MINT]) if s else fig.p["quiet"]
        ax.plot([1, ratio], [yi, yi], color=ink if s else color, lw=7 if s else 3, solid_capstyle="butt", zorder=3)
        if s:
            ax.plot([1, ratio], [yi, yi], color=color, lw=3.6, solid_capstyle="butt", zorder=4)
        ax.scatter(ratio, yi, s=230 if s else 90, color=color, zorder=5, edgecolor=ink, lw=2 if s else 1.2)
        text = f"×{_ru(ratio, 2)}" + (f"  q = {_ru(r['q'], 3)}" if s else "")
        ax.text(1.03, yi, text, transform=ax.get_yaxis_transform(), va="center", fontsize=13.5,
                color=ink if s else fig.p["muted"])
    ax.text(.985, len(d) - .35, "жалуются реже ←", ha="right", fontsize=12.5, color=fig.p["muted"])
    ax.text(1.015, len(d) - .35, "→ жалуются чаще", ha="left", fontsize=12.5, color=fig.p["muted"])
    ax.set_yticks(range(len(d)), d["ingredient"], fontsize=13.5)
    ax.set(xlim=(min(.8, d["ratio_means"].min() - .05), max(1.45, d["ratio_means"].max() + .05)),
           ylim=(-.6, len(d) - .4))
    ax.xaxis.set_major_formatter(lambda v, _: f"×{_ru(v)}")
    fig.save(out / "05-ingredient-effects.png")


def fig_skin(s: dict, out: Path) -> None:
    d = pd.DataFrame(s["skin"]).set_index("skin_type_clean").reindex(["dry", "combination", "oily", "normal"]).fillna(0)
    fig = Poster("Кому хуже? Зависит от словаря", "Доля жалоб по типу кожи: два словаря дают разный ответ", "sephora",
                 (12.4, 6.6), note="Исходный словарь ставит первой сухую кожу: он ловит само слово dry. По строгому "
                                   "определению (1-2★ и слово о реакции) различия малы.")
    c = fig.p["c"]
    ax1 = fig.ax(x=(0, .57), left=2.1, right=1.0, top=.85, bottom=.3)
    ax2 = fig.ax(x=(.57, 1), left=.35, right=1.15, top=.85, bottom=.3)
    v1, v2 = d["original_lexicon"].to_numpy() * 100, d["target"].to_numpy() * 100
    _hbars(fig, ax1, [SKIN_RU[k] for k in d.index], v1, [c[CORAL] if v == v1.max() else c[LAV] for v in v1],
           lambda v: f"{v:.0f}%", 17)
    _hbars(fig, ax2, None, v2, [c[CORAL] if v == v2.max() else c[BUTTER] for v in v2], lambda v: f"{_ru(v, 2)}%", 17)
    ax1.tick_params(labelsize=14)
    fig.label(ax1, "исходный словарь")
    fig.label(ax2, "жалоба на реакцию")
    fig.save(out / "06-skin-types.png")


def fig_pmi(pmi: pd.DataFrame, out: Path) -> None:
    d = pmi.head(18)
    ings, words = list(dict.fromkeys(d["ingredient"])), list(dict.fromkeys(d["word"]))
    fig = Poster("Ингредиент и слово-жалоба", "Топ-18 пар по PMI, не меньше 30 отзывов на пару", "sephora", (12.4, 8.8),
                 note="PMI > 0: слово встречается в отзывах о продуктах с этим ингредиентом чаще, чем при независимости.\n"
                      "Это ассоциации, а не причина: связь может идти через бренд или конкретный продукт.")
    c, ink = fig.p["c"], fig.p["ink"]
    ax = fig.ax(left=.3, right=.3, top=.3, bottom=.3)
    ax.axis("off")
    yi = dict(zip(ings, np.linspace(.96, .04, len(ings)) if len(ings) > 1 else [.5]))
    yw = dict(zip(words, np.linspace(.9, .1, len(words)) if len(words) > 1 else [.5]))
    hue = dict(zip(words, [c[LAV], c[CORAL], c[MINT], c[PINK], c[BUTTER]] * 5))
    lo, hi = d["pmi"].min(), d["pmi"].max()
    t = np.linspace(0, 1, 80)
    for _, r in d.iloc[::-1].iterrows():
        a, b = yi[r["ingredient"]], yw[r["word"]]
        width = 3 + 7 * (r["pmi"] - lo) / max(hi - lo, 1e-9)
        curve = a + (b - a) * (3 * t ** 2 - 2 * t ** 3)
        ax.plot(.37 + .36 * t, curve, color=ink, lw=width + 2.6, solid_capstyle="butt", zorder=2)
        ax.plot(.37 + .36 * t, curve, color=hue[r["word"]], lw=width, solid_capstyle="butt", zorder=2.1)
    for name, y in yi.items():
        ax.scatter(.37, y, s=230, color=c[BUTTER], zorder=5, edgecolor=ink, lw=2)
        ax.text(.345, y, name, ha="right", va="center", fontsize=14, color=ink)
    for name, y in yw.items():
        ax.scatter(.73, y, s=300, color=hue[name], zorder=5, edgecolor=ink, lw=2)
        ax.text(.755, y, name, ha="left", va="center", fontsize=16, color=ink)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    fig.save(out / "07-pmi.png")


def build(results: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    s = json.loads((results / "summary.json").read_text())
    fig_eda(s, out)
    fig_words(pd.read_csv(results / "candidate_words.csv"), out)
    fig_lexicon(s, out)
    fig_trap(pd.read_csv(results / "ingredient_raw_counts.csv"), out)
    fig_effects(pd.read_csv(results / "ingredient_tests.csv"), out)
    fig_skin(s, out)
    fig_pmi(pd.read_csv(results / "ingredient_word_pmi.csv"), out)
