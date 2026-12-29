"""Все графики README в стиле портфолио: доска улик на тёмном экране.

Вход из папки data/: characters.csv, games.csv, interactions.csv (Kaggle) и centrality_final.csv,
centrality_per_snapshot.csv, snapshot_metrics.csv (создаёт скрипт 02). Запуск из корня проекта:

    python analysis/03_figures.py
"""
import sys
from itertools import combinations
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

for _parent in Path(__file__).resolve().parents:
    if (_parent / "tools" / "poster" / "poster.py").exists():
        sys.path.insert(0, str(_parent / "tools" / "poster"))
        break
from poster import Poster  # noqa: E402

DATA, OUT = Path("data"), Path("assets/figures")
SHORT = {"Resident Evil 0": "RE0", "+Resident Evil": "RE1", "+Resident Evil 3: Nemesis": "RE3",
         "+Resident Evil 2": "RE2", "+Resident Evil: Code – Veronica": "CV", "+Resident Evil 4": "RE4",
         "+Resident Evil 5": "RE5", "+Resident Evil 6": "RE6", "+Resident Evil 7: Biohazard": "RE7",
         "+Resident Evil Village": "RE8", "+Resident Evil Village – Shadow of Rose": "Rose",
         "+Resident Evil Requiem": "RE9"}
ERAS = [(0, 3, "classic"), (4, 7, "action"), (8, 11, "modern")]
STARS = {"Chris Redfield": 0, "Leon Scott Kennedy": 1, "Claire Redfield": 2, "Rebecca Chambers": 3, "Ada Wong": 4}
CHRONO = "Снимки кумулятивные, порядок игр по внутренней хронологии. CV это Code: Veronica, Rose это DLC Shadow of Rose."


def ru(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def eras(fig, ax, labels=True) -> None:
    for i, (a, b, name) in enumerate(ERAS):
        if i == 1:
            ax.axvspan(a - .5, b + .5, color="#2a1111", zorder=0, lw=0)
        if labels:
            ax.text((a + b) / 2, 1.02, name, transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=13,
                    color=fig.p["muted"])


def load():
    chars = pd.read_csv(DATA / "characters.csv").set_index("id")["name"]
    snap = pd.read_csv(DATA / "centrality_per_snapshot.csv")
    snap["name"] = snap["name"].astype(int).map(chars)
    snap["short"] = snap["snapshot"].map(SHORT)
    final = pd.read_csv(DATA / "centrality_final.csv")
    top10 = snap.groupby("name")["degree"].mean().nlargest(10).index
    return chars, snap, final, list(SHORT.values()), top10


def build_network(chars) -> nx.Graph:
    """Ребро: персонажи были в одной сцене, вес равен числу общих сцен. Revelations исключены, как в скрипте 01."""
    games = pd.read_csv(DATA / "games.csv")
    keep = games.loc[~games["title"].str.contains("Revelations", case=False), "id"]
    inter = pd.read_csv(DATA / "interactions.csv")
    inter = inter[inter["game_id"].isin(keep)].drop_duplicates()
    graph = nx.Graph()
    for _, ids in inter.groupby(["game_id", "scene_id"])["character_id"]:
        for a, b in combinations(sorted(set(ids)), 2):
            a, b = chars[a], chars[b]
            graph.add_edge(a, b, weight=graph.get_edge_data(a, b, {"weight": 0})["weight"] + 1)
    return graph


def network(chars) -> None:
    g = build_network(chars)
    print(f"network: {g.number_of_nodes()} nodes, {g.number_of_edges()} edges")
    fig = Poster("Доска улик: вся вселенная", f"{g.number_of_nodes()} персонаж и {g.number_of_edges()} связей после "
                 "Resident Evil Requiem", "re", (14, 10.4),
                 note="Нить: персонажи были в одной сцене, толщина по числу сцен. Размер: число связей. "
                      "Цвет: сообщество Louvain.")
    c = fig.p["c"]
    ax = fig.ax(left=.5, right=.5, top=.35, bottom=.35)
    groups = sorted(nx.community.louvain_communities(g, weight="weight", seed=4), key=len, reverse=True)
    color = {n: c[i % len(c)] for i, group in enumerate(groups) for n in group}
    dist = dict(nx.all_pairs_shortest_path_length(g))
    for a in dist:
        for b in dist[a]:
            dist[a][b] = dist[a][b] + (.55 if color[a] != color[b] else 0) if a != b else 0
    pos = nx.kamada_kawai_layout(g, dist=dist)
    xy = np.array([pos[n] for n in g])
    xy = (xy - xy.min(0)) / np.ptp(xy, axis=0)
    size = ax.get_window_extent().size / fig.fig.dpi
    pts, degree = xy * size, np.array([g.degree(n) for n in g])
    radius = .1 + .27 * np.sqrt(degree / degree.max())
    for _ in range(300):  # раздвигаем перекрывающиеся узлы
        d = pts[:, None] - pts[None]
        r = np.hypot(d[..., 0], d[..., 1]) + np.eye(len(pts)) * 9
        push = np.clip(radius[:, None] + radius[None] + .34 - r, 0, None)
        pts += (d / r[..., None] * push[..., None]).sum(1) * .3
        pts = np.clip(pts, [.35, .15], size - [.35, .3])
    pos = dict(zip(g, pts))
    for a, b, data in g.edges(data=True):
        (x0, y0), (x1, y1) = pos[a], pos[b]
        ax.plot([x0, x1], [y0, y1], color="#ff3b3b", lw=.8 + .55 * np.sqrt(data["weight"]),
                alpha=min(.28 + .07 * data["weight"], .85), zorder=1)
    ax.set(xlim=(0, size[0]), ylim=(0, size[1]), xticks=[], yticks=[])
    labels = []
    for n, r in zip(g, radius):
        x, y = pos[n]
        ax.scatter(x, y, s=(r * 144) ** 2 * .78 / 2.0, color=color[n], edgecolor="#050202", lw=2.2, zorder=3)
        labels.append((g.degree(n), n, x, y, r))
    placed = []
    for deg, n, x, y, r in sorted(labels, reverse=True):
        if deg < 4:
            continue
        fs = 16 if deg >= 14 else (12.5 if deg >= 6 else 10.5)
        w, h = len(n) * fs * .0082, fs * .0165
        spots = [(x, y - r * .75 - h * .6), (x, y + r * .75 + h * .6), (x + r * .75 + w / 2 + .05, y),
                 (x - r * .75 - w / 2 - .05, y)]
        spots += [(x + dx * (r * .6 + w / 2), y + dy * (r * .7 + h * .6)) for dx in (-1, 1) for dy in (-1, 1)]

        def cost(p):
            bx = (p[0] - w / 2, p[0] + w / 2, p[1] - h / 2, p[1] + h / 2)
            hit = sum(max(0, min(bx[1], q[1]) - max(bx[0], q[0])) * max(0, min(bx[3], q[3]) - max(bx[2], q[2])) * 900
                      for q in placed)
            hit += sum(12 for _, m, u, v, s in labels if m != n and bx[0] - s * .75 < u < bx[1] + s * .75
                       and bx[2] - s * .75 < v < bx[3] + s * .75)
            return hit + (20 if bx[0] < 0 or bx[1] > size[0] or bx[2] < 0 or bx[3] > size[1] else 0)

        px, py = min(spots, key=cost)
        placed.append((px - w / 2, px + w / 2, py - h / 2, py + h / 2))
        ax.text(px, py, n, fontsize=fs, ha="center", va="center", color="#fff3ea", zorder=6,
                bbox={"facecolor": "#160b0b", "edgecolor": "none", "alpha": .72, "pad": 1.2})
    fig.save(OUT / "network-final.png")


def evolution(order) -> None:
    m = pd.read_csv(DATA / "snapshot_metrics.csv")
    x = np.arange(len(order))
    fig = Poster("Вселенная растёт и распадается", "Как меняется сеть от Resident Evil 0 до Requiem", "re", (14, 10),
                 note=CHRONO)
    c = fig.p["c"]
    panels = (("плотность", "плотность связей", c[0], 2, (0, .5), (.5, 1)),
              ("кластеризация", "кластеризация", c[1], 2, (.5, 1), (.5, 1)),
              ("сообщества", "сообщества Louvain", c[2], 0, (0, .5), (0, .5)))
    for column, label, color, digits, xs, ys in panels:
        ax = fig.ax(x=xs, y=ys, left=.75, right=.45, top=.85, bottom=.6, grid="y")
        v = m[column].to_numpy()
        eras(fig, ax, labels=False)
        if digits:
            ax.fill_between(x, 0, v, color=color, alpha=.16, lw=0)
            fig.line(ax, x, v, color, lw=3.6, marker=True, outline=False)
            for i in (0, len(v) - 1):
                fig.value(ax, x[i], v[i], ru(v[i]), size=16, dy=.13)
        else:
            fig.bars(ax, x, v, color, width=.62, shadow=False)
        ax.set(xlim=(-.55, len(x) - .45), ylim=(0, v.max() * 1.22))
        ax.yaxis.set_major_formatter(lambda t, _, d=digits: ru(t, 1 if d else 0))
        ax.set_xticks(x, order, fontsize=9.8)
        fig.label(ax, label, dy=.17)
    ax = fig.ax(x=(.5, 1), y=(0, .5), left=.75, right=.45, top=.85, bottom=.6, grid="y")
    eras(fig, ax, labels=False)
    for column, color in (("рёбра", c[3]), ("узлы", c[4])):
        v = m[column].to_numpy()
        fig.line(ax, x, v, color, lw=3.6, marker=True, outline=False)
        fig.value(ax, x[-1], v[-1], f"{v[-1]:.0f}", size=16, dy=.13)
    ax.set(xlim=(-.55, len(x) - .45), ylim=(0, 165))
    ax.set_xticks(x, order, fontsize=9.8)
    fig.legend(ax, [(c[3], "связи"), (c[4], "персонажи")], dy=.27)
    fig.save(OUT / "network-evolution.png")


def over_time(snap, order, top10) -> None:
    fig = Poster("Ада знает всех, но мостом не служит", "Betweenness топ-10 персонажей по снимкам, нормализованная", "re",
                 (13, 8), note=CHRONO + "\nСерым остальные персонажи из топ-10.")
    c = fig.p["c"]
    ax = fig.ax(left=.85, right=1.45, top=.6, bottom=.6, grid="y")
    x, labels = np.arange(len(order)), []
    for name in top10:
        s = snap[snap["name"] == name].set_index("short")["betweenness"].reindex(order)
        star = name in STARS
        fig.line(ax, x, s.values, c[STARS[name]] if star else fig.p["quiet"], lw=4 if star else 2, marker=star,
                 outline=False, zorder=5 if star else 3)
        if star:
            labels.append([s[s.last_valid_index()], name])
    labels.sort(reverse=True)
    y = 9.0
    for value, name in labels:
        y = min(value, y - .055)
        ax.text(len(order) - 1 + .35, y, name.split()[0], color=c[STARS[name]], fontsize=17, va="center")
    eras(fig, ax)
    ax.set_xticks(x, order)
    ax.set(xlim=(-.5, len(order) - .5), ylim=(-.03, .9))
    ax.yaxis.set_major_formatter(lambda v, _: ru(v, 1))
    fig.save(OUT / "betweenness-over-time.png")


def heatmap(snap, order, top10) -> None:
    m = snap[snap["name"].isin(top10)].pivot_table(index="name", columns="short", values="betweenness")
    m = m.reindex(columns=order)
    m = m.loc[m.max(axis=1).sort_values(ascending=False).index]
    fig = Poster("Ребекка держит классику, Крис всю франшизу", "Betweenness топ-10 персонажей по снимкам, нормализованная",
                 "re", (14, 8.6), note=CHRONO + "\nТочка: персонажа ещё нет в сети.")
    texts = [[ru(v) if v >= .005 else "0" for v in np.nan_to_num(row)] for row in m.values]
    ax = fig.ax(left=2.45, right=.3, top=.6, bottom=.25)
    fig.tiles(ax, m.values, texts, fig.cmap("#2a1414", "#6e1212", "#d11f1f", "#ff8a3c", "#ffd98a"), 0, .85, order,
              list(m.index), size=13)
    ax.tick_params(labelsize=13.5)
    fig.save(OUT / "betweenness-heatmap.png")


def top15(final) -> None:
    df = final.nlargest(15, "degree").sort_values("betweenness")
    fig = Poster("Крис держит франшизу на себе", "Сколько кратчайших путей проходит через персонажа (betweenness)", "re",
                 (13, 8))
    c = fig.p["c"]
    ax = fig.ax(left=2.6, right=1.2, top=.3, bottom=.3)
    pos = np.arange(len(df))
    fig.bars(ax, pos, df["betweenness"], [c[STARS[n]] if n in STARS else fig.p["quiet"] for n in df["name"]],
             horizontal=True, width=.66, shadow=False)
    for y, (v, n) in enumerate(zip(df["betweenness"], df["name"])):
        fig.value(ax, v, y, f"{v:g}".replace(".", ","), ha="left", va="center", dx=.12, dy=-.02, size=14,
                  color=fig.p["fg"] if n in STARS else fig.p["muted"])
    ax.set_yticks(pos, df["name"], fontsize=14)
    ax.set(xticks=[], xlim=(0, df["betweenness"].max()), ylim=(-.6, len(df) - .4))
    fig.save(OUT / "betweenness-top15.png")


def correlation(final) -> None:
    cols = {"degree_norm": "degree", "betweenness_norm": "betweenness", "closeness_norm": "closeness",
            "eigenvector_norm": "eigenvector"}
    corr = final[list(cols)].rename(columns=cols).corr()
    fig = Poster("Мосты видит только betweenness", f"Корреляция Пирсона центральностей, {len(final)} персонаж", "re",
                 (10.4, 8.4))
    ax = fig.ax(left=1.75, right=.35, top=.65, bottom=.3)
    fig.tiles(ax, corr.values, [[ru(v) for v in row] for row in corr.values],
              fig.cmap("#4a1010", "#b91c1c", "#ff6a3c", "#ffc27a"), .6, 1, list(corr.columns), list(corr.index), size=23)
    ax.tick_params(labelsize=14.5)
    fig.save(OUT / "metric-correlation.png")


if __name__ == "__main__":
    chars, snap, final, order, top10 = load()
    network(chars)
    evolution(order)
    over_time(snap, order, top10)
    heatmap(snap, order, top10)
    top15(final)
    correlation(final)
