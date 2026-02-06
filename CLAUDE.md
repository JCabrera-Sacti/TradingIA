# CLAUDE.md — Instrucciones para Claude Code

## Contexto del Proyecto

Este es un sistema multi-agente de trading AI para operar el **NQ (Nasdaq 100 Futures/CFD)** en day trading. El usuario es Juan Carlos, dueño de SACTI, una empresa de tecnología en Los Mochis, Sinaloa, México. Es un trader con experiencia real en day trading del NQ usando MetaTrader 4/5 con CFDs.

## Objetivo Principal

Construir un sistema que:
1. Analice el NQ usando múltiples agentes AI especializados
2. Genere señales de trading con gestión de riesgo integrada
3. Ejecute backtesting cuantitativo para validar estrategias
4. Escale a forward testing y eventualmente ejecución en MT5

## Stack Tecnológico

- **Python 3.11+** como lenguaje principal
- **LangGraph** para orquestación de agentes
- **Claude API (Anthropic)** como LLM — Sonnet 4.5 para análisis profundo, Haiku 4.5 para tareas rápidas
- **yFinance** para datos históricos de mercado (ticker NQ: `NQ=F` para futuros, `^NDX` para índice)
- **MetaTrader5** package para datos en vivo y ejecución
- **backtrader** para motor de backtesting
- **stockstats + pandas-ta** para indicadores técnicos
- **FastAPI** para dashboard web
- **python-telegram-bot** para alertas
- **SQLite** para persistencia (migrar a PostgreSQL después)
- **Redis** para cache de datos de mercado

## Fases de Desarrollo

### Fase 1: Backtesting Engine (ACTUAL)
- Data providers (yFinance para NQ)
- Indicadores técnicos (MACD, RSI, EMA 9/21/50/200, ATR, VWAP, Bollinger)
- Motor de backtesting con backtrader
- Métricas: Sharpe, Sortino, Max Drawdown, Win Rate, Profit Factor, Expectancy
- Estrategias base para validar infraestructura

### Fase 2: Agentes AI
- Agentes con prompts especializados para NQ day trading
- Sistema de debate bull/bear
- Risk Manager con position sizing dinámico
- Trader agent con decisión final

### Fase 3: Dashboard + Telegram
- FastAPI backend con WebSocket
- Dashboard con gráficos de precio y señales
- Bot de Telegram para alertas accionables

### Fase 4: MT5 Bridge
- Conexión con MetaTrader 5
- Paper trading automatizado
- Forward testing con logging

## Convenciones de Código

- Python con type hints siempre
- Docstrings en español (el usuario es hispanohablante)
- Logging con `loguru` o `logging` estándar
- Config centralizada en `config/default_config.py`
- Tests con `pytest`
- Nombres de archivo en snake_case
- Clases en PascalCase

## Datos del NQ

- **Ticker yFinance:** `NQ=F` (futuros), `^NDX` (índice Nasdaq 100)
- **Horario de trading:** 6:00 PM - 5:00 PM ET (futuros, casi 24h)
- **Sesión principal:** 9:30 AM - 4:00 PM ET
- **Pre-market relevante:** 8:00 AM - 9:30 AM ET
- **Tick size:** 0.25 puntos ($5 por tick en futuros reales)
- **Para CFDs:** El tick y el valor dependen del broker

## Timeframes para Day Trading NQ

- **1m, 5m:** Señales de entrada/salida
- **15m:** Confirmación de estructura
- **1H:** Dirección del trend intradía
- **4H:** Contexto de sesión
- **1D:** Bias direccional del día

## Indicadores Clave para NQ

- EMA 9, 21, 50, 200
- MACD (12, 26, 9)
- RSI (14)
- ATR (14) — para stop loss dinámico
- VWAP — nivel institucional clave
- Bollinger Bands (20, 2)
- Volume Profile (si es posible)
- ADX (14) — fuerza del trend

## Reglas de Risk Management

- Máximo 1% del capital por trade
- Máximo 3% de pérdida diaria (kill switch)
- Máximo 5 trades por día
- Risk:Reward mínimo 1:1.5
- Stop loss basado en ATR (1.5x ATR del timeframe de entrada)
- Trailing stop después de alcanzar 1R de profit

## Estructura de una Señal

```python
{
    "timestamp": "2026-02-05T10:30:00-06:00",
    "instrument": "NQ",
    "direction": "LONG",  # LONG | SHORT | NO_TRADE
    "entry_price": 21450.00,
    "stop_loss": 21380.00,
    "take_profit_1": 21520.00,  # 1:1 R:R
    "take_profit_2": 21590.00,  # 1:2 R:R
    "position_size_pct": 1.0,   # % del capital
    "confidence": 0.82,         # 0-1
    "timeframe": "5m",
    "analysis_summary": {
        "technical": "Bullish — EMA cross + RSI divergence",
        "sentiment": "Neutral-Positive",
        "macro": "Risk-On — VIX < 15",
        "news": "Sin eventos de alto impacto"
    },
    "valid_until": "2026-02-05T11:30:00-06:00",
    "agents_consensus": 0.75  # % de agentes que coinciden
}
```

## Comandos Útiles

```bash
# Backtest rápido
python backtest.py --ticker NQ=F --strategy ema_cross --period 6mo

# Backtest con parámetros custom
python backtest.py --ticker NQ=F --strategy ema_cross --ema-fast 9 --ema-slow 21 --period 1y

# Análisis AI de una fecha específica
python main.py --ticker NQ=F --date 2026-02-05 --mode analysis

# Correr todos los tests
pytest tests/ -v

# Ver métricas del último backtest
python -m engine.metrics --last
```

## Notas Importantes

- El sistema es para INVESTIGACIÓN y validación. No es consejo financiero.
- Siempre comparar backtest vs forward test antes de operar en vivo.
- Los futuros del NQ se mueven rápido — las señales deben ser pre-calculadas, no reactivas al tick.
- Considerar slippage de 1-3 puntos en cada trade para backtesting realista.
- El calendario económico (FOMC, CPI, NFP) afecta dramáticamente al NQ — el News Analyst debe filtrar estos eventos.
