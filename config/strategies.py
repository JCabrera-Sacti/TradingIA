"""
SACTI Trading AI — Definición de Estrategias.

Cada estrategia define las reglas de entrada, salida y filtros.
Se pueden combinar múltiples estrategias para backtesting comparativo.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class StrategyConfig:
    """Configuración de una estrategia de trading."""
    name: str
    description: str
    timeframe: str
    entry_rules: Dict[str, Any]
    exit_rules: Dict[str, Any]
    filters: Dict[str, Any] = field(default_factory=dict)
    risk_override: Dict[str, Any] = field(default_factory=dict)


# =============================================================================
# Estrategias Base para Fase 1 (Backtesting sin AI)
# =============================================================================

EMA_CROSS_STRATEGY = StrategyConfig(
    name="ema_cross",
    description="Cruce de EMAs con confirmación de RSI y filtro de tendencia",
    timeframe="5m",
    entry_rules={
        "long": {
            "ema_fast_above_slow": True,       # EMA 9 cruza arriba de EMA 21
            "rsi_above": 40,                    # RSI > 40 (no sobreventa)
            "rsi_below": 70,                    # RSI < 70 (no sobrecompra)
            "price_above_ema200": True,          # Precio arriba de EMA 200 (trend filter)
        },
        "short": {
            "ema_fast_below_slow": True,       # EMA 9 cruza abajo de EMA 21
            "rsi_above": 30,                    # RSI > 30
            "rsi_below": 60,                    # RSI < 60
            "price_below_ema200": True,          # Precio abajo de EMA 200
        },
    },
    exit_rules={
        "stop_loss": "atr",                     # SL basado en ATR
        "take_profit_r": [1.5, 2.0],           # TPs en múltiplos de R
        "trailing_stop": True,
        "time_exit": "16:00",                   # Cierre forzado al final del día
    },
    filters={
        "min_atr": 5.0,                         # ATR mínimo (evitar mercado plano)
        "max_spread": 3.0,                       # Spread máximo aceptable
        "avoid_first_minutes": 5,                # Evitar primeros 5 min post-apertura
        "adx_min": 20,                           # ADX mínimo (tendencia presente)
    },
)

MACD_DIVERGENCE_STRATEGY = StrategyConfig(
    name="macd_divergence",
    description="Divergencias de MACD con confirmación de estructura de precio",
    timeframe="15m",
    entry_rules={
        "long": {
            "macd_bullish_divergence": True,    # Precio hace lower low, MACD higher low
            "macd_histogram_positive": True,     # Histograma se vuelve positivo
            "price_above_vwap": True,            # Precio arriba de VWAP
        },
        "short": {
            "macd_bearish_divergence": True,    # Precio hace higher high, MACD lower high
            "macd_histogram_negative": True,     # Histograma se vuelve negativo
            "price_below_vwap": True,            # Precio abajo de VWAP
        },
    },
    exit_rules={
        "stop_loss": "atr",
        "take_profit_r": [2.0, 3.0],
        "trailing_stop": True,
        "time_exit": "16:00",
    },
    filters={
        "min_atr": 8.0,
        "adx_min": 15,
        "avoid_news_window_minutes": 30,        # No operar 30 min antes/después de noticias
    },
)

VWAP_BOUNCE_STRATEGY = StrategyConfig(
    name="vwap_bounce",
    description="Rebotes en VWAP con confirmación de volumen y momentum",
    timeframe="5m",
    entry_rules={
        "long": {
            "price_touches_vwap_from_above": True,  # Precio toca VWAP desde arriba
            "rsi_above": 45,                          # RSI muestra momentum alcista
            "volume_above_average": True,              # Volumen confirma
            "trend_1h_bullish": True,                  # Trend de 1H es alcista
        },
        "short": {
            "price_touches_vwap_from_below": True,
            "rsi_below": 55,
            "volume_above_average": True,
            "trend_1h_bearish": True,
        },
    },
    exit_rules={
        "stop_loss": "atr",
        "take_profit_r": [1.5, 2.5],
        "trailing_stop": True,
        "time_exit": "16:00",
    },
    filters={
        "min_atr": 5.0,
        "session_only": "regular",              # Solo sesión regular (9:30-16:00)
    },
)

# =============================================================================
# Estrategia AI (Fase 2+)
# =============================================================================

AI_MULTI_AGENT_STRATEGY = StrategyConfig(
    name="ai_multi_agent",
    description="Estrategia basada en consenso de múltiples agentes AI",
    timeframe="5m",
    entry_rules={
        "long": {
            "ai_consensus_bullish": True,       # Mayoría de agentes dicen LONG
            "ai_confidence_min": 0.7,           # Confianza mínima del sistema
            "risk_manager_approved": True,       # Risk manager aprueba
        },
        "short": {
            "ai_consensus_bearish": True,
            "ai_confidence_min": 0.7,
            "risk_manager_approved": True,
        },
    },
    exit_rules={
        "stop_loss": "ai_dynamic",              # SL definido por Risk Manager AI
        "take_profit": "ai_dynamic",            # TP definido por Trader AI
        "trailing_stop": True,
        "time_exit": "16:00",
    },
    filters={
        "no_high_impact_news": True,            # No operar durante noticias de alto impacto
        "market_hours_only": True,
    },
)

# =============================================================================
# Registro de estrategias disponibles
# =============================================================================

STRATEGIES = {
    "ema_cross": EMA_CROSS_STRATEGY,
    "macd_divergence": MACD_DIVERGENCE_STRATEGY,
    "vwap_bounce": VWAP_BOUNCE_STRATEGY,
    "ai_multi_agent": AI_MULTI_AGENT_STRATEGY,
}


def get_strategy(name: str) -> StrategyConfig:
    """Obtiene una estrategia por nombre."""
    if name not in STRATEGIES:
        available = ", ".join(STRATEGIES.keys())
        raise ValueError(f"Estrategia '{name}' no encontrada. Disponibles: {available}")
    return STRATEGIES[name]


def list_strategies() -> List[str]:
    """Lista todas las estrategias disponibles."""
    return list(STRATEGIES.keys())
