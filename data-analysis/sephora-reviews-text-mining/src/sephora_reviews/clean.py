"""Загрузка и очистка отзывов и продуктов (блокнот notebooks-r/01, переписанный на pandas)."""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pandas as pd

REVIEW_COLS = ["author_id", "rating", "is_recommended", "submission_time", "review_text", "review_title",
               "skin_type", "product_id"]
SKIN_MAP = {"": None, "notSureST": None}
WATER = re.compile(r"(water|aqua|eau)([/\\ ]+(water|aqua|eau))*")


def load_raw_reviews(raw_dir: Path) -> pd.DataFrame:
    files = sorted(raw_dir.glob("reviews_*.csv"))
    if not files:
        raise FileNotFoundError(f"в {raw_dir} нет файлов reviews_*.csv")
    parts = [pd.read_csv(f, usecols=lambda c: c in REVIEW_COLS, dtype={"author_id": str}) for f in files]
    return pd.concat(parts, ignore_index=True)


def clean_reviews(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Шаги очистки и счётчик строк после каждого."""
    log = {"raw": len(raw)}
    df = raw.dropna(subset=["review_text"])
    df = df[df["review_text"].astype(str).str.len() >= 10]
    log["text_10_plus"] = len(df)
    df = df.drop_duplicates(["author_id", "product_id", "review_text"])
    log["no_exact_duplicates"] = len(df)
    # шаблонные тексты, которые встречаются у разных авторов, убираем целиком
    df = df[~df["review_text"].duplicated(keep=False)]
    log["no_repeated_texts"] = len(df)
    df = df.copy()
    df["skin_type_clean"] = df["skin_type"].map(lambda s: SKIN_MAP.get(s, s) if isinstance(s, str) else None)
    rec = df["is_recommended"]
    df["is_recommended"] = rec.where(rec.notna(), (df["rating"] >= 4).astype(float).where(df["rating"] != 3))
    df["review_length"] = df["review_text"].str.len()
    return df.reset_index(drop=True), log


def parse_ingredients(raw: str | float) -> list[str]:
    """Список ингредиентов продукта в нижнем регистре.

    Состав в product_info.csv хранится как список строк Python: наборы и подзаголовки
    ('Serum:'), внутри строки ингредиенты через ', '. Запятая без пробела (1,2-hexanediol)
    не разделитель. Скобки убираются, все записи воды сводятся к 'water'.
    """
    if not isinstance(raw, str) or not raw.strip():
        return []
    try:
        parts = ast.literal_eval(raw) if raw.lstrip().startswith("[") else [raw]
    except (ValueError, SyntaxError):
        parts = [raw]
    items: list[str] = []
    for part in parts:
        part = str(part)
        if part.rstrip().endswith(":"):
            continue
        for piece in re.split(r"\s*\|\s*|,\s+", re.sub(r"\([^)]*\)", "", part)):
            item = re.sub(r"\s+", " ", piece.strip().lower().strip(".* "))
            if not 3 <= len(item) <= 40 or item.isdigit():
                continue
            items.append("water" if WATER.fullmatch(item) else item)
    return sorted(set(items))


def load_products(raw_dir: Path) -> pd.DataFrame:
    cols = ["product_id", "product_name", "brand_name", "primary_category", "secondary_category",
            "ingredients", "price_usd"]
    p = pd.read_csv(raw_dir / "product_info.csv", usecols=lambda c: c in cols)
    p["ings"] = p["ingredients"].map(parse_ingredients)
    return p.drop(columns=["ingredients"])
