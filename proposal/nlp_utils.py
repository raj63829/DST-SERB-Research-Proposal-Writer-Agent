"""
NLP preprocessing utilities (Module: NLP Processing).

Implements tokenisation, stop-word removal and keyword extraction using
lightweight, dependency-free logic so the project runs without downloading
large spaCy/NLTK corpora on a lab machine. The functions are written to be
drop-in replaceable with spaCy/NLTK/KeyBERT calls (see comments) if those
packages and models are available in the deployment environment -- this is
noted explicitly in the project report as a scalability/enhancement point.
"""
import re
from collections import Counter

STOPWORDS = set("""
a an the and or but if while is are was were be been being of to in on for
with as by at from this that these those it its it's into over under
between among such not no nor so than then too very can will just should
would could may might must shall do does did doing have has had having
we you they he she i our your their his her them us
""".split())


def clean_text(text: str) -> str:
    text = re.sub(r'[^A-Za-z0-9\s\-]', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def tokenize(text: str):
    """Basic whitespace/regex tokenizer + stopword removal (mirrors spaCy/NLTK pipeline)."""
    text = clean_text(text.lower())
    tokens = [t for t in text.split() if t not in STOPWORDS and len(t) > 2]
    return tokens


def extract_keywords(text: str, top_n: int = 8):
    """
    Frequency-based keyword extraction (TF within document).
    Equivalent in purpose to a TF-IDF or KeyBERT keyword extractor,
    implemented without external model downloads for reproducibility.
    """
    tokens = tokenize(text)
    counts = Counter(tokens)
    return [word for word, _ in counts.most_common(top_n)]


def lemmatize_simple(word: str) -> str:
    """Very small rule-based lemmatizer (suffix stripping) standing in for
    spaCy/NLTK's WordNetLemmatizer for common English plural/gerund forms."""
    for suf in ('ational', 'ization', 'ing', 'edly', 'ies', 'ed', 's'):
        if word.endswith(suf) and len(word) - len(suf) > 3:
            return word[: -len(suf)]
    return word


def get_nlp_tokens(text: str):
    """
    Attempt to use spaCy or NLTK if available, falling back seamlessly
    to the lightweight tokenizer.
    """
    try:
        import nltk
        from nltk.corpus import stopwords
        from nltk.tokenize import word_tokenize
        tokens = word_tokenize(clean_text(text.lower()))
        sw = set(stopwords.words('english')).union(STOPWORDS)
        return [t for t in tokens if t not in sw and len(t) > 2]
    except Exception:
        pass

    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)
        return [token.lemma_.lower() for token in doc if not token.is_stop and token.is_alpha and len(token.text) > 2]
    except Exception:
        pass

    return tokenize(text)

