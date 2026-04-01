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
                request_summary=f"用户当前想聚焦的研究问题是：{message}",
                directions=[
                    CandidateDirection(
                        title="轻量化筛查工作流",
                        summary="围绕真实低资源筛查场景设计一个紧凑可验证的工作流。",
                        novelty="强调部署约束与可落地性，而不是单纯追求排行榜提升。",
                        feasibility="高",
                        risks=["数据集与真实场景可能有偏差"],
                    )
                ],
                comparison=["这条路线比大而全的多模态方案更容易先做出可信 demo。"],
                recommended_direction="轻量化筛查工作流",
                recommendation_reason="它最适合作为当前 MVP 的主线，既容易验证，也容易讲清楚。",
                next_steps=["先收集三篇最新基线论文，再缩成一个最小实验闭环。"],
                evidence=[
                    EvidenceItem(
                        title="参考来源",
                        url="https://example.com",
                        snippet="一段用于支持推荐判断的简短证据。",
                    )
                ],
            ),
        )


class FailingConversationService:
    def handle_message(self, *, session_id: str | None, message: str):
        raise RuntimeError("上游模型请求失败，请检查供应商凭证、网络环境或模型可用性。")


def test_index_page_renders() -> None:
    client = TestClient(create_app(service=FakeConversationService()))

    response = client.get("/")

    assert response.status_code == 200
    assert "科研选题助手" in response.text
    assert "研究问题输入区" in response.text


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
    assert payload["reply"]["recommended_direction"] == "轻量化筛查工作流"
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
    assert response.json()["detail"] == "上游模型请求失败，请检查供应商凭证、网络环境或模型可用性。"
