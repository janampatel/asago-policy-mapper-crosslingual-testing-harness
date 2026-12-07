"""Identify which language the mapper wrote its retrieval queries in.

Part 1 found that non-English runs usually generate English queries, and that
runs whose queries stayed in the source language agree far less with English.
Queries are short, so detection is restricted to the benchmark's languages and
uses py3langid, which is deterministic.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache

from py3langid.langid import MODEL_FILE, LanguageIdentifier


@lru_cache(maxsize=8)
def _identifier(languages: tuple[str, ...]) -> LanguageIdentifier:
    ident = LanguageIdentifier.from_model_file(MODEL_FILE, norm_probs=True)
    ident.set_languages(list(languages))
    return ident


def detect(text: str, languages: tuple[str, ...]) -> str:
    lang, _ = _identifier(tuple(sorted(languages))).classify(text)
    return str(lang)


def query_language(queries: list[str], languages: tuple[str, ...]) -> str | None:
    """Majority language of a run's queries, or ``None`` when there are none."""
    if not queries:
        return None
    counts = Counter(detect(q, languages) for q in queries)
    return counts.most_common(1)[0][0]
