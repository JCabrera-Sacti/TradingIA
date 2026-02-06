# SACTI Trading AI 🤖📈

## Sistema Multi-Agente de Trading para NQ (Nasdaq 100 Futures/CFD)

**Desarrollado por:** SACTI — Servicios y Asesorías de Calidad en TI  
**Stack:** Python + LangGraph + Claude AI + MetaTrader 5  
**Mercado objetivo:** NQ (Nasdaq 100) — Day Trading & Swing Trading  

---

## Quick Start

```bash
# 1. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
cp .env.example .env
# Editar .env con tus API keys

# 4. Correr backtest de prueba
python backtest.py --ticker NQ=F --strategy ema_cross --period 6mo

# 5. Correr análisis AI (Fase 2+)
python main.py --ticker NQ=F --mode analysis
```

## Estructura del Proyecto

```
sacti-trading-ai/
├── config/                    # Configuración del sistema
│   ├── default_config.py      # Config general (LLMs, timeframes, risk)
│   ├── strategies.py          # Definición de estrategias
│   └── indicators_config.py   # Configuración de indicadores
├── data/                      # Capa de datos
│   ├── providers/             # Proveedores de datos de mercado
│   │   ├── base_provider.py   # Interfaz base
│   │   ├── yfinance_provider.py  # Yahoo Finance (backtest)
│   │   └── mt5_provider.py    # MetaTrader 5 (live)
│   ├── indicators/            # Cálculo de indicadores técnicos
│   │   ├── technical.py       # Indicadores estándar
│   │   └── custom.py          # Indicadores personalizados
│   └── cache/                 # Cache local de datos
├── agents/                    # Agentes AI
│   ├── base_agent.py          # Clase base para agentes
│   ├── technical_analyst.py   # Análisis técnico
│   ├── sentiment_analyst.py   # Análisis de sentimiento
│   ├── news_analyst.py        # Análisis de noticias
│   ├── macro_analyst.py       # Análisis macroeconómico
│   ├── risk_manager.py        # Gestión de riesgo
│   ├── trader.py              # Agente trader (decisión final)
│   ├── debate/                # Sistema de debate bull/bear
│   │   ├── bull_researcher.py
│   │   └── bear_researcher.py
│   └── utils/                 # Utilidades de agentes
│       ├── prompts.py         # Prompts del sistema
│       ├── memory.py          # Sistema de memoria
│       └── states.py          # Estados del grafo
├── engine/                    # Motor de ejecución
│   ├── backtester.py          # Motor de backtesting
│   ├── forward_tester.py      # Forward testing
│   ├── portfolio.py           # Gestión de portafolio
│   └── metrics.py             # Métricas de performance
├── execution/                 # Capa de ejecución
│   ├── signal_generator.py    # Generador de señales
│   ├── mt5_bridge.py          # Puente con MetaTrader 5
│   └── telegram_bot.py        # Bot de alertas Telegram
├── graph/                     # Orquestación LangGraph
│   ├── trading_graph.py       # Grafo principal
│   ├── states.py              # Definición de estados
│   └── conditional_logic.py   # Lógica condicional
├── dashboard/                 # Dashboard web
│   ├── app.py                 # FastAPI backend
│   └── templates/             # Frontend
├── tests/                     # Tests
├── results/                   # Resultados de backtesting
├── logs/                      # Logs del sistema
├── docs/                      # Documentación
├── main.py                    # Entry point principal
├── backtest.py                # CLI para backtesting
├── requirements.txt           # Dependencias
├── .env.example               # Variables de entorno ejemplo
└── CLAUDE.md                  # Instrucciones para Claude Code
```

## Fases de Desarrollo

| Fase | Descripción | Herramienta | Estado |
|------|-------------|-------------|--------|
| 1 | Backtesting Engine | Claude Code | 🔄 En desarrollo |
| 2 | Agentes AI con Claude | Claude Code | ⏳ Pendiente |
| 3 | Dashboard + Telegram | Claude Code → API | ⏳ Pendiente |
| 4 | MT5 Bridge + Forward Testing | API Anthropic | ⏳ Pendiente |

## Métricas de Éxito

- **Win Rate:** > 55%
- **Profit Factor:** > 1.5
- **Sharpe Ratio:** > 1.0
- **Max Drawdown:** < 10%
- **Consistency backtest vs forward:** < 20% degradación
