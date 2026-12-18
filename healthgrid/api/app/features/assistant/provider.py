"""The provider seam. One method, so swapping providers is a config change.

Compliance: `template` makes no outbound call, so it needs no provider approval.
Any hosted provider is opt-in, behind this interface, and off by default.
"""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Answer:
    text: str
    facility_ids: list[str]
    provider: str
    not_recorded: bool = False


class AnswerProvider(Protocol):
    name: str

    def answer(self, question: str, facts: list[dict], lang: str) -> Answer: ...


def build_provider(name: str) -> AnswerProvider:
    from .template import TemplateProvider

    if name == "template":
        return TemplateProvider()
    raise ValueError(f"Provider {name!r} is not enabled. Only 'template' is approved today.")
