from demo.research.infrastructure.search import (
    build_search_tool,
    normalize_crossref_items,
    parse_arxiv_feed,
)


def test_parse_arxiv_feed_normalizes_entries() -> None:
    xml_payload = """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <title>Clinical Vision Transformers for Screening</title>
        <id>http://arxiv.org/abs/2501.12345v1</id>
        <summary>
          We study lightweight screening pipelines for low-resource clinics.
        </summary>
      </entry>
    </feed>
    """

    results = parse_arxiv_feed(xml_payload)

    assert results == [
        {
            "title": "Clinical Vision Transformers for Screening",
            "url": "http://arxiv.org/abs/2501.12345v1",
            "snippet": "We study lightweight screening pipelines for low-resource clinics.",
        }
    ]


def test_normalize_crossref_items_builds_readable_snippets() -> None:
    items = [
        {
            "title": ["A practical diabetic retinopathy benchmark"],
            "URL": "https://doi.org/10.1000/example",
            "container-title": ["Journal of Medical AI"],
            "published-print": {"date-parts": [[2025, 4, 1]]},
            "author": [
                {"family": "Chen", "given": "Rui"},
                {"family": "Singh", "given": "Anika"},
            ],
        }
    ]

    results = normalize_crossref_items(items)

    assert results == [
        {
            "title": "A practical diabetic retinopathy benchmark",
            "url": "https://doi.org/10.1000/example",
            "snippet": "Authors: Rui Chen, Anika Singh. Venue: Journal of Medical AI. Year: 2025.",
        }
    ]


def test_build_search_tool_returns_empty_list_when_backend_fails() -> None:
    def exploding_search(*, query: str, max_results: int = 5):
        raise RuntimeError("boom")

    search_tool = build_search_tool(
        name="search_test",
        description="Test search tool",
        search_callable=exploding_search,
    )

    result = search_tool.invoke({"query": "test", "max_results": 2})

    assert result == "[]"
