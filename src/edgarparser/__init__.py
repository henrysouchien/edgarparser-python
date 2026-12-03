"""Python SDK for the hosted EdgarParser API."""

from .client import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, EdgarClient
from .errors import (
    EdgarAPIError,
    EdgarAuthError,
    EdgarError,
    EdgarNotFoundError,
    EdgarRateLimitError,
    EdgarTimeoutError,
    EdgarTransportError,
    EdgarValidationError,
)
from .transport import EdgarTransport
from . import models

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT",
    "EdgarAPIError",
    "EdgarAuthError",
    "EdgarClient",
    "EdgarError",
    "EdgarNotFoundError",
    "EdgarRateLimitError",
    "EdgarTimeoutError",
    "EdgarTransportError",
    "EdgarValidationError",
    "EdgarTransport",
    "models",
    "__version__",
]

__version__ = "0.3.2"
