# Guardrails: Enterprise Agent Implementation

**Interview answer:** "I protect the workflow input, the agent and its tools, then the output and business action. I test and monitor the whole path."

## 1. Workflow input — before calling the agent

- **Authenticate and limit:** For HTTP, put Azure API Management in front of the Azure Function; validate the Entra token, apply `rate-limit-by-key`, and use `validate-content` to reject oversized or invalid requests. Restrict direct access to the function and agent. Apply equivalent checks to non-HTTP entry points.
- **Clean and validate:** In the workflow, check the actual body size and model token budget, strip irrelevant HTML or quoted history, and reject empty, malformed or unsupported inputs. Ask for a shorter message or route oversized/uncertain cases to a person; don't silently truncate.
- **Protect data:** Don't request passwords, tokens or card details. Use local Presidio `PatternRecognizer` rules for known credential formats before sending text to an external service; block or remove detected secrets and ask the user to rotate exposed credentials through the normal security process. Minimize PII and sanitize text before the model, telemetry and any permitted storage.

## 2. Agent input and tools

- **Mask PII:** Use **Azure Language PII** as the managed default: call `TextAnalyticsClient.recognize_pii_entities` in the workflow and in agent middleware for direct calls; send its `redacted_text` onwards. Configure the required entity categories and language. For local processing instead, use **Presidio** `AnalyzerEngine` and `AnonymizerEngine`, with appropriate language models and custom recognizers. Either can miss sensitive data; Azure Language's `Password` category is preview and must be explicitly selected using a supported API version. Azure Language receives the text sent to it.
- **Enforce enterprise DLP when required:** Configure Microsoft Purview DLP policies and add MAF `PurviewChatPolicyMiddleware` last in the chat middleware list, with authenticated user identity from a validated token. It blocks policy violations; it does not replace masking. The documented integration requires Microsoft 365 E5 and pay-as-you-go. Keep enforcement fail-closed; do not enable `ignore_exceptions`.
- **Configure Foundry:** Start with the `Microsoft.DefaultV2` content filters and user prompt attack detection; create a custom guardrail that retains these controls and enables **indirect/document attack detection**. Attach it to the model deployment and to each hosted agent using `rai_config.rai_policy_name` with the full policy resource ID. Hosted-agent content guardrails are **preview** and are not enabled at the agent boundary unless attached. For the Invocations protocol also configure moderation paths/selectors.
- **Constrain tools:** Give the agent only required tools and least-privilege managed identity. In MAF function middleware and the tool backend, validate arguments and authorize each operation against the trusted user identity; never trust an ID chosen by the model. Sanitize tool results. Enable Foundry tool-call and tool-response controls where supported; for other tools, submit untrusted results as `documents` to the Azure AI Content Safety **Prompt Shields API** and block or escalate detected attacks in code. Configure hosted-agent egress to allow only required destinations.

## 3. Agent output and workflow action

- **Before replying:** Use Foundry output content filtering and synchronous output moderation; validate the response schema and screen for sensitive data before release. On a block, invalid output or required scanner failure, return a safe message or route to a person, not the unchecked content.
- **Before acting:** In trusted backend code, recheck authorization and business rules, require human approval for high-impact actions, and use an idempotency key to avoid duplicate actions. Do not execute actions from unvalidated model output.

## 4. Test and operate

- In Foundry, run safety evaluations and red-team tests before release and after changes. Test direct and indirect attacks, oversized and junk inputs, passwords/PII, unauthorized tools, output leaks, and legitimate requests across supported languages.
- Verify policy attachment **and actual blocking**, tool coverage and protocol paths. Foundry hosted-agent safety can fail open on a bad policy or service error: use an independent enforcement layer for mandatory controls and explicitly test outage behavior.
- Send guardrail decisions, errors and policy/version IDs—not raw prompts or secrets—to Application Insights; alert on failures, review false positives and incidents, and maintain a kill switch and human fallback.

**References:** [Foundry defaults](https://learn.microsoft.com/en-us/azure/foundry/guardrails/default-safety-policies) · [Hosted-agent setup and limits](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/add-hosted-agent-guardrails) · [Supported tool screening](https://learn.microsoft.com/en-us/azure/foundry/guardrails/intervention-points) · [Azure Language PII](https://learn.microsoft.com/en-us/azure/ai-services/language-service/personally-identifiable-information/how-to/redact-text-pii) · [Presidio](https://presidio.dataprivacystack.org/) · [Purview middleware](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/middleware/purview) · [Foundry evaluations](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/evaluate-agent)
