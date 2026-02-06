"""
SACTI Trading AI — Métricas de Performance.

Calcula todas las métricas cuantitativas necesarias para evaluar
la performance de una estrategia de trading.
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class TradeRecord:
    """Registro individual de un trade."""
    entry_time: str
    exit_time: str
    direction: str          # LONG | SHORT
    entry_price: float
    exit_price: float
    size: float
    pnl: float             # Ganancia/pérdida en USD
    pnl_pct: float         # Ganancia/pérdida en %
    commission: float = 0.0
    slippage: float = 0.0
    r_multiple: float = 0.0  # Resultado en múltiplos de R
    tags: List[str] = field(default_factory=list)


@dataclass
class PerformanceReport:
    """Reporte completo de performance de una estrategia."""
    # Generales
    strategy_name: str
    period_start: str
    period_end: str
    total_trades: int
    trading_days: int

    # Rentabilidad
    total_pnl: float
    total_pnl_pct: float
    avg_pnl_per_trade: float
    avg_pnl_pct_per_trade: float

    # Win/Loss
    win_rate: float
    winning_trades: int
    losing_trades: int
    avg_win: float
    avg_loss: float
    largest_win: float
    largest_loss: float

    # Ratios
    profit_factor: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    expectancy: float          # Ganancia esperada por trade
    avg_risk_reward: float

    # Drawdown
    max_drawdown_pct: float
    max_drawdown_usd: float
    avg_drawdown_pct: float
    max_drawdown_duration_days: int

    # Consistencia
    best_day_pct: float
    worst_day_pct: float
    avg_daily_pnl: float
    daily_win_rate: float      # % de días positivos
    consecutive_wins_max: int
    consecutive_losses_max: int

    # Por dirección
    long_win_rate: float
    short_win_rate: float
    long_pnl: float
    short_pnl: float

    # Equity curve
    equity_curve: List[float] = field(default_factory=list)
    drawdown_curve: List[float] = field(default_factory=list)


class MetricsCalculator:
    """Calcula métricas de performance a partir de trades."""

    def __init__(self, initial_capital: float = 100_000, risk_free_rate: float = 0.05):
        """
        Args:
            initial_capital: Capital inicial de la simulación
            risk_free_rate: Tasa libre de riesgo anualizada (para Sharpe/Sortino)
        """
        self.initial_capital = initial_capital
        self.risk_free_rate = risk_free_rate

    def calculate(
        self,
        trades: List[TradeRecord],
        strategy_name: str = "unnamed",
    ) -> PerformanceReport:
        """
        Calcula todas las métricas a partir de una lista de trades.

        Args:
            trades: Lista de TradeRecord
            strategy_name: Nombre de la estrategia

        Returns:
            PerformanceReport con todas las métricas
        """
        if not trades:
            return self._empty_report(strategy_name)

        # Convertir a DataFrame para facilitar cálculos
        df = pd.DataFrame([vars(t) for t in trades])

        # Equity curve
        equity = [self.initial_capital]
        for pnl in df["pnl"]:
            equity.append(equity[-1] + pnl)
        equity_series = pd.Series(equity)

        # Drawdown
        running_max = equity_series.cummax()
        drawdown = (equity_series - running_max) / running_max
        drawdown_usd = equity_series - running_max

        # Returns diarios
        df["date"] = pd.to_datetime(df["exit_time"]).dt.date
        daily_pnl = df.groupby("date")["pnl"].sum()
        daily_returns = daily_pnl / self.initial_capital

        # Separar wins/losses
        wins = df[df["pnl"] > 0]
        losses = df[df["pnl"] < 0]
        longs = df[df["direction"] == "LONG"]
        shorts = df[df["direction"] == "SHORT"]

        # Calcular rachas
        max_consec_wins, max_consec_losses = self._consecutive_streaks(df["pnl"])

        # Drawdown duration
        dd_duration = self._max_drawdown_duration(drawdown)

        # Métricas
        total_pnl = df["pnl"].sum()
        gross_profit = wins["pnl"].sum() if len(wins) > 0 else 0
        gross_loss = abs(losses["pnl"].sum()) if len(losses) > 0 else 0

        report = PerformanceReport(
            strategy_name=strategy_name,
            period_start=str(df["entry_time"].min()),
            period_end=str(df["exit_time"].max()),
            total_trades=len(trades),
            trading_days=len(daily_pnl),

            # Rentabilidad
            total_pnl=round(total_pnl, 2),
            total_pnl_pct=round(total_pnl / self.initial_capital * 100, 2),
            avg_pnl_per_trade=round(df["pnl"].mean(), 2),
            avg_pnl_pct_per_trade=round(df["pnl_pct"].mean(), 3),

            # Win/Loss
            win_rate=round(len(wins) / len(trades) * 100, 1) if trades else 0,
            winning_trades=len(wins),
            losing_trades=len(losses),
            avg_win=round(wins["pnl"].mean(), 2) if len(wins) > 0 else 0,
            avg_loss=round(losses["pnl"].mean(), 2) if len(losses) > 0 else 0,
            largest_win=round(wins["pnl"].max(), 2) if len(wins) > 0 else 0,
            largest_loss=round(losses["pnl"].min(), 2) if len(losses) > 0 else 0,

            # Ratios
            profit_factor=round(gross_profit / gross_loss, 2) if gross_loss > 0 else float('inf'),
            sharpe_ratio=round(self._sharpe_ratio(daily_returns), 2),
            sortino_ratio=round(self._sortino_ratio(daily_returns), 2),
            calmar_ratio=round(self._calmar_ratio(daily_returns, drawdown), 2),
            expectancy=round(self._expectancy(wins, losses, len(trades)), 2),
            avg_risk_reward=round(self._avg_risk_reward(wins, losses), 2),

            # Drawdown
            max_drawdown_pct=round(drawdown.min() * 100, 2),
            max_drawdown_usd=round(drawdown_usd.min(), 2),
            avg_drawdown_pct=round(drawdown[drawdown < 0].mean() * 100, 2) if (drawdown < 0).any() else 0,
            max_drawdown_duration_days=dd_duration,

            # Consistencia
            best_day_pct=round(daily_returns.max() * 100, 2) if len(daily_returns) > 0 else 0,
            worst_day_pct=round(daily_returns.min() * 100, 2) if len(daily_returns) > 0 else 0,
            avg_daily_pnl=round(daily_pnl.mean(), 2) if len(daily_pnl) > 0 else 0,
            daily_win_rate=round((daily_pnl > 0).sum() / len(daily_pnl) * 100, 1) if len(daily_pnl) > 0 else 0,
            consecutive_wins_max=max_consec_wins,
            consecutive_losses_max=max_consec_losses,

            # Por dirección
            long_win_rate=round(len(longs[longs["pnl"] > 0]) / len(longs) * 100, 1) if len(longs) > 0 else 0,
            short_win_rate=round(len(shorts[shorts["pnl"] > 0]) / len(shorts) * 100, 1) if len(shorts) > 0 else 0,
            long_pnl=round(longs["pnl"].sum(), 2) if len(longs) > 0 else 0,
            short_pnl=round(shorts["pnl"].sum(), 2) if len(shorts) > 0 else 0,

            # Curves
            equity_curve=equity,
            drawdown_curve=drawdown.tolist(),
        )

        return report

    def format_report(self, report: PerformanceReport) -> str:
        """Formatea el reporte para impresión en consola."""
        separator = "=" * 60

        lines = [
            separator,
            f"  📊 REPORTE DE PERFORMANCE: {report.strategy_name}",
            separator,
            f"  Período: {report.period_start} → {report.period_end}",
            f"  Trades totales: {report.total_trades} | Días: {report.trading_days}",
            separator,
            "",
            "  💰 RENTABILIDAD",
            f"    P&L Total:        ${report.total_pnl:>12,.2f} ({report.total_pnl_pct:+.2f}%)",
            f"    P&L Promedio:     ${report.avg_pnl_per_trade:>12,.2f} por trade",
            "",
            "  🎯 WIN/LOSS",
            f"    Win Rate:         {report.win_rate:>8.1f}%",
            f"    Trades ganadores: {report.winning_trades:>8d}",
            f"    Trades perdedores:{report.losing_trades:>8d}",
            f"    Ganancia promedio:${report.avg_win:>12,.2f}",
            f"    Pérdida promedio: ${report.avg_loss:>12,.2f}",
            f"    Mayor ganancia:   ${report.largest_win:>12,.2f}",
            f"    Mayor pérdida:    ${report.largest_loss:>12,.2f}",
            "",
            "  📈 RATIOS",
            f"    Profit Factor:    {report.profit_factor:>8.2f}",
            f"    Sharpe Ratio:     {report.sharpe_ratio:>8.2f}",
            f"    Sortino Ratio:    {report.sortino_ratio:>8.2f}",
            f"    Calmar Ratio:     {report.calmar_ratio:>8.2f}",
            f"    Expectancy:       ${report.expectancy:>12,.2f}",
            f"    Avg R:R:          {report.avg_risk_reward:>8.2f}",
            "",
            "  📉 DRAWDOWN",
            f"    Max Drawdown:     {report.max_drawdown_pct:>8.2f}%  (${report.max_drawdown_usd:,.2f})",
            f"    Avg Drawdown:     {report.avg_drawdown_pct:>8.2f}%",
            f"    Max DD Duration:  {report.max_drawdown_duration_days:>8d} días",
            "",
            "  🔄 CONSISTENCIA",
            f"    Mejor día:        {report.best_day_pct:>+8.2f}%",
            f"    Peor día:         {report.worst_day_pct:>+8.2f}%",
            f"    Días positivos:   {report.daily_win_rate:>8.1f}%",
            f"    Racha ganadora:   {report.consecutive_wins_max:>8d} trades",
            f"    Racha perdedora:  {report.consecutive_losses_max:>8d} trades",
            "",
            "  ↕️ POR DIRECCIÓN",
            f"    Long Win Rate:    {report.long_win_rate:>8.1f}%  (P&L: ${report.long_pnl:,.2f})",
            f"    Short Win Rate:   {report.short_win_rate:>8.1f}%  (P&L: ${report.short_pnl:,.2f})",
            separator,
        ]

        # Validación vs criterios de éxito
        lines.extend([
            "",
            "  ✅ VALIDACIÓN vs CRITERIOS",
            f"    Win Rate > 55%:       {'✅ PASA' if report.win_rate > 55 else '❌ NO PASA'} ({report.win_rate:.1f}%)",
            f"    Profit Factor > 1.5:  {'✅ PASA' if report.profit_factor > 1.5 else '❌ NO PASA'} ({report.profit_factor:.2f})",
            f"    Sharpe > 1.0:         {'✅ PASA' if report.sharpe_ratio > 1.0 else '❌ NO PASA'} ({report.sharpe_ratio:.2f})",
            f"    Max DD < 10%:         {'✅ PASA' if abs(report.max_drawdown_pct) < 10 else '❌ NO PASA'} ({report.max_drawdown_pct:.2f}%)",
            separator,
        ])

        return "\n".join(lines)

    # =========================================================================
    # Cálculos internos
    # =========================================================================

    def _sharpe_ratio(self, daily_returns: pd.Series) -> float:
        """Calcula Sharpe Ratio anualizado."""
        if len(daily_returns) < 2 or daily_returns.std() == 0:
            return 0.0
        daily_rf = self.risk_free_rate / 252
        excess_returns = daily_returns - daily_rf
        return float(excess_returns.mean() / excess_returns.std() * np.sqrt(252))

    def _sortino_ratio(self, daily_returns: pd.Series) -> float:
        """Calcula Sortino Ratio (solo penaliza downside volatility)."""
        if len(daily_returns) < 2:
            return 0.0
        daily_rf = self.risk_free_rate / 252
        excess_returns = daily_returns - daily_rf
        downside_returns = excess_returns[excess_returns < 0]
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return float('inf') if excess_returns.mean() > 0 else 0.0
        return float(excess_returns.mean() / downside_returns.std() * np.sqrt(252))

    @staticmethod
    def _calmar_ratio(daily_returns: pd.Series, drawdown: pd.Series) -> float:
        """Calcula Calmar Ratio (return / max drawdown)."""
        max_dd = abs(drawdown.min())
        if max_dd == 0:
            return float('inf') if daily_returns.mean() > 0 else 0.0
        annual_return = daily_returns.mean() * 252
        return float(annual_return / max_dd)

    @staticmethod
    def _expectancy(wins: pd.DataFrame, losses: pd.DataFrame, total: int) -> float:
        """Calcula expectancy (ganancia esperada por trade)."""
        if total == 0:
            return 0.0
        win_rate = len(wins) / total
        loss_rate = len(losses) / total
        avg_win = wins["pnl"].mean() if len(wins) > 0 else 0
        avg_loss = abs(losses["pnl"].mean()) if len(losses) > 0 else 0
        return float(win_rate * avg_win - loss_rate * avg_loss)

    @staticmethod
    def _avg_risk_reward(wins: pd.DataFrame, losses: pd.DataFrame) -> float:
        """Calcula el ratio promedio de riesgo/recompensa."""
        avg_win = wins["pnl"].mean() if len(wins) > 0 else 0
        avg_loss = abs(losses["pnl"].mean()) if len(losses) > 0 else 1
        return float(avg_win / avg_loss) if avg_loss > 0 else 0.0

    @staticmethod
    def _consecutive_streaks(pnl_series: pd.Series) -> tuple:
        """Calcula rachas máximas consecutivas de wins y losses."""
        max_wins = max_losses = 0
        current_wins = current_losses = 0

        for pnl in pnl_series:
            if pnl > 0:
                current_wins += 1
                current_losses = 0
                max_wins = max(max_wins, current_wins)
            elif pnl < 0:
                current_losses += 1
                current_wins = 0
                max_losses = max(max_losses, current_losses)
            else:
                current_wins = 0
                current_losses = 0

        return max_wins, max_losses

    @staticmethod
    def _max_drawdown_duration(drawdown: pd.Series) -> int:
        """Calcula la duración máxima del drawdown en períodos."""
        in_dd = False
        current_duration = 0
        max_duration = 0

        for dd in drawdown:
            if dd < 0:
                in_dd = True
                current_duration += 1
                max_duration = max(max_duration, current_duration)
            else:
                in_dd = False
                current_duration = 0

        return max_duration

    def _empty_report(self, strategy_name: str) -> PerformanceReport:
        """Retorna un reporte vacío cuando no hay trades."""
        return PerformanceReport(
            strategy_name=strategy_name,
            period_start="N/A", period_end="N/A",
            total_trades=0, trading_days=0,
            total_pnl=0, total_pnl_pct=0,
            avg_pnl_per_trade=0, avg_pnl_pct_per_trade=0,
            win_rate=0, winning_trades=0, losing_trades=0,
            avg_win=0, avg_loss=0, largest_win=0, largest_loss=0,
            profit_factor=0, sharpe_ratio=0, sortino_ratio=0, calmar_ratio=0,
            expectancy=0, avg_risk_reward=0,
            max_drawdown_pct=0, max_drawdown_usd=0, avg_drawdown_pct=0,
            max_drawdown_duration_days=0,
            best_day_pct=0, worst_day_pct=0, avg_daily_pnl=0, daily_win_rate=0,
            consecutive_wins_max=0, consecutive_losses_max=0,
            long_win_rate=0, short_win_rate=0, long_pnl=0, short_pnl=0,
        )
