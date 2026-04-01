# HTTP API Contract

## `GET /`

Returns the single-page HTML UI.

## `POST /api/chat`

### Request

```json
{
  "session_id": "optional-session-id",
  "message": "I want to explore AI-driven approaches to detect early diabetic retinopathy in low-resource clinics."
}
```

### Success Response

```json
{
  "session_id": "session-123",
  "reply": {
    "request_summary": "The user wants a feasible and meaningful diabetic retinopathy research direction for low-resource settings.",
    "directions": [
      {
        "title": "Edge-ready screening workflow",
        "summary": "Build a lightweight screening pipeline optimized for low-cost hardware.",
        "novelty": "Focus on deployment constraints rather than benchmark-only accuracy.",
        "feasibility": "High",
        "risks": ["May overlap with existing mobile-retina screening work"]
      }
    ],
    "comparison": [
      "Edge-ready screening is easier to pilot than multimodal hospital-scale modeling."
    ],
    "recommended_direction": "Edge-ready screening workflow",
    "recommendation_reason": "It balances feasibility, measurable value, and publishable engineering constraints.",
    "next_steps": [
      "Review low-resource retina screening datasets and mobile deployment baselines."
    ],
    "evidence": [
      {
        "title": "Example source",
        "url": "https://example.com/source",
        "snippet": "Short supporting excerpt."
      }
    ]
  }
}
```

### Validation Error

```json
{
  "detail": "message must not be empty"
}
```

### Runtime Error

```json
{
  "detail": "OpenAI API key is not configured"
}
```
