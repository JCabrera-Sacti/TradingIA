"""
SACTI Trading AI — Proveedor de datos de Yahoo Finance.

Proveedor principal para backtesting. Usa yfinance para obtener datos
históricos del NQ (futuros, índice y ETF).
"""

import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from pathlib import Path
import json
import hashlib

import pandas as pd
import yfinance as yf

from .base_provider import BaseDataProvider

logger = logging.getLogger(__name__)

# Mapeo de timeframes internos a yfinance
TIMEFRAME_MAP = {
    "1m": "1m",
    "2m": "2m",
    "5m": "5m",
    "15m": "15m",
    "30m": "30m",
    "1H": "1h",
    "4H": "4h",   # yfinance no soporta 4h directo, se resamplea
    "1D": "1d",
    "1W": "1wk",
}

# Límites de yfinance por timeframe
YFINANCE_LIMITS = {
    "1m": 7,       # Máximo 7 días de datos 1m
    "2m": 60,
    "5m": 60,
    "15m": 60,
    "30m": 60,
    "1h": 730,
    "1d": 10000,
    "1wk": 10000,
}


class YFinanceProvider(BaseDataProvider):
    """Proveedor de datos usando Yahoo Finance."""

    def __init__(self, cache_dir: str = "./data/cache"):
        """
        Inicializa el proveedor.

        Args:
            cache_dir: Directorio para cache de datos
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info("YFinanceProvider inicializado con cache en %s", cache_dir)

    def _get_cache_key(self, ticker: str, timeframe: str, start: str, end: str) -> str:
        """Genera una clave única para el cache."""
        raw = f"{ticker}_{timeframe}_{start}_{end}"
        return hashlib.md5(raw.encode()).hexdigest()

    def _load_from_cache(self, cache_key: str) -> Optional[pd.DataFrame]:
        """Carga datos del cache si existen y son recientes (< 1 hora)."""
        cache_file = self.cache_dir / f"{cache_key}.parquet"
        if cache_file.exists():
            age = datetime.now().timestamp() - cache_file.stat().st_mtime
            if age < 3600:  # Cache válido por 1 hora
                try:
                    return pd.read_parquet(cache_file)
                except Exception:
                    pass
        return None

    def _save_to_cache(self, cache_key: str, df: pd.DataFrame) -> None:
        """Guarda datos en cache."""
        try:
            cache_file = self.cache_dir / f"{cache_key}.parquet"
            df.to_parquet(cache_file)
        except Exception as e:
            logger.warning("Error guardando cache: %s", e)

    def get_price_data(
        self,
        ticker: str,
        timeframe: str = "5m",
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        periods: Optional[int] = None,
        period_str: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Obtiene datos OHLCV del NQ desde Yahoo Finance.

        Args:
            ticker: Símbolo ('NQ=F', '^NDX', 'QQQ')
            timeframe: Período ('1m', '5m', '15m', '1H', '1D', etc.)
            start: Fecha inicio
            end: Fecha fin
            periods: Número de barras (alternativa)
            period_str: Período string de yfinance ('1d', '5d', '1mo', '6mo', '1y', 'max')

        Returns:
            DataFrame con columnas: Open, High, Low, Close, Volume
        """
        yf_interval = TIMEFRAME_MAP.get(timeframe)
        if not yf_interval:
            raise ValueError(f"Timeframe '{timeframe}' no soportado. Opciones: {list(TIMEFRAME_MAP.keys())}")

        # Manejar el caso especial de 4H (resampleo de 1H)
        needs_resample = False
        if timeframe == "4H":
            yf_interval = "1h"
            needs_resample = True

        # Intentar cargar del cache
        cache_start = str(start) if start else "none"
        cache_end = str(end) if end else "none"
        cache_key = self._get_cache_key(ticker, timeframe, cache_start, cache_end)
        cached = self._load_from_cache(cache_key)
        if cached is not None:
            logger.info("Datos cargados del cache para %s/%s", ticker, timeframe)
            return cached

        # Descargar de yFinance
        logger.info("Descargando datos de yFinance: %s, interval=%s", ticker, yf_interval)
        
        try:
            yf_ticker = yf.Ticker(ticker)

            if period_str:
                df = yf_ticker.history(period=period_str, interval=yf_interval)
            elif start and end:
                df = yf_ticker.history(start=start, end=end, interval=yf_interval)
            elif start:
                df = yf_ticker.history(start=start, interval=yf_interval)
            elif periods:
                # Calcular fecha de inicio aproximada basada en períodos
                days_back = self._estimate_days_for_periods(periods, timeframe)
                start_date = datetime.now() - timedelta(days=days_back)
                df = yf_ticker.history(start=start_date, interval=yf_interval)
                if len(df) > periods:
                    df = df.tail(periods)
            else:
                # Default: 6 meses
                df = yf_ticker.history(period="6mo", interval=yf_interval)

        except Exception as e:
            logger.error("Error descargando datos de yFinance: %s", e)
            raise RuntimeError(f"Error obteniendo datos de {ticker}: {e}")

        if df.empty:
            logger.warning("No se obtuvieron datos para %s/%s", ticker, timeframe)
            return pd.DataFrame()

        # Limpiar columnas
        df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
        df.index.name = "DateTime"

        # Resampleo para 4H si es necesario
        if needs_resample:
            df = self._resample_to_4h(df)

        # Guardar en cache
        self._save_to_cache(cache_key, df)
        logger.info("Datos obtenidos: %d barras de %s/%s", len(df), ticker, timeframe)

        return df

    def get_multi_timeframe_data(
        self,
        ticker: str,
        timeframes: List[str],
        period_str: str = "6mo",
    ) -> Dict[str, pd.DataFrame]:
        """
        Obtiene datos en múltiples timeframes simultáneamente.

        Args:
            ticker: Símbolo del instrumento
            timeframes: Lista de timeframes ('5m', '1H', '1D', etc.)
            period_str: Período de datos

        Returns:
            Dict con timeframe como key y DataFrame como valor
        """
        data = {}
        for tf in timeframes:
            try:
                # Ajustar período para timeframes cortos (yfinance limita)
                adjusted_period = period_str
                yf_interval = TIMEFRAME_MAP.get(tf, tf)
                max_days = YFINANCE_LIMITS.get(yf_interval, 60)
                
                if tf in ["1m", "2m"] and period_str not in ["1d", "5d"]:
                    adjusted_period = "5d"  # Máximo para 1m/2m
                elif tf in ["5m", "15m", "30m"] and period_str in ["1y", "2y", "max"]:
                    adjusted_period = "60d"  # Máximo para 5m-30m

                data[tf] = self.get_price_data(
                    ticker=ticker,
                    timeframe=tf,
                    period_str=adjusted_period,
                )
                logger.info("  ✓ %s: %d barras", tf, len(data[tf]))
            except Exception as e:
                logger.warning("  ✗ %s: Error - %s", tf, e)
                data[tf] = pd.DataFrame()
        
        return data

    def get_latest_price(self, ticker: str) -> Dict[str, float]:
        """Obtiene el último precio disponible."""
        try:
            yf_ticker = yf.Ticker(ticker)
            info = yf_ticker.fast_info
            
            return {
                "last": info.get("lastPrice", 0),
                "bid": info.get("bid", 0),
                "ask": info.get("ask", 0),
                "timestamp": datetime.now().isoformat(),
                "market_cap": info.get("marketCap", 0),
            }
        except Exception as e:
            logger.error("Error obteniendo precio actual: %s", e)
            return {"last": 0, "bid": 0, "ask": 0, "timestamp": "", "error": str(e)}

    def get_news(self, ticker: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Obtiene noticias recientes del instrumento."""
        try:
            yf_ticker = yf.Ticker(ticker)
            news = yf_ticker.news
            
            if not news:
                return []

            result = []
            for item in news[:limit]:
                result.append({
                    "title": item.get("title", ""),
                    "publisher": item.get("publisher", ""),
                    "link": item.get("link", ""),
                    "published": datetime.fromtimestamp(
                        item.get("providerPublishTime", 0)
                    ).isoformat() if item.get("providerPublishTime") else "",
                    "type": item.get("type", ""),
                    "thumbnail": item.get("thumbnail", {}).get("resolutions", [{}])[0].get("url", "") if item.get("thumbnail") else "",
                })
            
            return result
        except Exception as e:
            logger.error("Error obteniendo noticias: %s", e)
            return []

    def get_fundamentals(self, ticker: str) -> Dict[str, Any]:
        """Obtiene datos fundamentales (más relevante para ^NDX y QQQ que para futuros)."""
        try:
            yf_ticker = yf.Ticker(ticker)
            info = yf_ticker.info
            
            return {
                "name": info.get("shortName", ticker),
                "sector": info.get("sector", "N/A"),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "forward_pe": info.get("forwardPE", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "52w_high": info.get("fiftyTwoWeekHigh", 0),
                "52w_low": info.get("fiftyTwoWeekLow", 0),
                "50d_average": info.get("fiftyDayAverage", 0),
                "200d_average": info.get("twoHundredDayAverage", 0),
                "volume_avg": info.get("averageVolume", 0),
            }
        except Exception as e:
            logger.error("Error obteniendo fundamentales: %s", e)
            return {}

    def get_related_data(self) -> Dict[str, pd.DataFrame]:
        """
        Obtiene datos de instrumentos correlacionados con el NQ.
        Útil para el Macro Analyst.

        Returns:
            Dict con datos de VIX, DXY, US10Y, etc.
        """
        related_tickers = {
            "VIX": "^VIX",          # Índice de volatilidad
            "DXY": "DX-Y.NYB",     # Dólar index
            "US10Y": "^TNX",        # Treasury 10Y yield
            "SP500": "^GSPC",       # S&P 500
            "AAPL": "AAPL",        # Top NQ component
            "MSFT": "MSFT",        # Top NQ component
            "NVDA": "NVDA",        # Top NQ component
        }

        data = {}
        for name, ticker in related_tickers.items():
            try:
                df = self.get_price_data(ticker, timeframe="1D", period_str="3mo")
                if not df.empty:
                    data[name] = df
            except Exception as e:
                logger.warning("Error obteniendo datos de %s: %s", name, e)

        return data

    @staticmethod
    def _estimate_days_for_periods(periods: int, timeframe: str) -> int:
        """Estima cuántos días naturales necesita para N períodos de un timeframe."""
        bars_per_day = {
            "1m": 390, "5m": 78, "15m": 26, "30m": 13,
            "1H": 7, "4H": 2, "1D": 1,
        }
        bpd = bars_per_day.get(timeframe, 78)
        return int((periods / bpd) * 1.5) + 5  # 1.5x por weekends + buffer

    @staticmethod
    def _resample_to_4h(df: pd.DataFrame) -> pd.DataFrame:
        """Resamplea datos de 1H a 4H."""
        return df.resample("4h").agg({
            "Open": "first",
            "High": "max",
            "Low": "min",
            "Close": "last",
            "Volume": "sum",
        }).dropna()
