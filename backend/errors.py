"""Domain errors shared by backend services and HTTP routes."""


class BackendError(Exception):
    """Expected, safe-to-return backend failure."""

    def __init__(self, status_code: int, error_code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
