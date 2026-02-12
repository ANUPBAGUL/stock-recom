#!/usr/bin/env python3
"""Quick start verification script."""

import sys
import traceback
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
        ("Error Handling", "from common_error_handling import ErrorHandler, DataValidationError"),
    ]
    
    passed = 0
    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print(f"✅ {name}")
            passed += 1
        except Exception as e:
            print(f"❌ {name}: {str(e)}")
    
    print(f"\nImports: {passed}/{len(tests)} passed")
    return passed == len(tests)

def test_market_hours():
    """Test market hours functionality."""
    print("\n" + "="*60)
    print("2. TESTING MARKET HOURS")
    print("="*60)
    
    try:
        from common.market_hours import IndianMarketHours, get_ist_now
        
        now = get_ist_now()
        print(f"✅ Current IST time: {now}")
        
        is_trading = IndianMarketHours.is_trading_day(now)
        print(f"✅ Is trading day: {is_trading}")
        
        is_market = IndianMarketHours.is_market_hours(now)
        print(f"✅ Is market hours: {is_market}")
        
        return True
    except Exception as e:
        print(f"❌ Market hours test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_adapters():
    """Test data adapters."""
    print("\n" + "="*60)
    print("3. TESTING DATA ADAPTERS")
    print("="*60)
    
    try:
        from services.ingestion.sources.nse_adapter import NSEAdapter
        from services.ingestion.sources.bse_adapter import BSEAdapter
        
        nse = NSEAdapter({'timeout': 10})
        print(f"✅ NSE adapter created")
        
        bse = BSEAdapter({'timeout': 10})
        print(f"✅ BSE adapter created")
        
        return True
    except Exception as e:
        print(f"❌ Adapter test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_scheduler():
    """Test scheduler."""
    print("\n" + "="*60)
    print("4. TESTING SCHEDULER")
    print("="*60)
    
    try:
        from orchestrator_scheduler import market_scheduler
        
        jobs = market_scheduler.get_jobs()
        print(f"✅ Scheduler created with {len(jobs)} jobs")
        
        return True
    except Exception as e:
        print(f"❌ Scheduler test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_circuit_breaker():
    """Test circuit breaker rules."""
    print("\n" + "="*60)
    print("5. TESTING CIRCUIT BREAKER")
    print("="*60)
    
    try:
        from services_circuit_breaker_rules import CircuitBreakerRules
        
        # Test normal trading
        status = CircuitBreakerRules.check_circuit_breaker(0.05)
        assert not status['triggered'], "Should not trigger at 5%"
        print(f"✅ Normal trading (5%): {status['action']}")
        
        # Test level 1
        status = CircuitBreakerRules.check_circuit_breaker(0.12)
        assert status['triggered'], "Should trigger at 12%"
        print(f"✅ Level 1 (12%): {status['action']}")
        
        # Test level 2
        status = CircuitBreakerRules.check_circuit_breaker(0.18)
        assert status['triggered'], "Should trigger at 18%"
        print(f"✅ Level 2 (18%): {status['action']}")
        
        # Test level 3
        status = CircuitBreakerRules.check_circuit_breaker(0.25)
        assert status['triggered'], "Should trigger at 25%"
        print(f"✅ Level 3 (25%): {status['action']}")
        
        return True
    except Exception as e:
        print(f"❌ Circuit breaker test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_prediction_pipeline():
    """Test prediction pipeline."""
    print("\n" + "="*60)
    print("6. TESTING PREDICTION PIPELINE")
    print("="*60)
    
    try:
        from prediction_pipeline import PredictionPipeline
        
        pipeline = PredictionPipeline(None, {})
        print(f"✅ Pipeline created")
        
        # Test single prediction
        prediction = pipeline.generate_prediction("RELIANCE.NS")
        assert prediction['symbol'] == "RELIANCE.NS"
        assert prediction['action'] in ['BUY', 'SELL', 'HOLD']
        assert 0 <= prediction['confidence'] <= 1
        print(f"✅ Single prediction: {prediction['action']} (confidence: {prediction['confidence']:.2f})")
        
        # Test batch prediction
        predictions = pipeline.generate_predictions_batch(["RELIANCE.NS", "TCS.NS"])
        assert len(predictions) == 2
        print(f"✅ Batch prediction: {len(predictions)} symbols")
        
        # Test confidence calculation
        confidence = pipeline._calculate_confidence(0.8, 0.7, 0.6)
        assert 0 <= confidence <= 1
        print(f"✅ Confidence calculation: {confidence:.2f}")
        
        return True
    except Exception as e:
        print(f"❌ Prediction pipeline test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_retry_logic():
    """Test retry logic."""
    print("\n" + "="*60)
    print("7. TESTING RETRY LOGIC")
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
        print(f"✅ Retry logic: succeeded after {call_count} attempts")
        
        return True
    except Exception as e:
        print(f"❌ Retry logic test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_error_handling():
    """Test error handling."""
    print("\n" + "="*60)
    print("8. TESTING ERROR HANDLING")
    print("="*60)
    
    try:
        from common_error_handling import ErrorHandler, DataValidationError
        
        # Test symbol validation
        try:
            ErrorHandler.validate_symbol("RELIANCE.NS")
            print(f"✅ Symbol validation: passed")
        except DataValidationError:
            print(f"❌ Symbol validation: failed")
            return False
        
        # Test confidence validation
        try:
            ErrorHandler.validate_confidence(0.75)
            print(f"✅ Confidence validation: passed")
        except DataValidationError:
            print(f"❌ Confidence validation: failed")
            return False
        
        # Test action validation
        try:
            ErrorHandler.validate_action("BUY")
            print(f"✅ Action validation: passed")
        except DataValidationError:
            print(f"❌ Action validation: failed")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_api():
    """Test API endpoints."""
    print("\n" + "="*60)
    print("9. TESTING API ENDPOINTS")
    print("="*60)
    
    try:
        from main import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        # Test health endpoint
        response = client.get("/health")
        assert response.status_code == 200
        print(f"✅ Health endpoint: {response.status_code}")
        
        # Test prediction endpoint
        response = client.get("/api/predictions/RELIANCE.NS")
        assert response.status_code == 200
        data = response.json()
        assert 'action' in data
        print(f"✅ Prediction endpoint: {data['action']}")
        
        # Test batch endpoint
        response = client.post("/api/predictions/batch", json=["RELIANCE.NS", "TCS.NS"])
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2
        print(f"✅ Batch endpoint: {len(data)} predictions")
        
        # Test dashboard endpoint
        response = client.get("/api/analysis/dashboard")
        assert response.status_code == 200
        print(f"✅ Dashboard endpoint: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        traceback.print_exc()
        return False

def test_tests():
    """Test the test suite."""
    print("\n" + "="*60)
    print("10. TESTING TEST SUITE")
    print("="*60)
    
    try:
        import pytest
        
        # Run tests
        result = pytest.main([
            "test_system.py",
            "-v",
            "--tb=short",
            "-q"
        ])
        
        if result == 0:
            print(f"✅ All tests passed")
            return True
        else:
            print(f"⚠️  Some tests failed (exit code: {result})")
            return False
    except Exception as e:
        print(f"⚠️  Could not run pytest: {str(e)}")
        return False

def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("QUICK START VERIFICATION")
    print("="*60)
    print(f"Started at: {datetime.now().isoformat()}")
    
    results = []
    
    # Run all tests
    results.append(("Imports", test_imports()))
    results.append(("Market Hours", test_market_hours()))
    results.append(("Data Adapters", test_adapters()))
    results.append(("Scheduler", test_scheduler()))
    results.append(("Circuit Breaker", test_circuit_breaker()))
    results.append(("Prediction Pipeline", test_prediction_pipeline()))
    results.append(("Retry Logic", test_retry_logic()))
    results.append(("Error Handling", test_error_handling()))
    results.append(("API Endpoints", test_api()))
    results.append(("Test Suite", test_tests()))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} passed")
    print(f"Completed at: {datetime.now().isoformat()}")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - SYSTEM IS READY!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
