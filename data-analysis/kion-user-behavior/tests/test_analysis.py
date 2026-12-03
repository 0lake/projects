import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from kion_analysis import analysis as A
from kion_analysis import figures

ROOT = Path(__file__).resolve().parents[1]


def synthetic(n=4000, seed=0, women_series=0.35, men_series=0.15):
    rng = np.random.default_rng(seed)
    sex = rng.choice(["М", "Ж"], n)
    series = rng.random(n) < np.where(sex == "Ж", women_series, men_series)
    dur = np.exp(rng.normal(np.where(series, 8.6, 7.8), 1.4)).astype(int) + 1
    return pd.DataFrame({
        "user_id": np.arange(n), "item_id": rng.integers(0, 300, n), "total_dur": dur,
        "watched_pct": rng.integers(0, 100, n), "content_type": np.where(series, "series", "film"),
        "rating_kp": np.where(rng.random(n) < 0.1, 0, np.round(rng.normal(6.7, 1, n), 1)),
        "age": rng.choice(A.AGE_ORDER, n), "income": rng.choice(A.INCOME_ORDER[:-1], n), "sex": sex,
        "kids_flg": rng.integers(0, 2, n), "release_year": 2015, "genres": "драма",
    })


def test_load_treats_zero_rating_as_missing(tmp_path):
    df = synthetic(200)
    df.loc[0, "sex"] = " Ж "
    p = tmp_path / "d.csv"
    df.to_csv(p, index=False)
    out = A.load(p)
    assert out["rating_kp"].min() > 0 and out["rating_kp"].isna().sum() == (df["rating_kp"] == 0).sum()
    assert out.loc[0, "sex"] == "Ж"


def test_effect_labels():
    assert A.effect_label("Cramér's V", 0.05) == "пренебрежимо мал"
    assert A.effect_label("Spearman ρ", 0.35) == "средний"
    assert A.effect_label("epsilon²", 0.2) == "большой"


def test_sex_content_detects_built_in_association():
    res, table = A.sex_vs_content(synthetic())
    assert res.p_value < 1e-10 and 0.1 < res.effect < 0.4
    t = table.set_index("sex")
    assert t.loc["Ж", "series_share"] > t.loc["М", "series_share"]
    assert t.loc["Ж", "resid_series"] > 0 > t.loc["М", "resid_series"]


def test_no_effect_when_groups_identical():
    res, _ = A.income_vs_duration(synthetic(seed=3))
    assert res.p_value > 0.01 and res.effect < 0.01


def test_sex_duration_difference_comes_from_content_type():
    _, table = A.sex_vs_duration(synthetic(8000, seed=5))
    t = table.set_index("content_type")
    assert t.loc["все", "p_value"] < 0.01
    assert t.loc["film", "p_value"] > 0.01 and t.loc["series", "p_value"] > 0.01


def test_cramers_v_matches_formula():
    tab = pd.DataFrame([[30, 10], [10, 30]])
    chi2, p, v, _ = A._chi2(tab)
    assert v == pytest.approx(np.sqrt(chi2 / 80))


def test_run_all_and_figures(tmp_path):
    s = A.run_all(synthetic(), tmp_path / "res")
    assert len(s["tests"]) == 5
    figures.build(tmp_path / "res", tmp_path / "fig")
    assert len(list((tmp_path / "fig").glob("*.png"))) == 7


def test_saved_results_match_readme():
    tests = pd.read_csv(ROOT / "results/tests_summary.csv").set_index("task")
    assert tests.loc[2, "p_value"] > 0.05
    assert (tests.loc[[3, 4, 5, 6], "p_value"] < 0.001).all()
    assert (tests["effect"].abs() < 0.1).all()
    s = json.loads((ROOT / "results/summary.json").read_text())
    assert s["describe"]["rows"] == 15768 and s["describe"]["users"] == 15238
