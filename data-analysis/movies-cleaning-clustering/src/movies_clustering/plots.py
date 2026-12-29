"""Графики проекта в общем стиле портфолио: киноплёнка на экране драйв-ина."""
import sys
from pathlib import Path

import numpy as np
from matplotlib.ticker import MultipleLocator
from sklearn.decomposition import PCA

for _parent in Path(__file__).resolve().parents:
    if (_parent / "tools" / "poster" / "poster.py").exists():
        sys.path.insert(0, str(_parent / "tools" / "poster"))
        break
from poster import Poster  # noqa: E402

FEATURE_RU = {"Movie.Rating": "рейтинг", "Votes": "голоса", "MetaScore": "MetaScore", "Gross": "сборы",
              "Run.Time.in.minutes": "длительность"}


def _ru(text: str) -> str:
    return text.replace(".", ",")


def pca_grid(X, label_sets: dict, out):
    """Одна панель на алгоритм, номера кластеров выровнены по первому алгоритму."""
    Z = PCA(n_components=2, random_state=0).fit_transform(X)
    k = int(max(lab.max() for lab in label_sets.values())) + 1
    fig = Poster("Один датасет, пять взглядов", f"Фильмы в проекции на две главные компоненты, k = {k}", "movies",
                 (14, 10), note="Цвета подобраны так, чтобы похожие кластеры разных алгоритмов совпадали по цвету.")
    c, ink = fig.p["c"], fig.p["ink"]
    reference = next(iter(label_sets.values()))
    order = np.random.default_rng(0).permutation(len(Z))
    for i, (name, lab) in enumerate(label_sets.items()):
        row, col = divmod(i, 3)
        ax = fig.ax(x=(col / 3, (col + 1) / 3), y=(.5 - row * .5, 1 - row * .5), left=.3, right=.3, top=.65, bottom=.2)
        color = _match(lab, reference, k)
        ax.scatter(Z[order, 0], Z[order, 1], s=7, c=[c[color[v]] for v in lab[order]], lw=0, alpha=.75, rasterized=True)
        ax.set(xticks=[], yticks=[], xlim=(Z[:, 0].min(), Z[:, 0].max()), ylim=(Z[:, 1].min(), Z[:, 1].max()))
        ax.patch.set(facecolor="#ffffff", alpha=.55)
        for spine in ax.spines.values():
            spine.set(visible=True, color=ink, linewidth=2.4)
        ax.text(0, 1, name, transform=ax.transAxes, fontsize=16, va="bottom", color=ink, position=(0, 1.03))
    ax = fig.ax(x=(2 / 3, 1), y=(0, .5), left=.3, right=.3, top=.65, bottom=.2)
    ax.axis("off")
    for j in range(k):
        y = .82 - j * .19
        ax.scatter([.12], [y], s=520, color=c[j], edgecolor=ink, lw=2.4)
        ax.text(.24, y, f"кластер {j}", va="center", fontsize=17, color=ink)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    fig.save(out)


def _match(lab, reference, k):
    """Жадное соответствие номеров кластеров по числу общих объектов."""
    table = np.array([[np.sum((lab == a) & (reference == b)) for b in range(k)] for a in range(k)], dtype=float)
    result = {}
    for _ in range(k):
        a, b = np.unravel_index(np.argmax(table), table.shape)
        result[a] = int(b)
        table[a, :], table[:, b] = -1, -1
    return result


def k_selection(df, out):
    best = df.loc[df["silhouette"].idxmax()]
    k = int(best["k"])
    fig = Poster("Сколько кластеров на самом деле", "Инерция убывает плавно, а силуэт показывает пик", "movies", (13, 6.6),
                 burst=f"k = {k}")
    c, ink = fig.p["c"], fig.p["ink"]
    a = fig.ax(x=(0, .5), left=1.05, right=.3, top=.85, bottom=.75, grid="y")
    b = fig.ax(x=(.5, 1), left=.95, right=.5, top=.85, bottom=.75, grid="y")
    for ax, col, color, title in ((a, "inertia", c[1], "инерция, метод локтя"), (b, "silhouette", c[0], "средний силуэт")):
        ax.fill_between(df["k"], df[col], df[col].min() - np.ptp(df[col]) * .12, color=color, alpha=.18, lw=0)
        fig.line(ax, df["k"], df[col], color, lw=4, marker=True, outline=False)
        ax.set_xticks(df["k"])
        ax.set_xlabel("число кластеров k")
        ax.set_ylim(df[col].min() - np.ptp(df[col]) * .12, df[col].max() + np.ptp(df[col]) * .12)
        fig.label(ax, title)
    a.yaxis.set_major_locator(MultipleLocator(5000))
    b.yaxis.set_major_locator(MultipleLocator(.01))
    a.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:.0f} тыс.")
    b.yaxis.set_major_formatter(lambda v, _: _ru(f"{v:.2f}"))
    b.scatter([k], [best["silhouette"]], s=330, color=c[3], edgecolor=ink, lw=2.6, zorder=8)
    fig.save(out)


def _fmt(col: str, v: float) -> str:
    if col == "Gross":
        return _ru(f"{v / 1e6:.1f}") + " млн $"
    if col == "Votes":
        return _ru(f"{v / 1e3:.1f}") + " тыс."
    if col == "Run.Time.in.minutes":
        return f"{v:.0f} мин"
    return _ru(f"{v:.1f}")


def profile_heatmap(profile, out):
    z = (profile - profile.mean()) / profile.std(ddof=0)
    fig = Poster("Характеры кластеров", "В плитках средние значения, цвет показывает отличие от других кластеров", "movies",
                 (13, 6.8), note="Бирюзовое ниже остальных, оранжевое выше.")
    c = fig.p["c"]
    texts = [[_fmt(col, profile.values[i, j]) for j, col in enumerate(profile.columns)] for i in range(len(profile))]
    ax = fig.ax(left=1.55, right=.3, top=.6, bottom=.25)
    fig.tiles(ax, z.values, texts, fig.cmap(c[1], "#a9dbe0", "#fffaf0", "#ffc68f", c[0]), -1.75, 1.75,
              [FEATURE_RU.get(col, col) for col in profile.columns], [f"кластер {i}" for i in profile.index], size=17)
    ax.tick_params(labelsize=14.5)
    fig.save(out)
