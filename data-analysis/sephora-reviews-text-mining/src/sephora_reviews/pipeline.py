"""Весь анализ от очищенных данных до таблиц в results/."""
from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

import pandas as pd

from . import clean, complaints, stats, text

RATING_NEG, RATING_POS = 2, 4
PMI_INGREDIENTS = 60       # самые частые ингредиенты для таблицы PMI
PMI_MIN_PAIRS = 30


def log(msg: str, t0: float) -> None:
    print(f"[{time.time() - t0:6.0f} с] {msg}", flush=True)


def prepare(raw_dir: Path, processed: Path, clean_csv: Path | None = None, chunk: int = 100_000) -> dict:
    """Очистка. Отзывы сохраняются частями по chunk строк (processed/reviews_000.pkl, ...).

    Если передан clean_csv (reviews_clean_v3.csv из R-блокнота), отзывы берутся из него.
    """
    processed.mkdir(parents=True, exist_ok=True)
    if clean_csv:
        cols = ["rating", "review_text", "product_id", "skin_type_clean", "review_length"]
        n = 0
        for i, part in enumerate(pd.read_csv(clean_csv, usecols=cols, chunksize=chunk)):
            part.reset_index(drop=True).to_pickle(processed / f"reviews_{i:03d}.pkl")
            n += len(part)
        steps = {"source": clean_csv.name, "reviews": n}
    else:
        reviews, steps = clean.clean_reviews(clean.load_raw_reviews(raw_dir))
        cols = ["rating", "review_text", "product_id", "skin_type_clean", "review_length"]
        for i, start in enumerate(range(0, len(reviews), chunk)):
            reviews.iloc[start:start + chunk][cols].reset_index(drop=True).to_pickle(processed / f"reviews_{i:03d}.pkl")
    clean.load_products(raw_dir).to_pickle(processed / "products.pkl")
    (processed / "cleaning_log.json").write_text(json.dumps(steps, ensure_ascii=False, indent=1))
    return steps


def _chunks(processed: Path) -> list[Path]:
    files = sorted(processed.glob("reviews_[0-9][0-9][0-9].pkl"))
    if not files:
        raise FileNotFoundError(f"в {processed} нет reviews_NNN.pkl, сначала запустите prepare")
    return files


def _pass(processed: Path, name: str, fn, t0: float, budget: float | None) -> bool:
    """Обрабатывает части по очереди и кэширует результат. False, если не уложились в budget секунд."""
    cache = processed / name
    cache.mkdir(exist_ok=True)
    for f in _chunks(processed):
        target = cache / f.name
        if target.exists():
            continue
        if budget is not None and time.time() - t0 > budget:
            return False
        pd.to_pickle(fn(pd.read_pickle(f)), target)
        log(f"{name}: {f.name}", t0)
    return True


def _load(processed: Path, name: str) -> list:
    return [pd.read_pickle(f) for f in sorted((processed / name).glob("*.pkl"))]


def analyze(processed: Path, out: Path, original_lexicon: Path | None = None,
            budget: float | None = None) -> dict | None:
    """Анализ. С budget (секунды) работает порциями: повторный запуск продолжает с места остановки."""
    t0 = time.time()
    out.mkdir(parents=True, exist_ok=True)
    products = pd.read_pickle(processed / "products.pkl")
    lexicon = pd.read_csv(original_lexicon)["term"].dropna().astype(str).tolist() if original_lexicon else None
    ings_by_product = products.set_index("product_id")["ings"].to_dict()
    top_ings = set(products.explode("ings")["ings"].value_counts().head(PMI_INGREDIENTS).index)

    # проход 1: разметка и частоты основ слов в отзывах 1-2★ и 4-5★
    def pass_a(part: pd.DataFrame):
        flags = complaints.flag_reviews(part["review_text"], lexicon)
        neg, pos = Counter(), Counter()
        for t, r in zip(part["review_text"], part["rating"]):
            if r <= RATING_NEG:
                neg.update(set(text.content_stems(t)))
            elif r >= RATING_POS:
                pos.update(set(text.content_stems(t)))
        return pd.concat([part.drop(columns=["review_text"]), flags], axis=1), neg, pos

    if not _pass(processed, "pass_a", pass_a, t0, budget):
        return None
    parts = _load(processed, "pass_a")
    df = pd.concat([p[0] for p in parts], ignore_index=True)
    neg_counts, pos_counts = Counter(), Counter()
    for _, n, p in parts:
        neg_counts.update(n)
        pos_counts.update(p)
    cand = complaints.candidate_words(neg_counts, pos_counts)
    cand.to_csv(out / "candidate_words.csv", index=False)
    # слова из названий ингредиентов (denat из alcohol denat.) не жалобы: их пишут, переписывая состав
    ingredient_stems = {text.stem(t) for ing in products["ings"].explode().dropna().unique() for t in text.tokens(ing)}
    words = frozenset(w for w in cand["stem"] if w not in ingredient_stems)
    words = frozenset(list(w for w in cand["stem"] if w in words)[:60])
    log(f"проход 1 готов, отзывов {len(df)}", t0)

    # проход 2: совместная встречаемость «ингредиент в составе × слово-жалоба в тексте»
    def pass_b(part: pd.DataFrame):
        left, right, pairs = Counter(), Counter(), Counter()
        for pid, t in zip(part["product_id"], part["review_text"]):
            ings = top_ings.intersection(ings_by_product.get(pid, ()))
            ws = words.intersection(text.content_stems(t))
            left.update(ings)
            right.update(ws)
            for i in ings:
                for w in ws:
                    pairs[(i, w)] += 1
        return left, right, pairs

    if not _pass(processed, "pass_b", pass_b, t0, budget):
        return None
    left, right, pairs = Counter(), Counter(), Counter()
    for a, b, c in _load(processed, "pass_b"):
        left.update(a)
        right.update(b)
        pairs.update(c)
    pmi = stats.pmi_table(pairs, left, right, len(df), min_pair=PMI_MIN_PAIRS)
    pmi.round(5).to_csv(out / "ingredient_word_pmi.csv", index=False)
    log("PMI готово", t0)

    summary: dict = {"reviews": int(len(df)), "products_with_reviews": int(df["product_id"].nunique())}
    summary["rating_counts"] = df["rating"].value_counts().sort_index().astype(int).to_dict()
    summary["skin_counts"] = df["skin_type_clean"].value_counts().astype(int).to_dict()
    summary["median_length"] = float(df["review_length"].median())
    flag_cols = ["reaction", "side_effect_kw"] + (["original_lexicon"] if lexicon else [])
    summary["by_rating"] = df.groupby("rating")[flag_cols].mean().round(4).reset_index().to_dict("records")
    df["target"] = (df["rating"] <= RATING_NEG) & df["reaction"]
    summary["target_share"] = round(float(df["target"].mean()), 4)
    agg = {"n": ("target", "size"), "target": ("target", "mean"), "reaction": ("reaction", "mean"),
           "side_effect_kw": ("side_effect_kw", "mean")}
    if lexicon:
        agg["original_lexicon"] = ("original_lexicon", "mean")
    summary["skin"] = (df.dropna(subset=["skin_type_clean"]).groupby("skin_type_clean").agg(**agg)
                       .round(4).reset_index().to_dict("records"))
    neg = df[df["rating"] <= RATING_NEG]
    summary["complaint_types_in_negative"] = {k: round(float(neg[k].mean()), 4) for k in complaints.COMPLAINT_TYPES}

    raw_counts = Counter()
    for pid in df.loc[df["target"], "product_id"]:
        raw_counts.update(ings_by_product.get(pid, []))
    g = stats.product_rates(df, products)
    share = g.explode("ings")["ings"].value_counts() / len(g)
    top = raw_counts.most_common(15)
    trap = pd.DataFrame({"ingredient": [k for k, _ in top], "mentions_in_complaints": [v for _, v in top]})
    trap["product_share"] = trap["ingredient"].map(share).round(4)
    trap.to_csv(out / "ingredient_raw_counts.csv", index=False)
    tests = stats.ingredient_tests(g)
    tests.round(5).to_csv(out / "ingredient_tests.csv", index=False)
    summary["products_tested"] = int(len(g))
    summary["reviews_in_products_tested"] = int(g["n"].sum())
    summary["ingredients_tested"] = int(len(tests))
    summary["significant_q05"] = tests.loc[tests["q"] < 0.05, "ingredient"].tolist()
    summary["pmi_pairs"] = int(len(pmi))
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, default=float))
    log("готово", t0)
    return summary
