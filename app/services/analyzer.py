from datetime import UTC, datetime

import pandas as pd

from app.models import AnalysisResponse, AutomationMetrics, OverviewMetrics
from app.services.errors import DataValidationError

REQUIRED_COLUMNS = {
    "automation_name",
    "executed_by",
    "executed_at",
    "duration_seconds",
    "status",
}

STATUS_ALIASES = {
    "success": "success",
    "sucesso": "success",
    "ok": "success",
    "completed": "success",
    "error": "error",
    "erro": "error",
    "falha": "error",
    "failed": "error",
}


def analyze_executions(
    dataframe: pd.DataFrame,
    source_file: str,
) -> AnalysisResponse:
    cleaned = _validate_and_clean(dataframe)
    metrics = _build_automation_metrics(cleaned)

    total = len(cleaned)
    successes = int((cleaned["status"] == "success").sum())
    failures = total - successes
    success_rate = _percentage(successes, total)
    average_duration = round(float(cleaned["duration_seconds"].mean()), 2)

    most_used = sorted(
        metrics,
        key=lambda item: (-item.executions, item.automation_name.casefold()),
    )[0].automation_name

    automations_with_failures = [item for item in metrics if item.failures > 0]
    highest_failure = (
        sorted(
            automations_with_failures,
            key=lambda item: (
                -(item.failures / item.executions),
                -item.failures,
                item.automation_name.casefold(),
            ),
        )[0].automation_name
        if automations_with_failures
        else None
    )

    overview = OverviewMetrics(
        total_executions=total,
        successful_executions=successes,
        failed_executions=failures,
        success_rate=success_rate,
        average_duration_seconds=average_duration,
        most_used_automation=most_used,
        highest_failure_automation=highest_failure,
    )

    insights = _build_insights(overview, metrics)

    return AnalysisResponse(
        source_file=source_file,
        processed_at=datetime.now(UTC),
        overview=overview,
        automations=metrics,
        insights=insights,
        summary=_build_summary(overview),
    )


def _validate_and_clean(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty:
        raise DataValidationError("A planilha não possui execuções para analisar.")

    cleaned = dataframe.copy()
    cleaned.columns = [str(column).strip().lower() for column in cleaned.columns]

    missing_columns = sorted(REQUIRED_COLUMNS - set(cleaned.columns))
    if missing_columns:
        raise DataValidationError(
            "A estrutura da planilha é inválida.",
            [f"Colunas obrigatórias ausentes: {', '.join(missing_columns)}."],
        )

    if "error_message" not in cleaned.columns:
        cleaned["error_message"] = ""

    cleaned = cleaned[
        [
            "automation_name",
            "executed_by",
            "executed_at",
            "duration_seconds",
            "status",
            "error_message",
        ]
    ]

    cleaned["automation_name"] = cleaned["automation_name"].astype("string").str.strip()
    cleaned["executed_by"] = cleaned["executed_by"].astype("string").str.strip()
    cleaned["status"] = (
        cleaned["status"].astype("string").str.strip().str.casefold().map(STATUS_ALIASES)
    )
    cleaned["duration_seconds"] = pd.to_numeric(cleaned["duration_seconds"], errors="coerce")
    cleaned["executed_at"] = pd.to_datetime(cleaned["executed_at"], errors="coerce", utc=True)

    row_errors: list[str] = []
    for index, row in cleaned.iterrows():
        spreadsheet_row = int(index) + 2 if isinstance(index, int) else str(index)
        problems: list[str] = []

        if pd.isna(row["automation_name"]) or not str(row["automation_name"]).strip():
            problems.append("automation_name vazio")
        if pd.isna(row["executed_by"]) or not str(row["executed_by"]).strip():
            problems.append("executed_by vazio")
        if pd.isna(row["executed_at"]):
            problems.append("executed_at inválido")
        if pd.isna(row["duration_seconds"]) or float(row["duration_seconds"]) < 0:
            problems.append("duration_seconds inválido")
        if pd.isna(row["status"]):
            problems.append("status deve representar sucesso ou erro")

        if problems:
            row_errors.append(f"Linha {spreadsheet_row}: {', '.join(problems)}.")

    if row_errors:
        raise DataValidationError(
            "Foram encontrados dados inválidos.",
            row_errors[:10],
        )

    return cleaned


def _build_automation_metrics(dataframe: pd.DataFrame) -> list[AutomationMetrics]:
    metrics: list[AutomationMetrics] = []

    for automation_name, group in dataframe.groupby("automation_name", sort=True):
        executions = len(group)
        successes = int((group["status"] == "success").sum())
        failures = executions - successes

        metrics.append(
            AutomationMetrics(
                automation_name=str(automation_name),
                executions=executions,
                successes=successes,
                failures=failures,
                success_rate=_percentage(successes, executions),
                average_duration_seconds=round(float(group["duration_seconds"].mean()), 2),
            )
        )

    return sorted(metrics, key=lambda item: (-item.executions, item.automation_name.casefold()))


def _build_insights(
    overview: OverviewMetrics,
    metrics: list[AutomationMetrics],
) -> list[str]:
    insights: list[str] = []

    if overview.failed_executions == 0:
        insights.append("Todas as execuções foram concluídas com sucesso no período analisado.")
    else:
        insights.append(
            f"{overview.failed_executions} execução(ões) apresentou(aram) falha; "
            f"{overview.highest_failure_automation} possui a maior taxa de falhas."
        )

    slowest = max(metrics, key=lambda item: item.average_duration_seconds)
    insights.append(
        f"{slowest.automation_name} apresentou o maior tempo médio: "
        f"{slowest.average_duration_seconds:.2f} segundos."
    )

    if overview.success_rate < 90:
        insights.append(
            "A taxa geral de sucesso está abaixo de 90%; vale priorizar a investigação dos erros."
        )
    else:
        insights.append("A taxa geral de sucesso está em um patamar igual ou superior a 90%.")

    return insights


def _build_summary(overview: OverviewMetrics) -> str:
    failure_text = (
        f"A automação mais crítica foi {overview.highest_failure_automation}."
        if overview.highest_failure_automation
        else "Nenhuma falha foi encontrada."
    )
    return (
        f"Foram analisadas {overview.total_executions} execuções, com taxa de sucesso de "
        f"{overview.success_rate:.2f}%. A automação mais utilizada foi "
        f"{overview.most_used_automation}. {failure_text}"
    )


def _percentage(part: int, total: int) -> float:
    return round((part / total) * 100, 2) if total else 0.0

