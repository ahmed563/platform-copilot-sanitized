from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Protocol


logger = logging.getLogger(__name__)


class PlannerClient(Protocol):
    async def ainvoke_json(self, prompt: str, schema: Any, config: dict[str, Any] | None = None) -> Any:
        ...


@dataclass(slots=True)
class SampleSettings:
    platform_copilot_provider: str = "openai"
    anthropic_api_key: str | None = None
    anthropic_base_url: str | None = None
    platform_copilot_model: str = "claude-3-5-sonnet"
    platform_copilot_max_output_tokens: int = 600
    platform_copilot_temperature: float = 0.1


@dataclass(slots=True)
class CallablePlannerClient:
    call_fn: Callable[[str], Any]

    async def ainvoke_json(self, prompt: str, schema: Any, config: dict[str, Any] | None = None) -> Any:
        return await self.call_fn(prompt)


def get_planner_client(
    settings: SampleSettings,
    *,
    default_client: PlannerClient,
    anthropic_sdk: Any | None = None,
) -> PlannerClient:
    provider = (settings.platform_copilot_provider or "openai").strip().lower()
    if provider == "claude":
        claude_client = build_claude_client(settings, anthropic_sdk=anthropic_sdk)
        if claude_client is not None:
            return claude_client
    return default_client


def build_claude_client(
    settings: SampleSettings,
    *,
    anthropic_sdk: Any | None,
) -> PlannerClient | None:
    if anthropic_sdk is None:
        logger.warning("[CopilotSample] Anthropic SDK not installed, falling back to default planner")
        return None
    if not settings.anthropic_api_key:
        logger.warning("[CopilotSample] ANTHROPIC_API_KEY missing, falling back to default planner")
        return None

    client = anthropic_sdk(
        api_key=settings.anthropic_api_key,
        base_url=settings.anthropic_base_url or None,
    )

    async def _call(prompt: str) -> Any:
        logger.info("[CopilotSample] Using Claude planner model=%s", settings.platform_copilot_model)
        response = await client.messages.create(
            model=settings.platform_copilot_model,
            max_tokens=settings.platform_copilot_max_output_tokens,
            temperature=settings.platform_copilot_temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        return response

    return CallablePlannerClient(call_fn=_call)


def extract_text(blocks: list[Any]) -> str:
    text_parts: list[str] = []
    for block in blocks:
        if getattr(block, "type", None) == "text":
            text_parts.append(getattr(block, "text", ""))
    return "\n".join(part for part in text_parts if part).strip()
