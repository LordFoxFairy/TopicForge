from pydantic import BaseModel, ConfigDict, Field


class ChatMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    role: str
    content: str


class CandidateDirection(BaseModel):
    title: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    novelty: str = Field(min_length=1)
    feasibility: str = Field(min_length=1)
    risks: list[str] = Field(default_factory=list)


class EvidenceItem(BaseModel):
    title: str = Field(min_length=1)
    url: str = Field(min_length=1)
    snippet: str = Field(min_length=1)


class ResearchRecommendation(BaseModel):
    request_summary: str = Field(min_length=1)
    directions: list[CandidateDirection] = Field(min_length=1)
    comparison: list[str] = Field(min_length=1)
    recommended_direction: str = Field(min_length=1)
    recommendation_reason: str = Field(min_length=1)
    next_steps: list[str] = Field(min_length=1)
    evidence: list[EvidenceItem] = Field(min_length=1)

    def as_history_message(self) -> str:
        direction_titles = ", ".join(direction.title for direction in self.directions)
        return (
            f"Recommendation summary: {self.request_summary}\n"
            f"Candidate directions: {direction_titles}\n"
            f"Recommended direction: {self.recommended_direction}\n"
            f"Reason: {self.recommendation_reason}"
        )


class ResearchConversationResult(BaseModel):
    session_id: str
    reply: ResearchRecommendation
