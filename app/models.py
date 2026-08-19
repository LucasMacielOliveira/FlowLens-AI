from datetime import datetime

from pydantic import BaseModel, Field


class OverviewMetrics(BaseModel):
    total_executions: int = Field(description="Quantidade total de execuções processadas.")
    successful_executions: int
    failed_executions: int
    success_rate: float
    average_duration_seconds: float
    most_used_automation: str
    highest_failure_automation: str | None


class AutomationMetrics(BaseModel):
    automation_name: str
    executions: int
    successes: int
    failures: int
    success_rate: float
    average_duration_seconds: float


class AnalysisResponse(BaseModel):
    source_file: str
    processed_at: datetime
    overview: OverviewMetrics
    automations: list[AutomationMetrics]
    insights: list[str]
    summary: str


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str

