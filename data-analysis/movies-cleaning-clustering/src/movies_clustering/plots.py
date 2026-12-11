import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from sklearn.decomposition import PCA

PALETTE = ["#6366F1", "#F59E0B", "#10B981", "#EC4899", "#06B6D4", "#EF4444"]
INK, MUTED, GRID, BG = "#1e1b4b", "#6b7280", "#e5e7eb", "#ffffff"
FEATURE_RU = {"Movie.Rating": "Рейтинг", "Votes": "Голоса", "MetaScore": "MetaScore", "Gross": "Сборы",
              "Run.Time.in.minutes": "Длительность"}


def _style() -> None:
    plt.rcParams.update({
        "font.family": ["Onest", "DejaVu Sans"], "font.size": 11, "axes.titlesize": 12.5,
        "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.titlepad": 10,
        "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "axes.labelsize": 10.5, "axes.grid": True,
        "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": MUTED, "ytick.color": MUTED,
        "xtick.major.size": 0, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": BG, "axes.facecolor": BG, "text.color": INK, "legend.frameon": False,
    })


def _suptitle(fig, title: str, subtitle: str) -> None:
    h = fig.get_figheight()
    fig.text(0.012, 1 - 0.16 / h, title, fontsize=16, fontweight="bold", color=INK, va="top")
    fig.text(0.012, 1 - 0.48 / h, subtitle, fontsize=11, color=MUTED, va="top")


def pca_grid(X, label_sets: dict, out):
    _style()
    Z = PCA(n_components=2, random_state=0).fit_transform(X)
    n = len(label_sets)
    cols = 3
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 4.3 * rows + 0.9), squeeze=False, sharex=True,
                             sharey=True)
    for ax, (name, lab) in zip(axes.ravel(), label_sets.items()):
        for c in np.unique(lab):
            m = lab == c
            ax.scatter(Z[m, 0], Z[m, 1], s=5, alpha=0.55, color=PALETTE[c % len(PALETTE)], linewidths=0,
                       rasterized=True)
        ax.set_title(name)
        ax.set_xlabel("PC1")
        ax.set_ylabel("PC2")
    legend_ax = axes.ravel()[n] if n < rows * cols else None
    for ax in axes.ravel()[n:]:
        ax.axis("off")
    if legend_ax is not None:
        k = int(max(lab.max() for lab in label_sets.values())) + 1
        for c in range(k):
            legend_ax.scatter([], [], s=60, color=PALETTE[c % len(PALETTE)], label=f"кластер {c}")
        legend_ax.legend(loc="center", fontsize=11.5, labelcolor=INK, handletextpad=0.4)
    _suptitle(fig, "Кластеры в проекции на две главные компоненты",
              "Пять алгоритмов, k = 4; цвета внутри одной панели, номера между панелями не сопоставлены")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.85 / fig.get_figheight()))
    fig.savefig(out, dpi=150)
    plt.close(fig)


def k_selection(df, out):
    _style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    best = df.loc[df["silhouette"].idxmax()]
    for ax, col, color, title in ((a, "inertia", PALETTE[0], "Метод локтя: инерция"),
                                  (b, "silhouette", PALETTE[1], "Средний силуэт")):
        ax.plot(df["k"], df[col], color=color, lw=2.4, marker="o", ms=7, mfc="white", mew=2)
        ax.fill_between(df["k"], df[col], df[col].min() - (df[col].max() - df[col].min()) * 0.08, color=color,
                        alpha=0.07)
        ax.set_title(title)
        ax.set_xlabel("число кластеров k")
        ax.set_xticks(df["k"])
        ax.margins(y=0.08)
    a.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5000))
    a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:g} тыс."))
    b.scatter([best["k"]], [best["silhouette"]], s=180, color=PALETTE[1], zorder=5, edgecolor="white", lw=2)
    b.annotate(f"максимум при k = {int(best['k'])}", (best["k"], best["silhouette"]), xytext=(14, -4),
               textcoords="offset points", fontsize=10.5, color=INK, fontweight="semibold", va="top")
    _suptitle(fig, "Выбор числа кластеров (K-Means)", "Инерция убывает плавно, силуэт показывает пик")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.85 / fig.get_figheight()))
    fig.savefig(out, dpi=150)
    plt.close(fig)


def _fmt(col: str, v: float) -> str:
    if col == "Gross":
        return f"{v / 1e6:.1f} млн $"
    if col == "Votes":
        return f"{v / 1e3:.1f} тыс."
    if col == "Run.Time.in.minutes":
        return f"{v:.0f} мин"
    return f"{v:.1f}"


def profile_heatmap(profile, out):
    _style()
    z = (profile - profile.mean()) / profile.std(ddof=0)
    cmap = LinearSegmentedColormap.from_list("ind", ["#0e7490", "#e0f2fe", "#ffffff", "#ede9fe", "#4338ca"])
    fig, ax = plt.subplots(figsize=(10, 3.9))
    im = ax.imshow(z.values, cmap=cmap, vmin=-1.8, vmax=1.8, aspect="auto")
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    for i in range(z.shape[0]):
        for j, col in enumerate(profile.columns):
            v = z.values[i, j]
            ax.text(j, i, _fmt(col, profile.values[i, j]), ha="center", va="center", fontsize=11,
                    fontweight="semibold", color="white" if abs(v) > 1.35 else INK)
    ax.set_xticks(range(len(profile.columns)), [FEATURE_RU.get(c, c) for c in profile.columns], color=INK)
    ax.set_yticks(range(len(profile.index)), [f"кластер {c}" for c in profile.index], color=INK)
    ax.xaxis.tick_top()
    ax.set_xticks(np.arange(-0.5, z.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, z.shape[0]), minor=True)
    ax.grid(which="minor", color="white", linewidth=3)
    ax.tick_params(which="minor", length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.outline.set_visible(False)
    cb.set_label("z-оценка среднего по кластеру", color=MUTED)
    _suptitle(fig, "Профили кластеров", "В ячейках средние в исходных единицах, цвет показывает отклонение от остальных")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.85 / fig.get_figheight()))
    fig.savefig(out, dpi=150)
    plt.close(fig)
