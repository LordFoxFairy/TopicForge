import pytest

from demo.research.domain.models import ChatMessage
from demo.research.infrastructure.advisor import LangChainResearchAdvisor


class ExplodingAgent:
    def invoke(self, payload):
        raise ValueError("provider exploded")


def test_advisor_wraps_provider_failures() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._agent = ExplodingAgent()  # type: ignore[attr-defined]

    with pytest.raises(RuntimeError, match="Upstream model request failed"):
        advisor.advise(
            session_id="session-1",
            history=[ChatMessage(role="user", content="hello")],
            message="need a research topic",
        )
