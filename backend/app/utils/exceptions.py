class PatentAIException(Exception):
    """Base exception for all app-specific errors."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AIServiceError(PatentAIException):
    def __init__(self, message: str = "AI service request failed"):
        super().__init__(message, status_code=502)


class PatentIndexNotFoundError(PatentAIException):
    def __init__(self, message: str = "Patent index not built yet"):
        super().__init__(message, status_code=500)


class InvalidSearchQueryError(PatentAIException):
    def __init__(self, message: str = "Invalid search query"):
        super().__init__(message, status_code=400)
