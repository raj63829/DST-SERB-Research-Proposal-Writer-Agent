"""
Module: Retrieval-Augmented Generation (RAG) Pipeline (proposal/rag.py).

This module coordinates literature retrieval and context generation for the
LLM-based Research Proposal Writer Agent. It exposes the `RAGRetriever`
class which leverages `VectorIndex` (supporting FAISS / SentenceTransformers
and TF-IDF fallback) to fetch relevant research papers from the corpus and
format context snippets for proposal section generation and gap analysis.
"""

from .embeddings import VectorIndex
from .models import LiteraturePaper


class RAGRetriever:
    """Retrieval-Augmented Generation (RAG) pipeline controller."""

    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.index = VectorIndex()

    def _prepare_corpus(self):
        papers = list(LiteraturePaper.objects.all())
        if not papers:
            return [], {}
        id_text_pairs = [
            (p.id, f"{p.title} {p.domain} {p.abstract} {' '.join(p.authors.split())}")
            for p in papers
        ]
        self.index.build_index(id_text_pairs)
        paper_map = {p.id: p for p in papers}
        return papers, paper_map

    def retrieve(self, query: str, top_k: int = None):
        k = top_k or self.top_k
        papers, paper_map = self._prepare_corpus()
        if not papers:
            return []

        search_results = self.index.search(query, top_k=k)
        retrieved = []
        for pid, score in search_results:
            if pid in paper_map:
                retrieved.append({
                    'paper': paper_map[pid],
                    'score': round(score, 4),
                })
        return retrieved

    def format_llm_context(self, retrieved_papers):
        """Formats retrieved paper abstracts into structured context for LLM prompts."""
        context_snippets = []
        for i, item in enumerate(retrieved_papers, start=1):
            p = item['paper']
            snippet = (
                f"[{i}] Title: {p.title} ({p.year})\n"
                f"    Authors: {p.authors}\n"
                f"    DOI: {p.doi or 'N/A'}\n"
                f"    Abstract: {p.abstract}\n"
            )
            context_snippets.append(snippet)
        return "\n".join(context_snippets)


def perform_rag_search(query: str, top_k: int = 5):
    """Utility wrapper used across views and generator modules."""
    retriever = RAGRetriever(top_k=top_k)
    return retriever.retrieve(query)
