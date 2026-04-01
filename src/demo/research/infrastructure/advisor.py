from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from demo.research.domain.models import ChatMessage, ResearchRecommendation
from demo.research.infrastructure.config import Settings
from demo.research.infrastructure.search import (
    ArxivSearchClient,
    CrossrefSearchClient,
    DuckDuckGoSearchClient,
    build_search_tool,
)

SYSTEM_PROMPT = """
You are a senior AI research strategy assistant.

Your job is to help the user narrow a research direction into an elegant MVP-ready recommendation.

Rules:
- Prefer arXiv and Crossref when the user needs paper-level evidence.
- Use web search for trends, project pages, datasets, and broader context.
- Compare 2 to 3 candidate directions before recommending one.
- Prefer practical, publishable, bounded directions over vague ambition.
- Cite external evidence in the final structured response.
- If the user's request is broad, make reasonable assumptions and state them
  through the recommendation fields.
""".strip()


class LangChainResearchAdvisor:
    def __init__(
        self,
        settings: Settings,
        search_client: DuckDuckGoSearchClient | None = None,
        arxiv_client: ArxivSearchClient | None = None,
        crossref_client: CrossrefSearchClient | None = None,
    ) -> None:
        self._settings = settings
        self._search_client = search_client or DuckDuckGoSearchClient()
        self._arxiv_client = arxiv_client or ArxivSearchClient()
        self._crossref_client = crossref_client or CrossrefSearchClient()
        self._agent = create_agent(
            model=ChatOpenAI(
                api_key=settings.openai_api_key,
                base_url=settings.base_url,
                model=settings.model,
                temperature=0.2,
            ),
            tools=[
                build_search_tool(
                    name="search_web",
                    description=(
                        "Search the public web for research trends, project pages, datasets, and"
                        " supporting context."
                    ),
                    search_callable=self._search_client.search,
                ),
                build_search_tool(
                    name="search_arxiv",
                    description=(
                        "Search arXiv for relevant preprints and recent technical"
                        " directions."
                    ),
                    search_callable=self._arxiv_client.search,
                ),
                build_search_tool(
                    name="search_crossref",
                    description="Search Crossref for formal paper metadata and citation leads.",
                    search_callable=self._crossref_client.search,
                ),
            ],
            system_prompt=SYSTEM_PROMPT,
            response_format=ResearchRecommendation,
        )

    def advise(
        self,
        *,
        session_id: str,
        history: list[ChatMessage],
        message: str,
    ) -> ResearchRecommendation:
        messages = [
            *[message_item.model_dump() for message_item in history],
            {"role": "user", "content": message},
        ]
        try:
            result = self._agent.invoke(
                {
                    "messages": messages,
                }
            )
        except Exception as exc:
            raise RuntimeError(
                "Upstream model request failed. Check provider credentials and availability."
            ) from exc
        structured_response = result.get("structured_response")
        if structured_response is None:
            raise RuntimeError("Agent did not return a structured response")
        return structured_response
