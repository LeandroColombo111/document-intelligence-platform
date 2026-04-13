---
title: Document Intelligence Platform
emoji: 📄
colorFrom: blue
colorTo: teal
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
---

![Python](https://img.shields.io/badge/Python-3.11-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688)
![Next.js](https://img.shields.io/badge/Next.js-14-000000)
![Ollama](https://img.shields.io/badge/Ollama-local-171717)
![Qdrant](https://img.shields.io/badge/Qdrant-vector_DB-dc244c)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)
![LlamaIndex](https://img.shields.io/badge/LlamaIndex-RAG-0f8f72)
![RAGAS](https://img.shields.io/badge/RAGAS-evaluation-9b1c1c)
![MIT License](https://img.shields.io/badge/License-MIT-green)
![100% Local](https://img.shields.io/badge/100%25_Local-No_API_Keys-0f8f72)

Document Intelligence Platform permite consultar PDFs legales o corporativos con un pipeline RAG local.
Recupera fragmentos por hybrid search, rerankea con un CrossEncoder y responde por streaming con citas de página.
Está pensada para portfolios, equipos legales y operaciones que necesitan trazabilidad en respuestas generadas.
Corre 100% local y gratis: sin OpenAI, Cohere, Claude ni llaves de API.

```text
PDF -> FastAPI -> LlamaIndex -> Qdrant/Postgres
                                      |
Next.js <- SSE Stream <- Ollama <- Hybrid Search -> CrossEncoder Rerank
```

## Stack Tecnológico

| Capa | Tecnología | Por qué |
| --- | --- | --- |
| Backend | Python 3.11 + FastAPI | API async, streaming SSE y tipado claro |
| Parsing | LlamaIndex | Lectura y partición de PDFs con metadata |
| Vector DB | Qdrant | Búsqueda semántica local y persistente |
| Base relacional | PostgreSQL | Documentos, chunks, logs y métricas |
| LLM | Ollama + mistral:7b | Generación local gratuita |
| Embeddings | Ollama + nomic-embed-text | Vectores locales sin API keys |
| Búsqueda léxica | rank_bm25 | Complementa la búsqueda semántica |
| Reranking | cross-encoder/ms-marco-MiniLM-L-6-v2 | Reordena resultados sin servicios pagos |
| Evaluación | RAGAS | Mide faithfulness, relevancia y precisión |
| Frontend | Next.js 14 + Tailwind CSS | Chat streaming, upload y dashboard |
| Infra | Docker Compose | Entorno reproducible con volúmenes |
| Demo HF Spaces | Gradio + llama-cpp-python + SQLite | Demo online gratuita en CPU básica |

## Sin API Keys, Sin Costos

Todo corre en tu máquina con modelos descargados por Ollama. `mistral:7b` genera respuestas y `nomic-embed-text` genera embeddings; ambos quedan persistidos en el volumen `ollama_data`.

Para HuggingFace Spaces, la demo descarga un GGUF gratuito de Mistral con `huggingface_hub`, usa `BAAI/bge-small-en-v1.5` para embeddings y guarda metadata en SQLite local.

Requisitos mínimos: Docker Desktop, 8GB RAM y 10GB de disco libre. Recomendado: 16GB RAM para indexar PDFs grandes y reducir latencia en generación local.

## Cómo Correr Localmente

```bash
git clone https://github.com/tu-usuario/document-intelligence-platform.git && cd document-intelligence-platform
cp .env.example .env
docker compose up
# esperar que Ollama descargue los modelos (~5 min la primera vez)
# abrir http://localhost:3000
```

Healthcheck esperado:

```bash
curl http://localhost:8000/health
```

```json
{"status":"ok","ollama":"connected","qdrant":"connected","postgres":"connected"}
```

## Métricas Objetivo

| Métrica | Objetivo | Cómo se mide |
| --- | --- | --- |
| faithfulness | > 0.85 | RAGAS |
| answer_relevancy | > 0.80 | RAGAS |
| context_precision | > 0.75 | RAGAS |
| latencia P95 | < 3s | query_logs en Postgres |
| time_to_first_token | < 500ms | query_logs en Postgres |

## API Endpoints

| Método | Endpoint | Uso |
| --- | --- | --- |
| POST | `/ingest` | Sube e indexa un PDF con `multipart/form-data` |
| GET | `/ingest/{id}/status` | Consulta el estado de indexación |
| POST | `/reindex` | Reindexa documentos cuyo MD5 cambió |
| GET | `/query?q=texto` | Consulta RAG con Server-Sent Events |
| GET | `/metrics` | Devuelve métricas para el dashboard |
| GET | `/documents` | Lista documentos indexados |
| GET | `/health` | Verifica Ollama, Qdrant y PostgreSQL |

## Deploy en HuggingFace Spaces

Prerrequisitos:

- Cuenta gratuita en huggingface.co
- Git instalado

Pasos:

1. Ir a huggingface.co/new-space
   - SDK: Gradio
   - Hardware: CPU basic (gratis)
   - Visibility: Public

2. Clonar el Space:

```bash
git clone https://huggingface.co/spaces/TU_USUARIO/document-intelligence
```

3. Copiar los archivos de HF Spaces:

```bash
cp app.py requirements.txt README.md ./document-intelligence/
cp -r hf_spaces/ ./document-intelligence/
```

4. Subir:

```bash
cd document-intelligence
git add .
git commit -m "feat: initial deploy"
git push
```

5. Esperar 5-8 minutos mientras HF:
   - Instala las dependencias
   - Descarga el modelo (~4GB la primera vez)

6. La app queda disponible en:

```text
https://TU_USUARIO-document-intelligence.hf.space
```

Tiempos esperados:

- Primera carga: 5-8 min (descarga del modelo)
- Por query en CPU básica: 15-30 segundos
- Subir e indexar un PDF de 50 páginas: ~2 minutos

## Estructura Del Proyecto

```text
document-intelligence-platform/
├── app.py                        ← NUEVO (HF Spaces)
├── requirements.txt              ← NUEVO (HF Spaces, reemplaza al de backend/)
├── LICENSE                       ← NUEVO
├── .env.example                  ← EXISTENTE (Paso 1)
├── .gitignore                    ← MODIFICADO
├── Makefile                      ← NUEVO
├── CONTRIBUTING.md               ← NUEVO
├── CHANGELOG.md                  ← NUEVO
├── SECURITY.md                   ← NUEVO
├── README.md                     ← MODIFICADO (header HF + sección HF deploy)
├── docker-compose.yml            ← EXISTENTE (Paso 1)
├── .github/                      ← NUEVA carpeta
│   └── workflows/
│       └── ci.yml                ← NUEVO
├── hf_spaces/                    ← NUEVA carpeta
│   ├── __init__.py               ← NUEVO
│   ├── database.py               ← NUEVO
│   ├── vector_store.py           ← NUEVO
│   ├── generation/
│   │   ├── __init__.py           ← NUEVO
│   │   └── generator.py          ← NUEVO
│   └── ingestion/
│       ├── __init__.py           ← NUEVO
│       └── embedder.py           ← NUEVO
├── backend/                      ← EXISTENTE (Pasos 1-8)
│   ├── Dockerfile                ← EXISTENTE (Paso 1)
│   ├── requirements.txt          ← MODIFICADO (pytest + ruff)
│   ├── app/
│   │   ├── __init__.py           ← EXISTENTE
│   │   ├── config.py             ← EXISTENTE
│   │   ├── database.py           ← EXISTENTE
│   │   ├── main.py               ← EXISTENTE
│   │   ├── models.py             ← EXISTENTE
│   │   ├── api/
│   │   │   ├── __init__.py       ← EXISTENTE
│   │   │   ├── ingest.py         ← EXISTENTE
│   │   │   └── query.py          ← EXISTENTE
│   │   ├── generation/
│   │   │   ├── __init__.py       ← EXISTENTE
│   │   │   ├── generator.py      ← EXISTENTE
│   │   │   └── prompt_builder.py ← EXISTENTE
│   │   ├── ingestion/
│   │   │   ├── __init__.py       ← EXISTENTE
│   │   │   ├── chunker.py        ← EXISTENTE
│   │   │   ├── embedder.py       ← EXISTENTE
│   │   │   ├── indexer.py        ← EXISTENTE
│   │   │   ├── metadata_extractor.py ← EXISTENTE
│   │   │   └── parser.py         ← EXISTENTE
│   │   └── retrieval/
│   │       ├── __init__.py       ← EXISTENTE
│   │       ├── bm25_search.py    ← EXISTENTE
│   │       ├── hybrid_search.py  ← EXISTENTE
│   │       ├── reranker.py       ← EXISTENTE
│   │       └── vector_search.py  ← EXISTENTE
│   ├── data/
│   │   ├── bm25/
│   │   │   └── .gitkeep          ← EXISTENTE
│   │   ├── uploads/
│   │   │   └── .gitkeep          ← EXISTENTE
│   │   └── test_questions.csv    ← EXISTENTE
│   ├── scripts/
│   │   ├── init_db.py            ← EXISTENTE
│   │   └── run_evaluation.py     ← EXISTENTE
│   └── tests/                    ← NUEVA subcarpeta
│       ├── __init__.py           ← NUEVO
│       ├── conftest.py           ← NUEVO
│       ├── test_chunker.py       ← NUEVO
│       ├── test_hybrid_search.py ← NUEVO
│       ├── test_prompt_builder.py ← NUEVO
│       └── test_api_ingest.py    ← NUEVO
├── docker/                       ← EXISTENTE (Paso 1)
│   ├── ollama/
│   │   └── .gitkeep              ← EXISTENTE
│   ├── postgres/
│   │   └── .gitkeep              ← EXISTENTE
│   └── qdrant/
│       └── .gitkeep              ← EXISTENTE
└── frontend/                     ← EXISTENTE (Paso 7)
    ├── Dockerfile                ← EXISTENTE
    ├── next-env.d.ts             ← EXISTENTE
    ├── next.config.mjs           ← EXISTENTE
    ├── package.json              ← EXISTENTE
    ├── postcss.config.js         ← EXISTENTE
    ├── tailwind.config.ts        ← EXISTENTE
    ├── tsconfig.json             ← EXISTENTE
    └── app/
        ├── api-client.ts         ← EXISTENTE
        ├── globals.css           ← EXISTENTE
        ├── layout.tsx            ← EXISTENTE
        ├── page.tsx              ← EXISTENTE
        ├── components/
        │   └── PDFModal.tsx      ← EXISTENTE
        ├── dashboard/
        │   └── page.tsx          ← EXISTENTE
        └── upload/
            └── page.tsx          ← EXISTENTE
```

## Cómo Contribuir

1. Hacé fork del repositorio.
2. Creá una rama con un nombre descriptivo.
3. Corré el proyecto con Docker Compose.
4. Ejecutá `make test && make lint`.
5. Abrí un Pull Request con una descripción clara del cambio.

## Licencia

MIT
