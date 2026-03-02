"""Unit tests for tool registry."""

import pytest

from src.agent.tools.registry import ToolDefinition, ToolRegistry
from src.agent.tools.builtin import register_builtin_tools
from src.agent.tools.registry import get_registry
from src.agent.tools.web_search import WebSearchInput
from src.agent.tools.data_lookup import DataLookupInput
from src.agent.tools.analysis import AnalysisInput


class TestToolRegistry:
    def test_register_and_get(self):
        reg = ToolRegistry()
        td = ToolDefinition(
            name="test_tool",
            description="A test tool",
            input_schema=WebSearchInput,
            execute_fn=lambda x: x,
        )
        reg.register(td)
        assert reg.has_tool("test_tool")
        assert reg.get("test_tool").name == "test_tool"

    def test_get_missing_raises(self):
        reg = ToolRegistry()
        with pytest.raises(KeyError):
            reg.get("nonexistent")

    def test_list_tools(self):
        reg = ToolRegistry()
        td = ToolDefinition(name="t1", description="d", input_schema=WebSearchInput, execute_fn=lambda x: x)
        reg.register(td)
        assert len(reg.list_tools()) == 1

    def test_builtin_tools_registered(self):
        register_builtin_tools()
        reg = get_registry()
        assert reg.has_tool("web_search")
        assert reg.has_tool("data_lookup")
        assert reg.has_tool("analysis")
