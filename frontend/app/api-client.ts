"use client";

export type Source = {
  doc_name: string;
  page_number: number;
  rerank_score: number;
};

export type QueryMetrics = {
  latency_ms: number;
  ttft_ms: number;
  chunks_retrieved: number;
};

export type DocumentStatus = {
  doc_id: string;
  filename: string;
  status: string;
  pages: number;
  chunks: number;
};

export type IngestResult = {
  doc_id: string;
  status: string;
  chunks?: number;
  pages?: number;
  skipped?: boolean;
};

export type DashboardMetrics = {
  total_docs: number;
  total_queries: number;
  latency_p95_ms: number;
  latest_eval: null | {
    faithfulness: number;
    answer_relevancy: number;
    context_precision: number;
    passed: boolean;
    run_date: string | null;
  };
};

export type IndexedDocument = {
  id: string;
  filename: string;
  doc_type: string;
  author: string | null;
  doc_date: string | null;
  total_pages: number;
  status: string;
  indexed_at: string | null;
};

const API_BASE = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:8000";

export function backendFileUrl(docName: string): string {
  return `${API_BASE}/uploads/${encodeURIComponent(docName)}`;
}

export async function streamQuery(
  query: string,
  onToken: (token: string) => void,
  onSources: (sources: Source[]) => void,
  onMetrics: (metrics: QueryMetrics) => void,
  onDone: () => void
): Promise<void> {
  const response = await fetch(`${API_BASE}/query?q=${encodeURIComponent(query)}`);
  if (!response.ok || !response.body) {
    throw new Error("No se pudo iniciar la consulta.");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";
    for (const event of events) {
      const line = event.trim();
      if (!line.startsWith("data: ")) continue;
      const payload = JSON.parse(line.slice(6));
      if (payload.type === "token") onToken(payload.content);
      if (payload.type === "sources") onSources(payload.data);
      if (payload.type === "metrics") onMetrics(payload.data);
      if (payload.type === "done") onDone();
    }
  }
}

export async function uploadDocument(file: File, onProgress: (progress: number) => void): Promise<IngestResult> {
  const formData = new FormData();
  formData.append("file", file);
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest();
    request.open("POST", `${API_BASE}/ingest`);
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress(Math.round((event.loaded / event.total) * 100));
    };
    request.onload = () => {
      if (request.status >= 200 && request.status < 300) resolve(JSON.parse(request.responseText));
      else {
        try {
          const payload = JSON.parse(request.responseText);
          reject(new Error(payload.detail ?? "No se pudo subir el PDF."));
        } catch {
          reject(new Error(request.responseText || "No se pudo subir el PDF."));
        }
      }
    };
    request.onerror = () => reject(new Error("Error de red al subir el PDF."));
    request.send(formData);
  });
}

export async function getDocumentStatus(docId: string): Promise<DocumentStatus> {
  const response = await fetch(`${API_BASE}/ingest/${docId}/status`);
  if (!response.ok) throw new Error("No se pudo consultar el estado del documento.");
  return response.json();
}

export async function getDashboardMetrics(): Promise<DashboardMetrics> {
  const response = await fetch(`${API_BASE}/metrics`, { cache: "no-store" });
  if (!response.ok) throw new Error("No se pudieron cargar las métricas.");
  return response.json();
}

export async function getDocuments(): Promise<IndexedDocument[]> {
  const response = await fetch(`${API_BASE}/documents`, { cache: "no-store" });
  if (!response.ok) throw new Error("No se pudieron cargar los documentos.");
  return response.json();
}
