from tavily import TavilyClient
import os

from dotenv import load_dotenv

import os

load_dotenv()


def web_search(query, max_results=8):
    API_KEY = os.getenv('TAVILY_API_KEY')

    if not API_KEY:
        raise ValueError("TAVILY API key not found!")

    client = TavilyClient(api_key=API_KEY)

    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results,
        include_raw_content=True
    )

    results = []

    for result in response.get("results", []):
        results.append({
            "title": result.get("title"),
            "url": result.get("url"),
            "content": result.get("content"),
            "raw_content": result.get("raw_content"),
            "score": result.get("score")
        })

    return results