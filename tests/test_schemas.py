import uuid

import pytest
from pydantic import ValidationError

from copilot_sample.schemas import AgentContext, ArtifactUpdate, TurnRequest, TurnResponse, UIAction


def _context() -> AgentContext:
    return AgentContext(
        page_type="agent_creation",
        user_id="user-1",
        company_id="company-1",
    )


def test_agent_context_contract_defaults_are_stable():
    dumped = _context().model_dump()
    assert dumped["page_schema"] == {}
    assert dumped["page_entities"] == []
    assert dumped["available_actions"] == []
    assert dumped["configured_agents"] == []
    assert dumped["pending_hitl_count"] == 0
    assert dumped["stale_kb_count"] == 0
    assert dumped["active_workflow_id"] is None


def test_turn_request_contract_rejects_empty_message():
    with pytest.raises(ValidationError):
        TurnRequest(message="", context=_context())


def test_turn_response_contract_serialization():
    envelope = TurnResponse(
        session_id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
        active_skill="agent_creation",
        phase="review",
        text="Done",
        ui_action=UIAction(type="navigate", payload={"path": "/builder/abc"}),
        artifact_update=ArtifactUpdate(summary={"status": "review"}),
        workflow_state={},
    )
    dumped = envelope.model_dump()
    assert dumped["ui_action"]["type"] == "navigate"
    assert dumped["ui_action"]["payload"]["path"] == "/builder/abc"
    assert dumped["artifact_update"]["summary"] == {"status": "review"}
