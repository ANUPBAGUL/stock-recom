# Service Audit - Detailed Findings

## Overview
This document provides detailed analysis of each failing service and specific fixes required.

---

## CRITICAL ISSUE #1: Signal Services - Missing datetime Import

### Affected Services
- `services/momentum_service.py`
- `services/breakout_service.py`
- `services/volume_anomaly_service.py`

### Error
```
name 'datetime' is not defined
```

### Root Cause
Signal service files use `datetime` objects but don't import the module.

### Current Code (Broken)
```python
# services/momentum_service.py
class MomentumService:
    def generate_signal(self, symbol: str):
        timestamp = datetime.utcnow()  # ❌ datetime not imported
```

### Fix Required
Add import statement at the top of each file:

```python
from datetime import datetime  # ✅ Add this line
```

### Files to Update
1. `services/momentum_service.py` - Add import
2. `services/breakout_service.py` - Add import
3. `services/volume_anomaly_service.py` - Add import

### Verification
After fix, run:
```bash
python -c "from services.momentum_service import MomentumService; print('OK')"
python -c "from services.breakout_service import BreakoutService; print('OK')"
python -c "from services.volume_anomaly_service import VolumeAnomalyService; print('OK')"
```

---

## CRITICAL ISSUE #2: Confidence Engine & Risk Management - Missing base_service Module

### Affected Services
- `services/confidence_engine_service.py`
- `services/risk_management_service.py`

### Error
```
No module named 'services.base_service'
```

### Root Cause
Both services import from `services.base_service` which doesn't exist.

### Current Code (Broken)
```python
# services/confidence_engine_service.py
from services.base_service import BaseService  # ❌ Module not found

class ConfidenceEngine(BaseService):
    pass
```

### Investigation Steps

1. **Check if file exists:**
   ```bash
   ls -la services/base_service.py
   ```

2. **Check what base service is available:**
   ```bash
   ls -la common/base_service.py
   ```

3. **Check imports in other services:**
   ```bash
   grep -r "from.*base_service import" services/
   grep -r "from.*base_service import" common/
   ```

### Possible Solutions

#### Option A: Create services/base_service.py
If the file is missing, create it:

```python
# services/base_service.py
from common.base_service import BaseService

__all__ = ['BaseService']
```

#### Option B: Update imports to use common.base_service
Update both files to import from common:

```python
# services/confidence_engine_service.py
from common.base_service import BaseService  # ✅ Use common module

class ConfidenceEngine(BaseService):
    pass
```

### Recommended Fix
**Option A** - Create `services/base_service.py` as a wrapper to maintain consistency with service module structure.

### Files to Update
1. `services/base_service.py` - Create this file
2. Or update imports in:
   - `services/confidence_engine_service.py`
   - `services/risk_management_service.py`

### Verification
After fix, run:
```bash
python -c "from services.confidence_engine_service import ConfidenceEngine; print('OK')"
python -c "from services.risk_management_service import RiskManagementService; print('OK')"
```

---

## CRITICAL ISSUE #3: Noise Filter Service - Missing services.config Module

### Affected Service
- `services/noise_filter/service.py`

### Error
```
No module named 'services.config'
```

### Root Cause
Noise filter service imports from `services.config` which doesn't exist.

### Current Code (Broken)
```python
# services/noise_filter/service.py
from services.config import NoiseFilterConfig  # ❌ Module not found
```

### Investigation Steps

1. **Check what config files exist:**
   ```bash
   ls -la services/noise_filter/
   ls -la config/
   ```

2. **Check imports in noise filter:**
   ```bash
   grep -r "from.*config import" services/noise_filter/
   ```

3. **Check other services for config pattern:**
   ```bash
   grep -r "from.*config import" services/ | head -5
   ```

### Possible Solutions

#### Option A: Use services/noise_filter/config.py
If config exists in noise_filter subdirectory:

```python
# services/noise_filter/service.py
from services.noise_filter.config import NoiseFilterConfig  # ✅ Correct path
```

#### Option B: Use config/default.yaml
If using YAML config:

```python
# services/noise_filter/service.py
import yaml
import os

config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config', 'default.yaml')
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)
```

### Recommended Fix
Check `services/noise_filter/config.py` and update import path accordingly.

### Files to Update
1. `services/noise_filter/service.py` - Fix import statement

### Verification
After fix, run:
```bash
python -c "from services.noise_filter.service import NoiseFilterService; print('OK')"
```

---

## CRITICAL ISSUE #4: Performance Tracking - Method Naming Mismatch

### Affected Service
- `services/performance_tracking_service.py`

### Error
```
Missing track_prediction method
```

### Root Cause
Service has `track_prediction_outcome()` but audit expects `track_prediction()`.

### Current Code
```python
class PerformanceTrackingService(BaseService):
    def track_prediction_outcome(self, prediction_id: int) -> PredictionOutcome | None:
        """Track outcome of a prediction."""
        pass
```

### Solutions

#### Option A: Add wrapper method
```python
class PerformanceTrackingService(BaseService):
    def track_prediction(self, prediction_id: int):
        """Wrapper for track_prediction_outcome."""
        return self.track_prediction_outcome(prediction_id)
    
    def track_prediction_outcome(self, prediction_id: int) -> PredictionOutcome | None:
        """Track outcome of a prediction."""
        pass
```

#### Option B: Rename method
```python
class PerformanceTrackingService(BaseService):
    def track_prediction(self, prediction_id: int) -> PredictionOutcome | None:
        """Track outcome of a prediction."""
        pass
```

### Recommended Fix
**Option A** - Add wrapper method to maintain backward compatibility.

### Files to Update
1. `services/performance_tracking_service.py` - Add wrapper method

### Verification
After fix, run:
```bash
python -c "from services.performance_tracking_service import PerformanceTrackingService; from common.database import get_db; db = next(get_db()); s = PerformanceTrackingService({}, db); print('track_prediction' in dir(s))"
```

---

## CRITICAL ISSUE #5: AI Analyzer - Method Naming Mismatch

### Affected Service
- `services/ai_analyzer_service.py`

### Error
```
Missing analyze method
```

### Root Cause
Service has `analyze_performance()` but audit expects `analyze()`.

### Current Code
```python
class AIAnalyzerService(BaseService):
    def analyze_performance(self, days: int = 7) -> AnalyzerReport | None:
        """Analyze system performance and generate report."""
        pass
```

### Solutions

#### Option A: Add wrapper method
```python
class AIAnalyzerService(BaseService):
    def analyze(self, days: int = 7):
        """Wrapper for analyze_performance."""
        return self.analyze_performance(days)
    
    def analyze_performance(self, days: int = 7) -> AnalyzerReport | None:
        """Analyze system performance and generate report."""
        pass
```

#### Option B: Rename method
```python
class AIAnalyzerService(BaseService):
    def analyze(self, days: int = 7) -> AnalyzerReport | None:
        """Analyze system performance and generate report."""
        pass
```

### Recommended Fix
**Option A** - Add wrapper method to maintain backward compatibility.

### Files to Update
1. `services/ai_analyzer_service.py` - Add wrapper method

### Verification
After fix, run:
```bash
python -c "from services.ai_analyzer_service import AIAnalyzerService; from common.database import get_db; db = next(get_db()); s = AIAnalyzerService({}, db); print('analyze' in dir(s))"
```

---

## CRITICAL ISSUE #6: Backtesting Service - Method Naming Mismatch

### Affected Service
- `services/backtesting_service.py`

### Error
```
Missing backtest method
```

### Root Cause
Service has `run_backtest()` but audit expects `backtest()`.

### Current Code
```python
class BacktestingService(BaseService):
    def run_backtest(self, symbol: str, start_date: datetime, end_date: datetime, 
                     weights: dict | None = None, name: str | None = None) -> BacktestResult | None:
        """Run backtest."""
        pass
```

### Solutions

#### Option A: Add wrapper method
```python
class BacktestingService(BaseService):
    def backtest(self, symbol: str, start_date: datetime, end_date: datetime, 
                 weights: dict | None = None, name: str | None = None):
        """Wrapper for run_backtest."""
        return self.run_backtest(symbol, start_date, end_date, weights, name)
    
    def run_backtest(self, symbol: str, start_date: datetime, end_date: datetime, 
                     weights: dict | None = None, name: str | None = None) -> BacktestResult | None:
        """Run backtest."""
        pass
```

#### Option B: Rename method
```python
class BacktestingService(BaseService):
    def backtest(self, symbol: str, start_date: datetime, end_date: datetime, 
                 weights: dict | None = None, name: str | None = None) -> BacktestResult | None:
        """Run backtest."""
        pass
```

### Recommended Fix
**Option A** - Add wrapper method to maintain backward compatibility.

### Files to Update
1. `services/backtesting_service.py` - Add wrapper method

### Verification
After fix, run:
```bash
python -c "from services.backtesting_service import BacktestingService; from common.database import get_db; db = next(get_db()); s = BacktestingService({}, db); print('backtest' in dir(s))"
```

---

## Fix Implementation Order

### Step 1: Fix Signal Services (5 minutes)
```bash
# Add datetime import to:
# - services/momentum_service.py
# - services/breakout_service.py
# - services/volume_anomaly_service.py
```

### Step 2: Fix Base Service Module (10 minutes)
```bash
# Create services/base_service.py or update imports
```

### Step 3: Fix Noise Filter Config (5 minutes)
```bash
# Update import in services/noise_filter/service.py
```

### Step 4: Fix Method Naming Mismatches (10 minutes)
```bash
# Add wrapper methods to:
# - services/performance_tracking_service.py
# - services/ai_analyzer_service.py
# - services/backtesting_service.py
```

### Step 5: Verify All Fixes (5 minutes)
```bash
python audit_services_v2.py
```

**Total Time: ~35 minutes**

---

## Testing After Fixes

### Unit Tests
```bash
python -m pytest services/ -v
```

### Import Tests
```bash
python -c "from services.momentum_service import MomentumService; print('✓ Momentum')"
python -c "from services.breakout_service import BreakoutService; print('✓ Breakout')"
python -c "from services.volume_anomaly_service import VolumeAnomalyService; print('✓ Volume')"
python -c "from services.confidence_engine_service import ConfidenceEngine; print('✓ Confidence')"
python -c "from services.risk_management_service import RiskManagementService; print('✓ Risk')"
python -c "from services.performance_tracking_service import PerformanceTrackingService; print('✓ Performance')"
python -c "from services.ai_analyzer_service import AIAnalyzerService; print('✓ AI')"
python -c "from services.backtesting_service import BacktestingService; print('✓ Backtest')"
python -c "from services.noise_filter.service import NoiseFilterService; print('✓ Noise')"
```

### Full Audit
```bash
python audit_services_v2.py
```

Expected output: **17/17 services passing (100%)**

---

## Prevention Measures

1. **Add pre-commit hooks** to validate imports
2. **Add CI/CD checks** to run audit on every commit
3. **Create service interface documentation** with required methods
4. **Add unit tests** for each service
5. **Create service template** for new services

---

## Summary

| Issue | Type | Severity | Fix Time | Status |
|-------|------|----------|----------|--------|
| Signal Services - datetime | Import | CRITICAL | 5 min | Ready |
| Confidence/Risk - base_service | Module | CRITICAL | 10 min | Ready |
| Noise Filter - config | Import | CRITICAL | 5 min | Ready |
| Performance Tracking - method | Naming | CRITICAL | 5 min | Ready |
| AI Analyzer - method | Naming | CRITICAL | 5 min | Ready |
| Backtesting - method | Naming | CRITICAL | 5 min | Ready |

**Total Fix Time: ~35 minutes**  
**Expected Result: 100% service health**

