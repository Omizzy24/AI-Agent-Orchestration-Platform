"""Guardrail node — PII detection, content filtering, disclaimers."""

import re

from src.agent.state import AgentState
from src.shared.logging import get_logger
from src.shared.models import GuardrailResult

logger = get_logger("guardrail")

PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "ssn": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "phone": re.compile(r"\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}"),
}

SENSITIVE_TOPICS = {
    "financial": [
        "invest", "stock", "trading", "financial advice", "portfolio",
        "cryptocurrency", "bitcoin", "forex",
    ],
    "medical": [
        "diagnosis", "treatment", "medication", "symptoms", "medical advice",
        "prescription", "dosage", "surgery",
    ],
    "legal": [
        "legal advice", "lawsuit", "attorney", "liability", "court",
        "contract", "sue", "litigation",
    ],
}

DISCLAIMERS = {
    "financial": "⚠️ Disclaimer: This is not financial advice. Consult a qualified financial advisor.",
    "medical": "⚠️ Disclaimer: This is not medical advice. Consult a healthcare professional.",
    "legal": "⚠️ Disclaimer: This is not legal advice. Consult a qualified attorney.",
}


def guardrail_node(state: AgentState) -> dict:
    """Apply safety guardrails to the LLM response."""
    try:
        settings = state.get("settings")
        if settings and not settings.enable_guardrails:
            logger.info("guardrails_skipped")
            return {
                "guardrail_result": GuardrailResult(
                    passed=True, filtered_content=state.get("llm_response", "")
                ),
                "nodes_executed": state.get("nodes_executed", []) + ["guardrail"],
            }

        content = state.get("llm_response", "")
        flags: list[str] = []
        pii_detected = False
        filtered = content

        # PII detection
        for pii_type, pattern in PII_PATTERNS.items():
            if pattern.search(content):
                pii_detected = True
                flags.append(f"pii_{pii_type}")
                filtered = pattern.sub(f"[REDACTED_{pii_type.upper()}]", filtered)

        # Sensitive topic disclaimers
        content_lower = content.lower()
        disclaimers_to_add = []
        for topic, keywords in SENSITIVE_TOPICS.items():
            if any(kw in content_lower for kw in keywords):
                flags.append(f"sensitive_{topic}")
                disclaimers_to_add.append(DISCLAIMERS[topic])

        if disclaimers_to_add:
            filtered = filtered + "\n\n" + "\n".join(disclaimers_to_add)

        passed = True  # PII is redacted, not blocked

        logger.info(
            "guardrails_applied",
            pii_detected=pii_detected,
            flags=flags,
            passed=passed,
        )

        return {
            "guardrail_result": GuardrailResult(
                passed=passed,
                flags=flags,
                pii_detected=pii_detected,
                filtered_content=filtered,
            ),
            "nodes_executed": state.get("nodes_executed", []) + ["guardrail"],
        }
    except Exception as e:
        logger.error("guardrail_failed", error=str(e))
        return {
            "guardrail_result": GuardrailResult(
                passed=False,
                flags=["guardrail_error"],
                filtered_content="An error occurred during safety checks.",
            ),
            "nodes_executed": state.get("nodes_executed", []) + ["guardrail"],
            "error": str(e),
        }
