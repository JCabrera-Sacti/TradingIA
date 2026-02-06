"""
Script para generar senales multi-agente para multiples activos.
Fecha: 2026-02-06
"""

import json
from datetime import datetime
from signal_manager import save_signal, get_next_signal_id

# Contexto macro comun (6 Feb 2026)
MACRO_CONTEXT = {
    "VIX": {"value": 21.77, "change_pct": 16.79},
    "SP500": {"value": 6798.4, "change_pct": -1.23},
    "US10Y": {"value": 4.21, "change_pct": -1.52},
    "DXY": {"value": 97.85, "change_pct": 0.03}
}

def create_btc_signal():
    """Bitcoin - Fuertemente bajista, RSI en sobreventa extrema."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "BTC-USD",
        "instrument_name": "Bitcoin (BTC/USD)",
        "session": "24/7",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.75,
            "summary": "Tendencia bajista extrema con RSI en sobreventa (21.5). Esperar confirmacion de rebote antes de entrar largo, o continuacion bajista para short. El mejor trade es esperar."
        },

        "market_data": {
            "price": 64974.93,
            "price_change_pct": -12.08,
            "volume_ratio": 1.18
        },

        "macro_analyst": {
            "environment": "RISK-OFF",
            "environment_description": "Ambiente de aversion al riesgo. VIX alto y equity cayendo presiona activos de riesgo como Bitcoin.",
            "correlations": {
                "VIX": {
                    "value": 21.77,
                    "change_pct": 16.79,
                    "impact_on_btc": "NEGATIVO",
                    "interpretation": "Incertidumbre alta = huida de activos de riesgo = bajista para BTC"
                },
                "SP500": {
                    "value": 6798.4,
                    "change_pct": -1.23,
                    "impact_on_btc": "NEGATIVO",
                    "interpretation": "Correlacion con equity, ambos cayendo"
                },
                "DXY": {
                    "value": 97.85,
                    "change_pct": 0.03,
                    "impact_on_btc": "NEUTRAL",
                    "interpretation": "Dolar estable, sin presion adicional"
                }
            },
            "macro_bias": "BAJISTA",
            "macro_reasoning": "El contexto macro es desfavorable para Bitcoin. VIX subiendo indica aversion al riesgo, tipicamente negativo para crypto. SP500 cayendo arrastra a BTC por correlacion. Sin embargo, el sell-off podria estar cerca de agotarse dado el RSI en sobreventa extrema."
        },

        "technical_analyst": {
            "overall_bias": "FUERTEMENTE BAJISTA",
            "structure": "Tendencia bajista severa. Precio -12% debajo de EMA9, -18% debajo de EMA21, -24% debajo de EMA50, -30% debajo de EMA200.",
            "structure_description": "Estructura de lower lows y lower highs. Precio muy extendido debajo de todas las EMAs, sugiere potencial rebote tecnico.",

            "timeframes": {
                "1D": {
                    "description": "Contexto diario",
                    "bias": "FUERTEMENTE BAJISTA",
                    "price": 64974.93,
                    "change_pct": -12.08,
                    "rsi": {"value": 21.5, "zone": "sobreventa extrema", "interpretation": "RSI en territorio extremo - potencial rebote tecnico inminente"},
                    "macd": {"histogram": -11000, "trend": "decreciente", "interpretation": "Momentum extremadamente negativo"},
                    "adx": {"value": 43.7, "interpretation": "Tendencia bajista MUY FUERTE"},
                    "atr": {"value": 5250, "suggested_sl": 7875},
                    "volume": {"level": "normal", "ratio": 1.18}
                },
                "1H": {
                    "description": "Tendencia intradia",
                    "bias": "FUERTEMENTE BAJISTA",
                    "price": 64974.93,
                    "rsi": {"value": 18.9, "zone": "sobreventa extrema"},
                    "macd": {"histogram": -521, "trend": "decreciente"},
                    "adx": {"value": 57.3, "interpretation": "Tendencia muy fuerte en 1H"}
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 70000, "type": "psicologico", "description": "Nivel redondo - primera resistencia"},
                    {"level": 73800, "type": "dinamico", "description": "EMA9 diaria"},
                    {"level": 79200, "type": "dinamico", "description": "EMA21 diaria"},
                    {"level": 85600, "type": "dinamico", "description": "EMA50 diaria"}
                ],
                "supports": [
                    {"level": 64000, "type": "psicologico", "description": "Soporte psicologico"},
                    {"level": 60000, "type": "psicologico", "description": "Nivel redondo mayor"},
                    {"level": 55000, "type": "historico", "description": "Zona de demanda historica"}
                ]
            },

            "divergences": {
                "detected": False,
                "type": None,
                "description": "No hay divergencias claras aun. Monitorear RSI para divergencia alcista en minimos."
            },

            "technical_summary": "Tendencia bajista extrema con RSI en sobreventa (21.5). Precio muy por debajo de todas las EMAs. Aunque la tendencia es claramente bajista, la extension extrema sugiere que un rebote tecnico podria ocurrir. No perseguir shorts aqui, esperar rebote para short o confirmacion de piso para long."
        },

        "risk_manager": {
            "current_risk_assessment": "MUY ALTO",
            "risk_factors": [
                "Volatilidad extrema - ATR diario de $5,250",
                "RSI en sobreventa extrema puede generar rebotes violentos",
                "Contexto macro desfavorable",
                "Precio muy extendido de las EMAs",
                "Riesgo de capitulacion final o rebote agresivo"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 0.5,
                "max_daily_loss_pct": 3.0,
                "max_trades_per_day": 2,
                "recommended_position_size": "REDUCIDO - 0.5% por alta volatilidad"
            },
            "atr_analysis": {
                "atr_1d": 5250,
                "volatility_assessment": "MUY ALTA - movimientos de $5,000+ son normales"
            },
            "suggested_parameters": {
                "stop_loss_method": "Estructura o ATR-based",
                "stop_loss_multiplier": 1.5,
                "take_profit_min_rr": 2.0,
                "trailing_stop_activation": "1.5R de profit"
            }
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "El mejor trade ahora es no operar hasta tener confirmacion",
                "reasons": [
                    "RSI en sobreventa extrema (21.5) - shortear aqui es muy riesgoso",
                    "Sin confirmacion de piso para entrar largo",
                    "Volatilidad muy alta dificulta gestion de riesgo",
                    "Contexto macro desfavorable pero precio ya refleja mucho negativo",
                    "Esperar: (1) divergencia RSI + vela de reversa para LONG, o (2) rebote a EMA9 y rechazo para SHORT"
                ]
            },
            "why_not_long": {
                "summary": "Tendencia fuertemente bajista sin senales de reversa",
                "reasons": [
                    "No hay divergencia RSI confirmada",
                    "Sin patron de velas de reversa",
                    "Contexto macro negativo para riesgo",
                    "Podria caer mas antes de rebotar"
                ]
            },
            "why_not_short": {
                "summary": "RSI en sobreventa extrema hace shorts muy riesgosos",
                "reasons": [
                    "RSI 21.5 = territorio de rebote tecnico",
                    "Precio muy extendido de EMAs",
                    "Risk/reward desfavorable para shorts",
                    "Short squeeze potencial"
                ]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Rebote tecnico - LONG en confirmacion",
                "probability": "40%",
                "trigger_conditions": [
                    "Divergencia alcista en RSI (RSI sube mientras precio hace nuevo minimo)",
                    "Vela de reversa (martillo, envolvente alcista) en soporte",
                    "RSI cruza arriba de 30 desde sobreventa",
                    "Volumen alto en el rebote"
                ],
                "entry": {"type": "confirmacion", "zone_min": 63000, "zone_max": 66000},
                "stop_loss": {"price": 60000, "distance_pts": 5000, "reason": "Debajo de soporte psicologico"},
                "take_profits": [
                    {"level": 1, "price": 70000, "rr": "1:1.4", "reason": "Nivel psicologico"},
                    {"level": 2, "price": 73800, "rr": "1:2.4", "reason": "EMA9 diaria"}
                ]
            },
            "scenario_b": {
                "name": "Continuacion bajista - SHORT en rebote",
                "probability": "35%",
                "trigger_conditions": [
                    "Rebote a $70,000-$72,000",
                    "RSI sube a 40-50 y se gira a la baja",
                    "Vela de rechazo bajista en resistencia",
                    "MACD continua negativo"
                ],
                "entry": {"type": "confirmacion", "zone_min": 70000, "zone_max": 72000},
                "stop_loss": {"price": 75000, "distance_pts": 4000, "reason": "Arriba de zona de resistencia"},
                "take_profits": [
                    {"level": 1, "price": 64000, "rr": "1:1.5", "reason": "Re-test de minimos"},
                    {"level": 2, "price": 60000, "rr": "1:2.5", "reason": "Extension bajista"}
                ]
            },
            "scenario_c": {
                "name": "Capitulacion - ESPERAR",
                "probability": "25%",
                "trigger_conditions": [
                    "Precio rompe $60,000 con volumen extremo",
                    "Panic selling evidente"
                ],
                "entry": {"type": "esperar", "zone_min": 50000, "zone_max": 55000},
                "stop_loss": {"price": 48000, "reason": "Debajo de zona de acumulacion historica"},
                "take_profits": [
                    {"level": 1, "price": 60000, "rr": "1:2", "reason": "Recuperacion"}
                ]
            }
        },

        "alerts": [
            {"condition": "RSI > 30 (saliendo de sobreventa)", "current_value": 21.5, "target_value": 30, "priority": "ALTA"},
            {"condition": "Precio > $70,000", "current_value": 64974.93, "target_value": 70000, "priority": "ALTA"},
            {"condition": "Precio < $60,000", "current_value": 64974.93, "target_value": 60000, "priority": "ALTA"},
            {"condition": "Divergencia RSI alcista", "current_value": "No detectada", "target_value": "Detectada", "priority": "ALTA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "next_review": "2026-02-06T08:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def create_nvda_signal():
    """NVIDIA - Fuertemente bajista, correccion profunda."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "NVDA",
        "instrument_name": "NVIDIA Corporation",
        "session": "regular",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.70,
            "summary": "Correccion significativa en tendencia alcista de largo plazo. RSI acercandose a sobreventa (34.3). Esperar estabilizacion antes de buscar entrada larga en la tendencia principal."
        },

        "market_data": {
            "price": 171.88,
            "price_change_pct": -6.27,
            "volume_ratio": 1.93
        },

        "macro_analyst": {
            "environment": "RISK-OFF",
            "environment_description": "Ambiente desfavorable para tech/growth. VIX elevado y rotacion fuera de tech.",
            "correlations": {
                "VIX": {"value": 21.77, "change_pct": 16.79, "impact": "NEGATIVO"},
                "SP500": {"value": 6798.4, "change_pct": -1.23, "impact": "NEGATIVO"}
            },
            "macro_bias": "BAJISTA corto plazo, NEUTRAL largo plazo",
            "macro_reasoning": "Tech bajo presion por ambiente risk-off. Sin embargo, NVDA tiene fundamentales fuertes (AI) que deberian soportar en el largo plazo."
        },

        "technical_analyst": {
            "overall_bias": "FUERTEMENTE BAJISTA",
            "structure": "Correccion dentro de tendencia alcista mayor. Precio -5% debajo de EMA9, -7% debajo de EMA21.",

            "timeframes": {
                "1D": {
                    "bias": "FUERTEMENTE BAJISTA",
                    "price": 171.88,
                    "change_pct": -6.27,
                    "rsi": {"value": 34.3, "zone": "debil", "interpretation": "Acercandose a sobreventa"},
                    "macd": {"histogram": -5.56, "trend": "decreciente"},
                    "adx": {"value": 37.6, "interpretation": "Tendencia bajista fuerte"},
                    "atr": {"value": 16.41, "suggested_sl": 24.62},
                    "emas": {
                        "ema_9": {"value": 180.90, "distance_pct": -4.99},
                        "ema_21": {"value": 184.90, "distance_pct": -7.04}
                    }
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 180, "type": "dinamico", "description": "EMA9 diaria"},
                    {"level": 185, "type": "dinamico", "description": "EMA21 diaria"},
                    {"level": 200, "type": "psicologico", "description": "Nivel redondo"}
                ],
                "supports": [
                    {"level": 165, "type": "tecnico", "description": "Zona de demanda previa"},
                    {"level": 150, "type": "psicologico", "description": "Nivel psicologico"},
                    {"level": 140, "type": "tecnico", "description": "Soporte fuerte"}
                ]
            },

            "divergences": {"detected": False, "type": None, "description": "Sin divergencias detectadas"},

            "technical_summary": "Correccion agresiva en NVDA. RSI cerca de sobreventa pero sin senales de reversa. Volumen alto (1.93x) en la caida sugiere distribucion. Esperar estabilizacion antes de buscar largos."
        },

        "risk_manager": {
            "current_risk_assessment": "ALTO",
            "risk_factors": [
                "Volatilidad elevada en tech",
                "Sin soporte tecnico probado cerca",
                "Ambiente macro desfavorable",
                "Earnings de competidores pueden impactar"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 0.75,
                "recommended_position_size": "REDUCIDO"
            },
            "atr_analysis": {"atr_1d": 16.41, "volatility_assessment": "ALTA"}
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "Esperar confirmacion de soporte o rebote",
                "reasons": [
                    "Sin patron de reversa confirmado",
                    "Momentum bajista fuerte",
                    "Mejor esperar estabilizacion en $165-170"
                ]
            },
            "why_not_long": {
                "reasons": ["Sin senal de reversa", "Momentum negativo", "Contexto macro desfavorable"]
            },
            "why_not_short": {
                "reasons": ["RSI acercandose a sobreventa", "Tendencia LP alcista", "Fundamentales fuertes"]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Rebote a EMA9 - LONG en soporte",
                "probability": "45%",
                "trigger_conditions": ["Precio estabiliza en $165-170", "RSI < 30 y gira", "Vela de reversa"],
                "entry": {"type": "confirmacion", "zone_min": 165, "zone_max": 172},
                "stop_loss": {"price": 155, "distance_pts": 15},
                "take_profits": [
                    {"level": 1, "price": 180, "rr": "1:1"},
                    {"level": 2, "price": 190, "rr": "1:2"}
                ]
            }
        },

        "alerts": [
            {"condition": "Precio < $165", "current_value": 171.88, "target_value": 165, "priority": "ALTA"},
            {"condition": "RSI < 30", "current_value": 34.3, "target_value": 30, "priority": "ALTA"},
            {"condition": "Precio > $180 (EMA9)", "current_value": 171.88, "target_value": 180, "priority": "MEDIA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def create_tsla_signal():
    """Tesla - Fuertemente bajista."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "TSLA",
        "instrument_name": "Tesla Inc.",
        "session": "regular",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.72,
            "summary": "Correccion significativa con RSI en 34. Alta volatilidad por naturaleza del activo. Esperar soporte claro antes de buscar entradas."
        },

        "market_data": {
            "price": 397.21,
            "price_change_pct": -3.68,
            "volume_ratio": 1.41
        },

        "macro_analyst": {
            "environment": "RISK-OFF",
            "environment_description": "Ambiente negativo para growth stocks. TSLA particularmente sensible a sentimiento.",
            "macro_bias": "BAJISTA",
            "macro_reasoning": "TSLA es beta alto al mercado. En ambiente risk-off, la presion vendedora es mayor. Ademas, noticias especificas de la empresa pueden amplificar movimientos."
        },

        "technical_analyst": {
            "overall_bias": "FUERTEMENTE BAJISTA",
            "structure": "Correccion profunda. Precio -5% debajo de EMA9, -10% debajo de EMA50.",

            "timeframes": {
                "1D": {
                    "bias": "FUERTEMENTE BAJISTA",
                    "price": 397.21,
                    "change_pct": -3.68,
                    "rsi": {"value": 34.0, "zone": "debil"},
                    "macd": {"histogram": -17.66, "trend": "decreciente"},
                    "adx": {"value": 36.5, "interpretation": "Tendencia bajista fuerte"},
                    "atr": {"value": 28.24, "suggested_sl": 42.36},
                    "emas": {
                        "ema_9": {"value": 418.07, "distance_pct": -4.99},
                        "ema_50": {"value": 439.74, "distance_pct": -9.67}
                    }
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 418, "type": "dinamico", "description": "EMA9"},
                    {"level": 440, "type": "dinamico", "description": "EMA50"},
                    {"level": 450, "type": "psicologico", "description": "Nivel redondo"}
                ],
                "supports": [
                    {"level": 380, "type": "tecnico", "description": "Soporte reciente"},
                    {"level": 350, "type": "psicologico", "description": "Nivel psicologico"},
                    {"level": 320, "type": "historico", "description": "Zona de demanda fuerte"}
                ]
            },

            "divergences": {"detected": False},
            "technical_summary": "Tendencia bajista clara. RSI debil pero no en sobreventa extrema. Sin senales de reversa. TSLA es muy volatil - requiere confirmacion clara antes de entrar."
        },

        "risk_manager": {
            "current_risk_assessment": "MUY ALTO",
            "risk_factors": [
                "TSLA tiene volatilidad extrema por naturaleza",
                "ATR diario de $28 = movimientos de 7%+ son normales",
                "Sensible a tweets y noticias",
                "Sin soporte tecnico cercano probado"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 0.5,
                "recommended_position_size": "REDUCIDO - activo muy volatil"
            },
            "atr_analysis": {"atr_1d": 28.24, "volatility_assessment": "MUY ALTA"}
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "Alta volatilidad sin setup claro",
                "reasons": [
                    "Volatilidad extrema de TSLA",
                    "Sin patron de reversa",
                    "Riesgo de noticias inesperadas",
                    "Esperar consolidacion en soporte"
                ]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Rebote desde $380 - LONG",
                "probability": "40%",
                "trigger_conditions": ["Test de $380", "RSI < 30", "Patron de reversa"],
                "entry": {"zone_min": 375, "zone_max": 385},
                "stop_loss": {"price": 350},
                "take_profits": [{"level": 1, "price": 418, "rr": "1:1.3"}]
            }
        },

        "alerts": [
            {"condition": "Precio < $380", "current_value": 397.21, "target_value": 380, "priority": "ALTA"},
            {"condition": "RSI < 30", "current_value": 34.0, "target_value": 30, "priority": "MEDIA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def create_msft_signal():
    """Microsoft - Fuertemente bajista, RSI en sobreventa."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "MSFT",
        "instrument_name": "Microsoft Corporation",
        "session": "regular",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.68,
            "summary": "Correccion severa con RSI en sobreventa (24.6). Fundamentales solidos sugieren que es correccion, no cambio de tendencia. Esperar senal de reversa para LONG."
        },

        "market_data": {
            "price": 393.67,
            "price_change_pct": -5.32,
            "volume_ratio": 2.89
        },

        "macro_analyst": {
            "environment": "RISK-OFF",
            "environment_description": "Tech liderando caida del mercado. MSFT arrastrado por rotacion.",
            "macro_bias": "BAJISTA corto plazo, ALCISTA largo plazo",
            "macro_reasoning": "MSFT es una de las empresas mas solidas del mundo. Correccion actual es oportunidad de largo plazo, pero timing es clave."
        },

        "technical_analyst": {
            "overall_bias": "FUERTEMENTE BAJISTA",
            "structure": "Correccion extrema. Precio -8% debajo de EMA9, -19% debajo de EMA200.",

            "timeframes": {
                "1D": {
                    "bias": "FUERTEMENTE BAJISTA",
                    "price": 393.67,
                    "change_pct": -5.32,
                    "rsi": {"value": 24.6, "zone": "sobreventa", "interpretation": "RSI en sobreventa - rebote tecnico probable"},
                    "macd": {"histogram": -10.75, "trend": "decreciente"},
                    "adx": {"value": 43.5, "interpretation": "Tendencia bajista MUY FUERTE"},
                    "atr": {"value": 17.83, "suggested_sl": 26.75},
                    "emas": {
                        "ema_9": {"value": 426.22, "distance_pct": -7.64},
                        "ema_21": {"value": 445.82, "distance_pct": -11.70},
                        "ema_200": {"value": 484.48, "distance_pct": -18.74}
                    }
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 410, "type": "tecnico", "description": "Resistencia inmediata"},
                    {"level": 426, "type": "dinamico", "description": "EMA9"},
                    {"level": 446, "type": "dinamico", "description": "EMA21"},
                    {"level": 484, "type": "dinamico", "description": "EMA200"}
                ],
                "supports": [
                    {"level": 380, "type": "tecnico", "description": "Zona de demanda"},
                    {"level": 360, "type": "historico", "description": "Soporte fuerte"},
                    {"level": 340, "type": "psicologico", "description": "Soporte mayor"}
                ]
            },

            "divergences": {"detected": False},
            "technical_summary": "Correccion extrema con RSI en sobreventa. Volumen muy alto (2.89x) indica capitulacion potencial. Precio muy extendido de EMAs. Condiciones para rebote tecnico presentes, pero necesita confirmacion."
        },

        "risk_manager": {
            "current_risk_assessment": "ALTO",
            "risk_factors": [
                "Volumen de capitulacion (2.89x)",
                "Sin soporte probado inmediato",
                "Momentum bajista muy fuerte (ADX 43.5)",
                "Potencial rebote violento desde sobreventa"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 0.75,
                "recommended_position_size": "REDUCIDO"
            },
            "atr_analysis": {"atr_1d": 17.83, "volatility_assessment": "ALTA"}
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "Esperar confirmacion de piso",
                "reasons": [
                    "Aunque RSI en sobreventa, momentum aun bajista",
                    "Sin patron de reversa confirmado",
                    "Volumen de capitulacion sugiere esperar estabilizacion"
                ]
            },
            "why_not_short": {
                "reasons": [
                    "RSI en sobreventa extrema (24.6)",
                    "Fundamentales muy fuertes",
                    "Shortear aqui es riesgo alto de squeeze"
                ]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Rebote tecnico - LONG en confirmacion",
                "probability": "50%",
                "trigger_conditions": [
                    "RSI cruza arriba de 30",
                    "Vela de reversa alcista",
                    "Volumen de recuperacion"
                ],
                "entry": {"zone_min": 385, "zone_max": 400},
                "stop_loss": {"price": 370, "distance_pts": 25},
                "take_profits": [
                    {"level": 1, "price": 426, "rr": "1:1.5"},
                    {"level": 2, "price": 446, "rr": "1:2.5"}
                ]
            }
        },

        "alerts": [
            {"condition": "RSI > 30", "current_value": 24.6, "target_value": 30, "priority": "ALTA"},
            {"condition": "Precio < $380", "current_value": 393.67, "target_value": 380, "priority": "ALTA"},
            {"condition": "Vela de reversa alcista", "current_value": "No detectada", "target_value": "Detectada", "priority": "ALTA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def create_orcl_signal():
    """Oracle - Fuertemente bajista, RSI en sobreventa extrema."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "ORCL",
        "instrument_name": "Oracle Corporation",
        "session": "regular",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.70,
            "summary": "Correccion masiva (-38% vs EMA200). RSI en sobreventa extrema (20.1). Extension muy grande sugiere rebote, pero necesita confirmacion. NO perseguir."
        },

        "market_data": {
            "price": 136.48,
            "price_change_pct": -6.95,
            "volume_ratio": 1.47
        },

        "macro_analyst": {
            "environment": "RISK-OFF",
            "environment_description": "Tech enterprise bajo presion. ORCL particularmente golpeado.",
            "macro_bias": "BAJISTA",
            "macro_reasoning": "Correccion parece desproporcionada para los fundamentales de ORCL. Posible oportunidad de largo plazo cuando se estabilice."
        },

        "technical_analyst": {
            "overall_bias": "FUERTEMENTE BAJISTA",
            "structure": "Colapso tecnico. Precio -14% vs EMA9, -21% vs EMA21, -28% vs EMA50, -38% vs EMA200.",

            "timeframes": {
                "1D": {
                    "bias": "FUERTEMENTE BAJISTA",
                    "price": 136.48,
                    "change_pct": -6.95,
                    "rsi": {"value": 20.1, "zone": "sobreventa extrema", "interpretation": "RSI en minimo extremo - rebote casi inevitable"},
                    "macd": {"histogram": -3.73, "trend": "decreciente"},
                    "adx": {"value": 41.7, "interpretation": "Tendencia bajista MUY FUERTE"},
                    "atr": {"value": 8.99, "suggested_sl": 13.48},
                    "emas": {
                        "ema_9": {"value": 158.76, "distance_pct": -14.03},
                        "ema_21": {"value": 172.28, "distance_pct": -20.78},
                        "ema_50": {"value": 189.08, "distance_pct": -27.82},
                        "ema_200": {"value": 220.16, "distance_pct": -38.01}
                    }
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 145, "type": "tecnico", "description": "Resistencia inmediata"},
                    {"level": 159, "type": "dinamico", "description": "EMA9"},
                    {"level": 172, "type": "dinamico", "description": "EMA21"}
                ],
                "supports": [
                    {"level": 130, "type": "psicologico", "description": "Nivel redondo"},
                    {"level": 120, "type": "historico", "description": "Soporte historico"},
                    {"level": 110, "type": "tecnico", "description": "Zona de demanda mayor"}
                ]
            },

            "divergences": {"detected": False},
            "technical_summary": "Colapso extremo en ORCL. RSI 20.1 es territorio de capitulacion. Extension de -38% vs EMA200 es historicamente insostenible. Rebote probable pero timing incierto."
        },

        "risk_manager": {
            "current_risk_assessment": "MUY ALTO",
            "risk_factors": [
                "Extension extrema del precio",
                "Sin soporte tecnico probado",
                "Posibles problemas fundamentales desconocidos",
                "Alta volatilidad actual"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 0.5,
                "recommended_position_size": "MINIMO - alta incertidumbre"
            },
            "atr_analysis": {"atr_1d": 8.99, "volatility_assessment": "ELEVADA"}
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "Extension extrema pero sin confirmacion de piso",
                "reasons": [
                    "Caida puede tener causas fundamentales desconocidas",
                    "Sin patron de reversa confirmado",
                    "Mejor esperar 1-2 sesiones de estabilizacion"
                ]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Rebote tecnico masivo - LONG especulativo",
                "probability": "45%",
                "trigger_conditions": [
                    "RSI cruza 25-30",
                    "Vela alcista con volumen",
                    "1-2 dias de consolidacion"
                ],
                "entry": {"zone_min": 130, "zone_max": 140},
                "stop_loss": {"price": 120},
                "take_profits": [
                    {"level": 1, "price": 155, "rr": "1:1.5"},
                    {"level": 2, "price": 170, "rr": "1:3"}
                ]
            }
        },

        "alerts": [
            {"condition": "RSI > 25", "current_value": 20.1, "target_value": 25, "priority": "ALTA"},
            {"condition": "Precio < $130", "current_value": 136.48, "target_value": 130, "priority": "ALTA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def create_eurusd_signal():
    """EUR/USD - Neutral, sin tendencia clara."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "EURUSD=X",
        "instrument_name": "Euro / US Dollar",
        "session": "forex 24/5",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.65,
            "summary": "Par en consolidacion sin direccion clara. RSI neutral (51.6). Esperar rompimiento de rango para tomar posicion."
        },

        "market_data": {
            "price": 1.18,
            "price_change_pct": -0.08,
            "volume_ratio": 1.0
        },

        "macro_analyst": {
            "environment": "NEUTRAL",
            "environment_description": "DXY estable. Diferencial de tasas favorece USD pero risk-off puede apoyar EUR como refugio parcial.",
            "correlations": {
                "DXY": {"value": 97.85, "change_pct": 0.03, "impact": "NEUTRAL"},
                "US10Y": {"value": 4.21, "change_pct": -1.52, "impact": "LIGERAMENTE NEGATIVO USD"}
            },
            "macro_bias": "NEUTRAL",
            "macro_reasoning": "Sin catalizador claro para mover el par. Yields bajando ligeramente favorece EUR, pero DXY estable. Esperar datos economicos o comentarios de bancos centrales."
        },

        "technical_analyst": {
            "overall_bias": "NEUTRAL",
            "structure": "Consolidacion lateral. Precio cerca de todas las EMAs (+/-1%).",

            "timeframes": {
                "1D": {
                    "bias": "NEUTRAL",
                    "price": 1.18,
                    "change_pct": -0.08,
                    "rsi": {"value": 51.6, "zone": "neutral"},
                    "macd": {"histogram": -0.002, "trend": "neutral"},
                    "adx": {"value": 33.7, "interpretation": "Tendencia presente pero perdiendo fuerza"},
                    "atr": {"value": 0.011, "suggested_sl": 0.0165},
                    "emas": {
                        "ema_9": {"value": 1.18, "distance_pct": -0.28},
                        "ema_21": {"value": 1.18, "distance_pct": 0.00},
                        "ema_50": {"value": 1.17, "distance_pct": 0.56},
                        "ema_200": {"value": 1.16, "distance_pct": 1.70}
                    }
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 1.19, "type": "tecnico", "description": "Resistencia reciente"},
                    {"level": 1.20, "type": "psicologico", "description": "Nivel redondo"}
                ],
                "supports": [
                    {"level": 1.17, "type": "dinamico", "description": "EMA50"},
                    {"level": 1.16, "type": "dinamico", "description": "EMA200"},
                    {"level": 1.15, "type": "psicologico", "description": "Soporte mayor"}
                ]
            },

            "divergences": {"detected": False},
            "technical_summary": "EURUSD en rango sin tendencia clara. Todos los indicadores neutrales. Operar rompimientos cuando ocurran, no anticipar."
        },

        "risk_manager": {
            "current_risk_assessment": "BAJO",
            "risk_factors": [
                "Volatilidad baja actualmente",
                "Eventos de bancos centrales pueden mover el par",
                "Sin setup claro = sin trade"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 1.0,
                "recommended_position_size": "NORMAL cuando haya setup"
            },
            "atr_analysis": {"atr_1d": 0.011, "volatility_assessment": "BAJA"}
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "Sin tendencia = sin edge",
                "reasons": [
                    "RSI perfectamente neutral (51.6)",
                    "Precio en medio de EMAs",
                    "MACD sin momentum",
                    "Esperar rompimiento de 1.17 o 1.19"
                ]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Breakout alcista - LONG",
                "probability": "30%",
                "trigger_conditions": ["Cierre diario > 1.19", "RSI > 55", "DXY rompe 97"],
                "entry": {"zone_min": 1.19, "zone_max": 1.195},
                "stop_loss": {"price": 1.175},
                "take_profits": [{"level": 1, "price": 1.21, "rr": "1:1.3"}]
            },
            "scenario_b": {
                "name": "Breakdown bajista - SHORT",
                "probability": "30%",
                "trigger_conditions": ["Cierre diario < 1.165", "DXY > 98.5"],
                "entry": {"zone_min": 1.16, "zone_max": 1.165},
                "stop_loss": {"price": 1.18},
                "take_profits": [{"level": 1, "price": 1.14, "rr": "1:1.5"}]
            }
        },

        "alerts": [
            {"condition": "Precio > 1.19", "current_value": 1.18, "target_value": 1.19, "priority": "MEDIA"},
            {"condition": "Precio < 1.165", "current_value": 1.18, "target_value": 1.165, "priority": "MEDIA"},
            {"condition": "DXY > 98.5 o < 97", "current_value": 97.85, "target_value": "98.5/97", "priority": "MEDIA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def create_usdmxn_signal():
    """USD/MXN - Bajista (peso mexicano fortaleciendose)."""
    signal_id = get_next_signal_id()

    return {
        "signal_id": signal_id,
        "timestamp": datetime.now().isoformat(),
        "instrument": "USDMXN=X",
        "instrument_name": "US Dollar / Mexican Peso",
        "session": "forex 24/5",

        "decision": {
            "action": "NO_TRADE",
            "direction": None,
            "confidence": 0.60,
            "summary": "Tendencia bajista (MXN fortaleciendose) pero perdiendo momentum. ADX muy alto (61.3) indica tendencia fuerte. Esperar pullback para SHORT (vender USD/MXN) o rompimiento de soporte."
        },

        "market_data": {
            "price": 17.39,
            "price_change_pct": 0.38,
            "volume_ratio": 1.0
        },

        "macro_analyst": {
            "environment": "FAVORABLE MXN",
            "environment_description": "Diferencial de tasas Mexico-USA sigue favoreciendo al peso. Nearshoring continua apoyando.",
            "correlations": {
                "DXY": {"value": 97.85, "change_pct": 0.03, "impact": "NEUTRAL"},
                "VIX": {"value": 21.77, "change_pct": 16.79, "impact": "MIXTO - risk-off pero carry trade sigue"}
            },
            "macro_bias": "BAJISTA USD/MXN (ALCISTA MXN)",
            "macro_reasoning": "Banxico mantiene tasas altas. Carry trade favorece MXN. Nearshoring estructuralmente positivo. Sin embargo, VIX alto puede provocar sell-off de EM si continua."
        },

        "technical_analyst": {
            "overall_bias": "BAJISTA",
            "structure": "Tendencia bajista madura. Precio arriba de EMA9 pero debajo de EMA21/50/200.",

            "timeframes": {
                "1D": {
                    "bias": "BAJISTA",
                    "price": 17.39,
                    "change_pct": 0.38,
                    "rsi": {"value": 40.9, "zone": "neutral bajo"},
                    "macd": {"histogram": 0.01, "trend": "creciente", "interpretation": "Momentum bajista perdiendo fuerza"},
                    "adx": {"value": 61.3, "interpretation": "Tendencia MUY FUERTE"},
                    "atr": {"value": 0.20, "suggested_sl": 0.30},
                    "emas": {
                        "ema_9": {"value": 17.36, "distance_pct": 0.19},
                        "ema_21": {"value": 17.50, "distance_pct": -0.61},
                        "ema_50": {"value": 17.78, "distance_pct": -2.18},
                        "ema_200": {"value": 18.26, "distance_pct": -4.78}
                    }
                }
            },

            "key_levels": {
                "resistances": [
                    {"level": 17.50, "type": "dinamico", "description": "EMA21"},
                    {"level": 17.78, "type": "dinamico", "description": "EMA50"},
                    {"level": 18.00, "type": "psicologico", "description": "Nivel redondo"}
                ],
                "supports": [
                    {"level": 17.30, "type": "tecnico", "description": "Soporte reciente"},
                    {"level": 17.00, "type": "psicologico", "description": "Nivel redondo"},
                    {"level": 16.80, "type": "historico", "description": "Soporte mayor"}
                ]
            },

            "divergences": {"detected": False},
            "technical_summary": "Tendencia bajista madura con ADX muy alto. MACD empezando a mejorar sugiere posible rebote tecnico. Esperar rechazo en EMA21 ($17.50) para short o rompimiento de $17.00 para acelerar."
        },

        "risk_manager": {
            "current_risk_assessment": "MODERADO",
            "risk_factors": [
                "Tendencia bajista madura puede estar agotandose",
                "VIX alto puede provocar flight to safety",
                "Noticias de USA/Mexico pueden mover el par",
                "Volatilidad de EM en ambiente risk-off"
            ],
            "position_sizing": {
                "max_risk_per_trade_pct": 1.0,
                "recommended_position_size": "NORMAL"
            },
            "atr_analysis": {"atr_1d": 0.20, "volatility_assessment": "NORMAL"}
        },

        "trade_reasoning": {
            "why_no_trade": {
                "summary": "Tendencia bajista pero en posible agotamiento",
                "reasons": [
                    "MACD mejorando sugiere momentum bajista decreciendo",
                    "RSI neutral (40.9) no extremo",
                    "Esperar confirmacion: rechazo en $17.50 o rompimiento de $17.00"
                ]
            }
        },

        "scenarios": {
            "scenario_a": {
                "name": "Continuation bajista - SHORT en pullback",
                "probability": "40%",
                "trigger_conditions": [
                    "Precio sube a $17.45-17.55 (zona EMA21)",
                    "RSI sube a 50-55 y gira",
                    "Vela de rechazo en resistencia"
                ],
                "entry": {"zone_min": 17.45, "zone_max": 17.55},
                "stop_loss": {"price": 17.80},
                "take_profits": [
                    {"level": 1, "price": 17.20, "rr": "1:1"},
                    {"level": 2, "price": 17.00, "rr": "1:1.8"}
                ]
            },
            "scenario_b": {
                "name": "Breakout bajista - SHORT",
                "probability": "35%",
                "trigger_conditions": ["Cierre diario < $17.00", "Volumen alto"],
                "entry": {"zone_min": 16.95, "zone_max": 17.00},
                "stop_loss": {"price": 17.30},
                "take_profits": [{"level": 1, "price": 16.80, "rr": "1:0.5"}]
            },
            "scenario_c": {
                "name": "Reversa a EMA50 - LONG",
                "probability": "25%",
                "trigger_conditions": ["VIX continua subiendo > 25", "Flight to safety de EM"],
                "entry": {"zone_min": 17.40, "zone_max": 17.55},
                "stop_loss": {"price": 17.20},
                "take_profits": [{"level": 1, "price": 17.80, "rr": "1:1.5"}]
            }
        },

        "alerts": [
            {"condition": "Precio > $17.50 (EMA21)", "current_value": 17.39, "target_value": 17.50, "priority": "ALTA"},
            {"condition": "Precio < $17.00", "current_value": 17.39, "target_value": 17.00, "priority": "ALTA"},
            {"condition": "VIX > 25", "current_value": 21.77, "target_value": 25, "priority": "MEDIA"}
        ],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "2026-02-06T18:00:00-06:00",
            "status": "active",
            "version": "2.0"
        }
    }


def main():
    """Genera y guarda todas las senales."""

    signals_to_create = [
        ("BTC-USD", create_btc_signal),
        ("NVDA", create_nvda_signal),
        ("TSLA", create_tsla_signal),
        ("MSFT", create_msft_signal),
        ("ORCL", create_orcl_signal),
        ("EURUSD", create_eurusd_signal),
        ("USDMXN", create_usdmxn_signal),
    ]

    print("=" * 60)
    print("  SACTI Trading AI - Generando Senales Multi-Activo")
    print("  Fecha: 2026-02-06")
    print("=" * 60)

    for name, create_func in signals_to_create:
        print(f"\n>> Procesando {name}...")
        try:
            signal = create_func()
            result = save_signal(signal)
            print(f"   Signal ID: {signal['signal_id']}")
            print(f"   Decision: {signal['decision']['action']}")
            print(f"   Archivos: {result.get('json', 'N/A')}")
        except Exception as e:
            print(f"   ERROR: {e}")

    print("\n" + "=" * 60)
    print("  Generacion completada!")
    print("=" * 60)


if __name__ == "__main__":
    main()
