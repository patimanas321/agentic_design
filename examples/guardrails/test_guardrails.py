"""Tests. Run: pip install agent-framework-core pytest && pytest"""
import asyncio

from agent_framework import (
    Agent,
    BaseChatClient,
    ChatResponse,
    Content,
    Executor,
    FunctionInvocationLayer,
    Message,
    WorkflowContext,
    handler,
    tool,
)

from guardrails import Checked, check_input, check_output, mask_for_logs, mask_secrets
from middleware import BLOCKED, CUSTOMER_EMAIL, InputGuard, OutputGuard, ToolGuard
from workflow_guard import build_guarded_intake


# ---------- shared checks

def test_masks_cards_passwords_and_keys():
    text, found = mask_secrets(
        "Card 4111 1111 1111 1111 CVV 123, my password is Summer2024! key sk-abcdefghijklmnopqrstuv"
    )
    assert "4111 1111" not in text and "Summer2024" not in text and "sk-abc" not in text
    assert "[CARD ****1111]" in text and "123" not in text
    assert {"card", "cvv", "password", "token"} <= set(found)


def test_leaves_ordinary_text_alone():
    for text in [
        "My password is not working",
        "I forgot my password, please reset it",
        "Order 1234567890123 has not arrived",  # fails the card checksum
        "Your password is reset.",
        "To reset your password: https://help.contoso.com/reset",
        "The password is case-sensitive",
    ]:
        assert mask_secrets(text) == (text, [])


def test_masks_the_ways_people_actually_write_passwords():
    for text in [
        "my password is: Summer2024",
        "Password:Hunter22",
        "my current password is sunshine",
        "PIN is 4821",
    ]:
        masked, found = mask_secrets(text)
        assert found == ["password"] and masked.endswith("[PASSWORD]"), text


def test_real_messages_are_not_junk():
    assert check_input("我忘记了密码请帮我重置").action == "process"
    assert check_input("Order 123456789012 late").action == "process"


def test_logs_hide_contact_details():
    masked = mask_for_logs("Mail me at ana@example.com or call +1 415 555 0100")
    assert "ana@" not in masked and "0100" not in masked


def test_junk_and_loops():
    assert check_input("").action == "ask_for_details"
    assert check_input("help").action == "ask_for_details"
    assert check_input("#$%^&*()_+ 12345 !!!!").action == "human"
    assert check_input("I am away", {"Auto-Submitted": "auto-replied"}).action == "drop"


def test_large_input():
    long = "my order is late. " * 700
    trimmed = check_input(long)
    assert trimmed.reason == "trimmed" and len(trimmed.text) < 8_100
    assert check_input("my order is late. " * 2_000).action == "human"
    assert check_input("x " * 600_000).action == "human"


def test_strips_quoted_history_and_html():
    email = "<div>Where is my order?</div><br>On Monday, Support wrote:<br>Old secret text"
    assert check_input(email).text == "Where is my order?"


def test_output_checks():
    hosts = {"help.contoso.com", "contoso.com"}
    assert check_output("See https://help.contoso.com. Or write to support@contoso.com.", hosts) == []
    assert "link_not_allowed" in check_output("See https://help.contoso.com@evil.example/x", hosts)
    assert "someone_elses_email" in check_output("Ask bob@other.com", hosts, "ana@example.com")
    assert "secret_in_reply" in check_output("Your password is Hunter22", hosts)


# ---------- agent middleware, with a fake model

class FakeClient(FunctionInvocationLayer, BaseChatClient):
    def __init__(self, reply="All good.", call_tool=False):
        super().__init__()
        self.reply, self.call_tool, self.seen = reply, call_tool, []

    def _inner_get_response(self, *, messages, stream, options, **kwargs):
        self.seen.append(list(messages))
        results = [c for m in messages for c in m.contents if c.type == "function_result"]

        async def respond():
            if self.call_tool and not results:
                call = Content.from_function_call(call_id="1", name="get_notes", arguments="{}")
                return ChatResponse(messages=[Message("assistant", [call])])
            return ChatResponse(messages=[Message("assistant", [self.reply])])

        return respond()


@tool
def get_notes() -> str:
    """Return account notes."""
    return "Customer said: my password is Winter2024!"


def run(client, text, *middleware, tools=None):
    agent = Agent(client=client, tools=tools, middleware=list(middleware))
    return asyncio.run(agent.run(text))


def test_pre_masks_before_the_model_sees_it():
    client = FakeClient()
    run(client, "my password is Summer2024!", InputGuard())
    assert "Summer2024" not in client.seen[0][-1].text


def test_pre_blocks_oversized_input_without_a_model_call():
    client = FakeClient()
    result = run(client, "a" * 9_000, InputGuard())
    assert result.text == BLOCKED and client.seen == []


def test_tool_results_are_masked():
    client = FakeClient(call_tool=True)
    run(client, "check my account", ToolGuard({"get_notes"}), tools=[get_notes])
    sent_back = str([c.result for m in client.seen[1] for c in m.contents if c.type == "function_result"])
    assert "[PASSWORD]" in sent_back and "Winter2024" not in sent_back


def test_unlisted_tool_does_not_run():
    client = FakeClient(call_tool=True)
    run(client, "check my account", ToolGuard(set()), tools=[get_notes])
    sent_back = str([c.result for m in client.seen[1] for c in m.contents if c.type == "function_result"])
    assert "Tool not allowed" in sent_back and "Customer said" not in sent_back


def test_post_blocks_unsafe_reply():
    client = FakeClient(reply="Click https://evil.example/login")
    assert run(client, "help me please", OutputGuard({"help.contoso.com"})).text == BLOCKED
    assert run(FakeClient(), "help me please", OutputGuard(set())).text == "All good."


def test_post_allows_the_customers_own_email():
    reply = "We sent it to ana@example.com."
    token = CUSTOMER_EMAIL.set("ana@example.com")
    try:
        assert run(FakeClient(reply=reply), "where did it go?", OutputGuard(set())).text == reply
    finally:
        CUSTOMER_EMAIL.reset(token)
    assert run(FakeClient(reply=reply), "where did it go?", OutputGuard(set())).text == BLOCKED


# ---------- workflow level

class Sink(Executor):
    @handler
    async def run(self, checked: Checked, ctx: WorkflowContext[None, tuple]) -> None:
        await ctx.yield_output((self.id, checked.text))


def test_workflow_routes_each_verdict():
    def route(body, headers=None):
        sinks = [Sink(id=name) for name in ("classify", "ask", "human", "drop")]
        workflow = build_guarded_intake(*sinks)
        result = asyncio.run(workflow.run({"body": body, "headers": headers}))
        return result.get_outputs()[0]

    assert route("my password is: Summer2024, help") == ("classify", "my password is: [PASSWORD] help")
    assert route("help")[0] == "ask"
    assert route("#$%^&*()_+ !!!!")[0] == "human"
    assert route("I am away", {"Auto-Submitted": "auto-replied"})[0] == "drop"
