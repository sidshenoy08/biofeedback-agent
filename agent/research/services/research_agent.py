from .tavily_search import web_search
from .ai_extractor import extract_research


def run_research():
    # search_queries = [
    #     f"{topic} medical devices and hardware manufacturers",
    #     f"{topic} software applications platforms and technology",
    #     f"{topic} scientific studies clinical validation research",
    #     f"{topic} sensors data export API integrations pricing",
    # ]
    search_query = "Research wearable devices that measure heart rate variability (HRV) and provide biofeedback capabilities"

    all_results = []
    seen_urls = set()

    # for query in search_queries:
    results = web_search(search_query)

    for result in results:
        url = result.get("url")

        if url and url not in seen_urls:
            seen_urls.add(url)
            result["search_query"] = search_query
            all_results.append(result)

    findings = extract_research(search_query, all_results)

    return {
        "topic": search_query,
        "sources_found": len(all_results),
        "sources": all_results,
        "findings": findings,
    }
