"""Explainability service."""

from datetime import datetime
from common.base_service import BaseService
from services.explainability_models import (
    SignalContribution, CurrentWeights, DecisionExplanation,
    ThresholdExplanation, AuditEntry, FullExplanation, UIExplanation,
    IndicatorBreakdown
)
from services.explainability_repository import ExplanationRepository


class SignalExplainer:
    """Explains signal contributions."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def explain_signal_contribution(
        self,
        signal_type: str,
        raw_strength: float,
        weight: float,
        indicators: dict
    ) -> SignalContribution:
        """Explain signal contribution."""
        weighted = raw_strength * weight
        
        # Generate reasoning
        if raw_strength > 0.7:
            strength_desc = "strong"
        elif raw_strength > 0.5:
            strength_desc = "moderate"
        else:
            strength_desc = "weak"
        
        reasoning = f"{signal_type.title()} signal is {strength_desc} ({raw_strength:.2f})"
        
        # Build indicators
        indicator_list = []
        for name, value in indicators.items():
            indicator_list.append(IndicatorBreakdown(
                name=name,
                value=value.get('value', 0),
                threshold=value.get('threshold', 0),
                status=value.get('status', 'neutral')
            ))
        
        return SignalContribution(
            signal_type=signal_type,
            raw_strength=raw_strength,
            weight=weight,
            weighted_contribution=weighted,
            reasoning=reasoning,
            indicators_used=indicator_list
        )


class WeightExplainer:
    """Explains weight values and history."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def get_weight_confidence(
        self,
        signal_type: str,
        samples: int
    ) -> float:
        """Calculate weight confidence."""
        min_samples = self.config.get('min_samples_for_confidence', 30)
        return min(samples / min_samples, 1.0)


class DecisionExplainer:
    """Explains decisions."""
    
    def __init__(self, config: dict):
        self.config = config
    
    def explain_decision(
        self,
        final_score: float,
        signals: list[SignalContribution],
        weights: CurrentWeights,
        market_regime: str,
        regime_multiplier: float
    ) -> DecisionExplanation:
        """Explain decision."""
        buy_threshold = self.config.get('buy_threshold', 0.65)
        sell_threshold = self.config.get('sell_threshold', 0.35)
        
        # Determine decision
        if final_score > buy_threshold:
            decision = "BUY"
        elif final_score < sell_threshold:
            decision = "SELL"
        else:
            decision = "HOLD"
        
        # Signal summary
        signal_summary = ", ".join([
            f"{s.signal_type}: {s.raw_strength:.2f}"
            for s in signals
        ])
        
        # Risk factors
        risk_factors = []
        if regime_multiplier < 1.0:
            risk_factors.append("Market regime not aligned")
        if final_score < 0.6 and decision == "BUY":
            risk_factors.append("Confidence below 60%")
        
        # Reasoning
        reasoning = f"Decision: {decision}\n"
        reasoning += f"Score: {final_score:.2f}\n"
        reasoning += f"Signals: {signal_summary}\n"
        reasoning += f"Regime: {market_regime} (multiplier: {regime_multiplier:.2f}x)"
        
        return DecisionExplanation(
            decision=decision,
            confidence=final_score,
            reasoning=reasoning,
            signal_summary=signal_summary,
            risk_factors=risk_factors,
            market_context=f"{market_regime} market"
        )
    
    def explain_decision_threshold(
        self,
        final_score: float,
        config: dict
    ) -> ThresholdExplanation:
        """Explain decision threshold."""
        buy_threshold = config.get('buy_threshold', 0.65)
        sell_threshold = config.get('sell_threshold', 0.35)
        hold_zone = (sell_threshold, buy_threshold)
        
        # Calculate margin
        if final_score > buy_threshold:
            margin = final_score - buy_threshold
        elif final_score < sell_threshold:
            margin = sell_threshold - final_score
        else:
            margin = min(
                final_score - sell_threshold,
                buy_threshold - final_score
            )
        
        return ThresholdExplanation(
            final_score=final_score,
            buy_threshold=buy_threshold,
            sell_threshold=sell_threshold,
            hold_zone=hold_zone,
            decision_margin=margin
        )
    
    def generate_plain_english(
        self,
        decision: str,
        confidence: float,
        signals: list[SignalContribution],
        market_regime: str,
        risk_factors: list[str]
    ) -> str:
        """Generate plain English explanation."""
        lines = []
        
        lines.append(f"DECISION: {decision} (confidence: {confidence:.0%})")
        lines.append("")
        lines.append("SIGNAL ANALYSIS:")
        
        for signal in signals:
            lines.append(f"- {signal.signal_type.title()}: {signal.raw_strength:.2f}")
            lines.append(f"  {signal.reasoning}")
        
        lines.append("")
        lines.append(f"MARKET CONTEXT: {market_regime}")
        
        if risk_factors:
            lines.append("")
            lines.append("RISK FACTORS:")
            for factor in risk_factors:
                lines.append(f"- {factor}")
        
        return "\n".join(lines)


class AuditTrailLogger:
    """Logs audit trails."""
    
    def __init__(self, repo: ExplanationRepository):
        self.repo = repo
    
    def log_decision(
        self,
        prediction_id: str,
        symbol: str,
        decision: str,
        confidence: float,
        signals: dict,
        weights: CurrentWeights,
        risk_validation: dict,
        position_size: float,
        market_regime: str,
        regime_multiplier: float
    ) -> AuditEntry:
        """Log decision to audit trail."""
        entry = AuditEntry(
            prediction_id=prediction_id,
            symbol=symbol,
            timestamp=datetime.utcnow(),
            decision=decision,
            confidence=confidence,
            signals=signals,
            weights=weights,
            weight_version=weights.version,
            risk_validation=risk_validation,
            position_size=position_size,
            market_regime=market_regime,
            regime_multiplier=regime_multiplier
        )
        
        entry_id = self.repo.insert_audit_entry(entry)
        entry.id = entry_id
        
        return entry
    
    def update_outcome(
        self,
        prediction_id: str,
        outcome: str,
        actual_return: float
    ) -> bool:
        """Update outcome."""
        return self.repo.update_audit_entry_outcome(
            prediction_id,
            outcome,
            actual_return
        )


class ExplainabilityService(BaseService):
    """Explainability layer service."""
    
    def __init__(self, config: dict, db):
        super().__init__(config, db)
        self.repo = ExplanationRepository(db)
        
        self.signal_explainer = SignalExplainer(config)
        self.weight_explainer = WeightExplainer(config)
        self.decision_explainer = DecisionExplainer(config)
        self.audit_logger = AuditTrailLogger(self.repo)
    
    def explain_prediction(
        self,
        prediction_id: str,
        symbol: str,
        decision: str,
        confidence: float,
        signals: dict,
        weights: CurrentWeights,
        risk_validation: dict,
        position_size: float,
        market_regime: str,
        regime_multiplier: float
    ) -> FullExplanation | None:
        """Generate full explanation."""
        try:
            self.metrics.increment("explain_attempts")
            
            # Build signal contributions
            signal_contributions = []
            for signal_type, signal_data in signals.items():
                contribution = self.signal_explainer.explain_signal_contribution(
                    signal_type=signal_type,
                    raw_strength=signal_data.get('strength', 0),
                    weight=signal_data.get('weight', 0),
                    indicators=signal_data.get('indicators', {})
                )
                signal_contributions.append(contribution)
            
            # Explain decision
            decision_explanation = self.decision_explainer.explain_decision(
                final_score=confidence,
                signals=signal_contributions,
                weights=weights,
                market_regime=market_regime,
                regime_multiplier=regime_multiplier
            )
            
            # Generate plain English
            plain_english = self.decision_explainer.generate_plain_english(
                decision=decision,
                confidence=confidence,
                signals=signal_contributions,
                market_regime=market_regime,
                risk_factors=decision_explanation.risk_factors
            )
            
            # Log to audit trail
            audit_entry = self.audit_logger.log_decision(
                prediction_id=prediction_id,
                symbol=symbol,
                decision=decision,
                confidence=confidence,
                signals={s.signal_type: s for s in signal_contributions},
                weights=weights,
                risk_validation=risk_validation,
                position_size=position_size,
                market_regime=market_regime,
                regime_multiplier=regime_multiplier
            )
            
            # Create full explanation
            explanation = FullExplanation(
                decision=decision,
                confidence=confidence,
                signal_contributions=signal_contributions,
                weights_used=weights,
                decision_reasoning=decision_explanation.reasoning,
                plain_english=plain_english,
                audit_entry=audit_entry
            )
            
            self.metrics.increment("explain_success")
            self.logger.info("Explanation generated", extra={
                "prediction_id": prediction_id,
                "symbol": symbol,
                "decision": decision
            })
            
            return explanation
            
        except Exception as e:
            self.logger.error("Explanation generation failed", extra={
                "prediction_id": prediction_id,
                "error": str(e)
            })
            self.metrics.increment("explain_errors")
            return None
    
    def get_explanation_for_ui(
        self,
        prediction_id: str
    ) -> UIExplanation | None:
        """Get UI-formatted explanation."""
        try:
            audit_entry = self.repo.get_audit_entry(prediction_id)
            if not audit_entry:
                return None
            
            import json
            signals_data = json.loads(audit_entry['signals_json'])
            
            # Build signal breakdown
            signal_breakdown = []
            for signal_type, signal_data in signals_data.items():
                signal_breakdown.append({
                    'type': signal_type,
                    'strength': signal_data['raw_strength'],
                    'weight': signal_data['weight'],
                    'contribution': signal_data['weighted_contribution']
                })
            
            return UIExplanation(
                decision=audit_entry['decision'],
                confidence=audit_entry['confidence'],
                confidence_bar=audit_entry['confidence'] * 100,
                signal_breakdown=signal_breakdown,
                reasoning_summary=f"{audit_entry['decision']} signal",
                detailed_reasoning=f"Confidence: {audit_entry['confidence']:.0%}",
                risk_summary=f"Position: {audit_entry['position_size']:.2%}",
                market_context=audit_entry['market_regime'],
                timestamp=audit_entry['timestamp']
            )
            
        except Exception as e:
            self.logger.error("UI explanation failed", extra={"error": str(e)})
            return None
    
    def update_prediction_outcome(
        self,
        prediction_id: str,
        outcome: str,
        actual_return: float
    ) -> bool:
        """Update prediction outcome."""
        try:
            return self.audit_logger.update_outcome(
                prediction_id,
                outcome,
                actual_return
            )
        except Exception as e:
            self.logger.error("Outcome update failed", extra={"error": str(e)})
            return False
    
    def get_audit_trail(self, prediction_id: str) -> AuditEntry | None:
        """Get audit trail entry."""
        try:
            entry = self.repo.get_audit_entry(prediction_id)
            if entry:
                return entry
            return None
        except Exception as e:
            self.logger.error("Audit trail retrieval failed", extra={"error": str(e)})
            return None
    
    def health_check(self) -> bool:
        """Check service health."""
        try:
            return self.repo.health_check()
        except:
            return False
    
    def get_metrics(self) -> dict:
        """Get service metrics."""
        return {
            'explain_attempts': self.metrics.get('explain_attempts', 0),
            'explain_success': self.metrics.get('explain_success', 0),
            'explain_errors': self.metrics.get('explain_errors', 0)
        }
