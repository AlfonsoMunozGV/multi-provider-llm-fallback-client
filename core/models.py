from dataclasses import dataclass


@dataclass
class LLMResponse:
    text: str
    stop_reason: str | None
    tokens: int
    model: str
    destination: str