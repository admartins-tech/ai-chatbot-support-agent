from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class HeuristicDecision:
    is_atendimento: bool
    ticket_id: Optional[int]
    consulta: Optional[str]
    confidence: float  # 0..1


_TICKET_REGEX = re.compile(
    r"(?:atendimento|chamado|ticket)\s*(?:n[úu]mero|nº|#|de n[úu]mero)?\s*(\d+)",
    re.IGNORECASE,
)


def extract_ticket_id(text: str) -> Optional[int]:
    m = _TICKET_REGEX.search(text or "")
    return int(m.group(1)) if m else None


def detect_consulta(text: str) -> Optional[str]:
    t = (text or "").lower()

    if "defeito" in t:
        return "defeito"

    if "descrição" in t or "descricao" in t:
        return "descrição"

    if "data" in t:
        return "data"

    if "status" in t or "andamento" in t or "finalizado" in t:
        return "status"

    return None


def heuristic_route(question: str) -> HeuristicDecision:
    q = (question or "").strip()
    q_low = q.lower()

    keywords = ["atendimento", "chamado", "ticket", "protocolo"]
    has_kw = any(k in q_low for k in keywords)

    ticket_id = extract_ticket_id(q)
    consulta = detect_consulta(q)

    # ------------------------------------------------------
    # REGRAS DE CONFIANÇA
    # ------------------------------------------------------

    # 1) Ticket explícito → atendimento certo
    if ticket_id is not None:
        return HeuristicDecision(
            True,
            ticket_id,
            consulta or "status",
            0.95,
        )

    # 2) Pergunta de campo (defeito/status/data/etc)
    # mesmo sem citar atendimento → usa contexto
    if consulta is not None:
        return HeuristicDecision(
            True,
            None,
            consulta,
            0.90,
        )

    # 3) Palavra-chave sem campo específico
    if has_kw:
        return HeuristicDecision(
            True,
            None,
            consulta or "status",
            0.65,
        )

    # 4) Fora de atendimento → vai para RAG
    return HeuristicDecision(
        False,
        None,
        None,
        0.05,
    )