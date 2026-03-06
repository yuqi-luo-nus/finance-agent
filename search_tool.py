from tavily import TavilyClient
from config import TAVILY_API_KEY

def search_company_news(company: str, max_results: int = 5):
    client = TavilyClient(api_key=TAVILY_API_KEY)
    query = f"{company} latest earnings revenue profit guidance financial results news"
    response = client.search(
        query=query,
        max_results=max_results
    )
    return response