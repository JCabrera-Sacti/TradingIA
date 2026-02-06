"""
SACTI Trading AI — Interfaz base para proveedores de datos.

Todos los proveedores de datos (yFinance, MT5, etc.) deben implementar esta interfaz.
Esto permite cambiar de proveedor sin modificar el resto del sistema.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Dict, List, Any
import pandas as pd


class BaseDataProvider(ABC):
    """Interfaz base que todos los proveedores de datos deben implementar."""

    @abstractmethod
    def get_price_data(
        self,
        ticker: str,
        timeframe: str,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        periods: Optional[int] = None,
    ) -> pd.DataFrame:
        """
        Obtiene datos OHLCV para un instrumento.

        Args:
            ticker: Símbolo del instrumento (ej: 'NQ=F')
            timeframe: Período ('1m', '5m', '15m', '1H', '4H', '1D')
            start: Fecha inicio (opcional)
            end: Fecha fin (opcional)
            periods: Número de barras hacia atrás (alternativa a start/end)

        Returns:
            DataFrame con columnas: Open, High, Low, Close, Volume, DateTime
        """
        pass

    @abstractmethod
    def get_latest_price(self, ticker: str) -> Dict[str, float]:
        """
        Obtiene el último precio disponible.

        Returns:
            Dict con 'bid', 'ask', 'last', 'timestamp'
        """
        pass

    @abstractmethod
    def get_news(
        self,
        ticker: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene noticias recientes para un instrumento.

        Returns:
            Lista de dicts con 'title', 'summary', 'url', 'published', 'sentiment'
        """
        pass

    @abstractmethod
    def get_fundamentals(self, ticker: str) -> Dict[str, Any]:
        """
        Obtiene datos fundamentales del instrumento.

        Returns:
            Dict con métricas fundamentales relevantes
        """
        pass

    def is_market_open(self) -> bool:
        """Verifica si el mercado está abierto. Override por proveedor."""
        return True

    def get_economic_calendar(
        self,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Obtiene el calendario económico (eventos macro).

        Returns:
            Lista de eventos con 'time', 'event', 'impact', 'forecast', 'previous'
        """
        return []
