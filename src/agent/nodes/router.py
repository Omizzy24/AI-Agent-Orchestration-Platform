"""Query classification and routing node."""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.agent.state import AgentState
from src.shared.config import get_settings
from src.shared.logging import get_logger
from src.shared.models import QueryType

logger = get_logger("router")

CLASSIFICATION_PROMPT = """Classify the following user query into exactly one category.
Reply with ONLY one word: factual, analytical, research, or conversational.

- factual: Questions seeking specific facts or data points
- analytical: Questions requiring analysis, comparison, or calculation
- research: Questions needing web search or multi-source investigation
- conversational: Greetings, small talk, or simple questions answerable without tools

Query: {query}

Category:"""


def router_node(state: AgentState) -> dict:
    """Classify query type using LLM."""
    try:
        query = state["validation_result"].sanitized_input
        settings = state.get("settings")
        temperature = settings.temperature if settings else 0.7

        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=get_settings().google_api_key,
            temperature=0.0,  # deterministic classification
        )

        response = llm.invoke([
            SystemMessage(content="You are a query classifier. Reply with exactly one word."),
            HumanMessage(content=CLASSIFICATION_PROMPT.format(query=query)),
        ])

        raw = response.content.strip().lower()

        # Map to QueryType
        type_map = {
            "factual": QueryType.FACTUAL,
            "analytical": QueryType.ANALYTICAL,
            "research": QueryType.RESEARCH,
            "conversational": QueryType.CONVERSATIONAL,
        }
        query_type = type_map.get(raw, QueryType.CONVERSATIONAL)

        logger.info("query_classified", query_type=query_type.value, raw_response=raw)

        return {
            "query_type": query_type,
            "nodes_executed": state.get("nodes_executed", []) + ["router"],
        }
    except Exception as e:
        logger.error("routing_failed", error=str(e))
        return {
            "query_type": QueryType.CONVERSATIONAL,
            "nodes_executed": state.get("nodes_executed", []) + ["router"],
            "error": str(e),
        }
