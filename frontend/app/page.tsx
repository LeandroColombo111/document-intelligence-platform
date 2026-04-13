"use client";

import { FormEvent, useState } from "react";
import { FileText, Loader2, Send } from "lucide-react";
import dynamic from "next/dynamic";
import { backendFileUrl, QueryMetrics, Source, streamQuery } from "./api-client";

const PDFModal = dynamic(() => import("./components/PDFModal"), { ssr: false });

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
};

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sources, setSources] = useState<Source[]>([]);
  const [metrics, setMetrics] = useState<QueryMetrics | null>(null);
  const [loading, setLoading] = useState(false);
  const [waitingFirstToken, setWaitingFirstToken] = useState(false);
  const [queryStatus, setQueryStatus] = useState("");
  const [selectedSource, setSelectedSource] = useState<Source | null>(null);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = query.trim();
    if (!text || loading) return;
    setQuery("");
    setSources([]);
    setMetrics(null);
    setLoading(true);
    setWaitingFirstToken(true);
    setQueryStatus("Buscando fragmentos relevantes...");
    setMessages([{ role: "user", content: text }, { role: "assistant", content: "" }]);
    try {
      await streamQuery(
        text,
        (token) => {
          setWaitingFirstToken(false);
          setQueryStatus("Generando respuesta con Mistral local...");
          setMessages((current) => {
            const next = [...current];
            const last = next[next.length - 1];
            next[next.length - 1] = { ...last, content: last.content + token };
            return next;
          });
        },
        (nextSources) => {
          setSources(nextSources);
          setQueryStatus("Fuentes recuperadas. Cerrando respuesta...");
        },
        (nextMetrics) => {
          setMetrics(nextMetrics);
          setQueryStatus("Respuesta completa.");
        },
        () => {
          setLoading(false);
          setWaitingFirstToken(false);
          setQueryStatus("");
        }
      );
    } catch (error) {
      setWaitingFirstToken(false);
      setLoading(false);
      setQueryStatus("");
      setMessages((current) => [
        ...current,
        { role: "assistant", content: error instanceof Error ? error.message : "No se pudo completar la consulta." }
      ]);
    }
  }

  const hasStarted = messages.length > 0;

  return (
    <main className="min-h-screen">
      <div className="mx-auto grid min-h-screen max-w-6xl grid-cols-1 gap-6 px-4 py-8 lg:grid-cols-[1fr_320px]">
        <section className="flex min-h-[80vh] flex-col">
          <div className={`flex flex-1 flex-col ${hasStarted ? "justify-start" : "justify-center"}`}>
            <div className="mb-6">
              <p className="text-sm uppercase tracking-normal text-mint">RAG local con citas por página</p>
              <h1 className="mt-2 text-3xl font-semibold">Consultá tus PDFs corporativos</h1>
            </div>
            <form className="flex gap-2" onSubmit={onSubmit}>
              <input
                className="min-h-12 flex-1 rounded-md border border-line bg-white px-4 outline-none focus:border-mint"
                placeholder="Preguntá por cláusulas, fechas, partes o penalidades"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
              />
              <button
                className="inline-flex min-h-12 items-center gap-2 rounded-md bg-ink px-4 font-medium text-white disabled:opacity-50"
                disabled={loading}
                type="submit"
              >
                <Send size={18} />
                Enviar
              </button>
            </form>
            {waitingFirstToken && (
              <p className="mt-4 inline-flex items-center gap-2 text-sm text-ink/70">
                <Loader2 className="animate-spin" size={16} />
                {queryStatus || "Buscando fragmentos y esperando el primer token..."}
              </p>
            )}
            {loading && !waitingFirstToken && queryStatus && (
              <p className="mt-4 inline-flex items-center gap-2 text-sm text-ink/70">
                <Loader2 className="animate-spin" size={16} />
                {queryStatus}
              </p>
            )}
            <div className="mt-8 space-y-4">
              {messages.map((message, index) => (
                <article
                  className={`rounded-lg border border-line bg-white p-4 ${message.role === "assistant" ? "min-h-28" : ""}`}
                  key={`${message.role}-${index}`}
                >
                  <p className="mb-2 text-sm font-semibold text-mint">{message.role === "user" ? "Pregunta" : "Respuesta"}</p>
                  <p className="whitespace-pre-wrap leading-7">{message.content}</p>
                </article>
              ))}
            </div>
          </div>
          {metrics && (
            <footer className="mt-6 rounded-lg border border-line bg-white p-4 text-sm">
              {Math.round(metrics.latency_ms / 100) / 10}s | {metrics.chunks_retrieved} fragmentos | primer token en{" "}
              {Math.round(metrics.ttft_ms / 100) / 10}s
            </footer>
          )}
        </section>
        <aside className="rounded-lg border border-line bg-white p-4">
          <h2 className="mb-4 text-lg font-semibold">Fuentes</h2>
          {sources.length === 0 ? (
            <p className="text-sm text-ink/70">
              {loading ? "Recuperando fuentes del índice local..." : "Las fuentes aparecen al consultar un documento."}
            </p>
          ) : (
            <div className="space-y-3">
              {sources.map((source, index) => (
                <button
                  className="flex w-full items-start gap-3 rounded-md border border-line p-3 text-left hover:border-mint"
                  key={`${source.doc_name}-${source.page_number}-${index}`}
                  type="button"
                  onClick={() => setSelectedSource(source)}
                >
                  <FileText className="mt-1 shrink-0" size={18} />
                  <span>
                    <span className="block font-medium">{source.doc_name}</span>
                    <span className="block text-sm text-ink/70">
                      Página {source.page_number} | score {source.rerank_score.toFixed(2)}
                    </span>
                  </span>
                </button>
              ))}
            </div>
          )}
        </aside>
      </div>
      {selectedSource && (
        <PDFModal
          fileUrl={backendFileUrl(selectedSource.doc_name)}
          pageNumber={selectedSource.page_number}
          onClose={() => setSelectedSource(null)}
        />
      )}
    </main>
  );
}
