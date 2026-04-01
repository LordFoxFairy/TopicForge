from demo.research.application.service import ResearchConversationService
from demo.research.domain.models import (
    CandidateDirection,
    ChatMessage,
    EvidenceItem,
    ResearchRecommendation,
)


class FakeAdvisor:
    def __init__(self) -> None:
        self.calls: list[tuple[str, list[ChatMessage], str]] = []

    def advise(
        self,
        *,
        session_id: str,
        history: list[ChatMessage],
        message: str,
    ) -> ResearchRecommendation:
        self.calls.append((session_id, history, message))
        return ResearchRecommendation(
            request_summary=f"Summary for {message}",
            directions=[
                CandidateDirection(
                    title="Direction A",
                    summary="A concise path.",
                    novelty="Focus on a constrained but publishable angle.",
                    feasibility="High",
                    risks=["Needs careful baseline selection"],
                )
            ],
            comparison=["Direction A is easier to validate quickly."],
            recommended_direction="Direction A",
            recommendation_reason="It offers the best feasibility-to-novelty balance.",
            next_steps=["Review the latest benchmark papers."],
            evidence=[
                EvidenceItem(
                    title="Relevant source",
                    url="https://example.com/source",
                    snippet="Supportive evidence snippet.",
                )
            ],
        )


def test_service_returns_recommendation_for_first_turn() -> None:
    advisor = FakeAdvisor()
    service = ResearchConversationService(advisor=advisor)

    response = service.handle_message(
        session_id=None,
        message="I want a compact topic in multimodal clinical AI.",
    )

    assert response.session_id
    assert response.reply.recommended_direction == "Direction A"
    assert advisor.calls[0][1] == []
    assert advisor.calls[0][2] == "I want a compact topic in multimodal clinical AI."


def test_service_reuses_history_for_follow_up_turn() -> None:
    advisor = FakeAdvisor()
    service = ResearchConversationService(advisor=advisor)

    first = service.handle_message(
        session_id=None,
        message="I want a compact topic in multimodal clinical AI.",
    )

    second = service.handle_message(
        session_id=first.session_id,
        message="Bias it toward low-resource deployment.",
    )

    assert second.session_id == first.session_id
    previous_history = advisor.calls[1][1]
    assert previous_history[0].role == "user"
    assert previous_history[0].content == "I want a compact topic in multimodal clinical AI."
    assert previous_history[1].role == "assistant"
    assert "Direction A" in previous_history[1].content
