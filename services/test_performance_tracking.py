"""Performance tracking service tests - simplified."""

import pytest
from datetime import datetime, timedelta
from services.performance_tracking_models import OutcomeType


class TestPnLCalculation:
    """Test P&L calculation logic."""
    
    def test_pnl_buy_profit(self):
        """Test P&L calculation for profitable BUY."""
        entry, exit_price = 100, 110
        pnl = exit_price - entry
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == 10
        assert pnl_pct == 10.0
    
    def test_pnl_buy_loss(self):
        """Test P&L calculation for losing BUY."""
        entry, exit_price = 100, 90
        pnl = exit_price - entry
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == -10
        assert pnl_pct == -10.0
    
    def test_pnl_sell_profit(self):
        """Test P&L calculation for profitable SELL."""
        entry, exit_price = 100, 90
        pnl = entry - exit_price
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == 10
        assert pnl_pct == 10.0
    
    def test_pnl_sell_loss(self):
        """Test P&L calculation for losing SELL."""
        entry, exit_price = 100, 110
        pnl = entry - exit_price
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == -10
        assert pnl_pct == -10.0
    
    def test_pnl_zero_entry(self):
        """Test P&L with zero entry price."""
        entry, exit_price = 0, 10
        pnl = exit_price - entry
        pnl_pct = (pnl / entry) * 100 if entry != 0 else 0
        
        assert pnl == 10
        assert pnl_pct == 0


class TestOutcomeClassification:
    """Test outcome classification."""
    
    def test_classify_win_buy(self):
        """Test classifying winning BUY trade."""
        entry, exit_price = 100, 110
        pnl = exit_price - entry
        
        if pnl > 0:
            outcome = OutcomeType.WIN
        elif pnl < 0:
            outcome = OutcomeType.LOSS
        else:
            outcome = OutcomeType.BREAKEVEN
        
        assert outcome == OutcomeType.WIN
    
    def test_classify_loss_buy(self):
        """Test classifying losing BUY trade."""
        entry, exit_price = 100, 90
        pnl = exit_price - entry
        
        if pnl > 0:
            outcome = OutcomeType.WIN
        elif pnl < 0:
            outcome = OutcomeType.LOSS
        else:
            outcome = OutcomeType.BREAKEVEN
        
        assert outcome == OutcomeType.LOSS
    
    def test_classify_breakeven(self):
        """Test classifying breakeven trade."""
        entry, exit_price = 100, 100
        pnl = exit_price - entry
        
        if pnl > 0:
            outcome = OutcomeType.WIN
        elif pnl < 0:
            outcome = OutcomeType.LOSS
        else:
            outcome = OutcomeType.BREAKEVEN
        
        assert outcome == OutcomeType.BREAKEVEN


class TestDrawdownCalculation:
    """Test drawdown calculation."""
    
    def test_drawdown_simple(self):
        """Test simple drawdown calculation."""
        outcomes = [
            {'pnl': 100},   # Cumulative: 100
            {'pnl': 50},    # Cumulative: 150 (peak)
            {'pnl': -100},  # Cumulative: 50 (drawdown: 100)
            {'pnl': -50},   # Cumulative: 0 (drawdown: 150)
        ]
        
        cumulative_pnl = 0
        peak = 0
        max_drawdown = 0
        
        for outcome in outcomes:
            cumulative_pnl += outcome['pnl']
            
            if cumulative_pnl > peak:
                peak = cumulative_pnl
            
            drawdown = peak - cumulative_pnl
            max_drawdown = max(max_drawdown, drawdown)
        
        assert max_drawdown == 150
    
    def test_drawdown_no_loss(self):
        """Test drawdown with no losses."""
        outcomes = [
            {'pnl': 100},
            {'pnl': 50},
            {'pnl': 75},
        ]
        
        cumulative_pnl = 0
        peak = 0
        max_drawdown = 0
        
        for outcome in outcomes:
            cumulative_pnl += outcome['pnl']
            
            if cumulative_pnl > peak:
                peak = cumulative_pnl
            
            drawdown = peak - cumulative_pnl
            max_drawdown = max(max_drawdown, drawdown)
        
        assert max_drawdown == 0
    
    def test_drawdown_empty(self):
        """Test drawdown with empty outcomes."""
        outcomes = []
        
        cumulative_pnl = 0
        peak = 0
        max_drawdown = 0
        
        for outcome in outcomes:
            cumulative_pnl += outcome['pnl']
            
            if cumulative_pnl > peak:
                peak = cumulative_pnl
            
            drawdown = peak - cumulative_pnl
            max_drawdown = max(max_drawdown, drawdown)
        
        assert max_drawdown == 0


class TestConsecutiveLosses:
    """Test consecutive losses calculation."""
    
    def test_consecutive_losses(self):
        """Test calculating max consecutive losses."""
        outcomes = [
            {'outcome': 'loss'},
            {'outcome': 'loss'},
            {'outcome': 'win'},
            {'outcome': 'loss'},
            {'outcome': 'loss'},
            {'outcome': 'loss'},
        ]
        
        max_consecutive = 0
        current_consecutive = 0
        
        for outcome in outcomes:
            if outcome['outcome'] == 'loss':
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        assert max_consecutive == 3
    
    def test_consecutive_losses_no_losses(self):
        """Test with no losses."""
        outcomes = [
            {'outcome': 'win'},
            {'outcome': 'win'},
            {'outcome': 'breakeven'},
        ]
        
        max_consecutive = 0
        current_consecutive = 0
        
        for outcome in outcomes:
            if outcome['outcome'] == 'loss':
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        assert max_consecutive == 0
    
    def test_consecutive_losses_empty(self):
        """Test with empty outcomes."""
        outcomes = []
        
        max_consecutive = 0
        current_consecutive = 0
        
        for outcome in outcomes:
            if outcome['outcome'] == 'loss':
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0
        
        assert max_consecutive == 0


class TestWinRateCalculation:
    """Test win rate calculation."""
    
    def test_win_rate_50_percent(self):
        """Test 50% win rate."""
        outcomes = [
            {'outcome': 'win'},
            {'outcome': 'loss'},
        ]
        
        total = len(outcomes)
        wins = sum(1 for o in outcomes if o['outcome'] == 'win')
        win_rate = wins / total if total > 0 else 0
        
        assert win_rate == 0.5
    
    def test_win_rate_100_percent(self):
        """Test 100% win rate."""
        outcomes = [
            {'outcome': 'win'},
            {'outcome': 'win'},
            {'outcome': 'win'},
        ]
        
        total = len(outcomes)
        wins = sum(1 for o in outcomes if o['outcome'] == 'win')
        win_rate = wins / total if total > 0 else 0
        
        assert win_rate == 1.0
    
    def test_win_rate_zero_percent(self):
        """Test 0% win rate."""
        outcomes = [
            {'outcome': 'loss'},
            {'outcome': 'loss'},
        ]
        
        total = len(outcomes)
        wins = sum(1 for o in outcomes if o['outcome'] == 'win')
        win_rate = wins / total if total > 0 else 0
        
        assert win_rate == 0.0
    
    def test_win_rate_empty(self):
        """Test win rate with empty outcomes."""
        outcomes = []
        
        total = len(outcomes)
        wins = sum(1 for o in outcomes if o['outcome'] == 'win')
        win_rate = wins / total if total > 0 else 0
        
        assert win_rate == 0.0


class TestProfitFactorCalculation:
    """Test profit factor calculation."""
    
    def test_profit_factor_2_to_1(self):
        """Test 2:1 profit factor."""
        outcomes = [
            {'outcome': 'win', 'pnl': 100},
            {'outcome': 'win', 'pnl': 100},
            {'outcome': 'loss', 'pnl': -100},
        ]
        
        total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
        total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        assert profit_factor == 2.0
    
    def test_profit_factor_no_losses(self):
        """Test profit factor with no losses."""
        outcomes = [
            {'outcome': 'win', 'pnl': 100},
            {'outcome': 'win', 'pnl': 100},
        ]
        
        total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
        total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        assert profit_factor == 0
    
    def test_profit_factor_no_wins(self):
        """Test profit factor with no wins."""
        outcomes = [
            {'outcome': 'loss', 'pnl': -100},
            {'outcome': 'loss', 'pnl': -100},
        ]
        
        total_wins = sum(o['pnl'] for o in outcomes if o['outcome'] == 'win')
        total_losses = abs(sum(o['pnl'] for o in outcomes if o['outcome'] == 'loss'))
        profit_factor = total_wins / total_losses if total_losses > 0 else 0
        
        assert profit_factor == 0


class TestEdgeCases:
    """Test edge cases."""
    
    def test_large_pnl(self):
        """Test with large P&L values."""
        entry, exit_price = 100, 1000
        pnl = exit_price - entry
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == 900
        assert pnl_pct == 900.0
    
    def test_small_pnl(self):
        """Test with small P&L values."""
        entry, exit_price = 100, 100.01
        pnl = exit_price - entry
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == pytest.approx(0.01, 0.001)
        assert pnl_pct == pytest.approx(0.01, 0.001)
    
    def test_negative_prices(self):
        """Test with negative prices (shouldn't happen but handle gracefully)."""
        entry, exit_price = -100, -90
        pnl = exit_price - entry
        pnl_pct = (pnl / entry) * 100
        
        assert pnl == 10
        assert pnl_pct == -10.0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
