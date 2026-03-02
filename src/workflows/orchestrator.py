"""Layer 1: Orchestrator Workflow — wraps entire LangGraph agent execution."""

from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from src.shared.models import WorkflowInput, WorkflowOutput


@workflow.defn
class AgentOrchestrationWorkflow:
    """One workflow per user request. Wraps the LangGraph agent as a single activity."""

    @workflow.run
    async def run(self, input: WorkflowInput) -> WorkflowOutput:
        return await workflow.execute_activity(
            "execute_agent_graph",
            input,
            start_to_close_timeout=timedelta(seconds=120),
            retry_policy=RetryPolicy(
                maximum_attempts=3,
                backoff_coefficient=2.0,
            ),
        )
