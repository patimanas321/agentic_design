"""Agent-level guardrails as Microsoft Agent Framework middleware (pre, tool and post).

Pass to the agent: Agent(..., middleware=[InputGuard(), ToolGuard({...}), OutputGuard({...})]).
"""
from contextvars import ContextVar

from agent_framework import (
    AgentContext,
    AgentMiddleware,
    AgentResponse,
    Content,
    FunctionInvocationContext,
    FunctionMiddleware,
    Message,
)

from guardrails import MAX_CHARS, check_output, mask_secrets

BLOCKED = "BLOCKED_BY_GUARDRAIL"  # the workflow sends this to a person

# Set per request from trusted code (the hosted agent's parse_input), never from message text.
CUSTOMER_EMAIL: ContextVar[str] = ContextVar("customer_email", default="")


class InputGuard(AgentMiddleware):
    """PRE: runs before the model, including for chat requests that skip the workflow."""

    async def process(self, context: AgentContext, call_next) -> None:
        if sum(len(m.text) for m in context.messages if m.role == "user") > MAX_CHARS + 100:
            context.result = AgentResponse(messages=[Message("assistant", [BLOCKED])])
            return  # not calling call_next means no model call
        context.messages = [
            Message(m.role, [mask_secrets(m.text)[0]]) if m.role == "user" else m
            for m in context.messages
        ]
        await call_next()


class ToolGuard(FunctionMiddleware):
    """TOOL: only listed tools run, and their results are masked and size-limited."""

    def __init__(self, allowed: set[str], max_result_chars: int = 6_000):
        self.allowed = allowed
        self.max_result_chars = max_result_chars

    async def process(self, context: FunctionInvocationContext, call_next) -> None:
        if context.function.name not in self.allowed:
            context.result = "Tool not allowed."
            return
        await call_next()
        result = context.result
        items = result if isinstance(result, list) else [result]
        text = "".join(
            item.text if isinstance(item, Content) and item.type == "text" else str(item)
            for item in items
        )
        context.result = mask_secrets(text)[0][: self.max_result_chars]


class OutputGuard(AgentMiddleware):
    """POST: replaces an unsafe reply. Non-streaming runs only."""

    def __init__(self, allowed_hosts: set[str]):
        self.allowed_hosts = allowed_hosts

    async def process(self, context: AgentContext, call_next) -> None:
        await call_next()
        if context.stream or context.result is None:
            return  # streamed text is already on its way: use the Foundry output guardrail
        if check_output(context.result.text, self.allowed_hosts, CUSTOMER_EMAIL.get()):
            context.result = AgentResponse(messages=[Message("assistant", [BLOCKED])])
