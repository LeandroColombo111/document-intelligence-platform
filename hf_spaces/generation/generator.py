import time
from collections.abc import Generator
from pathlib import Path

from huggingface_hub import hf_hub_download
from llama_cpp import Llama

MODEL_REPO = "bartowski/Mistral-7B-Instruct-v0.3-GGUF"
MODEL_FILE = "Mistral-7B-Instruct-v0.3-Q4_K_M.gguf"
MODEL_DIR = Path("models")


class LlamaCppStreamingGenerator:
    def __init__(self) -> None:
        self.model_path = self._ensure_model()
        started = time.perf_counter()
        self.llm = Llama(
            model_path=str(self.model_path),
            n_ctx=2048,
            n_threads=2,
            verbose=False,
        )
        elapsed = time.perf_counter() - started
        print(f"Modelo cargado en {elapsed:.1f}s - listo")

    def _ensure_model(self) -> Path:
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        target = MODEL_DIR / MODEL_FILE
        print("Verificando modelo...")
        if target.exists():
            print("Modelo encontrado en cache local.")
            return target
        print("Descargando Mistral-7B-Q4_K_M.gguf (primera vez ~4GB)")
        downloaded = hf_hub_download(
            repo_id=MODEL_REPO,
            filename=MODEL_FILE,
            local_dir=MODEL_DIR,
            local_dir_use_symlinks=False,
        )
        print("████████████████████ 100% completado")
        return Path(downloaded)

    def generate(self, prompt: str) -> Generator[str, None, None]:
        stream = self.llm(
            prompt,
            max_tokens=768,
            temperature=0.1,
            stream=True,
            stop=["</s>"],
        )
        for item in stream:
            token = item.get("choices", [{}])[0].get("text", "")
            if token:
                yield token
