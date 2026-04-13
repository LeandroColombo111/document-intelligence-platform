"use client";

import { useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";

pdfjs.GlobalWorkerOptions.workerSrc = new URL("pdfjs-dist/build/pdf.worker.min.mjs", import.meta.url).toString();

type PDFModalProps = {
  fileUrl: string;
  pageNumber: number;
  onClose: () => void;
};

export default function PDFModal({ fileUrl, pageNumber, onClose }: PDFModalProps) {
  const [loadError, setLoadError] = useState<string | null>(null);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
      <div className="max-h-[92vh] w-full max-w-4xl overflow-auto rounded-lg bg-white p-4 shadow-xl">
        <div className="mb-4 flex items-center justify-between gap-3">
          <p className="font-semibold">Página {pageNumber}</p>
          <button
            className="rounded-md border border-line px-3 py-2 text-sm hover:bg-paper"
            type="button"
            onClick={onClose}
          >
            Cerrar
          </button>
        </div>
        {loadError ? (
          <p className="rounded-md border border-danger p-4 text-danger">{loadError}</p>
        ) : (
          <Document
            file={fileUrl}
            onLoadError={() => setLoadError("No se pudo cargar el PDF. Verificá que el archivo siga disponible.")}
            loading={<p>Cargando PDF...</p>}
          >
            <Page pageNumber={pageNumber} width={820} />
          </Document>
        )}
      </div>
    </div>
  );
}
