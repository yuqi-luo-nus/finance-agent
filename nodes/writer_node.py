from utils.llm import get_llm
from prompts import WRITER_PROMPT

def writer_node(state):
    llm = get_llm()

    company = state["company"]
    metrics = state.get("extracted_metrics", {})
    analysis = state.get("analysis_result", {})
    fact_check = state.get("fact_check_result", {})

    user_prompt = f"""
Company: {company}

Metrics:
{metrics}

Analysis:
{analysis}

Fact Check:
{fact_check}

Write the final markdown report.
"""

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
