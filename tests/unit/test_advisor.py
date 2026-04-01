import pytest
from langgraph.errors import GraphRecursionError

from demo.research.domain.models import (
    CandidateDirection,
    ChatMessage,
    EvidenceItem,
    ResearchRecommendation,
)
from demo.research.infrastructure.advisor import (
    AGENT_RECURSION_LIMIT,
    LangChainResearchAdvisor,
)


class ExplodingAgent:
    def invoke(self, payload):
        raise ValueError("provider exploded")


class RecursingAgent:
    def invoke(self, payload, config):
        raise GraphRecursionError("agent exceeded recursion limit")


class CapturingAgent:
    def __init__(self) -> None:
        self.payload = None
        self.config = None

    def invoke(self, payload, config):
        self.payload = payload
        self.config = config
        return {
            "structured_response": ResearchRecommendation(
                request_summary="聚焦低资源筛查方向。",
                directions=[
                    CandidateDirection(
                        title="轻量化筛查工作流",
                        summary="围绕基层场景做最小闭环。",
                        novelty="强调部署约束。",
                        feasibility="高",
                        risks=["真实数据适配成本"],
                    )
                ],
                comparison=["比大而全方案更容易验证。"],
                recommended_direction="轻量化筛查工作流",
                recommendation_reason="更适合当前 MVP。",
                next_steps=["先做文献和 demo 基线。"],
                evidence=[
                    EvidenceItem(
                        title="参考来源",
                        url="https://example.com",
                        snippet="支撑当前推荐的依据。",
                    )
                ],
            )
        }


class RecordingFallbackModel:
    def __init__(self, recommendation: ResearchRecommendation) -> None:
        self.recommendation = recommendation
        self.messages = None

    def invoke(self, messages):
        self.messages = messages
        return self.recommendation


class TextFallbackModel:
    def __init__(self, content: str) -> None:
        self.content = content

    def invoke(self, messages):
        return type("FallbackResponse", (), {"content": self.content})()


class StaticSearchClient:
    def __init__(self, label: str) -> None:
        self.label = label
        self.calls: list[tuple[str, int]] = []

    def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        self.calls.append((query, max_results))
        return [
            {
                "title": f"{self.label} source",
                "url": f"https://example.com/{self.label}",
                "snippet": f"{self.label} evidence for {query}",
            }
        ]


def test_advisor_wraps_provider_failures() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._agent = ExplodingAgent()  # type: ignore[attr-defined]

    with pytest.raises(RuntimeError, match="上游模型请求失败"):
        advisor.advise(
            session_id="session-1",
            history=[ChatMessage(role="user", content="hello")],
            message="need a research topic",
        )


def test_advisor_uses_fallback_when_agent_fails_before_stopping() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._agent = ExplodingAgent()  # type: ignore[attr-defined]
    advisor._search_client = StaticSearchClient("web")  # type: ignore[attr-defined]
    advisor._arxiv_client = StaticSearchClient("arxiv")  # type: ignore[attr-defined]
    advisor._crossref_client = StaticSearchClient("crossref")  # type: ignore[attr-defined]
    advisor._fallback_model = RecordingFallbackModel(  # type: ignore[attr-defined]
        ResearchRecommendation(
            request_summary="用户想把方向收敛成更稳的 demo 题目。",
            directions=[
                CandidateDirection(
                    title="轻量化筛查工作流",
                    summary="围绕基层场景做最小闭环。",
                    novelty="强调部署约束。",
                    feasibility="高",
                    risks=["需要确认数据来源"],
                )
            ],
            comparison=["更容易在短时间内完成。"],
            recommended_direction="轻量化筛查工作流",
            recommendation_reason="适合当前交付节奏。",
            next_steps=["先确认一条最小实验路线。"],
            evidence=[
                EvidenceItem(
                    title="参考来源",
                    url="https://example.com",
                    snippet="支撑当前推荐的依据。",
                )
            ],
        )
    )

    recommendation = advisor.advise(
        session_id="session-1",
        history=[],
        message="need a research topic",
    )

    assert recommendation.recommended_direction == "轻量化筛查工作流"


def test_advisor_bounds_agent_recursion() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._agent = CapturingAgent()  # type: ignore[attr-defined]

    recommendation = advisor.advise(
        session_id="session-1",
        history=[ChatMessage(role="user", content="hello")],
        message="need a research topic",
    )

    assert recommendation.recommended_direction == "轻量化筛查工作流"
    assert advisor._agent.payload == {  # type: ignore[attr-defined]
        "messages": [
            {"role": "user", "content": "hello"},
            {"role": "user", "content": "need a research topic"},
        ]
    }
    assert advisor._agent.config == {  # type: ignore[attr-defined]
        "recursion_limit": AGENT_RECURSION_LIMIT
    }


def test_advisor_falls_back_to_bounded_synthesis_on_agent_recursion_error() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._agent = RecursingAgent()  # type: ignore[attr-defined]
    advisor._search_client = StaticSearchClient("web")  # type: ignore[attr-defined]
    advisor._arxiv_client = StaticSearchClient("arxiv")  # type: ignore[attr-defined]
    advisor._crossref_client = StaticSearchClient("crossref")  # type: ignore[attr-defined]
    advisor._fallback_model = RecordingFallbackModel(  # type: ignore[attr-defined]
        ResearchRecommendation(
            request_summary="用户想做低资源基层筛查方向。",
            directions=[
                CandidateDirection(
                    title="轻量化筛查工作流",
                    summary="围绕基层部署做最小可行验证。",
                    novelty="强调真实使用约束。",
                    feasibility="高",
                    risks=["真实数据接入需要协调"],
                )
            ],
            comparison=["比大而全方案更容易完成首个闭环。"],
            recommended_direction="轻量化筛查工作流",
            recommendation_reason="适合 MVP 与后续追问延展。",
            next_steps=["先确认数据来源和评估指标。"],
            evidence=[
                EvidenceItem(
                    title="web source",
                    url="https://example.com/web",
                    snippet="web evidence",
                )
            ],
        )
    )

    recommendation = advisor.advise(
        session_id="session-1",
        history=[ChatMessage(role="assistant", content="上一轮推荐了轻量化筛查工作流。")],
        message="继续往更适合 demo 的方向收敛。",
    )

    assert recommendation.recommended_direction == "轻量化筛查工作流"
    assert advisor._search_client.calls == [("继续往更适合 demo 的方向收敛。", 3)]  # type: ignore[attr-defined]
    assert advisor._arxiv_client.calls == [("继续往更适合 demo 的方向收敛。", 3)]  # type: ignore[attr-defined]
    assert advisor._crossref_client.calls == [("继续往更适合 demo 的方向收敛。", 3)]  # type: ignore[attr-defined]
    fallback_messages = advisor._fallback_model.messages  # type: ignore[attr-defined]
    assert fallback_messages is not None
    assert "上一轮推荐了轻量化筛查工作流" in fallback_messages[1]["content"]
    assert "web source" in fallback_messages[1]["content"]


def test_advisor_parses_json_text_from_fallback_model() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._fallback_model = TextFallbackModel(
        """
        {
          "request_summary": "用户想把方向压成更适合 demo 的路线。",
          "directions": [
            {
              "title": "轻量化筛查工作流",
              "summary": "围绕基层筛查站点做最小闭环。",
              "novelty": "强调真实部署约束。",
              "feasibility": "高",
              "risks": ["真实数据接入需要协调"]
            }
          ],
          "comparison": ["比复杂多模态方案更适合当前 MVP。"],
          "recommended_direction": "轻量化筛查工作流",
          "recommendation_reason": "更容易做出首个 demo。",
          "next_steps": ["先确认指标和基线论文。"],
          "evidence": [
            {
              "title": "web source",
              "url": "https://example.com/web",
              "snippet": "web evidence"
            }
          ]
        }
        """
    )  # type: ignore[attr-defined]
    advisor._search_client = StaticSearchClient("web")  # type: ignore[attr-defined]
    advisor._arxiv_client = StaticSearchClient("arxiv")  # type: ignore[attr-defined]
    advisor._crossref_client = StaticSearchClient("crossref")  # type: ignore[attr-defined]

    recommendation = advisor._fallback_advise(  # type: ignore[attr-defined]
        history=[],
        message="把方向压成最小 demo。",
    )

    assert recommendation.recommended_direction == "轻量化筛查工作流"
    assert recommendation.evidence[0].url == "https://example.com/web"


def test_advisor_normalizes_alternate_fallback_json_shape() -> None:
    advisor = LangChainResearchAdvisor.__new__(LangChainResearchAdvisor)
    advisor._fallback_model = TextFallbackModel(
        """
        {
          "candidate_directions": [
            {
              "name": "基于眼底影像的糖尿病视网膜病变（DR）AI辅助筛查",
              "description": "利用 AI 模型分析眼底照片并输出初筛报告。",
              "evidence_support": "证据指出基层筛查存在眼科医生稀缺痛点，已有 AI 辅助试点。",
              "suitability_for_low_resource": "高",
              "key_considerations": "需要处理不同设备图像质量差异；需要增强可解释性。"
            },
            {
              "name": "面向资源匮乏情境的医疗对话 AI",
              "description": "在问诊交互中加入资源约束理解。",
              "evidence_support": "更适合做中长期研究。",
              "suitability_for_low_resource": "中",
              "key_considerations": "可靠性验证成本更高。"
            }
          ],
          "most_recommended": {
            "name": "基于眼底影像的糖尿病视网膜病变（DR）AI辅助筛查",
            "reason": "与低资源基层筛查场景契合度最高，技术路径更清晰。",
            "implementation_focus": "1) 先确认设备和数据。2) 设计可解释输出。3) 验证边缘部署。"
          }
        }
        """
    )  # type: ignore[attr-defined]
    advisor._search_client = StaticSearchClient("web")  # type: ignore[attr-defined]
    advisor._arxiv_client = StaticSearchClient("arxiv")  # type: ignore[attr-defined]
    advisor._crossref_client = StaticSearchClient("crossref")  # type: ignore[attr-defined]

    recommendation = advisor._fallback_advise(  # type: ignore[attr-defined]
        history=[],
        message="我想做一个适合低资源基层筛查场景的 AI 医疗研究方向。",
    )

    assert recommendation.recommended_direction == "基于眼底影像的糖尿病视网膜病变（DR）AI辅助筛查"
    assert recommendation.directions[0].feasibility == "高"
    assert recommendation.comparison
    assert recommendation.next_steps[0] == "先确认设备和数据。"
