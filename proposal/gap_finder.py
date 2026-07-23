"""
Module 4: Research Gap Finder.

Given a set of retrieved literature papers (from literature.py) and the
user's own research idea, this module identifies candidate research gaps.

Approach: it extracts keywords from the retrieved abstracts, compares them
against the keywords/objectives the researcher supplied, and surfaces
limitation phrases commonly present in abstracts (e.g. "however", "limited",
"do not", "under-addressed") combined with keyword-set differencing. This is
a rule-based NLP technique; if an LLM API key is configured
(settings.LLM_API_KEY), the same context is instead passed to the LLM for a
more natural-language gap statement (see generator.py for the shared LLM
client).
"""
import re

from django.conf import settings

LIMITATION_MARKERS = [
    'however', 'limited', 'limitation', 'do not', 'does not', "doesn't",
    'under-addressed', 'under addressed', 'remains a bottleneck', 'open challenge',
    'open challenges', 'reduced accuracy', 'flag bias', 'bias against', 'ignore',
    'ignored', 'lack of', 'scarcity', 'gap', 'poor illumination', 'drops significantly',
    'noted', 'note that',
]


def _extract_limitation_sentences(abstract: str):
    sentences = re.split(r'(?<=[.!?])\s+', abstract)
    hits = []
    for s in sentences:
        low = s.lower()
        if any(marker in low for marker in LIMITATION_MARKERS):
            hits.append(s.strip())
    return hits


def find_research_gaps(research, retrieved_papers):
    """
    research: a proposal.models.Research instance
    retrieved_papers: list of {'paper': LiteraturePaper, 'score': float}
    Returns: (gap_text: str, source_paper_ids: list[int])
    """
    if getattr(settings, 'LLM_API_KEY', ''):
        from .generator import llm_find_gap
        try:
            return llm_find_gap(research, retrieved_papers)
        except Exception:
            pass  # fall through to rule-based approach

    limitation_snippets = []
    source_ids = []
    for item in retrieved_papers:
        paper = item['paper']
        hits = _extract_limitation_sentences(paper.abstract)
        if hits:
            limitation_snippets.append((paper, hits[0]))
            source_ids.append(paper.id)

    user_keywords = set(k.lower() for k in research.keyword_list())
    lines = []
    lines.append(
        f"Based on {len(retrieved_papers)} related studies retrieved for "
        f"\"{research.title}\", the following gaps were identified:\n"
    )

    if limitation_snippets:
        for i, (paper, snippet) in enumerate(limitation_snippets[:4], start=1):
            lines.append(
                f"{i}. Existing work such as \"{paper.title}\" ({paper.year}) reports: "
                f"\"{snippet}\" — this remains unresolved and is directly relevant to the "
                f"proposed problem statement."
            )
    else:
        lines.append(
            "1. The retrieved literature covers the general domain but does not "
            "specifically address the combination of factors described in the "
            "problem statement below, suggesting an opportunity for novel work."
        )

    covered_keywords = set()
    for item in retrieved_papers:
        covered_keywords.update(item['paper'].title.lower().split())
    missing = [k for k in user_keywords if k not in covered_keywords]
    if missing:
        lines.append(
            f"{len(limitation_snippets) + 1 if limitation_snippets else 2}. The retrieved "
            f"corpus shows limited direct coverage of the following aspects central to this "
            f"proposal: {', '.join(sorted(missing))}. Addressing these explicitly would "
            f"differentiate the proposed research from prior work."
        )

    return "\n\n".join(lines), source_ids
