"""API endpoint to check data source health status."""

from fastapi import APIRouter
import requests
import time
from datetime import datetime
from typing import Dict, Any

router = APIRouter(prefix="/api/health", tags=["health"])

SOURCES = {
    'zerodha_kite': {
        'url': 'https://api.kite.trade/quote/instruments=NSE:SBIN',
        'timeout': 5,
        'name': 'Zerodha Kite'
    },
    'yahoo_finance': {
        'url': 'https://query1.finance.yahoo.com/v10/finance/quoteSummary/AAPL',
        'timeout': 5,
        'name': 'Yahoo Finance'
    }
}

def check_source(source_name: str, config: Dict) -> Dict[str, Any]:
    """Check if a data source is up."""
    try:
        start = time.time()
        response = requests.get(
            config['url'],
            timeout=config['timeout'],
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        latency = (time.time() - start) * 1000
        
        if response.status_code == 200:
            status = 'UP'
        elif response.status_code == 401:
            status = 'AUTH_REQUIRED'
        else:
            status = 'ERROR'
        
        return {
            'name': config['name'],
            'status': status,
            'latency_ms': round(latency, 2),
            'response_code': response.status_code
        }
    except requests.exceptions.Timeout:
        return {
            'name': config['name'],
            'status': 'TIMEOUT',
            'latency_ms': config['timeout'] * 1000
        }
    except requests.exceptions.ConnectionError:
        return {
            'name': config['name'],
            'status': 'DOWN'
        }
    except Exception as e:
        return {
            'name': config['name'],
            'status': 'ERROR',
            'error': str(e)
        }

@router.get("/sources")
def check_all_sources() -> Dict[str, Any]:
    """Check health of all data sources."""
    results = {}
    
    for source_key, config in SOURCES.items():
        results[source_key] = check_source(source_key, config)
    
    # Calculate overall status
    up_count = sum(1 for r in results.values() if r['status'] == 'UP')
    down_count = sum(1 for r in results.values() if r['status'] in ['DOWN', 'TIMEOUT'])
    
    overall_status = 'healthy' if down_count == 0 else 'degraded' if down_count < 2 else 'critical'
    
    return {
        'timestamp': datetime.utcnow().isoformat(),
        'overall_status': overall_status,
        'sources_up': up_count,
        'sources_down': down_count,
        'sources': results
    }

@router.get("/sources/{source_name}")
def check_source_status(source_name: str) -> Dict[str, Any]:
    """Check health of specific data source."""
    if source_name not in SOURCES:
        return {'error': f'Unknown source: {source_name}'}
    
    config = SOURCES[source_name]
    result = check_source(source_name, config)
    result['timestamp'] = datetime.utcnow().isoformat()
    
    return result
