# RAG ChatBot: AI-Powered Knowledge Based Document Search Engine

A full-stack **Retrieval-Augmented Generation (RAG)** application that lets you upload PDF documents and ask questions about them. Answers are Purely Based on your uploaded content — no hallucinations, no guessing.

> Upload PDFs → Build a knowledge base → Ask questions → Get accurate, sourced answers.

---


## 1. Architecture

### Overview
![RAG_Architecture](Architecture.png)

---

## 2. My Approach — How RAG Works in This Project

The core idea behind RAG is simple: **don't let the LLM guess — give it the right context first.** The pipeline has 4 clear steps:

### Step 1 · Indexing (on Upload)

When PDFs are uploaded, the backend processes them through a 4-step indexing pipeline:

| Sub-step | What happens | Tool used |
|----------|-------------|-----------|
| **A. Extract** | Parse each PDF page into raw text | `PyPDFLoader` (LangChain) |
| **B. Chunk** | Split text into overlapping 500-char chunks (50-char overlap) to preserve context across boundaries | `RecursiveCharacterTextSplitter` |
| **C. Embed** | Convert each chunk into a 384-dim vector using a sentence transformer | `all-MiniLM-L6-v2` via HuggingFace |
| **D. Store** | Save vectors into a FAISS index on disk; merge with existing index if exists | `FAISS` |

### Step 2 · Retrieval (on Query)

When a user asks a question, the same embedding model converts the question into a vector, then performs a **similarity search** against Stored vectors to retrieve the **top-5** most relevant chunks.

### Step 3 · Augmentation

The retrieved chunks are injected into a carefully crafted **grounded prompt** that instructs the LLM to:
- Answer **only** from the provided context.
- Say "I don't have enough information" if the context is insufficient

### Step 4 · Generation

The augmented prompt is sent to the **HuggingFace Inference API**. The system tries multiple models in order for resilience:
1. `Mistral-7B-Instruct-v0.3`
2. `Mistral-7B-Instruct-v0.2`
3. `HuggingFaceH4/zephyr-7b-beta`
4. `google/gemma-2-2b-it`

If any model is unavailable, it automatically falls back to the next one.

---

## 3. Project Structure

```
rag-project/
├── README.md
│
├── backend/
│   ├── app.py              # FastAPI app — endpoints, schemas, CORS config
│   ├── indexing.py          # Step 1: PDF → chunks → embeddings → FAISS index
│   ├── query.py             # Steps 2-4: Retrieval → Augmentation → Generation
│   ├── utils.py             # Shared config (paths, model names, chunk params)
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment variable template
│   ├── faiss_index/         # Persisted FAISS vector store (auto-created)
│   └── uploads/             # Uploaded PDF files (auto-created)
│
└── frontend/
    └── src/
        ├── app/
        │   ├── layout.tsx    # Root layout — metadata
        │   ├── page.tsx      # Main page — sidebar + chat area
        │   └── globals.css   # Base styles, scrollbar
        ├── components/
        │   ├── FileUpload.tsx    # Drag-and-drop PDF upload with progress states
        │   ├── ChatBox.tsx      # Chat interface with auto-scroll and input handling
        │   └── MessageBubble.tsx
        └── services/
            └── api.ts        # API client (upload, query, health check)
```

---

## 4. Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **npm**
- A free **HuggingFace API token** — [You can create from here](https://huggingface.co/settings/tokens)

### A. Clone the Repository

```bash
git clone https://github.com/yourusername/rag-project.git
cd rag-project
```

### B. Backend Setup

```bash
cd backend

# Create a virtual environment
python -m venv venv
# activate virtual environment
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your HuggingFace token:
#   HUGGINGFACEHUB_API_TOKEN=hf_your_actual_token
```

### C. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### D. Run the Application

**Start the backend** (from `/backend`):
```bash
python app.py
# or
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```
Backend runs at → `http://localhost:8000`

**Start the frontend** (from `/frontend`):
```bash
npm run dev
```
Frontend runs at → `http://localhost:3000`

---

## 5. API Reference

<!-- ### `GET /health`
Health check — returns service status and whether an index exists.

**Response:**
```json
{
  "status": "healthy",
  "index_exists": true,
  "version": "1.0.0"
}
``` -->

### `POST /upload`
Upload one or more PDF files to build/update the knowledge base.

**Request:** `multipart/form-data` with field `files` (one or more PDFs)

**Response:**
```json
{
  "message": "Successfully processed X document(s).",
  "documents_processed": X,
  "chunks_created": XX,
  "pages_extracted": XX
}
```

### `POST /query`
Ask a question Related to the uploaded documents.

**Request:**
```json
{
  "question": "What is the main conclusion of the report?"
}
```

**Response:**
```json
{
  "answer": "The main conclusion is...",
  "sources": [
    { "document": "report.pdf", "page": 3 },
    { "document": "report.pdf", "page": 7 }
  ],
  "context_used": 5
}
```

---

<!-- ## ⚙️ Configuration

All configuration is managed via environment variables (`.env` file in `/backend`):

| Variable | Default | Description |
|---------|---------|-------------|
| `HUGGINGFACEHUB_API_TOKEN` | — | **Required.** Your HuggingFace API token |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Sentence transformer model for embeddings |
| `FAISS_INDEX_PATH` | `./faiss_index` | Directory for persisted FAISS index |
| `UPLOAD_DIR` | `./uploads` | Directory for uploaded PDF files |
| `CHUNK_SIZE` | `500` | Max characters per text chunk |
| `CHUNK_OVERLAP` | `50` | Overlap between consecutive chunks |
| `TOP_K` | `5` | Number of chunks retrieved per query |

--- -->

<!-- ## 🎯 Key Design Decisions

| Decision | Rationale |
|---------|-----------|
| **FAISS over cloud vector DBs** | Zero external dependencies — the index lives on disk, no Pinecone/Weaviate setup needed |
| **`all-MiniLM-L6-v2` embeddings** | Fast, lightweight (80MB), and produces high-quality 384-dim embeddings — ideal for CPU-only environments |
| **Overlapping chunks (500/50)** | Prevents information loss at chunk boundaries — a sentence split across two chunks is still retrievable |
| **Multi-model fallback** | HuggingFace free-tier models can be intermittently unavailable; cascading through 4 models ensures reliability |
| **Grounded prompting** | The LLM is explicitly instructed to answer only from context, reducing hallucination risk |
| **Merge-on-upload indexing** | New documents are merged into the existing index rather than rebuilding — supports incremental knowledge base growth | -->

<!-- --- -->
