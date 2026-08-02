"""API domain exception definitions and error handling helpers (Doc 09 §4).

Maps domain exceptions to HTTP status codes and standard ``ErrorResponse`` envelopes.
"""

from __future__ import annotations


class APIError(Exception):
    """Base class for custom API errors."""

    def __init__(self, message: str, code: str = "api_error") -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class ProfileNotFoundError(APIError):
    """Raised when an unknown profile_id is provided (404)."""

    def __init__(self, profile_id: str) -> None:
        super().__init__(f"Perfil '{profile_id}' não encontrado.", code="profile_not_found")
        self.profile_id = profile_id


class GraphUnavailableError(APIError):
    """Raised when Memgraph database connection fails (503)."""

    def __init__(self, detail: str = "Memgraph indisponível.") -> None:
        super().__init__(detail, code="graph_unavailable")


class IngestionAlreadyRunningError(APIError):
    """Raised when concurrent document indexing is attempted (409)."""

    def __init__(self) -> None:
        super().__init__(
            "Indexação de documentos já está em andamento.", code="indexing_in_progress"
        )


class RateLimitExceededError(APIError):
    """Raised when /ask rate limit is exceeded (429)."""

    def __init__(self) -> None:
        super().__init__(
            "Limite de requisições excedido. Tente novamente em breve.", code="rate_limit_exceeded"
        )
