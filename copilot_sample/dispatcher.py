from __future__ import annotations

import re
from typing import Any


SUPPORTED_SKILLS = {
    "agent_creation",
    "agent_editing",
    "capability_boundary",
}


class SkillDispatcher:
    def select_skill(self, message: str, context: dict[str, Any], threshold: float = 0.4) -> str:
        del threshold
        workflow_state = context.get("workflow_state") or {}
        active_workflow_id = context.get("active_workflow_id")
        lowered = message.lower()

        if workflow_state.get("agent_id") or active_workflow_id == "agent_editing":
            return "agent_editing"

        if re.search(r"\b(edit|modify|update|change|tweak)\b", lowered) and re.search(
            r"\b(agent|existing|current)\b",
            lowered,
        ):
            return "agent_editing"

        if re.search(r"\b(create|build|new)\b", lowered) and "agent" in lowered:
            return "agent_creation"

        return "capability_boundary"

    def get_skill(self, name: str) -> str:
        if name not in SUPPORTED_SKILLS:
            raise KeyError(f"Unsupported skill: {name}")
        return name
