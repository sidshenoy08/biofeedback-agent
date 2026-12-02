
from dotenv import load_dotenv
from pathlib import Path

from .tavily_search import web_search
from .ai_extractor import extract_research


def run_research(topic):
    search_queries = [
        f"{topic} medical devices and hardware manufacturers",
        f"{topic} software applications platforms and technology",
        f"{topic} scientific studies clinical validation research",
        f"{topic} sensors data export API integrations pricing",
    ]

    all_results = []
    seen_urls = set()

    for query in search_queries:
        results = web_search(query)

        for result in results:
            url = result.get("url")

            if url and url not in seen_urls:
                seen_urls.add(url)
                result["search_query"] = query
                all_results.append(result)

    findings = extract_research(topic, all_results)

    return {
        "topic": topic,
        "sources_found": len(all_results),
        "sources": all_results,
        "findings": findings,
    }
