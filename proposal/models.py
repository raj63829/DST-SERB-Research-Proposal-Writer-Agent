from django.contrib.auth.models import User
from django.db import models


class Research(models.Model):
    """Module 2: Research Idea Submission."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='research_items')
    title = models.CharField(max_length=300)
    domain = models.CharField(max_length=150)
    keywords = models.CharField(max_length=400, help_text='Comma-separated keywords')
    problem_statement = models.TextField()
    objectives = models.TextField(help_text='One objective per line')
    expected_outcome = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def keyword_list(self):
        return [k.strip() for k in self.keywords.split(',') if k.strip()]

    def objective_list(self):
        return [o.strip() for o in self.objectives.splitlines() if o.strip()]


class LiteraturePaper(models.Model):
    """
    Module 3: Literature Search corpus.
    A small, locally bundled collection of paper metadata used as the
    retrieval corpus for the RAG (Retrieval-Augmented Generation) pipeline.
    In a production system this would be populated from CrossRef/Semantic
    Scholar/IEEE Xplore APIs; for a college project a curated local dataset
    keeps the system reproducible offline.
    """
    title = models.CharField(max_length=400)
    authors = models.CharField(max_length=400)
    year = models.PositiveIntegerField()
    doi = models.CharField(max_length=150, blank=True)
    domain = models.CharField(max_length=150)
    abstract = models.TextField()

    class Meta:
        ordering = ['-year']

    def __str__(self):
        return f"{self.title} ({self.year})"


class LiteratureSearch(models.Model):
    """Stores each literature search a user performs, and the top matches (for history/reporting)."""
    research = models.ForeignKey(Research, on_delete=models.CASCADE, related_name='literature_searches')
    query = models.CharField(max_length=400)
    results = models.ManyToManyField(LiteraturePaper, through='SearchResult')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Search '{self.query}' for {self.research.title}"


class SearchResult(models.Model):
    search = models.ForeignKey(LiteratureSearch, on_delete=models.CASCADE)
    paper = models.ForeignKey(LiteraturePaper, on_delete=models.CASCADE)
    similarity_score = models.FloatField()

    class Meta:
        ordering = ['-similarity_score']


class ResearchGap(models.Model):
    """Module 4: Research Gap Finder output."""
    research = models.ForeignKey(Research, on_delete=models.CASCADE, related_name='gaps')
    gap_text = models.TextField()
    based_on_papers = models.ManyToManyField(LiteraturePaper, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Gap for {self.research.title}"


class Proposal(models.Model):
    """Module 5: Proposal Generator output + Module 6/7 budget & timeline (denormalised as JSON/text
    for simplicity, and Module 8 quality score)."""
    research = models.OneToOneField(Research, on_delete=models.CASCADE, related_name='proposal')

    abstract = models.TextField(blank=True)
    introduction = models.TextField(blank=True)
    problem_statement = models.TextField(blank=True)
    objectives = models.TextField(blank=True)
    methodology = models.TextField(blank=True)
    innovation = models.TextField(blank=True)
    expected_outcomes = models.TextField(blank=True)
    references = models.TextField(blank=True)

    # Module 6 & 7 stored as JSON for flexible line items
    budget_json = models.JSONField(default=list, blank=True)
    timeline_json = models.JSONField(default=list, blank=True)

    # Module 8: Quality Checker
    quality_score = models.PositiveIntegerField(null=True, blank=True)
    quality_report_json = models.JSONField(default=dict, blank=True)

    generated_by_llm = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Proposal: {self.research.title}"

    def total_budget(self):
        return sum(item.get('cost', 0) for item in self.budget_json)
