"""Explainability repository."""

from datetime import datetime, timedelta
from common.repository import BaseRepository
from services.explainability_models import AuditEntry


class ExplanationRepository(BaseRepository):
    """Repository for explanations and audit trails."""
    
    def insert_audit_entry(self, entry: AuditEntry) -> int:
        """Insert audit trail entry."""
        query = """
            INSERT INTO explainability_audit_trail
            (prediction_id, symbol, timestamp, decision, confidence,
             signals_json, weights_json, risk_validation_json, market_context_json,
             position_size, market_regime, regime_multiplier, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """
        
        import json
        
        signals_json = json.dumps({
            k: v.dict() for k, v in entry.signals.items()
        })
        weights_json = json.dumps(entry.weights.dict())
        risk_json = json.dumps(entry.risk_validation)
        context_json = json.dumps({
            'regime': entry.market_regime,
            'multiplier': entry.regime_multiplier
        })
        
        result = self.db.execute(query, (
            entry.prediction_id,
            entry.symbol,
            entry.timestamp,
            entry.decision,
            entry.confidence,
            signals_json,
            weights_json,
            risk_json,
            context_json,
            entry.position_size,
            entry.market_regime,
            entry.regime_multiplier,
            datetime.utcnow()
        ))
        
        return result[0][0] if result else None
    
    def update_audit_entry_outcome(
        self,
        prediction_id: str,
        outcome: str,
        actual_return: float
    ) -> bool:
        """Update audit entry with outcome."""
        query = """
            UPDATE explainability_audit_trail
            SET outcome = %s, outcome_timestamp = %s, actual_return = %s
            WHERE prediction_id = %s
        """
        
        try:
            self.db.execute(query, (
                outcome,
                datetime.utcnow(),
                actual_return,
                prediction_id
            ))
            return True
        except:
            return False
    
    def get_audit_entry(self, prediction_id: str) -> dict | None:
        """Get audit entry by prediction ID."""
        query = """
            SELECT id, prediction_id, symbol, timestamp, decision, confidence,
                   signals_json, weights_json, risk_validation_json, market_context_json,
                   position_size, market_regime, regime_multiplier,
                   outcome, outcome_timestamp, actual_return
            FROM explainability_audit_trail
            WHERE prediction_id = %s
        """
        
        result = self.db.execute(query, (prediction_id,))
        
        if result:
            return {
                'id': result[0][0],
                'prediction_id': result[0][1],
                'symbol': result[0][2],
                'timestamp': result[0][3],
                'decision': result[0][4],
                'confidence': result[0][5],
                'signals_json': result[0][6],
                'weights_json': result[0][7],
                'risk_validation_json': result[0][8],
                'market_context_json': result[0][9],
                'position_size': result[0][10],
                'market_regime': result[0][11],
                'regime_multiplier': result[0][12],
                'outcome': result[0][13],
                'outcome_timestamp': result[0][14],
                'actual_return': result[0][15]
            }
        
        return None
    
    def get_audit_entries_by_symbol(self, symbol: str, days: int = 7) -> list[dict]:
        """Get audit entries for symbol."""
        query = """
            SELECT id, prediction_id, symbol, timestamp, decision, confidence,
                   outcome, actual_return
            FROM explainability_audit_trail
            WHERE symbol = %s AND timestamp >= %s
            ORDER BY timestamp DESC
        """
        
        result = self.db.execute(query, (
            symbol,
            datetime.utcnow() - timedelta(days=days)
        ))
        
        if result:
            return [
                {
                    'id': r[0],
                    'prediction_id': r[1],
                    'symbol': r[2],
                    'timestamp': r[3],
                    'decision': r[4],
                    'confidence': r[5],
                    'outcome': r[6],
                    'actual_return': r[7]
                }
                for r in result
            ]
        
        return []
    
    def get_audit_entries_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> list[dict]:
        """Get audit entries in date range."""
        query = """
            SELECT id, prediction_id, symbol, timestamp, decision, confidence,
                   outcome, actual_return
            FROM explainability_audit_trail
            WHERE timestamp >= %s AND timestamp <= %s
            ORDER BY timestamp DESC
        """
        
        result = self.db.execute(query, (start_date, end_date))
        
        if result:
            return [
                {
                    'id': r[0],
                    'prediction_id': r[1],
                    'symbol': r[2],
                    'timestamp': r[3],
                    'decision': r[4],
                    'confidence': r[5],
                    'outcome': r[6],
                    'actual_return': r[7]
                }
                for r in result
            ]
        
        return []
    
    def get_current_weights(self) -> dict | None:
        """Get current signal weights."""
        query = """
            SELECT breakout_weight, momentum_weight, volume_weight, created_at, version
            FROM signal_weights
            WHERE is_active = true
            ORDER BY created_at DESC
            LIMIT 1
        """
        
        result = self.db.execute(query)
        
        if result:
            return {
                'breakout_weight': result[0][0],
                'momentum_weight': result[0][1],
                'volume_weight': result[0][2],
                'timestamp': result[0][3],
                'version': result[0][4]
            }
        
        return None
    
    def get_weight_history(self, days: int = 30, signal_type: str | None = None) -> list[dict]:
        """Get weight history."""
        if signal_type:
            query = """
                SELECT created_at, breakout_weight, momentum_weight, volume_weight, version
                FROM signal_weights
                WHERE created_at >= %s
                ORDER BY created_at DESC
            """
            result = self.db.execute(query, (
                datetime.utcnow() - timedelta(days=days),
            ))
        else:
            query = """
                SELECT created_at, breakout_weight, momentum_weight, volume_weight, version
                FROM signal_weights
                WHERE created_at >= %s
                ORDER BY created_at DESC
            """
            result = self.db.execute(query, (
                datetime.utcnow() - timedelta(days=days),
            ))
        
        if result:
            return [
                {
                    'timestamp': r[0],
                    'breakout_weight': r[1],
                    'momentum_weight': r[2],
                    'volume_weight': r[3],
                    'version': r[4]
                }
                for r in result
            ]
        
        return []
    
    def get_signal_data(self, prediction_id: str) -> dict | None:
        """Get signal data for prediction."""
        query = """
            SELECT signal_type, strength, metadata
            FROM signals
            WHERE prediction_id = %s
        """
        
        result = self.db.execute(query, (prediction_id,))
        
        if result:
            return {
                'signals': [
                    {
                        'signal_type': r[0],
                        'strength': r[1],
                        'metadata': r[2]
                    }
                    for r in result
                ]
            }
        
        return None
    
    def health_check(self) -> bool:
        """Check repository health."""
        try:
            query = "SELECT 1"
            result = self.db.execute(query)
            return result is not None
        except:
            return False
