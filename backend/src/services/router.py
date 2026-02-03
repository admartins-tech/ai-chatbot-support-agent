from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage

from src.utils.text import heuristic_route, HeuristicDecision

log = logging.getLogger(__name__)


class RouterDecision(BaseModel):
    is_atendimento: bool = Field(...)
    ticket_id: Optional[int] = Field(default=None)
    consulta: Optional[str] = Field(default=None)


class RouterService:
    def __init__(self, model_name: str, router_prompt: str):
        self.chat = ChatOpenAI(model=model_name, temperature=0)
        self.router_prompt = router_prompt

        # Saída estruturada (evita JSON quebrado)
        self.structured = self.chat.with_structured_output(RouterDecision)

    def route(self, question: str) -> RouterDecision:
        h: HeuristicDecision = heuristic_route(question)

        # Se heurística tiver confiança alta, evita custo do LLM
        if h.confidence >= 0.80:
            return RouterDecision(
                is_atendimento=h.is_atendimento,
                ticket_id=h.ticket_id,
                consulta=h.consulta,
            )

        # Se heurística diz "não é atendimento" com alta confiança, também evita LLM
        if h.is_atendimento is False and h.confidence <= 0.10:
            return RouterDecision(is_atendimento=False, ticket_id=None, consulta=None)

        # Caso ambíguo -> LLM router
        try:
            decision = self.structured.invoke(
                [
                    SystemMessage(content=self.router_prompt),
                    HumanMessage(content=f'Pergunta: "{question}"'),
                ]
            )
            # decision já é RouterDecision
            return decision
        except Exception as e:
            log.warning("Router LLM failed, fallback to heuristic. Error=%s", e)
            # fallback seguro
            return RouterDecision(
                is_atendimento=h.is_atendimento,
                ticket_id=h.ticket_id,
                consulta=h.consulta,
            )