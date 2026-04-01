from __future__ import annotations

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from utils import ensure_directories, get_upload_path, FAISS_INDEX_PATH
from indexing import process_pdfs
from query import query_documents


import os
import shutil
from typing import List, Union


# App
app = FastAPI(
    title="RAG ChatBot",
    description="Upload PDFs and ask questions — answers are based on your documents.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Make sure required directories exist on startup
ensure_directories()



# Request / Response schemas
class QueryRequest(BaseModel):
    question: str


class SourceReference(BaseModel):
    document: str
    page: Union[int, str]


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceReference]
    context_used: int


class UploadResponse(BaseModel):
    message: str
    documents_processed: int
    chunks_created: int
    pages_extracted: int


class HealthResponse(BaseModel):
    status: str
    index_exists: bool
    version: str


# Endpoints
@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Return basic health information about the service."""
    index_exists = os.path.exists(os.path.join(FAISS_INDEX_PATH, "index.faiss"))
    return HealthResponse(
        status="healthy",
        index_exists=index_exists,
        version="1.0.0",
    )


@app.post("/upload", response_model=UploadResponse, tags=["Documents"])
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Accept one or more PDF files, extract text, chunk, embed, and store
    in the FAISS vector index.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided. Please upload a PDF first.")

    saved_paths: List[str] = []

    for file in files:
        # Validate file type
        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail=f"Only PDF files are accepted. Got: {file.filename}",
            )

        # Save to disk
        dest = get_upload_path(file.filename)
        with open(dest, "wb") as f:
            shutil.copyfileobj(file.file, f)
        saved_paths.append(dest)

    try:
        # Step 1: Indexing -> Process PDFs and update FAISS index
        result = process_pdfs(saved_paths)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing documents: {str(exc)}",
        )

    return UploadResponse(
        message=f"Successfully processed {result['documents_processed']} document(s).",
        documents_processed=result["documents_processed"],
        chunks_created=result["chunks_created"],
        pages_extracted=result.get("pages_extracted", 0),
    )


@app.post("/query", response_model=QueryResponse, tags=["Query"])
async def ask_question(payload: QueryRequest):
    """
    Accept a user question and return an answer grounded in the uploaded
    documents, along with source references.
    """
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        # Step 2-4: Retrival -> Augmentation -> Generation
        result = query_documents(payload.question)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error querying documents: {str(exc)}",
        )

    return QueryResponse(
        answer=result["answer"],
        sources=result["sources"],
        context_used=result["context_used"],
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
