"""
SACTI Trading AI — Clase base para agentes AI.

Todos los agentes (Technical Analyst, Sentiment, News, etc.)
heredan de esta clase base.
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Clase base para todos los agentes de trading AI.
    
    Cada agente recibe datos del mercado, los analiza usando
    un LLM (Claude), y produce un reporte estructurado.
    """

    def __init__(
        self,
        name: str,
        role: str,
        llm_model: str = "claude-sonnet-4-5-20250929",
        temperature: float = 0.3,
    ):
        """
        Args:
            name: Nombre del agente (ej: 'technical_analyst')
            role: Rol descriptivo (ej: 'Analista Técnico')
            llm_model: Modelo LLM a usar
            temperature: Temperatura del LLM
        """
        self.name = name
        self.role = role
        self.llm_model = llm_model
        self.temperature = temperature
        self.logger = logging.getLogger(f"agent.{name}")

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Retorna el system prompt específico del agente."""
        pass

    @abstractmethod
    def prepare_input(self, market_data: Dict[str, Any]) -> str:
        """
        Prepara los datos de mercado como input para el LLM.

        Args:
            market_data: Dict con datos de precio, indicadores, noticias, etc.

        Returns:
            String formateado listo para enviar al LLM
        """
        pass

    @abstractmethod
    def parse_output(self, llm_response: str) -> Dict[str, Any]:
        """
        Parsea la respuesta del LLM en un formato estructurado.

        Args:
            llm_response: Respuesta raw del LLM

        Returns:
            Dict con el análisis estructurado
        """
        pass

    def analyze(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ejecuta el análisis completo del agente.

        En Fase 1 (Claude Code): Este método se llama manualmente.
        En Fase 2+ (API): LangGraph orquesta la llamada automáticamente.

        Args:
            market_data: Datos del mercado

        Returns:
            Dict con el reporte del agente
        """
        self.logger.info("🔍 %s analizando...", self.role)

        # Preparar input
        user_message = self.prepare_input(market_data)

        # TODO Fase 2: Llamar al LLM
        # from langchain_anthropic import ChatAnthropic
        # llm = ChatAnthropic(model=self.llm_model, temperature=self.temperature)
        # response = llm.invoke([
        #     {"role": "system", "content": self.get_system_prompt()},
        #     {"role": "user", "content": user_message},
        # ])
        # result = self.parse_output(response.content)

        # Por ahora, retornar placeholder
        result = {
            "agent": self.name,
            "role": self.role,
            "timestamp": datetime.now().isoformat(),
            "status": "placeholder",
            "message": f"Agente {self.role} pendiente de integración con LLM (Fase 2)",
            "input_preview": user_message[:200] + "..." if len(user_message) > 200 else user_message,
        }

        self.logger.info("✅ %s completó análisis", self.role)
        return result

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', model='{self.llm_model}')>"
