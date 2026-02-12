from pydantic import BaseModel, Field
from typing import List
from datetime import datetime
from enum import Enum


class StatusEnum(str, Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"


class TrendEnum(str, Enum):
    UP = "up"
    STABLE = "stable"
    DOWN = "down"


class SystemStatus(BaseModel):
    status: StatusEnum
    services_online: int
    uptime_percent: float = Field(ge=0, le=100)
    latency_ms: float


class Performance(BaseModel):
    win_rate: float = Field(ge=0, le=1)
    profit_factor: float
    sharpe_ratio: float
    max_drawdown: float = Field(ge=0, le=1)


class RiskAssessment(BaseModel):
    daily_loss_percent: float = Field(ge=0, le=100)
    daily_loss_limit: float = Field(ge=0, le=100)
    risk_status: StatusEnum
    approval_rate: float = Field(ge=0, le=1)
    rejection_rate: float = Field(ge=0, le=1)


class SignalMetric(BaseModel):
    weight: float = Field(ge=0, le=1)
    win_rate: float = Field(ge=0, le=1)
    trend: TrendEnum
    strength_avg: float = Field(ge=0, le=1)


class SignalAnalysis(BaseModel):
    breakout: SignalMetric
    momentum: SignalMetric
    volume: SignalMetric


class DataPipeline(BaseModel):
    ingestion_rate: float
    filter_ratio: float = Field(ge=0, le=1)
    signal_rate: float
    prediction_rate: float


class LearningStatus(BaseModel):
    weights_updated: bool
    performance_change_percent: float
    rollback_events: int
    trend: TrendEnum
    last_update: datetime


class Insight(BaseModel):
    category: str
    title: str
    description: str
    recommendation: str
    priority: str


class AnalysisDashboard(BaseModel):
    timestamp: datetime
    system_status: SystemStatus
    performance_24h: Performance
    risk_assessment: RiskAssessment
    signal_analysis: SignalAnalysis
    data_pipeline: DataPipeline
    learning_engine: LearningStatus
    insights: List[Insight]
