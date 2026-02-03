from __future__ import annotations

import logging
from pathlib import Path

from flask import Flask, jsonify, request

from src.core.config import load_config, require_openai_key
from src.core.logging import setup_logging
from src.services.router import RouterService
from src.services.atendimento_service import AtendimentoService
from src.services.rag_service import RagService

from dotenv import load_dotenv

def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def create_app() -> Flask:
    setup_logging()
    log = logging.getLogger("api")

    api = Flask(__name__)

    backend_dir = Path(__file__).resolve().parents[2]  # backend/
    cfg = load_config(backend_dir)

    # Security: key must come from env
    load_dotenv(backend_dir / ".env")
    require_openai_key()

    # paths
    documents_dir = backend_dir / "documents"
    faiss_dir = backend_dir / cfg.faiss_dir
    db_path = backend_dir / "atendimentos.db"

    # prompts
    system_prompt = _read_text(backend_dir / "src" / "prompts" / "system.txt")
    router_prompt = _read_text(backend_dir / "src" / "prompts" / "router.txt")

    router = RouterService(model_name=cfg.model_name, router_prompt=router_prompt)
    atendimento = AtendimentoService(db_path=db_path)
    rag = RagService(
        documents_dir=documents_dir,
        faiss_dir=faiss_dir,
        model_name=cfg.model_name,
        rag_k=cfg.rag_k,
        chunk_size=cfg.chunk_size,
        chunk_overlap=cfg.chunk_overlap,
        system_prompt=system_prompt,
    )

    @api.get("/health")
    def health():
        return jsonify({"status": "ok"})

    @api.post("/ask")
    def ask():
        data = request.get_json(silent=True) or {}
        client_id = data.get("client_id")
        question = data.get("question")

        if not client_id or not question:
            return jsonify({"error": "Requisição inválida. Forneça 'client_id' e 'question'."}), 400

        decision = router.route(question)

        if decision.is_atendimento:
            result = atendimento.answer_ticket(
                client_id=client_id,
                ticket_id=decision.ticket_id,
                consulta=decision.consulta,
            )
            return jsonify({"answer": result.answer, "sources": ["atendimentos.db"]})

        answer, sources = rag.answer(client_id=client_id, question=question)
        return jsonify({"answer": answer, "sources": sources})

    # store config to run
    api.config["APP_CONFIG"] = cfg
    return api


app = create_app()

if __name__ == "__main__":
    cfg = app.config["APP_CONFIG"]
    app.run(host=cfg.api_host, port=cfg.api_port, debug=cfg.debug)