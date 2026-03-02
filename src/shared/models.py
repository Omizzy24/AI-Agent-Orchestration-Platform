"""Pydantic data models for the platform."""

from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class QueryType(str, Enum):
    FACTUAL = "factual"
    ANALYTICAL = "analytical"
    RESEARCH = "research"
    CONVERSATIONAL = "conversational"


# --- Request Models ---

class AgentSettings(BaseModel):
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    enable_guardrails: bool = True
    max_tokens: int = Field(default=2048, ge=1, le=8192)


class AgentExecutionRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)
    user_id: str = Field(..., min_length=1)
    settings: Optional[AgentSettings] = None

    model_config = ConfigDict(extra="ignore")


# --- Internal Processing Models ---

class ValidationResult(BaseModel):
    is_valid: bool
    errors: list[str] = []
    sanitized_input: str


class ToolResult(BaseModel):
    tool_name: str
    input_data: dict[str, Any]
    output_data: dict[str, Any]
    confidence: float = Field(ge=0.0, le=1.0)
    sources: list[str] = []
    execution_time_ms: int = Field(ge=0)


class GuardrailResult(BaseModel):
    passed: bool
    flags: list[str] = []
    pii_detected: bool = False
    filtered_content: str


# --- Response Models ---

class ResponseData(BaseModel):
    original_input: str
    processed_content: str
    validation_status: str
    guardrail_status: str
    model: str
    tokens_used: int = Field(ge=0)
    query_type: QueryType


class ExecutionMetadata(BaseModel):
    processing_time_ms: int = Field(ge=0)
    nodes_executed: list[str]
    tools_invoked: list[str] = []
    correlation_id: str
    timestamp: datetime
    confidence: Optional[float] = None
    sources: list[str] = []


class AgentExecutionResponse(BaseModel):
    request_id: str
    success: bool
    message: str
    data: Optional[ResponseData] = None
    metadata: Optional[ExecutionMetadata] = None
    workflow_id: str
    execution_time_ms: int = Field(ge=0)


# --- Workflow Models ---

class WorkflowInput(BaseModel):
    request_id: str
    message: str
    user_id: str
    correlation_id: str
    settings: AgentSettings


class WorkflowOutput(BaseModel):
    request_id: str
    success: bool
    response: AgentExecutionResponse
    execution_time_ms: int = Field(ge=0)


class ToolInput(BaseModel):
    tool_name: str
    input_data: dict[str, Any]
    correlation_id: str


# --- Error Response ---

class ErrorResponse(BaseModel):
    request_id: str
    success: bool = False
    message: str
    error_code: Optional[str] = None
