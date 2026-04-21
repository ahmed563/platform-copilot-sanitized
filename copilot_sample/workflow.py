from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from copilot_sample.dispatcher import SkillDispatcher
from copilot_sample.prompt_builder import PromptBuilder
from copilot_sample.schemas import (
    PHASE_BOUNDARY,
    PHASE_IDLE,
    AgentContext,
    CopilotPlan,
    TurnRequest,
    TurnResponse,
)
from copilot_sample.tracing import TracingSettings, merge_tracing_config


logger = logging.getLogger(__name__)


class CopilotWorkflow:
    def __init__(
        self,
        planner_client: Any,
        *,
        dispatcher: SkillDispatcher | None = None,
        prompt_builder: PromptBuilder | None = None,
        tracing_settings: TracingSettings | None = None,
    ) -> None:
        self.planner_client = planner_client
        self.dispatcher = dispatcher or SkillDispatcher()
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.tracing_settings = tracing_settings or TracingSettings()

    async def run_turn(
        self,
        payload: dict[str, Any],
        *,
        session_id: UUID,
        conversation: list[dict[str, str]] | None = None,
        workflow_state: dict[str, Any] | None = None,
        runtime_context: dict[str, Any] | None = None,
    ) -> TurnResponse:
        request = TurnRequest(**payload)
        conversation = conversation or []
        workflow_state = workflow_state or {}
        runtime_context = runtime_context or {}

        active_skill = self._build_prompt(request.message, request.context, conversation, workflow_state)
        plan = await self._plan(request.message, request.context, active_skill, conversation, workflow_state)
        response_payload = self._run_skill(
            request.message,
            request.context,
            active_skill,
            plan,
            workflow_state,
            runtime_context,
        )
        return TurnResponse(session_id=session_id, **response_payload)

    def _build_prompt(
        self,
        message: str,
        context: AgentContext,
        conversation: list[dict[str, str]],
        workflow_state: dict[str, Any],
    ) -> str:
        active_skill = self.dispatcher.select_skill(message, context.model_dump())
        self.prompt_builder.build(
            context=context.model_dump(),
            active_skill=active_skill,
            workflow_state=workflow_state,
            conversation=conversation,
        )
        return active_skill

    async def _plan(
        self,
        message: str,
        context: AgentContext,
        active_skill: str,
        conversation: list[dict[str, str]],
        workflow_state: dict[str, Any],
    ) -> dict[str, Any] | None:
        try:
            prompt = self.prompt_builder.build_planning_prompt(
                message=message,
                context=context.model_dump(),
                active_skill=active_skill,
                workflow_state=workflow_state,
                conversation=conversation,
            )
            plan = await self.planner_client.ainvoke_json(
                prompt,
                CopilotPlan,
                config=merge_tracing_config(
                    self.tracing_settings,
                    run_name="sanitized_platform_copilot_planner",
                    tags=["copilot", "planner"],
                    metadata={
                        "page_type": context.page_type,
                        "active_skill": active_skill,
                        "phase": workflow_state.get("phase", PHASE_IDLE),
                    },
                ),
            )
        except Exception as exc:
            logger.warning("[CopilotSample] Planner fallback engaged: %s", exc)
            return None

        if isinstance(plan, CopilotPlan):
            return plan.model_dump(exclude_none=True)
        return CopilotPlan(**plan).model_dump(exclude_none=True)

    def _run_skill(
        self,
        message: str,
        context: AgentContext,
        active_skill: str,
        llm_plan: dict[str, Any] | None,
        workflow_state: dict[str, Any],
        runtime_context: dict[str, Any],
    ) -> dict[str, Any]:
        del message
        selected_skill = self.dispatcher.get_skill(active_skill)
        normalized_plan = dict(llm_plan or {})
        plan_skill = normalized_plan.get("active_skill")

        if workflow_state.get("agent_id") or context.active_workflow_id == "agent_editing":
            selected_skill = "agent_editing"
        elif plan_skill == "capability_boundary" and selected_skill != "capability_boundary":
            logger.info(
                "[CopilotSample] Ignoring planner downgrade to capability_boundary; keeping skill=%s",
                selected_skill,
            )
            normalized_plan.pop("phase", None)
            normalized_plan.pop("assistant_text", None)
        elif plan_skill in {"agent_creation", "agent_editing", "capability_boundary"}:
            selected_skill = plan_skill

        if selected_skill == "agent_creation":
            return {
                "active_skill": selected_skill,
                "phase": normalized_plan.get("phase", "template_match"),
                "text": normalized_plan.get(
                    "assistant_text",
                    "I can help create a new agent. Share the goal and target workflow.",
                ),
                "workflow_state": {
                    **workflow_state,
                    "goal_summary": normalized_plan.get("goal_summary"),
                    "runtime_context_seen": sorted(runtime_context.keys()),
                },
            }

        if selected_skill == "agent_editing":
            return {
                "active_skill": selected_skill,
                "phase": normalized_plan.get("phase", "editing"),
                "text": normalized_plan.get(
                    "assistant_text",
                    "I can help edit the existing agent configuration.",
                ),
                "workflow_state": {
                    **workflow_state,
                    "editing": True,
                    "runtime_context_seen": sorted(runtime_context.keys()),
                },
            }

        return {
            "active_skill": "capability_boundary",
            "phase": normalized_plan.get("phase", PHASE_BOUNDARY),
            "text": "This request is outside the supported workflow scope for this sample.",
            "workflow_state": workflow_state,
        }
