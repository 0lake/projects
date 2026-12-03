"""Токенизация, стоп-слова и стемминг. Повторяет tidytext + stopwords('en') + SnowballC::wordStem из R."""
from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from typing import Iterable

import snowballstemmer

# Список Snowball, тот же, что stopwords::stopwords("en") в R (175 слов).
STOPWORDS = frozenset("""
i me my myself we our ours ourselves you your yours yourself yourselves he him his himself she her hers
herself it its itself they them their theirs themselves what which who whom this that these those am is
are was were be been being have has had having do does did doing would should could ought i'm you're
he's she's it's we're they're i've you've we've they've i'd you'd he'd she'd we'd they'd i'll you'll
he'll she'll we'll they'll isn't aren't wasn't weren't hasn't haven't hadn't doesn't don't didn't won't
wouldn't shan't shouldn't can't cannot couldn't mustn't let's that's who's what's here's there's when's
where's why's how's a an the and but if or because as until while of at by for with about against
between into through during before after above below to from up down in out on off over under again
further then once here there when where why how all any both each few more most other some such no nor
not only own same so than too very
""".split())

TOKEN = re.compile(r"[a-z]+(?:['’][a-z]+)*")
_STEMMER = snowballstemmer.stemmer("porter")  # wordStem() в R по умолчанию тоже porter


@lru_cache(maxsize=500_000)
def stem(word: str) -> str:
    return _STEMMER.stemWord(word)


def tokens(text: str) -> list[str]:
    """Слова в нижнем регистре без цифр, апостроф внутри слова сохраняется (как unnest_tokens)."""
    return TOKEN.findall(str(text).lower().replace("’", "'"))


def content_stems(text: str) -> list[str]:
    return [stem(t) for t in tokens(text) if t not in STOPWORDS]


def count_stems(texts: Iterable[str]) -> Counter:
    c: Counter = Counter()
    for t in texts:
        c.update(content_stems(t))
    return c
