import uuid

import pytest

from copilot_sample.schemas import CopilotPlan
from copilot_sample.workflow import CopilotWorkflow


class FakePlannerClient:
    async def ainvoke_json(self, prompt, schema, config=None):
        assert "<planner>" in prompt
        assert schema is CopilotPlan
        assert config["run_name"] == "sanitized_platform_copilot_planner"
        return CopilotPlan(
            active_skill="agent_editing",
            phase="editing",
            assistant_text="I drafted an update for this agent.",
        )


class FailingPlannerClient:
    async def ainvoke_json(self, prompt, schema, config=None):
        raise RuntimeError("planner unavailable")


@pytest.mark.asyncio
async def test_planner_result_is_applied_to_response():
    workflow = CopilotWorkflow(FakePlannerClient())

    result = await workflow.run_turn(
        {
            "message": "Update the existing agent name",
            "context": {
                "page_type": "builder",
                "user_id": "user-1",
                "company_id": "company-1",
                "active_workflow_id": "agent_editing",
            },
        },
        session_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
        conversation=[{"role": "user", "content": "Update the existing agent name"}],
        workflow_state={"phase": "editing", "agent_id": "agent-1"},
        runtime_context={"db_session": "present", "current_user": "present"},
    )

    assert result.active_skill == "agent_editing"
    assert result.phase == "editing"
    assert result.text == "I drafted an update for this agent."
    assert result.workflow_state["editing"] is True
    assert result.workflow_state["runtime_context_seen"] == ["current_user", "db_session"]


@pytest.mark.asyncio
async def test_planner_failure_falls_back_cleanly():
    workflow = CopilotWorkflow(FailingPlannerClient())

    result = await workflow.run_turn(
        {
            "message": "Create a support agent",
            "context": {
                "page_type": "dashboard",
                "user_id": "user-1",
                "company_id": "company-1",
            },
        },
        session_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
    )

    assert result.active_skill == "agent_creation"
    assert result.phase == "template_match"
    assert "create a new agent" in result.text.lower()


@pytest.mark.asyncio
async def test_planner_downgrade_to_boundary_is_ignored_for_selected_skill():
    class BoundaryPlanner:
        async def ainvoke_json(self, prompt, schema, config=None):
            return CopilotPlan(
                active_skill="capability_boundary",
                phase="boundary",
                assistant_text="No",
            )

    workflow = CopilotWorkflow(BoundaryPlanner())

    result = await workflow.run_turn(
        {
            "message": "Create a support agent",
            "context": {
                "page_type": "dashboard",
                "user_id": "user-1",
                "company_id": "company-1",
            },
        },
        session_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
    )

    assert result.active_skill == "agent_creation"
    assert result.phase == "template_match"
