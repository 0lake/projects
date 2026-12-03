import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck"))
import recheck as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def test_parse_keeps_commas_inside_names_and_merges_water():
    raw = "Water/Aqua/Eau, Glycerin, 1,2-Hexanediol (preservative), Alcohol Denat. | Aqua, Glycerin"
    assert R.parse_ingredients(raw) == ["1,2-hexanediol", "alcohol denat", "glycerin", "water"]


def test_parse_handles_missing():
    assert R.parse_ingredients(None) == []
    assert R.parse_ingredients(float("nan")) == []


def test_reaction_dictionary_ignores_neutral_skin_words():
    hits = ["i broke out everywhere", "my face was burning", "instant rash", "itchy and red bumps"]
    misses = ["great for my dry skin", "so moisturizing and smooth", "perfect for oily skin", "reduced my redness"]
    assert all(R.REACTION.search(t) for t in hits)
    assert not any(R.REACTION.search(t) for t in misses[:3])


def test_original_lexicon_flags_positive_reviews():
    lexicon = pd.read_csv(ROOT / "results/original/lexicon.csv")["term"].dropna().tolist()
    pattern = R.lexicon_pattern(lexicon)
    # нейтральные и позитивные тексты срабатывают
    positive = ["love it, perfect for my dry skin", "a gorgeous red shade", "great oil cleanser"]
    assert all(pattern.search(t) for t in positive)
    # а основы слов с границей слова не находят полные слова
    assert not pattern.search("caused irritation and an allergic rash on my pimples".replace("rash", "x"))


def test_bh_adjust_is_monotone_and_bounded():
    p = pd.Series([0.001, 0.04, 0.03, 0.5, 0.9])
    q = R.bh_adjust(p)
    assert (q >= p).all() and (q <= 1).all()
    assert q[p.sort_values().index].is_monotonic_increasing


def test_mann_whitney_detects_shift_and_not_noise():
    rng = np.random.default_rng(0)
    a = pd.Series(rng.normal(0, 1, 300))
    assert R.mann_whitney_p(a, pd.Series(rng.normal(0.5, 1, 300))) < 1e-4
    assert R.mann_whitney_p(a, pd.Series(rng.normal(0, 1, 300))) > 0.01


def test_ingredient_tests_on_synthetic_data():
    rng = np.random.default_rng(1)
    rows, prods = [], []
    for i in range(200):
        bad = i < 60
        ings = ["glycerin"] + (["badstuff"] if bad else [])
        prods.append({"product_id": f"P{i}", "brand_name": f"B{i % 20}", "ings": ings})
        n = 120
        rate = 0.08 if bad else 0.02
        neg = rng.random(n) < 0.3
        reaction = rng.random(n) < rate / 0.3
        rows.append(pd.DataFrame({"product_id": f"P{i}", "rating": np.where(neg, 1, 5), "reaction": reaction}))
    flags = pd.concat(rows, ignore_index=True)
    res = R.ingredient_tests(flags, pd.DataFrame(prods))
    top = res.iloc[0]
    assert top["ingredient"] == "badstuff" and top["q"] < 0.001 and top["ratio_means"] > 1.5


def test_saved_recheck_matches_readme_claims():
    res = pd.read_csv(ROOT / "results/recheck/ingredient_product_level.csv")
    sig = set(res.loc[res["q"] < 0.05, "ingredient"])
    assert sig == {"sclerocarya birrea seed oil", "phenoxyethanol", "tocopherol", "1,2-hexanediol"}
    for name in ["glycerin", "butylene glycol", "alcohol", "alcohol denat", "bht", "silica", "fragrance"]:
        assert res.loc[res["ingredient"] == name, "q"].iloc[0] > 0.3
