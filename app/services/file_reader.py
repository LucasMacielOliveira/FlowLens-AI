from io import BytesIO
from pathlib import Path

import pandas as pd

from app.services.errors import DataValidationError

SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}


def read_execution_file(filename: str, content: bytes) -> pd.DataFrame:
    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise DataValidationError(
            "Formato de arquivo não suportado.",
            ["Envie um arquivo CSV ou XLSX."],
        )

    if not content:
        raise DataValidationError("O arquivo enviado está vazio.")

    try:
        if extension == ".csv":
            return pd.read_csv(BytesIO(content))
        return pd.read_excel(BytesIO(content), engine="openpyxl")
    except (pd.errors.ParserError, UnicodeDecodeError, ValueError) as exc:
        raise DataValidationError(
            "Não foi possível ler o arquivo.",
            ["Verifique se ele está íntegro e utiliza uma estrutura tabular válida."],
        ) from exc

