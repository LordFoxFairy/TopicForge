import json
import re

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.errors import GraphRecursionError

from demo.research.domain.models import (
    CandidateDirection,
    ChatMessage,
    EvidenceItem,
    ResearchRecommendation,
)
from demo.research.infrastructure.config import Settings
from demo.research.infrastructure.search import (
    ArxivSearchClient,
    CrossrefSearchClient,
    DuckDuckGoSearchClient,
    build_search_tool,
)

BASE_SYSTEM_PROMPT = """
你是一名高级 AI 科研选题助手。

你的任务是帮助研究者把一个模糊研究兴趣收敛为适合 MVP 演示的科研选题建议。

规则：
- 最终内容必须使用简体中文。
- 优先使用论文级或正式出处的证据；
- 只有在需要趋势、项目页、数据集或 broader context 时再依赖公共网页信息。
- 先比较 2 到 3 个候选方向，再给出一个最推荐方向。
- 优先推荐可落地、可发表、边界清楚的方向，不要给空泛的大题目。
- 所有判断尽量附带外部证据。
- 如果用户输入很宽泛，可以做合理假设，但要通过字段内容明确说出来。
- 输出内容要像“研究决策工作台”，不是闲聊口吻。
""".strip()

AGENT_EXECUTION_PROMPT = """
你当前处于可调用工具的 agent 模式。

执行约束：
- 最多进行 4 次工具调用。
- 如果已经拿到足够证据，立即停止继续搜索，直接输出结构化结论。
- 不要为了追求完美而重复调用相似工具。
""".strip()

FALLBACK_EXECUTION_PROMPT = """
你当前处于不能再调用工具的 fallback 模式。

执行约束：
- 你只能消费已经给定的会话历史、当前用户输入和外部证据。
- 不要要求继续搜索，也不要假装你还能调用工具。
- 最终只返回 JSON 对象，不要使用 Markdown 代码块，不要输出额外解释。
""".strip()

SYSTEM_PROMPT = f"{BASE_SYSTEM_PROMPT}\n\n{AGENT_EXECUTION_PROMPT}"
FALLBACK_SYSTEM_PROMPT = f"{BASE_SYSTEM_PROMPT}\n\n{FALLBACK_EXECUTION_PROMPT}"

FALLBACK_OUTPUT_SCHEMA = """
请尽量返回如下 JSON 结构：
{
  "request_summary": "string",
  "directions": [
    {
      "title": "string",
      "summary": "string",
      "novelty": "string",
      "feasibility": "高|中|低|其他简短描述",
      "risks": ["string"]
    }
  ],
  "comparison": ["string"],
  "recommended_direction": "string",
  "recommendation_reason": "string",
  "next_steps": ["string"],
  "evidence": [
    {
      "title": "string",
      "url": "string",
      "snippet": "string"
    }
  ]
}
如果你无法完全满足，也请返回尽可能接近这个结构的 JSON。
""".strip()

AGENT_MODEL_TIMEOUT_SECONDS = 30
FALLBACK_MODEL_TIMEOUT_SECONDS = 180
AGENT_RECURSION_LIMIT = 6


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
        self._model = ChatOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.base_url,
            model=settings.model,
            temperature=0.2,
            timeout=AGENT_MODEL_TIMEOUT_SECONDS,
            max_retries=1,
        )
        self._fallback_model = ChatOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.base_url,
            model=settings.model,
            temperature=0.2,
            timeout=FALLBACK_MODEL_TIMEOUT_SECONDS,
            max_retries=1,
        )
        self._agent = create_agent(
            model=self._model,
            tools=[
                build_search_tool(
                    name="search_web",
                    description=(
                        "Use for public-web context such as research trends, project pages,"
                        " datasets, and ecosystem signals."
                        " Not the first choice for paper-grade evidence."
                    ),
                    search_callable=self._search_client.search,
                ),
                build_search_tool(
                    name="search_arxiv",
                    description=(
                        "Use when you need paper-grade technical evidence from recent preprints."
                        " Prefer this over generic web search for technical claims"
                        " and method direction."
                    ),
                    search_callable=self._arxiv_client.search,
                ),
                build_search_tool(
                    name="search_crossref",
                    description=(
                        "Use when you need formal paper metadata, citation leads,"
                        " or published-paper evidence."
                        " Prefer this over generic web search for publication grounding."
                    ),
                    search_callable=self._crossref_client.search,
                ),
            ],
            system_prompt=SYSTEM_PROMPT,
            response_format=ResearchRecommendation,
        )

    def _build_fallback_messages(
        self,
        *,
        history: list[ChatMessage],
        message: str,
        evidence_bundle: dict[str, list[dict[str, str]]],
    ) -> list[dict[str, str]]:
        recent_history = history[-4:]
        history_text = "\n".join(
            f"{item.role}: {item.content}" for item in recent_history
        ) or "无历史上下文。"
        return [
            {"role": "system", "content": FALLBACK_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"最近会话历史：\n{history_text}\n\n"
                    f"当前用户输入：\n{message}\n\n"
                    "外部证据（JSON）：\n"
                    f"{json.dumps(evidence_bundle, ensure_ascii=False)}\n\n"
                    f"{FALLBACK_OUTPUT_SCHEMA}"
                ),
            },
        ]

    def _normalize_evidence(
        self,
        evidence_bundle: dict[str, list[dict[str, str]]],
    ) -> list[EvidenceItem]:
        normalized: list[EvidenceItem] = []
        for source_name in ["web", "arxiv", "crossref"]:
            for item in evidence_bundle.get(source_name, [])[:2]:
                title = item.get("title", "").strip()
                url = item.get("url", "").strip()
                snippet = item.get("snippet", "").strip()
                if title and url and snippet:
                    normalized.append(
                        EvidenceItem(
                            title=title,
                            url=url,
                            snippet=snippet,
                        )
                    )
        if normalized:
            return normalized
        return [
            EvidenceItem(
                title="未获得外部证据",
                url="https://example.com/no-evidence",
                snippet="当前结论主要基于用户输入与有限上下文，仍需人工核验。",
            )
        ]

    def _split_key_points(self, value: str) -> list[str]:
        parts = [
            item.strip(" ;；")
            for item in re.split(r"\d+\)|\d+\.", value)
            if item.strip(" ;；")
        ]
        if parts:
            return parts
        return [item.strip() for item in re.split(r"[；;]", value) if item.strip()]

    def _normalize_fallback_payload(
        self,
        *,
        payload: dict,
        message: str,
        evidence_bundle: dict[str, list[dict[str, str]]],
    ) -> ResearchRecommendation:
        if {"request_summary", "directions", "comparison", "recommended_direction"}.issubset(
            payload
        ):
            return ResearchRecommendation.model_validate(payload)

        candidate_payloads = payload.get("candidate_directions", [])
        recommended_payload = payload.get("most_recommended", {})
        if not candidate_payloads or not recommended_payload:
            raise ValueError("备用模型没有返回可识别的推荐结构。")

        directions: list[CandidateDirection] = []
        comparison: list[str] = []
        for item in candidate_payloads[:3]:
            title = str(item.get("name") or item.get("title") or "未命名方向").strip()
            summary = str(
                item.get("description")
                or item.get("summary")
                or "围绕当前问题给出的一条备选研究路径。"
            ).strip()
            novelty = str(
                item.get("evidence_support")
                or item.get("novelty")
                or "该方向主要依赖已有证据的可落地收敛。"
            ).strip()
            feasibility = str(
                item.get("suitability_for_low_resource")
                or item.get("feasibility")
                or "中"
            ).strip()
            risk_text = str(
                item.get("key_considerations")
                or item.get("risks")
                or "需要进一步人工确认约束条件。"
            )
            risks = self._split_key_points(risk_text)
            directions.append(
                CandidateDirection(
                    title=title,
                    summary=summary,
                    novelty=novelty,
                    feasibility=feasibility,
                    risks=risks,
                )
            )
            comparison.append(
                f"{title}：低资源适配度{feasibility}；关键考虑是{risks[0]}。"
            )

        next_steps = self._split_key_points(
            str(
                recommended_payload.get("implementation_focus")
                or recommended_payload.get("next_steps")
                or "先确认数据、指标与最小实验闭环。"
            )
        )
        if not next_steps:
            next_steps = ["先确认数据、指标与最小实验闭环。"]

        recommended_direction = str(
            recommended_payload.get("name")
            or recommended_payload.get("recommended_direction")
            or directions[0].title
        ).strip()
        recommendation_reason = str(
            recommended_payload.get("reason")
            or recommended_payload.get("recommendation_reason")
            or "它在可行性和收敛速度之间更平衡。"
        ).strip()

        return ResearchRecommendation(
            request_summary=(
                f"用户希望把“{message}”收敛成适合当前阶段推进、并能继续追问细化的研究方向。"
            ),
            directions=directions,
            comparison=comparison,
            recommended_direction=recommended_direction,
            recommendation_reason=recommendation_reason,
            next_steps=next_steps,
            evidence=self._normalize_evidence(evidence_bundle),
        )

    def _fallback_advise(
        self,
        *,
        history: list[ChatMessage],
        message: str,
    ) -> ResearchRecommendation:
        evidence_bundle = {
            "web": self._search_client.search(query=message, max_results=3),
            "arxiv": self._arxiv_client.search(query=message, max_results=3),
            "crossref": self._crossref_client.search(query=message, max_results=3),
        }
        result = self._fallback_model.invoke(
            self._build_fallback_messages(
                history=history,
                message=message,
                evidence_bundle=evidence_bundle,
            )
        )
        if isinstance(result, ResearchRecommendation):
            return result
        content = result.content
        if isinstance(content, str):
            raw_text = content
        else:
            raw_text = "".join(
                item.get("text", "") for item in content if isinstance(item, dict)
            )
        candidate = raw_text.strip()
        if candidate.startswith("```"):
            candidate = candidate.strip("`")
            if "\n" in candidate:
                candidate = candidate.split("\n", 1)[1]
            if candidate.endswith("```"):
                candidate = candidate[:-3].strip()
        json_start = candidate.find("{")
        json_end = candidate.rfind("}")
        if json_start >= 0 and json_end >= json_start:
            candidate = candidate[json_start : json_end + 1]
        payload = json.loads(candidate)
        return self._normalize_fallback_payload(
            payload=payload,
            message=message,
            evidence_bundle=evidence_bundle,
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
                },
                {"recursion_limit": AGENT_RECURSION_LIMIT},
            )
        except GraphRecursionError:
            try:
                return self._fallback_advise(history=history, message=message)
            except Exception as exc:
                raise RuntimeError(
                    "上游模型请求失败，请检查供应商凭证、网络环境或模型可用性。"
                ) from exc
        except Exception:
            try:
                return self._fallback_advise(history=history, message=message)
            except Exception as fallback_exc:
                raise RuntimeError(
                    "上游模型请求失败，请检查供应商凭证、网络环境或模型可用性。"
                ) from fallback_exc
        structured_response = result.get("structured_response")
        if structured_response is None:
            raise RuntimeError("Agent 没有返回结构化结果。")
        return structured_response
