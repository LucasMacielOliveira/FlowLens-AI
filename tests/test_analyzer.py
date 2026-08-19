import pandas as pd
import pytest

from app.services.analyzer import analyze_executions
from app.services.errors import DataValidationError


def valid_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "automation_name": "Cadastro",
                "executed_by": "ana",
                "executed_at": "2026-08-01T10:00:00-03:00",
                "duration_seconds": 10,
                "status": "success",
                "error_message": "",
            },
            {
                "automation_name": "Cadastro",
                "executed_by": "bia",
                "executed_at": "2026-08-01T11:00:00-03:00",
                "duration_seconds": 20,
                "status": "error",
                "error_message": "CPF ausente",
            },
            {
                "automation_name": "Relatório",
                "executed_by": "ana",
                "executed_at": "2026-08-01T12:00:00-03:00",
                "duration_seconds": 30,
                "status": "sucesso",
                "error_message": "",
            },
        ]
    )


def test_analyze_executions_builds_expected_metrics() -> None:
    result = analyze_executions(valid_dataframe(), "execucoes.csv")

    assert result.overview.total_executions == 3
    assert result.overview.successful_executions == 2
    assert result.overview.failed_executions == 1
    assert result.overview.success_rate == 66.67
    assert result.overview.average_duration_seconds == 20.0
    assert result.overview.most_used_automation == "Cadastro"
    assert result.overview.highest_failure_automation == "Cadastro"
    assert result.automations[0].executions == 2


def test_analyze_executions_rejects_missing_columns() -> None:
    dataframe = valid_dataframe().drop(columns=["status"])

    with pytest.raises(DataValidationError) as exception:
        analyze_executions(dataframe, "execucoes.csv")

    assert "status" in exception.value.details[0]


def test_analyze_executions_rejects_invalid_rows() -> None:
    dataframe = valid_dataframe()
    dataframe.loc[0, "duration_seconds"] = -1

    with pytest.raises(DataValidationError) as exception:
        analyze_executions(dataframe, "execucoes.csv")

    assert "Linha 2" in exception.value.details[0]
    assert "duration_seconds" in exception.value.details[0]

