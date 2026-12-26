"""Workflow-level guardrail: the first executor of the intake workflow.

Only "process" reaches the model. Everything else is decided in code.
"""
from agent_framework import Case, Default, Executor, WorkflowBuilder, WorkflowContext, handler

from guardrails import Checked, check_input


class InputGuardExecutor(Executor):
    @handler
    async def run(self, request: dict, ctx: WorkflowContext[Checked]) -> None:
        await ctx.send_message(check_input(request.get("body", ""), request.get("headers")))


def build_guarded_intake(classify: Executor, ask: Executor, human: Executor, drop: Executor):
    guard = InputGuardExecutor(id="input_guard_executor")
    return (
        WorkflowBuilder(start_executor=guard)
        .add_switch_case_edge_group(guard, [
            Case(condition=lambda c: c.action == "process", target=classify),
            Case(condition=lambda c: c.action == "ask_for_details", target=ask),
            Case(condition=lambda c: c.action == "drop", target=drop),
            Default(target=human),
        ])
        .build()
    )
