import asyncio
import sys
from pathlib import Path
from typing import Any

import httpx
import pandas as pd
from datasets import Dataset

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import get_settings  # noqa: E402
from app.database import get_sessionmaker  # noqa: E402
from app.generation.prompt_builder import PromptBuilder  # noqa: E402
from app.models import EvalRun  # noqa: E402
from app.retrieval.hybrid_search import HybridSearch  # noqa: E402

THRESHOLDS = {
    "faithfulness": 0.85,
    "answer_relevancy": 0.80,
    "context_precision": 0.75,
}


async def generate_without_stream(prompt: str) -> str:
    settings = get_settings()
    async with httpx.AsyncClient(timeout=240.0) as client:
        response = await client.post(
            f"{settings.ollama_url}/api/generate",
            json={"model": settings.ollama_llm_model, "prompt": prompt, "stream": False},
        )
        response.raise_for_status()
    return response.json().get("response", "")


async def build_samples() -> list[dict[str, Any]]:
    csv_path = ROOT / "data" / "test_questions.csv"
    rows = pd.read_csv(csv_path).to_dict(orient="records")
    samples: list[dict[str, Any]] = []
    print(f"Ejecutando evaluación sobre {len(rows)} preguntas...")
    for index, row in enumerate(rows, start=1):
        question = str(row["question"])
        chunks = await HybridSearch().search(question)
        prompt = PromptBuilder().build(question, chunks)
        answer = await generate_without_stream(prompt)
        contexts = [chunk["text"] for chunk in chunks]
        samples.append(
            {
                "question": question,
                "answer": answer,
                "contexts": contexts,
                "ground_truth": str(row["ground_truth"]),
            }
        )
        print(f'Pregunta {index}/{len(rows)}: "{question[:42]}..." ✓')
    return samples


def run_ragas(samples: list[dict[str, Any]]) -> dict[str, float]:
    from langchain_ollama import ChatOllama, OllamaEmbeddings
    from ragas import evaluate
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from ragas.llms import LangchainLLMWrapper
    from ragas.metrics import answer_relevancy, context_precision, faithfulness

    settings = get_settings()
    dataset = Dataset.from_list(samples)
    llm = LangchainLLMWrapper(ChatOllama(model=settings.ollama_llm_model, base_url=settings.ollama_url))
    embeddings = LangchainEmbeddingsWrapper(OllamaEmbeddings(model=settings.ollama_embed_model, base_url=settings.ollama_url))
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision],
        llm=llm,
        embeddings=embeddings,
    )
    return {name: float(value) for name, value in result.items() if name in THRESHOLDS}


async def save_eval(metrics: dict[str, float], total_questions: int, passed: bool) -> str:
    async with get_sessionmaker()() as session:
        eval_run = EvalRun(
            faithfulness=metrics["faithfulness"],
            answer_relevancy=metrics["answer_relevancy"],
            context_precision=metrics["context_precision"],
            total_questions=total_questions,
            passed=passed,
        )
        session.add(eval_run)
        await session.commit()
        return str(eval_run.id)


async def main() -> int:
    samples = await build_samples()
    metrics = run_ragas(samples)
    passed = all(metrics[name] > threshold for name, threshold in THRESHOLDS.items())
    eval_id = await save_eval(metrics, len(samples), passed)

    print()
    print("══════════════════════════════════════════")
    print("RESULTADO DE EVALUACIÓN RAGAS")
    print("══════════════════════════════════════════")
    for name, threshold in THRESHOLDS.items():
        status = "✓ PASS" if metrics[name] > threshold else "✗ FAIL"
        print(f"{name:<22} {metrics[name]:.2f}  {status}  (umbral: {threshold:.2f})")
    print("══════════════════════════════════════════")
    print("RESULTADO FINAL: ✓ TODOS LOS TESTS PASARON" if passed else "RESULTADO FINAL: ✗ HAY MÉTRICAS BAJO UMBRAL")
    print(f"Guardado en eval_runs: id={eval_id}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
