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
            " This recommendation includes prior session context."
            if history
            else ""
        )
        return ResearchRecommendation(
            request_summary=(
                "The user wants a feasible healthcare AI research direction with strong demo value."
                f"{follow_up_note}"
            ),
            directions=[
                CandidateDirection(
                    title="Edge-ready screening workflow",
                    summary=(
                        "Build a compact workflow for screening support on constrained"
                        " clinic hardware."
                    ),
                    novelty="Prioritizes deployment realism instead of benchmark-only novelty.",
                    feasibility="High",
                    risks=["Could overlap with existing mobile screening literature"],
                ),
                CandidateDirection(
                    title="Dataset-shift auditing pipeline",
                    summary="Study how low-resource clinical settings distort model reliability.",
                    novelty="Centers on robustness and operational trust.",
                    feasibility="Medium",
                    risks=["Needs careful dataset access"],
                ),
            ],
            comparison=[
                "Edge-ready screening workflow is easier to demo end-to-end.",
                "Dataset-shift auditing is more research-heavy but slower to validate as an MVP.",
            ],
            recommended_direction="Edge-ready screening workflow",
            recommendation_reason=(
                "It balances feasibility, visible user value, and a credible publication angle."
            ),
            next_steps=[
                "Review three low-resource screening baselines.",
                "Define an evaluation plan for latency, usability, and sensitivity.",
            ],
            evidence=[
                EvidenceItem(
                    title="Mock clinical imaging study",
                    url="https://example.com/mock-clinical-imaging-study",
                    snippet=(
                        "Lightweight imaging pipelines can improve screening throughput"
                        " in constrained settings."
                    ),
                ),
                EvidenceItem(
                    title="Mock deployment benchmark",
                    url="https://example.com/mock-deployment-benchmark",
                    snippet=(
                        "On-device inference tradeoffs matter more than raw leaderboard"
                        " accuracy in small clinics."
                    ),
                ),
            ],
        )
