import json
import re
from utils.llm import get_llm
from prompts import SUMMARIZE_PROMPT

def _extract_json(text: str):
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass

    return {
        "revenue_current": None,
        "revenue_previous": None,
        "profit_current": None,
        "profit_previous": None,
        "guidance": None,
        "key_risks": ["Parsing failed"]
    }

def summarize_node(state):
    llm = get_llm()
    company = state["company"]
    raw_results = state.get("raw_search_results", [])

    context = "\n\n".join([
        f"Title: {item.get('title', '')}\nContent: {item.get('content', '')}"
        for item in raw_results
    ])

    user_prompt = f"""
Company: {company}

Retrieved content:
{context}

Extract the financial metrics into JSON.
"""

    response = llm.invoke([
        ("system", SUMMARIZE_PROMPT),
        ("human", user_prompt)
    ])

    metrics = _extract_json(response.content)

    logs = state.get("logs", [])
    logs.append("Summarize node extracted financial metrics.")

    return {
        "extracted_metrics": metrics,
        "logs": logs
    }
