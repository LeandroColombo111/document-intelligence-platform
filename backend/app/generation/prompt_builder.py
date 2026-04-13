from typing import Any

MAX_CHUNK_CONTEXT_CHARS = 700

RAG_PROMPT_TEMPLATE = """Sos un asistente experto en análisis de documentos.
Respondé la pregunta usando ÚNICAMENTE la información
de los fragmentos provistos.
Citá siempre con (nombre_archivo.pdf, pág. X) después
de cada afirmación.
Si la información no está en los fragmentos, decí
explícitamente: 'No encontré información sobre esto
en los documentos disponibles.'

Fragmentos:
{context}

Pregunta: {query}

Respuesta:"""


class PromptBuilder:
    def build(self, query: str, chunks: list[dict[str, Any]]) -> str:
        context = "\n\n".join(
            f"[Fuente: {chunk['doc_name']}, página {chunk['page_number']}]\n{self._trim_text(str(chunk['text']))}"
            for chunk in chunks
        )
        return RAG_PROMPT_TEMPLATE.format(context=context, query=query)

    @staticmethod
    def _trim_text(text: str) -> str:
        normalized = " ".join(text.split())
        if len(normalized) <= MAX_CHUNK_CONTEXT_CHARS:
            return normalized
        return normalized[:MAX_CHUNK_CONTEXT_CHARS].rsplit(" ", 1)[0] + "..."
