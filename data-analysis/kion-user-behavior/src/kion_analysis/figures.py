"""Графики в тёмной гамме с фиолетово-розовым градиентом (по мотивам айдентики KION)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch

BG, PANEL = "#0b0911", "#15121f"
INK, MUTED, GRID = "#f5f3ff", "#a19bb5", (1, 1, 1, 0.07)
VIOLET, MAGENTA, CORAL, SKY = "#7b3cff", "#ff2e93", "#ff7a45", "#8fd3ff"
GRAD = LinearSegmentedColormap.from_list("kion", [VIOLET, "#c13cff", MAGENTA, CORAL])
INCOME_RU = {"income_0_20": "до 20", "income_20_40": "20-40", "income_40_60": "40-60", "income_60_90": "60-90",
             "income_90_150": "90-150", "income_150_inf": "150+"}
AGE_RU = {"age_18_24": "18-24", "age_25_34": "25-34", "age_35_44": "35-44", "age_45_54": "45-54",
          "age_55_64": "55-64", "age_65_inf": "65+"}


def _style() -> None:
    for f in fm.findSystemFonts():
        if "/inter/" in f.lower():
            fm.fontManager.addfont(f)
    plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "text.color": INK, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": "none",
                         "axes.facecolor": "none", "figure.facecolor": BG, "font.size": 12})


def _figure(title: str, subtitle: str, size=(12, 6.8)):
    fig = plt.figure(figsize=size, dpi=150)
    bg = fig.add_axes([0, 0, 1, 1], zorder=-2)
    bg.axis("off")
    yy, xx = np.mgrid[0:1:200j, 0:1:300j]
    glow = np.zeros((200, 300, 4))
    for cx, cy, col, a in ((0.95, 0.95, VIOLET, 0.35), (0.05, 0.05, MAGENTA, 0.18)):
        d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * 0.7) ** 2)
        w = np.clip(1 - d / 0.75, 0, 1) ** 2 * a
        rgb = np.array(matplotlib.colors.to_rgb(col))
        glow[..., :3] = glow[..., :3] * (1 - w[..., None]) + rgb * w[..., None]
        glow[..., 3] = np.maximum(glow[..., 3], w)
    bg.add_patch(FancyBboxPatch((0.012, 0.02), 0.976, 0.96, boxstyle="round,pad=0,rounding_size=0.02",
                                fc=PANEL, ec=(1, 1, 1, 0.07), lw=1.2, transform=bg.transAxes))
    bg.imshow(glow, extent=[0.012, 0.988, 0.02, 0.98], origin="lower", aspect="auto", zorder=1)
    bg.set_xlim(0, 1)
    bg.set_ylim(0, 1)
    strip = np.linspace(0, 1, 100)[None, :]
    bg.imshow(strip, extent=[0.045, 0.095, 0.902, 0.909], cmap=GRAD, aspect="auto", zorder=2)
    fig.text(0.045, 0.855, title, fontsize=21, fontweight="bold")
    fig.text(0.045, 0.815, subtitle, fontsize=12.5, color=MUTED)
    return fig


def _note(fig, text: str) -> None:
    fig.text(0.045, 0.04, text, fontsize=10, color=(1, 1, 1, 0.48), va="bottom", linespacing=1.5)


def _grad_barh(ax, y, width, h=0.62, cmap=GRAD, lo=0.0, hi=1.0):
    """Горизонтальный столбик с градиентной заливкой."""
    for yi, wi in zip(np.atleast_1d(y), np.atleast_1d(width)):
        if wi <= 0:
            continue
        ax.imshow(np.linspace(lo, hi, 64)[None, :], extent=[0, wi, yi - h / 2, yi + h / 2], cmap=cmap,
                  aspect="auto", zorder=3, vmin=0, vmax=1)


def _grad_bar(ax, x, height, w=0.6, cmap=GRAD, lo=0.0, hi=1.0):
    for xi, hi_ in zip(np.atleast_1d(x), np.atleast_1d(height)):
        if hi_ <= 0:
            continue
        ax.imshow(np.linspace(lo, hi, 64)[:, None], extent=[xi - w / 2, xi + w / 2, 0, hi_], cmap=cmap,
                  aspect="auto", zorder=3, vmin=0, vmax=1, origin="lower")


def _fmt_dur(sec: float) -> str:
    if sec < 60:
        return f"{sec:.0f} с"
    if sec < 3600:
        return f"{sec / 60:.0f} мин"
    return f"{sec / 3600:.1f} ч".replace(".", ",")


def fig_duration(s: dict, out: Path) -> None:
    d = s["describe"]["total_dur"]
    h = s["duration_hist"]
    counts, edges = np.array(h["counts"]), np.array(h["edges"])
    fig = _figure("Длительность просмотра: длинный хвост",
                  "Распределение суммарной длительности просмотра, логарифмическая шкала")
    ax = fig.add_axes([0.07, 0.17, 0.88, 0.56])
    centers = (edges[:-1] + edges[1:]) / 2
    width = edges[1] - edges[0]
    for c, v in zip(centers, counts):
        ax.bar(c, v, width * 0.9, color=GRAD((c - edges[0]) / (edges[-1] - edges[0])), zorder=3)
    ymax = counts.max() * 1.25
    for val, lab, col, dy in ((d["median"], "медиана", INK, 0.98), (d["mean"], "среднее", CORAL, 0.86)):
        x = np.log10(val)
        ax.axvline(x, color=col, lw=1.4, ls=(0, (4, 4)), zorder=4)
        ax.text(x + 0.05, ymax * dy, f"{lab} {_fmt_dur(val)}", color=col, fontsize=12, va="top", fontweight="bold")
    ticks = [1, 10, 60, 600, 3600, 36000, 360000]
    ax.set_xticks(np.log10(ticks), ["1 с", "10 с", "1 мин", "10 мин", "1 ч", "10 ч", "100 ч"])
    ax.set_yticks([])
    ax.set_ylim(0, ymax)
    ax.set_xlim(edges[0], edges[-1])
    _note(fig, f"{d['share_under_60s'] * 100:.0f}% просмотров короче минуты, самое частое значение {d['mode']} секунд. "
               f"Среднее в {str(round(d['mean'] / d['median'], 1)).replace('.', ',')} раза больше медианы:\n"
               "его тянут вверх редкие марафоны сериалов, поэтому дальше сравниваются медианы и ранги.")
    fig.savefig(out / "01-duration.png", facecolor=BG)
    plt.close(fig)


def fig_audience(s: dict, out: Path) -> None:
    demo = s["describe"]["demographics"]
    fig = _figure("Кто смотрит", "Доли пользователей по возрасту, доходу (тыс. ₽ в месяц) и полу")
    specs = [("age", AGE_RU, [0.07, 0.17, 0.36, 0.53], "возраст"),
             ("income", INCOME_RU, [0.48, 0.17, 0.3, 0.53], "доход"),
             ("sex", {"Ж": "жен.", "М": "муж."}, [0.83, 0.17, 0.13, 0.53], "пол")]
    for col, names, rect, label in specs:
        ax = fig.add_axes(rect)
        share = pd.Series(demo[col]["share"]) * 100
        x = np.arange(len(share))
        _grad_bar(ax, x, share.values, w=0.66)
        for xi, v in zip(x, share.values):
            ax.text(xi, v + 1.5, f"{v:.0f}%", ha="center", fontsize=11.5, fontweight="bold")
        ax.set_xticks(x, [names[k] for k in share.index], fontsize=11)
        ax.set_yticks([])
        ax.set_xlim(-0.6, len(x) - 0.4)
        ax.set_ylim(0, 66)
        fig.text(rect[0], 0.74, label, fontsize=12.5, color=MUTED)
    miss = demo["age"]["missing_share"] * 100
    _note(fig, f"Ядро аудитории 25-44 года с доходом 20-60 тысяч. У {miss:.0f}% взаимодействий демография не указана, "
               "в тестах они не участвуют.")
    fig.savefig(out / "02-audience.png", facecolor=BG)
    plt.close(fig)


def fig_income_duration(t2: pd.DataFrame, test: dict, out: Path) -> None:
    fig = _figure("Доход почти не влияет на длительность просмотра",
                  "Медианная длительность просмотра по группам дохода, тыс. ₽ в месяц")
    ax = fig.add_axes([0.16, 0.17, 0.74, 0.56])
    t = t2.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(t))
    med = t["median"].to_numpy() / 60
    _grad_barh(ax, y, med, lo=0.1, hi=0.85)
    for yi, v, n in zip(y, med, t["n"]):
        ax.text(v + 0.8, yi, f"{v:.0f} мин   n = {n}", va="center", fontsize=11.5)
    ax.set_yticks(y, [INCOME_RU[i] for i in t["income"]], fontsize=13)
    ax.set_xticks([])
    ax.set_xlim(0, med.max() * 1.35)
    ax.set_ylim(-0.6, len(t) - 0.4)
    _note(fig, f"Краскел-Уоллис: p = {test['p_value']:.2f}, ε² = {test['effect']:.4f}. Различий нет. "
               "Группа 90-150 выглядит выше, но в ней всего 247 просмотров.\n"
               "Группа 150+ исключена: в ней 14 наблюдений.")
    fig.savefig(out / "03-income-duration.png", facecolor=BG)
    plt.close(fig)


def fig_sex_duration(t3: pd.DataFrame, out: Path) -> None:
    fig = _figure("Разница между мужчинами и женщинами живёт в сериалах",
                  "Медианная длительность просмотра, минуты")
    ax = fig.add_axes([0.08, 0.27, 0.86, 0.46])
    labels = {"все": "весь контент", "film": "фильмы", "series": "сериалы"}
    x = np.arange(len(t3))
    w = 0.34
    for k, (col, lo, hi, name) in enumerate((("median_women", 0.55, 0.9, "женщины"), ("median_men", 0.0, 0.3, "мужчины"))):
        vals = t3[col].to_numpy() / 60
        xs = x + (k - 0.5) * (w + 0.04)
        _grad_bar(ax, xs, vals, w=w, lo=lo, hi=hi)
        for xi, v in zip(xs, vals):
            ax.text(xi, v + 1.5, f"{v:.0f}", ha="center", fontsize=12.5, fontweight="bold")
    for xi, (_, r) in zip(x, t3.iterrows()):
        p = r["p_value"]
        lab = "p < 0,001" if p < 0.001 else f"p = {p:.3f}".replace(".", ",")
        ax.annotate(f"{labels[r['content_type']]}\n{lab}, r = {r['rank_biserial']:.2f}".replace(".", ","),
                    (xi, 0), xytext=(0, -10), textcoords="offset points", ha="center", va="top", fontsize=12,
                    color=INK)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlim(-0.6, len(x) - 0.4)
    ax.set_ylim(0, t3[["median_women", "median_men"]].max().max() / 60 * 1.2)
    for i, (lo, hi, name) in enumerate(((0.55, 0.9, "женщины"), (0.0, 0.3, "мужчины"))):
        ax2 = fig.add_axes([0.66 + i * 0.13, 0.765, 0.02, 0.022])
        ax2.imshow(np.linspace(lo, hi, 16)[None, :], cmap=GRAD, aspect="auto", vmin=0, vmax=1)
        ax2.axis("off")
        fig.text(0.685 + i * 0.13, 0.776, name, fontsize=12, va="center")
    _note(fig, "В целом разница значима, но эффект пренебрежимо мал (r = 0,04). Внутри фильмов её нет совсем.\n"
               "Женщины чаще смотрят сериалы, а сериалы смотрят дольше: часть общей разницы объясняется типом контента.")
    fig.savefig(out / "04-sex-duration.png", facecolor=BG)
    plt.close(fig)


def fig_rating_duration(t4: pd.DataFrame, test: dict, out: Path) -> None:
    fig = _figure("Рейтинг Кинопоиска и длительность: связь почти нулевая",
                  "Медианная длительность просмотра по интервалам рейтинга")
    ax = fig.add_axes([0.08, 0.2, 0.86, 0.53])
    x = np.arange(len(t4))
    vals = t4["median"].to_numpy() / 60
    _grad_bar(ax, x, vals, w=0.62)
    for xi, v, n in zip(x, vals, t4["n"]):
        ax.text(xi, v + 2, f"{v:.0f} мин", ha="center", fontsize=12, fontweight="bold")
        ax.text(xi, -6, f"n = {n}", ha="center", fontsize=10.5, color=MUTED)
    labels = [s.strip("(]").replace(", ", "-").replace("0.0-", "до ").replace("8.0-10.0", "больше 8")
              .replace(".", ",") for s in t4["rating_kp"]]
    ax.set_xticks(x, labels, fontsize=12.5)
    ax.tick_params(axis="x", pad=22)
    ax.set_yticks([])
    ax.set_ylim(0, vals.max() * 1.2)
    _note(fig, f"Спирмен ρ = {test['effect']:.3f}: значимо из-за большой выборки, но рейтинг объясняет меньше 1% "
               "разброса рангов длительности.\nКонтент без рейтинга (0 в исходных данных) исключён: это пропуск, а не оценка.")
    fig.savefig(out / "05-rating-duration.png", facecolor=BG)
    plt.close(fig)


def fig_content_mix(t5: pd.DataFrame, t6: pd.DataFrame, tests: pd.DataFrame, out: Path) -> None:
    fig = _figure("Доля сериалов в просмотрах", "Слева по полу, справа по доходу (тыс. ₽), с 95% доверительными интервалами")
    ax1 = fig.add_axes([0.07, 0.17, 0.25, 0.56])
    ax2 = fig.add_axes([0.42, 0.17, 0.53, 0.56])
    t5 = t5.set_index("sex").loc[["Ж", "М"]]
    v1 = t5["series_share"].to_numpy() * 100
    n1 = (t5["film"] + t5["series"]).to_numpy()
    _grad_bar(ax1, [0, 1], v1, w=0.6, lo=0.4, hi=0.95)
    for xi, v, n in zip([0, 1], v1, n1):
        se = 196 * np.sqrt(v / 100 * (1 - v / 100) / n)
        ax1.errorbar(xi, v, yerr=se, color=INK, capsize=5, lw=1.4, zorder=5)
        ax1.text(xi, v + 3.2, f"{v:.0f}%", ha="center", fontsize=13, fontweight="bold")
    ax1.set_xticks([0, 1], ["женщины", "мужчины"], fontsize=12.5)
    v2 = t6["series_share"].to_numpy() * 100
    x = np.arange(len(t6))
    _grad_bar(ax2, x, v2, w=0.6, lo=0.1, hi=0.8)
    err = (t6["ci_high"] - t6["series_share"]).to_numpy() * 100
    ax2.errorbar(x, v2, yerr=err, fmt="none", ecolor=INK, capsize=5, lw=1.4, zorder=5)
    for xi, v, e in zip(x, v2, err):
        ax2.text(xi, v + e + 1.2, f"{v:.0f}%", ha="center", fontsize=12.5, fontweight="bold")
    ax2.set_xticks(x, [INCOME_RU[i] for i in t6["income"]], fontsize=12.5)
    for ax in (ax1, ax2):
        ax.set_yticks([])
        ax.set_ylim(0, 45)
        ax.set_xlim(-0.6, ax.get_xlim()[1])
    t = tests.set_index("task")
    _note(fig, f"Пол: χ² = {t.loc[5, 'statistic']:.0f}, V = {t.loc[5, 'effect']:.2f}. "
               f"Доход: χ² = {t.loc[6, 'statistic']:.0f}, V = {t.loc[6, 'effect']:.2f}. Обе связи значимы, но слабые.\n"
               "Различие по доходу держится в основном на маленькой группе «до 20» (288 просмотров).")
    fig.savefig(out / "06-content-mix.png", facecolor=BG)
    plt.close(fig)


def fig_effects(tests: pd.DataFrame, extra: dict, out: Path) -> None:
    fig = _figure("Значимо не значит важно",
                  "Размер эффекта по каждому вопросу. Пунктир: граница «малого» эффекта (0,1)", (12, 7))
    ax = fig.add_axes([0.33, 0.17, 0.6, 0.57])
    short = {2: "доход и длительность", 3: "пол и длительность", 4: "рейтинг и длительность",
             5: "пол и тип контента", 6: "доход и тип контента"}
    rows = [(f"№{r.task}. {short[r.task]}", abs(r.effect), r.effect_name, r.p_value) for r in tests.itertuples()]
    rows.append(("Для сравнения: фильм или сериал", abs(extra["rank_biserial"]), "rank-biserial r",
                 extra["p_value"]))
    rows = rows[::-1]
    y = np.arange(len(rows))
    vals = np.array([r[1] for r in rows])
    for yi, (name, v, en, p) in zip(y, rows):
        ref = name.startswith("Для")
        _grad_barh(ax, [yi], [v], h=0.55, lo=0.55 if ref else 0.05, hi=1.0 if ref else 0.45)
        sig = "p < 0,001" if p < 0.001 else f"p = {p:.2f}".replace(".", ",")
        ax.text(v + 0.004, yi, f"{v:.3f}  {en}, {sig}".replace("0.", "0,"), va="center", fontsize=11.5,
                color=CORAL if ref else INK)
    ax.axvline(0.1, color=(1, 1, 1, .45), ls=(0, (3, 4)), lw=1.2)
    ax.set_yticks(y, [r[0] for r in rows], fontsize=13)
    ax.set_xticks([])
    ax.set_xlim(0, 0.36)
    _note(fig, "Четыре из пяти связей статистически значимы, и ни одна не дотягивает даже до «малого» эффекта.\n"
               "Тип контента (фильм или сериал) объясняет длительность сильнее любой демографии.")
    fig.savefig(out / "07-effect-sizes.png", facecolor=BG)
    plt.close(fig)


def build(results: Path, out: Path) -> None:
    _style()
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
