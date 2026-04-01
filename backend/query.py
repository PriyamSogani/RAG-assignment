"""
step 2-4: Retrieval -> Augmentation -> Generation
Given a user question:
  A. Loads the persisted FAISS vector index
  B. Retrieves the top-k most relevant document chunks
  C. Constructs a grounded prompt
  D. Returns the answer along with source references
"""

from __future__ import annotations
from langchain_community.vectorstores import FAISS
from huggingface_hub import InferenceClient
from indexing import get_embeddings
from utils import FAISS_INDEX_PATH, TOP_K

import os
from typing import List, Dict, Any


# LLM configuration
# Models to try in order (first available one is used)
LLM_MODELS = [
    "mistralai/Mistral-7B-Instruct-v0.3",
    "mistralai/Mistral-7B-Instruct-v0.2",
    "HuggingFaceH4/zephyr-7b-beta",
    "google/gemma-2-2b-it",
]


HF_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN", os.getenv("HF_TOKEN", ""))


def _build_prompt(question: str, context_chunks: List[str]) -> str:
    """Build a grounded RAG prompt from retrieved context."""
    context = "\n\n---\n\n".join(context_chunks)
    return (
        "You are a helpful assistant. Answer the user's question using ONLY "
        "the provided context. If the context does not contain enough "
        "information to answer, say 'I don't have enough information to "
        "answer this question based on the uploaded documents.'\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n\n"
        "Answer:"
    )


def _extract_sources(docs) -> List[Dict[str, Any]]:
    """Pull source metadata from retrieved documents."""
    sources = []
    seen = set()
    for doc in docs:
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "n/a")
        key = f"{source}::{page}"
        if key not in seen:
            seen.add(key)
            sources.append({"document": source, "page": page})
    return sources


def _generate_answer(prompt: str) -> str:
    """Call HuggingFace Inference API with automatic fallback across models."""
    client = InferenceClient(token=HF_TOKEN)

    messages = [{"role": "user", "content": prompt}]

    errors = []
    for model_id in LLM_MODELS:
        try:
            response = client.chat_completion(
                messages=messages,
                model=model_id,
                max_tokens=512,
                temperature=0.3,
            )
            return response.choices[0].message.content
        except Exception as e:
            errors.append(f"{model_id}: {e}")
            continue

    # If all models failed, raise with details
    raise RuntimeError(
        "All LLM models failed. Errors:\n" + "\n".join(errors)
    )


# Public API
def query_documents(question: str) -> Dict[str, Any]:
    index_file = os.path.join(FAISS_INDEX_PATH, "index.faiss")
    if not os.path.exists(index_file):
        return {
            "answer": (
                "No documents have been uploaded yet. "
                "Please upload PDF files first."
            ),
            "sources": [],
            "context_used": 0,
        }

    # A. Loads the persisted FAISS vector index
    embeddings = get_embeddings()
    vector_store = FAISS.load_local(
        FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True
    )

    # B. Retrieves the top-k most relevant document chunks
    docs = vector_store.similarity_search(question, k=TOP_K)

    if not docs:
        return {
            "answer": (
                "I couldn't find any relevant information in the uploaded "
                "documents for your question."
            ),
            "sources": [],
            "context_used": 0,
        }

    # C. Constructs a grounded prompt
    context_chunks = [doc.page_content for doc in docs]
    prompt = _build_prompt(question, context_chunks)

    # D. Generate answer using HuggingFace Inference API
    answer = _generate_answer(prompt)

    sources = _extract_sources(docs)

    return {
        "answer": answer,
        "sources": sources,
        "context_used": len(context_chunks),
    }
