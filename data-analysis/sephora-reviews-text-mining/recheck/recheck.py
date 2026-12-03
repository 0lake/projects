"""Перепроверка выводов: связаны ли ингредиенты с жалобами на реакцию кожи.

Что делает скрипт:
1. Размечает каждый отзыв двумя способами: исходным лексиконом из notebooks/02
   и более узким словарём слов о реакции кожи.
2. Считает долю срабатываний по оценкам: так видно, различает ли лексикон
   негативные и позитивные отзывы.
3. Для каждого продукта (не меньше 50 отзывов) считает сглаженную долю отзывов
   с оценкой 1-2 и словами о реакции.
4. Сравнивает продукты с ингредиентом и без него (каждый продукт с равным весом,
   тест Манна-Уитни, поправка Бенджамини-Хохберга на множественные сравнения).

Запуск:
    python recheck.py <папка с reviews_with_se_flags_v3.csv, product_clean_v3.csv, lexicon.csv> <папка вывода>

Файлы получаются после notebooks/01 и 02, в репозиторий не входят (около 1 ГБ).
"""
from __future__ import annotations

import json
import re
import sys
from math import erfc, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

MIN_REVIEWS = 50      # минимум отзывов на продукт
MIN_PRODUCTS = 30     # ингредиент должен быть и не быть хотя бы в 30 продуктах
PRIOR_WEIGHT = 200    # сила бета-априора при сглаживании долей

# Узкий словарь реакции кожи: глаголы и существительные о раздражении, высыпаниях,
# отёке. Нет нейтральных слов вроде dry, oil, smooth, moisturizing.
REACTION = re.compile(
    r"\b(?:irritat\w*|rash\w*|broke out|break(?:s|ing)? me out|breakouts?|hives?|"
    r"burn(?:ed|ing|s|t)?|sting(?:ing|s)?|itch(?:y|ing|ed)?|allergic|reaction|"
    r"inflam\w*|swell\w*|swollen|blister\w*|"
    r"red(?:ness)?\b(?= ?(?:and|bumps|patches|spots|skin|face)|ness)|bumps?|clogged|purg\w*)"
)

WATER = re.compile(r"(water|aqua|eau)([/\\ ]+(water|aqua|eau))*")


def lexicon_pattern(terms: list[str]) -> re.Pattern:
    """Шаблон, как в notebooks/02 (check_complaint_fast): термины с границами слова."""
    return re.compile(r"\b(?:" + "|".join(re.escape(t) for t in terms) + r")\b")


def parse_ingredients(raw: str | float) -> list[str]:
    """Список ингредиентов продукта в нижнем регистре.

    В ingredients_clean наборы разделены ' | ', ингредиенты внутри набора ', '.
    Запятая без пробела (1,2-hexanediol) не разделитель. Скобки убираются,
    все варианты записи воды сводятся к 'water'.
    """
    if not isinstance(raw, str) or not raw.strip():
        return []
    text = re.sub(r"\([^)]*\)", "", raw)
    items = []
    for part in re.split(r"\s*\|\s*|,\s+", text):
        item = re.sub(r"\s+", " ", part.strip().lower().strip(".* "))
        if not 3 <= len(item) <= 40:
            continue
        if WATER.fullmatch(item):
            item = "water"
        items.append(item)
    return sorted(set(items))


def mann_whitney_p(x: pd.Series, y: pd.Series) -> float:
    """Двусторонний p-value теста Манна-Уитни, нормальное приближение."""
    ranks = pd.concat([x, y], ignore_index=True).rank()
    n1, n2 = len(x), len(y)
    u = ranks.iloc[:n1].sum() - n1 * (n1 + 1) / 2
    z = (u - n1 * n2 / 2) / sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
    return erfc(abs(z) / sqrt(2))


def bh_adjust(p: pd.Series) -> pd.Series:
    """Поправка Бенджамини-Хохберга."""
    order = p.sort_values()
    m = len(p)
    q = order * m / np.arange(1, m + 1)
    q = q[::-1].cummin()[::-1].clip(upper=1)
    return q.reindex(p.index)


def flag_reviews(reviews: pd.DataFrame, lexicon: list[str]) -> pd.DataFrame:
    text = reviews["review_text"].astype(str).str.lower()
    out = reviews.drop(columns=["review_text"]).copy()
    out["orig_complaint"] = text.str.contains(lexicon_pattern(lexicon))
    out["reaction"] = text.str.contains(REACTION)
    return out


def ingredient_tests(flags: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    df = flags[flags["product_id"].isin(products["product_id"])].copy()
    df["target"] = (df["rating"] <= 2) & df["reaction"]
    g = df.groupby("product_id").agg(n=("target", "size"), k=("target", "sum")).reset_index()
    g = g[g["n"] >= MIN_REVIEWS].merge(products, on="product_id")

    base = g["k"].sum() / g["n"].sum()
    a, b = base * PRIOR_WEIGHT, (1 - base) * PRIOR_WEIGHT
    g["rate"] = (g["k"] + a) / (g["n"] + a + b)

    counts = g.explode("ings")["ings"].value_counts()
    candidates = counts[(counts >= MIN_PRODUCTS) & (counts <= len(g) - MIN_PRODUCTS)].index

    rows = []
    for ing in candidates:
        has = g["ings"].map(lambda items, ing=ing: ing in items)
        x, y = g.loc[has, "rate"], g.loc[~has, "rate"]
        rows.append({
            "ingredient": ing,
            "products": int(has.sum()),
            "median_with": x.median(),
            "median_without": y.median(),
            "ratio_means": x.mean() / y.mean(),
            "p": mann_whitney_p(x, y),
            "brands": int(g.loc[has, "brand_name"].nunique()),
        })
    res = pd.DataFrame(rows)
    res["q"] = bh_adjust(res["p"])
    return res.sort_values("ratio_means", ascending=False).reset_index(drop=True)


def main(src: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    lexicon = pd.read_csv(src / "lexicon.csv")["term"].dropna().astype(str).tolist()

    parts = []
    cols = ["rating", "skin_type_clean", "product_id", "review_text", "has_side_effect"]
    for chunk in pd.read_csv(src / "reviews_with_se_flags_v3.csv", usecols=cols, chunksize=200_000):
        parts.append(flag_reviews(chunk, lexicon))
    flags = pd.concat(parts, ignore_index=True)

    products = pd.read_csv(src / "product_clean_v3.csv", usecols=["product_id", "brand_name", "ingredients_clean"])
    products["ings"] = products["ingredients_clean"].map(parse_ingredients)
    products = products[products["ings"].map(len) > 0].drop(columns=["ingredients_clean"])

    res = ingredient_tests(flags, products)
    res.round(5).to_csv(out / "ingredient_product_level.csv", index=False)

    df = flags[flags["product_id"].isin(products["product_id"])].copy()
    df["target"] = (df["rating"] <= 2) & df["reaction"]
    summary = {
        "tested": int(len(res)),
        "sig_q05": int((res["q"] < 0.05).sum()),
        "by_rating": df.groupby("rating")[["orig_complaint", "reaction", "has_side_effect"]]
        .mean().round(4).reset_index().to_dict("records"),
        "skin": df.dropna(subset=["skin_type_clean"]).groupby("skin_type_clean")
        .agg(n=("target", "size"), reaction=("reaction", "mean"), target=("target", "mean"),
             orig=("orig_complaint", "mean"), se=("has_side_effect", "mean"))
        .round(4).reset_index().to_dict("records"),
    }
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, default=float))
    print(f"ингредиентов проверено: {summary['tested']}, значимых при q < 0.05: {summary['sig_q05']}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
