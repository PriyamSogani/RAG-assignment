import os
from pathlib import Path
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv()


# HuggingFace embedding model
EMBEDDING_MODEL: str = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)

# folder path where FAISS index is persisted
FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", "./faiss_index")

# folder path where uploaded PDFs are stored
UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")

# Text splitting parameters
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))

# Number of top-k results to retrieve
TOP_K: int = int(os.getenv("TOP_K", "5"))


def ensure_directories() -> None:
    """Create required directories if they don't already exist."""
    Path(UPLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(FAISS_INDEX_PATH).mkdir(parents=True, exist_ok=True)


def get_upload_path(filename: str) -> str:
    """Return the full path for a file inside the uploads directory."""
    return os.path.join(UPLOAD_DIR, filename)
