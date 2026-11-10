"""Structural operation transport for producer-owned EDGAR clients.

The caller owns the transport and its lifetime. Discovery and invocation consult
its current catalog; this interface carries neither credentials nor cached grants.
"""

from collections.abc import Mapping
from typing import Protocol


class EdgarTransport(Protocol):
    def call(self, operation: str, arguments: Mapping[str, object]) -> object:
        """Invoke a producer operation and return its complete decoded result."""
        ...

    def search(self, query: str) -> list[dict[str, object]]:
        """Search the transport's current effective EDGAR catalog."""
        ...

    def describe(self, operation: str) -> dict[str, object]:
        """Describe an operation using the current effective catalog."""
        ...
