from typing import TypedDict, List, Dict, Any

class AgentState(TypedDict, total=False):
    company: str
    raw_search_results: List[Dict[str, Any]]
    extracted_metrics: Dict[str, Any]
    analysis_result: Dict[str, Any]
    fact_check_result: Dict[str, Any]
    final_report: str
    logs: List[str]
