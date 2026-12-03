"""Статистический анализ поведения пользователей KION.

Каждая строка данных: одно взаимодействие пользователя с контентом (фильмом или сериалом)
с суммарной длительностью просмотра, демографией пользователя и описанием контента.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

AGE_ORDER = ["age_18_24", "age_25_34", "age_35_44", "age_45_54", "age_55_64", "age_65_inf"]
INCOME_ORDER = ["income_0_20", "income_20_40", "income_40_60", "income_60_90", "income_90_150", "income_150_inf"]
COLUMNS = ["user_id", "item_id", "total_dur", "watched_pct", "content_type", "rating_kp", "age", "income", "sex",
           "kids_flg", "release_year", "genres"]


def load(path: Path) -> pd.DataFrame:
    """Читает task_data.xlsx (или csv) и приводит категории к единому виду."""
    df = pd.read_excel(path) if path.suffix in {".xlsx", ".xls"} else pd.read_csv(path)
    df = df[[c for c in COLUMNS if c in df.columns]].copy()
    for col in ["content_type", "age", "income", "sex"]:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)
    # 0 на Кинопоиске означает «рейтинга нет», а не нулевую оценку
    df["rating_kp"] = df["rating_kp"].where(df["rating_kp"] > 0)
    return df


@dataclass
class TestResult:
    task: str
    question: str
    test: str
    n: int
    statistic: float
    p_value: float
    effect_name: str
    effect: float
    effect_label: str
    verdict: str


def effect_label(name: str, value: float) -> str:
    """Словесная оценка размера эффекта по общепринятым порогам (Cohen, Tomczak)."""
    v = abs(value)
    cuts = {"epsilon²": (0.01, 0.06, 0.14), "rank-biserial r": (0.1, 0.3, 0.5),
            "Spearman ρ": (0.1, 0.3, 0.5), "Cramér's V": (0.1, 0.3, 0.5)}[name]
    return "пренебрежимо мал" if v < cuts[0] else "мал" if v < cuts[1] else "средний" if v < cuts[2] else "большой"


def _verdict(p: float, label: str) -> str:
    if p >= 0.05:
        return "различий не найдено"
    return "значимо, но эффект " + label


def describe(df: pd.DataFrame) -> dict:
    dur = df["total_dur"]
    rating = df["rating_kp"].dropna()
    demo = {}
    for col, order in (("age", AGE_ORDER), ("income", INCOME_ORDER), ("sex", ["Ж", "М"])):
        vc = df[col].value_counts().reindex(order).fillna(0).astype(int)
        demo[col] = {"counts": vc.to_dict(), "share": (vc / vc.sum()).round(4).to_dict(),
                     "missing_share": round(float(df[col].isna().mean()), 4)}
    return {
        "rows": int(len(df)), "users": int(df["user_id"].nunique()), "items": int(df["item_id"].nunique()),
        "content_type": df["content_type"].value_counts().to_dict(),
        "total_dur": {"mean": float(dur.mean()), "median": float(dur.median()), "mode": int(dur.mode().iloc[0]),
                      "q1": float(dur.quantile(.25)), "q3": float(dur.quantile(.75)), "max": int(dur.max()),
                      "skew": float(stats.skew(dur)), "share_under_60s": round(float((dur < 60).mean()), 4)},
        "total_dur_by_type": df.groupby("content_type")["total_dur"].median().to_dict(),
        "rating_kp": {"n": int(len(rating)), "mean": float(rating.mean()), "median": float(rating.median()),
                      "sd": float(rating.std()), "min": float(rating.min()), "max": float(rating.max())},
        "demographics": demo,
    }


def income_vs_duration(df: pd.DataFrame) -> tuple[TestResult, pd.DataFrame]:
    """Задание 2. Отличается ли длительность просмотра между группами дохода (Краскел-Уоллис)."""
    d = df[(df["total_dur"] > 0) & df["income"].notna() & (df["income"] != "income_150_inf")]
    groups = [g["total_dur"].to_numpy() for _, g in d.groupby("income")]
    h, p = stats.kruskal(*groups)
    k, n = len(groups), len(d)
    eps2 = (h - k + 1) / (n - k)
    table = (d.groupby("income")["total_dur"].agg(n="size", median="median", mean="mean")
             .reindex(INCOME_ORDER[:-1]).reset_index())
    lab = effect_label("epsilon²", eps2)
    return TestResult("2", "Длительность просмотра и доход", "Краскел-Уоллис", n, h, p, "epsilon²", eps2, lab,
                      _verdict(p, lab)), table


def sex_vs_duration(df: pd.DataFrame) -> tuple[TestResult, pd.DataFrame]:
    """Задание 3. Длительность просмотра у мужчин и женщин (Манн-Уитни), в целом и внутри типа контента."""
    d = df[df["sex"].isin(["М", "Ж"])]

    def mw(sub: pd.DataFrame):
        m, w = sub.loc[sub["sex"] == "М", "total_dur"], sub.loc[sub["sex"] == "Ж", "total_dur"]
        u, p = stats.mannwhitneyu(w, m, alternative="two-sided")
        r = 2 * u / (len(w) * len(m)) - 1   # rank-biserial: > 0, если у женщин длительность выше
        return u, p, r, len(sub), w.median(), m.median()

    u, p, r, n, _, _ = mw(d)
    rows = []
    for name, sub in [("все", d)] + list(d.groupby("content_type")):
        uu, pp, rr, nn, mw_, mm = mw(sub)
        rows.append({"content_type": name, "n": nn, "median_women": mw_, "median_men": mm, "p_value": pp,
                     "rank_biserial": rr})
    lab = effect_label("rank-biserial r", r)
    return TestResult("3", "Длительность просмотра у мужчин и женщин", "Манн-Уитни", n, u, p, "rank-biserial r",
                      r, lab, _verdict(p, lab)), pd.DataFrame(rows)


def rating_vs_duration(df: pd.DataFrame) -> tuple[TestResult, pd.DataFrame]:
    """Задание 4. Связь рейтинга Кинопоиска и длительности просмотра (Спирмен)."""
    d = df[df["rating_kp"].notna() & (df["total_dur"] > 0)]
    rho, p = stats.spearmanr(d["rating_kp"], d["total_dur"])
    bins = pd.cut(d["rating_kp"], [0, 5, 6, 6.5, 7, 7.5, 8, 10])
    table = d.groupby(bins, observed=True)["total_dur"].agg(n="size", median="median").reset_index()
    table["rating_kp"] = table["rating_kp"].astype(str)
    lab = effect_label("Spearman ρ", rho)
    return TestResult("4", "Рейтинг Кинопоиска и длительность просмотра", "Спирмен", len(d), rho, p, "Spearman ρ",
                      rho, lab, _verdict(p, lab)), table


def _chi2(table: pd.DataFrame) -> tuple[float, float, float, pd.DataFrame]:
    chi2, p, dof, expected = stats.chi2_contingency(table.to_numpy(), correction=table.shape == (2, 2))
    n = table.to_numpy().sum()
    v = np.sqrt(chi2 / (n * (min(table.shape) - 1)))
    resid = (table - expected) / np.sqrt(expected)
    return chi2, p, v, resid


def sex_vs_content(df: pd.DataFrame) -> tuple[TestResult, pd.DataFrame]:
    """Задание 5. Связан ли пол с типом контента (хи-квадрат)."""
    d = df[df["sex"].isin(["М", "Ж"]) & df["content_type"].notna()]
    tab = pd.crosstab(d["sex"], d["content_type"])
    chi2, p, v, resid = _chi2(tab)
    out = tab.copy()
    out["series_share"] = tab["series"] / tab.sum(axis=1)
    out[["resid_film", "resid_series"]] = resid[["film", "series"]].to_numpy()
    lab = effect_label("Cramér's V", v)
    return TestResult("5", "Пол и тип контента", "хи-квадрат", int(tab.to_numpy().sum()), chi2, p, "Cramér's V", v,
                      lab, _verdict(p, lab)), out.reset_index()


def income_vs_content(df: pd.DataFrame) -> tuple[TestResult, pd.DataFrame]:
    """Задание 6. Связан ли доход с типом контента (хи-квадрат)."""
    d = df[df["income"].notna() & (df["income"] != "income_150_inf") & df["content_type"].notna()]
    tab = pd.crosstab(d["income"], d["content_type"]).reindex(INCOME_ORDER[:-1])
    chi2, p, v, resid = _chi2(tab)
    out = tab.copy()
    share = tab["series"] / tab.sum(axis=1)
    se = np.sqrt(share * (1 - share) / tab.sum(axis=1))
    out["series_share"], out["ci_low"], out["ci_high"] = share, share - 1.96 * se, share + 1.96 * se
    out["resid_series"] = resid["series"].to_numpy()
    lab = effect_label("Cramér's V", v)
    return TestResult("6", "Доход и тип контента", "хи-квадрат", int(tab.to_numpy().sum()), chi2, p, "Cramér's V",
                      v, lab, _verdict(p, lab)), out.reset_index()


def content_type_vs_duration(df: pd.DataFrame) -> pd.DataFrame:
    """Дополнительно: тип контента объясняет длительность сильнее, чем демография."""
    d = df[df["content_type"].notna()]
    films, series = d.loc[d["content_type"] == "film", "total_dur"], d.loc[d["content_type"] == "series", "total_dur"]
    u, p = stats.mannwhitneyu(series, films, alternative="two-sided")
    r = 2 * u / (len(series) * len(films)) - 1
    return pd.DataFrame([{"n": len(d), "median_film": films.median(), "median_series": series.median(),
                          "p_value": p, "rank_biserial": r}])


def run_all(df: pd.DataFrame, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    summary = {"describe": describe(df)}
    results = []
    for fn, name in ((income_vs_duration, "task2_income_duration"), (sex_vs_duration, "task3_sex_duration"),
                     (rating_vs_duration, "task4_rating_duration"), (sex_vs_content, "task5_sex_content"),
                     (income_vs_content, "task6_income_content")):
        res, table = fn(df)
        table.to_csv(out / f"{name}.csv", index=False)
        results.append(asdict(res))
    ct = content_type_vs_duration(df)
    ct.to_csv(out / "extra_content_type_duration.csv", index=False)
    summary["content_type_duration"] = ct.iloc[0].to_dict()
    pd.DataFrame(results).to_csv(out / "tests_summary.csv", index=False)
    summary["tests"] = results
    hist = np.histogram(np.log10(df["total_dur"].clip(lower=1)), bins=60, range=(0, 6.6))
    summary["duration_hist"] = {"counts": hist[0].tolist(), "edges": hist[1].round(4).tolist()}
    pd.Series(summary).to_json(out / "summary.json", force_ascii=False, indent=1, default_handler=str)
    return summary
