"""Synthesizer node — generates natural language response via LLM."""

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from src.agent.state import AgentState
from src.shared.config import get_settings
from src.shared.logging import get_logger

logger = get_logger("synthesizer")

SYNTHESIS_PROMPT = """You are a helpful AI research assistant. Answer the user's query using the provided context.
If tool results are provided, incorporate them into your answer with source attribution.
Be concise, accurate, and helpful.

User Query: {query}

{tool_context}

Provide a clear, well-structured answer:"""


def synthesizer_node(state: AgentState) -> dict:
    """Generate response using LLM with optional tool context."""
    try:
        query = state.get("validation_result")
        sanitized = query.sanitized_input if query else state["message"]
        settings = state.get("settings")
        temperature = settings.temperature if settings else 0.7
        max_tokens = settings.max_tokens if settings else 2048
        tool_results = state.get("tool_results", [])

        # Build tool context
        tool_context = ""
        if tool_results:
            parts = []
            for tr in tool_results:
                parts.append(f"[{tr.tool_name}] {tr.output_data}")
            tool_context = "Tool Results:\n" + "\n".join(parts)
        else:
            tool_context = "No tool results available. Answer from your knowledge."

        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=get_settings().google_api_key,
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        response = llm.invoke([
            SystemMessage(content="You are a helpful AI research assistant."),
            HumanMessage(content=SYNTHESIS_PROMPT.format(
                query=sanitized,
                tool_context=tool_context,
            )),
        ])

        llm_response = response.content.strip()
        logger.info("synthesis_complete", response_length=len(llm_response))

        return {
            "llm_response": llm_response,
            "nodes_executed": state.get("nodes_executed", []) + ["synthesizer"],
        }
    except Exception as e:
        logger.error("synthesis_failed", error=str(e))
        return {
            "llm_response": "I apologize, but I was unable to generate a response. Please try again.",
            "nodes_executed": state.get("nodes_executed", []) + ["synthesizer"],
            "error": str(e),
        }
