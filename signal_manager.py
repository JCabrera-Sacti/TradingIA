"""
SACTI Trading AI — Signal Manager

Modulo para guardar senales y generar reportes automaticamente.
Este es el modulo oficial para gestionar senales del sistema.

Uso:
    from signal_manager import save_signal, get_next_signal_id

    # Guardar una senal (automaticamente genera HTML)
    signal_data = {...}
    save_signal(signal_data)
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List

# Directorios
PROJECT_DIR = Path(__file__).parent
SIGNALS_DIR = PROJECT_DIR / "signals"
REPORTS_DIR = PROJECT_DIR / "results" / "reports"

# Asegurar que existan los directorios
SIGNALS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def get_today_date() -> str:
    """Retorna la fecha de hoy en formato YYYY-MM-DD."""
    return datetime.now().strftime("%Y-%m-%d")


def get_next_signal_id(date_str: Optional[str] = None) -> str:
    """
    Genera el siguiente ID de senal para una fecha.
    Formato: YYYY-MM-DD_NNN (ej: 2026-02-06_003)
    """
    if date_str is None:
        date_str = get_today_date()

    # Buscar senales existentes de esa fecha
    existing = list(SIGNALS_DIR.glob(f"{date_str}_*.json"))

    if not existing:
        return f"{date_str}_001"

    # Encontrar el numero mas alto
    max_num = 0
    for f in existing:
        try:
            # Extraer numero del nombre: 2026-02-06_001_NQ_LONG.json -> 001
            parts = f.stem.split("_")
            if len(parts) >= 2:
                num = int(parts[1])
                max_num = max(max_num, num)
        except (ValueError, IndexError):
            continue

    return f"{date_str}_{max_num + 1:03d}"


def get_signal_filename(signal: Dict) -> str:
    """Genera el nombre de archivo para una senal."""
    signal_id = signal.get("signal_id", get_next_signal_id())
    instrument = signal.get("instrument", "XX").replace("=", "").replace("-", "").replace("/", "")
    action = signal.get("decision", {}).get("action", "UNKNOWN")

    return f"{signal_id}_{instrument}_{action}.json"


def save_signal(signal: Dict[str, Any], auto_generate_html: bool = True) -> Dict[str, Path]:
    """
    Guarda una senal y genera automaticamente los reportes HTML.

    Args:
        signal: Diccionario con los datos de la senal
        auto_generate_html: Si True, genera HTML automaticamente

    Returns:
        Dict con las rutas de los archivos generados:
        {
            "json": Path al archivo JSON,
            "html": Path al archivo HTML individual,
            "index": Path al index.html del dia
        }
    """
    # Asegurar que tenga signal_id
    if "signal_id" not in signal:
        signal["signal_id"] = get_next_signal_id()

    # Asegurar que tenga timestamp
    if "timestamp" not in signal:
        signal["timestamp"] = datetime.now().isoformat()

    # Guardar JSON
    filename = get_signal_filename(signal)
    json_path = SIGNALS_DIR / filename

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(signal, f, indent=2, ensure_ascii=False)

    print(f"[OK] Senal guardada: {json_path.name}")

    result = {"json": json_path}

    # Generar HTML automaticamente
    if auto_generate_html:
        html_paths = generate_signal_html(signal)
        result.update(html_paths)

    return result


def generate_signal_html(signal: Dict) -> Dict[str, Path]:
    """
    Genera el HTML individual y actualiza el index del dia.

    Returns:
        Dict con rutas: {"html": Path, "index": Path}
    """
    # Importar funciones del report.py
    from report import export_single_html, generate_daily_index, load_all_signals, get_signal_date

    # Generar HTML individual
    html_path = export_single_html(signal)
    print(f"[OK] HTML generado: {html_path.name}")

    # Regenerar index del dia
    signal_date = get_signal_date(signal)
    all_signals = load_all_signals()
    index_path = generate_daily_index(signal_date, all_signals)

    if index_path:
        print(f"[OK] Index actualizado: {signal_date}/index.html")

    return {
        "html": html_path,
        "index": index_path
    }


def load_signal(signal_id: str) -> Optional[Dict]:
    """Carga una senal por su ID."""
    for f in SIGNALS_DIR.glob(f"{signal_id}*.json"):
        with open(f, "r", encoding="utf-8") as file:
            return json.load(file)
    return None


def list_signals(date_str: Optional[str] = None) -> List[Dict]:
    """
    Lista todas las senales, opcionalmente filtradas por fecha.

    Args:
        date_str: Fecha en formato YYYY-MM-DD (opcional)

    Returns:
        Lista de senales (solo metadata resumida)
    """
    signals = []

    pattern = f"{date_str}_*.json" if date_str else "*.json"

    for f in sorted(SIGNALS_DIR.glob(pattern)):
        try:
            with open(f, "r", encoding="utf-8") as file:
                data = json.load(file)
                signals.append({
                    "signal_id": data.get("signal_id"),
                    "timestamp": data.get("timestamp"),
                    "instrument": data.get("instrument"),
                    "action": data.get("decision", {}).get("action"),
                    "confidence": data.get("decision", {}).get("confidence"),
                    "bias": data.get("technical_analyst", {}).get("overall_bias"),
                    "filename": f.name
                })
        except Exception:
            continue

    return signals


def update_signal_status(signal_id: str, status: str, notes: Optional[str] = None) -> bool:
    """
    Actualiza el status de una senal (active, closed, expired, etc.)

    Args:
        signal_id: ID de la senal
        status: Nuevo status
        notes: Notas opcionales

    Returns:
        True si se actualizo correctamente
    """
    for f in SIGNALS_DIR.glob(f"{signal_id}*.json"):
        with open(f, "r", encoding="utf-8") as file:
            signal = json.load(file)

        signal["metadata"]["status"] = status
        signal["metadata"]["last_updated"] = datetime.now().isoformat()

        if notes:
            if "notes" not in signal["metadata"]:
                signal["metadata"]["notes"] = []
            signal["metadata"]["notes"].append({
                "timestamp": datetime.now().isoformat(),
                "note": notes
            })

        with open(f, "w", encoding="utf-8") as file:
            json.dump(signal, file, indent=2, ensure_ascii=False)

        # Regenerar HTML
        generate_signal_html(signal)

        return True

    return False


def create_signal_template(
    instrument: str,
    action: str,
    confidence: float,
    summary: str,
    price: float,
    session: str = "regular"
) -> Dict[str, Any]:
    """
    Crea una plantilla basica de senal que puede ser completada.

    Args:
        instrument: Ticker del instrumento (ej: "GC=F", "NQ=F")
        action: "LONG", "SHORT", o "NO_TRADE"
        confidence: Confianza de 0 a 1
        summary: Resumen de la decision
        price: Precio actual
        session: Sesion de trading

    Returns:
        Diccionario con la estructura basica de una senal
    """
    signal_id = get_next_signal_id()
    timestamp = datetime.now().isoformat()

    return {
        "signal_id": signal_id,
        "timestamp": timestamp,
        "instrument": instrument,
        "instrument_name": "",
        "session": session,

        "decision": {
            "action": action,
            "direction": "BUY" if action == "LONG" else "SELL" if action == "SHORT" else None,
            "confidence": confidence,
            "summary": summary
        },

        "market_data": {
            "price": price,
            "price_change_pct": 0,
            "volume_ratio": 1.0
        },

        "macro_analyst": {
            "environment": "",
            "environment_description": "",
            "correlations": {},
            "macro_bias": "",
            "macro_reasoning": ""
        },

        "technical_analyst": {
            "overall_bias": "",
            "structure": "",
            "structure_description": "",
            "timeframes": {},
            "key_levels": {
                "resistances": [],
                "supports": []
            },
            "divergences": {
                "detected": False,
                "type": None,
                "description": ""
            },
            "technical_summary": ""
        },

        "risk_manager": {
            "current_risk_assessment": "",
            "risk_factors": [],
            "position_sizing": {
                "max_risk_per_trade_pct": 1.0,
                "max_daily_loss_pct": 3.0,
                "max_trades_per_day": 5,
                "recommended_position_size": ""
            },
            "atr_analysis": {},
            "suggested_parameters": {}
        },

        "trade_reasoning": {
            "why_long": {} if action == "LONG" else None,
            "why_not_long": {} if action != "LONG" else None,
            "why_not_short": {} if action != "SHORT" else None
        },

        "scenarios": {},

        "alerts": [],

        "metadata": {
            "analyst": "Claude Code (SACTI Trading AI)",
            "model": "claude-opus-4-5-20251101",
            "analysis_type": "multi-agent",
            "agents_used": ["technical_analyst", "macro_analyst", "risk_manager", "trader"],
            "valid_until": "",
            "next_review": "",
            "status": "active",
            "version": "2.0"
        }
    }


# ============================================================
# CLI para pruebas rapidas
# ============================================================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="SACTI Signal Manager")
    parser.add_argument("--list", action="store_true", help="Listar senales")
    parser.add_argument("--date", type=str, help="Filtrar por fecha (YYYY-MM-DD)")
    parser.add_argument("--regenerate", action="store_true", help="Regenerar todos los HTMLs")

    args = parser.parse_args()

    if args.list:
        signals = list_signals(args.date)
        print(f"\nSenales encontradas: {len(signals)}\n")
        for s in signals:
            print(f"  [{s['signal_id']}] {s['instrument']} - {s['action']} ({s['confidence']:.0%})")

    elif args.regenerate:
        from report import load_all_signals, generate_daily_index, get_signal_date

        print("Regenerando todos los HTMLs...\n")
        all_signals = load_all_signals()
        dates = set()

        for s in all_signals:
            paths = generate_signal_html(s)
            dates.add(get_signal_date(s))

        print(f"\n[OK] {len(all_signals)} senales procesadas en {len(dates)} dias")

    else:
        parser.print_help()
