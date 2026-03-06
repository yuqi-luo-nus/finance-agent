from tools.search_tool import search_company_news

def research_node(state):
    company = state["company"]
    results = search_company_news(company)

    logs = state.get("logs", [])
    logs.append(f"Research node fetched {len(results)} search results.")

    return {
        "raw_search_results": results,
        "logs": logs
    }
