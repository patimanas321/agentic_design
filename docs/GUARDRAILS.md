# Guardrails Standard for Enterprise Agents

Do these 10 steps in order.

| Phase | Steps |
|-------|-------|
| **Build** | 1 Lock down |
| **Every request** | 2 Edge → 3 Input → 4 Model → 5 Tools → 6 Output → 7 Action → 8 Log |
| **Release and run** | 9 Test → 10 Monitor |

Details: [runtime guide](./GUARDRAILS-RUNTIME.md) · [code](../examples/guardrails/)

---

## Step 1. Lock Down the Agent

| Do | With |
|----|------|
| Give each agent its own identity | Entra Agent ID |
| Grant only the permissions it needs | RBAC |
| Give read-only tools | Agent design |
| Set the user or customer ID in code | Tool code |
| Block all outbound hosts except the ones needed | Foundry network egress rules |

## Step 2. Protect the Edge

| Do | With |
|----|------|
| Authenticate every caller | Entra ID |
| Limit requests per caller | API Management |
| Block bots and web attacks | Front Door WAF |
| Filter email spam and malware | Defender for Office 365 |

## Step 3. Check the Input

| Do | With |
|----|------|
| Remove HTML, quoted history and hidden characters | Code |
| Limit size: trim long input, send very long input to a person | Code |
| Drop auto-replies; handle empty and junk input without a model call | Code |
| Mask passwords, card numbers and keys | Code |
| Mask personal data in logs and test sets | Presidio or Azure Language PII |

## Step 4. Shield the Model

| Do | With |
|----|------|
| Keep the default guardrail on every model deployment | Foundry (`Microsoft.DefaultV2`) |
| Turn on indirect attack detection | Foundry guardrail |
| Attach a guardrail to each agent for user input and output | `rai_config` (preview) |

## Step 5. Control the Tools

| Do | With |
|----|------|
| Run only listed tools | MAF function middleware |
| Validate tool arguments | Tool code |
| Mask and trim tool results | MAF function middleware |
| Screen supported tools | Foundry Toolbox guardrail |
| Set search to vector or vector hybrid | Search tool settings |
| Keep tools that read one user's data in your own code | Function tools |
| Require approval for any write | Tool approval |

## Step 6. Check the Output

| Do | With |
|----|------|
| Block secrets and other people's personal data | MAF agent middleware |
| Allow only approved links | MAF agent middleware |
| Block harmful content | Foundry output guardrail |
| Require a source for every factual answer | Code |
| Validate the response format | Structured output |

## Step 7. Gate Every Action

| Do | With |
|----|------|
| Check the request against the system of record | Workflow code |
| Set value limits | Workflow code |
| Make each action run only once | Idempotency key |
| Send high-risk cases to a person | Approval queue |
| Add a kill switch per action | Configuration flag |
| If a check cannot run, send to a person | Workflow code |

## Step 8. Log Safely

| Do | With |
|----|------|
| Record every decision, tool call and approval | Audit store |
| Keep message content and personal data out of telemetry | Application Insights settings and masking |
| Set how long data is kept | Retention policy |

## Step 9. Test Before Release

| Do | With |
|----|------|
| Run hostile test cases | AI Red Teaming Agent |
| Release only with no unauthorized action or data leak | Release gate |
| After every deployment, send a test attack; it must be blocked | Canary test |

## Step 10. Monitor and Improve

| Do | With |
|----|------|
| Alert on attacks and data leaks | Defender for Cloud (AI) |
| Track blocks, false blocks and human overrides | Application Insights |
| Review and tune every month | Guardrail owner |
| Add every incident to the test set | Evaluation set |

---

## Done When

- [ ] No agent has a tool that can cause harm on its own
- [ ] Every input is checked and masked before a model sees it
- [ ] Every deployment and agent has a guardrail
- [ ] Every risky action passes a code gate
- [ ] A test attack is blocked in production
- [ ] Someone owns the alerts and the monthly review

---

## In One Line for an Interview

> Lock down the agent, check the input, shield the model, control the tools, check the output, gate the action, then test and monitor.
