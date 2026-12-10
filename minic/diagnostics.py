from dataclasses import dataclass

from .tokens import SourceSpan


@dataclass(frozen=True)
class Diagnostic:
    phase: str
    span: SourceSpan
    message: str