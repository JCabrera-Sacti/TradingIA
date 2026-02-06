"""
SACTI Trading AI — Entry Point Principal.

Punto de entrada para el sistema de trading AI.
Soporta múltiples modos de operación.
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime

from config.default_config import DEFAULT_CONFIG

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("sacti-trading-ai")


def run_analysis(ticker: str, date: str, config: dict):
    """Ejecuta análisis AI completo para un ticker en una fecha."""
    logger.info("🤖 Iniciando análisis AI para %s en %s", ticker, date)
    # TODO: Implementar en Fase 2
    # from graph.trading_graph import TradingGraph
    # graph = TradingGraph(config=config)
    # signal = graph.analyze(ticker, date)
    logger.warning("⚠️  Modo análisis AI no implementado aún (Fase 2)")


def run_backtest(ticker: str, strategy: str, period: str, config: dict):
    """Ejecuta backtesting para un ticker con una estrategia."""
    logger.info("🔬 Iniciando backtest: %s | Estrategia: %s | Período: %s", ticker, strategy, period)
    
    from data.providers.yfinance_provider import YFinanceProvider
    from data.indicators.technical import TechnicalIndicators

    # 1. Obtener datos
    provider = YFinanceProvider(cache_dir=config["data_cache_dir"])
    df = provider.get_price_data(ticker=ticker, timeframe="1D", period_str=period)
    
    if df.empty:
        logger.error("❌ No se obtuvieron datos para %s", ticker)
        return

    logger.info("📊 Datos obtenidos: %d barras", len(df))

    # 2. Calcular indicadores
    indicators = TechnicalIndicators(config=config.get("indicators"))
    df = indicators.calculate_all(df)
    logger.info("📈 Indicadores calculados")

    # 3. Generar resumen técnico
    summary = indicators.get_summary(df)
    logger.info("📋 Resumen técnico generado")
    
    # Imprimir resumen
    print("\n" + "=" * 60)
    print(f"  RESUMEN TECNICO: {ticker}")
    print("=" * 60)
    print(f"  Precio actual:    ${summary['precio_actual']:,.2f}")
    print(f"  Cambio:           {summary['cambio_pct']:+.3f}%")
    print(f"  Bias tecnico:     {summary['bias_tecnico'].upper()}")
    print(f"  RSI:              {summary['rsi']['valor']:.1f} ({summary['rsi']['zona']})")
    print(f"  MACD Hist:        {summary['macd']['histograma']:.4f} ({summary['macd']['tendencia_histograma']})")
    print(f"  ADX:              {summary['adx']['valor']:.1f} ({summary['adx']['fuerza_tendencia']})")
    print(f"  VWAP:             ${summary['vwap']['valor']:,.2f} (precio {summary['vwap']['precio_vs_vwap']})")
    print(f"  ATR:              {summary['atr']['valor']:.2f}")
    print(f"  SL sugerido:      {summary['atr']['stop_loss_sugerido']:.2f} puntos")
    print(f"  Volumen:          {summary['volumen']['nivel']} (ratio: {summary['volumen']['ratio_vs_promedio']:.2f}x)")
    print("=" * 60)

    # EMAs
    print("\n  EMAs:")
    for ema_name, ema_data in summary.get("emas", {}).items():
        print(f"    {ema_name}: ${ema_data['valor']:,.2f} (precio {ema_data['precio_relativo']}, {ema_data['distancia_pct']:+.3f}%)")

    # Senales
    print("\n  Senales:")
    for signal_name, signal_value in summary.get("señales", {}).items():
        print(f"    {signal_name}: {signal_value}")

    print("\n" + "=" * 60)

    # TODO: Fase 1 completa — integrar con backtesting engine
    logger.info("✅ Análisis técnico completado. Motor de backtesting pendiente de implementar.")


def main():
    parser = argparse.ArgumentParser(
        description="SACTI Trading AI — Sistema Multi-Agente de Trading",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py --ticker NQ=F --mode backtest --strategy ema_cross --period 6mo
  python main.py --ticker NQ=F --mode analysis --date 2026-02-05
  python main.py --ticker ^NDX --mode backtest --strategy macd_divergence --period 1y
        """,
    )

    parser.add_argument("--ticker", type=str, default="NQ=F",
                        help="Símbolo del instrumento (default: NQ=F)")
    parser.add_argument("--mode", type=str, choices=["backtest", "analysis", "live"],
                        default="backtest", help="Modo de operación")
    parser.add_argument("--strategy", type=str, default="ema_cross",
                        help="Estrategia de trading (default: ema_cross)")
    parser.add_argument("--period", type=str, default="6mo",
                        help="Período de backtesting (default: 6mo)")
    parser.add_argument("--date", type=str, default=None,
                        help="Fecha para análisis (YYYY-MM-DD)")
    parser.add_argument("--debug", action="store_true",
                        help="Activar modo debug")

    args = parser.parse_args()

    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)

    config = DEFAULT_CONFIG.copy()

    logger.info("🚀 SACTI Trading AI v0.1.0")
    logger.info("   Instrumento: %s | Modo: %s", args.ticker, args.mode)

    if args.mode == "backtest":
        run_backtest(args.ticker, args.strategy, args.period, config)
    elif args.mode == "analysis":
        date = args.date or datetime.now().strftime("%Y-%m-%d")
        run_analysis(args.ticker, date, config)
    elif args.mode == "live":
        logger.warning("⚠️  Modo live no implementado aún (Fase 4)")


if __name__ == "__main__":
    main()
