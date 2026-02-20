"""Test if data source adapters are working."""

import os
from dotenv import load_dotenv
from datetime import datetime, timezone, timedelta

load_dotenv()

def test_zerodha():
    """Test Zerodha Kite adapter."""
    print("\n=== Testing Zerodha Kite Adapter ===")
    
    try:
        from services.ingestion.sources.zerodha_kite import ZerodhaKiteAdapter
        
        config = {
            'api_key': os.getenv('KITE_API_KEY'),
            'access_token': os.getenv('KITE_API_SECRET'),
        }
        
        adapter = ZerodhaKiteAdapter(config)
        is_healthy = adapter.test_connection()
        
        if is_healthy:
            print("[OK] Zerodha Kite: Connection successful")
            return True
        else:
            print("[FAIL] Zerodha Kite: Connection test failed")
            return False
    except ImportError as e:
        print("[FAIL] Zerodha Kite: Missing dependency - {}".format(str(e)))
        return False
    except Exception as e:
        print("[FAIL] Zerodha Kite: {}".format(str(e)))
        return False

def test_yahoo_finance():
    """Test Yahoo Finance adapter."""
    print("\n=== Testing Yahoo Finance Adapter ===")
    
    try:
        from services.ingestion.sources.yahoo_finance import YahooFinanceAdapter
        
        config = {}
        adapter = YahooFinanceAdapter(config)
        is_healthy = adapter.test_connection()
        
        if is_healthy:
            print("[OK] Yahoo Finance: Connection successful")
            return True
        else:
            print("[FAIL] Yahoo Finance: Connection test failed")
            return False
    except ImportError as e:
        print("[FAIL] Yahoo Finance: Missing dependency - {}".format(str(e)))
        return False
    except Exception as e:
        print("[FAIL] Yahoo Finance: {}".format(str(e)))
        return False

def main():
    print("="*50)
    print("Data Source Adapter Test")
    print("="*50)
    
    results = {
        'zerodha': test_zerodha(),
        'yahoo': test_yahoo_finance(),
    }
    
    print("\n" + "="*50)
    print("Summary:")
    print("="*50)
    for service, status in results.items():
        status_str = "[OK]" if status else "[FAIL]"
        print("{}: {}".format(service, status_str))
    
    working_count = sum(1 for v in results.values() if v)
    print("\nTotal: {}/{} adapters working".format(working_count, len(results)))

if __name__ == "__main__":
    main()
