"""
SACTI Trading AI — Calculador de indicadores técnicos.

Calcula todos los indicadores necesarios para el análisis del NQ.
Usa stockstats y pandas para los cálculos.
"""

import logging
from typing import Dict, List, Optional, Any

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """Calcula indicadores técnicos sobre datos OHLCV."""

    def __init__(self, config: Optional[Dict] = None):
        """
        Inicializa el calculador con configuración de indicadores.

        Args:
            config: Dict con parámetros de indicadores (usa defaults si no se provee)
        """
        self.config = config or {
            "ema_periods": [9, 21, 50, 200],
            "macd": {"fast": 12, "slow": 26, "signal": 9},
            "rsi": {"period": 14, "overbought": 70, "oversold": 30},
            "atr": {"period": 14},
            "bollinger": {"period": 20, "std_dev": 2},
            "adx": {"period": 14},
            "volume_sma": 20,
        }

    def calculate_all(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calcula todos los indicadores configurados sobre un DataFrame OHLCV.

        Args:
            df: DataFrame con columnas Open, High, Low, Close, Volume

        Returns:
            DataFrame original con columnas adicionales de indicadores
        """
        if df.empty:
            logger.warning("DataFrame vacío, no se pueden calcular indicadores")
            return df

        df = df.copy()

        # EMAs
        for period in self.config["ema_periods"]:
            df[f"EMA_{period}"] = self._ema(df["Close"], period)

        # SMAs
        df["SMA_20"] = df["Close"].rolling(window=20).mean()
        df["SMA_50"] = df["Close"].rolling(window=50).mean()

        # MACD
        macd_config = self.config["macd"]
        df["MACD"], df["MACD_Signal"], df["MACD_Hist"] = self._macd(
            df["Close"],
            fast=macd_config["fast"],
            slow=macd_config["slow"],
            signal=macd_config["signal"],
        )

        # RSI
        df["RSI"] = self._rsi(df["Close"], period=self.config["rsi"]["period"])

        # ATR
        df["ATR"] = self._atr(df, period=self.config["atr"]["period"])

        # Bollinger Bands
        bb_config = self.config["bollinger"]
        df["BB_Upper"], df["BB_Middle"], df["BB_Lower"] = self._bollinger_bands(
            df["Close"], period=bb_config["period"], std_dev=bb_config["std_dev"]
        )
        df["BB_Width"] = (df["BB_Upper"] - df["BB_Lower"]) / df["BB_Middle"]

        # ADX
        df["ADX"] = self._adx(df, period=self.config["adx"]["period"])

        # Volume SMA
        df["Volume_SMA"] = df["Volume"].rolling(window=self.config["volume_sma"]).mean()
        df["Volume_Ratio"] = df["Volume"] / df["Volume_SMA"]

        # VWAP (se reinicia por día)
        df["VWAP"] = self._vwap(df)

        # Señales derivadas
        df = self._add_derived_signals(df)

        logger.info("Indicadores calculados: %d columnas agregadas", len(df.columns) - 5)
        return df

    def get_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Genera un resumen legible del estado actual de los indicadores.
        Útil para alimentar a los agentes AI.

        Args:
            df: DataFrame con indicadores calculados

        Returns:
            Dict con el resumen del estado técnico actual
        """
        if df.empty or len(df) < 2:
            return {"error": "Datos insuficientes para generar resumen"}

        last = df.iloc[-1]
        prev = df.iloc[-2]

        summary = {
            "precio_actual": round(last["Close"], 2),
            "cambio_pct": round((last["Close"] - prev["Close"]) / prev["Close"] * 100, 3),

            # EMAs
            "emas": {},

            # MACD
            "macd": {
                "valor": round(last.get("MACD", 0), 4),
                "signal": round(last.get("MACD_Signal", 0), 4),
                "histograma": round(last.get("MACD_Hist", 0), 4),
                "tendencia_histograma": "creciente" if last.get("MACD_Hist", 0) > prev.get("MACD_Hist", 0) else "decreciente",
            },

            # RSI
            "rsi": {
                "valor": round(last.get("RSI", 50), 2),
                "zona": self._rsi_zone(last.get("RSI", 50)),
            },

            # ATR
            "atr": {
                "valor": round(last.get("ATR", 0), 2),
                "stop_loss_sugerido": round(last.get("ATR", 0) * 1.5, 2),
            },

            # Bollinger
            "bollinger": {
                "upper": round(last.get("BB_Upper", 0), 2),
                "middle": round(last.get("BB_Middle", 0), 2),
                "lower": round(last.get("BB_Lower", 0), 2),
                "ancho": round(last.get("BB_Width", 0), 4),
                "posicion_precio": self._bb_position(last),
            },

            # ADX
            "adx": {
                "valor": round(last.get("ADX", 0), 2),
                "fuerza_tendencia": self._adx_strength(last.get("ADX", 0)),
            },

            # Volumen
            "volumen": {
                "actual": int(last.get("Volume", 0)),
                "ratio_vs_promedio": round(last.get("Volume_Ratio", 1), 2),
                "nivel": "alto" if last.get("Volume_Ratio", 1) > 1.5 else "normal" if last.get("Volume_Ratio", 1) > 0.7 else "bajo",
            },

            # VWAP
            "vwap": {
                "valor": round(last.get("VWAP", 0), 2),
                "precio_vs_vwap": "arriba" if last["Close"] > last.get("VWAP", last["Close"]) else "abajo",
            },

            # Señales
            "señales": {
                "ema_cross": last.get("EMA_Cross_Signal", "neutral"),
                "macd_cross": last.get("MACD_Cross_Signal", "neutral"),
                "rsi_signal": last.get("RSI_Signal", "neutral"),
            },
        }

        # EMAs con posición relativa al precio
        for period in self.config["ema_periods"]:
            ema_col = f"EMA_{period}"
            if ema_col in last:
                ema_val = last[ema_col]
                summary["emas"][f"ema_{period}"] = {
                    "valor": round(ema_val, 2),
                    "precio_relativo": "arriba" if last["Close"] > ema_val else "abajo",
                    "distancia_pct": round((last["Close"] - ema_val) / ema_val * 100, 3),
                }

        # Bias general
        summary["bias_tecnico"] = self._determine_bias(summary)

        return summary

    # =========================================================================
    # Cálculos de indicadores individuales
    # =========================================================================

    @staticmethod
    def _ema(series: pd.Series, period: int) -> pd.Series:
        """Calcula Exponential Moving Average."""
        return series.ewm(span=period, adjust=False).mean()

    @staticmethod
    def _macd(series: pd.Series, fast: int, slow: int, signal: int):
        """Calcula MACD, Signal y Histograma."""
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    @staticmethod
    def _rsi(series: pd.Series, period: int) -> pd.Series:
        """Calcula Relative Strength Index."""
        delta = series.diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        avg_gain = gain.rolling(window=period, min_periods=period).mean()
        avg_loss = loss.rolling(window=period, min_periods=period).mean()

        # Usar EMA después del primer cálculo
        for i in range(period, len(series)):
            avg_gain.iloc[i] = (avg_gain.iloc[i - 1] * (period - 1) + gain.iloc[i]) / period
            avg_loss.iloc[i] = (avg_loss.iloc[i - 1] * (period - 1) + loss.iloc[i]) / period

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    @staticmethod
    def _atr(df: pd.DataFrame, period: int) -> pd.Series:
        """Calcula Average True Range."""
        high = df["High"]
        low = df["Low"]
        close = df["Close"].shift(1)

        tr1 = high - low
        tr2 = (high - close).abs()
        tr3 = (low - close).abs()

        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = true_range.rolling(window=period).mean()
        return atr

    @staticmethod
    def _bollinger_bands(series: pd.Series, period: int, std_dev: float):
        """Calcula Bollinger Bands."""
        middle = series.rolling(window=period).mean()
        std = series.rolling(window=period).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        return upper, middle, lower

    @staticmethod
    def _adx(df: pd.DataFrame, period: int) -> pd.Series:
        """Calcula Average Directional Index."""
        high = df["High"]
        low = df["Low"]
        close = df["Close"]

        plus_dm = high.diff()
        minus_dm = -low.diff()

        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)

        atr = TechnicalIndicators._atr(df, period)

        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)

        dx = 100 * ((plus_di - minus_di).abs() / (plus_di + minus_di))
        adx = dx.rolling(window=period).mean()

        return adx

    @staticmethod
    def _vwap(df: pd.DataFrame) -> pd.Series:
        """
        Calcula VWAP (Volume Weighted Average Price).
        Se reinicia cada día de trading.
        """
        df_copy = df.copy()
        df_copy["Typical_Price"] = (df_copy["High"] + df_copy["Low"] + df_copy["Close"]) / 3
        df_copy["TP_Volume"] = df_copy["Typical_Price"] * df_copy["Volume"]

        # Agrupar por día para reiniciar VWAP
        if hasattr(df_copy.index, 'date'):
            df_copy["Date"] = df_copy.index.date
            vwap = df_copy.groupby("Date").apply(
                lambda x: x["TP_Volume"].cumsum() / x["Volume"].cumsum()
            )
            if isinstance(vwap.index, pd.MultiIndex):
                vwap = vwap.droplevel(0)
            return vwap
        else:
            # Si no hay fechas, calcular VWAP simple
            cumulative_tp_vol = df_copy["TP_Volume"].cumsum()
            cumulative_vol = df_copy["Volume"].cumsum()
            return cumulative_tp_vol / cumulative_vol

    def _add_derived_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Agrega señales derivadas de los indicadores."""
        # EMA Cross Signal (9/21)
        if "EMA_9" in df.columns and "EMA_21" in df.columns:
            df["EMA_Cross_Signal"] = "neutral"
            cross_up = (df["EMA_9"] > df["EMA_21"]) & (df["EMA_9"].shift(1) <= df["EMA_21"].shift(1))
            cross_down = (df["EMA_9"] < df["EMA_21"]) & (df["EMA_9"].shift(1) >= df["EMA_21"].shift(1))
            df.loc[cross_up, "EMA_Cross_Signal"] = "bullish_cross"
            df.loc[cross_down, "EMA_Cross_Signal"] = "bearish_cross"
            # Estado general
            df.loc[df["EMA_9"] > df["EMA_21"], "EMA_Cross_Signal"] = df.loc[
                df["EMA_9"] > df["EMA_21"], "EMA_Cross_Signal"
            ].replace("neutral", "bullish")
            df.loc[df["EMA_9"] < df["EMA_21"], "EMA_Cross_Signal"] = df.loc[
                df["EMA_9"] < df["EMA_21"], "EMA_Cross_Signal"
            ].replace("neutral", "bearish")

        # MACD Cross Signal
        if "MACD" in df.columns and "MACD_Signal" in df.columns:
            df["MACD_Cross_Signal"] = "neutral"
            macd_cross_up = (df["MACD"] > df["MACD_Signal"]) & (df["MACD"].shift(1) <= df["MACD_Signal"].shift(1))
            macd_cross_down = (df["MACD"] < df["MACD_Signal"]) & (df["MACD"].shift(1) >= df["MACD_Signal"].shift(1))
            df.loc[macd_cross_up, "MACD_Cross_Signal"] = "bullish_cross"
            df.loc[macd_cross_down, "MACD_Cross_Signal"] = "bearish_cross"

        # RSI Signal
        if "RSI" in df.columns:
            rsi_config = self.config["rsi"]
            df["RSI_Signal"] = "neutral"
            df.loc[df["RSI"] > rsi_config["overbought"], "RSI_Signal"] = "overbought"
            df.loc[df["RSI"] < rsi_config["oversold"], "RSI_Signal"] = "oversold"

        return df

    # =========================================================================
    # Helpers de interpretación
    # =========================================================================

    @staticmethod
    def _rsi_zone(rsi_value: float) -> str:
        if rsi_value >= 70: return "sobrecompra"
        elif rsi_value >= 60: return "fuerte"
        elif rsi_value >= 40: return "neutral"
        elif rsi_value >= 30: return "débil"
        else: return "sobreventa"

    @staticmethod
    def _adx_strength(adx_value: float) -> str:
        if adx_value >= 50: return "tendencia muy fuerte"
        elif adx_value >= 25: return "tendencia fuerte"
        elif adx_value >= 20: return "tendencia presente"
        else: return "sin tendencia clara"

    @staticmethod
    def _bb_position(row) -> str:
        if row["Close"] >= row.get("BB_Upper", float('inf')): return "arriba de banda superior"
        elif row["Close"] <= row.get("BB_Lower", float('-inf')): return "abajo de banda inferior"
        elif row["Close"] > row.get("BB_Middle", 0): return "entre media y superior"
        else: return "entre media e inferior"

    @staticmethod
    def _determine_bias(summary: Dict) -> str:
        """Determina el bias técnico general basado en todos los indicadores."""
        bullish_signals = 0
        bearish_signals = 0

        # EMAs
        for ema_data in summary.get("emas", {}).values():
            if ema_data["precio_relativo"] == "arriba":
                bullish_signals += 1
            else:
                bearish_signals += 1

        # MACD
        if summary["macd"]["histograma"] > 0:
            bullish_signals += 1
        else:
            bearish_signals += 1

        # RSI
        rsi_val = summary["rsi"]["valor"]
        if 50 < rsi_val < 70:
            bullish_signals += 1
        elif 30 < rsi_val < 50:
            bearish_signals += 1

        # VWAP
        if summary["vwap"]["precio_vs_vwap"] == "arriba":
            bullish_signals += 1
        else:
            bearish_signals += 1

        total = bullish_signals + bearish_signals
        if total == 0:
            return "neutral"

        ratio = bullish_signals / total

        if ratio >= 0.75: return "fuertemente alcista"
        elif ratio >= 0.6: return "alcista"
        elif ratio >= 0.4: return "neutral"
        elif ratio >= 0.25: return "bajista"
        else: return "fuertemente bajista"
