import json
from xml.etree import ElementTree

import arxiv
from ddgs import DDGS
from habanero import Crossref
from langchain.tools import tool


class DuckDuckGoSearchClient:
    def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        try:
            with DDGS(timeout=10) as search_client:
                results = list(search_client.text(query, max_results=max_results))
        except Exception:  # noqa: BLE001
            return []
        normalized: list[dict[str, str]] = []
        for item in results:
            normalized.append(
                {
                    "title": item.get("title", "").strip() or "Untitled",
                    "url": item.get("href", "").strip(),
                    "snippet": item.get("body", "").strip() or "No snippet provided.",
                }
            )
        return normalized


def parse_arxiv_feed(xml_payload: str) -> list[dict[str, str]]:
    namespace = {"atom": "http://www.w3.org/2005/Atom"}
    root = ElementTree.fromstring(xml_payload)
    results: list[dict[str, str]] = []
    for entry in root.findall("atom:entry", namespace):
        title = (entry.findtext("atom:title", default="", namespaces=namespace) or "").strip()
        url = (entry.findtext("atom:id", default="", namespaces=namespace) or "").strip()
        summary = (entry.findtext("atom:summary", default="", namespaces=namespace) or "").strip()
        if title and url and summary:
            results.append(
                {
                    "title": " ".join(title.split()),
                    "url": url,
                    "snippet": " ".join(summary.split()),
                }
            )
    return results


def normalize_crossref_items(items: list[dict]) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    for item in items:
        title_list = item.get("title", [])
        title = title_list[0].strip() if title_list else "Untitled"
        url = (item.get("URL") or "").strip()
        venue_list = item.get("container-title", [])
        venue = venue_list[0].strip() if venue_list else "Unknown venue"
        published = item.get("published-print") or item.get("published-online") or {}
        date_parts = published.get("date-parts", [[None]])
        year = date_parts[0][0] if date_parts and date_parts[0] else "Unknown"
        authors = []
        for author in item.get("author", [])[:3]:
            given = (author.get("given") or "").strip()
            family = (author.get("family") or "").strip()
            full_name = " ".join(part for part in [given, family] if part)
            if full_name:
                authors.append(full_name)
        author_text = ", ".join(authors) if authors else "Unknown authors"
        if url:
            results.append(
                {
                    "title": title,
                    "url": url,
                    "snippet": (
                        f"Authors: {author_text}. Venue: {venue}. Year: {year}."
                    ),
                }
            )
    return results


class ArxivSearchClient:
    def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        try:
            client = arxiv.Client(page_size=max_results, delay_seconds=0.0, num_retries=1)
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance,
            )
            results = list(client.results(search))
        except Exception:  # noqa: BLE001
            return []

        normalized: list[dict[str, str]] = []
        for item in results:
            normalized.append(
                {
                    "title": (item.title or "").strip() or "Untitled",
                    "url": (item.entry_id or "").strip(),
                    "snippet": " ".join((item.summary or "").split()) or "No snippet provided.",
                }
            )
        return normalized


class CrossrefSearchClient:
    def __init__(self) -> None:
        self._client = Crossref(ua_string="demo-research-topic-assistant")

    def search(self, query: str, max_results: int = 5) -> list[dict[str, str]]:
        try:
            payload = self._client.works(
                query=query,
                limit=max_results,
                select=[
                    "title",
                    "URL",
                    "container-title",
                    "published-print",
                    "published-online",
                    "author",
                ],
            )
        except Exception:  # noqa: BLE001
            return []

        return normalize_crossref_items(payload.get("message", {}).get("items", []))


def build_search_tool(
    *,
    name: str,
    description: str,
    search_callable,
):
    @tool(name, parse_docstring=False)
    def search_source(query: str, max_results: int = 5) -> str:
        """Execute a bounded search and return JSON results."""

        try:
            results = search_callable(query=query, max_results=max_results)
        except Exception:  # noqa: BLE001
            results = []
        return json.dumps(results, ensure_ascii=True)

    search_source.description = description
    return search_source
