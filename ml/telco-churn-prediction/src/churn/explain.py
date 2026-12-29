"""Model explanations: permutation importance and SHAP."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.tree import DecisionTreeClassifier

from churn.config import SEED
from churn.plots import Poster, _ru, feature_label

TREE_MODELS = (RandomForestClassifier, GradientBoostingClassifier, DecisionTreeClassifier)


def plot_permutation_importance(pipeline, X: pd.DataFrame, y, path: Path, top: int = 12) -> pd.Series:
    """How much PR-AUC drops when one original feature is shuffled."""
    result = permutation_importance(
        pipeline,
        X,
        y,
        scoring="average_precision",
        n_repeats=10,
        random_state=SEED,
        n_jobs=-1,
    )
    importance = pd.Series(result.importances_mean, index=X.columns).sort_values()
    tail = importance.tail(top)
    fig = Poster("Контракт решает больше всего", "Насколько падает PR-AUC, если перемешать признак", "telco", (12, 7.6))
    c = fig.p["c"]
    ax = fig.ax(left=2.6, right=1.0, top=.3, bottom=.3)
    pos = np.arange(len(tail))
    values = tail.clip(lower=0).to_numpy()
    fig.bars(ax, pos, values, [c[0] if i == len(tail) - 1 else c[2] for i in pos], horizontal=True, width=.66)
    for i, value in zip(pos, tail):
        fig.value(ax, max(value, 0), i, _ru(value), ha="left", va="center", dx=.17, dy=-.02, size=14)
    ax.set(xlim=(0, max(values.max(), 1e-6) * 1.02), ylim=(-.6, len(tail) - .4), xticks=[])
    ax.set_yticks(pos, [feature_label(n) for n in tail.index], fontsize=14)
    fig.save(path)
    return importance.sort_values(ascending=False)


def plot_shap(pipeline, X: pd.DataFrame, out_dir: Path, sample: int = 300) -> bool:
    """SHAP beeswarm and a waterfall for the highest-risk customer.

    Only tree models are supported. Returns False when SHAP was skipped.
    """
    model = pipeline.named_steps["model"]
    if not isinstance(model, TREE_MODELS):
        return False

    import shap

    preprocessor = pipeline.named_steps["preprocessor"]
    subset = X.sample(min(sample, len(X)), random_state=SEED)
    names = preprocessor.get_feature_names_out()
    matrix = pd.DataFrame(preprocessor.transform(subset), columns=names, index=subset.index)

    values = shap.TreeExplainer(model)(matrix)
    if values.values.ndim == 3:
        values = values[..., 1]

    out_dir.mkdir(parents=True, exist_ok=True)
    _beeswarm(values.values, matrix, out_dir / "shap_beeswarm.png")
    proba = model.predict_proba(matrix)[:, 1]
    riskiest = int(np.argmax(proba))
    base = float(np.ravel(values.base_values)[riskiest % np.size(values.base_values)])
    _waterfall(values.values[riskiest], base, _describe(matrix.iloc[riskiest]), out_dir / "shap_waterfall_high_risk.png")
    return True


def _describe(customer: pd.Series) -> list[str]:
    """Labels for one customer: one-hot features get a tick or a cross."""
    labels = [feature_label(n) for n in customer.index]
    return [f"{t} {'✓' if v > .5 else '✗'}" if ":" in t else t for t, v in zip(labels, customer)]


def _swarm(x: np.ndarray, bins: int = 90) -> np.ndarray:
    """Vertical offsets that keep dense points apart, scaled to [-1, 1]."""
    edges = np.linspace(x.min(), x.max() + 1e-9, bins + 1)
    index = np.digitize(x, edges)
    offset = np.zeros(len(x))
    for b in np.unique(index):
        members = np.flatnonzero(index == b)
        rank = np.arange(len(members))
        offset[members] = np.where(rank % 2 == 0, 1, -1) * ((rank + 1) // 2)
    return offset / max(np.abs(offset).max(), 1)


def _beeswarm(shap_values: np.ndarray, matrix: pd.DataFrame, path: Path, top: int = 11) -> None:
    order = np.argsort(np.abs(shap_values).mean(axis=0))[::-1][:top]
    fig = Poster("Что толкает клиента к уходу", "SHAP: каждая точка это клиент, вправо растёт риск ухода", "telco",
                 (12, 8.4), note="Цвет показывает значение признака: синее низкое (или «нет»), оранжевое высокое (или «да»).")
    c, ink = fig.p["c"], fig.p["ink"]
    ax = fig.ax(left=3.25, right=.45, top=.35, bottom=.75, grid="x")
    cmap = fig.cmap(c[1], "#d9a0c0", c[0])
    for row, j in enumerate(order):
        x, value = shap_values[:, j], matrix.iloc[:, j].to_numpy(dtype=float)
        lo, hi = np.percentile(value, [2, 98])
        shade = np.clip((value - lo) / (hi - lo), 0, 1) if hi > lo else (value > lo).astype(float)
        ax.scatter(x, -row + _swarm(x) * .36, c=cmap(shade), s=25, edgecolor=ink, lw=.45, zorder=4)
    ax.axvline(0, color=ink, lw=2.2, zorder=3)
    ax.set_yticks(-np.arange(len(order)), [feature_label(matrix.columns[j]) for j in order], fontsize=13)
    ax.set_ylim(-len(order) + .4, .6)
    ax.xaxis.set_major_formatter(lambda v, _: _ru(v, 2) if abs(v) > 1e-9 else "0")
    ax.set_xlabel("вклад в вероятность ухода")
    fig.save(path)


def _waterfall(row: np.ndarray, base: float, names: list[str], path: Path, top: int = 9) -> None:
    order = np.argsort(-np.abs(row))
    head, rest = order[:top], order[top:]
    steps = [("остальные признаки", float(row[rest].sum()))] if len(rest) else []
    steps += [(names[j], float(row[j])) for j in head[::-1]]
    total = base + float(row.sum())
    fig = Poster("Портрет самого рискованного клиента", "Как признаки складываются в вероятность ухода", "telco", (12, 7.8),
                 note="✓ верно для этого клиента, ✗ неверно.", burst=f"{total:.0%}", burst_at=(10.55, 2.1))
    c, ink = fig.p["c"], fig.p["ink"]
    ax = fig.ax(left=3.25, right=1.5, top=.4, bottom=.65, grid="x")
    level = base
    for i, (_, step) in enumerate(steps):
        left, width = min(level, level + step), abs(step)
        ax.barh(i, width, left=left, height=.62, color=c[0] if step > 0 else c[2], edgecolor=ink, lw=1.9, zorder=4)
        fig.value(ax, left + width, i, f"{step * 100:+.1f} п.п.".replace(".", ",", 1), ha="left", va="center", dx=.1,
                  dy=-.02, size=13)
        level += step
        ax.plot([level, level], [i + .31, i + .69 if i < len(steps) - 1 else i + .31], color=ink, lw=1.6, zorder=3)
    ax.axvline(base, color=fig.p["muted"], lw=2, ls=(0, (2, 3)), zorder=2)
    ax.set_yticks(range(len(steps)), [s[0] for s in steps], fontsize=13)
    ax.set_ylim(-.6, len(steps) - .4)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_xlabel(f"вероятность ухода, старт от среднего {base:.0%}")
    fig.save(path)
