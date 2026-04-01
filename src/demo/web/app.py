import os
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from demo.research.application.service import ResearchConversationService
from demo.research.infrastructure.advisor import LangChainResearchAdvisor
from demo.research.infrastructure.config import ConfigurationError, Settings
from demo.research.infrastructure.mock_advisor import MockResearchAdvisor

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str


@lru_cache(maxsize=1)
def get_service() -> ResearchConversationService:
    if os.getenv("DEMO_USE_MOCK_ADVISOR", "").strip() == "1":
        return ResearchConversationService(advisor=MockResearchAdvisor())
    settings = Settings.from_env()
    advisor = LangChainResearchAdvisor(settings=settings)
    return ResearchConversationService(advisor=advisor)


def create_app(service: ResearchConversationService | None = None) -> FastAPI:
    app = FastAPI(title="Research Topic Assistant")
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    resolved_service = service

    def current_service() -> ResearchConversationService:
        return resolved_service or get_service()

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request) -> HTMLResponse:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={"title": "Research Topic Assistant"},
        )

    @app.post("/api/chat")
    def chat(payload: ChatRequest) -> JSONResponse:
        if not payload.message.strip():
            return JSONResponse(status_code=422, content={"detail": "message must not be empty"})

        try:
            result = current_service().handle_message(
                session_id=payload.session_id,
                message=payload.message,
            )
        except ConfigurationError as exc:
            return JSONResponse(status_code=503, content={"detail": str(exc)})
        except RuntimeError as exc:
            return JSONResponse(status_code=502, content={"detail": str(exc)})

        return JSONResponse(content=result.model_dump())

    return app


app = create_app()
