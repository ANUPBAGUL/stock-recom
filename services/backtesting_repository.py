"""Backtesting repository."""

from datetime import datetime, timedelta
from common.repository import BaseRepository
from services.backtesting_models import BacktestResult, BacktestTrade


class BacktestRepository(BaseRepository):
    """Repository for backtest results."""
    
    def insert_backtest_run(
        self,
        symbol: str,
        start_date: datetime,
        end_date: datetime,
        weights: dict,
        metrics: dict,
        name: str | None = None
    ) -> int:
        """Insert backtest run."""
        query = """
            INSERT INTO backtest_runs
            (name, symbol, start_date, end_date, weights_json,
             total_return, annual_return, win_rate, profit_factor,
             sharpe_ratio, max_drawdown, total_trades, is_valid, quality_score, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        import json
        
        result = self.db.execute(query, (
            name or f"{symbol}_{start_date.date()}",
            symbol,
            start_date,
            end_date,
            json.dumps(weights),
            metrics.get('total_return', 0),
            metrics.get('annual_return', 0),
            metrics.get('win_rate', 0),
            metrics.get('profit_factor', 0),
            metrics.get('sharpe_ratio', 0),
            metrics.get('max_drawdown', 0),
            metrics.get('total_trades', 0),
            metrics.get('is_valid', False),
            metrics.get('quality_score', 0),
            datetime.utcnow()
        ))
        
        return result[0][0] if result else None
    
    def insert_backtest_trades(
        self,
        backtest_run_id: int,
        trades: list[BacktestTrade]
    ) -> bool:
        """Insert backtest trades."""
        query = """
            INSERT INTO backtest_trades
            (backtest_run_id, entry_date, exit_date, entry_price, exit_price,
             signal_type, decision, return_pct, position_size, stop_loss, take_profit)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        try:
            for trade in trades:
                self.db.execute(query, (
                    backtest_run_id,
                    trade.entry_date,
                    trade.exit_date,
                    trade.entry_price,
                    trade.exit_price,
                    trade.signal_type,
                    trade.decision,
                    trade.return_pct,
                    trade.position_size,
                    trade.stop_loss,
                    trade.take_profit
                ))
            return True
        except:
            return False
    
    def insert_equity_curve(
        self,
        backtest_run_id: int,
        equity_curve: list[float],
        dates: list[datetime]
    ) -> bool:
        """Insert equity curve."""
        query = """
            INSERT INTO backtest_equity_curve
            (backtest_run_id, date, equity, drawdown)
            VALUES (%s, %s, %s, %s)
        """
        
        try:
            peak = equity_curve[0]
            for i, (date, equity) in enumerate(zip(dates, equity_curve)):
                if equity > peak:
                    peak = equity
                drawdown = (peak - equity) / peak if peak > 0 else 0
                
                self.db.execute(query, (
                    backtest_run_id,
                    date,
                    equity,
                    drawdown
                ))
            return True
        except:
            return False
    
    def get_backtest_run(self, backtest_id: int) -> dict | None:
        """Get backtest run."""
        query = """
            SELECT id, name, symbol, start_date, end_date, weights_json,
                   total_return, annual_return, win_rate, profit_factor,
                   sharpe_ratio, max_drawdown, total_trades, is_valid, quality_score
            FROM backtest_runs
            WHERE id = %s
        """
        
        result = self.db.execute(query, (backtest_id,))
        
        if result:
            import json
            return {
                'id': result[0][0],
                'name': result[0][1],
                'symbol': result[0][2],
                'start_date': result[0][3],
                'end_date': result[0][4],
                'weights': json.loads(result[0][5]),
                'total_return': result[0][6],
                'annual_return': result[0][7],
                'win_rate': result[0][8],
                'profit_factor': result[0][9],
                'sharpe_ratio': result[0][10],
                'max_drawdown': result[0][11],
                'total_trades': result[0][12],
                'is_valid': result[0][13],
                'quality_score': result[0][14]
            }
        
        return None
    
    def get_backtest_trades(self, backtest_id: int) -> list[dict]:
        """Get backtest trades."""
        query = """
            SELECT entry_date, exit_date, entry_price, exit_price,
                   signal_type, decision, return_pct, position_size, stop_loss, take_profit
            FROM backtest_trades
            WHERE backtest_run_id = %s
            ORDER BY entry_date
        """
        
        result = self.db.execute(query, (backtest_id,))
        
        if result:
            return [
                {
                    'entry_date': r[0],
                    'exit_date': r[1],
                    'entry_price': r[2],
                    'exit_price': r[3],
                    'signal_type': r[4],
                    'decision': r[5],
                    'return_pct': r[6],
                    'position_size': r[7],
                    'stop_loss': r[8],
                    'take_profit': r[9]
                }
                for r in result
            ]
        
        return []
    
    def get_equity_curve(self, backtest_id: int) -> list[dict]:
        """Get equity curve."""
        query = """
            SELECT date, equity, drawdown
            FROM backtest_equity_curve
            WHERE backtest_run_id = %s
            ORDER BY date
        """
        
        result = self.db.execute(query, (backtest_id,))
        
        if result:
            return [
                {
                    'date': r[0],
                    'equity': r[1],
                    'drawdown': r[2]
                }
                for r in result
            ]
        
        return []
    
    def get_backtest_runs_by_symbol(self, symbol: str, days: int = 90) -> list[dict]:
        """Get backtest runs for symbol."""
        query = """
            SELECT id, name, start_date, end_date, total_return, win_rate,
                   profit_factor, quality_score
            FROM backtest_runs
            WHERE symbol = %s AND created_at >= %s
            ORDER BY created_at DESC
        """
        
        result = self.db.execute(query, (
            symbol,
            datetime.utcnow() - timedelta(days=days)
        ))
        
        if result:
            return [
                {
                    'id': r[0],
                    'name': r[1],
                    'start_date': r[2],
                    'end_date': r[3],
                    'total_return': r[4],
                    'win_rate': r[5],
                    'profit_factor': r[6],
                    'quality_score': r[7]
                }
                for r in result
            ]
        
        return []
    
    def health_check(self) -> bool:
        """Check repository health."""
        try:
            query = "SELECT 1"
            result = self.db.execute(query)
            return result is not None
        except:
            return False
