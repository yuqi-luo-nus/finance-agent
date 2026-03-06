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

    print("\n===== FINAL REPORT =====\n")
    print(result["final_report"])

    print("\n===== LOGS =====\n")
    for log in result.get("logs", []):
        print("-", log)

if __name__ == "__main__":
    main()
