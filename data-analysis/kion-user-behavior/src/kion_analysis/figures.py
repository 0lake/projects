"""Графики проекта в общем стиле портфолио: неоновая обложка и экран кинотеатра."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

for _parent in Path(__file__).resolve().parents:
    if (_parent / "tools" / "poster" / "poster.py").exists():
        sys.path.insert(0, str(_parent / "tools" / "poster"))
        break
from poster import Poster  # noqa: E402

INCOME_RU = {"income_0_20": "до 20", "income_20_40": "20-40", "income_40_60": "40-60", "income_60_90": "60-90",
             "income_90_150": "90-150", "income_150_inf": "150+"}
AGE_RU = {"age_18_24": "18-24", "age_25_34": "25-34", "age_35_44": "35-44", "age_45_54": "45-54",
          "age_55_64": "55-64", "age_65_inf": "65+"}
PINK, VIOLET, CORAL, GOLD, SKY = range(5)


def _fmt_dur(sec: float) -> str:
    if sec < 60:
        return f"{sec:.0f} с"
    if sec < 3600:
        return f"{sec / 60:.0f} мин"
    return f"{sec / 3600:.1f} ч".replace(".", ",")


def _p_text(p: float) -> str:
    return "p < 0,001" if p < 0.001 else f"p = {p:.3f}".replace(".", ",")


def fig_duration(s: dict, out: Path) -> None:
    d, h = s["describe"]["total_dur"], s["duration_hist"]
    counts, edges = np.array(h["counts"]), np.array(h["edges"])
    ratio = f"{d['mean'] / d['median']:.1f}".replace(".", ",")
    fig = Poster("Длинный хвост марафонов", "Сколько длится просмотр, логарифмическая шкала", "kion", (12, 7.4),
                 note=f"{d['share_under_60s'] * 100:.0f}% просмотров короче минуты, самое частое значение {d['mode']} "
                      f"секунд. Среднее в {ratio} раза больше медианы:\nего тянут вверх редкие марафоны сериалов, "
                      "поэтому дальше сравниваются медианы и ранги.")
    c, ink = fig.p["c"], fig.p["ink"]
    ax = fig.ax(left=.4, right=.4, bottom=.6, top=.3)
    centers, width = (edges[:-1] + edges[1:]) / 2, edges[1] - edges[0]
    cmap = fig.cmap(c[VIOLET], "#c13cff", c[PINK], c[CORAL])
    ax.bar(centers, counts, width, color=cmap(np.linspace(0, 1, len(counts))), edgecolor=ink, lw=1.5, zorder=3)
    ymax = counts.max() * 1.3
    for value, label, color, align, shift in ((d["median"], "медиана", ink, "right", -.06),
                                              (d["mean"], "среднее", c[PINK], "left", .06)):
        x = np.log10(value)
        ax.plot([x, x], [0, ymax], color=color, lw=2.6, ls=(0, (3, 2)), zorder=5)
        ax.text(x + shift, ymax, f"{label}\n{_fmt_dur(value)}", color=color, fontsize=17, va="top", ha=align,
                linespacing=1.25)
    fig.baseline(ax)
    ticks = [1, 10, 60, 600, 3600, 36000, 360000]
    ax.set_xticks(np.log10(ticks), ["1 с", "10 с", "1 мин", "10 мин", "1 ч", "10 ч", "100 ч"])
    ax.set(yticks=[], ylim=(0, ymax * 1.02), xlim=(edges[0], edges[-1]))
    fig.save(out / "01-duration.png")


def fig_audience(s: dict, out: Path) -> None:
    demo = s["describe"]["demographics"]
    miss = demo["age"]["missing_share"] * 100
    fig = Poster("Кто сидит перед экраном", "Доли зрителей по возрасту, доходу (тыс. ₽ в месяц) и полу", "kion", (13, 7),
                 note=f"Ядро аудитории 25-44 года с доходом 20-60 тысяч. У {miss:.0f}% взаимодействий демография не "
                      "указана, в тестах они не участвуют.")
    c = fig.p["c"]
    for column, names, span, label, color in (("age", AGE_RU, (0, .42), "возраст", c[PINK]),
                                              ("income", INCOME_RU, (.42, .82), "доход", c[VIOLET]),
                                              ("sex", {"Ж": "жен.", "М": "муж."}, (.82, 1), "пол", c[CORAL])):
        ax = fig.ax(x=span, left=.35, right=.2, top=.75, bottom=.6)
        share = pd.Series(demo[column]["share"]) * 100
        x = np.arange(len(share))
        fig.bars(ax, x, share.values, color, width=.68)
        for xi, v in zip(x, share.values):
            fig.value(ax, xi, v, f"{v:.0f}%" if v >= .5 else "<1%", size=14)
        fig.baseline(ax)
        ax.set_xticks(x, [names[k] for k in share.index], fontsize=11.5)
        ax.set(yticks=[], xlim=(-.55, len(x) - .4), ylim=(0, 60))
        fig.label(ax, label, dy=.2)
    fig.save(out / "02-audience.png")


def fig_income_duration(t2: pd.DataFrame, test: dict, out: Path) -> None:
    stats = f"p = {test['p_value']:.2f}, ε² = {test['effect']:.4f}".replace(".", ",")
    fig = Poster("Доход почти ничего не решает", "Медианная длительность просмотра по доходу, тыс. ₽ в месяц", "kion",
                 (12, 7), note=f"Краскел-Уоллис: {stats.replace(', ε', '; ε')}. Различий нет. Группа 90-150 выглядит "
                               "выше, но в ней всего 247 просмотров.\nГруппа 150+ исключена: в ней 14 наблюдений. Жёлтым группы меньше 300 просмотров.")
    c = fig.p["c"]
    ax = fig.ax(left=1.2, right=2.7, top=.35, bottom=.3)
    t = t2.iloc[::-1].reset_index(drop=True)
    y, median = np.arange(len(t)), t["median"].to_numpy() / 60
    fig.bars(ax, y, median, [c[GOLD] if n < 300 else c[VIOLET] for n in t["n"]], horizontal=True)
    for yi, v, n in zip(y, median, t["n"]):
        fig.value(ax, v, yi, f"{v:.0f} мин", ha="left", va="center", dx=.18, dy=-.02, size=18)
        fig.value(ax, v, yi, f"n = {n}", ha="left", va="center", dx=1.2, dy=-.02, size=12.5, color=fig.p["muted"])
    ax.set_yticks(y, [INCOME_RU[i] for i in t["income"]], fontsize=15)
    ax.set(xticks=[], xlim=(0, median.max()), ylim=(-.6, len(t) - .4))
    fig.save(out / "03-income-duration.png")


def fig_sex_duration(t3: pd.DataFrame, out: Path) -> None:
    fig = Poster("Вся разница в сериалах", "Медианная длительность просмотра у женщин и мужчин, минуты", "kion",
                 (12, 7.4),
                 note="В целом разница значима, но эффект пренебрежимо мал (r = 0,04). Внутри фильмов её нет совсем.\n"
                      "Женщины чаще смотрят сериалы, а сериалы смотрят дольше: часть общей разницы объясняется типом "
                      "контента.")
    c = fig.p["c"]
    ax = fig.ax(left=.4, right=.4, bottom=.85, top=.75)
    labels = {"все": "весь контент", "film": "фильмы", "series": "сериалы"}
    x = np.arange(len(t3))
    for k, (column, color) in enumerate((("median_women", c[PINK]), ("median_men", c[VIOLET]))):
        values = t3[column].to_numpy() / 60
        xs = x + (k - .5) * .38
        fig.bars(ax, xs, values, color, width=.32)
        for xi, v in zip(xs, values):
            fig.value(ax, xi, v, f"{v:.0f}", size=20)
    for xi, (_, r) in zip(x, t3.iterrows()):
        effect = f"r = {r['rank_biserial']:.2f}".replace(".", ",")
        fig.value(ax, xi, 0, f"{_p_text(r['p_value'])}; {effect}", va="top", dy=-.42, size=12.5, color=fig.p["muted"])
    fig.baseline(ax)
    ax.set_xticks(x, [labels[t] for t in t3["content_type"]], fontsize=16)
    ax.set(yticks=[], xlim=(-.55, len(x) - .45), ylim=(0, t3[["median_women", "median_men"]].max().max() / 60 * 1.12))
    fig.legend(ax, [(c[PINK], "женщины"), (c[VIOLET], "мужчины")])
    fig.save(out / "04-sex-duration.png")


def fig_rating_duration(t4: pd.DataFrame, test: dict, out: Path) -> None:
    rho = f"{test['effect']:.3f}".replace(".", ",")
    fig = Poster("Рейтинг почти не держит у экрана", "Медианная длительность просмотра по рейтингу Кинопоиска, минуты",
                 "kion", (12, 7.4),
                 note=f"Спирмен ρ = {rho}: значимо из-за большой выборки, но рейтинг объясняет меньше 1% разброса рангов "
                      "длительности.\nКонтент без рейтинга (0 в исходных данных) исключён: это пропуск, а не оценка.")
    ax = fig.ax(left=.4, right=.4, bottom=.85, top=.4)
    x, values = np.arange(len(t4)), t4["median"].to_numpy() / 60
    fig.bars(ax, x, values, fig.p["c"][CORAL], width=.64)
    for xi, v, n in zip(x, values, t4["n"]):
        fig.value(ax, xi, v, f"{v:.0f}", size=20)
        fig.value(ax, xi, 0, f"n = {n}", va="top", dy=-.42, size=12, color=fig.p["muted"])
    labels = [s.strip("(]").replace(", ", "-").replace("0.0-", "до ").replace("8.0-10.0", "больше 8")
              .replace(".", ",") for s in t4["rating_kp"]]
    fig.baseline(ax)
    ax.set_xticks(x, labels, fontsize=14.5)
    ax.set(yticks=[], xlim=(-.55, len(x) - .45), ylim=(0, values.max() * 1.12))
    fig.save(out / "05-rating-duration.png")


def fig_content_mix(t5: pd.DataFrame, t6: pd.DataFrame, tests: pd.DataFrame, out: Path) -> None:
    t = tests.set_index("task")
    stats = [f"χ² = {t.loc[k, 'statistic']:.0f}, V = {t.loc[k, 'effect']:.2f}".replace("0.", "0,") for k in (5, 6)]
    fig = Poster("Кто выбирает сериалы", "Доля сериалов в просмотрах, усы: 95% доверительный интервал", "kion",
                 (12.6, 7.4), note=f"Пол: {stats[0]}. Доход: {stats[1]}. Обе связи значимы, но слабые.\n"
                                   "Различие по доходу держится в основном на маленькой группе «до 20» (288 просмотров).")
    c, ink = fig.p["c"], fig.p["ink"]
    ax1, ax2 = (fig.ax(x=s, left=.45, right=.3, bottom=.6, top=.8) for s in ((0, .32), (.32, 1)))
    t5 = t5.set_index("sex").loc[["Ж", "М"]]
    v1, n1 = t5["series_share"].to_numpy() * 100, (t5["film"] + t5["series"]).to_numpy()
    e1 = 196 * np.sqrt(v1 / 100 * (1 - v1 / 100) / n1)
    v2, e2 = t6["series_share"].to_numpy() * 100, (t6["ci_high"] - t6["series_share"]).to_numpy() * 100
    for ax, v, e, color, names, label in (
            (ax1, v1, e1, [c[PINK], c[VIOLET]], ["женщины", "мужчины"], "по полу"),
            (ax2, v2, e2, c[SKY], [INCOME_RU[i] for i in t6["income"]], "по доходу, тыс. ₽")):
        x = np.arange(len(v))
        fig.bars(ax, x, v, color, width=.62)
        ax.errorbar(x, v, yerr=e, fmt="none", ecolor=ink, capsize=7, capthick=2.2, lw=2.2, zorder=6)
        for xi, vi, ei in zip(x, v, e):
            fig.value(ax, xi, vi + ei, f"{vi:.0f}%", size=18)
        fig.baseline(ax)
        ax.set_xticks(x, names, fontsize=14)
        ax.set(yticks=[], xlim=(-.55, len(x) - .4), ylim=(0, 42))
        fig.label(ax, label)
    fig.save(out / "06-content-mix.png")


def fig_effects(tests: pd.DataFrame, extra: dict, out: Path) -> None:
    fig = Poster("Значимо не значит важно", "Размер эффекта по каждому вопросу", "kion", (12.6, 7.6),
                 note="Четыре из пяти связей статистически значимы, и ни одна не дотягивает даже до «малого» эффекта.\n"
                      "Тип контента (фильм или сериал) объясняет длительность сильнее любой демографии.")
    c, ink = fig.p["c"], fig.p["ink"]
    ax = fig.ax(left=3.4, right=.5, top=.7, bottom=.3)
    short = {2: "доход и длительность", 3: "пол и длительность", 4: "рейтинг и длительность",
             5: "пол и тип контента", 6: "доход и тип контента"}
    rows = [(short[r.task], abs(r.effect), r.effect_name, r.p_value) for r in tests.itertuples()]
    rows.append(("фильм или сериал", abs(extra["rank_biserial"]), "rank-biserial r", extra["p_value"]))
    rows = rows[::-1]
    y = np.arange(len(rows))
    fig.bars(ax, y, [r[1] for r in rows], [c[PINK]] + [c[VIOLET]] * (len(rows) - 1), horizontal=True, width=.58)
    ax.axvline(.1, color=ink, ls=(0, (2, 2)), lw=2.2, zorder=1)
    ax.text(.1, len(rows) - .4, "порог «малого» эффекта 0,1", fontsize=12.5, color=fig.p["muted"], ha="center")
    box = {"facecolor": fig.p["paper"], "edgecolor": "none", "pad": 2}
    for yi, (_, v, effect_name, p) in zip(y, rows):
        fig.value(ax, v, yi, f"{v:.3f}".replace(".", ","), ha="left", va="center", dx=.17, dy=.1, size=16, bbox=box)
        fig.value(ax, v, yi, f"{effect_name}, {_p_text(p)}", ha="left", va="center", dx=.17, dy=-.14, size=11,
                  bbox=box, color=fig.p["muted"])
    ax.set_yticks(y, [r[0] for r in rows], fontsize=15)
    ax.set(xticks=[], xlim=(0, .33), ylim=(-.6, len(rows) - .45))
    fig.save(out / "07-effect-sizes.png")


def build(results: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    s = json.loads((results / "summary.json").read_text())
    tests = pd.read_csv(results / "tests_summary.csv")
    tdict = tests.set_index("task").to_dict("index")
    fig_duration(s, out)
    fig_audience(s, out)
    fig_income_duration(pd.read_csv(results / "task2_income_duration.csv"), tdict[2], out)
    fig_sex_duration(pd.read_csv(results / "task3_sex_duration.csv"), out)
    fig_rating_duration(pd.read_csv(results / "task4_rating_duration.csv"), tdict[4], out)
    fig_content_mix(pd.read_csv(results / "task5_sex_content.csv"), pd.read_csv(results / "task6_income_content.csv"),
                    tests, out)
    fig_effects(tests, pd.read_csv(results / "extra_content_type_duration.csv").iloc[0].to_dict(), out)
