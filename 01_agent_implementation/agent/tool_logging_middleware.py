from collections.abc import Awaitable, Callable
from typing import Any

from langchain.agents.middleware import AgentState, before_agent, wrap_tool_call
from langchain.messages import ToolMessage
from langchain.tools.tool_node import ToolCallRequest
from langgraph.runtime import Runtime
from langgraph.types import Command

from config.logging import logger

@before_agent
async def log_request_thread_id(
    _state: AgentState,
    runtime: Runtime,
) -> dict[str, Any] | None:
    logger.info(
        "New request received (thread_id=%s)",
        runtime.execution_info.thread_id,
    )
    return None


@wrap_tool_call
async def log_tool_calls(
    request: ToolCallRequest,
    handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | Command]],
) -> ToolMessage | Command:
    tool_call = request.tool_call
    logger.info(
        "Tool call: %s (id=%s, args=%s)",
        tool_call["name"],
        tool_call.get("id"),
        tool_call.get("args", {}),
    )
    return await handler(request)
