"""
Module 3: Literature Search / Retrieval-Augmented Generation (RAG) retriever.

Retrieves the most semantically similar papers from the local
LiteraturePaper corpus for a given query (typically the research title +
domain + keywords), using the VectorIndex (embeddings.py).
"""
from .embeddings import VectorIndex
from .models import LiteraturePaper


def _corpus_document(paper: LiteraturePaper) -> str:
    return f"{paper.title} {paper.domain} {paper.abstract}"


from .rag import perform_rag_search


def search_literature(query: str, top_k: int = 5):
    """
    Module 3: Literature Search (RAG Retrieval).
    Uses RAGRetriever from rag.py for dense/TF-IDF similarity search.
    """
    return perform_rag_search(query, top_k=top_k)

