"""
Step 1: Indexing
   Handles PDF upload processing:
     A. Extract pages from PDFs using PyPDFLoader
     B. Split text into overlapping chunks
     C. Generate embeddings via HuggingFace
     D. Store / update a FAISS vector index on disk
"""

from __future__ import annotations
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS



import os
from typing import List

from utils import (
    EMBEDDING_MODEL,
    FAISS_INDEX_PATH,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    ensure_directories,
)

# Embedding model (loaded once, reused across requests)
_embeddings: HuggingFaceEmbeddings | None = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """Return the shared embedding model."""
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings



# Public API
def process_pdfs(file_paths: List[str]) -> dict:
    """
    Process a list of PDF file paths:
     A. Extract pages from PDFs using PyPDFLoader
     B. Split text into overlapping chunks
     C. Generate embeddings via HuggingFace
     D. Store / update a FAISS vector index on disk

    Returns a summary dict with document & chunk counts.
    """
    ensure_directories()

    # A. Extract pages from PDFs using PyPDFLoader
    all_documents = []
    for path in file_paths:
        loader = PyPDFLoader(path)
        pages = loader.load()
        # Attach the source filename as metadata
        for page in pages:
            page.metadata["source"] = os.path.basename(path)
        all_documents.extend(pages)

    if not all_documents:
        return {"documents_processed": 0, "chunks_created": 0}

    # B. Split text into overlapping chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = text_splitter.split_documents(all_documents)

    # C. Generate embeddings via HuggingFace
    embeddings = get_embeddings()
    new_index = FAISS.from_documents(chunks, embeddings)
    

    # D. Store / update a FAISS vector index on disk
    # If a previous index exists on disk, merge the new chunks into it.
    index_file = os.path.join(FAISS_INDEX_PATH, "index.faiss")
    if os.path.exists(index_file):
        existing_index = FAISS.load_local(
            FAISS_INDEX_PATH, embeddings, allow_dangerous_deserialization=True
        )
        existing_index.merge_from(new_index)
        existing_index.save_local(FAISS_INDEX_PATH)
    else:
        new_index.save_local(FAISS_INDEX_PATH)

    return {
        "documents_processed": len(file_paths),
        "chunks_created": len(chunks),
        "pages_extracted": len(all_documents),
    }
