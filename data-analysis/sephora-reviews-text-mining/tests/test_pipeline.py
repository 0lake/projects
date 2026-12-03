from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from sephora_reviews import clean, complaints, pipeline, stats, text

ROOT = Path(__file__).resolve().parents[1]


# --- текст -----------------------------------------------------------------

def test_stems_match_r_snowballc():
    words = ["sadly", "garbage", "irritation", "unacceptable", "moldy", "refund"]
    assert [text.stem(w) for w in words] == ["sadli", "garbag", "irrit", "unaccept", "moldi", "refund"]


def test_tokens_drop_digits_stopwords_and_keep_apostrophes():
    assert text.tokens("Don't buy 2 of these!!") == ["don't", "buy", "of", "these"]
    assert text.content_stems("I don't love these 3 serums") == ["love", "serum"]


# --- очистка ---------------------------------------------------------------

def test_clean_reviews_steps():
    raw = pd.DataFrame({
        "author_id": ["1", "1", "2", "3", "4", "5"],
        "rating": [5, 5, 1, 4, 3, 2],
        "is_recommended": [np.nan, np.nan, np.nan, 1.0, np.nan, np.nan],
        "submission_time": ["2023-01-01"] * 6,
        "review_text": ["great serum, love it", "great serum, love it", "short", "same text everywhere",
                        "same text everywhere", "broke me out badly"],
        "review_title": [""] * 6,
        "skin_type": ["dry", "dry", "oily", "notSureST", "", "combination"],
        "product_id": ["P1", "P1", "P1", "P2", "P3", "P2"],
    })
    df, steps = clean.clean_reviews(raw)
    assert steps == {"raw": 6, "text_10_plus": 5, "no_exact_duplicates": 4, "no_repeated_texts": 2}
    assert set(df["review_text"]) == {"great serum, love it", "broke me out badly"}
    assert df.loc[df["rating"] == 2, "is_recommended"].item() == 0


def test_parse_ingredients_from_product_info_format():
    raw = "['Serum:', 'Water/Aqua/Eau, Glycerin, 1,2-Hexanediol (preservative), Alcohol Denat.', 'Cream:', 'Aqua, Glycerin']"
    assert clean.parse_ingredients(raw) == ["1,2-hexanediol", "alcohol denat", "glycerin", "water"]
    assert clean.parse_ingredients(float("nan")) == []


# --- жалобы ----------------------------------------------------------------

def test_reaction_dictionary():
    hits = ["i broke out everywhere", "my face was burning", "instant rash", "itchy and red bumps"]
    misses = ["great for my dry skin", "so moisturizing and smooth", "perfect for oily skin"]
    assert all(complaints.REACTION.search(t) for t in hits)
    assert not any(complaints.REACTION.search(t) for t in misses)


def test_original_lexicon_flags_praise():
    lexicon = pd.read_csv(ROOT / "results/r-original/lexicon.csv")["term"].dropna().tolist()
    f = complaints.flag_reviews(pd.Series(["love it, perfect for my dry skin", "caused irritation on my pimples"]),
                                lexicon)
    assert f["original_lexicon"].tolist() == [True, False]


def test_candidate_words_rank_negative_words_first():
    neg = Counter({"refund": 50, "love": 5, "skin": 100})
    pos = Counter({"refund": 2, "love": 200, "skin": 100})
    cand = complaints.candidate_words(neg, pos, min_total=1)
    assert cand["stem"].tolist() == ["refund", "skin", "love"]


# --- статистика ------------------------------------------------------------

def test_bh_adjust():
    p = pd.Series([0.001, 0.04, 0.03, 0.5, 0.9])
    q = stats.bh_adjust(p)
    assert (q >= p).all() and (q <= 1).all()
    assert q[p.sort_values().index].is_monotonic_increasing


def test_mann_whitney():
    rng = np.random.default_rng(0)
    a = pd.Series(rng.normal(0, 1, 300))
    assert stats.mann_whitney_p(a, pd.Series(rng.normal(0.5, 1, 300))) < 1e-4
    assert stats.mann_whitney_p(a, pd.Series(rng.normal(0, 1, 300))) > 0.01


def test_pmi_independent_is_zero_and_associated_positive():
    pairs = {("a", "x"): 10, ("b", "x"): 75}
    t = stats.pmi_table(pairs, {"a": 100, "b": 100}, {"x": 100}, total=400, min_pair=1)
    assert t.set_index("ingredient").loc["b", "pmi"] > 0 > t.set_index("ingredient").loc["a", "pmi"]
    t0 = stats.pmi_table({("a", "x"): 25}, {"a": 100}, {"x": 100}, total=400, min_pair=1)
    assert t0["pmi"].item() == pytest.approx(0)


def _synthetic(tmp_path):
    rng = np.random.default_rng(1)
    prods, rows = [], []
    for i in range(160):
        bad = i < 50
        prods.append({"product_id": f"P{i}", "brand_name": f"B{i % 20}",
                      "ings": ["glycerin"] + (["badstuff"] if bad else ["goodstuff"])})
        for j in range(80):
            reaction = rng.random() < (0.5 if bad else 0.1)
            rating = 1 if rng.random() < 0.3 else 5
            txt = "it broke me out, refund please" if reaction else "lovely texture, nice"
            rows.append({"author_id": f"{i}-{j}", "rating": rating, "review_text": txt, "product_id": f"P{i}",
                         "skin_type_clean": ["dry", "oily"][j % 2], "review_length": len(txt)})
    (tmp_path / "proc").mkdir()
    r = pd.DataFrame(rows)
    r.iloc[:6000].reset_index(drop=True).to_pickle(tmp_path / "proc/reviews_000.pkl")
    r.iloc[6000:].reset_index(drop=True).to_pickle(tmp_path / "proc/reviews_001.pkl")
    pd.DataFrame(prods).to_pickle(tmp_path / "proc/products.pkl")


def test_pipeline_end_to_end(tmp_path):
    _synthetic(tmp_path)
    lex = ROOT / "results/r-original/lexicon.csv"
    assert pipeline.analyze(tmp_path / "proc", tmp_path / "out", lex, budget=-1) is None  # порционный режим
    s = pipeline.analyze(tmp_path / "proc", tmp_path / "out", lex)
    assert s["significant_q05"][0] in {"badstuff", "goodstuff"}
    tests = pd.read_csv(tmp_path / "out/ingredient_tests.csv").set_index("ingredient")
    assert tests.loc["badstuff", "ratio_means"] > 1.5 and tests.loc["badstuff", "q"] < 0.001
    for f in ["candidate_words.csv", "ingredient_raw_counts.csv", "ingredient_word_pmi.csv", "summary.json"]:
        assert (tmp_path / "out" / f).exists()
    assert s["reviews"] == 160 * 80
    from sephora_reviews import figures
    figures.build(tmp_path / "out", tmp_path / "fig")
    assert len(list((tmp_path / "fig").glob("*.png"))) == 7


# --- сохранённые результаты совпадают с README ------------------------------

def test_saved_results_match_readme():
    res = pd.read_csv(ROOT / "results/ingredient_tests.csv").set_index("ingredient")
    for name in ["glycerin", "butylene glycol", "alcohol", "alcohol denat", "bht", "silica", "fragrance"]:
        assert res.loc[name, "q"] > 0.3
    assert (res["q"] < 0.05).sum() <= 10
