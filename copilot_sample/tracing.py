from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class TracingSettings:
    tracing_enabled: bool = False
    project: str | None = None


def get_runtime(settings: TracingSettings) -> dict[str, Any]:
    env_requested = os.getenv("LANGSMITH_TRACING", "").strip().lower() in {"1", "true", "yes", "on"}
    active = settings.tracing_enabled or env_requested
    return {
        "active": active,
        "project": settings.project,
    }


def merge_tracing_config(
    settings: TracingSettings,
    *,
    run_name: str,
    tags: list[str] | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    runtime = get_runtime(settings)
    merged_tags = list(tags or [])
    merged_tags.append("tracing_enabled" if runtime["active"] else "tracing_disabled")
    merged_metadata = dict(metadata or {})
    merged_metadata["tracing_active"] = runtime["active"]
    if runtime["project"]:
        merged_metadata["tracing_project"] = runtime["project"]
    return {
        "run_name": run_name,
        "tags": list(dict.fromkeys(merged_tags)),
        "metadata": merged_metadata,
    }
