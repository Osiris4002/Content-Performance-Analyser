
import math
import re
import hashlib
from collections import Counter
from typing import Dict, List, Tuple

import numpy as np

def get_basic_text_stats(text: str) -> Dict:
    words = tokenize(text)
    sentences = split_sentences(text)
    unique = set(w.lower() for w in words)
    return {
        "char_count": len(text),
        "word_count": len(words),
        "sentence_count": max(1, len(sentences)),
        "unique_words": len(unique),
        "lexical_diversity": (len(unique) / max(1, len(words))) if words else 0.0
    }

def tokenize(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9']+", text)

def split_sentences(text: str) -> List[str]:
    return re.split(r"[.!?]+", text)

def keyword_stats(text: str, top_k: int = 50) -> Dict:
    words = [w.lower() for w in tokenize(text) if len(w) > 2]
    total = len(words)
    if total == 0:
        return {"top_terms": [], "df": None}
    freq = Counter(words)
    top_terms = freq.most_common(top_k)
    # Construct a DataFrame lazily to avoid hard dependency if Streamlit runs without pandas,
    # but pandas is in requirements.
    import pandas as pd
    rows = []
    for term, count in top_terms:
        density = 100.0 * count / total
        rows.append({"term": term, "count": count, "density_%": round(density, 2)})
    df = pd.DataFrame(rows).sort_values(by="count", ascending=False).reset_index(drop=True)
    return {"top_terms": top_terms, "df": df, "total_tokens": total}

def readability_scores(text: str) -> Dict:
    """
    Compute Flesch Reading Ease and FK Grade using standard formulas.
    We implement lightweight syllable estimation to avoid external dependencies.
    """
    words = tokenize(text)
    sentences = [s for s in split_sentences(text) if s.strip()]
    syllables = sum(estimate_syllables(w) for w in words)
    W = max(1, len(words))
    S = max(1, len(sentences))
    syl_per_word = syllables / W

    # Flesch Reading Ease (English approximation)
    fre = 206.835 - 1.015*(W/S) - 84.6*(syl_per_word)
    # Normalize FRE to 0-100
    fre_norm = max(0.0, min(100.0, (fre + 50) * (100/200)))  # Map approx [-50,150] to [0,100]

    # Flesch-Kincaid Grade
    fk = 0.39*(W/S) + 11.8*(syl_per_word) - 15.59

    return {
        "words": W, "sentences": S, "syllables": syllables,
        "avg_words_per_sentence": W/S,
        "avg_syllables_per_word": syl_per_word,
        "flesch_reading_ease": fre,
        "flesch_reading_ease_score_norm": fre_norm,
        "flesch_kincaid_grade": fk
    }

def estimate_syllables(word: str) -> int:
    word = word.lower()
    vowels = "aeiouy"
    count = 0
    prev_vowel = False
    for c in word:
        is_vowel = c in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)

def sentiment_score(text: str) -> Dict:
    """
    Lightweight sentiment proxy: polarity via a small lexicon.
    Avoids heavy downloads.
    """
    pos_words = set(["good","great","excellent","positive","benefit","love","like","success","fast","easy","win","best"])
    neg_words = set(["bad","poor","terrible","negative","hate","dislike","fail","slow","hard","worst","problem"])
    tokens = [w.lower() for w in tokenize(text)]
    pos = sum(1 for w in tokens if w in pos_words)
    neg = sum(1 for w in tokens if w in neg_words)
    total = max(1, len(tokens))
    polarity = (pos - neg) / total
    return {"pos_hits": pos, "neg_hits": neg, "polarity": polarity}

def text_fingerprint(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()
