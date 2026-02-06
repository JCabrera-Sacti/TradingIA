"""
SACTI Trading AI — Configuración por defecto del sistema.

Este archivo centraliza TODA la configuración. Los valores aquí definidos
se pueden sobrescribir vía variables de entorno o argumentos de línea de comandos.
"""

import os
from pathlib import Path

# Directorio raíz del proyecto
PROJECT_DIR = Path(__file__).parent.parent.resolve()

DEFAULT_CONFIG = {
    # =========================================================================
    # Directorios
    # =========================================================================
    "project_dir": str(PROJECT_DIR),
    "results_dir": str(PROJECT_DIR / "results"),
    "logs_dir": str(PROJECT_DIR / "logs"),
    "data_cache_dir": str(PROJECT_DIR / "data" / "cache"),

    # =========================================================================
    # Instrumento y Mercado
    # =========================================================================
    "instrument": "NQ",
    "ticker_futures": "NQ=F",       # Ticker de futuros NQ en yFinance
    "ticker_index": "^NDX",         # Ticker del índice Nasdaq 100
    "ticker_etf": "QQQ",            # ETF del Nasdaq para datos alternativos
    "market_timezone": "US/Eastern", # Zona horaria del mercado
    "local_timezone": "America/Mazatlan",  # Zona horaria local (Los Mochis)

    # =========================================================================
    # Sesiones de Trading
    # =========================================================================
    "sessions": {
        "futures_open": "18:00",     # Apertura futuros (ET, día anterior)
        "pre_market": "08:00",       # Pre-market relevante (ET)
        "market_open": "09:30",      # Apertura mercado regular (ET)
        "market_close": "16:00",     # Cierre mercado regular (ET)
        "futures_close": "17:00",    # Cierre futuros (ET)
    },

    # =========================================================================
    # Timeframes
    # =========================================================================
    "timeframes": {
        "scalping": "1m",
        "entry": "5m",              # Para señales de entrada/salida
        "confirmation": "15m",       # Confirmación de estructura
        "trend": "1H",              # Dirección del trend intradía
        "session": "4H",            # Contexto de sesión
        "daily": "1D",              # Bias direccional del día
    },
    "primary_timeframe": "5m",
    "trend_timeframe": "1H",
    "context_timeframe": "1D",

    # =========================================================================
    # Indicadores Técnicos
    # =========================================================================
    "indicators": {
        "ema_periods": [9, 21, 50, 200],
        "macd": {"fast": 12, "slow": 26, "signal": 9},
        "rsi": {"period": 14, "overbought": 70, "oversold": 30},
        "atr": {"period": 14},
        "bollinger": {"period": 20, "std_dev": 2},
        "adx": {"period": 14, "strong_trend": 25},
        "vwap": True,
        "volume_sma": 20,
    },

    # =========================================================================
    # Risk Management
    # =========================================================================
    "risk": {
        "max_risk_per_trade_pct": 1.0,      # % del capital por trade
        "max_daily_loss_pct": 3.0,           # Kill switch diario
        "max_trades_per_day": 5,
        "min_risk_reward": 1.5,              # R:R mínimo
        "stop_loss_atr_multiplier": 1.5,     # SL = 1.5x ATR
        "trailing_stop_activation_r": 1.0,    # Activar trailing después de 1R
        "trailing_stop_atr_multiplier": 1.0,  # Trailing = 1x ATR
        "slippage_points": 2,                 # Slippage estimado (puntos NQ)
        "commission_per_trade": 0.0,          # Comisión (ajustar según broker)
    },

    # =========================================================================
    # Backtesting
    # =========================================================================
    "backtest": {
        "initial_capital": 100_000,          # Capital inicial simulado (USD)
        "default_period": "6mo",             # Período por defecto
        "benchmark_ticker": "^NDX",          # Benchmark para comparación
        "include_slippage": True,
        "include_commission": True,
    },

    # =========================================================================
    # LLM / AI Configuration
    # =========================================================================
    "llm_provider": "anthropic",
    "deep_think_llm": "claude-sonnet-4-5-20250929",
    "quick_think_llm": "claude-haiku-4-5-20251001",
    "llm_temperature": 0.3,                  # Bajo para consistencia
    "max_tokens": 4096,

    # =========================================================================
    # Agent Configuration
    # =========================================================================
    "agents": {
        "max_debate_rounds": 2,
        "confidence_threshold": 0.7,         # Mínimo para generar señal
        "analysts": [
            "technical",
            "sentiment",
            "news",
            "macro",
        ],
    },

    # =========================================================================
    # Data Providers
    # =========================================================================
    "data_providers": {
        "price_data": "yfinance",            # yfinance | mt5
        "news_data": "yfinance",             # yfinance | custom
        "economic_calendar": "manual",        # manual | api
    },

    # =========================================================================
    # Execution Mode
    # =========================================================================
    "execution_mode": "manual",              # manual (Claude Code) | autonomous (API)

    # =========================================================================
    # Telegram (Fase 3)
    # =========================================================================
    "telegram": {
        "enabled": False,
        "bot_token": os.getenv("TELEGRAM_BOT_TOKEN", ""),
        "chat_id": os.getenv("TELEGRAM_CHAT_ID", ""),
    },

    # =========================================================================
    # MetaTrader 5 (Fase 4)
    # =========================================================================
    "mt5": {
        "enabled": False,
        "login": os.getenv("MT5_LOGIN", ""),
        "password": os.getenv("MT5_PASSWORD", ""),
        "server": os.getenv("MT5_SERVER", ""),
        "symbol": "NAS100",                  # Símbolo NQ en MT5 (varía por broker)
        "deviation": 20,                      # Desviación máxima en puntos
        "magic_number": 234000,               # Magic number para identificar trades del bot
    },

    # =========================================================================
    # Logging
    # =========================================================================
    "log_level": os.getenv("LOG_LEVEL", "INFO"),
    "log_to_file": True,
    "log_trades": True,                      # Loggear cada trade individual
}
