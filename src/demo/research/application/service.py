from uuid import uuid4

from demo.research.application.ports import ResearchAdvisor
from demo.research.domain.models import (
    ChatMessage,
    ResearchConversationResult,
)


class ResearchConversationService:
    def __init__(self, advisor: ResearchAdvisor) -> None:
        self._advisor = advisor
        self._sessions: dict[str, list[ChatMessage]] = {}

    def handle_message(
        self,
        *,
        session_id: str | None,
        message: str,
    ) -> ResearchConversationResult:
        clean_message = message.strip()
        if not clean_message:
            raise ValueError("message must not be empty")

        current_session_id = session_id or str(uuid4())
        history = list(self._sessions.get(current_session_id, []))
        reply = self._advisor.advise(
            session_id=current_session_id,
            history=history,
            message=clean_message,
        )
        updated_history = [
            *history,
            ChatMessage(role="user", content=clean_message),
            ChatMessage(role="assistant", content=reply.as_history_message()),
        ]
        self._sessions[current_session_id] = updated_history
        return ResearchConversationResult(
            session_id=current_session_id,
            reply=reply,
        )
