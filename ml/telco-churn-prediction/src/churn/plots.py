"""Figures for the report, drawn in the shared poster style of the portfolio."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve

for _parent in Path(__file__).resolve().parents:
    if (_parent / "tools" / "poster" / "poster.py").exists():
        sys.path.insert(0, str(_parent / "tools" / "poster"))
        break
from poster import Poster  # noqa: E402

MODEL_RU = {
    "random_forest": "случайный лес",
    "hist_gradient_boosting": "градиентный бустинг",
    "logistic_regression": "логистическая регрессия",
    "decision_tree": "дерево решений",
    "dummy": "без модели",
}
FEATURE_RU = {
    "Contract": "тип контракта",
    "Tenure_Months": "срок в компании",
    "Internet_Service": "тип интернета",
    "Dependents": "иждивенцы",
    "Total_Charges": "сумма за всё время",
    "Online_Security": "онлайн-защита",
    "Tech_Support": "техподдержка",
    "Monthly_Charges": "месячный платёж",
    "Partner": "партнёр",
    "Online_Backup": "онлайн-бэкап",
    "Payment_Method": "способ оплаты",
    "Multiple_Lines": "несколько линий",
    "Paperless_Billing": "счёт без бумаги",
    "Senior_Citizen": "пенсионер",
    "Streaming_TV": "стриминг ТВ",
    "Streaming_Movies": "стриминг кино",
    "Device_Protection": "защита устройств",
    "Phone_Service": "телефон",
    "Gender": "пол",
}
VALUE_RU = {
    "Month-to-month": "помесячно",
    "One year": "на год",
    "Two year": "на два года",
    "Fiber optic": "оптика",
    "No": "нет",
    "Yes": "есть",
    "Electronic check": "эл. чек",
    "Mailed check": "чек почтой",
    "No internet service": "нет интернета",
    "No phone service": "нет телефона",
}


def feature_label(name: str) -> str:
    """Human-readable label for a raw or one-hot encoded feature."""
    name = name.split("__")[-1]
    if name in FEATURE_RU:
        return FEATURE_RU[name]
    for raw, label in FEATURE_RU.items():
        if name.startswith(raw + "_"):
            value = name[len(raw) + 1 :]
            return f"{label}: {VALUE_RU.get(value, value)}"
    return name


def _ru(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def plot_model_comparison(table: pd.DataFrame, best: str, path: Path) -> None:
    """Cross-validated PR-AUC per model (bigger is better)."""
    data = table.sort_values("cv_pr_auc").reset_index(drop=True)
    fig = Poster("Кто лучше ищет уходящих", "PR-AUC на кросс-валидации, чем больше, тем лучше", "telco", (12, 7),
                 note="Пять фолдов на обучающей части. «Без модели»: доля ушедших в данных.")
    c = fig.p["c"]
    ax = fig.ax(left=3.0, right=1.1, top=.35, bottom=.35)
    colors = [c[0] if m == best else (c[2] if m != "dummy" else fig.p["quiet"]) for m in data["model"]]
    fig.bars(ax, data.index, data["cv_pr_auc"], colors, horizontal=True)
    for i, row in data.iterrows():
        fig.value(ax, row["cv_pr_auc"], i, _ru(row["cv_pr_auc"]), ha="left", va="center", dx=.18, dy=-.02, size=17)
    ax.set(xlim=(0, data["cv_pr_auc"].max() * 1.02), ylim=(-.6, len(data) - .4), xticks=[])
    ax.set_yticks(data.index, [MODEL_RU.get(m, m) for m in data["model"]], fontsize=14)
    fig.save(path)


def plot_pr_curves(y_true, scores: dict[str, np.ndarray], path: Path) -> None:
    """Precision-recall curves on the held-out test set."""
    fig = Poster("Точность против полноты", "Кривые precision-recall на тестовой выборке", "telco", (12, 7))
    c = fig.p["c"]
    ax = fig.ax(left=1.0, bottom=.8, top=.85, right=.5, grid="both")
    order = sorted(scores, key=lambda n: n != "decision_tree")
    colors = {"decision_tree": c[3], "logistic_regression": c[2], "hist_gradient_boosting": c[1], "random_forest": c[0]}
    items = []
    for name in sorted(order, key=lambda n: list(colors).index(n) if n in colors else -1):
        precision, recall, _ = precision_recall_curve(y_true, scores[name])
        color = colors.get(name, c[4])
        fig.line(ax, recall, precision, color, lw=3, outline=False)
        items.append((color, MODEL_RU.get(name, name)))
    base = float(np.mean(y_true))
    ax.axhline(base, color=fig.p["muted"], lw=2, ls=(0, (2, 3)))
    fig.value(ax, 0.01, base, "наугад", color=fig.p["muted"], ha="left", size=13)
    ax.set(xlim=(0, 1.01), ylim=(base - .07, 1.03))
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_formatter(lambda v, _: _ru(v, 1))
    ax.set_xlabel("полнота: какую долю ушедших нашли")
    ax.set_ylabel("точность")
    fig.legend(ax, items[::-1], dy=.28, gap=.28)
    fig.save(path)


def plot_confusion(metrics: dict, path: Path) -> None:
    """Confusion matrix at the operating threshold."""
    matrix = np.array([[metrics["tn"], metrics["fp"]], [metrics["fn"], metrics["tp"]]], dtype=float)
    fig = Poster("Где модель права", f"Матрица ошибок, порог {_ru(metrics['threshold'], 2)}", "telco", (8.6, 7.4))
    ax = fig.ax(left=1.45, right=.35, top=.75, bottom=.3)
    share = matrix / matrix.sum(axis=1, keepdims=True)
    fig.tiles(ax, share, [["", ""], ["", ""]], fig.cmap("#ffe9cf", "#ffb066", fig.p["c"][0]), 0, 1,
              ["прогноз:\nостанется", "прогноз:\nуйдёт"], ["остался", "ушёл"])
    for i in range(2):
        for j in range(2):
            ax.text(j, i - .06, f"{matrix[i, j]:.0f}", ha="center", va="center", fontsize=38, zorder=6,
                    family="Dela Gothic One", weight="normal", color=fig.p["ink"])
            ax.text(j, i + .24, f"{share[i, j]:.0%} строки", ha="center", va="center", fontsize=13, zorder=6,
                    color=fig.p["ink"])
    ax.tick_params(labelsize=14)
    fig.save(path)


def plot_cumulative_gain(y_true, proba, path: Path) -> None:
    """Share of churners found when contacting the top-scored customers first."""
    y_true = np.asarray(y_true)
    order = np.argsort(-np.asarray(proba), kind="stable")
    gain = np.cumsum(y_true[order]) / y_true.sum()
    share = np.arange(1, len(y_true) + 1) / len(y_true)
    k = int(round(len(y_true) * 0.2))
    top = gain[k - 1]
    fig = Poster("Кому звонить первым", "Доля найденных ушедших, если идти от самых рискованных клиентов", "telco",
                 (11.4, 7.4))
    c = fig.p["c"]
    ax = fig.ax(left=1.0, bottom=.8, top=.4, right=.5, grid="both")
    ax.fill_between(share, share, gain, color=c[0], alpha=.18, lw=0)
    ax.plot([0, 1], [0, 1], color=fig.p["muted"], lw=2, ls=(0, (2, 3)))
    fig.line(ax, share, gain, c[0], lw=5)
    ax.plot([.2, .2, 0], [0, top, top], color=fig.p["ink"], lw=2, ls=(0, (3, 2)), zorder=5)
    ax.scatter([.2], [top], s=190, color=c[2], edgecolor=fig.p["ink"], lw=2.4, zorder=7)
    ax.annotate(f"20% клиентов дают\n{top:.0%} всех ушедших", (.215, top - .01), xytext=(.36, top - .23), fontsize=17,
                color=fig.p["ink"], zorder=8, linespacing=1.3,
                arrowprops={"arrowstyle": "-|>", "color": fig.p["ink"], "lw": 2.2, "connectionstyle": "arc3,rad=-.25"})
    fig.value(ax, .74, .66, "звонить наугад", color=fig.p["muted"], ha="left", va="top", size=13)
    ticks = [0, .2, .4, .6, .8, 1]
    ax.set(xlim=(0, 1.01), ylim=(0, 1.04))
    ax.set_xticks(ticks, [f"{t:.0%}" for t in ticks])
    ax.set_yticks(ticks, [f"{t:.0%}" for t in ticks])
    ax.set_xlabel("доля клиентов, которым позвонили")
    fig.save(path)
