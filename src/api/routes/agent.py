"""Agent execution endpoints."""

import time
import uuid

from fastapi import APIRouter, Depends
from temporalio.client import Client

from src.api.dependencies import get_temporal_client
from src.shared.config import get_settings
from src.shared.errors import TemporalConnectionError
from src.shared.logging import bind_correlation_id, get_logger
from src.shared.models import (
    AgentExecutionRequest,
    AgentExecutionResponse,
    AgentSettings,
    ErrorResponse,
    WorkflowInput,
)

logger = get_logger("routes.agent")
router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/execute", response_model=AgentExecutionResponse)
async def execute_agent(
    request: AgentExecutionRequest,
    temporal: Client = Depends(get_temporal_client),
):
    """Execute an agent query via Temporal workflow."""
    correlation_id = str(uuid.uuid4())
    request_id = str(uuid.uuid4())
    bind_correlation_id(correlation_id)
    start = time.time()

    logger.info("request_received", user_id=request.user_id, message_length=len(request.message))

    try:
        settings = get_settings()
        workflow_input = WorkflowInput(
            request_id=request_id,
            message=request.message,
            user_id=request.user_id,
            correlation_id=correlation_id,
            settings=request.settings or AgentSettings(),
        )

        workflow_id = f"agent-{request_id}"
        result = await temporal.execute_workflow(
            "AgentOrchestrationWorkflow",
            workflow_input,
            id=workflow_id,
            task_queue=settings.temporal_task_queue,
        )

        elapsed = int((time.time() - start) * 1000)
        response = result.response
        response.workflow_id = workflow_id
        response.execution_time_ms = elapsed

        logger.info("request_complete", request_id=request_id, elapsed_ms=elapsed)
        return response

    except Exception as e:
        if "connection" in str(e).lower() or "unavailable" in str(e).lower():
            raise TemporalConnectionError(f"Temporal server unavailable: {e}")
        logger.error("request_failed", error=str(e))
        elapsed = int((time.time() - start) * 1000)
        return AgentExecutionResponse(
            request_id=request_id,
            success=False,
            message=f"Execution error: {str(e)}",
            workflow_id="",
            execution_time_ms=elapsed,
        )


@router.get("/status/{workflow_id}")
async def get_workflow_status(
    workflow_id: str,
    temporal: Client = Depends(get_temporal_client),
):
    """Get the status of a workflow execution."""
    try:
        handle = temporal.get_workflow_handle(workflow_id)
        desc = await handle.describe()
        return {
            "workflow_id": workflow_id,
            "status": desc.status.name if desc.status else "UNKNOWN",
            "start_time": str(desc.start_time) if desc.start_time else None,
            "close_time": str(desc.close_time) if desc.close_time else None,
        }
    except Exception as e:
        return {"workflow_id": workflow_id, "status": "NOT_FOUND", "error": str(e)}
