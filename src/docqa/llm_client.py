"""Talk to the LLM and record tokens, cost and latency for every call.

The client depends on a small "backend" interface rather than on the Anthropic
SDK directly. The real backend calls the API; tests use FakeBackend, which
replays scripted responses, so tests are free, fast and never touch the network.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Protocol

from docqa.config import LLMSettings, get_api_key


@dataclass
class ToolCall:
    id: str
    name: str
    input: dict[str, Any]


@dataclass
class TextBlock:
    text: str


@dataclass
class LLMResponse:
    """The parts of a model reply the checker needs, independent of any SDK."""

    blocks: list[ToolCall | TextBlock]
    stop_reason: str
    input_tokens: int
    output_tokens: int

    @property
    def tool_calls(self) -> list[ToolCall]:
        return [block for block in self.blocks if isinstance(block, ToolCall)]


@dataclass
class CallRecord:
    skill: str
    input_tokens: int
    output_tokens: int
    latency_seconds: float
    cost_usd: float


class Backend(Protocol):
    def create(self, *, system: str, messages: list[dict], tools: list[dict],
               max_tokens: int) -> LLMResponse: ...


class AnthropicBackend:
    def __init__(self, model: str, api_key: str, timeout: float):
        import anthropic  # imported here so tests never need a key or network

        # max_retries=0: retries are our own job (Phase 4), so we can log them.
        self.client = anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=0)
        self.model = model

    def create(self, *, system, messages, tools, max_tokens) -> LLMResponse:
        message = self.client.messages.create(
            model=self.model,
            system=system,
            messages=messages,
            tools=tools,
            tool_choice={"type": "any"},  # the model must call a tool, never reply in free text
            max_tokens=max_tokens,
        )
        blocks: list[ToolCall | TextBlock] = []
        for block in message.content:
            if block.type == "tool_use":
                blocks.append(ToolCall(id=block.id, name=block.name, input=dict(block.input)))
            elif block.type == "text":
                blocks.append(TextBlock(text=block.text))
        return LLMResponse(
            blocks=blocks,
            stop_reason=message.stop_reason or "",
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,
        )


class FakeBackend:
    """Replays scripted responses in order and keeps every request for inspection."""

    def __init__(self, responses: list[LLMResponse]):
        self.responses = list(responses)
        self.requests: list[dict] = []

    def create(self, *, system, messages, tools, max_tokens) -> LLMResponse:
        self.requests.append({"system": system, "messages": [dict(m) for m in messages],
                              "tools": tools, "max_tokens": max_tokens})
        if not self.responses:
            raise RuntimeError("FakeBackend ran out of scripted responses")
        return self.responses.pop(0)


@dataclass
class LLMClient:
    backend: Backend
    settings: LLMSettings
    calls: list[CallRecord] = field(default_factory=list)

    @classmethod
    def from_settings(cls, settings: LLMSettings) -> "LLMClient":
        backend = AnthropicBackend(settings.model, get_api_key(), settings.timeout_seconds)
        return cls(backend=backend, settings=settings)

    def cost(self, input_tokens: int, output_tokens: int) -> float:
        return (input_tokens * self.settings.input_price_per_mtok
                + output_tokens * self.settings.output_price_per_mtok) / 1_000_000

    def call(self, skill: str, *, system: str, messages: list[dict], tools: list[dict]) -> LLMResponse:
        start = time.perf_counter()
        response = self.backend.create(system=system, messages=messages, tools=tools,
                                       max_tokens=self.settings.max_tokens)
        self.calls.append(CallRecord(
            skill=skill,
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
            latency_seconds=time.perf_counter() - start,
            cost_usd=self.cost(response.input_tokens, response.output_tokens),
        ))
        return response

    @property
    def total_cost(self) -> float:
        return sum(call.cost_usd for call in self.calls)
