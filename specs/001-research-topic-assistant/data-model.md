# Data Model

## ResearchBrief

- `text: str`
- `session_id: str`

Represents the user's latest input for a research-topic exploration turn.

## CandidateDirection

- `title: str`
- `summary: str`
- `novelty: str`
- `feasibility: str`
- `risks: list[str]`

Represents one candidate research direction produced by the advisor.

## EvidenceItem

- `title: str`
- `url: str`
- `snippet: str`

Represents one cited external source used to support the recommendation.

## ResearchRecommendation

- `request_summary: str`
- `directions: list[CandidateDirection]`
- `comparison: list[str]`
- `recommended_direction: str`
- `recommendation_reason: str`
- `next_steps: list[str]`
- `evidence: list[EvidenceItem]`

Represents the full structured output rendered by the web page.

## ResearchSession

- `session_id: str`
- `messages: list[dict[str, str]]`

Represents the in-memory history preserved across turns for one browser session.
