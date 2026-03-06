from pathlib import Path
import textwrap

PROJECT_ROOT = Path.cwd()

files = {
    ".env.example": """
DEEPSEEK_API_KEY=your_deepseek_api_key
TAVILY_API_KEY=your_tavily_api_key
""",

    ".gitignore": """
venv/
__pycache__/
*.pyc
.env
.ipynb_checkpoints/
outputs/*.md
outputs/*.json
""",

    "requirements.txt": """
langgraph
langchain
langchain-core
langchain-deepseek
tavily-python
python-dotenv
pandas
pydantic
jupyter
ipykernel
""",

    "README.md": """
# Finance Agent (DeepSeek + LangGraph + Tavily)

An agentic financial research assistant built with:
- DeepSeek
- LangGraph
- Tavily

## Features
- Search latest company news
- Extract financial metrics
- Compute simple growth analysis
- Fact check extracted numbers
- Generate markdown investment memo

## Setup

1. Create and activate virtual environment
2. Install dependencies:
   pip install -r requirements.txt
3. Copy `.env.example` to `.env`
4. Fill in:
   - DEEPSEEK_API_KEY
   - TAVILY_API_KEY

## Run

python agent.py
""",

    "config.py": """
import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-chat")
""",

    "state.py": """
from typing import TypedDict, List, Dict, Any

class AgentState(TypedDict, total=False):
    company: str
    raw_search_results: List[Dict[str, Any]]
    extracted_metrics: Dict[str, Any]
    analysis_result: Dict[str, Any]
    fact_check_result: Dict[str, Any]
    final_report: str
    logs: List[str]
""",

    "prompts.py": '''
SUMMARIZE_PROMPT = """
You are a financial research assistant.

Your job is to extract financial data from retrieved company news snippets.

Return valid JSON only with this schema:
{
  "revenue_current": number or null,
  "revenue_previous": number or null,
  "profit_current": number or null,
  "profit_previous": number or null,
  "guidance": string or null,
  "key_risks": [string, string, ...]
}

Rules:
- If a value is missing, use null.
- Do not invent numbers.
- Return JSON only, no markdown.
"""

WRITER_PROMPT = """
You are an investment memo writer.

Write a concise professional markdown report with sections:
1. Company
2. Key Findings
3. Financial Metrics
4. Analysis
5. Fact Check
6. Risks
7. Final Take

Be clear, short, and professional.
"""
''',

    "agent.py": """
from langgraph.graph import StateGraph, END
from state import AgentState
from nodes.research_node import research_node
from nodes.summarize_node import summarize_node
from nodes.audit_node import audit_node
from nodes.writer_node import writer_node

def build_graph():
    workflow = StateGraph(AgentState)
    workflow.add_node("researcher", research_node)
    workflow.add_node("summarizer", summarize_node)
    workflow.add_node("auditor", audit_node)
    workflow.add_node("writer", writer_node)

    workflow.set_entry_point("researcher")
    workflow.add_edge("researcher", "summarizer")
    workflow.add_edge("summarizer", "auditor")
    workflow.add_edge("auditor", "writer")
    workflow.add_edge("writer", END)

    return workflow.compile()

def main():
    app = build_graph()
    company = input("Enter company name: ").strip()

    initial_state = {
        "company": company,
        "logs": []
    }

    result = app.invoke(initial_state)

    print("\\n===== FINAL REPORT =====\\n")
    print(result["final_report"])

    print("\\n===== LOGS =====\\n")
    for log in result.get("logs", []):
        print("-", log)

if __name__ == "__main__":
    main()
""",

    "tools/__init__.py": "",

    "tools/search_tool.py": """
from tavily import TavilyClient
from config import TAVILY_API_KEY

def search_company_news(company: str, max_results: int = 5):
    client = TavilyClient(api_key=TAVILY_API_KEY)
    query = f"{company} latest earnings revenue profit guidance financial results news"
    response = client.search(query=query, max_results=max_results)
    return response.get("results", [])
""",

    "tools/analysis_tool.py": """
def safe_growth(current, previous):
    if previous in [0, None]:
        return None
    return round((current - previous) / previous * 100, 2)

def analyze_metrics(metrics: dict) -> dict:
    revenue_current = metrics.get("revenue_current")
    revenue_previous = metrics.get("revenue_previous")
    profit_current = metrics.get("profit_current")
    profit_previous = metrics.get("profit_previous")

    revenue_yoy = safe_growth(revenue_current, revenue_previous)
    profit_yoy = safe_growth(profit_current, profit_previous)

    comments = []
    if revenue_yoy is not None:
        comments.append(f"Revenue YoY: {revenue_yoy}%")
    else:
        comments.append("Revenue YoY: unavailable")

    if profit_yoy is not None:
        comments.append(f"Profit YoY: {profit_yoy}%")
    else:
        comments.append("Profit YoY: unavailable")

    return {
        "revenue_yoy_pct": revenue_yoy,
        "profit_yoy_pct": profit_yoy,
        "comment": " | ".join(comments)
    }
""",

    "tools/fact_check_tool.py": """
def fact_check_metrics(metrics: dict, raw_results: list) -> dict:
    evidence_text = " ".join(
        [
            (item.get("title") or "") + " " + (item.get("content") or "")
            for item in raw_results
        ]
    ).lower()

    checked = {}
    for key, value in metrics.items():
        if key in ["guidance", "key_risks"]:
            continue

        if value is None:
            checked[key] = {"value": value, "verified": False}
            continue

        checked[key] = {
            "value": value,
            "verified": str(value).lower() in evidence_text
        }

    all_verified = all(item["verified"] for item in checked.values() if item["value"] is not None)

    return {
        "items": checked,
        "all_verified": all_verified
    }
""",

    "utils/__init__.py": "",

    "utils/llm.py": """
from langchain_deepseek import ChatDeepSeek
from config import DEEPSEEK_API_KEY, MODEL_NAME

def get_llm():
    return ChatDeepSeek(
        model=MODEL_NAME,
        api_key=DEEPSEEK_API_KEY,
        temperature=0
    )
""",

    "nodes/__init__.py": "",

    "nodes/research_node.py": """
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
""",

    "nodes/summarize_node.py": """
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

    match = re.search(r"\\{.*\\}", text, re.DOTALL)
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

    context = "\\n\\n".join([
        f"Title: {item.get('title', '')}\\nContent: {item.get('content', '')}"
        for item in raw_results
    ])

    user_prompt = f\"\"\"
Company: {company}

Retrieved content:
{context}

Extract the financial metrics into JSON.
\"\"\"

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
""",

    "nodes/audit_node.py": """
from tools.analysis_tool import analyze_metrics
from tools.fact_check_tool import fact_check_metrics

def audit_node(state):
    metrics = state.get("extracted_metrics", {})
    raw_results = state.get("raw_search_results", [])

    analysis_result = analyze_metrics(metrics)
    fact_check_result = fact_check_metrics(metrics, raw_results)

    logs = state.get("logs", [])
    logs.append("Audit node completed analysis and fact check.")

    return {
        "analysis_result": analysis_result,
        "fact_check_result": fact_check_result,
        "logs": logs
    }
""",

    "nodes/writer_node.py": """
from utils.llm import get_llm
from prompts import WRITER_PROMPT

def writer_node(state):
    llm = get_llm()

    company = state["company"]
    metrics = state.get("extracted_metrics", {})
    analysis = state.get("analysis_result", {})
    fact_check = state.get("fact_check_result", {})

    user_prompt = f\"\"\"
Company: {company}

Metrics:
{metrics}

Analysis:
{analysis}

Fact Check:
{fact_check}

Write the final markdown report.
\"\"\"

    response = llm.invoke([
        ("system", WRITER_PROMPT),
        ("human", user_prompt)
    ])

    logs = state.get("logs", [])
    logs.append("Writer node generated final markdown report.")

    return {
        "final_report": response.content,
        "logs": logs
    }
""",
}

def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).lstrip(), encoding="utf-8")
    print(f"[OK] {path}")

def main():
    for relative_path, content in files.items():
        write_file(PROJECT_ROOT / relative_path, content)

    print("\\nAll project files have been generated successfully.")

if __name__ == "__main__":
    main()