"use client";

import { DragEvent, useState } from "react";
import { getDocumentStatus, uploadDocument } from "../api-client";

export default function UploadPage() {
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState("Soltá un PDF para indexarlo.");
  const [busy, setBusy] = useState(false);

  async function handleFile(file: File) {
    if (busy) return;
    if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
      setMessage("Solo se aceptan archivos PDF.");
      return;
    }
    setBusy(true);
    setProgress(0);
    setMessage(`Subiendo ${file.name}...`);
    try {
      const result = await uploadDocument(file, (nextProgress) => {
        setProgress(nextProgress);
        if (nextProgress >= 100) {
          setMessage("PDF recibido. Ejecutando OCR e indexando; puede tardar unos minutos...");
        }
      });
      if (result.status === "ready") {
        setBusy(false);
        setProgress(100);
        setMessage(
          result.skipped
            ? `Listo: ${file.name} ya estaba indexado (${result.chunks ?? 0} chunks).`
            : `Listo: ${file.name} (${result.pages ?? 0} páginas, ${result.chunks ?? 0} chunks).`
        );
        return;
      }
      setMessage("Documento recibido. Indexando...");
      const timer = window.setInterval(async () => {
        const status = await getDocumentStatus(result.doc_id);
        if (status.status === "ready" || status.status === "error") {
          window.clearInterval(timer);
          setBusy(false);
          setProgress(status.status === "ready" ? 100 : 0);
          setMessage(
            status.status === "ready"
              ? `Listo: ${status.filename} (${status.pages} páginas, ${status.chunks} chunks).`
              : "La indexación terminó con error."
          );
        }
      }, 2000);
    } catch (error) {
      setBusy(false);
      setMessage(error instanceof Error ? error.message : "No se pudo subir el documento.");
    }
  }

  function onDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    const file = event.dataTransfer.files.item(0);
    if (file) void handleFile(file);
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col justify-center px-4 py-8">
      <h1 className="text-3xl font-semibold">Subir documento</h1>
      <div
        className="mt-6 flex min-h-64 flex-col items-center justify-center rounded-lg border-2 border-dashed border-line bg-white p-8 text-center"
        onDragOver={(event) => event.preventDefault()}
        onDrop={onDrop}
      >
        <p className="text-lg font-medium">{message}</p>
        <label className="mt-4 inline-flex cursor-pointer rounded-md bg-ink px-4 py-3 font-medium text-white">
          Elegir PDF
          <input
            accept="application/pdf"
            className="sr-only"
            disabled={busy}
            type="file"
            onChange={(event) => {
              const file = event.target.files?.item(0);
              if (file) void handleFile(file);
            }}
          />
        </label>
      </div>
      <div className="mt-6 h-4 overflow-hidden rounded-md bg-white">
        <div className="h-full bg-mint transition-all" style={{ width: `${progress}%` }} />
      </div>
    </main>
  );
}
