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
