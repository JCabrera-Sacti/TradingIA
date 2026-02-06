# SACTI Trading AI — Plan de Proyecto
## Sistema Multi-Agente de Trading para NQ (Nasdaq 100 Futures/CFD)

**Autor:** Juan Carlos — SACTI  
**Fecha:** Febrero 2026  
**Enfoque:** Híbrido (arquitectura inspirada en TradingAgents + desarrollo propio)  
**Plataforma objetivo:** MetaTrader 4/5 + Dashboard Web + Alertas Telegram

---

## 1. Visión General

Sistema multi-agente potenciado por Claude que analiza el NQ en tiempo real, genera señales de day trading con gestión de riesgo integrada, ejecuta backtesting sobre datos históricos, y puede escalar a forward testing con paper trading. El sistema se comunica vía dashboard web para análisis visual y Telegram para alertas accionables.

### Diferenciadores vs TradingAgents original
- **Optimizado para Day Trading** (timeframes de 1m, 5m, 15m, 1H) vs swing/position del original
- **Enfocado en un solo instrumento** (NQ/Nasdaq 100) vs multi-ticker
- **Integración MT4/MT5** vía Expert Advisors y socket communication
- **Backtesting cuantitativo** con métricas de performance reales (Sharpe, Sortino, Max Drawdown, Win Rate)
- **Risk Management dinámico** adaptado a la volatilidad intradía del NQ

---

## 2. Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                      SACTI Trading AI                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐ │
│  │ Data Layer   │  │ Agent Layer  │  │ Execution Layer       │ │
│  │              │  │              │  │                       │ │
│  │ • yFinance   │──│ • Technical  │──│ • Backtesting Engine  │ │
│  │ • MT5 Feed   │  │ • Sentiment  │  │ • Paper Trading       │ │
│  │ • News APIs  │  │ • News       │  │ • MT4/MT5 Bridge      │ │
│  │ • Economic   │  │ • Macro      │  │ • Signal Generator    │ │
│  │   Calendar   │  │ • Risk Mgmt  │  │                       │ │
│  │              │  │ • Trader     │  │                       │ │
│  └──────────────┘  └──────────────┘  └───────────────────────┘ │
│                           │                      │              │
│                    ┌──────┴──────┐         ┌─────┴─────┐       │
│                    │ Claude API  │         │ Outputs   │       │
│                    │ (Anthropic) │         │           │       │
│                    │             │         │ • Dashboard│       │
│                    │ deep_think: │         │ • Telegram │       │
│                    │   Sonnet4.5 │         │ • Logs/CSV │       │
│                    │ quick_think:│         │ • MT5 EA   │       │
│                    │   Haiku 4.5 │         │           │       │
│                    └─────────────┘         └───────────┘       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Fases del Proyecto

### FASE 1: Fundamentos y Backtesting Engine (Semanas 1-3)

**Objetivo:** Tener un sistema funcional que haga backtesting del NQ con análisis AI.

#### 1.1 Setup del Proyecto
```bash
# Estructura del proyecto
sacti-trading-ai/
├── config/
│   ├── default_config.py          # Configuración general
│   ├── strategies.py              # Definición de estrategias
│   └── .env                       # API keys
├── data/
│   ├── providers/
│   │   ├── yfinance_provider.py   # Datos de yFinance (NQ=^NDX, NQ futures)
│   │   ├── mt5_provider.py        # Datos directos de MT5
│   │   └── news_provider.py       # Noticias y sentimiento
│   ├── indicators/
│   │   ├── technical.py           # MACD, RSI, EMA, VWAP, ATR, etc.
│   │   └── custom.py              # Indicadores propios
│   └── cache/                     # Cache local de datos
├── agents/
│   ├── base_agent.py              # Clase base para agentes
│   ├── technical_analyst.py       # Análisis técnico
│   ├── sentiment_analyst.py       # Análisis de sentimiento
│   ├── news_analyst.py            # Análisis de noticias
│   ├── macro_analyst.py           # Análisis macroeconómico
│   ├── risk_manager.py            # Gestión de riesgo
│   ├── trader.py                  # Agente trader (decisión final)
│   └── debate/
│       ├── bull_researcher.py     # Investigador alcista
│       └── bear_researcher.py     # Investigador bajista
├── engine/
│   ├── backtester.py              # Motor de backtesting
│   ├── forward_tester.py          # Forward testing (paper trading)
│   ├── portfolio.py               # Gestión de portafolio simulado
│   └── metrics.py                 # Métricas de performance
├── execution/
│   ├── signal_generator.py        # Generador de señales
│   ├── mt5_bridge.py              # Comunicación con MT5
│   └── telegram_bot.py            # Bot de Telegram para alertas
├── dashboard/
│   ├── app.py                     # FastAPI backend
│   ├── templates/                 # Frontend (React o HTML simple)
│   └── websocket.py               # WebSocket para datos en tiempo real
├── graph/
│   ├── trading_graph.py           # Orquestación LangGraph
│   ├── states.py                  # Definición de estados
│   └── conditional_logic.py       # Lógica condicional del grafo
├── tests/
│   ├── test_backtester.py
│   ├── test_agents.py
│   └── test_signals.py
├── results/                       # Resultados de backtesting
├── logs/                          # Logs del sistema
├── main.py                        # Entry point
├── backtest.py                    # CLI para backtesting
├── requirements.txt
└── README.md
```

#### 1.2 Data Layer — Proveedores de Datos
- **yFinance:** Datos históricos del NQ (^NDX, NQ=F para futuros)
- **MT5 Python API:** `MetaTrader5` package para datos en tiempo real y ejecución
- **Indicadores técnicos:** Usar `stockstats` + `ta-lib` para calcular MACD, RSI, EMA (9,21,50,200), VWAP, ATR, Bollinger Bands, volumen profile
- **Noticias:** yFinance news + web scraping de calendarios económicos (FOMC, CPI, NFP, etc.)

#### 1.3 Motor de Backtesting
- Basado en `backtrader` (ya es dependencia de TradingAgents)
- Métricas clave a implementar:
  - **Sharpe Ratio** (risk-adjusted returns)
  - **Sortino Ratio** (downside risk)
  - **Max Drawdown** (pérdida máxima desde pico)
  - **Win Rate** (% de trades ganadores)
  - **Profit Factor** (gross profit / gross loss)
  - **Average R:R** (risk-reward ratio promedio)
  - **Expectancy** (ganancia esperada por trade)
  - **Trades por día** (frecuencia)

#### 1.4 Agentes Base (sin AI primero)
- Implementar agentes con reglas simples para validar la infraestructura
- Ejemplo: Technical Analyst que genere señales basadas en cruces de EMA + RSI
- Validar que el backtester funcione correctamente con señales determinísticas

---

### FASE 2: Integración AI con Claude (Semanas 3-5)

**Objetivo:** Agregar inteligencia AI a los agentes usando Claude.

#### 2.1 Configuración de Claude
```python
# config/default_config.py
DEFAULT_CONFIG = {
    "llm_provider": "anthropic",
    "deep_think_llm": "claude-sonnet-4-5-20250929",    # Análisis profundo
    "quick_think_llm": "claude-haiku-4-5-20251001",    # Decisiones rápidas
    
    # NQ-specific settings
    "instrument": "NQ",
    "timeframes": ["1m", "5m", "15m", "1H", "4H", "1D"],
    "primary_timeframe": "5m",          # Para señales de entrada
    "trend_timeframe": "1H",            # Para dirección del trend
    "context_timeframe": "1D",          # Para contexto general
    
    # Day trading specific
    "trading_session": "US",            # 9:30-16:00 ET
    "pre_market_analysis": True,        # Análisis pre-mercado 8:00-9:30 ET
    "max_trades_per_day": 5,
    "max_risk_per_trade_pct": 1.0,      # % del capital por trade
    "max_daily_loss_pct": 3.0,          # Stop del día
    
    # Agent settings
    "max_debate_rounds": 2,
    "confidence_threshold": 0.7,        # Mínimo para ejecutar trade
    
    # Data vendors
    "data_vendors": {
        "price_data": "mt5",            # MT5 para datos en vivo
        "historical_data": "yfinance",  # yFinance para backtest
        "news_data": "yfinance",
        "indicators": "custom",         # Cálculo propio con ta-lib
    },
}
```

#### 2.2 Agentes AI — Prompts Especializados

**Technical Analyst Agent:**
- Recibe: datos de precio multi-timeframe, indicadores técnicos, niveles S/R
- Analiza: estructura de mercado, patrones de velas, confluencias de indicadores
- Produce: reporte técnico con bias (bullish/bearish/neutral) y niveles clave

**Sentiment/News Agent:**
- Recibe: noticias recientes, calendario económico del día, sentimiento de mercado
- Analiza: impacto potencial de noticias en NQ, posicionamiento institucional
- Produce: reporte de sentimiento con factores de riesgo de eventos

**Macro Analyst Agent (nuevo, no está en TradingAgents):**
- Recibe: datos de bonos (US10Y), DXY, VIX, sectores del Nasdaq
- Analiza: correlaciones inter-mercado, flujo de dinero, risk-on vs risk-off
- Produce: contexto macroeconómico para el day trading del NQ

**Risk Manager Agent:**
- Recibe: reportes de todos los analistas, estado del portafolio, P&L del día
- Analiza: tamaño de posición óptimo, stop loss basado en ATR, max drawdown
- Produce: parámetros de riesgo (lot size, SL, TP, trailing stop rules)

**Trader Agent (decisión final):**
- Recibe: todos los reportes + parámetros de riesgo
- Decide: LONG / SHORT / NO TRADE con precio de entrada, SL, TP
- Produce: señal ejecutable con confianza (0-1)

#### 2.3 Flujo de Decisión (LangGraph)
```
[Market Open / Trigger Event]
         │
    ┌────┴────┐
    │ Fetch   │ ← Datos de precio, noticias, indicadores
    │ Data    │
    └────┬────┘
         │
    ┌────┴──────────────────────┐
    │    Parallel Analysis      │
    │ ┌────────┐ ┌───────────┐ │
    │ │Technical│ │ Sentiment │ │
    │ │Analyst  │ │ Analyst   │ │
    │ └────┬───┘ └─────┬─────┘ │
    │ ┌────┴───┐ ┌─────┴─────┐ │
    │ │ Macro  │ │   News    │ │
    │ │Analyst │ │ Analyst   │ │
    │ └────┬───┘ └─────┬─────┘ │
    └──────┼───────────┼───────┘
           └─────┬─────┘
                 │
         ┌───────┴───────┐
         │ Bull vs Bear  │ ← Debate estructurado
         │    Debate     │
         └───────┬───────┘
                 │
         ┌───────┴───────┐
         │    Trader     │ ← Sintetiza y decide
         │    Agent      │
         └───────┬───────┘
                 │
         ┌───────┴───────┐
         │ Risk Manager  │ ← Valida o ajusta
         │               │
         └───────┬───────┘
                 │
         ┌───────┴───────┐
         │    Signal     │ ← BUY/SELL/HOLD + parámetros
         │   Output      │
         └───────────────┘
```

---

### FASE 3: Dashboard + Telegram (Semanas 5-7)

**Objetivo:** Visualizar resultados y recibir alertas accionables.

#### 3.1 Dashboard Web (FastAPI + React)
- **Gráfico de precio** con indicadores y señales marcadas
- **Panel de agentes** mostrando el razonamiento de cada uno
- **Métricas de performance** en tiempo real
- **Historial de trades** con análisis post-mortem
- **Backtesting results** con gráficos de equity curve

#### 3.2 Bot de Telegram
```
📊 SEÑAL NQ - LONG
━━━━━━━━━━━━━━━━━━
🎯 Entrada: 21,450.00
🛑 Stop Loss: 21,380.00 (-70 pts)
✅ Take Profit 1: 21,520.00 (+70 pts)
✅ Take Profit 2: 21,590.00 (+140 pts)
📏 Risk/Reward: 1:2
💰 Riesgo: 1.0% del capital
📈 Confianza: 0.82

📋 Resumen:
• Technical: Bullish (EMA cross + RSI divergence)
• Sentiment: Neutral-Positive
• Macro: Risk-On (VIX < 15, DXY débil)
• News: Sin eventos de alto impacto hasta 14:00 ET

⏰ Válida hasta: 11:30 ET
```

---

### FASE 4: MT5 Bridge + Forward Testing (Semanas 7-10)

**Objetivo:** Conectar con MT5 para paper trading y eventualmente live.

#### 4.1 MT5 Python Bridge
```python
# Usando MetaTrader5 package
import MetaTrader5 as mt5

# Inicializar conexión
mt5.initialize()

# Obtener datos en tiempo real
rates = mt5.copy_rates_from_pos("NQ100", mt5.TIMEFRAME_M5, 0, 100)

# Enviar orden (paper trading primero)
request = {
    "action": mt5.TRADE_ACTION_DEAL,
    "symbol": "NQ100",
    "volume": 0.1,
    "type": mt5.ORDER_TYPE_BUY,
    "price": mt5.symbol_info_tick("NQ100").ask,
    "sl": stop_loss,
    "tp": take_profit,
    "comment": "SACTI-AI Signal",
    "type_filling": mt5.ORDER_FILLING_IOC,
}
result = mt5.order_send(request)
```

#### 4.2 Expert Advisor Bridge (alternativa)
- EA en MQL5 que escuche señales vía socket/file
- El sistema Python escribe señales en un archivo compartido
- El EA lee y ejecuta en MT5

#### 4.3 Forward Testing Protocol
1. **Paper Trading (1 mes mínimo):** Ejecutar señales sin dinero real
2. **Validación:** Comparar resultados paper vs backtesting
3. **Micro-Live (opcional):** Lotes mínimos con dinero real
4. **Escalar:** Si las métricas se mantienen, incrementar tamaño

---

## 4. Stack Tecnológico

| Componente | Tecnología | Razón |
|-----------|-----------|-------|
| Orquestación AI | LangGraph | Flujos de agentes con estados, probado en TradingAgents |
| LLM Principal | Claude Sonnet 4.5 | Análisis profundo, razonamiento complejo |
| LLM Rápido | Claude Haiku 4.5 | Decisiones rápidas, bajo costo |
| Datos de Precio | yFinance + MT5 API | Gratuito para backtest + real-time de MT5 |
| Indicadores | stockstats + ta-lib | Cobertura completa de indicadores |
| Backtesting | backtrader | Maduro, flexible, ya integrado |
| Backend API | FastAPI | Async, rápido, WebSocket support |
| Dashboard | React (o Streamlit para MVP) | Interactivo, gráficos con recharts/TradingView widget |
| Alertas | python-telegram-bot | Simple, confiable |
| MT5 Bridge | MetaTrader5 (Python) | Oficial de MetaQuotes |
| Base de datos | SQLite (→ PostgreSQL) | Empezar simple, escalar después |
| Cache | Redis | Ya tienes experiencia, ideal para datos de mercado |
| CI/CD | GitHub Actions | Alineado con tu infra actual |

---

## 5. Estimación de Costos API

### Claude API (Anthropic) — Por ejecución de análisis

| Agente | Modelo | Tokens estimados | Costo aprox. |
|--------|--------|----------------:|-------------:|
| Technical Analyst | Sonnet | ~4,000 in + ~2,000 out | ~$0.04 |
| Sentiment Analyst | Haiku | ~2,000 in + ~1,000 out | ~$0.003 |
| News Analyst | Haiku | ~3,000 in + ~1,500 out | ~$0.005 |
| Macro Analyst | Sonnet | ~3,000 in + ~1,500 out | ~$0.03 |
| Bull Researcher | Sonnet | ~5,000 in + ~2,000 out | ~$0.05 |
| Bear Researcher | Sonnet | ~5,000 in + ~2,000 out | ~$0.05 |
| Trader | Sonnet | ~6,000 in + ~2,000 out | ~$0.06 |
| Risk Manager | Haiku | ~3,000 in + ~1,000 out | ~$0.004 |
| **Total por análisis** | | | **~$0.24** |

**Escenarios de uso:**
- **Backtesting (250 días):** ~$60 USD
- **Day Trading (5 análisis/día, 22 días/mes):** ~$26 USD/mes
- **Agresivo (análisis cada hora, 7 horas):** ~$37 USD/mes

---

## 6. Comandos para Claude Code

### Iniciar el proyecto
```bash
# En tu terminal con Claude Code
claude

# Prompt inicial sugerido:
# "Crea la estructura del proyecto sacti-trading-ai siguiendo el plan en 
#  nq-trading-ai-project-plan.md. Empieza con la Fase 1: setup del proyecto, 
#  data providers (yfinance para NQ), indicadores técnicos, y el motor de 
#  backtesting básico con backtrader. El sistema debe poder hacer backtesting 
#  de una estrategia simple de cruce de EMAs en el NQ como prueba de concepto."
```

### Prompts sugeridos para cada fase

**Fase 1 — Backtesting:**
```
"Implementa el backtesting engine para NQ usando backtrader. Necesito:
1. Data provider que descargue datos de NQ (^NDX) de yFinance en múltiples timeframes
2. Calculador de indicadores (MACD, RSI, EMA 9/21/50/200, ATR, VWAP)
3. Estrategia base de cruce de EMAs para validar la infraestructura
4. Métricas: Sharpe, Sortino, Max Drawdown, Win Rate, Profit Factor
5. Generador de reportes en CSV y gráficos de equity curve"
```

**Fase 2 — Agentes AI:**
```
"Integra agentes AI con Claude usando LangGraph. Necesito:
1. Technical Analyst que reciba datos multi-timeframe y genere un reporte
2. Sistema de debate bull vs bear con 2 rondas
3. Trader agent que sintetice y genere señal con confianza
4. Risk Manager que calcule position sizing basado en ATR y % de riesgo
5. Usa claude-sonnet-4-5 para análisis profundo y claude-haiku-4-5 para tareas rápidas"
```

**Fase 3 — Dashboard:**
```
"Crea un dashboard web con FastAPI + React que muestre:
1. Gráfico de precio del NQ con TradingView lightweight-charts
2. Panel de señales activas con los reportes de cada agente
3. Métricas de performance del backtesting
4. Historial de trades con filtros
5. WebSocket para actualización en tiempo real"
```

**Fase 4 — MT5 Bridge:**
```
"Implementa la conexión con MetaTrader 5:
1. MT5 data provider usando el package MetaTrader5
2. Ejecución de órdenes (paper trading mode)
3. Sincronización de posiciones abiertas
4. Bot de Telegram que envíe alertas con formato de señal completo
5. Forward testing logger que compare señales AI vs ejecución real"
```

---

## 7. Métricas de Éxito

### Para considerar el sistema viable:
- **Win Rate:** > 55% en backtesting de 6+ meses
- **Profit Factor:** > 1.5
- **Sharpe Ratio:** > 1.0
- **Max Drawdown:** < 10% del capital
- **Consistency:** Resultados similares entre backtesting y forward testing (< 20% degradación)

### Red flags para pausar:
- Max drawdown > 15% en forward testing
- Win rate < 45% sostenido por 2+ semanas
- Divergencia > 30% entre backtest y forward test
- Costo de API > retorno neto del sistema

---

## 8. Consideraciones Importantes

### Lo que este sistema NO es:
- **No es un "bot que hace dinero solo"** — Es una herramienta de análisis AI que complementa tu criterio como trader
- **No garantiza rentabilidad** — Los mercados son inherentemente impredecibles
- **No reemplaza el risk management manual** — Siempre tener kill switch y límites de pérdida

### Riesgos técnicos:
- **Latencia del LLM:** Claude tarda 2-5 segundos por llamada. Para day trading en NQ, las señales deben ser pre-calculadas, no reactivas al tick
- **Costo acumulativo:** Monitorear consumo de API mensualmente
- **Overfitting en backtesting:** El backtester puede mostrar resultados artificialmente buenos. El forward testing es crucial
- **Slippage en NQ:** Los futuros del NQ se mueven rápido. El sistema debe considerar slippage de 1-3 puntos en cada trade

### Regulaciones:
- CFDs están regulados diferente por jurisdicción. Verificar con tu broker que permita trading algorítmico
- Mantener registros de todas las operaciones para efectos fiscales (SAT)
