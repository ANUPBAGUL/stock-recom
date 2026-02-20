"""Tests for Indian market adapters."""

import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

from services.ingestion.sources.upstox import UpstoxAdapter
from services.ingestion.sources.zerodha_kite import ZerodhaKiteAdapter
from services.ingestion.sources.angel_broking import AngelBrokingAdapter
from services.ingestion.sources.nse_adapter import NSEAdapter
from services.ingestion.sources.bse_adapter import BSEAdapter


@pytest.fixture
def upstox_config():
    return {
        'api_key': 'test_key',
        'access_token': 'test_token',
        'timeout': 10,
    }


@pytest.fixture
def zerodha_config():
    return {
        'api_key': 'test_key',
        'access_token': 'test_token',
        'timeout': 10,
    }


@pytest.fixture
def angel_config():
    return {
        'api_key': 'test_key',
        'client_code': 'test_code',
        'password': 'test_pass',
        'totp': '123456',
        'timeout': 10,
    }


class TestUpstoxAdapter:
    """Test Upstox adapter."""
    
    def test_upstox_initialization(self, upstox_config):
        """Test Upstox adapter initialization."""
        adapter = UpstoxAdapter(upstox_config)
        assert adapter.api_key == 'test_key'
        assert adapter.access_token == 'test_token'
    
    def test_upstox_symbol_conversion(self, upstox_config):
        """Test Upstox symbol format conversion."""
        adapter = UpstoxAdapter(upstox_config)
        
        assert adapter._convert_symbol_format('RELIANCE.NS') == 'NSE_EQ|INE002A01018'
        assert adapter._convert_symbol_format('TCS.NS') == 'NSE_EQ|INE467B01029'
        assert adapter._convert_symbol_format('NSE_EQ|INE002A01018') == 'NSE_EQ|INE002A01018'
    
    @patch('requests.get')
    def test_upstox_fetch_prices(self, mock_get, upstox_config):
        """Test Upstox fetch prices."""
        adapter = UpstoxAdapter(upstox_config)
        
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'success',
            'data': {
                'candles': [
                    ['2024-01-15T10:00:00Z', 100.0, 101.0, 99.0, 100.5, 1000],
                    ['2024-01-15T10:05:00Z', 100.5, 101.5, 99.5, 101.0, 1100],
                ]
            }
        }
        mock_get.return_value = mock_response
        
        start = datetime(2024, 1, 15, 10, 0, 0)
        end = datetime(2024, 1, 15, 10, 10, 0)
        
        data = adapter.fetch_prices('RELIANCE.NS', start, end)
        
        assert data.symbol == 'RELIANCE.NS'
        assert data.source == 'upstox'
        assert len(data.candles) == 2


class TestZerodhaAdapter:
    """Test Zerodha Kite adapter."""
    
    def test_zerodha_symbol_conversion(self, zerodha_config):
        """Test Zerodha symbol format conversion."""
        with patch('kiteconnect.KiteConnect'):
            adapter = ZerodhaKiteAdapter(zerodha_config)
            
            assert adapter._convert_symbol_format('RELIANCE.NS') == 'NSE:RELIANCE'
            assert adapter._convert_symbol_format('RELIANCE.BO') == 'BSE:RELIANCE'
            assert adapter._convert_symbol_format('NSE:RELIANCE') == 'NSE:RELIANCE'


class TestAngelBrokingAdapter:
    """Test Angel Broking adapter."""
    
    def test_angel_token_mapping(self, angel_config):
        """Test Angel Broking token mapping."""
        with patch('smartapi.SmartConnect'):
            adapter = AngelBrokingAdapter(angel_config)
            
            assert adapter._get_token('RELIANCE.NS') == '99926000'
            assert adapter._get_token('TCS.NS') == '99926009'


class TestNSEAdapter:
    """Test NSE adapter."""
    
    def test_nse_initialization(self):
        """Test NSE adapter initialization."""
        adapter = NSEAdapter({'timeout': 10})
        assert adapter.BASE_URL == "https://www.nseindia.com/api"
    
    @patch('requests.Session.get')
    def test_nse_fetch_prices(self, mock_get):
        """Test NSE fetch prices."""
        adapter = NSEAdapter({'timeout': 10})
        
        # Mock current quote response
        quote_response = Mock()
        quote_response.json.return_value = {'pricebandupper': 105.0}
        
        # Mock historical data response
        hist_response = Mock()
        hist_response.status_code = 200
        hist_response.json.return_value = {
            'data': [
                {
                    'date': '15-Jan-2024',
                    'open': 100.0,
                    'high': 101.0,
                    'low': 99.0,
                    'close': 100.5,
                    'volume': 1000
                }
            ]
        }
        
        mock_get.side_effect = [quote_response, hist_response]
        
        start = datetime(2024, 1, 15)
        end = datetime(2024, 1, 15)
        
        data = adapter.fetch_prices('RELIANCE.NS', start, end)
        
        assert data.symbol == 'RELIANCE.NS'
        assert data.source == 'nse'


class TestBSEAdapter:
    """Test BSE adapter."""
    
    def test_bse_initialization(self):
        """Test BSE adapter initialization."""
        adapter = BSEAdapter({'timeout': 10})
        assert adapter.BASE_URL == "https://www.bseindia.com/api"
    
    @patch('requests.Session.get')
    def test_bse_fetch_prices(self, mock_get):
        """Test BSE fetch prices."""
        adapter = BSEAdapter({'timeout': 10})
        
        # Mock current quote response
        quote_response = Mock()
        quote_response.json.return_value = {'pricebandupper': 105.0}
        
        # Mock historical data response
        hist_response = Mock()
        hist_response.status_code = 200
        hist_response.json.return_value = {
            'data': [
                {
                    'date': '15-Jan-2024',
                    'open': 100.0,
                    'high': 101.0,
                    'low': 99.0,
                    'close': 100.5,
                    'volume': 1000
                }
            ]
        }
        
        mock_get.side_effect = [quote_response, hist_response]
        
        start = datetime(2024, 1, 15)
        end = datetime(2024, 1, 15)
        
        data = adapter.fetch_prices('RELIANCE.BO', start, end)
        
        assert data.symbol == 'RELIANCE.BO'
        assert data.source == 'bse'


class TestAdapterFallback:
    """Test adapter fallback chain."""
    
    def test_source_priority_order(self):
        """Test source priority order for Indian stocks."""
        from services.ingestion.service import IngestionService
        from services.ingestion.config import IngestionConfig
        
        config = IngestionConfig()
        
        # Mock database
        mock_db = Mock()
        
        with patch.multiple(
            'services.ingestion.service',
            UpstoxAdapter=Mock(),
            ZerodhaKiteAdapter=Mock(),
            AngelBrokingAdapter=Mock(),
            NSEAdapter=Mock(),
            BSEAdapter=Mock(),
            YahooFinanceAdapter=Mock(),
        ):
            service = IngestionService(config, mock_db)
            
            # Check priority order
            assert service.source_priority['indian'][0] == 'upstox'
            assert service.source_priority['indian'][1] == 'zerodha_kite'
            assert service.source_priority['indian'][2] == 'angel_broking'
            assert service.source_priority['indian'][3] == 'nse'
            assert service.source_priority['indian'][4] == 'bse'
            assert service.source_priority['indian'][5] == 'yahoo_finance'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
