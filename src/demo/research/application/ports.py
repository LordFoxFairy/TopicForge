from typing import Protocol

from demo.research.domain.models import ChatMessage, ResearchRecommendation


class ResearchAdvisor(Protocol):
    def advise(
        self,
        *,
        session_id: str,
        history: list[ChatMessage],
        message: str,
    ) -> ResearchRecommendation: ...
