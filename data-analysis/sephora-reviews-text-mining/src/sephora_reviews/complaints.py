"""Слова-маркеры жалоб (log-odds) и разметка отзывов."""
from __future__ import annotations

import re
from collections import Counter

import numpy as np
import pandas as pd

# Узкий словарь реакции кожи: раздражение, высыпания, отёк, зуд. Нейтральных слов о типе
# кожи (dry, oily, smooth, moisturizing) здесь нет: ими описывают кожу и в похвале.
REACTION = re.compile(
    r"\b(?:irritat\w*|rash\w*|(?:broke|break(?:s|ing)?)(?: me)? out|breakouts?|hives?|"
    r"burn(?:ed|ing|s|t)?|sting(?:ing|s)?|itch(?:y|ing|ed)?|allergic|reaction|"
    r"inflam\w*|swell\w*|swollen|blister\w*|"
    r"red(?:ness)?\b(?= ?(?:and|bumps|patches|spots|skin|face)|ness)|bumps?|clogged|purg\w*)"
)

# Ключевые слова побочных эффектов из EDA (notebooks-r/01), ищутся как подстроки
SIDE_EFFECT_KEYWORDS = ["irritat", "rash", "breakout", "acne", "pimple", "redness", "sting", "burn", "itch",
                        "allergic", "reaction", "inflamm", "clog", "purging", "dryness", "tingle", "hive",
                        "swell", "blister"]

COMPLAINT_TYPES = {
    "сухость и шелушение": r"\b(?:dry(?:ness)?|dried|flak\w*|peel\w*|crack\w*|chapp\w*)\b",
    "жирность и блеск": r"\b(?:oily|greas\w*|shiny|sebum)\b",
    "акне и поры": r"\b(?:acne|pimples?|breakouts?|broke out|blackheads?|clogged|pores?)\b",
    "раздражение и аллергия": REACTION.pattern,
}


def log_ratio(a: pd.Series, b: pd.Series) -> pd.Series:
    """Как в R-блокноте: log2((a / sum a) / (b / sum b))."""
    return np.log2((a / a.sum()) / (b / b.sum()) + 1e-12)


def candidate_words(neg: Counter, pos: Counter, min_total: int = 20, top: int = 100) -> pd.DataFrame:
    """Основы слов, которые сильнее всего отличают отзывы 1-2★ от 4-5★."""
    df = pd.DataFrame({"complaint": pd.Series(neg), "non_complaint": pd.Series(pos)}).fillna(0)
    df = df[(df["complaint"] + df["non_complaint"]) > min_total]
    df["logratio"] = log_ratio(df["complaint"], df["non_complaint"])
    df = df[(df["complaint"] > 0) & (df["non_complaint"] > 0)]
    df = df.sort_values("logratio", ascending=False).head(top)
    return df.rename_axis("stem").reset_index()


def flag_reviews(text: pd.Series, original_lexicon: list[str] | None = None) -> pd.DataFrame:
    low = text.astype(str).str.lower()
    out = pd.DataFrame(index=text.index)
    out["reaction"] = low.str.contains(REACTION)
    out["side_effect_kw"] = low.str.contains("|".join(SIDE_EFFECT_KEYWORDS), regex=True)
    for name, pat in COMPLAINT_TYPES.items():
        out[name] = low.str.contains(pat, regex=True)
    if original_lexicon:
        pat = r"\b(?:" + "|".join(re.escape(t) for t in original_lexicon) + r")\b"
        out["original_lexicon"] = low.str.contains(pat, regex=True)
    return out
