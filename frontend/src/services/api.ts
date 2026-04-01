const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

// Types 

export interface SourceReference {
  document: string;
  page: number | string;
}

export interface QueryResponse {
  answer: string;
  sources: SourceReference[];
  context_used: number;
}

export interface UploadResponse {
  message: string;
  documents_processed: number;
  chunks_created: number;
  pages_extracted: number;
}

export interface HealthResponse {
  status: string;
  index_exists: boolean;
  version: string;
}

// API functions

export async function uploadDocuments(files: File[]): Promise<UploadResponse> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  const res = await fetch(`${BACKEND_URL}/upload`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail || "Upload failed");
  }

  return res.json();
}


export async function queryDocuments(question: string): Promise<QueryResponse> {
  const res = await fetch(`${BACKEND_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Query failed" }));
    throw new Error(err.detail || "Query failed");
  }

  return res.json();
}


export async function checkHealth(): Promise<HealthResponse> {
  const res = await fetch(`${BACKEND_URL}/health`);
  if (!res.ok) throw new Error("Backend unreachable");
  return res.json();
}
