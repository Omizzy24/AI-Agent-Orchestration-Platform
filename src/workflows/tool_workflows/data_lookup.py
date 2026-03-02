"""Layer 2: Data Lookup child workflow."""

from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from src.shared.models import ToolInput, ToolResult


@workflow.defn
class DataLookupWorkflow:
    @workflow.run
    async def run(self, input: ToolInput) -> ToolResult:
        return await workflow.execute_activity(
            "execute_tool",
            args=[input.tool_name, input.input_data, input.correlation_id],
            start_to_close_timeout=timedelta(seconds=30),
            retry_policy=RetryPolicy(maximum_attempts=3, backoff_coefficient=2.0),
        )
