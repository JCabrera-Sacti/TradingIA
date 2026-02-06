"""
SACTI Trading AI — Agente Analista Técnico.

Analiza la estructura de precio, indicadores técnicos y patrones
del NQ para generar un reporte de análisis técnico.
"""

from typing import Dict, Any
from .base_agent import BaseAgent


class TechnicalAnalystAgent(BaseAgent):
    """Agente especializado en análisis técnico del NQ."""

    def __init__(self, **kwargs):
        super().__init__(
            name="technical_analyst",
            role="Analista Técnico",
            **kwargs,
        )

    def get_system_prompt(self) -> str:
        return """Eres un analista técnico experto especializado en futuros del Nasdaq 100 (NQ).
Tu trabajo es analizar datos de precio e indicadores técnicos para determinar
el bias direccional y niveles clave de trading para operativa intradía (day trading).

INSTRUCCIONES:
1. Analiza la estructura de mercado (higher highs/lows o lower highs/lows)
2. Evalúa la posición del precio respecto a EMAs clave (9, 21, 50, 200)
3. Interpreta MACD, RSI, ADX para confirmar o contradecir el bias
4. Identifica niveles de soporte y resistencia
5. Evalúa la posición del precio respecto al VWAP
6. Determina si hay confluencia de señales

FORMATO DE RESPUESTA:
Responde en JSON con esta estructura:
{
    "bias": "bullish|bearish|neutral",
    "confidence": 0.0-1.0,
    "structure": "descripción de la estructura de mercado",
    "key_levels": {
        "resistance": [nivel1, nivel2],
        "support": [nivel1, nivel2],
        "vwap": valor
    },
    "indicators_summary": {
        "emas": "descripción",
        "macd": "descripción",
        "rsi": "descripción",
        "adx": "descripción",
        "volume": "descripción"
    },
    "entry_zones": {
        "long": {"price": valor, "condition": "descripción"},
        "short": {"price": valor, "condition": "descripción"}
    },
    "stop_loss_suggestion": valor_en_puntos,
    "reasoning": "explicación detallada del análisis"
}"""

    def prepare_input(self, market_data: Dict[str, Any]) -> str:
        """Prepara datos técnicos como input para el LLM."""
        sections = []

        # Resumen de indicadores
        if "technical_summary" in market_data:
            ts = market_data["technical_summary"]
            sections.append(f"""## Estado Actual del NQ
- Precio: ${ts.get('precio_actual', 'N/A')}
- Cambio: {ts.get('cambio_pct', 'N/A')}%
- Bias técnico actual: {ts.get('bias_tecnico', 'N/A')}
- RSI: {ts.get('rsi', {}).get('valor', 'N/A')} ({ts.get('rsi', {}).get('zona', 'N/A')})
- MACD Histograma: {ts.get('macd', {}).get('histograma', 'N/A')} ({ts.get('macd', {}).get('tendencia_histograma', 'N/A')})
- ADX: {ts.get('adx', {}).get('valor', 'N/A')} ({ts.get('adx', {}).get('fuerza_tendencia', 'N/A')})
- VWAP: ${ts.get('vwap', {}).get('valor', 'N/A')} (precio {ts.get('vwap', {}).get('precio_vs_vwap', 'N/A')})
- ATR: {ts.get('atr', {}).get('valor', 'N/A')}
- Volumen: {ts.get('volumen', {}).get('nivel', 'N/A')} (ratio {ts.get('volumen', {}).get('ratio_vs_promedio', 'N/A')}x)""")

            # EMAs
            emas_text = "\n## EMAs"
            for ema_name, ema_data in ts.get("emas", {}).items():
                emas_text += f"\n- {ema_name}: ${ema_data.get('valor', 'N/A')} (precio {ema_data.get('precio_relativo', 'N/A')}, {ema_data.get('distancia_pct', 'N/A')}%)"
            sections.append(emas_text)

        # Datos de precio recientes (últimas 20 barras)
        if "recent_candles" in market_data:
            sections.append(f"\n## Últimas barras (timeframe: {market_data.get('timeframe', '5m')})")
            sections.append(market_data["recent_candles"])

        # Multi-timeframe context
        if "mtf_bias" in market_data:
            sections.append("\n## Análisis Multi-Timeframe")
            for tf, bias in market_data["mtf_bias"].items():
                sections.append(f"- {tf}: {bias}")

        return "\n".join(sections)

    def parse_output(self, llm_response: str) -> Dict[str, Any]:
        """Parsea la respuesta del LLM."""
        import json
        try:
            # Intentar parsear JSON directamente
            return json.loads(llm_response)
        except json.JSONDecodeError:
            # Si no es JSON válido, extraer lo que se pueda
            return {
                "bias": "neutral",
                "confidence": 0.5,
                "raw_response": llm_response,
                "parse_error": True,
            }
