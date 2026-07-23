from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .budget import generate_budget
from .forms import LiteratureSearchForm, ResearchForm
from .gap_finder import find_research_gaps
from .generator import generate_proposal
from .literature import search_literature
from .models import LiteratureSearch, Proposal, Research, ResearchGap, SearchResult
from .pdf_generator import build_proposal_pdf
from .quality import check_proposal_quality
from .timeline import generate_timeline


def home_view(request):
    """Public Landing Page (Screen 1 in Spec)."""
    if request.user.is_authenticated:
        return redirect('proposal:dashboard')
    return render(request, 'home.html')


@login_required
def seed_sample_ideas(request):
    """Utility view to auto-generate sample research ideas for testing."""
    samples = [
        {
            "title": "AI-Based Crop Disease Detection and Precision Agriculture in Low-Light Field Conditions",
            "domain": "Agriculture & Deep Learning",
            "keywords": "CNN, Crop Disease, Agriculture, Low-Light, Computer Vision, ResNet",
            "problem_statement": "Pest and plant disease detection algorithms using computer vision perform well in lab settings but suffer severe accuracy degradation under low-light or uncalibrated field environments.",
            "objectives": "1. Collect and annotate a field dataset of crop leaves under variable low-light conditions.\n2. Design a lightweight convolutional neural network optimized for low-contrast imagery.\n3. Evaluate diagnostic accuracy against standard benchmark datasets under field scenarios.",
            "expected_outcome": "A robust mobile application prototype for real-time crop disease identification by farmers in low-light environments."
        },
        {
            "title": "Federated Learning for Privacy-Preserving Healthcare Telemetry and Patient Monitoring",
            "domain": "Healthcare & Machine Learning",
            "keywords": "Federated Learning, IoT, Healthcare, Privacy, Telemetry, Edge Computing",
            "problem_statement": "Centralizing patient telemetry data across multiple hospital sites introduces data privacy risks, while heterogeneous clinical data distributions hinder global model convergence.",
            "objectives": "1. Implement a decentralized federated learning framework for multi-hospital telemetry.\n2. Develop local differential privacy mechanisms for edge sensor nodes.\n3. Validate diagnostic specificity on multi-site cardiovascular patient datasets.",
            "expected_outcome": "A privacy-preserving edge AI framework for collaborative real-time patient health monitoring."
        },
        {
            "title": "Graph Neural Network Anomaly Detection in Industrial SCADA Control Systems",
            "domain": "Cybersecurity & Graph AI",
            "keywords": "Graph Neural Networks, SCADA, Cybersecurity, Anomaly Detection, Industrial IoT",
            "problem_statement": "Industrial SCADA control networks face severe threats from novel payload injection attacks, where traditional signature-based intrusion detection systems fail against zero-day threats.",
            "objectives": "1. Model SCADA sensor communications as dynamic spatial-temporal graph structures.\n2. Develop a Graph Neural Network architecture for anomaly detection in industrial traffic.\n3. Benchmark detection latency and false-positive rates against baseline SCADA attack logs.",
            "expected_outcome": "An automated SCADA intrusion detection agent capable of identifying zero-day cyber threats in real time."
        }
    ]
    created_count = 0
    for s in samples:
        r, created = Research.objects.get_or_create(user=request.user, title=s['title'], defaults=s)
        if created:
            created_count += 1
            query = f"{r.title} {r.domain} {r.keywords}"
            retrieved = search_literature(query, top_k=6)
            gap_text, source_ids = find_research_gaps(r, retrieved)
            gap = ResearchGap.objects.create(research=r, gap_text=gap_text)
            if source_ids:
                gap.based_on_papers.set(source_ids)

            sections, generated_by_llm = generate_proposal(r, gap.gap_text, retrieved)
            budget = generate_budget(r)
            timeline = generate_timeline(r)

            proposal, _ = Proposal.objects.update_or_create(
                research=r,
                defaults={
                    **sections,
                    'budget_json': budget,
                    'timeline_json': timeline,
                    'generated_by_llm': generated_by_llm,
                },
            )
            score, report = check_proposal_quality(proposal)
            proposal.quality_score = score
            proposal.quality_report_json = report
            proposal.save()

    if created_count > 0:
        messages.success(request, f"Successfully created {created_count} sample research proposals for quick testing!")
    else:
        messages.info(request, "Sample research proposals are already loaded in your account.")
    return redirect('proposal:dashboard')


@login_required
def dashboard(request):
    """Module 1: User Dashboard (main landing page after login)."""
    research_items = Research.objects.filter(user=request.user)
    proposals = Proposal.objects.filter(research__user=request.user)
    context = {
        'research_count': research_items.count(),
        'proposal_count': proposals.count(),
        'avg_quality': (
            round(sum(p.quality_score or 0 for p in proposals) / proposals.count())
            if proposals.count() else None
        ),
        'recent_research': research_items.order_by('-created_at')[:5],
    }
    return render(request, 'proposal/dashboard.html', context)




@login_required
def research_list(request):
    """Module 2 (list/history view)."""
    research_items = Research.objects.filter(user=request.user)
    return render(request, 'proposal/research_list.html', {'research_items': research_items})


@login_required
def research_create(request):
    """Module 2: Research Idea Submission."""
    if request.method == 'POST':
        form = ResearchForm(request.POST)
        if form.is_valid():
            research = form.save(commit=False)
            research.user = request.user
            research.save()
            messages.success(request, 'Research idea submitted. Next, search the literature.')
            return redirect('proposal:literature_search', research_id=research.id)
    else:
        form = ResearchForm()
    return render(request, 'proposal/research_form.html', {'form': form})


@login_required
def research_detail(request, research_id):
    research = get_object_or_404(Research, id=research_id, user=request.user)
    proposal = getattr(research, 'proposal', None)
    gaps = research.gaps.order_by('-created_at')
    searches = research.literature_searches.order_by('-created_at')
    return render(request, 'proposal/research_detail.html', {
        'research': research, 'proposal': proposal, 'gaps': gaps, 'searches': searches,
    })


@login_required
def literature_search_view(request, research_id):
    """Module 3: Literature Search (RAG retrieval)."""
    research = get_object_or_404(Research, id=research_id, user=request.user)
    results = []
    query = f"{research.title} {research.domain} {research.keywords}"

    if request.method == 'POST':
        form = LiteratureSearchForm(request.POST)
        if form.is_valid():
            query = form.cleaned_data['query']
    else:
        form = LiteratureSearchForm(initial={'query': query})

    results = search_literature(query, top_k=6)

    if request.method == 'POST' and results:
        search_record = LiteratureSearch.objects.create(research=research, query=query)
        for r in results:
            SearchResult.objects.create(search=search_record, paper=r['paper'], similarity_score=r['score'])
        messages.success(request, f"Found {len(results)} related papers.")

    return render(request, 'proposal/literature_search.html', {
        'research': research, 'form': form, 'results': results, 'query': query,
    })


@login_required
def find_gap_view(request, research_id):
    """Module 4: Research Gap Finder."""
    research = get_object_or_404(Research, id=research_id, user=request.user)
    query = f"{research.title} {research.domain} {research.keywords}"
    retrieved = search_literature(query, top_k=6)

    gap_text, source_ids = find_research_gaps(research, retrieved)
    gap = ResearchGap.objects.create(research=research, gap_text=gap_text)
    if source_ids:
        gap.based_on_papers.set(source_ids)

    messages.success(request, 'Research gap analysis complete.')
    return render(request, 'proposal/gap_result.html', {'research': research, 'gap': gap, 'retrieved': retrieved})


@login_required
def generate_proposal_view(request, research_id):
    """
    Module 5, 6, 7: Orchestrates Proposal Generator + Budget Generator +
    Timeline Generator into a single Proposal record.
    """
    research = get_object_or_404(Research, id=research_id, user=request.user)

    query = f"{research.title} {research.domain} {research.keywords}"
    retrieved = search_literature(query, top_k=6)

    latest_gap = research.gaps.order_by('-created_at').first()
    if not latest_gap:
        gap_text, source_ids = find_research_gaps(research, retrieved)
        latest_gap = ResearchGap.objects.create(research=research, gap_text=gap_text)
        if source_ids:
            latest_gap.based_on_papers.set(source_ids)

    sections, generated_by_llm = generate_proposal(research, latest_gap.gap_text, retrieved)
    budget = generate_budget(research)
    timeline = generate_timeline(research)

    proposal, _ = Proposal.objects.update_or_create(
        research=research,
        defaults={
            **sections,
            'budget_json': budget,
            'timeline_json': timeline,
            'generated_by_llm': generated_by_llm,
        },
    )

    score, report = check_proposal_quality(proposal)
    proposal.quality_score = score
    proposal.quality_report_json = report
    proposal.save()

    messages.success(request, 'Proposal generated successfully.')
    return redirect('proposal:proposal_detail', research_id=research.id)


@login_required
def proposal_detail(request, research_id):
    research = get_object_or_404(Research, id=research_id, user=request.user)
    proposal = get_object_or_404(Proposal, research=research)
    return render(request, 'proposal/proposal_detail.html', {'research': research, 'proposal': proposal})


@login_required
def proposal_pdf(request, research_id):
    """Module 9: PDF Generator."""
    research = get_object_or_404(Research, id=research_id, user=request.user)
    proposal = get_object_or_404(Proposal, research=research)
    pdf_bytes = build_proposal_pdf(research, proposal)
    filename = f"{research.title[:50].replace(' ', '_')}_proposal.pdf"
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


@login_required
def recheck_quality(request, research_id):
    """Module 8: Re-run the Proposal Quality Checker (e.g. after manual edits)."""
    research = get_object_or_404(Research, id=research_id, user=request.user)
    proposal = get_object_or_404(Proposal, research=research)
    score, report = check_proposal_quality(proposal)
    proposal.quality_score = score
    proposal.quality_report_json = report
    proposal.save()
    messages.info(request, f'Quality re-checked: {score}/100')
    return redirect('proposal:proposal_detail', research_id=research.id)
