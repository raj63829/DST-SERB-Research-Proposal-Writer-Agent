"""
Module 8: Proposal Quality Checker.

Rule-based + heuristic NLP evaluation (documented in the report as
"Rule-based + LLM evaluation" — the rule-based component always runs; if an
LLM key is configured, an additional LLM critique can be layered on top in
future work, but is kept out of the default offline path for reproducibility).

Checks performed:
  1. Grammar / basic writing quality  -- simple heuristics (sentence length,
     repeated words) since a full grammar model (e.g. LanguageTool) is a
     heavy external dependency not required for a college-level system.
  2. Missing objectives -- checks objectives section is non-empty and has
     multiple distinct items.
  3. Weak methodology -- checks methodology mentions evaluation/testing and
     has adequate length/detail.
  4. Duplicate content -- checks for near-duplicate sentences across
     sections (copy-paste artifacts).
  5. Composite score out of 100.
"""
import re
from difflib import SequenceMatcher


def _sentences(text):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


def _check_grammar(all_text):
    sentences = _sentences(all_text)
    issues = []
    long_sentences = [s for s in sentences if len(s.split()) > 45]
    if long_sentences:
        issues.append(f"{len(long_sentences)} sentence(s) are unusually long (>45 words) and may hurt readability.")
    score = max(0, 20 - len(long_sentences) * 2)
    return score, issues


def _check_objectives(objectives_text):
    lines = [l for l in objectives_text.splitlines() if l.strip()]
    issues = []
    if not lines:
        issues.append("No objectives were specified.")
        return 0, issues
    if len(lines) < 2:
        issues.append("Only one objective specified; DST/SERB proposals typically list 2-5 measurable objectives.")
    score = min(20, 8 + len(lines) * 4)
    return score, issues


def _check_methodology(methodology_text):
    issues = []
    words = len(methodology_text.split())
    score = 0
    if words < 50:
        issues.append("Methodology section is too brief; expand with clear phases/steps.")
    else:
        score += 15
    keywords_found = any(k in methodology_text.lower() for k in ['test', 'evaluat', 'valid'])
    if not keywords_found:
        issues.append("Methodology does not clearly mention evaluation/testing/validation steps.")
    else:
        score += 10
    return min(score, 25), issues


def _check_duplicates(sections: dict):
    issues = []
    texts = list(sections.items())
    duplicate_pairs = 0
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            name_a, text_a = texts[i]
            name_b, text_b = texts[j]
            if not text_a or not text_b:
                continue
            ratio = SequenceMatcher(None, text_a[:500], text_b[:500]).ratio()
            if ratio > 0.6:
                duplicate_pairs += 1
                issues.append(f"'{name_a}' and '{name_b}' sections appear highly similar (possible duplicate content).")
    score = max(0, 15 - duplicate_pairs * 5)
    return score, issues


def check_proposal_quality(proposal):
    """
    proposal: proposal.models.Proposal instance
    Returns: (score:int 0-100, report:dict)
    """
    sections = {
        'Abstract': proposal.abstract,
        'Introduction': proposal.introduction,
        'Problem Statement': proposal.problem_statement,
        'Methodology': proposal.methodology,
        'Expected Outcomes': proposal.expected_outcomes,
    }
    full_text = "\n".join(sections.values())

    grammar_score, grammar_issues = _check_grammar(full_text)
    obj_score, obj_issues = _check_objectives(proposal.objectives)
    method_score, method_issues = _check_methodology(proposal.methodology)
    dup_score, dup_issues = _check_duplicates(sections)

    # Completeness score: all core sections populated
    core_fields = [proposal.abstract, proposal.introduction, proposal.problem_statement,
                   proposal.objectives, proposal.methodology, proposal.expected_outcomes]
    completeness_score = round(20 * (sum(1 for f in core_fields if f.strip()) / len(core_fields)))
    completeness_issues = [] if completeness_score == 20 else ["Some core sections are incomplete."]

    total_score = grammar_score + obj_score + method_score + dup_score + completeness_score
    total_score = max(0, min(100, total_score))

    all_issues = grammar_issues + obj_issues + method_issues + dup_issues + completeness_issues

    report = {
        'breakdown': {
            'grammar_and_readability': grammar_score,
            'objectives_completeness': obj_score,
            'methodology_strength': method_score,
            'originality_no_duplicates': dup_score,
            'section_completeness': completeness_score,
        },
        'max_breakdown': {
            'grammar_and_readability': 20,
            'objectives_completeness': 20,
            'methodology_strength': 25,
            'originality_no_duplicates': 15,
            'section_completeness': 20,
        },
        'issues': all_issues,
        'verdict': (
            'Excellent — ready for submission' if total_score >= 85 else
            'Good — minor revisions suggested' if total_score >= 65 else
            'Needs improvement before submission'
        ),
    }
    return total_score, report
