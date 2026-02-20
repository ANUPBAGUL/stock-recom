"""Health check for data sources - verify if they're actually running."""

import requests
import time
from datetime import datetime, timezone

SOURCES = {
    'upstox': {
        'url': 'https://api.upstox.com/v2/market/quote/',
        'timeout': 5
    },
    'zerodha_kite': {
        'url': 'https://api.kite.trade/quote/instruments=NSE:SBIN',
        'timeout': 5
    },
    'angel_broking': {
        'url': 'https://api.angelbroking.com/rest/secure/quote/',
        'timeout': 5
    },
    'yahoo_finance': {
        'url': 'https://query1.finance.yahoo.com/v10/finance/quoteSummary/AAPL',
        'timeout': 5
    }
}

def check_source_health(source_name, config):
    """Check if a data source is up and responding."""
    try:
        start = time.time()
        response = requests.get(
            config['url'],
            timeout=config['timeout'],
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        latency = (time.time() - start) * 1000
        
        if response.status_code == 200:
            return {
                'status': 'UP',
                'latency_ms': round(latency, 2),
                'response_code': response.status_code,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
        elif response.status_code == 401:
            return {
                'status': 'AUTH_REQUIRED',
                'latency_ms': round(latency, 2),
                'response_code': response.status_code,
                'message': 'Authentication required',
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
        else:
            return {
                'status': 'ERROR',
                'latency_ms': round(latency, 2),
                'response_code': response.status_code,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
    except requests.exceptions.Timeout:
        return {
            'status': 'TIMEOUT',
            'latency_ms': config['timeout'] * 1000,
            'error': 'Request timeout',
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
    except requests.exceptions.ConnectionError:
        return {
            'status': 'DOWN',
            'error': 'Connection refused',
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
    except Exception as e:
        return {
            'status': 'ERROR',
            'error': str(e),
            'timestamp': datetime.now(timezone.utc).isoformat()
        }

def main():
    """Run health checks for all sources."""
    print("\n" + "="*80)
    print("DATA SOURCE HEALTH CHECK")
    print("="*80 + "\n")
    
    results = {}
    for source_name, config in SOURCES.items():
        print("Checking {}...".format(source_name), end=" ")
        result = check_source_health(source_name, config)
        results[source_name] = result
        
        status = result['status']
        if status == 'UP':
            print("[UP] ({}ms)".format(result['latency_ms']))
        elif status == 'AUTH_REQUIRED':
            print("[AUTH REQUIRED] ({}ms)".format(result['latency_ms']))
        elif status == 'TIMEOUT':
            print("[TIMEOUT]")
        elif status == 'DOWN':
            print("[DOWN]")
        else:
            print("[ERROR] ({})".format(result.get('response_code', 'N/A')))
    
    print("\n" + "="*80)
    print("DETAILED RESULTS")
    print("="*80 + "\n")
    
    for source_name, result in results.items():
        print("\n{}".format(source_name.upper()))
        print("-" * 40)
        for key, value in result.items():
            print("  {}: {}".format(key, value))
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80 + "\n")
    
    up_count = sum(1 for r in results.values() if r['status'] == 'UP')
    auth_count = sum(1 for r in results.values() if r['status'] == 'AUTH_REQUIRED')
    down_count = sum(1 for r in results.values() if r['status'] in ['DOWN', 'TIMEOUT'])
    
    print("UP: {}".format(up_count))
    print("AUTH REQUIRED: {}".format(auth_count))
    print("DOWN/TIMEOUT: {}".format(down_count))
    print("\nTotal: {}".format(len(results)))
    
    if down_count == 0:
        print("\nAll sources are accessible!")
    else:
        print("\n{} source(s) are down or unreachable!".format(down_count))
    
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    main()
