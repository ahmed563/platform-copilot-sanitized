from __future__ import annotations

from typing import Any

from copilot_sample.schemas import (
    PHASE_BOUNDARY,
    PHASE_CONFIGURE,
    PHASE_DEPLOY,
    PHASE_EDITING,
    PHASE_IDLE,
    PHASE_INTENT_DISCOVERY,
    PHASE_REVIEW,
    PHASE_TEMPLATE_LOADED,
    PHASE_TEMPLATE_MATCH,
)


class PromptBuilder:
    """Builds compact prompts for the planner and skill runtime."""

    def build(
        self,
        *,
        context: dict[str, Any],
        active_skill: str,
        workflow_state: dict[str, Any] | None = None,
        conversation: list[dict[str, str]] | None = None,
    ) -> str:
        workflow_state = workflow_state or {}
        conversation = conversation or []
        sections = [
            self._wrap("identity", "You are a backend copilot for internal workflow automation."),
            self._wrap("active_skill", f"Current skill: {active_skill}"),
            self._wrap("context", self._render_context(context)),
            self._wrap("workflow", self._render_workflow_state(workflow_state)),
            self._wrap("conversation", self._render_conversation(conversation)),
        ]
        return "\n\n".join(sections)

    def build_planning_prompt(
        self,
        *,
        message: str,
        context: dict[str, Any],
        active_skill: str,
        workflow_state: dict[str, Any] | None = None,
        conversation: list[dict[str, str]] | None = None,
    ) -> str:
        instructions = self._wrap(
            "planner",
            (
                "Return JSON only.\n"
                "Allowed active_skill values: agent_creation, agent_editing, capability_boundary.\n"
                "Allowed phase values: "
                f"{PHASE_IDLE}, {PHASE_INTENT_DISCOVERY}, {PHASE_TEMPLATE_MATCH}, "
                f"{PHASE_TEMPLATE_LOADED}, {PHASE_CONFIGURE}, {PHASE_EDITING}, "
                f"{PHASE_REVIEW}, {PHASE_DEPLOY}, {PHASE_BOUNDARY}."
            ),
        )
        return "\n\n".join(
            [
                self.build(
                    context=context,
                    active_skill=active_skill,
                    workflow_state=workflow_state,
                    conversation=conversation,
                ),
                instructions,
                self._wrap("latest_user_message", self._escape(message)),
            ]
        )

    def _wrap(self, tag: str, body: str) -> str:
        return f"<{tag}>\n{body}\n</{tag}>"

    def _escape(self, value: str) -> str:
        return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def _render_context(self, context: dict[str, Any]) -> str:
        actions = ", ".join(context.get("available_actions") or []) or "none"
        return (
            f"page_type: {context.get('page_type', 'unknown')}\n"
            f"company_id: {context.get('company_id', 'unknown')}\n"
            f"available_actions: {actions}\n"
            f"pending_hitl_count: {context.get('pending_hitl_count', 0)}\n"
            f"stale_kb_count: {context.get('stale_kb_count', 0)}"
        )

    def _render_workflow_state(self, workflow_state: dict[str, Any]) -> str:
        if not workflow_state:
            return "No active workflow state."
        return "\n".join(f"{key}: {value}" for key, value in workflow_state.items())

    def _render_conversation(self, conversation: list[dict[str, str]]) -> str:
        if not conversation:
            return "No conversation history yet."
        return "\n".join(
            f"{item['role']}: {self._escape(item['content'])}"
            for item in conversation[-8:]
        )
