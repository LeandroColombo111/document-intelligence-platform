"use client";

import { useEffect, useState } from "react";
import { DashboardMetrics, getDashboardMetrics, getDocuments, IndexedDocument } from "../api-client";

function ScoreBar({ label, value, threshold }: { label: string; value: number; threshold: number }) {
  const passed = value >= threshold;
  return (
    <div>
      <div className="mb-1 flex justify-between text-sm">
        <span>{label}</span>
        <span>{value.toFixed(2)}</span>
      </div>
      <div className="h-3 overflow-hidden rounded-md bg-paper">
        <div className={`h-full ${passed ? "bg-mint" : "bg-danger"}`} style={{ width: `${Math.min(value * 100, 100)}%` }} />
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [documents, setDocuments] = useState<IndexedDocument[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([getDashboardMetrics(), getDocuments()])
      .then(([metricsResult, documentsResult]) => {
        setMetrics(metricsResult);
        setDocuments(documentsResult);
      })
      .catch((loadError: Error) => setError(loadError.message));
  }, []);

  return (
    <main className="mx-auto min-h-screen max-w-6xl px-4 py-8">
      <h1 className="text-3xl font-semibold">Dashboard</h1>
      {error && <p className="mt-4 rounded-md border border-danger p-3 text-danger">{error}</p>}
      <section className="mt-6 grid gap-4 md:grid-cols-3">
        <div className="rounded-lg border border-line bg-white p-4">
          <p className="text-sm text-ink/70">Documentos indexados</p>
          <p className="mt-2 text-3xl font-semibold">{metrics?.total_docs ?? 0}</p>
        </div>
        <div className="rounded-lg border border-line bg-white p-4">
          <p className="text-sm text-ink/70">Consultas</p>
          <p className="mt-2 text-3xl font-semibold">{metrics?.total_queries ?? 0}</p>
        </div>
        <div className="rounded-lg border border-line bg-white p-4">
          <p className="text-sm text-ink/70">Latencia P95</p>
          <p className="mt-2 text-3xl font-semibold">{metrics ? `${metrics.latency_p95_ms} ms` : "0 ms"}</p>
        </div>
      </section>
      <section className="mt-6 rounded-lg border border-line bg-white p-4">
        <h2 className="mb-4 text-xl font-semibold">Última evaluación RAGAS</h2>
        {metrics?.latest_eval ? (
          <div className="space-y-4">
            <ScoreBar label="faithfulness" value={metrics.latest_eval.faithfulness} threshold={0.85} />
            <ScoreBar label="answer_relevancy" value={metrics.latest_eval.answer_relevancy} threshold={0.8} />
            <ScoreBar label="context_precision" value={metrics.latest_eval.context_precision} threshold={0.75} />
          </div>
        ) : (
          <p className="text-sm text-ink/70">Todavía no hay corridas de evaluación.</p>
        )}
      </section>
      <section className="mt-6 overflow-x-auto rounded-lg border border-line bg-white">
        <table className="w-full min-w-[760px] border-collapse text-left text-sm">
          <thead>
            <tr className="border-b border-line">
              <th className="p-3">Nombre</th>
              <th className="p-3">Tipo</th>
              <th className="p-3">Fecha</th>
              <th className="p-3">Páginas</th>
              <th className="p-3">Status</th>
            </tr>
          </thead>
          <tbody>
            {documents.map((document) => (
              <tr className="border-b border-line last:border-0" key={document.id}>
                <td className="p-3">{document.filename}</td>
                <td className="p-3">{document.doc_type}</td>
                <td className="p-3">{document.doc_date ?? "-"}</td>
                <td className="p-3">{document.total_pages}</td>
                <td className="p-3">{document.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}
