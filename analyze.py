"""
SACTI Trading AI — Script de Analisis para Claude Code.

Este script recopila todos los datos necesarios para que Claude Code
actue como el sistema multi-agente de trading.

Uso:
    python analyze.py --ticker NQ=F
    python analyze.py --ticker NQ=F --output json
"""

import argparse
import json
import sys
from datetime import datetime
from typing import Dict, Any

from config.default_config import DEFAULT_CONFIG
from data.providers.yfinance_provider import YFinanceProvider
from data.indicators.technical import TechnicalIndicators


def get_market_context(provider: YFinanceProvider) -> Dict[str, Any]:
    """Obtiene datos de mercados correlacionados (VIX, DXY, etc.)."""
    context = {}

    related = {
        "VIX": "^VIX",
        "SP500": "^GSPC",
        "US10Y": "^TNX",
        "DXY": "DX-Y.NYB",
    }

    for name, ticker in related.items():
        try:
            df = provider.get_price_data(ticker, timeframe="1D", period_str="5d")
            if not df.empty:
                last = df.iloc[-1]
                prev = df.iloc[-2] if len(df) > 1 else last
                context[name] = {
                    "precio": round(last["Close"], 2),
                    "cambio_pct": round((last["Close"] - prev["Close"]) / prev["Close"] * 100, 2),
                }
        except Exception:
            context[name] = {"precio": "N/A", "cambio_pct": "N/A"}

    return context


def get_multi_timeframe_analysis(
    ticker: str,
    provider: YFinanceProvider,
    indicators: TechnicalIndicators,
) -> Dict[str, Any]:
    """Obtiene analisis en multiples timeframes."""

    # Timeframes para day trading
    timeframes_config = {
        "1D": {"period": "3mo", "description": "Contexto diario"},
        "1H": {"period": "1mo", "description": "Tendencia intrad\u00eda"},
        "15m": {"period": "5d", "description": "Confirmacion"},
        "5m": {"period": "5d", "description": "Entrada/salida"},
    }

    analysis = {}

    for tf, config in timeframes_config.items():
        try:
            df = provider.get_price_data(
                ticker=ticker,
                timeframe=tf,
                period_str=config["period"],
            )

            if df.empty:
                analysis[tf] = {"error": "Sin datos"}
                continue

            # Calcular indicadores
            df = indicators.calculate_all(df)
            summary = indicators.get_summary(df)

            # Ultimas velas para contexto
            recent = df.tail(10)[["Open", "High", "Low", "Close", "Volume"]].copy()
            recent_list = []
            for idx, row in recent.iterrows():
                recent_list.append({
                    "datetime": str(idx),
                    "open": round(row["Open"], 2),
                    "high": round(row["High"], 2),
                    "low": round(row["Low"], 2),
                    "close": round(row["Close"], 2),
                    "volume": int(row["Volume"]),
                })

            analysis[tf] = {
                "descripcion": config["description"],
                "barras_totales": len(df),
                "resumen": summary,
                "ultimas_velas": recent_list,
            }

        except Exception as e:
            analysis[tf] = {"error": str(e)}

    return analysis


def get_news(provider: YFinanceProvider, ticker: str) -> list:
    """Obtiene noticias recientes."""
    try:
        news = provider.get_news(ticker, limit=5)
        return news
    except Exception:
        return []


def format_for_claude(data: Dict[str, Any]) -> str:
    """Formatea los datos para que Claude los analice facilmente."""

    lines = []
    lines.append("=" * 70)
    lines.append("  DATOS DE MERCADO PARA ANALISIS - SACTI Trading AI")
    lines.append("  Generado: " + data["timestamp"])
    lines.append("=" * 70)

    # Contexto de mercado
    lines.append("\n## CONTEXTO DE MERCADO (Correlaciones)")
    lines.append("-" * 50)
    ctx = data.get("market_context", {})
    for name, values in ctx.items():
        precio = values.get("precio", "N/A")
        cambio = values.get("cambio_pct", "N/A")
        if cambio != "N/A":
            lines.append(f"  {name:8}: {precio:>10}  ({cambio:+.2f}%)")
        else:
            lines.append(f"  {name:8}: {precio}")

    # Interpretacion del contexto
    vix = ctx.get("VIX", {}).get("precio", 20)
    if isinstance(vix, (int, float)):
        if vix < 15:
            lines.append("\n  >> Ambiente: RISK-ON (VIX bajo)")
        elif vix < 20:
            lines.append("\n  >> Ambiente: NEUTRAL")
        elif vix < 25:
            lines.append("\n  >> Ambiente: CAUTELOSO (VIX elevado)")
        else:
            lines.append("\n  >> Ambiente: RISK-OFF (VIX alto, alta volatilidad)")

    # Analisis multi-timeframe
    lines.append("\n" + "=" * 70)
    lines.append("## ANALISIS MULTI-TIMEFRAME: " + data["ticker"])
    lines.append("=" * 70)

    mtf = data.get("multi_timeframe", {})

    for tf in ["1D", "1H", "15m", "5m"]:
        tf_data = mtf.get(tf, {})
        if "error" in tf_data:
            lines.append(f"\n### {tf}: Error - {tf_data['error']}")
            continue

        resumen = tf_data.get("resumen", {})
        lines.append(f"\n### TIMEFRAME: {tf} ({tf_data.get('descripcion', '')})")
        lines.append("-" * 50)
        lines.append(f"  Precio:        ${resumen.get('precio_actual', 'N/A'):,.2f}")
        lines.append(f"  Cambio:        {resumen.get('cambio_pct', 0):+.3f}%")
        lines.append(f"  Bias:          {resumen.get('bias_tecnico', 'N/A').upper()}")

        # RSI
        rsi = resumen.get("rsi", {})
        lines.append(f"  RSI:           {rsi.get('valor', 'N/A'):.1f} ({rsi.get('zona', 'N/A')})")

        # MACD
        macd = resumen.get("macd", {})
        lines.append(f"  MACD Hist:     {macd.get('histograma', 0):.2f} ({macd.get('tendencia_histograma', 'N/A')})")

        # ADX
        adx = resumen.get("adx", {})
        adx_val = adx.get('valor', 0)
        if adx_val and adx_val == adx_val:  # Check for NaN
            lines.append(f"  ADX:           {adx_val:.1f} ({adx.get('fuerza_tendencia', 'N/A')})")
        else:
            lines.append(f"  ADX:           N/A")

        # VWAP
        vwap = resumen.get("vwap", {})
        lines.append(f"  VWAP:          ${vwap.get('valor', 0):,.2f} (precio {vwap.get('precio_vs_vwap', 'N/A')})")

        # ATR
        atr = resumen.get("atr", {})
        lines.append(f"  ATR:           {atr.get('valor', 0):.2f} pts")
        lines.append(f"  SL sugerido:   {atr.get('stop_loss_sugerido', 0):.2f} pts (1.5x ATR)")

        # Volumen
        vol = resumen.get("volumen", {})
        lines.append(f"  Volumen:       {vol.get('nivel', 'N/A')} ({vol.get('ratio_vs_promedio', 0):.2f}x promedio)")

        # EMAs
        lines.append("\n  EMAs:")
        for ema_name, ema_data in resumen.get("emas", {}).items():
            lines.append(f"    {ema_name:8}: ${ema_data.get('valor', 0):,.2f} (precio {ema_data.get('precio_relativo', 'N/A')}, {ema_data.get('distancia_pct', 0):+.2f}%)")

        # Senales
        lines.append("\n  Senales:")
        for sig_name, sig_val in resumen.get("señales", {}).items():
            lines.append(f"    {sig_name}: {sig_val}")

    # Noticias
    news = data.get("news", [])
    if news:
        lines.append("\n" + "=" * 70)
        lines.append("## NOTICIAS RECIENTES")
        lines.append("-" * 50)
        for i, n in enumerate(news[:5], 1):
            lines.append(f"  {i}. {n.get('title', 'Sin titulo')}")
            lines.append(f"     Fuente: {n.get('publisher', 'N/A')} | {n.get('published', 'N/A')}")

    lines.append("\n" + "=" * 70)
    lines.append("## REGLAS DE RISK MANAGEMENT")
    lines.append("-" * 50)
    risk = data.get("risk_rules", {})
    lines.append(f"  Max riesgo por trade:  {risk.get('max_risk_per_trade_pct', 1.0)}%")
    lines.append(f"  Max perdida diaria:    {risk.get('max_daily_loss_pct', 3.0)}%")
    lines.append(f"  Max trades por dia:    {risk.get('max_trades_per_day', 5)}")
    lines.append(f"  Min Risk:Reward:       1:{risk.get('min_risk_reward', 1.5)}")
    lines.append(f"  SL multiplier ATR:     {risk.get('stop_loss_atr_multiplier', 1.5)}x")

    lines.append("\n" + "=" * 70)
    lines.append("FIN DE DATOS - LISTO PARA ANALISIS DE CLAUDE")
    lines.append("=" * 70)

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Recopila datos para analisis de Claude Code")
    parser.add_argument("--ticker", type=str, default="NQ=F", help="Ticker (default: NQ=F)")
    parser.add_argument("--output", type=str, choices=["text", "json"], default="text",
                        help="Formato de salida")
    args = parser.parse_args()

    config = DEFAULT_CONFIG.copy()

    # Inicializar providers
    provider = YFinanceProvider(cache_dir=config["data_cache_dir"])
    indicators = TechnicalIndicators(config=config.get("indicators"))

    print(f"Recopilando datos de {args.ticker}...", file=sys.stderr)

    # Recopilar datos
    data = {
        "timestamp": datetime.now().isoformat(),
        "ticker": args.ticker,
        "market_context": get_market_context(provider),
        "multi_timeframe": get_multi_timeframe_analysis(args.ticker, provider, indicators),
        "news": get_news(provider, args.ticker),
        "risk_rules": config.get("risk", {}),
    }

    print("Datos recopilados.", file=sys.stderr)

    if args.output == "json":
        # Limpiar NaN para JSON
        def clean_nan(obj):
            if isinstance(obj, dict):
                return {k: clean_nan(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [clean_nan(v) for v in obj]
            elif isinstance(obj, float) and obj != obj:  # NaN check
                return None
            return obj

        print(json.dumps(clean_nan(data), indent=2, ensure_ascii=False))
    else:
        print(format_for_claude(data))


if __name__ == "__main__":
    main()
