"""Temporal worker configuration and startup."""

import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from src.shared.config import get_settings
from src.shared.logging import get_logger, setup_logging
from src.workflows.activities import execute_agent_graph, execute_tool
from src.workflows.orchestrator import AgentOrchestrationWorkflow
from src.workflows.tool_workflows.analysis import AnalysisWorkflow
from src.workflows.tool_workflows.data_lookup import DataLookupWorkflow
from src.workflows.tool_workflows.web_search import WebSearchWorkflow

logger = get_logger("worker")


async def run_worker() -> None:
    """Start the Temporal worker."""
    settings = get_settings()
    setup_logging(settings.log_level)

    logger.info("worker_starting", address=settings.temporal_address)

    client = await Client.connect(settings.temporal_address)

    worker = Worker(
        client,
        task_queue=settings.temporal_task_queue,
        workflows=[
            AgentOrchestrationWorkflow,
            WebSearchWorkflow,
            DataLookupWorkflow,
            AnalysisWorkflow,
        ],
        activities=[execute_agent_graph, execute_tool],
    )

    logger.info("worker_started", task_queue=settings.temporal_task_queue)
    await worker.run()


if __name__ == "__main__":
    asyncio.run(run_worker())
