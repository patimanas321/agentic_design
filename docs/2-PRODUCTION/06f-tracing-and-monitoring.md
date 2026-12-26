# Chapter 6: Tracing and Monitoring

**In one line:** a **trace** shows what happened in *one* request. **Monitoring** shows how *all* requests are doing.

**Why it matters:** an agent can return a wrong answer with no error at all. Without a trace, you can't tell if the search, the tool or the model was at fault.

---

## OpenTelemetry Is Built In

**OpenTelemetry** is the open standard for traces. MAF produces them and Foundry reads them, so you don't write tracing code yourself.

```mermaid
flowchart TD
    A["MAF agent in Foundry<br/>creates OpenTelemetry traces"] --> I[("Application Insights<br/>stores them")]
    I --> F["Foundry portal<br/>view one trace"]
    I --> D["Dashboards and alerts<br/>all requests"]
    I --> E["Live evaluation<br/>score a sample"]

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class A agent
    class I,F,D,E managed
```

---

## What a Trace Looks Like

This is a real MAF trace of one question that used one tool:

```
invoke_agent support                 whole request      2,400 in / 160 out tokens
├── chat gpt-6-luna                  picks a tool       1,200 in /  80 out
├── execute_tool search_docs         searches
└── chat gpt-6-luna                  writes the answer  1,200 in /  80 out
```

(The token numbers are examples.) Each line is a **span**. It has a start, an end and details such as the model, tokens and tool name.

---

## How to Set It Up

| Where your code runs | What to do |
|----------------------|------------|
| **Hosted agent in Foundry** | Connect Application Insights to the project: **Build → Agents → Traces → Connect**. No code needed |
| **Workflow in Azure Functions** | Add the code below, so the workflow and agent show up in one trace |

```python
from azure.monitor.opentelemetry import configure_azure_monitor
from agent_framework.observability import create_resource, enable_instrumentation, get_tracer

configure_azure_monitor(resource=create_resource())   # connection string comes from app settings
enable_instrumentation()                              # MAF spans; message content stays off

async def handle_ticket(ticket_id: str, text: str):
    with get_tracer().start_as_current_span("handle_ticket") as span:
        span.set_attribute("ticket.id", ticket_id)    # so you can search for it
        result = await agent.run(text)
        span.set_attribute("ticket.route", "answered")
        return result
```

**Add your own business details,** such as the ticket ID, the route taken and which check failed. Those are what you'll search for later.

---

## A User Got a Bad Answer. Now What?

1. **Find the trace** by ticket ID or conversation ID.
2. **Check the search:** did it return the right document?
3. **Check the tool:** right tool, right inputs, any error?
4. **Check the model:** did it ignore what it was given?
5. **Fix that one part,** then add the case to your [test set](./06e-evaluation.md).

Save the trace ID with every ticket, so step 1 takes seconds.

---

## What to Monitor

| Area | Watch | Alert when |
|------|-------|------------|
| **Quality** | Evaluation scores, thumbs down, reopened tickets | Score drops below the pass mark |
| **Safety** | Blocked prompts, denied access | Sudden rise |
| **Speed** | P95 total time, time to first word | Above your target |
| **Errors** | Failed runs, failed tools, throttling (429) | Above about 2% |
| **Cost** | Tokens per request | Sudden jump, often an agent stuck in a loop |
| **Business** | Solved without a person | Below target |

**Quality is the one people forget.** An agent can be fast, cheap, error-free and wrong.

---

## Privacy and Cost

| Risk | What to do |
|------|------------|
| **Personal data in traces** | MAF leaves out message content unless you set `ENABLE_SENSITIVE_DATA=true`. Keep it off in production |
| **Foundry's own traces** | These can include prompts and answers. Limit who can read Application Insights, and mask personal data before it reaches the agent |
| **Storage cost** | You pay by data volume. Keep a sample of traces, and set how long to store them |
| **Sampling hides a complaint** | The default may keep only some traces at high volume. Always save key facts, such as decisions and cost, in your own audit record too |

**Trace or audit log?** A trace is for debugging and may be sampled or deleted. An audit log is the official record of decisions and must be complete. Keep both.

---

## In the Interview

> "MAF produces OpenTelemetry traces automatically, and Foundry shows them through Application Insights. Every request has one trace with the model calls, tools, tokens and time, plus my own details like the ticket ID. If a user complains, I open that trace and see whether search, tool or model failed. I alert on quality as well as errors, because an agent can be wrong without failing."

| Follow-up | Answer |
|-----------|--------|
| Why OpenTelemetry? | It's an open standard, so I can switch tools without changing the agent |
| How do you trace across several agents? | They share one trace ID, so everything appears in one tree |
| What would you put on the main dashboard? | Solved without a person, quality score, P95 time, cost per request |

---

**Related:** [Evaluation](./06e-evaluation.md) · [Cost Estimation](./06g-cost-estimation.md) · [Production Deployment](./06c-production-deployment.md)

**Sources:** [Tracing in Foundry](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept) · [Set up tracing](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup) · [Observability in MAF](https://learn.microsoft.com/en-us/agent-framework/agents/observability) · [Agent dashboard](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard) · [Sampling](https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-sampling)
