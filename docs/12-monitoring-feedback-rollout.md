# 12. Monitoring, Feedback and Rollout

**A trace shows one request. Monitoring shows all of them.**

## Tracing

MAF creates **OpenTelemetry** traces, **Application Insights** stores them, and **Foundry** shows them. No extra code for hosted agents.

```
invoke_agent support           whole request
├── chat                       picks a tool
├── execute_tool search_docs   searches
└── chat                       writes the answer
```

**"A user got a bad answer":** find the trace by ticket ID → was the search right? → the tool? → the model? → fix that part → add it to the test set.

## What to watch

| Area | Alert when |
|------|------------|
| **Quality** | Scores drop, thumbs down or reopened tickets rise |
| **Safety** | Blocked or denied requests jump |
| **Speed** | P95 above target |
| **Errors** | Failed tools, throttling |
| **Cost** | Tokens per request jump: often a loop |
| **Business** | Fewer solved without a person |

**An agent can be fast, cheap, error-free and wrong.** Always watch quality.

## Feedback loop

**Signal → find the cause → fix → add to the test set → test → release.** Reviewed weekly.

| Signal | Usual fix |
|--------|-----------|
| No document found | Write one |
| Person changed the answer | Improve instructions or a rule |
| Sent to the wrong team | Improve the classification skill |

It doesn't retrain itself. People approve every change.

## Rollout

| Step | What happens |
|------|--------------|
| **1. Shadow** | Runs, but sends nothing. Compare with people |
| **2. Pilot** | One team or 10%. Risky actions need a click |
| **3. Expand** | Grow while quality holds |

Version the agent, prompt, model and skill together. **A Foundry endpoint serves one version at a time,** so your app splits the traffic. Keep an **off switch** that sends everything to people.

## What goes wrong

- Personal data in traces: keep message content off, limit who can read them
- Sampled traces used as the audit log
- Everyone gets the new version at once

> **Say:** "Shadow, pilot, everyone. If quality drops, I roll back, and every failure becomes a new test case."
