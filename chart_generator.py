"""
SACTI Trading AI — Chart Generator con AMCharts 5

Genera graficos interactivos con:
- Velas OHLC
- Zonas de entrada (long/short)
- Soportes (lineas rojas) y Resistencias (lineas verdes)
- Niveles de SL y TP
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from config.default_config import DEFAULT_CONFIG
from data.providers.yfinance_provider import YFinanceProvider
from data.indicators.technical import TechnicalIndicators

PROJECT_DIR = Path(__file__).parent
CHARTS_DIR = PROJECT_DIR / "results" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


def calculate_ema(prices: list, period: int) -> list:
    """Calcula EMA manualmente."""
    if len(prices) < period:
        return [None] * len(prices)

    ema = []
    multiplier = 2 / (period + 1)

    # Primera EMA es SMA
    sma = sum(prices[:period]) / period
    ema = [None] * (period - 1) + [sma]

    # Calcular resto de EMAs
    for i in range(period, len(prices)):
        new_ema = (prices[i] - ema[-1]) * multiplier + ema[-1]
        ema.append(new_ema)

    return ema


def get_ohlc_data_with_emas(ticker: str, timeframe: str = "1H", period: str = "5d") -> List[Dict]:
    """Obtiene datos OHLC con EMAs calculadas para el grafico."""
    provider = YFinanceProvider(cache_dir=DEFAULT_CONFIG["data_cache_dir"])

    # Obtener mas datos para calcular EMAs correctamente
    extended_periods = {
        "5d": "1mo",
        "1mo": "3mo",
        "3mo": "6mo",
        "6mo": "1y"
    }
    fetch_period = extended_periods.get(period, "3mo")

    df = provider.get_price_data(ticker, timeframe=timeframe, period_str=fetch_period)

    if df.empty:
        return []

    # Extraer precios de cierre para calcular EMAs
    closes = df["Close"].tolist()

    # Calcular EMAs
    ema_9 = calculate_ema(closes, 9)
    ema_21 = calculate_ema(closes, 21)
    ema_50 = calculate_ema(closes, 50)
    ema_200 = calculate_ema(closes, 200)

    ohlc_data = []
    for i, (idx, row) in enumerate(df.iterrows()):
        data_point = {
            "date": int(idx.timestamp() * 1000),  # Milliseconds for JS
            "open": round(row["Open"], 2),
            "high": round(row["High"], 2),
            "low": round(row["Low"], 2),
            "close": round(row["Close"], 2),
            "volume": int(row["Volume"]) if row["Volume"] == row["Volume"] else 0
        }

        # Agregar EMAs si existen
        if ema_9[i] is not None:
            data_point["ema9"] = round(ema_9[i], 2)
        if ema_21[i] is not None:
            data_point["ema21"] = round(ema_21[i], 2)
        if ema_50[i] is not None:
            data_point["ema50"] = round(ema_50[i], 2)
        if ema_200[i] is not None:
            data_point["ema200"] = round(ema_200[i], 2)

        ohlc_data.append(data_point)

    # Retornar solo los ultimos N registros segun el periodo solicitado
    period_limits = {
        "5d": 120 if timeframe == "1H" else 500,  # ~5 dias de datos
        "1mo": 500,
        "3mo": 1500,
        "6mo": 3000
    }
    limit = period_limits.get(period, 500)

    return ohlc_data[-limit:] if len(ohlc_data) > limit else ohlc_data


def generate_chart_html(
    signal: Dict[str, Any],
    timeframe: str = "1H",
    period: str = "5d"
) -> Path:
    """
    Genera un HTML con grafico AMCharts para una senal.

    Args:
        signal: Diccionario con la senal completa
        timeframe: Timeframe para el grafico (1H, 15m, 5m, 1D)
        period: Periodo de datos (5d, 1mo, etc.)

    Returns:
        Path al archivo HTML generado
    """
    ticker = signal.get("instrument", "")
    instrument_name = signal.get("instrument_name", ticker)
    decision = signal.get("decision", {})
    action = decision.get("action", "NO_TRADE")

    # Mapeo de aliases a tickers reales de yfinance
    TICKER_ALIASES = {
        "XAUUSD": "GC=F",
        "XAGUSD": "SI=F",
        "USOIL": "CL=F",
    }

    # Resolver alias para obtener datos
    data_ticker = TICKER_ALIASES.get(ticker, ticker)

    # Obtener datos OHLC con EMAs
    ohlc_data = get_ohlc_data_with_emas(data_ticker, timeframe, period)

    if not ohlc_data:
        print(f"[ERROR] No se pudieron obtener datos para {ticker}")
        return None

    # Obtener niveles clave
    tech = signal.get("technical_analyst", {})
    key_levels = tech.get("key_levels", {})
    resistances = key_levels.get("resistances", [])
    supports = key_levels.get("supports", [])

    # Obtener escenarios para zonas de entrada
    scenarios = signal.get("scenarios", {})

    # Preparar datos para JS
    signal_id = signal.get("signal_id", "unknown")
    signal_date = signal_id[:10] if len(signal_id) >= 10 else datetime.now().strftime("%Y-%m-%d")

    chart_config = {
        "ticker": ticker,
        "instrument_name": instrument_name,
        "action": action,
        "confidence": decision.get("confidence", 0),
        "summary": decision.get("summary", ""),
        "ohlc_data": ohlc_data,
        "resistances": resistances,
        "supports": supports,
        "scenarios": scenarios,
        "timeframe": timeframe,
        "signal_id": signal_id,
        "signal_date": signal_date
    }

    # Generar HTML
    html_content = generate_amcharts_html(chart_config)

    # Guardar archivo
    signal_id = signal.get("signal_id", datetime.now().strftime("%Y%m%d_%H%M%S"))
    filename = f"{signal_id}_{ticker.replace('=', '').replace('-', '')}_{timeframe}_chart.html"
    output_path = CHARTS_DIR / filename

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    print(f"[OK] Grafico generado: {output_path.name}")
    return output_path


def generate_amcharts_html(config: Dict) -> str:
    """Genera el HTML completo con AMCharts 5."""

    ticker = config["ticker"]
    instrument_name = config["instrument_name"]
    action = config["action"]
    confidence = config["confidence"]
    summary = config["summary"]
    ohlc_data = config["ohlc_data"]
    resistances = config["resistances"]
    supports = config["supports"]
    scenarios = config["scenarios"]
    timeframe = config["timeframe"]
    signal_id = config.get("signal_id", "unknown")
    signal_date = config.get("signal_date", "2026-02-06")

    # Generar URL del reporte
    report_instrument = ticker.replace("=", "").replace("-", "")
    report_filename = f"{report_instrument}_{action}.html"
    report_url = f"../reports/{signal_date}/{report_filename}"

    # Colores segun accion
    if action == "LONG":
        action_color = "#22c55e"
        action_bg = "rgba(34, 197, 94, 0.1)"
    elif action == "SHORT":
        action_color = "#ef4444"
        action_bg = "rgba(239, 68, 68, 0.1)"
    else:
        action_color = "#f59e0b"
        action_bg = "rgba(245, 158, 11, 0.1)"

    # Generar lineas de soporte/resistencia para JS
    resistance_lines_js = ""
    for i, res in enumerate(resistances[:5]):  # Max 5 resistencias
        level = res.get("level", 0)
        desc = res.get("description", "")
        resistance_lines_js += f"""
        createHorizontalLine({level}, "#22c55e", "{desc}", "resistance_{i}");
        """

    support_lines_js = ""
    for i, sup in enumerate(supports[:5]):  # Max 5 soportes
        level = sup.get("level", 0)
        desc = sup.get("description", "")
        support_lines_js += f"""
        createHorizontalLine({level}, "#ef4444", "{desc}", "support_{i}");
        """

    # Generar zonas de entrada para escenarios
    entry_zones_js = ""
    for scenario_key, scenario in scenarios.items():
        if not scenario:
            continue
        entry = scenario.get("entry", {})
        zone_min = entry.get("zone_min")
        zone_max = entry.get("zone_max")
        scenario_name = scenario.get("name", "")

        if zone_min and zone_max:
            # Determinar color segun si es long o short
            if "LONG" in scenario_name.upper():
                zone_color = "rgba(34, 197, 94, 0.15)"
                border_color = "#22c55e"
            elif "SHORT" in scenario_name.upper():
                zone_color = "rgba(239, 68, 68, 0.15)"
                border_color = "#ef4444"
            else:
                zone_color = "rgba(245, 158, 11, 0.15)"
                border_color = "#f59e0b"

            entry_zones_js += f"""
        createEntryZone({zone_min}, {zone_max}, "{zone_color}", "{border_color}", "{scenario_name}");
        """

        # Agregar SL y TP si existen
        sl = scenario.get("stop_loss", {})
        if sl and sl.get("price"):
            entry_zones_js += f"""
        createHorizontalLine({sl['price']}, "#dc2626", "SL: {sl.get('reason', '')}", "sl_{scenario_key}");
        """

        tps = scenario.get("take_profits", [])
        for j, tp in enumerate(tps[:3]):  # Max 3 TPs
            if tp.get("price"):
                entry_zones_js += f"""
        createHorizontalLine({tp['price']}, "#0ea5e9", "TP{tp.get('level', j+1)}: {tp.get('reason', '')}", "tp_{scenario_key}_{j}");
        """

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SACTI Chart - {ticker} ({timeframe})</title>

    <!-- AMCharts 5 -->
    <script src="https://cdn.amcharts.com/lib/5/index.js"></script>
    <script src="https://cdn.amcharts.com/lib/5/xy.js"></script>
    <script src="https://cdn.amcharts.com/lib/5/stock.js"></script>
    <script src="https://cdn.amcharts.com/lib/5/themes/Dark.js"></script>

    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
        }}

        .header {{
            background: #1e293b;
            padding: 16px 24px;
            border-bottom: 1px solid #334155;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
        }}

        .title-section {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}

        .ticker {{
            font-size: 24px;
            font-weight: 700;
            color: #f8fafc;
        }}

        .instrument-name {{
            color: #94a3b8;
            font-size: 14px;
        }}

        .action-badge {{
            padding: 8px 16px;
            border-radius: 8px;
            font-weight: 600;
            font-size: 14px;
            background: {action_bg};
            color: {action_color};
            border: 1px solid {action_color};
        }}

        .confidence {{
            color: #94a3b8;
            font-size: 14px;
        }}

        .confidence-value {{
            color: #f8fafc;
            font-weight: 600;
        }}

        .summary {{
            background: #1e293b;
            padding: 12px 24px;
            border-bottom: 1px solid #334155;
            font-size: 14px;
            color: #cbd5e1;
        }}

        #chartdiv {{
            width: 100%;
            height: calc(100vh - 160px);
            min-height: 500px;
        }}

        .legend {{
            background: #1e293b;
            padding: 12px 24px;
            display: flex;
            gap: 24px;
            flex-wrap: wrap;
            font-size: 12px;
            border-top: 1px solid #334155;
        }}

        .legend-item {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .legend-line {{
            width: 24px;
            height: 3px;
            border-radius: 2px;
        }}

        .legend-zone {{
            width: 24px;
            height: 16px;
            border-radius: 4px;
            border: 1px solid;
        }}

        .timeframe-selector {{
            display: flex;
            gap: 8px;
        }}

        .tf-btn {{
            padding: 6px 12px;
            background: #334155;
            border: none;
            border-radius: 6px;
            color: #e2e8f0;
            cursor: pointer;
            font-size: 12px;
            transition: all 0.2s;
        }}

        .tf-btn:hover {{
            background: #475569;
        }}

        .tf-btn.active {{
            background: #3b82f6;
        }}

        .header-buttons {{
            display: flex;
            gap: 12px;
            align-items: center;
        }}

        .btn {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 10px 20px;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 13px;
            transition: all 0.2s ease;
            border: none;
            cursor: pointer;
        }}

        .btn-primary {{
            background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
            color: white;
        }}

        .btn-primary:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
        }}

        .btn-secondary {{
            background: #334155;
            color: #e2e8f0;
            border: 1px solid #475569;
        }}

        .btn-secondary:hover {{
            background: #475569;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div class="title-section">
            <div>
                <div class="ticker">{ticker}</div>
                <div class="instrument-name">{instrument_name} - {timeframe}</div>
            </div>
            <span class="action-badge">{action}</span>
        </div>
        <div class="header-buttons">
            <span class="confidence">Confianza: <span class="confidence-value">{confidence:.0%}</span></span>
            <a href="{report_url}" class="btn btn-primary">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    <polyline points="14 2 14 8 20 8"></polyline>
                    <line x1="16" y1="13" x2="8" y2="13"></line>
                    <line x1="16" y1="17" x2="8" y2="17"></line>
                </svg>
                Ver Reporte
            </a>
            <a href="index.html" class="btn btn-secondary">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="19" y1="12" x2="5" y2="12"></line>
                    <polyline points="12 19 5 12 12 5"></polyline>
                </svg>
                Indice Charts
            </a>
        </div>
    </div>

    <div class="summary">
        {summary}
    </div>

    <div id="chartdiv"></div>

    <div class="legend">
        <div class="legend-item">
            <div class="legend-line" style="background: #fbbf24;"></div>
            <span>EMA 9</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: #06b6d4;"></div>
            <span>EMA 21</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: #f97316;"></div>
            <span>EMA 50</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: #a855f7;"></div>
            <span>EMA 200</span>
        </div>
        <div class="legend-item" style="margin-left: 24px; padding-left: 24px; border-left: 1px solid #334155;">
            <div class="legend-line" style="background: #22c55e;"></div>
            <span>Resistencias</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: #ef4444;"></div>
            <span>Soportes</span>
        </div>
        <div class="legend-item">
            <div class="legend-zone" style="background: rgba(34, 197, 94, 0.15); border-color: #22c55e;"></div>
            <span>Zona LONG</span>
        </div>
        <div class="legend-item">
            <div class="legend-zone" style="background: rgba(239, 68, 68, 0.15); border-color: #ef4444;"></div>
            <span>Zona SHORT</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: #dc2626;"></div>
            <span>Stop Loss</span>
        </div>
        <div class="legend-item">
            <div class="legend-line" style="background: #0ea5e9;"></div>
            <span>Take Profit</span>
        </div>
    </div>

    <script>
        // Datos OHLC
        const ohlcData = {json.dumps(ohlc_data)};

        // Crear root
        am5.ready(function() {{

            // Crear root element
            var root = am5.Root.new("chartdiv");

            // Tema oscuro
            root.setThemes([am5themes_Dark.new(root)]);

            // Crear stock chart
            var stockChart = root.container.children.push(
                am5stock.StockChart.new(root, {{
                    paddingRight: 0
                }})
            );

            // Crear panel principal
            var mainPanel = stockChart.panels.push(
                am5stock.StockPanel.new(root, {{
                    panelControls: am5stock.PanelControls.new(root, {{}})
                }})
            );

            // Crear eje Y (valores)
            var valueAxis = mainPanel.yAxes.push(
                am5xy.ValueAxis.new(root, {{
                    renderer: am5xy.AxisRendererY.new(root, {{
                        pan: "zoom"
                    }}),
                    extraMin: 0.1,
                    tooltip: am5.Tooltip.new(root, {{}}),
                    numberFormat: "#,###.00",
                    extraTooltipPrecision: 2
                }})
            );

            // Crear eje X (fechas)
            var dateAxis = mainPanel.xAxes.push(
                am5xy.GaplessDateAxis.new(root, {{
                    baseInterval: {{
                        timeUnit: "minute",
                        count: 60
                    }},
                    renderer: am5xy.AxisRendererX.new(root, {{
                        pan: "zoom",
                        minorGridEnabled: true
                    }}),
                    tooltip: am5.Tooltip.new(root, {{}})
                }})
            );

            // Serie de velas
            var valueSeries = mainPanel.series.push(
                am5xy.CandlestickSeries.new(root, {{
                    name: "{ticker}",
                    clustered: false,
                    valueXField: "date",
                    valueYField: "close",
                    highValueYField: "high",
                    lowValueYField: "low",
                    openValueYField: "open",
                    calculateAggregates: true,
                    xAxis: dateAxis,
                    yAxis: valueAxis,
                    legendValueText: "O: [bold]{{openValueY}}[/] H: [bold]{{highValueY}}[/] L: [bold]{{lowValueY}}[/] C: [bold]{{valueY}}[/]"
                }})
            );

            // Colores de velas
            valueSeries.columns.template.setAll({{
                strokeWidth: 1
            }});

            // ========== SERIES DE EMAs ==========

            // EMA 9 - Amarillo
            var ema9Series = mainPanel.series.push(
                am5xy.LineSeries.new(root, {{
                    name: "EMA 9",
                    valueXField: "date",
                    valueYField: "ema9",
                    xAxis: dateAxis,
                    yAxis: valueAxis,
                    stroke: am5.color(0xfbbf24),
                    tooltip: am5.Tooltip.new(root, {{
                        labelText: "EMA9: {{valueY}}"
                    }})
                }})
            );
            ema9Series.strokes.template.setAll({{
                strokeWidth: 1.5
            }});

            // EMA 21 - Cyan
            var ema21Series = mainPanel.series.push(
                am5xy.LineSeries.new(root, {{
                    name: "EMA 21",
                    valueXField: "date",
                    valueYField: "ema21",
                    xAxis: dateAxis,
                    yAxis: valueAxis,
                    stroke: am5.color(0x06b6d4),
                    tooltip: am5.Tooltip.new(root, {{
                        labelText: "EMA21: {{valueY}}"
                    }})
                }})
            );
            ema21Series.strokes.template.setAll({{
                strokeWidth: 1.5
            }});

            // EMA 50 - Naranja
            var ema50Series = mainPanel.series.push(
                am5xy.LineSeries.new(root, {{
                    name: "EMA 50",
                    valueXField: "date",
                    valueYField: "ema50",
                    xAxis: dateAxis,
                    yAxis: valueAxis,
                    stroke: am5.color(0xf97316),
                    tooltip: am5.Tooltip.new(root, {{
                        labelText: "EMA50: {{valueY}}"
                    }})
                }})
            );
            ema50Series.strokes.template.setAll({{
                strokeWidth: 2
            }});

            // EMA 200 - Morado
            var ema200Series = mainPanel.series.push(
                am5xy.LineSeries.new(root, {{
                    name: "EMA 200",
                    valueXField: "date",
                    valueYField: "ema200",
                    xAxis: dateAxis,
                    yAxis: valueAxis,
                    stroke: am5.color(0xa855f7),
                    tooltip: am5.Tooltip.new(root, {{
                        labelText: "EMA200: {{valueY}}"
                    }})
                }})
            );
            ema200Series.strokes.template.setAll({{
                strokeWidth: 2.5
            }});

            valueSeries.columns.template.adapters.add("fill", function(fill, target) {{
                var dataItem = target.dataItem;
                if (dataItem) {{
                    if (dataItem.get("valueY") >= dataItem.get("openValueY")) {{
                        return am5.color(0x22c55e);
                    }} else {{
                        return am5.color(0xef4444);
                    }}
                }}
                return fill;
            }});

            valueSeries.columns.template.adapters.add("stroke", function(stroke, target) {{
                var dataItem = target.dataItem;
                if (dataItem) {{
                    if (dataItem.get("valueY") >= dataItem.get("openValueY")) {{
                        return am5.color(0x22c55e);
                    }} else {{
                        return am5.color(0xef4444);
                    }}
                }}
                return stroke;
            }});

            // Cursor
            mainPanel.set("cursor", am5xy.XYCursor.new(root, {{
                yAxis: valueAxis,
                xAxis: dateAxis,
                snapToSeries: [valueSeries],
                snapToSeriesBy: "y!"
            }}));

            // Scrollbar
            var scrollbar = mainPanel.set("scrollbarX", am5xy.XYChartScrollbar.new(root, {{
                orientation: "horizontal",
                height: 50
            }}));

            stockChart.toolsContainer.children.push(scrollbar);

            var sbDateAxis = scrollbar.chart.xAxes.push(
                am5xy.GaplessDateAxis.new(root, {{
                    baseInterval: {{
                        timeUnit: "minute",
                        count: 60
                    }},
                    renderer: am5xy.AxisRendererX.new(root, {{
                        minorGridEnabled: true
                    }})
                }})
            );

            var sbValueAxis = scrollbar.chart.yAxes.push(
                am5xy.ValueAxis.new(root, {{
                    renderer: am5xy.AxisRendererY.new(root, {{}})
                }})
            );

            var sbSeries = scrollbar.chart.series.push(
                am5xy.LineSeries.new(root, {{
                    valueYField: "close",
                    valueXField: "date",
                    xAxis: sbDateAxis,
                    yAxis: sbValueAxis
                }})
            );

            sbSeries.fills.template.setAll({{
                visible: true,
                fillOpacity: 0.3
            }});

            // Funcion para crear lineas horizontales
            function createHorizontalLine(value, color, label, id) {{
                var range = valueAxis.createAxisRange(
                    valueAxis.makeDataItem({{
                        value: value,
                        endValue: value
                    }})
                );

                range.get("grid").setAll({{
                    stroke: am5.color(color),
                    strokeOpacity: 0.8,
                    strokeWidth: 2,
                    strokeDasharray: [5, 3]
                }});

                range.get("label").setAll({{
                    text: label + " (" + value.toLocaleString() + ")",
                    fill: am5.color(color),
                    background: am5.Rectangle.new(root, {{
                        fill: am5.color(0x1e293b),
                        fillOpacity: 0.9
                    }}),
                    fontSize: 11,
                    paddingTop: 2,
                    paddingBottom: 2,
                    paddingLeft: 6,
                    paddingRight: 6,
                    location: 1
                }});
            }}

            // Funcion para crear zonas de entrada
            function createEntryZone(minValue, maxValue, fillColor, borderColor, label) {{
                var range = valueAxis.createAxisRange(
                    valueAxis.makeDataItem({{
                        value: minValue,
                        endValue: maxValue
                    }})
                );

                range.get("axisFill").setAll({{
                    fill: am5.color(borderColor),
                    fillOpacity: 0.15,
                    visible: true
                }});

                range.get("label").setAll({{
                    text: label,
                    fill: am5.color(borderColor),
                    fontSize: 11,
                    fontWeight: "500",
                    background: am5.Rectangle.new(root, {{
                        fill: am5.color(0x1e293b),
                        fillOpacity: 0.9
                    }}),
                    paddingTop: 2,
                    paddingBottom: 2,
                    paddingLeft: 6,
                    paddingRight: 6,
                    location: 0
                }});
            }}

            // Crear lineas de resistencia (verdes)
            {resistance_lines_js}

            // Crear lineas de soporte (rojas)
            {support_lines_js}

            // Crear zonas de entrada y niveles SL/TP
            {entry_zones_js}

            // Cargar datos en todas las series
            valueSeries.data.setAll(ohlcData);
            ema9Series.data.setAll(ohlcData);
            ema21Series.data.setAll(ohlcData);
            ema50Series.data.setAll(ohlcData);
            ema200Series.data.setAll(ohlcData);
            sbSeries.data.setAll(ohlcData);

            // Animacion inicial
            valueSeries.appear(1000);
            mainPanel.appear(1000, 100);

        }}); // end am5.ready()
    </script>
</body>
</html>
"""

    return html


def generate_chart_for_signal_file(signal_path: str, timeframe: str = "1H") -> Path:
    """Genera grafico desde un archivo de senal JSON."""
    with open(signal_path, "r", encoding="utf-8") as f:
        signal = json.load(f)

    return generate_chart_html(signal, timeframe)


# CLI
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="SACTI Chart Generator")
    parser.add_argument("--signal", type=str, help="Path al archivo JSON de la senal")
    parser.add_argument("--timeframe", type=str, default="1H",
                       choices=["5m", "15m", "1H", "1D"],
                       help="Timeframe del grafico")
    parser.add_argument("--all", action="store_true", help="Generar graficos para todas las senales de hoy")

    args = parser.parse_args()

    if args.signal:
        path = generate_chart_for_signal_file(args.signal, args.timeframe)
        if path:
            print(f"\nGrafico generado: {path}")

    elif args.all:
        from signal_manager import SIGNALS_DIR, get_today_date

        today = get_today_date()
        signals = list(SIGNALS_DIR.glob(f"{today}_*.json"))

        print(f"\nGenerando graficos para {len(signals)} senales...")

        for signal_file in signals:
            try:
                path = generate_chart_for_signal_file(str(signal_file), args.timeframe)
            except Exception as e:
                print(f"[ERROR] {signal_file.name}: {e}")

        print(f"\nGraficos guardados en: {CHARTS_DIR}")

    else:
        parser.print_help()
