# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.0.0] - 2025-XX-XX

### Added

- Ingestion pipeline con chunking semántico y citación por página.
- Hybrid search: BM25 + vector con RRF fusion.
- Reranking local con cross-encoder, sin APIs de pago.
- Generación con streaming via Ollama + mistral:7b.
- Evaluación automática con RAGAS.
- Frontend Next.js con PDF viewer y panel de fuentes.
- Dashboard de métricas con latencia P95 y scores RAGAS.
- Actualización incremental del índice por hash MD5.
- CI/CD con GitHub Actions.
