"""Command and query handler contracts shared by every module.

A command changes state and a query only reads it. Each message is a frozen
dataclass handled by exactly one handler, which modules wire explicitly
instead of dispatching through a bus. Handlers satisfy these protocols
structurally, so cross-module dependencies can be typed by message and result
without importing the concrete handler class.
"""

from typing import Protocol


class CommandHandler[C, R](Protocol):
    def handle(self, command: C, /) -> R: ...


class QueryHandler[Q, R](Protocol):
    def handle(self, query: Q, /) -> R: ...
