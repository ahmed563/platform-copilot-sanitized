from copilot_sample import llm_service


class DummySDKClient:
    def __init__(self, api_key, base_url=None):
        self.api_key = api_key
        self.base_url = base_url
        self.messages = type("Messages", (), {"create": self._create})()

    async def _create(self, **kwargs):
        return kwargs


def test_get_planner_client_falls_back_when_provider_is_not_claude():
    settings = llm_service.SampleSettings(platform_copilot_provider="openai")
    fallback = object()

    assert llm_service.get_planner_client(settings, default_client=fallback) is fallback


def test_get_planner_client_falls_back_when_claude_client_unavailable():
    settings = llm_service.SampleSettings(
        platform_copilot_provider="claude",
        anthropic_api_key=None,
    )
    fallback = object()

    assert llm_service.get_planner_client(settings, default_client=fallback) is fallback


def test_build_claude_client_returns_none_without_sdk():
    settings = llm_service.SampleSettings(
        platform_copilot_provider="claude",
        anthropic_api_key="secret",
    )

    assert llm_service.build_claude_client(settings, anthropic_sdk=None) is None


def test_build_claude_client_returns_none_without_api_key():
    settings = llm_service.SampleSettings(platform_copilot_provider="claude")

    assert llm_service.build_claude_client(settings, anthropic_sdk=DummySDKClient) is None


def test_extract_text_joins_text_blocks():
    blocks = [
        type("TextBlock", (), {"type": "text", "text": "first"})(),
        type("ToolBlock", (), {"type": "tool_use", "text": "ignored"})(),
        type("TextBlock", (), {"type": "text", "text": "second"})(),
    ]

    assert llm_service.extract_text(blocks) == "first\nsecond"
