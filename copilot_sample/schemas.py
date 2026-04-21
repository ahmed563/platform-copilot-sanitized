from __future__ import annotations

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


PHASE_IDLE = "idle"
PHASE_INTENT_DISCOVERY = "intent_discovery"
PHASE_TEMPLATE_MATCH = "template_match"
PHASE_TEMPLATE_LOADED = "template_loaded"
PHASE_CONFIGURE = "configure"
PHASE_EDITING = "editing"
PHASE_REVIEW = "review"
PHASE_DEPLOY = "deploy"
PHASE_BOUNDARY = "boundary"

Phase = Literal[
    "idle",
    "intent_discovery",
    "template_match",
    "template_loaded",
    "configure",
    "editing",
    "review",
    "deploy",
    "boundary",
]


class AgentContext(BaseModel):
    page_type: str = "dashboard"
    page_schema: dict[str, Any] = Field(default_factory=dict)
    available_actions: list[str] = Field(default_factory=list)
    page_entities: list[dict[str, Any]] = Field(default_factory=list)
    user_id: str
    company_id: str
    onboarding_state: str = "completed"
    active_workflow_id: str | None = None
    configured_agents: list[dict[str, Any]] = Field(default_factory=list)
    pending_hitl_count: int = 0
    stale_kb_count: int = 0


class ChipOption(BaseModel):
    id: str
    label: str
    value: str


class UIAction(BaseModel):
    type: Literal["none", "navigate"] = "none"
    payload: dict[str, Any] = Field(default_factory=dict)


class ArtifactUpdate(BaseModel):
    artifact_type: Literal["agent_config"] = "agent_config"
    patch: dict[str, Any] = Field(default_factory=dict)
    field_status: dict[str, str] = Field(default_factory=dict)
    summary: dict[str, Any] = Field(default_factory=dict)


class TurnRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: UUID | None = None
    context: AgentContext


class TurnResponse(BaseModel):
    session_id: UUID
    active_skill: str
    phase: Phase
    text: str
    chips: list[ChipOption] = Field(default_factory=list)
    artifact_update: ArtifactUpdate = Field(default_factory=ArtifactUpdate)
    ui_action: UIAction = Field(default_factory=UIAction)
    workflow_state: dict[str, Any] = Field(default_factory=dict)


class CopilotPlan(BaseModel):
    active_skill: Literal[
        "agent_creation",
        "agent_editing",
        "capability_boundary",
    ] | None = None
    phase: Phase | None = None
    assistant_text: str | None = None
    template_id: Literal["sdr", "support", "educator", "onboarding"] | None = None
    goal_summary: str | None = None
    draft_name: str | None = None
