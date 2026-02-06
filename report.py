"""
SACTI Trading AI — Generador de Reportes de Senales v2.0

Genera reportes completos de las senales guardadas.

Uso:
    python report.py                      # Lista todas las senales
    python report.py --detail             # Muestra detalle completo
    python report.py --format html        # Genera reporte HTML
    python report.py --format csv         # Exporta resumen a CSV
    python report.py --signal-id ID       # Detalle de una senal
"""

import argparse
import json
import csv
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional


SIGNALS_DIR = Path(__file__).parent / "signals"
REPORTS_DIR = Path(__file__).parent / "results" / "reports"


def load_all_signals() -> List[Dict[str, Any]]:
    """Carga todas las senales desde el directorio."""
    signals = []
    if not SIGNALS_DIR.exists():
        return signals

    for file in sorted(SIGNALS_DIR.glob("*.json")):
        try:
            with open(file, "r", encoding="utf-8") as f:
                signal = json.load(f)
                signal["_filename"] = file.name
                signals.append(signal)
        except Exception as e:
            print(f"Error cargando {file}: {e}")

    return signals


def format_number(value, decimals=2):
    """Formatea un numero de forma segura."""
    if value is None:
        return "N/A"
    if isinstance(value, (int, float)):
        if value != value:  # NaN check
            return "N/A"
        return f"{value:,.{decimals}f}"
    return str(value)


def safe_pct(value, default=0):
    """Retorna un valor seguro para formatear como porcentaje."""
    if value is None or (isinstance(value, float) and value != value):
        return default
    return value


def safe_num(value, default=0):
    """Retorna un valor seguro para formatear como numero."""
    if value is None or (isinstance(value, float) and value != value):
        return default
    return value


def print_section(title: str, char: str = "="):
    """Imprime un titulo de seccion."""
    print(f"\n{char * 70}")
    print(f"  {title}")
    print(f"{char * 70}")


def print_subsection(title: str):
    """Imprime un subtitulo."""
    print(f"\n  ## {title}")
    print(f"  {'-' * 50}")


def format_signal_list(signals: List[Dict]) -> None:
    """Muestra lista resumida de senales."""
    print_section("SENALES GUARDADAS")
    print(f"  Total: {len(signals)}\n")

    for s in signals:
        decision = s.get("decision", {})
        market = s.get("market_data", {})
        tech = s.get("technical_analyst", {})

        action = decision.get("action", "N/A")
        print(f"  [{s.get('signal_id', 'N/A')}] {s.get('instrument', 'N/A')}")
        print(f"    Fecha:     {s.get('timestamp', 'N/A')}")
        print(f"    Decision:  {action} | Confianza: {decision.get('confidence', 0):.0%}")
        print(f"    Precio:    ${format_number(market.get('price'))}")
        print(f"    Bias:      {tech.get('overall_bias', 'N/A')}")
        print()


def format_signal_detail(signal: Dict) -> None:
    """Muestra el detalle completo de una senal."""

    # === HEADER ===
    print_section(f"SENAL: {signal.get('signal_id', 'N/A')} - {signal.get('instrument', 'N/A')}")
    print(f"  Fecha: {signal.get('timestamp', 'N/A')}")
    print(f"  Sesion: {signal.get('session', 'N/A')}")

    # === DECISION ===
    decision = signal.get("decision", {})
    print_subsection("DECISION FINAL")
    action = decision.get("action", "N/A")
    direction = decision.get("direction")
    if direction:
        print(f"  Accion:      {action} {direction}")
    else:
        print(f"  Accion:      {action}")
    print(f"  Confianza:   {decision.get('confidence', 0):.0%}")
    print(f"  Resumen:     {decision.get('summary', 'N/A')}")

    # === MACRO ANALYST ===
    macro = signal.get("macro_analyst", {})
    if macro:
        print_subsection("MACRO ANALYST REPORT")
        print(f"  Ambiente:    {macro.get('environment', 'N/A')}")
        print(f"  Descripcion: {macro.get('environment_description', 'N/A')}")
        print(f"  Bias Macro:  {macro.get('macro_bias', 'N/A')}")

        print(f"\n  Correlaciones:")
        for name, data in macro.get("correlations", {}).items():
            value = format_number(data.get("value"))
            change = data.get("change_pct", 0)
            interp = data.get("interpretation", "")
            print(f"    {name:8}: {value:>10} ({change:+.2f}%) - {interp}")

        print(f"\n  Razonamiento Macro:")
        reasoning = macro.get("macro_reasoning", "N/A")
        # Word wrap
        words = reasoning.split()
        line = "    "
        for word in words:
            if len(line) + len(word) > 68:
                print(line)
                line = "    " + word + " "
            else:
                line += word + " "
        if line.strip():
            print(line)

    # === TECHNICAL ANALYST ===
    tech = signal.get("technical_analyst", {})
    if tech:
        print_subsection("TECHNICAL ANALYST REPORT")
        print(f"  Bias General:  {tech.get('overall_bias', 'N/A')}")
        print(f"  Estructura:    {tech.get('structure', 'N/A')}")

        # Timeframes
        print(f"\n  Analisis por Timeframe:")
        print(f"  {'TF':6} {'Bias':10} {'RSI':8} {'MACD':10} {'ADX':8} {'Senal'}")
        print(f"  {'-'*60}")

        for tf, data in tech.get("timeframes", {}).items():
            bias = data.get("bias", "N/A")[:10]
            rsi = data.get("rsi", {})
            rsi_val = format_number(rsi.get("value"), 1) if isinstance(rsi, dict) else "N/A"
            macd = data.get("macd", {})
            macd_val = format_number(macd.get("histogram"), 1) if isinstance(macd, dict) else "N/A"
            adx = data.get("adx", {})
            adx_val = format_number(adx.get("value"), 1) if isinstance(adx, dict) else "N/A"
            signals = data.get("signals", {})
            sig = signals.get("rsi_signal", "neutral") if isinstance(signals, dict) else "N/A"
            print(f"  {tf:6} {bias:10} {rsi_val:>8} {macd_val:>10} {adx_val:>8} {sig}")

        # Interpretaciones por TF
        print(f"\n  Interpretaciones:")
        for tf, data in tech.get("timeframes", {}).items():
            rsi = data.get("rsi", {})
            if isinstance(rsi, dict) and rsi.get("interpretation"):
                print(f"    {tf} RSI: {rsi.get('interpretation')}")
            macd = data.get("macd", {})
            if isinstance(macd, dict) and macd.get("interpretation"):
                print(f"    {tf} MACD: {macd.get('interpretation')}")
            adx = data.get("adx", {})
            if isinstance(adx, dict) and adx.get("interpretation"):
                print(f"    {tf} ADX: {adx.get('interpretation')}")

        # Niveles clave
        levels = tech.get("key_levels", {})
        if levels:
            print(f"\n  Niveles Clave:")
            print(f"    RESISTENCIAS:")
            for r in levels.get("resistances", []):
                print(f"      ${safe_num(r.get('level'), 0):,.0f} [{r.get('type', '')}] - {r.get('description', '')}")
            print(f"    SOPORTES:")
            for s in levels.get("supports", []):
                print(f"      ${safe_num(s.get('level'), 0):,.0f} [{s.get('type', '')}] - {s.get('description', '')}")

        # Divergencias
        div = tech.get("divergences", {})
        if div and div.get("detected"):
            print(f"\n  Divergencias Detectadas:")
            print(f"    Tipo: {div.get('type', 'N/A')}")
            print(f"    {div.get('description', '')}")

        # Resumen tecnico
        if tech.get("technical_summary"):
            print(f"\n  Resumen Tecnico:")
            summary = tech.get("technical_summary", "")
            words = summary.split()
            line = "    "
            for word in words:
                if len(line) + len(word) > 68:
                    print(line)
                    line = "    " + word + " "
                else:
                    line += word + " "
            if line.strip():
                print(line)

    # === RISK MANAGER ===
    risk = signal.get("risk_manager", {})
    if risk:
        print_subsection("RISK MANAGER REPORT")
        print(f"  Evaluacion de Riesgo: {risk.get('current_risk_assessment', 'N/A')}")

        print(f"\n  Factores de Riesgo:")
        for factor in risk.get("risk_factors", []):
            print(f"    - {factor}")

        sizing = risk.get("position_sizing", {})
        if sizing:
            print(f"\n  Position Sizing:")
            print(f"    Max riesgo/trade:     {sizing.get('max_risk_per_trade_pct', 'N/A')}%")
            print(f"    Max perdida diaria:   {sizing.get('max_daily_loss_pct', 'N/A')}%")
            print(f"    Max trades/dia:       {sizing.get('max_trades_per_day', 'N/A')}")
            print(f"    Recomendacion:        {sizing.get('recommended_position_size', 'N/A')}")

        atr = risk.get("atr_analysis", {})
        if atr:
            print(f"\n  Analisis ATR:")
            print(f"    ATR 5m:  {format_number(atr.get('atr_5m'))} pts")
            print(f"    ATR 1H:  {format_number(atr.get('atr_1h'))} pts")
            print(f"    ATR 1D:  {format_number(atr.get('atr_1d'))} pts")
            print(f"    Volatilidad: {atr.get('volatility_assessment', 'N/A')}")

        params = risk.get("suggested_parameters", {})
        if params:
            print(f"\n  Parametros Sugeridos:")
            print(f"    Metodo SL:       {params.get('stop_loss_method', 'N/A')}")
            print(f"    SL 5m:           {params.get('stop_loss_5m_pts', 'N/A')} pts")
            print(f"    SL 1H:           {params.get('stop_loss_1h_pts', 'N/A')} pts")
            print(f"    Min R:R:         {params.get('take_profit_min_rr', 'N/A')}")
            print(f"    Trailing activa: {params.get('trailing_stop_activation', 'N/A')}")

    # === TRADE REASONING ===
    reasoning = signal.get("trade_reasoning", {})
    if reasoning:
        print_subsection("RAZONAMIENTO DE TRADE")

        why_not_long = reasoning.get("why_not_long", {})
        if why_not_long:
            print(f"\n  POR QUE NO LONG:")
            print(f"    {why_not_long.get('summary', '')}")
            print(f"\n    Razones:")
            for r in why_not_long.get("reasons", []):
                print(f"      - {r}")
            print(f"\n    Que cambiaria mi opinion:")
            for w in why_not_long.get("what_would_change_mind", []):
                print(f"      + {w}")

        why_not_short = reasoning.get("why_not_short", {})
        if why_not_short:
            print(f"\n  POR QUE NO SHORT:")
            print(f"    {why_not_short.get('summary', '')}")
            print(f"\n    Razones:")
            for r in why_not_short.get("reasons", []):
                print(f"      - {r}")
            print(f"\n    Que cambiaria mi opinion:")
            for w in why_not_short.get("what_would_change_mind", []):
                print(f"      + {w}")

    # === SCENARIOS ===
    scenarios = signal.get("scenarios", {})
    if scenarios:
        print_subsection("ESCENARIOS")

        for key, sc in scenarios.items():
            print(f"\n  [{sc.get('name', key)}] - Probabilidad: {sc.get('probability', 'N/A')}")
            print(f"  {'-' * 50}")

            print(f"    Condiciones de entrada:")
            for cond in sc.get("trigger_conditions", []):
                print(f"      - {cond}")

            entry = sc.get("entry", {})
            print(f"\n    Entry: ${safe_num(entry.get('zone_min'), 0):,.0f} - ${safe_num(entry.get('zone_max'), 0):,.0f}")
            print(f"    Entry ideal: ${safe_num(entry.get('ideal_entry'), 0):,.0f}")

            sl = sc.get("stop_loss", {})
            print(f"\n    Stop Loss: ${safe_num(sl.get('price'), 0):,.0f} ({safe_num(sl.get('distance_pts'), 0)} pts)")
            print(f"    Razon SL: {sl.get('reason', 'N/A')}")

            print(f"\n    Take Profits:")
            for tp in sc.get("take_profits", []):
                print(f"      TP{tp.get('level', '')}: ${safe_num(tp.get('price'), 0):,.0f} (+{safe_num(tp.get('distance_pts'), 0)} pts) R:R {tp.get('rr', 'N/A')} - {tp.get('reason', '')}")

            print(f"\n    Gestion: {sc.get('position_management', 'N/A')}")

    # === ALERTS ===
    alerts = signal.get("alerts", [])
    if alerts:
        print_subsection("ALERTAS A MONITOREAR")

        for alert in alerts:
            priority = alert.get("priority", "MEDIA")
            icon = "[!]" if priority == "ALTA" else "[ ]"
            print(f"\n  {icon} {alert.get('condition', 'N/A')}")
            print(f"      Actual: {format_number(alert.get('current_value'))} -> Target: {format_number(alert.get('target_value'))}")
            print(f"      Interpretacion: {alert.get('interpretation', 'N/A')}")

    # === METADATA ===
    meta = signal.get("metadata", {})
    if meta:
        print_subsection("METADATA")
        print(f"  Analista:      {meta.get('analyst', 'N/A')}")
        print(f"  Modelo:        {meta.get('model', 'N/A')}")
        print(f"  Tipo:          {meta.get('analysis_type', 'N/A')}")
        print(f"  Agentes:       {', '.join(meta.get('agents_used', []))}")
        print(f"  Valido hasta:  {meta.get('valid_until', 'N/A')}")
        print(f"  Prox revision: {meta.get('next_review', 'N/A')}")
        print(f"  Status:        {meta.get('status', 'N/A')}")
        print(f"  Version:       {meta.get('version', 'N/A')}")

    print("\n" + "=" * 70)
    print("  FIN DEL REPORTE")
    print("=" * 70)


def export_to_html(signals: List[Dict], output_path: Path):
    """Genera reporte HTML completo."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    html = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>SACTI Trading AI - Reporte</title>
    <style>
        * { box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; margin: 0; padding: 20px; background: #0a0a1a; color: #e0e0e0; }
        h1 { color: #00d4ff; border-bottom: 2px solid #00d4ff; padding-bottom: 10px; }
        h2 { color: #ff6b6b; margin-top: 30px; }
        h3 { color: #4ecdc4; margin-top: 20px; }
        .signal { background: #12122a; border-radius: 10px; padding: 25px; margin: 20px 0; border-left: 4px solid #00d4ff; }
        .decision-box { background: #1a1a3a; padding: 20px; border-radius: 8px; margin: 15px 0; text-align: center; }
        .no-trade { border-color: #ffc107; }
        .long { border-color: #28a745; }
        .short { border-color: #dc3545; }
        .action { font-size: 2em; font-weight: bold; }
        .action.NO_TRADE { color: #ffc107; }
        .action.LONG { color: #28a745; }
        .action.SHORT { color: #dc3545; }
        .confidence { font-size: 1.5em; color: #888; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0; }
        .card { background: #1a1a3a; padding: 15px; border-radius: 8px; }
        .card h4 { color: #00d4ff; margin-top: 0; }
        table { width: 100%; border-collapse: collapse; margin: 10px 0; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #333; }
        th { background: #1a1a3a; color: #00d4ff; }
        .bullish { color: #28a745; }
        .bearish { color: #dc3545; }
        .neutral { color: #ffc107; }
        ul { margin: 5px 0; padding-left: 20px; }
        li { margin: 5px 0; }
        .scenario { background: #1a1a3a; padding: 15px; border-radius: 8px; margin: 10px 0; border-left: 3px solid #4ecdc4; }
        .scenario h4 { margin-top: 0; color: #4ecdc4; }
        .alert { padding: 10px; margin: 5px 0; border-radius: 5px; }
        .alert.ALTA { background: rgba(220,53,69,0.2); border-left: 3px solid #dc3545; }
        .alert.MEDIA { background: rgba(255,193,7,0.2); border-left: 3px solid #ffc107; }
        .footer { text-align: center; margin-top: 40px; padding: 20px; color: #666; border-top: 1px solid #333; }
    </style>
</head>
<body>
    <h1>SACTI Trading AI - Reporte de Senales</h1>
    <p>Generado: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + f"""</p>
    <p>Total de senales: {len(signals)}</p>
"""

    for s in signals:
        decision = s.get("decision", {})
        action = decision.get("action", "N/A")
        action_class = action.lower().replace("_", "-")

        html += f"""
    <div class="signal {action_class}">
        <h2>{s.get('signal_id', 'N/A')} - {s.get('instrument', 'N/A')}</h2>
        <p><strong>Fecha:</strong> {s.get('timestamp', 'N/A')} | <strong>Sesion:</strong> {s.get('session', 'N/A')}</p>

        <div class="decision-box">
            <div class="action {action}">{action}</div>
            <div class="confidence">Confianza: {decision.get('confidence', 0):.0%}</div>
            <p>{decision.get('summary', '')}</p>
        </div>
"""

        # Macro
        macro = s.get("macro_analyst", {})
        if macro:
            html += f"""
        <h3>Macro Analyst</h3>
        <div class="card">
            <p><strong>Ambiente:</strong> {macro.get('environment', 'N/A')} - {macro.get('environment_description', '')}</p>
            <p><strong>Bias Macro:</strong> <span class="{'bearish' if 'BAJISTA' in macro.get('macro_bias', '') else 'bullish'}">{macro.get('macro_bias', 'N/A')}</span></p>
            <table>
                <tr><th>Indicador</th><th>Valor</th><th>Cambio</th><th>Interpretacion</th></tr>
"""
            for name, data in macro.get("correlations", {}).items():
                change_pct = safe_pct(data.get('change_pct'), 0)
                html += f"""                <tr><td>{name}</td><td>{format_number(data.get('value'))}</td><td>{change_pct:+.2f}%</td><td>{data.get('interpretation', '')}</td></tr>
"""
            html += f"""            </table>
            <p><strong>Razonamiento:</strong> {macro.get('macro_reasoning', '')}</p>
        </div>
"""

        # Technical
        tech = s.get("technical_analyst", {})
        if tech:
            bias_class = "bearish" if "BAJISTA" in tech.get("overall_bias", "") else "bullish" if "ALCISTA" in tech.get("overall_bias", "") else "neutral"
            html += f"""
        <h3>Technical Analyst</h3>
        <div class="card">
            <p><strong>Bias:</strong> <span class="{bias_class}">{tech.get('overall_bias', 'N/A')}</span></p>
            <p><strong>Estructura:</strong> {tech.get('structure', 'N/A')}</p>

            <h4>Timeframes</h4>
            <table>
                <tr><th>TF</th><th>Bias</th><th>RSI</th><th>MACD</th><th>ADX</th></tr>
"""
            for tf, data in tech.get("timeframes", {}).items():
                rsi = data.get("rsi", {})
                rsi_val = format_number(rsi.get("value"), 1) if isinstance(rsi, dict) else "N/A"
                macd = data.get("macd", {})
                macd_val = format_number(macd.get("histogram"), 1) if isinstance(macd, dict) else "N/A"
                adx = data.get("adx", {})
                adx_val = format_number(adx.get("value"), 1) if isinstance(adx, dict) else "N/A"
                html += f"""                <tr><td>{tf}</td><td>{data.get('bias', 'N/A')}</td><td>{rsi_val}</td><td>{macd_val}</td><td>{adx_val}</td></tr>
"""
            html += """            </table>
"""

            # Key levels
            levels = tech.get("key_levels", {})
            if levels:
                html += """            <div class="grid">
                <div>
                    <h4>Resistencias</h4>
                    <ul>
"""
                for r in levels.get("resistances", []):
                    html += f"""                        <li>${safe_num(r.get('level'), 0):,.0f} - {r.get('description', '')}</li>
"""
                html += """                    </ul>
                </div>
                <div>
                    <h4>Soportes</h4>
                    <ul>
"""
                for sup in levels.get("supports", []):
                    html += f"""                        <li>${safe_num(sup.get('level'), 0):,.0f} - {sup.get('description', '')}</li>
"""
                html += """                    </ul>
                </div>
            </div>
"""
            html += """        </div>
"""

        # Risk Manager
        risk = s.get("risk_manager", {})
        if risk:
            html += f"""
        <h3>Risk Manager</h3>
        <div class="card">
            <p><strong>Evaluacion:</strong> {risk.get('current_risk_assessment', 'N/A')}</p>
            <h4>Factores de Riesgo</h4>
            <ul>
"""
            for factor in risk.get("risk_factors", []):
                html += f"""                <li>{factor}</li>
"""
            html += """            </ul>
        </div>
"""

        # Trade Reasoning
        reasoning = s.get("trade_reasoning", {})
        if reasoning:
            html += """
        <h3>Razonamiento</h3>
        <div class="grid">
"""
            why_long = reasoning.get("why_not_long", {})
            if why_long:
                html += f"""            <div class="card">
                <h4>Por que NO LONG</h4>
                <p><em>{why_long.get('summary', '')}</em></p>
                <ul>
"""
                for r in why_long.get("reasons", []):
                    html += f"""                    <li>{r}</li>
"""
                html += """                </ul>
            </div>
"""
            why_short = reasoning.get("why_not_short", {})
            if why_short:
                html += f"""            <div class="card">
                <h4>Por que NO SHORT</h4>
                <p><em>{why_short.get('summary', '')}</em></p>
                <ul>
"""
                for r in why_short.get("reasons", []):
                    html += f"""                    <li>{r}</li>
"""
                html += """                </ul>
            </div>
"""
            html += """        </div>
"""

        # Scenarios
        scenarios = s.get("scenarios", {})
        if scenarios:
            html += """
        <h3>Escenarios</h3>
"""
            for key, sc in scenarios.items():
                html += f"""        <div class="scenario">
            <h4>{sc.get('name', key)} - Probabilidad: {sc.get('probability', 'N/A')}</h4>
            <p><strong>Condiciones:</strong></p>
            <ul>
"""
                for cond in sc.get("trigger_conditions", []):
                    html += f"""                <li>{cond}</li>
"""
                entry = sc.get("entry", {})
                sl = sc.get("stop_loss", {})
                html += f"""            </ul>
            <p><strong>Entry:</strong> ${safe_num(entry.get('zone_min'), 0):,.0f} - ${safe_num(entry.get('zone_max'), 0):,.0f}</p>
            <p><strong>Stop Loss:</strong> ${safe_num(sl.get('price'), 0):,.0f} ({safe_num(sl.get('distance_pts'), 0)} pts) - {sl.get('reason', '')}</p>
            <p><strong>Take Profits:</strong></p>
            <ul>
"""
                for tp in sc.get("take_profits", []):
                    html += f"""                <li>TP{tp.get('level', '')}: ${safe_num(tp.get('price'), 0):,.0f} (R:R {tp.get('rr', 'N/A')}) - {tp.get('reason', '')}</li>
"""
                html += f"""            </ul>
            <p><strong>Gestion:</strong> {sc.get('position_management', '')}</p>
        </div>
"""

        # Alerts
        alerts = s.get("alerts", [])
        if alerts:
            html += """
        <h3>Alertas</h3>
"""
            for alert in alerts:
                priority = alert.get("priority", "MEDIA")
                html += f"""        <div class="alert {priority}">
            <strong>{alert.get('condition', '')}</strong><br>
            Actual: {format_number(alert.get('current_value'))} → Target: {format_number(alert.get('target_value'))}<br>
            <em>{alert.get('interpretation', '')}</em>
        </div>
"""

        html += """    </div>
"""

    html += """
    <div class="footer">
        <p>SACTI Trading AI - Sistema Multi-Agente de Trading</p>
        <p>Este reporte es solo para fines informativos. No es consejo financiero.</p>
    </div>
</body>
</html>
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Reporte HTML generado: {output_path}")


def get_signal_date(signal: Dict) -> str:
    """Extrae la fecha de una senal (YYYY-MM-DD)."""
    timestamp = signal.get("timestamp", "")
    if timestamp:
        # Formato: 2026-02-06T00:25:00-06:00
        return timestamp[:10]
    signal_id = signal.get("signal_id", "")
    if signal_id:
        # Formato: 2026-02-06_001
        return signal_id[:10]
    return datetime.now().strftime("%Y-%m-%d")


def get_report_dir_for_date(date_str: str) -> Path:
    """Obtiene o crea el directorio de reportes para una fecha."""
    date_dir = REPORTS_DIR / date_str
    date_dir.mkdir(parents=True, exist_ok=True)
    return date_dir


def export_single_html(signal: Dict, output_path: Optional[Path] = None):
    """Genera HTML individual para una senal."""

    # Obtener fecha y crear directorio
    signal_date = get_signal_date(signal)
    date_dir = get_report_dir_for_date(signal_date)

    # Generar nombre de archivo
    signal_id = signal.get("signal_id", "unknown")
    instrument = signal.get("instrument", "XX").replace("=", "").replace("-", "")
    action = signal.get("decision", {}).get("action", "UNKNOWN")

    if output_path is None:
        filename = f"{instrument}_{action}.html"
        output_path = date_dir / filename

    decision = signal.get("decision", {})
    action = decision.get("action", "N/A")
    action_class = action.lower().replace("_", "-")

    # Colores segun accion
    action_colors = {
        "LONG": {"border": "#28a745", "text": "#28a745", "bg": "rgba(40,167,69,0.1)"},
        "SHORT": {"border": "#dc3545", "text": "#dc3545", "bg": "rgba(220,53,69,0.1)"},
        "NO_TRADE": {"border": "#ffc107", "text": "#ffc107", "bg": "rgba(255,193,7,0.1)"},
    }
    colors = action_colors.get(action, action_colors["NO_TRADE"])

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{signal_id} | {signal.get('instrument', 'N/A')} | {action}</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Segoe UI', -apple-system, sans-serif;
            background: linear-gradient(135deg, #0a0a1a 0%, #1a1a3a 100%);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}

        /* Header */
        .header {{
            background: #12122a;
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 20px;
            border-left: 5px solid {colors['border']};
        }}
        .header-top {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 15px; }}
        .signal-id {{ font-size: 0.9em; color: #888; }}
        .instrument {{ font-size: 2.5em; font-weight: bold; color: #00d4ff; }}
        .timestamp {{ color: #888; margin-top: 5px; }}

        /* Decision Box */
        .decision-box {{
            background: {colors['bg']};
            border: 2px solid {colors['border']};
            border-radius: 10px;
            padding: 20px;
            text-align: center;
            margin-top: 20px;
        }}
        .action {{ font-size: 3em; font-weight: bold; color: {colors['text']}; }}
        .confidence {{ font-size: 1.5em; color: #888; margin: 10px 0; }}
        .summary {{ font-size: 1.1em; color: #ccc; max-width: 800px; margin: 0 auto; }}

        /* Sections */
        .section {{
            background: #12122a;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
        }}
        .section-title {{
            font-size: 1.4em;
            color: #00d4ff;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 1px solid #333;
        }}

        /* Grid layouts */
        .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
        .grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; }}

        /* Cards */
        .card {{
            background: #1a1a3a;
            border-radius: 10px;
            padding: 20px;
        }}
        .card-title {{ color: #4ecdc4; font-size: 1.1em; margin-bottom: 15px; }}

        /* Metric boxes */
        .metric {{
            background: #1a1a3a;
            border-radius: 8px;
            padding: 15px;
            text-align: center;
        }}
        .metric-value {{ font-size: 1.8em; font-weight: bold; color: #00d4ff; }}
        .metric-label {{ font-size: 0.85em; color: #888; margin-top: 5px; }}

        /* Tables */
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #333; }}
        th {{ background: #1a1a3a; color: #00d4ff; font-weight: 600; }}
        tr:hover {{ background: rgba(0,212,255,0.05); }}

        /* Colors */
        .bullish, .positive {{ color: #28a745; }}
        .bearish, .negative {{ color: #dc3545; }}
        .neutral {{ color: #ffc107; }}

        /* Lists */
        ul {{ list-style: none; padding: 0; }}
        li {{ padding: 8px 0; padding-left: 20px; position: relative; }}
        li:before {{ content: "•"; position: absolute; left: 0; color: #00d4ff; }}
        .reason-list li:before {{ content: "✗"; color: #dc3545; }}
        .change-list li:before {{ content: "✓"; color: #28a745; }}

        /* Scenarios */
        .scenario {{
            background: #1a1a3a;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 15px;
            border-left: 4px solid #4ecdc4;
        }}
        .scenario-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }}
        .scenario-name {{ font-size: 1.2em; color: #4ecdc4; font-weight: bold; }}
        .scenario-prob {{
            background: #4ecdc4;
            color: #000;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
        }}

        /* Alerts */
        .alert {{
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 10px;
        }}
        .alert.ALTA {{ background: rgba(220,53,69,0.15); border-left: 4px solid #dc3545; }}
        .alert.MEDIA {{ background: rgba(255,193,7,0.15); border-left: 4px solid #ffc107; }}
        .alert-condition {{ font-weight: bold; color: #fff; }}
        .alert-values {{ color: #888; font-size: 0.9em; margin: 5px 0; }}
        .alert-interp {{ color: #ccc; }}

        /* Levels */
        .level {{
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #333;
        }}
        .level:last-child {{ border-bottom: none; }}
        .level-price {{ font-weight: bold; color: #00d4ff; }}
        .level-desc {{ color: #888; font-size: 0.9em; }}

        /* Footer */
        .footer {{
            text-align: center;
            padding: 30px;
            color: #666;
            border-top: 1px solid #333;
            margin-top: 20px;
        }}
        .footer p {{ margin: 5px 0; }}

        /* Buttons */
        .btn {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 12px 24px;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 14px;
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
            background: #1e293b;
            color: #94a3b8;
            border: 1px solid #334155;
        }}
        .btn-secondary:hover {{
            background: #334155;
            color: #e2e8f0;
        }}
        .header-actions {{
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
        }}

        /* Trade params */
        .trade-params {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
            margin: 15px 0;
        }}
        .param {{
            background: #0a0a1a;
            padding: 10px;
            border-radius: 5px;
            text-align: center;
        }}
        .param-label {{ font-size: 0.8em; color: #888; }}
        .param-value {{ font-size: 1.1em; color: #00d4ff; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
"""

    # Header con botones de navegacion
    # Generar nombre del archivo de grafico
    chart_instrument = signal.get("instrument", "XX").replace("=", "").replace("-", "")
    chart_filename = f"{signal.get('signal_id', 'unknown')}_{chart_instrument}_1H_chart.html"

    html += f"""
        <div class="header">
            <div class="header-top">
                <div>
                    <div class="signal-id">Signal ID: {signal.get('signal_id', 'N/A')}</div>
                    <div class="instrument">{signal.get('instrument', 'N/A')}</div>
                    <div class="timestamp">{signal.get('timestamp', 'N/A')} | Sesion: {signal.get('session', 'N/A')}</div>
                </div>
                <div class="header-actions">
                    <a href="../../charts/{chart_filename}" class="btn btn-primary">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
                        </svg>
                        Ver Grafico
                    </a>
                    <a href="index.html" class="btn btn-secondary">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <line x1="19" y1="12" x2="5" y2="12"></line>
                            <polyline points="12 19 5 12 12 5"></polyline>
                        </svg>
                        Volver al Indice
                    </a>
                </div>
            </div>

            <div class="decision-box">
                <div class="action">{action}</div>
                <div class="confidence">Confianza: {decision.get('confidence', 0):.0%}</div>
                <div class="summary">{decision.get('summary', '')}</div>
            </div>
        </div>
"""

    # Macro Analyst
    macro = signal.get("macro_analyst", {})
    if macro:
        env = macro.get("environment", "N/A")
        env_class = "bullish" if env == "RISK-ON" else "bearish" if env == "RISK-OFF" else "neutral"

        html += f"""
        <div class="section">
            <div class="section-title">MACRO ANALYST</div>

            <div class="grid-4">
                <div class="metric">
                    <div class="metric-value {env_class}">{env}</div>
                    <div class="metric-label">Ambiente</div>
                </div>
"""
        for name, data in macro.get("correlations", {}).items():
            change = data.get("change_pct", 0)
            change_class = "positive" if change > 0 else "negative" if change < 0 else "neutral"
            html += f"""
                <div class="metric">
                    <div class="metric-value">{format_number(data.get('value'))}</div>
                    <div class="metric-label">{name} <span class="{change_class}">({change:+.1f}%)</span></div>
                </div>
"""
        html += """
            </div>

            <div class="card" style="margin-top: 20px;">
                <div class="card-title">Razonamiento Macro</div>
"""
        html += f"""
                <p>{macro.get('macro_reasoning', 'N/A')}</p>
            </div>
        </div>
"""

    # Technical Analyst
    tech = signal.get("technical_analyst", {})
    if tech:
        bias = tech.get("overall_bias", "N/A")
        bias_class = "bullish" if "ALCISTA" in bias else "bearish" if "BAJISTA" in bias else "neutral"

        html += f"""
        <div class="section">
            <div class="section-title">TECHNICAL ANALYST</div>

            <div class="grid-2">
                <div class="metric">
                    <div class="metric-value {bias_class}">{bias}</div>
                    <div class="metric-label">Bias General</div>
                </div>
                <div class="card">
                    <div class="card-title">Estructura</div>
                    <p>{tech.get('structure', 'N/A')}</p>
                </div>
            </div>

            <h4 style="color: #4ecdc4; margin: 20px 0 15px;">Analisis por Timeframe</h4>
            <table>
                <tr>
                    <th>TF</th>
                    <th>Bias</th>
                    <th>RSI</th>
                    <th>MACD</th>
                    <th>ADX</th>
                    <th>Interpretacion</th>
                </tr>
"""
        for tf, data in tech.get("timeframes", {}).items():
            rsi = data.get("rsi", {})
            macd = data.get("macd", {})
            adx = data.get("adx", {})
            tf_bias = data.get("bias", "N/A")
            tf_bias_class = "bullish" if "ALCISTA" in tf_bias.upper() else "bearish" if "BAJISTA" in tf_bias.upper() else "neutral"

            rsi_val = format_number(rsi.get("value"), 1) if isinstance(rsi, dict) else "N/A"
            macd_val = format_number(macd.get("histogram"), 1) if isinstance(macd, dict) else "N/A"
            adx_val = format_number(adx.get("value"), 1) if isinstance(adx, dict) else "N/A"
            interp = rsi.get("interpretation", "")[:50] + "..." if len(rsi.get("interpretation", "")) > 50 else rsi.get("interpretation", "")

            html += f"""
                <tr>
                    <td><strong>{tf}</strong></td>
                    <td class="{tf_bias_class}">{tf_bias}</td>
                    <td>{rsi_val}</td>
                    <td>{macd_val}</td>
                    <td>{adx_val}</td>
                    <td style="font-size: 0.85em; color: #888;">{interp}</td>
                </tr>
"""
        html += """
            </table>
"""

        # Key Levels
        levels = tech.get("key_levels", {})
        if levels:
            html += """
            <div class="grid-2" style="margin-top: 20px;">
                <div class="card">
                    <div class="card-title" style="color: #dc3545;">Resistencias</div>
"""
            for r in levels.get("resistances", []):
                html += f"""
                    <div class="level">
                        <span class="level-price">${safe_num(r.get('level'), 0):,.0f}</span>
                        <span class="level-desc">{r.get('description', '')}</span>
                    </div>
"""
            html += """
                </div>
                <div class="card">
                    <div class="card-title" style="color: #28a745;">Soportes</div>
"""
            for s in levels.get("supports", []):
                html += f"""
                    <div class="level">
                        <span class="level-price">${safe_num(s.get('level'), 0):,.0f}</span>
                        <span class="level-desc">{s.get('description', '')}</span>
                    </div>
"""
            html += """
                </div>
            </div>
"""

        # Technical Summary
        if tech.get("technical_summary"):
            html += f"""
            <div class="card" style="margin-top: 20px;">
                <div class="card-title">Resumen Tecnico</div>
                <p>{tech.get('technical_summary', '')}</p>
            </div>
"""
        html += """
        </div>
"""

    # Risk Manager
    risk = signal.get("risk_manager", {})
    if risk:
        risk_level = risk.get("current_risk_assessment", "N/A")
        risk_class = "bearish" if risk_level == "ALTO" else "neutral" if risk_level == "MODERADO" else "bullish"

        html += f"""
        <div class="section">
            <div class="section-title">RISK MANAGER</div>

            <div class="grid-2">
                <div class="metric">
                    <div class="metric-value {risk_class}">{risk_level}</div>
                    <div class="metric-label">Nivel de Riesgo</div>
                </div>
                <div class="card">
                    <div class="card-title">Factores de Riesgo</div>
                    <ul>
"""
        for factor in risk.get("risk_factors", []):
            html += f"""                        <li>{factor}</li>
"""
        html += """
                    </ul>
                </div>
            </div>
"""

        # ATR Analysis
        atr = risk.get("atr_analysis", {})
        if atr:
            html += """
            <div class="trade-params" style="margin-top: 20px;">
"""
            html += f"""
                <div class="param">
                    <div class="param-label">ATR 5m</div>
                    <div class="param-value">{format_number(atr.get('atr_5m'))} pts</div>
                </div>
                <div class="param">
                    <div class="param-label">ATR 1H</div>
                    <div class="param-value">{format_number(atr.get('atr_1h'))} pts</div>
                </div>
                <div class="param">
                    <div class="param-label">ATR 1D</div>
                    <div class="param-value">{format_number(atr.get('atr_1d'))} pts</div>
                </div>
                <div class="param">
                    <div class="param-label">Volatilidad</div>
                    <div class="param-value" style="font-size: 0.9em;">{atr.get('volatility_assessment', 'N/A')[:15]}</div>
                </div>
"""
            html += """
            </div>
"""
        html += """
        </div>
"""

    # Trade Reasoning
    reasoning = signal.get("trade_reasoning", {})
    if reasoning:
        html += """
        <div class="section">
            <div class="section-title">RAZONAMIENTO</div>
            <div class="grid-2">
"""
        # Why Long / Why Not Long
        why_long = reasoning.get("why_long", {})
        why_not_long = reasoning.get("why_not_long", {})

        if why_long:
            html += f"""
                <div class="card">
                    <div class="card-title" style="color: #28a745;">Por que LONG</div>
                    <p style="margin-bottom: 15px; color: #ccc;"><em>{why_long.get('summary', '')}</em></p>
                    <ul class="change-list">
"""
            for r in why_long.get("reasons", []):
                html += f"""                        <li>{r}</li>
"""
            html += """
                    </ul>
                </div>
"""

        if why_not_long:
            html += f"""
                <div class="card">
                    <div class="card-title" style="color: #dc3545;">Por que NO LONG</div>
                    <p style="margin-bottom: 15px; color: #ccc;"><em>{why_not_long.get('summary', '')}</em></p>
                    <ul class="reason-list">
"""
            for r in why_not_long.get("reasons", []):
                html += f"""                        <li>{r}</li>
"""
            html += """
                    </ul>
"""
            if why_not_long.get("what_would_change_mind"):
                html += """
                    <div class="card-title" style="color: #28a745; margin-top: 15px;">Que cambiaria mi opinion</div>
                    <ul class="change-list">
"""
                for w in why_not_long.get("what_would_change_mind", []):
                    html += f"""                        <li>{w}</li>
"""
                html += """
                    </ul>
"""
            html += """
                </div>
"""

        # Why Not Short
        why_not_short = reasoning.get("why_not_short", {})
        if why_not_short:
            html += f"""
                <div class="card">
                    <div class="card-title" style="color: #dc3545;">Por que NO SHORT</div>
                    <p style="margin-bottom: 15px; color: #ccc;"><em>{why_not_short.get('summary', '')}</em></p>
                    <ul class="reason-list">
"""
            for r in why_not_short.get("reasons", []):
                html += f"""                        <li>{r}</li>
"""
            html += """
                    </ul>
                </div>
"""

        html += """
            </div>
        </div>
"""

    # Scenarios
    scenarios = signal.get("scenarios", {})
    if scenarios:
        html += """
        <div class="section">
            <div class="section-title">ESCENARIOS DE TRADING</div>
"""
        for key, sc in scenarios.items():
            html += f"""
            <div class="scenario">
                <div class="scenario-header">
                    <span class="scenario-name">{sc.get('name', key)}</span>
                    <span class="scenario-prob">{sc.get('probability', 'N/A')}</span>
                </div>

                <div class="card-title">Condiciones de Entrada</div>
                <ul>
"""
            for cond in sc.get("trigger_conditions", []):
                html += f"""                    <li>{cond}</li>
"""
            entry = sc.get("entry", {})
            sl = sc.get("stop_loss", {})

            html += f"""
                </ul>

                <div class="trade-params">
                    <div class="param">
                        <div class="param-label">Entry Zone</div>
                        <div class="param-value">${safe_num(entry.get('zone_min'), 0):,.0f} - ${safe_num(entry.get('zone_max'), 0):,.0f}</div>
                    </div>
                    <div class="param">
                        <div class="param-label">Entry Ideal</div>
                        <div class="param-value">${safe_num(entry.get('ideal_entry'), 0):,.0f}</div>
                    </div>
                    <div class="param">
                        <div class="param-label">Stop Loss</div>
                        <div class="param-value" style="color: #dc3545;">${safe_num(sl.get('price'), 0):,.0f}</div>
                    </div>
                    <div class="param">
                        <div class="param-label">SL Distance</div>
                        <div class="param-value">{safe_num(sl.get('distance_pts'), 0)} pts</div>
                    </div>
                </div>

                <div class="card-title" style="margin-top: 15px;">Take Profits</div>
                <table>
                    <tr><th>TP</th><th>Precio</th><th>Distancia</th><th>R:R</th><th>Razon</th></tr>
"""
            for tp in sc.get("take_profits", []):
                html += f"""
                    <tr>
                        <td>TP{tp.get('level', '')}</td>
                        <td class="bullish">${safe_num(tp.get('price'), 0):,.0f}</td>
                        <td>+{safe_num(tp.get('distance_pts'), 0)} pts</td>
                        <td>{tp.get('rr', 'N/A')}</td>
                        <td style="color: #888;">{tp.get('reason', '')}</td>
                    </tr>
"""
            html += f"""
                </table>

                <div style="margin-top: 15px; padding: 10px; background: #0a0a1a; border-radius: 5px;">
                    <strong style="color: #4ecdc4;">Gestion:</strong> {sc.get('position_management', 'N/A')}
                </div>
            </div>
"""
        html += """
        </div>
"""

    # Alerts
    alerts = signal.get("alerts", [])
    if alerts:
        html += """
        <div class="section">
            <div class="section-title">ALERTAS A MONITOREAR</div>
"""
        for alert in alerts:
            priority = alert.get("priority", "MEDIA")
            html += f"""
            <div class="alert {priority}">
                <div class="alert-condition">{alert.get('condition', '')}</div>
                <div class="alert-values">Actual: {format_number(alert.get('current_value'))} → Target: {format_number(alert.get('target_value'))}</div>
                <div class="alert-interp">{alert.get('interpretation', '')}</div>
            </div>
"""
        html += """
        </div>
"""

    # Metadata & Footer
    meta = signal.get("metadata", {})
    html += f"""
        <div class="footer">
            <p><strong>SACTI Trading AI</strong> - Sistema Multi-Agente de Trading</p>
            <p>Analista: {meta.get('analyst', 'N/A')} | Modelo: {meta.get('model', 'N/A')}</p>
            <p>Valido hasta: {meta.get('valid_until', 'N/A')} | Status: {meta.get('status', 'N/A')}</p>
            <p style="margin-top: 15px; font-size: 0.85em;">Este reporte es solo para fines informativos. No es consejo financiero.</p>
        </div>
    </div>
</body>
</html>
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_path


def export_to_csv(signals: List[Dict], output_path: Path):
    """Exporta resumen a CSV."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    rows = []
    for s in signals:
        decision = s.get("decision", {})
        market = s.get("market_data", {})
        tech = s.get("technical_analyst", {})
        macro = s.get("macro_analyst", {})

        rows.append({
            "signal_id": s.get("signal_id", ""),
            "timestamp": s.get("timestamp", ""),
            "instrument": s.get("instrument", ""),
            "action": decision.get("action", ""),
            "confidence": decision.get("confidence", 0),
            "price": market.get("price", 0),
            "bias": tech.get("overall_bias", ""),
            "environment": macro.get("environment", ""),
            "vix": macro.get("correlations", {}).get("VIX", {}).get("value", ""),
            "summary": decision.get("summary", ""),
        })

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV exportado: {output_path}")


def generate_all_individual_htmls():
    """Genera HTML individual para cada senal, organizado por fecha."""
    signals = load_all_signals()
    generated = []
    dates_generated = set()

    for s in signals:
        path = export_single_html(s)
        generated.append(path)
        signal_date = get_signal_date(s)
        dates_generated.add(signal_date)
        print(f"  [{signal_date}] {path.name}")

    return generated, dates_generated


def group_signals_by_run(signals: List[Dict], threshold_minutes: int = 10) -> List[List[Dict]]:
    """
    Agrupa senales por corrida basado en proximidad de timestamps.
    Senales dentro de threshold_minutes se consideran de la misma corrida.
    """
    if not signals:
        return []

    # Ordenar por timestamp descendente (mas reciente primero)
    sorted_signals = sorted(signals, key=lambda s: s.get('timestamp', ''), reverse=True)

    runs = []
    current_run = [sorted_signals[0]]
    last_time = None

    def parse_naive_time(ts_str):
        """Parsea un timestamp y retorna datetime naive (sin timezone)."""
        try:
            dt = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
            # Convertir a naive quitando timezone info
            if dt.tzinfo is not None:
                dt = dt.replace(tzinfo=None)
            return dt
        except:
            return datetime.now()

    last_time = parse_naive_time(sorted_signals[0].get('timestamp', ''))

    for s in sorted_signals[1:]:
        curr_time = parse_naive_time(s.get('timestamp', ''))

        # Si la diferencia es mayor al threshold, nueva corrida
        diff_minutes = abs((last_time - curr_time).total_seconds() / 60)

        if diff_minutes > threshold_minutes:
            runs.append(current_run)
            current_run = [s]
        else:
            current_run.append(s)

        last_time = curr_time

    if current_run:
        runs.append(current_run)

    return runs


def generate_daily_index(date_str: str, signals: List[Dict]):
    """Genera un index.html para un dia especifico con senales agrupadas por corrida."""
    date_dir = get_report_dir_for_date(date_str)

    # Filtrar senales de este dia
    day_signals = [s for s in signals if get_signal_date(s) == date_str]

    if not day_signals:
        return None

    # Agrupar por corrida
    runs = group_signals_by_run(day_signals)
    total_runs = len(runs)

    # Obtener fechas unicas de todas las senales (para selector de fechas)
    all_dates = sorted(set(get_signal_date(s) for s in signals if get_signal_date(s)), reverse=True)

    # Obtener activos unicos del dia actual
    all_instruments = sorted(set(s.get('instrument', 'N/A') for s in day_signals))

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SACTI Trading AI - {date_str}</title>
    <style>
        * {{ box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', sans-serif; background: #0a0a1a; color: #e0e0e0; padding: 20px; }}
        .container {{ max-width: 1000px; margin: 0 auto; }}
        h1 {{ color: #00d4ff; border-bottom: 2px solid #00d4ff; padding-bottom: 15px; }}
        .date {{ font-size: 1.5em; color: #888; margin-bottom: 30px; }}

        /* Summary */
        .summary {{ margin-top: 30px; padding: 20px; background: #12122a; border-radius: 10px; }}
        .summary h3 {{ color: #4ecdc4; margin-bottom: 15px; }}
        .stat {{ display: inline-block; margin-right: 30px; }}
        .stat-value {{ font-size: 1.5em; font-weight: bold; color: #00d4ff; }}
        .stat-label {{ font-size: 0.85em; color: #888; }}

        /* Filters */
        .filters {{
            margin-top: 25px;
            padding: 20px;
            background: #12122a;
            border-radius: 10px;
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
            align-items: center;
        }}
        .filter-group {{
            display: flex;
            flex-direction: column;
            gap: 5px;
        }}
        .filter-group label {{
            font-size: 0.8em;
            color: #888;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .filter-group select {{
            background: #1a1a3a;
            border: 1px solid #2d2d5a;
            color: #e0e0e0;
            padding: 8px 12px;
            border-radius: 6px;
            font-size: 0.9em;
            min-width: 150px;
            cursor: pointer;
        }}
        .filter-group select:hover {{
            border-color: #00d4ff;
        }}
        .filter-group select:focus {{
            outline: none;
            border-color: #00d4ff;
            box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2);
        }}
        .filter-checkboxes {{
            display: flex;
            gap: 15px;
            align-items: center;
        }}
        .filter-check {{
            display: flex;
            align-items: center;
            gap: 6px;
            cursor: pointer;
            padding: 6px 12px;
            border-radius: 6px;
            transition: background 0.2s;
        }}
        .filter-check:hover {{
            background: rgba(255,255,255,0.05);
        }}
        .filter-check input {{
            width: 16px;
            height: 16px;
            cursor: pointer;
            accent-color: #00d4ff;
        }}
        .filter-check span {{
            font-size: 0.85em;
        }}
        .filter-check.long-check span {{ color: #22c55e; }}
        .filter-check.short-check span {{ color: #ef4444; }}
        .filter-check.wait-check span {{ color: #f59e0b; }}
        .filter-stats {{
            margin-left: auto;
            font-size: 0.85em;
            color: #64748b;
        }}
        .filter-stats strong {{
            color: #00d4ff;
        }}

        /* Run separator */
        .run-separator {{
            margin: 40px 0 20px 0;
            padding: 15px 20px;
            background: linear-gradient(135deg, #1a1a3a 0%, #12122a 100%);
            border-left: 4px solid #00d4ff;
            border-radius: 0 10px 10px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .run-separator.latest {{
            border-left-color: #22c55e;
            background: linear-gradient(135deg, #1a2a1a 0%, #12122a 100%);
        }}
        .run-separator.old {{
            border-left-color: #64748b;
            opacity: 0.8;
        }}
        .run-title {{
            font-size: 1.1em;
            font-weight: 600;
            color: #00d4ff;
        }}
        .run-separator.latest .run-title {{
            color: #22c55e;
        }}
        .run-separator.old .run-title {{
            color: #64748b;
        }}
        .run-meta {{
            font-size: 0.85em;
            color: #888;
        }}
        .run-badge {{
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 0.75em;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .badge-latest {{
            background: rgba(34, 197, 94, 0.2);
            color: #22c55e;
        }}
        .badge-history {{
            background: rgba(100, 116, 139, 0.2);
            color: #94a3b8;
        }}

        /* Run stats mini */
        .run-stats {{
            display: flex;
            gap: 15px;
            font-size: 0.85em;
        }}
        .run-stat {{
            display: flex;
            align-items: center;
            gap: 5px;
        }}
        .run-stat-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
        }}
        .dot-long {{ background: #22c55e; }}
        .dot-short {{ background: #ef4444; }}
        .dot-wait {{ background: #f59e0b; }}

        /* Signal cards */
        .signal-card {{
            background: #12122a;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            text-decoration: none;
            color: inherit;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .signal-card:hover {{
            transform: translateX(10px);
            box-shadow: 0 5px 20px rgba(0,212,255,0.2);
        }}
        .signal-card.old {{
            opacity: 0.7;
            background: #0f0f1f;
        }}
        .signal-card.old:hover {{
            opacity: 1;
        }}
        .signal-info {{ flex: 1; }}
        .signal-instrument {{ font-size: 1.3em; font-weight: bold; color: #00d4ff; }}
        .signal-name {{ font-size: 0.85em; color: #64748b; }}
        .signal-time {{ color: #888; font-size: 0.85em; margin-top: 3px; }}
        .signal-bias {{ color: #888; margin-top: 5px; font-size: 0.9em; }}
        .signal-action {{
            padding: 8px 20px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 1em;
        }}
        .LONG {{ background: #22c55e; color: white; }}
        .SHORT {{ background: #ef4444; color: white; }}
        .NO_TRADE {{ background: #f59e0b; color: black; }}
        .confidence {{ font-size: 0.85em; color: #888; margin-top: 5px; text-align: center; }}

        /* Trading levels */
        .signal-levels {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 8px;
            font-size: 0.75em;
        }}
        .level {{
            padding: 3px 8px;
            border-radius: 4px;
            font-weight: 500;
        }}
        .level-entry {{ background: rgba(0, 212, 255, 0.2); color: #00d4ff; }}
        .level-sl {{ background: rgba(239, 68, 68, 0.2); color: #ef4444; }}
        .level-tp {{ background: rgba(34, 197, 94, 0.2); color: #22c55e; }}

        /* Charts link */
        .charts-link {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-top: 20px;
            padding: 12px 24px;
            background: linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%);
            color: white;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
            transition: transform 0.2s;
        }}
        .charts-link:hover {{
            transform: translateY(-2px);
        }}

        /* History section */
        .history-header {{
            margin-top: 50px;
            padding-top: 30px;
            border-top: 2px solid #1e293b;
        }}
        .history-title {{
            color: #64748b;
            font-size: 1em;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>SACTI Trading AI</h1>
        <div class="date">{date_str}</div>

        <div class="summary">
            <h3>Resumen del Dia</h3>
            <div class="stat">
                <div class="stat-value">{len(day_signals)}</div>
                <div class="stat-label">Senales</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len([s for s in day_signals if s.get('decision', {}).get('action') == 'LONG'])}</div>
                <div class="stat-label">Long</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len([s for s in day_signals if s.get('decision', {}).get('action') == 'SHORT'])}</div>
                <div class="stat-label">Short</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len([s for s in day_signals if s.get('decision', {}).get('action') == 'NO_TRADE'])}</div>
                <div class="stat-label">No Trade</div>
            </div>
            <div class="stat">
                <div class="stat-value">{total_runs}</div>
                <div class="stat-label">Corridas</div>
            </div>
        </div>

        <div class="filters">
            <div class="filter-group">
                <label>Fecha</label>
                <select id="filterDate" onchange="changeDate(this.value)">
                    {"".join(f'<option value="{d}" {"selected" if d == date_str else ""}>{d}</option>' for d in all_dates)}
                </select>
            </div>
            <div class="filter-group">
                <label>Activo</label>
                <select id="filterAsset" onchange="applyFilters()">
                    <option value="all">Todos los activos</option>
                    {"".join(f'<option value="{inst}">{inst}</option>' for inst in all_instruments)}
                </select>
            </div>
            <div class="filter-group">
                <label>Mostrar</label>
                <div class="filter-checkboxes">
                    <label class="filter-check long-check">
                        <input type="checkbox" id="showLong" checked onchange="applyFilters()">
                        <span>Long</span>
                    </label>
                    <label class="filter-check short-check">
                        <input type="checkbox" id="showShort" checked onchange="applyFilters()">
                        <span>Short</span>
                    </label>
                    <label class="filter-check wait-check">
                        <input type="checkbox" id="showNoTrade" checked onchange="applyFilters()">
                        <span>No Trade</span>
                    </label>
                </div>
            </div>
            <div class="filter-stats">
                Mostrando: <strong id="visibleCount">{len(day_signals)}</strong> de {len(day_signals)}
            </div>
        </div>

        <a href="../../charts/index.html" class="charts-link">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
            </svg>
            Ver Graficos
        </a>
"""

    # Generar HTML para cada corrida
    for run_idx, run in enumerate(runs):
        is_latest = (run_idx == 0)
        is_old = (run_idx > 0)

        # Obtener timestamp de la corrida (del primer/mas reciente signal)
        try:
            run_time = datetime.fromisoformat(run[0].get('timestamp', '').replace('Z', '+00:00'))
            run_time_str = run_time.strftime("%H:%M")
        except:
            run_time_str = "N/A"

        # Contar acciones en esta corrida
        run_longs = len([s for s in run if s.get('decision', {}).get('action') == 'LONG'])
        run_shorts = len([s for s in run if s.get('decision', {}).get('action') == 'SHORT'])
        run_waits = len([s for s in run if s.get('decision', {}).get('action') == 'NO_TRADE'])

        # Separador de seccion
        if is_latest:
            separator_class = "latest"
            badge_class = "badge-latest"
            badge_text = "Ultima corrida"
        else:
            separator_class = "old"
            badge_class = "badge-history"
            badge_text = f"Corrida #{total_runs - run_idx}"

        if is_old and run_idx == 1:
            html += """
        <div class="history-header">
            <div class="history-title">Historial de Corridas</div>
        </div>
"""

        html += f"""
        <div class="run-separator {separator_class}">
            <div>
                <span class="run-title">{run_time_str}</span>
                <span class="run-meta"> - {len(run)} senales</span>
            </div>
            <div style="display: flex; align-items: center; gap: 15px;">
                <div class="run-stats">
                    <div class="run-stat"><div class="run-stat-dot dot-long"></div>{run_longs}</div>
                    <div class="run-stat"><div class="run-stat-dot dot-short"></div>{run_shorts}</div>
                    <div class="run-stat"><div class="run-stat-dot dot-wait"></div>{run_waits}</div>
                </div>
                <span class="run-badge {badge_class}">{badge_text}</span>
            </div>
        </div>
"""

        # Signals de esta corrida
        card_class = "old" if is_old else ""
        for s in run:
            decision = s.get("decision", {})
            action = decision.get("action", "UNKNOWN")
            instrument = s.get("instrument", "XX").replace("=", "").replace("-", "")
            filename = f"{instrument}_{action}.html"
            tech = s.get("technical_analyst", {})
            instrument_name = s.get("instrument_name", "")

            # Extraer niveles del escenario apropiado
            scenarios = s.get("scenarios", {})
            levels_html = ""

            # Seleccionar escenario segun accion
            scenario = None
            if action == "LONG":
                # Buscar escenario de long
                for sc_key, sc_val in scenarios.items():
                    if sc_val and "long" in sc_val.get("name", "").lower():
                        scenario = sc_val
                        break
                if not scenario:
                    scenario = scenarios.get("scenario_a", {})
            elif action == "SHORT":
                # Buscar escenario de short
                for sc_key, sc_val in scenarios.items():
                    if sc_val and "short" in sc_val.get("name", "").lower():
                        scenario = sc_val
                        break
                if not scenario:
                    scenario = scenarios.get("scenario_b", {})
            else:
                # NO_TRADE - mostrar escenario con mayor probabilidad
                best_prob = 0
                for sc_key, sc_val in scenarios.items():
                    if sc_val:
                        prob_str = sc_val.get("probability", "0%").replace("%", "")
                        try:
                            prob = float(prob_str)
                            if prob > best_prob:
                                best_prob = prob
                                scenario = sc_val
                        except:
                            pass

            if scenario:
                entry = scenario.get("entry", {})
                sl = scenario.get("stop_loss", {})
                tps = scenario.get("take_profits", [])

                entry_price = entry.get("ideal_entry") or entry.get("zone_min")
                sl_price = sl.get("price")

                # Funcion para formatear precio segun magnitud
                def fmt_price(p):
                    if p is None:
                        return ""
                    if p < 10:
                        return f"{p:,.4f}"  # Forex pairs
                    elif p < 100:
                        return f"{p:,.2f}"  # Stocks < $100
                    elif p < 1000:
                        return f"{p:,.1f}"  # Stocks $100-$1000
                    else:
                        return f"{p:,.0f}"  # Indices, commodities

                if entry_price or sl_price or tps:
                    levels_html = '<div class="signal-levels">'
                    if entry_price:
                        levels_html += f'<span class="level level-entry">E: {fmt_price(entry_price)}</span>'
                    if sl_price:
                        levels_html += f'<span class="level level-sl">SL: {fmt_price(sl_price)}</span>'
                    for tp in tps[:3]:  # Maximo 3 TPs
                        tp_price = tp.get("price")
                        tp_level = tp.get("level", "")
                        if tp_price:
                            levels_html += f'<span class="level level-tp">TP{tp_level}: {fmt_price(tp_price)}</span>'
                    levels_html += '</div>'

            html += f"""
        <a href="{filename}" class="signal-card {card_class}" data-action="{action}" data-instrument="{s.get('instrument', 'N/A')}">
            <div class="signal-info">
                <div class="signal-instrument">{s.get('instrument', 'N/A')}</div>
                <div class="signal-name">{instrument_name}</div>
                <div class="signal-bias">Bias: {tech.get('overall_bias', 'N/A')}</div>
                {levels_html}
            </div>
            <div>
                <div class="signal-action {action}">{action}</div>
                <div class="confidence">{decision.get('confidence', 0):.0%}</div>
            </div>
        </a>
"""

    html += """
    </div>

    <script>
        function changeDate(date) {
            // Navegar al index del dia seleccionado
            window.location.href = '../' + date + '/index.html';
        }

        function applyFilters() {
            const assetFilter = document.getElementById('filterAsset').value;
            const showLong = document.getElementById('showLong').checked;
            const showShort = document.getElementById('showShort').checked;
            const showNoTrade = document.getElementById('showNoTrade').checked;

            const cards = document.querySelectorAll('.signal-card');
            const separators = document.querySelectorAll('.run-separator');
            let visibleCount = 0;

            cards.forEach(card => {
                const action = card.dataset.action;
                const instrument = card.dataset.instrument;

                let showByAction = false;
                if (action === 'LONG' && showLong) showByAction = true;
                if (action === 'SHORT' && showShort) showByAction = true;
                if (action === 'NO_TRADE' && showNoTrade) showByAction = true;

                let showByAsset = (assetFilter === 'all' || instrument === assetFilter);

                if (showByAction && showByAsset) {
                    card.style.display = '';
                    visibleCount++;
                } else {
                    card.style.display = 'none';
                }
            });

            // Actualizar contador
            document.getElementById('visibleCount').textContent = visibleCount;

            // Ocultar separadores de corrida si no tienen cards visibles
            separators.forEach(sep => {
                let nextEl = sep.nextElementSibling;
                let hasVisibleCards = false;

                while (nextEl && !nextEl.classList.contains('run-separator') && !nextEl.classList.contains('history-header')) {
                    if (nextEl.classList.contains('signal-card') && nextEl.style.display !== 'none') {
                        hasVisibleCards = true;
                        break;
                    }
                    nextEl = nextEl.nextElementSibling;
                }

                sep.style.display = hasVisibleCards ? '' : 'none';
            });

            // Ocultar header de historial si no hay corridas visibles despues
            const historyHeader = document.querySelector('.history-header');
            if (historyHeader) {
                let nextEl = historyHeader.nextElementSibling;
                let hasVisibleSeparator = false;

                while (nextEl) {
                    if (nextEl.classList.contains('run-separator') && nextEl.style.display !== 'none') {
                        hasVisibleSeparator = true;
                        break;
                    }
                    nextEl = nextEl.nextElementSibling;
                }

                historyHeader.style.display = hasVisibleSeparator ? '' : 'none';
            }
        }
    </script>
</body>
</html>
"""

    index_path = date_dir / "index.html"
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)

    return index_path


def main():
    parser = argparse.ArgumentParser(description="Generador de reportes SACTI Trading AI")
    parser.add_argument("--format", choices=["text", "csv", "html", "html-single"], default="text",
                        help="Formato: text, csv, html (consolidado), html-single (individual por senal)")
    parser.add_argument("--detail", action="store_true", help="Mostrar detalle completo en texto")
    parser.add_argument("--signal-id", type=str, help="ID de senal especifica")
    parser.add_argument("--output", type=str, help="Archivo de salida")
    parser.add_argument("--generate-all", action="store_true", help="Genera HTML individual para todas las senales")

    args = parser.parse_args()

    signals = load_all_signals()

    if not signals:
        print(f"No hay senales en {SIGNALS_DIR}")
        return

    # Generar todos los HTMLs individuales
    if args.generate_all:
        print("Generando HTMLs individuales por fecha...\n")
        generated, dates = generate_all_individual_htmls()

        # Generar index para cada fecha
        print("\nGenerando indices por fecha...")
        for date_str in sorted(dates):
            index_path = generate_daily_index(date_str, signals)
            if index_path:
                print(f"  [{date_str}] index.html")

        print(f"\nEstructura generada en: {REPORTS_DIR}")
        print(f"  Total: {len(generated)} senales en {len(dates)} dias")
        return

    # Senal especifica
    if args.signal_id:
        for s in signals:
            if s.get("signal_id") == args.signal_id:
                if args.format == "html-single" or args.format == "html":
                    path = export_single_html(s)
                    print(f"HTML generado: {path}")
                else:
                    format_signal_detail(s)
                return
        print(f"Senal '{args.signal_id}' no encontrada")
        return

    # Exportar
    if args.format == "csv":
        output = Path(args.output) if args.output else REPORTS_DIR / f"signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        export_to_csv(signals, output)
    elif args.format == "html":
        output = Path(args.output) if args.output else REPORTS_DIR / f"signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        export_to_html(signals, output)
    elif args.format == "html-single":
        print("Generando HTMLs individuales por fecha...\n")
        generated, dates = generate_all_individual_htmls()

        print("\nGenerando indices por fecha...")
        for date_str in sorted(dates):
            index_path = generate_daily_index(date_str, signals)
            if index_path:
                print(f"  [{date_str}] index.html")

        print(f"\nEstructura generada en: {REPORTS_DIR}")
    elif args.detail:
        for s in signals:
            format_signal_detail(s)
    else:
        format_signal_list(signals)


if __name__ == "__main__":
    main()
