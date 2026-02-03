from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml


@dataclass(frozen=True)
class AppConfig:
    model_name: str
    rag_k: int
    chunk_size: int
    chunk_overlap: int
    faiss_dir: str  # relative to backend/
    api_host: str
    api_port: int
    debug: bool


def _read_yaml(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_config(backend_dir: Path) -> AppConfig:
    """
    Order:
      1) backend/config.yaml (local, NOT committed)
      2) backend/config.example.yaml (committed)
    """
    cfg = _read_yaml(backend_dir / "config.yaml")
    if not cfg:
        cfg = _read_yaml(backend_dir / "config.example.yaml")

    model_name = cfg.get("model", {}).get("name", "gpt-4o-mini")  # default safe
    rag = cfg.get("rag", {})
    api = cfg.get("api", {})

    return AppConfig(
        model_name=model_name,
        rag_k=int(rag.get("k", 3)),
        chunk_size=int(rag.get("chunk_size", 900)),
        chunk_overlap=int(rag.get("chunk_overlap", 150)),
        faiss_dir=str(rag.get("faiss_dir", "faiss_index")),
        api_host=str(api.get("host", "127.0.0.1")),
        api_port=int(api.get("port", 5000)),
        debug=bool(api.get("debug", True)),
    )


def require_openai_key() -> None:
    """
    Security: OPENAI key must come from env var (never from yaml).
    """
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY not found. Set it in your environment or .env (not committed)."
        )