"""
SACTI Trading AI — Sistema Automatizado de Analisis

Comando unico que ejecuta todo el flujo:
1. Recopila datos de mercado
2. Genera analisis multi-agente automatico
3. Guarda senal en JSON
4. Genera reporte HTML
5. Genera grafico AMCharts
6. Abre el reporte (opcional)

Uso:
    python sacti.py GC=F              # Analiza Gold
    python sacti.py NVDA TSLA MSFT    # Analiza multiples activos
    python sacti.py --all             # Analiza todos los activos configurados
    python sacti.py GC=F --open       # Analiza y abre el reporte
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from config.default_config import DEFAULT_CONFIG
from data.providers.yfinance_provider import YFinanceProvider
from data.indicators.technical import TechnicalIndicators
from signal_manager import save_signal, get_next_signal_id
from chart_generator import generate_chart_html

# Configuracion de activos conocidos
KNOWN_ASSETS = {
    # Futuros / Commodities
    "NQ=F": {"name": "Nasdaq 100 Futures", "type": "futures", "session": "futures"},
    "ES=F": {"name": "S&P 500 Futures", "type": "futures", "session": "futures"},
    "GC=F": {"name": "Gold Futures (XAUUSD)", "type": "commodity", "session": "futures"},
    "SI=F": {"name": "Silver Futures (XAGUSD)", "type": "commodity", "session": "futures"},
    "CL=F": {"name": "Crude Oil WTI (USOIL)", "type": "commodity", "session": "futures"},

    # Aliases para commodities (mapean al mismo ticker)
    "XAUUSD": {"name": "Gold (XAUUSD)", "type": "commodity", "session": "futures", "alias": "GC=F"},
    "XAGUSD": {"name": "Silver (XAGUSD)", "type": "commodity", "session": "futures", "alias": "SI=F"},
    "USOIL": {"name": "Crude Oil WTI (USOIL)", "type": "commodity", "session": "futures", "alias": "CL=F"},

    # Crypto
    "BTC-USD": {"name": "Bitcoin", "type": "crypto", "session": "24/7"},
    "ETH-USD": {"name": "Ethereum", "type": "crypto", "session": "24/7"},

    # Acciones Tech - Magnificent 7
    "NVDA": {"name": "NVIDIA Corporation", "type": "stock", "session": "regular"},
    "TSLA": {"name": "Tesla Inc.", "type": "stock", "session": "regular"},
    "MSFT": {"name": "Microsoft Corporation", "type": "stock", "session": "regular"},
    "AAPL": {"name": "Apple Inc.", "type": "stock", "session": "regular"},
    "GOOGL": {"name": "Alphabet Inc. (Class A)", "type": "stock", "session": "regular"},
    "GOOG": {"name": "Alphabet Inc. (Class C)", "type": "stock", "session": "regular"},
    "META": {"name": "Meta Platforms Inc.", "type": "stock", "session": "regular"},
    "AMZN": {"name": "Amazon.com Inc.", "type": "stock", "session": "regular"},

    # Otras acciones
    "ORCL": {"name": "Oracle Corporation", "type": "stock", "session": "regular"},
    "AMD": {"name": "Advanced Micro Devices", "type": "stock", "session": "regular"},
    "INTC": {"name": "Intel Corporation", "type": "stock", "session": "regular"},
    "NFLX": {"name": "Netflix Inc.", "type": "stock", "session": "regular"},

    # Forex
    "EURUSD=X": {"name": "Euro / US Dollar", "type": "forex", "session": "forex 24/5"},
    "GBPUSD=X": {"name": "British Pound / US Dollar", "type": "forex", "session": "forex 24/5"},
    "USDJPY=X": {"name": "US Dollar / Japanese Yen", "type": "forex", "session": "forex 24/5"},
    "USDMXN=X": {"name": "US Dollar / Mexican Peso", "type": "forex", "session": "forex 24/5"},
    "USDCAD=X": {"name": "US Dollar / Canadian Dollar", "type": "forex", "session": "forex 24/5"},
}

# Activos por defecto para --all
DEFAULT_WATCHLIST = [
    # Indices/Futuros
    "NQ=F",
    # Commodities
    "XAUUSD",
    "XAGUSD",
    "USOIL",
    # Crypto
    "BTC-USD",
    # Tech Stocks (Magnificent 7)
    "NVDA",
    "TSLA",
    "MSFT",
    "META",
    "GOOG",
    "AAPL",
    "AMZN",
    # Forex
    "USDMXN=X",
]


class MarketAnalyzer:
    """Analizador de mercado automatizado."""

    def __init__(self):
        self.provider = YFinanceProvider(cache_dir=DEFAULT_CONFIG["data_cache_dir"])
        self.indicators = TechnicalIndicators(config=DEFAULT_CONFIG.get("indicators"))

    def get_market_context(self) -> Dict[str, Any]:
        """Obtiene contexto macro del mercado."""
        context = {}

        related = {
            "VIX": "^VIX",
            "SP500": "^GSPC",
            "US10Y": "^TNX",
            "DXY": "DX-Y.NYB",
        }

        for name, ticker in related.items():
            try:
                df = self.provider.get_price_data(ticker, timeframe="1D", period_str="5d")
                if not df.empty:
                    last = df.iloc[-1]
                    prev = df.iloc[-2] if len(df) > 1 else last
                    context[name] = {
                        "value": round(last["Close"], 2),
                        "change_pct": round((last["Close"] - prev["Close"]) / prev["Close"] * 100, 2),
                    }
            except Exception:
                context[name] = {"value": None, "change_pct": 0}

        return context

    def analyze_timeframe(self, ticker: str, timeframe: str, period: str) -> Dict[str, Any]:
        """Analiza un timeframe especifico."""
        try:
            df = self.provider.get_price_data(ticker, timeframe=timeframe, period_str=period)

            if df.empty:
                return {"error": "Sin datos"}

            df = self.indicators.calculate_all(df)
            summary = self.indicators.get_summary(df)

            return {
                "price": summary.get("precio_actual"),
                "change_pct": summary.get("cambio_pct", 0),
                "bias": summary.get("bias_tecnico", "neutral"),
                "rsi": summary.get("rsi", {}),
                "macd": summary.get("macd", {}),
                "adx": summary.get("adx", {}),
                "atr": summary.get("atr", {}),
                "vwap": summary.get("vwap", {}),
                "volume": summary.get("volumen", {}),
                "emas": summary.get("emas", {}),
                "signals": summary.get("señales", {}),
            }
        except Exception as e:
            return {"error": str(e)}

    def determine_action(self, tf_analysis: Dict) -> Tuple[str, float, str]:
        """
        Determina la accion basada en el analisis tecnico.

        Returns:
            Tuple de (action, confidence, reason)
        """
        daily = tf_analysis.get("1D", {})
        hourly = tf_analysis.get("1H", {})
        m15 = tf_analysis.get("15m", {})

        if daily.get("error") or hourly.get("error"):
            return "NO_TRADE", 0.5, "Datos insuficientes para analisis"

        # Extraer indicadores clave
        rsi_daily = daily.get("rsi", {}).get("valor", 50)
        rsi_1h = hourly.get("rsi", {}).get("valor", 50)
        bias_daily = daily.get("bias", "").upper()
        bias_1h = hourly.get("bias", "").upper()
        adx_daily = daily.get("adx", {}).get("valor", 20)
        macd_hist = daily.get("macd", {}).get("histograma", 0)

        # Señales de EMAs
        ema_signal = daily.get("signals", {}).get("ema_cross", "neutral")

        # Logica de decision
        long_score = 0
        short_score = 0
        reasons = []

        # RSI
        if rsi_daily < 30:
            long_score += 2
            reasons.append(f"RSI diario en sobreventa ({rsi_daily:.1f})")
        elif rsi_daily < 40:
            long_score += 1
            reasons.append(f"RSI diario debil ({rsi_daily:.1f})")
        elif rsi_daily > 70:
            short_score += 2
            reasons.append(f"RSI diario en sobrecompra ({rsi_daily:.1f})")
        elif rsi_daily > 60:
            short_score += 1
            reasons.append(f"RSI diario fuerte ({rsi_daily:.1f})")

        # Bias
        if "ALCISTA" in bias_daily:
            long_score += 2
            reasons.append(f"Bias diario alcista")
        elif "BAJISTA" in bias_daily:
            short_score += 2
            reasons.append(f"Bias diario bajista")

        if "ALCISTA" in bias_1h:
            long_score += 1
        elif "BAJISTA" in bias_1h:
            short_score += 1

        # EMA Cross
        if ema_signal == "bullish":
            long_score += 1.5
            reasons.append("Cruce de EMAs alcista")
        elif ema_signal == "bearish":
            short_score += 1.5
            reasons.append("Cruce de EMAs bajista")

        # ADX (fuerza de tendencia)
        trend_strength = ""
        if adx_daily > 40:
            trend_strength = "muy fuerte"
        elif adx_daily > 25:
            trend_strength = "fuerte"
        elif adx_daily > 20:
            trend_strength = "presente"
        else:
            trend_strength = "debil"
            # Reducir scores si no hay tendencia clara
            long_score *= 0.7
            short_score *= 0.7

        # MACD
        if macd_hist > 0:
            long_score += 0.5
        elif macd_hist < 0:
            short_score += 0.5

        # Determinar accion
        score_diff = long_score - short_score
        max_score = max(long_score, short_score)

        # Calcular confianza
        confidence = min(0.9, 0.5 + (max_score / 10))

        # Umbrales para decision
        if score_diff >= 2 and long_score >= 3:
            action = "LONG"
            summary = f"Señales tecnicas favorecen LONG. Tendencia {trend_strength}. " + "; ".join(reasons[:3])
        elif score_diff <= -2 and short_score >= 3:
            action = "SHORT"
            summary = f"Señales tecnicas favorecen SHORT. Tendencia {trend_strength}. " + "; ".join(reasons[:3])
        else:
            action = "NO_TRADE"
            confidence = max(0.6, confidence)
            if abs(score_diff) < 1:
                summary = f"Señales mixtas, sin direccion clara. Tendencia {trend_strength}. Esperar mejor setup."
            elif long_score > short_score:
                summary = f"Sesgo alcista pero sin confirmacion suficiente. " + "; ".join(reasons[:2])
            else:
                summary = f"Sesgo bajista pero sin confirmacion suficiente. " + "; ".join(reasons[:2])

        return action, confidence, summary

    def calculate_levels(self, tf_analysis: Dict, action: str) -> Dict[str, List]:
        """Calcula niveles de soporte y resistencia."""
        daily = tf_analysis.get("1D", {})
        hourly = tf_analysis.get("1H", {})

        price = daily.get("price", 0)
        emas_daily = daily.get("emas", {})
        emas_hourly = hourly.get("emas", {})
        atr = daily.get("atr", {}).get("valor", 0)

        resistances = []
        supports = []

        # EMAs como niveles dinamicos
        for ema_name, ema_data in emas_daily.items():
            ema_val = ema_data.get("valor", 0)
            if ema_val and ema_val > price:
                resistances.append({
                    "level": round(ema_val, 2),
                    "type": "dinamico",
                    "description": f"{ema_name.upper()} diaria"
                })
            elif ema_val and ema_val < price:
                supports.append({
                    "level": round(ema_val, 2),
                    "type": "dinamico",
                    "description": f"{ema_name.upper()} diaria"
                })

        # Niveles psicologicos
        if price > 100:
            round_level = round(price / 100) * 100
            if round_level > price:
                resistances.append({
                    "level": round_level,
                    "type": "psicologico",
                    "description": "Nivel redondo"
                })
            else:
                supports.append({
                    "level": round_level,
                    "type": "psicologico",
                    "description": "Nivel redondo"
                })

        # Ordenar
        resistances.sort(key=lambda x: x["level"])
        supports.sort(key=lambda x: x["level"], reverse=True)

        return {
            "resistances": resistances[:5],
            "supports": supports[:5]
        }

    def generate_scenarios(self, tf_analysis: Dict, action: str, levels: Dict) -> Dict:
        """Genera escenarios de trading."""
        daily = tf_analysis.get("1D", {})
        price = daily.get("price", 0)
        atr = daily.get("atr", {}).get("valor", price * 0.02)  # Default 2%

        scenarios = {}

        if action == "LONG":
            # Escenario principal: entrada en soporte
            entry_zone = levels["supports"][0]["level"] if levels["supports"] else price * 0.99
            sl = entry_zone - (atr * 1.5)
            tp1 = entry_zone + (atr * 1.5)
            tp2 = entry_zone + (atr * 3)

            scenarios["scenario_a"] = {
                "name": "LONG - Entrada en soporte",
                "probability": "50%",
                "trigger_conditions": [
                    f"Precio retrocede a zona ${entry_zone:,.2f}",
                    "RSI muestra divergencia o rebota",
                    "Vela de rechazo alcista en soporte"
                ],
                "entry": {
                    "type": "limit",
                    "zone_min": round(entry_zone * 0.998, 2),
                    "zone_max": round(entry_zone * 1.002, 2),
                    "ideal_entry": round(entry_zone, 2)
                },
                "stop_loss": {
                    "price": round(sl, 2),
                    "distance_pts": round(entry_zone - sl, 2),
                    "reason": "Debajo del soporte - invalida setup"
                },
                "take_profits": [
                    {"level": 1, "price": round(tp1, 2), "rr": "1:1.5", "reason": "Primera resistencia"},
                    {"level": 2, "price": round(tp2, 2), "rr": "1:3", "reason": "Extension del movimiento"}
                ]
            }

        elif action == "SHORT":
            # Escenario principal: entrada en resistencia
            entry_zone = levels["resistances"][0]["level"] if levels["resistances"] else price * 1.01
            sl = entry_zone + (atr * 1.5)
            tp1 = entry_zone - (atr * 1.5)
            tp2 = entry_zone - (atr * 3)

            scenarios["scenario_a"] = {
                "name": "SHORT - Entrada en resistencia",
                "probability": "50%",
                "trigger_conditions": [
                    f"Precio sube a zona ${entry_zone:,.2f}",
                    "RSI en sobrecompra o divergencia bajista",
                    "Vela de rechazo bajista en resistencia"
                ],
                "entry": {
                    "type": "limit",
                    "zone_min": round(entry_zone * 0.998, 2),
                    "zone_max": round(entry_zone * 1.002, 2),
                    "ideal_entry": round(entry_zone, 2)
                },
                "stop_loss": {
                    "price": round(sl, 2),
                    "distance_pts": round(sl - entry_zone, 2),
                    "reason": "Arriba de resistencia - invalida setup"
                },
                "take_profits": [
                    {"level": 1, "price": round(tp1, 2), "rr": "1:1.5", "reason": "Primer soporte"},
                    {"level": 2, "price": round(tp2, 2), "rr": "1:3", "reason": "Extension del movimiento"}
                ]
            }
        else:
            # NO_TRADE - escenarios condicionales
            scenarios["scenario_a"] = {
                "name": "Esperar confirmacion alcista",
                "probability": "35%",
                "trigger_conditions": [
                    "RSI cruza arriba de 50",
                    "Precio rompe resistencia inmediata",
                    "Volumen confirma el movimiento"
                ],
                "entry": {"type": "esperar"},
                "stop_loss": {"price": None, "reason": "Definir al activarse"},
                "take_profits": []
            }
            scenarios["scenario_b"] = {
                "name": "Esperar confirmacion bajista",
                "probability": "35%",
                "trigger_conditions": [
                    "RSI cruza debajo de 50",
                    "Precio rompe soporte inmediato",
                    "Volumen confirma el movimiento"
                ],
                "entry": {"type": "esperar"},
                "stop_loss": {"price": None, "reason": "Definir al activarse"},
                "take_profits": []
            }

        return scenarios

    def generate_alerts(self, tf_analysis: Dict, levels: Dict) -> List[Dict]:
        """Genera alertas basadas en el analisis."""
        daily = tf_analysis.get("1D", {})
        price = daily.get("price", 0)
        rsi = daily.get("rsi", {}).get("valor", 50)

        alerts = []

        # Alertas de RSI
        if rsi < 35:
            alerts.append({
                "condition": "RSI saliendo de sobreventa (> 30)",
                "current_value": round(rsi, 1),
                "target_value": 30,
                "interpretation": "Posible senal de rebote",
                "priority": "ALTA"
            })
        elif rsi > 65:
            alerts.append({
                "condition": "RSI entrando en sobrecompra (> 70)",
                "current_value": round(rsi, 1),
                "target_value": 70,
                "interpretation": "Posible senal de techo",
                "priority": "ALTA"
            })

        # Alertas de niveles
        for res in levels["resistances"][:2]:
            alerts.append({
                "condition": f"Precio alcanza resistencia ${res['level']:,.2f}",
                "current_value": round(price, 2),
                "target_value": res["level"],
                "interpretation": res["description"],
                "priority": "MEDIA"
            })

        for sup in levels["supports"][:2]:
            alerts.append({
                "condition": f"Precio alcanza soporte ${sup['level']:,.2f}",
                "current_value": round(price, 2),
                "target_value": sup["level"],
                "interpretation": sup["description"],
                "priority": "MEDIA"
            })

        return alerts[:6]  # Max 6 alertas

    def analyze(self, ticker: str) -> Dict[str, Any]:
        """
        Ejecuta el analisis completo para un ticker.

        Returns:
            Diccionario con la senal completa lista para guardar.
        """
        # Resolver aliases (XAUUSD -> GC=F, USOIL -> CL=F, etc.)
        asset_info = KNOWN_ASSETS.get(ticker, {
            "name": ticker,
            "type": "unknown",
            "session": "regular"
        })

        # Si tiene alias, usar el ticker real para datos pero mantener nombre original
        original_ticker = ticker
        if "alias" in asset_info:
            ticker = asset_info["alias"]
            asset_info = {**KNOWN_ASSETS.get(ticker, asset_info), "display_name": original_ticker}

        print(f"\n{'='*60}")
        print(f"  Analizando: {original_ticker}" + (f" ({ticker})" if ticker != original_ticker else ""))
        print(f"{'='*60}")

        # 1. Contexto macro
        print("  [1/6] Obteniendo contexto macro...")
        macro_context = self.get_market_context()

        # Determinar ambiente
        vix = macro_context.get("VIX", {}).get("value", 20)
        if vix and vix < 15:
            environment = "RISK-ON"
            env_desc = "Baja volatilidad, apetito por riesgo"
        elif vix and vix < 20:
            environment = "NEUTRAL"
            env_desc = "Volatilidad normal"
        elif vix and vix < 25:
            environment = "CAUTELOSO"
            env_desc = "Volatilidad elevada, precaucion"
        else:
            environment = "RISK-OFF"
            env_desc = "Alta volatilidad, aversion al riesgo"

        # 2. Analisis multi-timeframe
        print("  [2/6] Analizando timeframes...")
        tf_config = {
            "1D": "3mo",
            "1H": "1mo",
            "15m": "5d",
            "5m": "5d"
        }

        tf_analysis = {}
        for tf, period in tf_config.items():
            tf_analysis[tf] = self.analyze_timeframe(ticker, tf, period)

        # 3. Determinar accion
        print("  [3/6] Determinando accion...")
        action, confidence, summary = self.determine_action(tf_analysis)

        # 4. Calcular niveles
        print("  [4/6] Calculando niveles clave...")
        levels = self.calculate_levels(tf_analysis, action)

        # 5. Generar escenarios
        print("  [5/6] Generando escenarios...")
        scenarios = self.generate_scenarios(tf_analysis, action, levels)

        # 6. Generar alertas
        print("  [6/6] Configurando alertas...")
        alerts = self.generate_alerts(tf_analysis, levels)

        # Construir senal completa
        daily = tf_analysis.get("1D", {})

        # Usar ticker original (alias) para el nombre si existe
        display_ticker = asset_info.get("display_name", ticker)

        signal = {
            "signal_id": get_next_signal_id(),
            "timestamp": datetime.now().isoformat(),
            "instrument": display_ticker,
            "instrument_name": asset_info["name"],
            "session": asset_info["session"],

            "decision": {
                "action": action,
                "direction": "BUY" if action == "LONG" else "SELL" if action == "SHORT" else None,
                "confidence": confidence,
                "summary": summary
            },

            "market_data": {
                "price": daily.get("price", 0),
                "price_change_pct": daily.get("change_pct", 0),
                "volume_ratio": daily.get("volume", {}).get("ratio_vs_promedio", 1)
            },

            "macro_analyst": {
                "environment": environment,
                "environment_description": env_desc,
                "correlations": {
                    name: {
                        "value": data.get("value"),
                        "change_pct": data.get("change_pct", 0),
                        "interpretation": ""
                    }
                    for name, data in macro_context.items()
                },
                "macro_bias": "ALCISTA" if environment == "RISK-ON" else "BAJISTA" if environment == "RISK-OFF" else "NEUTRAL",
                "macro_reasoning": f"Ambiente {environment}. VIX en {vix}. {env_desc}."
            },

            "technical_analyst": {
                "overall_bias": daily.get("bias", "NEUTRAL").upper(),
                "structure": f"Precio en ${daily.get('price', 0):,.2f}. RSI {daily.get('rsi', {}).get('valor', 50):.1f}. ADX {daily.get('adx', {}).get('valor', 20):.1f}.",
                "structure_description": summary,
                "timeframes": {
                    tf: {
                        "description": {"1D": "Contexto diario", "1H": "Tendencia intradia", "15m": "Confirmacion", "5m": "Entrada/salida"}.get(tf, tf),
                        "bias": data.get("bias", "neutral"),
                        "price": data.get("price"),
                        "change_pct": data.get("change_pct", 0),
                        "rsi": data.get("rsi", {}),
                        "macd": data.get("macd", {}),
                        "adx": data.get("adx", {}),
                        "atr": data.get("atr", {}),
                        "volume": data.get("volume", {}),
                        "emas": data.get("emas", {}),
                        "signals": data.get("signals", {})
                    }
                    for tf, data in tf_analysis.items() if not data.get("error")
                },
                "key_levels": levels,
                "divergences": {
                    "detected": False,
                    "type": None,
                    "description": "Analisis automatico - revisar manualmente para divergencias"
                },
                "technical_summary": summary
            },

            "risk_manager": {
                "current_risk_assessment": "ALTO" if vix and vix > 25 else "MODERADO" if vix and vix > 18 else "BAJO",
                "risk_factors": [
                    f"VIX en {vix}" if vix else "VIX no disponible",
                    f"ATR diario: {daily.get('atr', {}).get('valor', 0):.2f}",
                    f"Volumen {daily.get('volume', {}).get('nivel', 'normal')}"
                ],
                "position_sizing": {
                    "max_risk_per_trade_pct": 1.0,
                    "max_daily_loss_pct": 3.0,
                    "max_trades_per_day": 5,
                    "recommended_position_size": "NORMAL" if action != "NO_TRADE" else "N/A"
                },
                "atr_analysis": {
                    "atr_1d": daily.get("atr", {}).get("valor"),
                    "volatility_assessment": "ALTA" if daily.get("atr", {}).get("valor", 0) > daily.get("price", 1) * 0.03 else "NORMAL"
                },
                "suggested_parameters": {
                    "stop_loss_method": "ATR-based",
                    "stop_loss_multiplier": 1.5,
                    "take_profit_min_rr": 1.5,
                    "trailing_stop_activation": "1R de profit"
                }
            },

            "trade_reasoning": {
                "why_trade" if action != "NO_TRADE" else "why_no_trade": {
                    "summary": summary,
                    "reasons": [
                        f"Bias tecnico: {daily.get('bias', 'neutral')}",
                        f"RSI: {daily.get('rsi', {}).get('valor', 50):.1f} ({daily.get('rsi', {}).get('zona', 'neutral')})",
                        f"Tendencia ADX: {daily.get('adx', {}).get('fuerza_tendencia', 'N/A')}",
                        f"EMA signal: {daily.get('signals', {}).get('ema_cross', 'neutral')}"
                    ]
                }
            },

            "scenarios": scenarios,
            "alerts": alerts,

            "metadata": {
                "analyst": "SACTI Trading AI (Automatizado)",
                "model": "rule-based-v1",
                "analysis_type": "automated",
                "agents_used": ["technical_analyst", "macro_analyst", "risk_manager"],
                "valid_until": (datetime.now() + timedelta(hours=12)).isoformat(),
                "next_review": (datetime.now() + timedelta(hours=6)).isoformat(),
                "status": "active",
                "version": "2.0"
            }
        }

        print(f"\n  >> Decision: {action} (Confianza: {confidence:.0%})")

        return signal


def run_analysis(tickers: List[str], open_report: bool = False) -> List[Path]:
    """
    Ejecuta el flujo completo para una lista de tickers.

    Returns:
        Lista de paths a los reportes generados.
    """
    analyzer = MarketAnalyzer()
    results = []

    print("\n" + "=" * 60)
    print("  SACTI Trading AI — Analisis Automatizado")
    print(f"  Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"  Activos: {', '.join(tickers)}")
    print("=" * 60)

    for ticker in tickers:
        try:
            # 1. Analizar
            signal = analyzer.analyze(ticker)

            # 2. Guardar senal (auto-genera HTML)
            print(f"\n  Guardando senal...")
            result = save_signal(signal)

            # 3. Generar grafico
            print(f"  Generando grafico...")
            chart_path = generate_chart_html(signal, timeframe="1H")

            results.append({
                "ticker": ticker,
                "action": signal["decision"]["action"],
                "confidence": signal["decision"]["confidence"],
                "json_path": result.get("json"),
                "html_path": result.get("html"),
                "chart_path": chart_path
            })

            print(f"  [OK] {ticker} completado")

        except Exception as e:
            print(f"  [ERROR] {ticker}: {e}")
            results.append({
                "ticker": ticker,
                "error": str(e)
            })

    # Resumen final
    print("\n" + "=" * 60)
    print("  RESUMEN")
    print("=" * 60)

    for r in results:
        if "error" in r:
            print(f"  [{r['ticker']}] ERROR: {r['error']}")
        else:
            action_symbol = "[+]" if r["action"] == "LONG" else "[-]" if r["action"] == "SHORT" else "[=]"
            print(f"  {action_symbol} {r['ticker']:12} {r['action']:10} ({r['confidence']:.0%})")

    print("=" * 60)

    # Abrir reporte si se solicito
    if open_report and results and "html_path" in results[-1]:
        html_path = results[-1]["html_path"]
        print(f"\n  Abriendo reporte: {html_path}")
        if sys.platform == "win32":
            subprocess.run(["start", "", str(html_path)], shell=True)
        elif sys.platform == "darwin":
            subprocess.run(["open", str(html_path)])
        else:
            subprocess.run(["xdg-open", str(html_path)])

    return results


def main():
    parser = argparse.ArgumentParser(
        description="SACTI Trading AI — Sistema Automatizado de Analisis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python sacti.py GC=F              # Analiza Gold
  python sacti.py NVDA TSLA MSFT    # Analiza multiples activos
  python sacti.py --all             # Analiza watchlist por defecto
  python sacti.py GC=F --open       # Analiza y abre el reporte
  python sacti.py --list            # Lista activos disponibles
        """
    )

    parser.add_argument("tickers", nargs="*", help="Tickers a analizar (ej: GC=F NVDA BTC-USD)")
    parser.add_argument("--all", action="store_true", help="Analizar todos los activos del watchlist")
    parser.add_argument("--open", action="store_true", help="Abrir el reporte al terminar")
    parser.add_argument("--list", action="store_true", help="Listar activos disponibles")

    args = parser.parse_args()

    if args.list:
        print("\nActivos disponibles:")
        print("-" * 50)
        for ticker, info in sorted(KNOWN_ASSETS.items()):
            print(f"  {ticker:12} {info['name']:30} [{info['type']}]")
        print(f"\nWatchlist por defecto (--all):")
        print(f"  {', '.join(DEFAULT_WATCHLIST)}")
        return

    if args.all:
        tickers = DEFAULT_WATCHLIST
    elif args.tickers:
        tickers = args.tickers
    else:
        parser.print_help()
        return

    run_analysis(tickers, open_report=args.open)


if __name__ == "__main__":
    main()
