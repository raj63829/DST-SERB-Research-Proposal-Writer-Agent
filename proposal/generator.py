"""
Module 5: Proposal Generator (+ LLM adapter used by gap_finder.py too).

Pluggable design:
  - generate_proposal() is the single entry point used by views.py.
  - If settings.LLM_API_KEY is configured, `_call_llm()` sends a prompt to
    the configured provider (Gemini or OpenAI-compatible /chat endpoint)
    and the response is parsed into proposal sections.
  - Otherwise, a template-based NLP generator (`_template_generate`) builds
    each section from the research idea, retrieved literature and the
    identified research gap. This keeps the whole system runnable and
    demoable without any paid API key, which matters for a college
    submission that must run on markers' machines.

Both paths return the same dict shape, so the rest of the application
(views, PDF export, quality checker) is completely independent of which
generation strategy produced the text.
"""
import json
import textwrap

from django.conf import settings

SECTION_KEYS = [
    'abstract', 'introduction', 'problem_statement', 'objectives',
    'methodology', 'innovation', 'expected_outcomes', 'references',
]


# ---------------------------------------------------------------------------
# LLM client (used only when settings.LLM_API_KEY is set)
# ---------------------------------------------------------------------------
def _call_llm(prompt: str) -> str:
    import urllib.request

    provider = settings.LLM_PROVIDER
    api_key = settings.LLM_API_KEY

    if provider == 'gemini':
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-1.5-flash:generateContent?key={api_key}"
        )
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={'Content-Type': 'application/json'}, method='POST',
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        return data['candidates'][0]['content']['parts'][0]['text']

    elif provider == 'openai':
        url = "https://api.openai.com/v1/chat/completions"
        payload = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {api_key}',
            }, method='POST',
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        return data['choices'][0]['message']['content']

    raise RuntimeError(f"Unsupported LLM_PROVIDER: {provider}")


def llm_find_gap(research, retrieved_papers):
    context = "\n".join(
        f"- {p['paper'].title} ({p['paper'].year}): {p['paper'].abstract}"
        for p in retrieved_papers
    )
    prompt = (
        "You are a research assistant. Given the research idea and related "
        "literature below, identify 2-3 concrete research gaps in 3-5 sentences.\n\n"
        f"Research idea: {research.title}\nProblem statement: {research.problem_statement}\n\n"
        f"Related literature:\n{context}"
    )
    text = _call_llm(prompt)
    ids = [p['paper'].id for p in retrieved_papers]
    return text.strip(), ids


def _llm_generate(research, gap_text, retrieved_papers):
    context = "\n".join(f"- {p['paper'].title} ({p['paper'].year})" for p in retrieved_papers)
    prompt = (
        "You are drafting a DST/SERB style Indian government research grant proposal. "
        "Return STRICT JSON only, with these exact keys: "
        f"{SECTION_KEYS}. No markdown, no commentary, just a JSON object.\n\n"
        f"Title: {research.title}\nDomain: {research.domain}\n"
        f"Keywords: {research.keywords}\nProblem statement: {research.problem_statement}\n"
        f"Objectives: {research.objectives}\nExpected outcome: {research.expected_outcome}\n"
        f"Identified research gap: {gap_text}\nRelated literature:\n{context}"
    )
    raw = _call_llm(prompt)
    cleaned = raw.strip().strip('`')
    if cleaned.lower().startswith('json'):
        cleaned = cleaned[4:]
    data = json.loads(cleaned)
    return {k: data.get(k, '') for k in SECTION_KEYS}


# ---------------------------------------------------------------------------
# Template-based generator (default, no API key required)
# ---------------------------------------------------------------------------
def _template_generate(research, gap_text, retrieved_papers):
    domain = research.domain
    title = research.title
    objectives = research.objective_list() or ['To be defined by the researcher.']
    keywords = ', '.join(research.keyword_list()) or domain

    abstract = textwrap.dedent(f"""
        This proposal presents "{title}", a research initiative in the domain of
        {domain}. The study addresses the problem that {research.problem_statement.rstrip('.')}.
        Building on a review of {len(retrieved_papers)} closely related studies, the
        project targets a clearly identified gap in existing literature and proposes
        a systematic methodology to achieve {objectives[0].lower()}. The expected
        outcome is {research.expected_outcome.rstrip('.').lower() or 'a validated, deployable solution to the stated problem'}.
    """).strip()

    introduction = textwrap.dedent(f"""
        Recent advances in {domain} have opened new opportunities for addressing
        long-standing challenges of practical and societal importance. {title} is
        motivated by the observation that {research.problem_statement.rstrip('.')}.
        The keywords central to this work — {keywords} — reflect a convergence of
        techniques that, while individually mature, have not been jointly applied
        to this specific problem in a way that resolves its core limitations.
    """).strip()

    objectives_text = "\n".join(f"{i}. {o}" for i, o in enumerate(objectives, start=1))

    methodology = textwrap.dedent(f"""
        The proposed methodology follows a phased research design:

        Phase 1 — Requirement Analysis & Literature Review: A systematic review of
        existing work in {domain} (see References) is used to finalise the technical
        approach and confirm the research gap.

        Phase 2 — Data Collection & Preprocessing: Relevant datasets are identified,
        cleaned and prepared, with NLP/feature-engineering steps applied where the
        problem involves textual or unstructured data.

        Phase 3 — Model / System Design: A solution architecture is designed to
        directly target the identified gap, incorporating {keywords} as core
        components.

        Phase 4 — Implementation: The system is implemented incrementally, with
        unit and integration testing at each stage.

        Phase 5 — Evaluation: The solution is evaluated using standard quantitative
        metrics appropriate to {domain}, and benchmarked against the baselines
        identified in the literature review.

        Phase 6 — Documentation & Dissemination: Results are documented and
        prepared for publication / reporting to the funding agency.
    """).strip()

    innovation = textwrap.dedent(f"""
        The novelty of this work lies in directly addressing the gap identified
        during the literature review: {gap_text.splitlines()[0] if gap_text else 'a specific, under-served aspect of ' + domain}.
        Unlike prior approaches, the proposed solution is designed from the outset
        to overcome this limitation rather than treating it as future work.
    """).strip()

    expected_outcomes = textwrap.dedent(f"""
        1. {research.expected_outcome or 'A working prototype/system addressing the stated problem.'}
        2. Peer-reviewed publication(s) reporting the methodology and results.
        3. A reusable dataset/codebase (where applicable) to support future research
           in {domain}.
        4. Capacity building of project personnel in {keywords}.
    """).strip()

    references_lines = []
    for item in retrieved_papers:
        p = item['paper']
        doi = f" DOI: {p.doi}" if p.doi else ""
        references_lines.append(f"{p.authors} ({p.year}). {p.title}.{doi}")
    references = "\n".join(references_lines) or "References to be finalised during literature review."

    return {
        'abstract': abstract,
        'introduction': introduction,
        'problem_statement': research.problem_statement,
        'objectives': objectives_text,
        'methodology': methodology,
        'innovation': innovation,
        'expected_outcomes': expected_outcomes,
        'references': references,
    }


def generate_proposal(research, gap_text, retrieved_papers):
    """
    Main entry point (Module 5).
    Returns (sections_dict, generated_by_llm: bool)
    """
    if getattr(settings, 'LLM_API_KEY', ''):
        try:
            return _llm_generate(research, gap_text, retrieved_papers), True
        except Exception:
            pass  # graceful fallback keeps the app usable if the API/network fails
    return _template_generate(research, gap_text, retrieved_papers), False
