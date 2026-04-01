from fastapi.testclient import TestClient

from demo.research.domain.models import (
    CandidateDirection,
    EvidenceItem,
    ResearchConversationResult,
    ResearchRecommendation,
)
from demo.web.app import create_app


class FakeConversationService:
    def handle_message(self, *, session_id: str | None, message: str):
        return ResearchConversationResult(
            session_id=session_id or "session-test",
            reply=ResearchRecommendation(
                request_summary=f"Request: {message}",
                directions=[
                    CandidateDirection(
                        title="Efficient screening workflow",
                        summary="Build a compact workflow.",
                        novelty="Optimizes for real deployment constraints.",
                        feasibility="High",
                        risks=["Dataset mismatch"],
                    )
                ],
                comparison=["This path is simpler than a large multimodal stack."],
                recommended_direction="Efficient screening workflow",
                recommendation_reason="It is feasible and measurable.",
                next_steps=["Collect three recent baselines."],
                evidence=[
                    EvidenceItem(
                        title="Source title",
                        url="https://example.com",
                        snippet="Useful snippet.",
                    )
                ],
            ),
        )


class FailingConversationService:
    def handle_message(self, *, session_id: str | None, message: str):
        raise RuntimeError(
            "Upstream model request failed. Check provider credentials and availability."
        )


def test_index_page_renders() -> None:
    client = TestClient(create_app(service=FakeConversationService()))

    response = client.get("/")

    assert response.status_code == 200
    assert "Research Topic Assistant" in response.text


def test_chat_api_returns_structured_recommendation() -> None:
    client = TestClient(create_app(service=FakeConversationService()))

    response = client.post(
        "/api/chat",
        json={
            "message": "Explore a low-cost ophthalmology screening topic.",
        },
    )

    payload = response.json()
    assert response.status_code == 200
    assert payload["session_id"] == "session-test"
    assert payload["reply"]["recommended_direction"] == "Efficient screening workflow"
    assert payload["reply"]["evidence"][0]["url"] == "https://example.com"


def test_chat_api_rejects_empty_messages() -> None:
    client = TestClient(create_app(service=FakeConversationService()))

    response = client.post("/api/chat", json={"message": "   "})

    assert response.status_code == 422
    assert response.json()["detail"] == "message must not be empty"


def test_chat_api_returns_bounded_error_for_upstream_failure() -> None:
    client = TestClient(create_app(service=FailingConversationService()))

    response = client.post("/api/chat", json={"message": "Test upstream failure"})

    assert response.status_code == 502
    assert response.json()["detail"] == (
        "Upstream model request failed. Check provider credentials and availability."
    )
