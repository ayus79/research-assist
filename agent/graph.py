from langgraph.graph import StateGraph, START, END
from agent.state import ResearchState
from agent.nodes import plan_node, research_node, evaluate_node, synthesize_node
from core.config import settings


def _should_continue(state: ResearchState) -> str:
    if (
        state["evaluation"] == "sufficient"
        or state["loops"] >= settings.max_research_loops
    ):
        return "synthesize"
    return "research"


workflow = StateGraph(ResearchState)

workflow.add_node("plan", plan_node)
workflow.add_node("research", research_node)
workflow.add_node("evaluate", evaluate_node)
workflow.add_node("synthesize", synthesize_node)

workflow.add_edge(START, "plan")
workflow.add_edge("plan", "research")
workflow.add_edge("research", "evaluate")
workflow.add_conditional_edges("evaluate", _should_continue)
workflow.add_edge("synthesize", END)

research_graph = workflow.compile()
