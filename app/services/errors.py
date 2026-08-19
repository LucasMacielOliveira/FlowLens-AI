class DataValidationError(ValueError):
    """Raised when an uploaded dataset cannot enter the analysis pipeline."""

    def __init__(self, message: str, details: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or []

