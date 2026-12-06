# src/edzio/text/nlp.py: Polish text helpers (BRO-200): normalisation and lemmas (simplemma),
# fuzzy label matching (rapidfuzz), TF-IDF vectors and k-means clusters (scikit-learn).
from __future__ import annotations

import re
import unicodedata

import simplemma
from rapidfuzz import fuzz, process
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

WORD = re.compile(r"[\wąćęłńóśźż]+", re.I)


def normalise(text: str, strip_accents: bool = False) -> str:
    t = re.sub(r"\s+", " ", text.strip().lower())
    if strip_accents:
        t = "".join(c for c in unicodedata.normalize("NFKD", t.replace("ł", "l")) if not unicodedata.combining(c))
    return t


def lemmas(text: str, lang: str = "pl") -> list[str]:
    return [simplemma.lemmatize(w, lang=lang) for w in WORD.findall(normalise(text))]


def lemma_key(text: str) -> str:
    return " ".join(lemmas(text))


def best_match(label: str, choices: list[str], cutoff: float = 80.0):
    """Best fuzzy match on lemmatised labels; None under the cutoff."""
    keys = [lemma_key(c) for c in choices]
    hit = process.extractOne(lemma_key(label), keys, scorer=fuzz.token_set_ratio, score_cutoff=cutoff)
    return (choices[hit[2]], hit[1]) if hit else None


def tfidf(texts: list[str]):
    vec = TfidfVectorizer(tokenizer=lemmas, lowercase=False, token_pattern=None, ngram_range=(1, 2), min_df=1)
    return vec, vec.fit_transform(texts)


def clusters(texts: list[str], k: int, seed: int = 7) -> list[int]:
    _, X = tfidf(texts)
    k = max(1, min(k, X.shape[0]))
    return KMeans(n_clusters=k, n_init=10, random_state=seed).fit_predict(X).tolist()
