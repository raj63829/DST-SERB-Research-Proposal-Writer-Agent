from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from proposal.budget import generate_budget
from proposal.charts import generate_budget_chart_bytes, generate_gantt_chart_bytes
from proposal.gap_finder import find_research_gaps
from proposal.generator import generate_proposal
from proposal.models import LiteraturePaper, Proposal, Research
from proposal.pdf_generator import build_proposal_pdf
from proposal.quality import check_proposal_quality
from proposal.rag import RAGRetriever, perform_rag_search
from proposal.timeline import generate_timeline


class ProposalAgentTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testpi', password='Password123!')
        self.research = Research.objects.create(
            user=self.user,
            title="Deep Learning for Low-Light Crop Disease Detection",
            domain="Agriculture & AI",
            keywords="CNN, Disease Detection, Agriculture, Low-Light",
            problem_statement="Plant disease detection algorithms struggle under poor lighting conditions, leading to inaccurate diagnostic outputs in open field scenarios.",
            objectives="1. Collect low-light agricultural images\n2. Design an enhanced CNN architecture\n3. Evaluate diagnostic accuracy against field baseline",
            expected_outcome="A robust crop disease detection prototype with high accuracy under variable lighting."
        )

        self.paper1 = LiteraturePaper.objects.create(
            title="Deep Convolutional Neural Networks for Plant Disease Detection",
            authors="S. Sharma, A. Kumar",
            year=2022,
            doi="10.1016/j.compag.2022.106821",
            domain="Agriculture & Deep Learning",
            abstract="Pest and crop disease detection using computer vision has advanced rapidly. However, existing studies ignore low-light images."
        )

    def test_rag_retriever(self):
        retrieved = perform_rag_search("Low-Light Crop Disease", top_k=3)
        self.assertTrue(len(retrieved) > 0)
        self.assertEqual(retrieved[0]['paper'].id, self.paper1.id)

    def test_research_gap_finder(self):
        retrieved = perform_rag_search("Low-Light Crop Disease", top_k=3)
        gap_text, paper_ids = find_research_gaps(self.research, retrieved)
        self.assertIn("low-light", gap_text.lower())
        self.assertIn(self.paper1.id, paper_ids)

    def test_proposal_generator_and_budget_timeline(self):
        retrieved = perform_rag_search("Crop Disease", top_k=3)
        sections, is_llm = generate_proposal(self.research, "Sample gap text", retrieved)
        self.assertIn('abstract', sections)
        self.assertIn('methodology', sections)

        budget = generate_budget(self.research)
        self.assertTrue(len(budget) > 0)

        timeline = generate_timeline(self.research)
        self.assertTrue(len(timeline) >= 6)

        proposal = Proposal.objects.create(
            research=self.research,
            budget_json=budget,
            timeline_json=timeline,
            **sections
        )

        score, report = check_proposal_quality(proposal)
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)
        self.assertIn('verdict', report)

    def test_pdf_generator_and_charts(self):
        budget = generate_budget(self.research)
        timeline = generate_timeline(self.research)

        b_bytes = generate_budget_chart_bytes(budget)
        self.assertTrue(len(b_bytes) > 0)

        t_bytes = generate_gantt_chart_bytes(timeline)
        self.assertTrue(len(t_bytes) > 0)

        proposal = Proposal.objects.create(
            research=self.research,
            budget_json=budget,
            timeline_json=timeline,
            abstract="Abstract content",
            introduction="Intro content",
            problem_statement=self.research.problem_statement,
            objectives=self.research.objectives,
            methodology="Methodology content",
            expected_outcomes=self.research.expected_outcome,
            quality_score=85,
        )

        pdf_bytes = build_proposal_pdf(self.research, proposal)
        self.assertTrue(len(pdf_bytes) > 0)
        self.assertTrue(pdf_bytes.startswith(b'%PDF'))

    def test_views_flow(self):
        self.client.login(username='testpi', password='Password123!')

        # Dashboard view
        response = self.client.get(reverse('proposal:dashboard'))
        self.assertEqual(response.status_code, 200)

        # Research detail view
        response = self.client.get(reverse('proposal:research_detail', args=[self.research.id]))
        self.assertEqual(response.status_code, 200)

        # Generate proposal view
        response = self.client.post(reverse('proposal:generate_proposal', args=[self.research.id]))
        self.assertEqual(response.status_code, 302)

        # PDF download view
        response = self.client.get(reverse('proposal:proposal_pdf', args=[self.research.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')

