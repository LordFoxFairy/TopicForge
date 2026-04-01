from demo.research.domain.models import (
    CandidateDirection,
    ChatMessage,
    EvidenceItem,
    ResearchRecommendation,
)


class MockResearchAdvisor:
    """Deterministic advisor for local demos and browser tests."""

    def advise(
        self,
        *,
        session_id: str,
        history: list[ChatMessage],
        message: str,
    ) -> ResearchRecommendation:
        follow_up_note = (
            " 本轮建议已经结合了同一会话中的上一轮上下文。"
            if history
            else ""
        )
        return ResearchRecommendation(
            request_summary=(
                "用户想要一个适合低资源筛查场景、可快速验证、同时具备一定创新性的"
                f" AI 医疗研究方向。{follow_up_note}"
            ),
            directions=[
                CandidateDirection(
                    title="面向低资源筛查的轻量化工作流",
                    summary=(
                        "围绕基层筛查站点设计轻量模型、低成本采集和清晰转诊路径，"
                        "先把最小闭环跑通。"
                    ),
                    novelty="把研究重点从纯精度竞争转向真实部署约束与可复制工作流。",
                    feasibility="高",
                    risks=["可能与部分移动筛查工作有主题重叠"],
                ),
                CandidateDirection(
                    title="低资源场景的数据漂移评估管线",
                    summary="围绕域偏移、设备差异和人群差异，研究模型在真实基层环境中的失真。",
                    novelty="强调稳健性与可信部署，而不是单次离线指标。",
                    feasibility="中",
                    risks=["需要拿到更扎实的跨站点数据"],
                ),
            ],
            comparison=[
                "轻量化工作流更容易做出端到端 demo，也更容易向评审讲清楚价值闭环。",
                "数据漂移评估更偏研究论文导向，但首个 MVP 的验证周期会更长。",
            ],
            recommended_direction="面向低资源筛查的轻量化工作流",
            recommendation_reason=(
                "它在可行性、可展示性和论文叙事之间最平衡，适合作为第一版原型的主线。"
            ),
            next_steps=[
                "先收集三篇最近两年的低资源筛查基线论文。",
                "把评估缩成可解释的三项指标：时延、可用性、召回能力。",
            ],
            evidence=[
                EvidenceItem(
                    title="示例临床筛查研究",
                    url="https://example.com/mock-clinical-imaging-study",
                    snippet=(
                        "轻量化智能筛查流程能够在资源受限环境中提升筛查效率。"
                    ),
                ),
                EvidenceItem(
                    title="示例部署评测",
                    url="https://example.com/mock-deployment-benchmark",
                    snippet=(
                        "在基层诊疗点，端侧推理约束往往比排行榜精度更重要。"
                    ),
                ),
            ],
        )
