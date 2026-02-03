from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

from src.data.db import get_db_connection


@dataclass
class AtendimentoResult:
    answer: str
    found: bool


class AtendimentoService:
    """
    Keeps lightweight context (last ticket per client_id) in-memory.
    """

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.client_context: Dict[str, int] = {}

    def _fetch_ticket(self, ticket_id: int):
        conn = get_db_connection(self.db_path)
        try:
            cur = conn.cursor()
            cur.execute("SELECT * FROM atendimentos WHERE id = ?", (ticket_id,))
            return cur.fetchone()
        finally:
            conn.close()

    def resolve_ticket_id(self, client_id: str, ticket_id: Optional[int]) -> Optional[int]:
        if ticket_id:
            return ticket_id
        return self.client_context.get(client_id)

    def answer_ticket(
        self,
        client_id: str,
        ticket_id: Optional[int],
        consulta: Optional[str],
    ) -> AtendimentoResult:
        resolved = self.resolve_ticket_id(client_id, ticket_id)
        if not resolved:
            return AtendimentoResult(
                "Por favor, informe o número do atendimento para que eu possa buscar as informações.",
                found=False,
            )

        row = self._fetch_ticket(resolved)
        if not row:
            return AtendimentoResult(
                f"Não encontrei o atendimento número {resolved}. Verifique se o número está correto.",
                found=False,
            )

        # update context
        self.client_context[client_id] = resolved

        consulta = (consulta or "status").lower()
        if consulta == "defeito":
            return AtendimentoResult(
                f"O defeito registrado no atendimento {resolved} foi: {row['defeito']}.",
                found=True,
            )
        if consulta in ("descrição", "descricao"):
            return AtendimentoResult(
                f"A descrição do atendimento {resolved} é: {row['descricao']}.",
                found=True,
            )
        if consulta == "data":
            return AtendimentoResult(
                f"A data do atendimento {resolved} foi: {row['data']}.",
                found=True,
            )
        if consulta == "status":
            return AtendimentoResult(
                f"Olá {row['cliente_nome']}, o status do atendimento {resolved} é: {row['status']}.",
                found=True,
            )

        # fallback
        return AtendimentoResult(
            f"Olá {row['cliente_nome']}, o status do atendimento {resolved} é: {row['status']}.",
            found=True,
        )