"""LangGraph StateGraph construction."""

from langgraph.graph import END, StateGraph

from src.agent.edges.routing import (
    route_after_validation,
    route_by_query_type,
    should_run_guardrails,
)
from src.agent.nodes.formatter import formatter_node
from src.agent.nodes.guardrail import guardrail_node
from src.agent.nodes.input_validator import input_validator_node
from src.agent.nodes.researcher import researcher_node
from src.agent.nodes.router import router_node
from src.agent.nodes.synthesizer import synthesizer_node
from src.agent.state import AgentState
from src.agent.tools.builtin import register_builtin_tools


def build_agent_graph() -> StateGraph:
    """Build and compile the agent StateGraph."""
    register_builtin_tools()

    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("input_validator", input_validator_node)
    graph.add_node("router", router_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("synthesizer", synthesizer_node)
    graph.add_node("guardrail", guardrail_node)
    graph.add_node("formatter", formatter_node)

    # Entry point
    graph.set_entry_point("input_validator")

    # Conditional: after validation → router or formatter (if invalid)
    graph.add_conditional_edges(
        "input_validator",
        route_after_validation,
        {"router": "router", "formatter": "formatter"},
    )

    # Conditional: after router → researcher or synthesizer
    graph.add_conditional_edges(
        "router",
        route_by_query_type,
        {"researcher": "researcher", "synthesizer": "synthesizer"},
    )

    # researcher → synthesizer
    graph.add_edge("researcher", "synthesizer")

    # Conditional: after synthesizer → guardrail or formatter
    graph.add_conditional_edges(
        "synthesizer",
        should_run_guardrails,
        {"guardrail": "guardrail", "formatter": "formatter"},
    )

    # guardrail → formatter
    graph.add_edge("guardrail", "formatter")

    # formatter → END
    graph.add_edge("formatter", END)

    return graph.compile()
