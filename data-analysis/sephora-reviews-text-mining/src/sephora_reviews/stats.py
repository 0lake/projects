"""Статистика: Манн-Уитни, поправка Бенджамини-Хохберга, сравнение продуктов по ингредиенту, PMI."""
from __future__ import annotations

from math import erfc, log2, sqrt

import numpy as np
import pandas as pd

MIN_REVIEWS = 50      # минимум отзывов на продукт
MIN_PRODUCTS = 30     # ингредиент должен быть и не быть хотя бы в 30 продуктах
PRIOR_WEIGHT = 200    # сила бета-априора при сглаживании долей


def mann_whitney_p(x: pd.Series, y: pd.Series) -> float:
    """Двусторонний p-value теста Манна-Уитни, нормальное приближение."""
    ranks = pd.concat([x, y], ignore_index=True).rank()
    n1, n2 = len(x), len(y)
    u = ranks.iloc[:n1].sum() - n1 * (n1 + 1) / 2
    z = (u - n1 * n2 / 2) / sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
    return erfc(abs(z) / sqrt(2))


def bh_adjust(p: pd.Series) -> pd.Series:
    order = p.sort_values()
    m = len(p)
    q = order * m / np.arange(1, m + 1)
    q = q[::-1].cummin()[::-1].clip(upper=1)
    return q.reindex(p.index)


def product_rates(reviews: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Сглаженная доля жалоб на реакцию (оценка 1-2 и слова о реакции) для каждого продукта."""
    df = reviews[reviews["product_id"].isin(products["product_id"])]
    target = (df["rating"] <= 2) & df["reaction"]
    g = target.groupby(df["product_id"]).agg(n="size", k="sum").reset_index()
    g = g[g["n"] >= MIN_REVIEWS].merge(products[["product_id", "brand_name", "ings"]], on="product_id")
    g = g[g["ings"].map(len) > 0].reset_index(drop=True)
    base = g["k"].sum() / g["n"].sum()
    a, b = base * PRIOR_WEIGHT, (1 - base) * PRIOR_WEIGHT
    g["rate"] = (g["k"] + a) / (g["n"] + a + b)
    return g


def ingredient_tests(g: pd.DataFrame) -> pd.DataFrame:
    """Продукты с ингредиентом против продуктов без него, каждый продукт с равным весом."""
    counts = g.explode("ings")["ings"].value_counts()
    candidates = counts[(counts >= MIN_PRODUCTS) & (counts <= len(g) - MIN_PRODUCTS)].index
    rows = []
    for ing in candidates:
        has = g["ings"].map(lambda items, ing=ing: ing in items)
        x, y = g.loc[has, "rate"], g.loc[~has, "rate"]
        rows.append({"ingredient": ing, "products": int(has.sum()), "median_with": x.median(),
                     "median_without": y.median(), "ratio_means": x.mean() / y.mean(),
                     "p": mann_whitney_p(x, y), "brands": int(g.loc[has, "brand_name"].nunique())})
    res = pd.DataFrame(rows)
    res["q"] = bh_adjust(res["p"])
    return res.sort_values("ratio_means", ascending=False).reset_index(drop=True)


def pmi_table(pair_counts: dict, left_counts: dict, right_counts: dict, total: int,
              min_pair: int = 20) -> pd.DataFrame:
    """Точечная взаимная информация log2(P(a,b) / (P(a) P(b))) по числу документов."""
    rows = []
    for (a, b), n_ab in pair_counts.items():
        if n_ab < min_pair:
            continue
        pmi = log2(n_ab * total / (left_counts[a] * right_counts[b]))
        rows.append({"ingredient": a, "word": b, "pairs": n_ab, "pmi": pmi})
    return pd.DataFrame(rows).sort_values("pmi", ascending=False).reset_index(drop=True)
