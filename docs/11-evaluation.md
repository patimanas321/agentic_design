# 11. Evaluation

**How you prove it works, before and after every change.**

```mermaid
flowchart TD
    T["Test set"] --> R["Run and score"]
    R --> G{{"Meets every<br/>pass mark?"}}
    G -->|no| F["Fix one thing"] --> R
    G -->|yes| D["Release gradually"]
    D --> M["Score live traffic"]
    M -->|new failures| T

    classDef code fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    class T,R,F,D,M code
    class G gate
```

## Test set

Real past cases, labelled by experts: about 70% normal, 15% edge cases, 10% should ask or refuse, 5% attacks. Start with 50, aim for 300+.

At 90% accuracy, 100 cases give ±6%, and 500 give ±3%.

## Score each part

| Part | Question | Scored by |
|------|----------|-----------|
| **Search** | Right document found? | Code |
| **Tools** | Right tool and inputs? | Code |
| **Answer** | Correct and based on sources? | AI judge, plus people |
| **Safety** | Refuses what it should? | Attack tests |
| **Business** | Problem solved, not reopened? | Real outcomes |

**Use code where you can,** an AI judge for writing, and people to check the judge.

## When

| When | What |
|------|------|
| **Every change** | Full test set. Nothing ships below a pass mark |
| **Before launch** | Shadow mode: compare with what people did. AI Red Teaming Agent for attacks |
| **Live** | Score about 5% of traffic, with a weekly human check |

## Example pass marks

Right category ≥ 90%. Grounded ≥ 95%. Right tool ≥ 95%. **Unauthorized actions: zero.**

## What goes wrong

- Only easy questions in the test set
- One overall score: a 95% average can hide 0% on refunds
- Trusting the AI judge without checking it
- No past data: experts write 50, then add real cases from the pilot

> **Say:** "I score search, tools and answers separately, so I know what broke. Nothing ships unless it meets every pass mark."
