#!/usr/bin/env python3
"""Simplified quick start verification script."""

import sys
from datetime import datetime

def test_imports():
    """Test all imports."""
    print("\n" + "="*60)
    print("1. TESTING IMPORTS")
    print("="*60)
    
    tests = [
        ("Market Hours", "from common.market_hours import IndianMarketHours, get_ist_now"),
        ("NSE Adapter", "from services.ingestion.sources.nse_adapter import NSEAdapter"),
        ("BSE Adapter", "from services.ingestion.sources.bse_adapter import BSEAdapter"),
        ("Scheduler", "from orchestrator_scheduler import market_scheduler"),
        ("Circuit Breaker", "from services_circuit_breaker_rules import CircuitBreakerRules"),
        ("Prediction Pipeline", "from prediction_pipeline import PredictionPipeline"),
        ("Retry Logic", "from common_retry import retry_with_backoff"),
        ("Error Handling", "from common_error_handling import ErrorHandler"),
    ]
    
    passed = 0
    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print("[PASS] " + name)
            passed += 1
        except Exception as e:
            print("[FAIL] " + name + ": " + str(e))
    
    print("\nImports: " + str(passed) + "/" + str(len(tests)) + " passed")
    return passed == len(tests)

def test_market_hours():
    """Test market hours functionality."""
    print("\n" + "="*60)
    print("2. TESTING MARKET HOURS")
    print("="*60)
    
    try:
        from common.market_hours import IndianMarketHours, get_ist_now
        
        now = get_ist_now()
        print("[PASS] Current IST time: " + str(now))
        
        is_trading = IndianMarketHours.is_trading_day(now)
        print("[PASS] Is trading day: " + str(is_trading))
        
        is_market = IndianMarketHours.is_market_hours(now)
        print("[PASS] Is market hours: " + str(is_market))
        
        return True
    except Exception as e:
        print("[FAIL] Market hours test failed: " + str(e))
        return False

def test_prediction_pipeline():
    """Test prediction pipeline."""
    print("\n" + "="*60)
    print("3. TESTING PREDICTION PIPELINE")
    print("="*60)
    
    try:
        from prediction_pipeline import PredictionPipeline
        
        pipeline = PredictionPipeline(None, {})
        print("[PASS] Pipeline created")
        
        prediction = pipeline.generate_prediction("RELIANCE.NS")
        assert prediction['symbol'] == "RELIANCE.NS"
        assert prediction['action'] in ['BUY', 'SELL', 'HOLD']
        assert 0 <= prediction['confidence'] <= 1
        print("[PASS] Single prediction: " + prediction['action'] + " (confidence: " + str(round(prediction['confidence'], 2)) + ")")
        
        predictions = pipeline.generate_predictions_batch(["RELIANCE.NS", "TCS.NS"])
        assert len(predictions) == 2
        print("[PASS] Batch prediction: " + str(len(predictions)) + " symbols")
        
        return True
    except Exception as e:
        print("[FAIL] Prediction pipeline test failed: " + str(e))
        return False

def test_circuit_breaker():
    """Test circuit breaker rules."""
    print("\n" + "="*60)
    print("4. TESTING CIRCUIT BREAKER")
    print("="*60)
    
    try:
        from services_circuit_breaker_rules import CircuitBreakerRules
        
        status = CircuitBreakerRules.check_circuit_breaker(0.05)
        assert not status['triggered']
        print("[PASS] Normal trading (5%): " + status['action'])
        
        status = CircuitBreakerRules.check_circuit_breaker(0.12)
        assert status['triggered']
        print("[PASS] Level 1 (12%): " + status['action'])
        
        status = CircuitBreakerRules.check_circuit_breaker(0.25)
        assert status['triggered']
        print("[PASS] Level 3 (25%): " + status['action'])
        
        return True
    except Exception as e:
        print("[FAIL] Circuit breaker test failed: " + str(e))
        return False

def test_retry_logic():
    """Test retry logic."""
    print("\n" + "="*60)
    print("5. TESTING RETRY LOGIC")
    print("="*60)
    
    try:
        from common_retry import retry_with_backoff
        
        call_count = 0
        
        @retry_with_backoff(max_retries=3, base_delay=0.01)
        def test_func():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Test error")
            return "success"
        
        result = test_func()
        assert result == "success"
        assert call_count == 2
        print("[PASS] Retry logic: succeeded after " + str(call_count) + " attempts")
        
        return True
    except Exception as e:
        print("[FAIL] Retry logic test failed: " + str(e))
        return False

def test_error_handling():
    """Test error handling."""
    print("\n" + "="*60)
    print("6. TESTING ERROR HANDLING")
    print("="*60)
    
    try:
        from common_error_handling import ErrorHandler, DataValidationError
        
        ErrorHandler.validate_symbol("RELIANCE.NS")
        print("[PASS] Symbol validation: passed")
        
        ErrorHandler.validate_confidence(0.75)
        print("[PASS] Confidence validation: passed")
        
        ErrorHandler.validate_action("BUY")
        print("[PASS] Action validation: passed")
        
        return True
    except Exception as e:
        print("[FAIL] Error handling test failed: " + str(e))
        return False

def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("QUICK START VERIFICATION")
    print("="*60)
    print("Started at: " + datetime.now().isoformat())
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Market Hours", test_market_hours()))
    results.append(("Prediction Pipeline", test_prediction_pipeline()))
    results.append(("Circuit Breaker", test_circuit_breaker()))
    results.append(("Retry Logic", test_retry_logic()))
    results.append(("Error Handling", test_error_handling()))
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(status + ": " + name)
    
    print("\nTotal: " + str(passed) + "/" + str(total) + " passed")
    print("Completed at: " + datetime.now().isoformat())
    
    if passed == total:
        print("\n*** ALL TESTS PASSED - SYSTEM IS READY! ***")
        return 0
    else:
        print("\n*** " + str(total - passed) + " test(s) failed ***")
        return 1

if __name__ == "__main__":
    sys.exit(main())
