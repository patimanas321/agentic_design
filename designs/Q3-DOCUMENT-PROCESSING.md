# Q3: Document Processing

## 1. Ask / Question

Extract information from incoming business documents, classify them, flag anomalies and route them to the right department, with a human approving each one before it is posted to Dynamics 365.

---

## 2. Clarifying Questions

| Q | Answer |
|---|--------|
| Document types? | Invoices, purchase orders, contracts, forms, reports |
| Sources? | Email attachments, SharePoint, upload portal, SFTP or scanner drop |
| Target system? | Dynamics 365 (**assumed** Finance and Supply Chain) |
| Anomalies? | Duplicate invoice, PO mismatch, changed supplier bank details, unusual or missing contract clauses, missing fields or signatures |
| Post without a human? | No. A human approves every document |
| Volume? | About 5,000 documents a day, 5 pages on average |
| Purchase orders? | **Assumed** to come from customers and become sales orders |
| Cloud and hosting? | Azure. Agents: Foundry hosted agents. Workflows: Azure Functions |

---

## 3. Requirements

### Functional

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **F1** | Accept documents from all four sources | No document lost |
| **F2** | Classify the document type | ≥ 95% accuracy |
| **F3** | Extract key fields, linked to their place on the page | ≥ 95% field accuracy |
| **F4** | Flag duplicate invoices | 100% of exact duplicates |
| **F5** | Flag purchase order mismatches | 100% beyond tolerance |
| **F6** | Flag changed supplier bank details | 100% |
| **F7** | Flag missing fields or signatures | ≥ 98% |
| **F8** | Flag unusual or missing contract clauses | ≥ 90% of those Legal would flag |
| **F9** | Route to the right department | ≥ 95% accuracy |
| **F10** | Post to Dynamics 365 only after human approval | 100% |

### Technical

| ID | Requirement | Success Metric |
|----|-------------|----------------|
| **T1** | Audit every step, including who approved and what they changed | 100% logged |
| **T2** | Reviewers see only their department's documents | Zero unauthorized access |
| **T3** | Ready for review quickly | < 15 min from arrival (**proposed**) |
| **T4** | Low AI cost | ≤ $0.05 per document (**proposed**) |
| **T5** | Handle the daily load | 25,000 pages a day |

---

## 4. The Plan: Agents & Workflows

### Agents

| Agent | What it does | Requirements |
|-------|--------------|--------------|
| **AG1 - CONTRACT-REVIEWER** | Compares contract clauses with the company playbook and past contracts | F8 |
| **AG2 - EXCEPTION-INVESTIGATOR** | Investigates flagged documents and explains them to the reviewer | F4, F5, F6 |

### Workflows

| Workflow | What it does | Requirements |
|----------|--------------|--------------|
| **WF1 - DOCUMENT-INTAKE-EXTRACTION** | Receives, classifies and extracts each document | F1, F2, F3 |
| **WF2 - VALIDATION-ANOMALY-ROUTING** | Checks the data, flags anomalies and queues it for review | F4, F5, F6, F7, F8, F9 |
| **WF3 - APPROVAL-POSTING** | Posts approved documents to Dynamics 365 | F10, T1 |

No agent classifies here: Content Understanding classifies and extracts in one call.

---

## 5. LLD: Low-Level Design

### 5.1 WF1 - DOCUMENT-INTAKE-EXTRACTION

Takes a file from any source, checks it is safe and new, then identifies its type and extracts its fields.

```mermaid
flowchart TD
    IN([Email / SharePoint / Portal / SFTP]) --> CHECK["intake_executor<br/>+ malware scan and file hash"]
    CHECK --> ANALYZE["analyze_executor<br/>+ Content Understanding"]
    ANALYZE --> OUT([ExtractedDocument])

    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class CHECK,ANALYZE exec
```

| Executor | Logic |
|----------|-------|
| **intake_executor** | Stores the original, rejects unsafe or unreadable files, marks exact copies |
| **analyze_executor** | One Content Understanding request: classify, split multi-document files, extract with confidence and page location |

**Document types**

| Type | Analyzer | Key fields | Department | In Dynamics 365 |
|------|----------|------------|------------|-----------------|
| Invoice | `prebuilt-invoice` | Supplier, number, lines, total, bank account | Accounts payable | Pending vendor invoice |
| Purchase order | `prebuilt-purchaseOrder` | Customer, PO number, lines | Sales operations | Sales order |
| Contract | `prebuilt-contract` | Parties, dates, value, clauses | Legal | Record and file |
| Form | Custom analyzer per form | Depends on the form | By form type | By form type |
| Report | `prebuilt-layout` | Title, period, owner | Owning department | Attachment |
| Other | None | None | Manual triage | Nothing |

### 5.2 WF2 - VALIDATION-ANOMALY-ROUTING

Checks the extracted data, has an agent look into contracts and flagged items, and creates a review item.

```mermaid
flowchart TD
    IN([ExtractedDocument]) --> RULES[validate_executor]
    RULES --> ROUTE[route_executor]

    ROUTE -->|invoice, PO| MATCH[match_executor]
    ROUTE -->|contract| AG1["AG1 - CONTRACT-REVIEWER"]
    ROUTE -->|form, report, other| ASSIGN

    MATCH --> GATE{{anomaly_gate_executor}}
    GATE -->|flagged| AG2["AG2 - EXCEPTION-INVESTIGATOR"]
    GATE -->|clean| ASSIGN[assign_review_executor]
    AG1 --> ASSIGN
    AG2 --> ASSIGN
    ASSIGN --> OUT([ReviewItem])

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class AG1,AG2 agent
    class GATE gate
    class RULES,ROUTE,MATCH,ASSIGN exec
```

| Executor | Logic |
|----------|-------|
| **validate_executor** | Required fields, signatures, totals add up, low-confidence fields highlighted |
| **match_executor** | Duplicate, purchase order and bank detail checks |
| **anomaly_gate_executor** | Any failed check sends the document to AG2 |
| **assign_review_executor** | Puts the item in the department queue, highest risk first |

**Anomalies**

| Anomaly | How it is found |
|---------|-----------------|
| Duplicate invoice | Code: same supplier and invoice number, same supplier, amount and date, or same file |
| PO mismatch | Code: price or quantity differs from the order or goods receipt beyond tolerance |
| Bank details changed | Code: account differs from the supplier record |
| Missing fields or signatures | Code: required list per type; signature detection from page layout |
| Contract clauses | AG1, against the playbook |

### 5.3 WF3 - APPROVAL-POSTING

Starts when a reviewer approves, checks again, and posts.

```mermaid
flowchart TD
    IN([Approval]) --> RECHECK[recheck_executor]
    RECHECK --> GATE{{posting_gate_executor}}
    GATE -->|passes| POST["post_executor<br/>+ Dynamics 365"]
    GATE -->|fails| BACK[return_to_review_executor]
    POST --> OUT([AuditRecord])

    classDef gate fill:#fff9c4,stroke:#f57f17,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    class GATE gate
    class RECHECK,POST,BACK exec
```

| Executor | Logic |
|----------|-------|
| **recheck_executor** | Repeats duplicate, order and bank checks, since records may have changed |
| **posting_gate_executor** | Passes only with a valid approval from an authorized reviewer |
| **post_executor** | Posts once per document ID and archives the original |

### Human review

No workflow waits for a person: WF2 creates the review item, and the approval starts WF3.

- One screen: the page with each field highlighted, flags and the agent's explanation first.
- The reviewer corrects, approves or rejects.
- A bank detail change needs a second approver, who verifies with a known supplier contact. A document never updates the supplier record.

### 5.4 AG1 - CONTRACT-REVIEWER

| Instructions | Tools (read-only) | Output |
|--------------|-------------------|--------|
| `contract-playbook` skill | `search_prior_contracts` | Each clause: `standard`, `deviates` or `missing`, with quote, page and reason |

Code confirms every quote exists in the document.

### 5.5 AG2 - EXCEPTION-INVESTIGATOR

| Tools (read-only) | Output |
|-------------------|--------|
| `get_purchase_order`, `get_goods_receipts`, `search_prior_invoices`, `get_supplier_history` | `{ explanation, recommendation: approve \| reject \| query_supplier, evidence }` |

**Both agents:** document text is untrusted. They cannot post, approve or change records.

### 5.6 AI Cost (T4)

| Item | Cost |
|------|------|
| Content extraction, per page | $0.005 |
| Contextualization, per page | $0.001 |
| `gpt-6-luna` field extraction, per page (estimate) | $0.0006 |
| **5-page document** | **about $0.033** |
| AG1, per contract (estimate) | $0.003 |
| AG2, per flagged document (estimate) | $0.0016 |

About **$3,700 a month** at 110,000 documents (22 working days).

**Review effort** costs far more. At 2 minutes a document, 5,000 a day is 167 hours, about 21 full-time reviewers. At 20 seconds for clean documents (80%) and 3 minutes for flagged ones, it is about 9. All times are assumed.

---

## 6. HLD: High-Level Design

### 6.1 Deployment

```mermaid
flowchart TD
    SRC([Email / SharePoint / Portal / SFTP]) --> INTAKE["Azure Functions<br/>intake"]
    INTAKE --> BLOB["Blob Storage<br/>+ malware scan"]
    BLOB --> SB["Azure Service Bus<br/>queues"]
    SB --> FN["Azure Function App<br/>WF1, WF2, WF3"]
    REV([Reviewer]) --> APP["Review app"]
    APP -->|approval| SB

    FN --> AGENTS
    subgraph AGENTS ["Foundry hosted agents"]
        AG1["AG1 - CONTRACT-REVIEWER"]
        AG2["AG2 - EXCEPTION-INVESTIGATOR"]
    end

    FN --> AI
    FN --> DATA
    FN --> ERP
    AGENTS --> AI
    AGENTS -->|read only| ERP

    subgraph AI ["AI"]
        CU["Content Understanding"]
        AOAI["Azure OpenAI"]
    end

    subgraph DATA ["Data and monitoring"]
        DB["Cosmos DB"]
        MON["Application Insights"]
    end

    ERP["Dynamics 365"]

    classDef agent fill:#bbdefb,stroke:#1565c0,color:#000
    classDef exec fill:#c8e6c9,stroke:#2e7d32,color:#000
    classDef managed fill:#eeeeee,stroke:#616161,color:#000
    class AG1,AG2 agent
    class INTAKE,FN,APP exec
    class BLOB,SB,CU,AOAI,DB,MON,ERP managed
    style AGENTS fill:#fafafa,stroke:#1565c0,color:#000
    style AI fill:#fafafa,stroke:#bdbdbd,color:#000
    style DATA fill:#fafafa,stroke:#bdbdbd,color:#000
```

Blue is an agent, green is our code, grey is a managed service.

| Component | Hosted as |
|-----------|-----------|
| WF1, WF2, WF3 | One Function App |
| AG1, AG2 | Foundry hosted agents, with a reused session pool |
| Review app | Web app with Entra sign-in and department roles |

### 6.2 Capacity (T5)

| Limit | Value | Effect |
|-------|-------|--------|
| Content Understanding | 1,000 pages/min | A day's 25,000 pages take at least 25 minutes |
| `gpt-6-luna` tokens at about 5,400 per page | Tier 1: 250K/min | ~46 pages/min, too low |
| | Tier 2: 1M/min | ~185 pages/min, enough for an even working day |
| | Tier 4: 7M/min | Full extraction speed |

Bulk drops wait in the queue. **Use Tier 4** to meet the 15-minute target during them.

### 6.3 Failure Handling

| Failure | Behavior |
|---------|----------|
| Extraction or model throttled | Retry, then redeliver |
| Worker crash | Redeliver; no double posting |
| Unreadable or repeatedly failing file | Manual triage queue |
| Agent down | Send to review with the flags and no explanation |
| Dynamics 365 down | Keep the approval queued |

### 6.4 Monitoring

Alert on: review backlog age, time to review above 15 minutes, field corrections by reviewers (accuracy), flag rates by supplier, bank detail changes, posting failures, cost above $0.05 per document.

---

## 7. Open Risks

| Risk | Next step |
|------|-----------|
| Dynamics 365 Invoice capture already handles invoices: 100 a month included, then $300 per 1,000, against about $33 per 1,000 to extract here (before build cost) | Decide build or buy first |
| Review staffing depends on assumed times | Time 100 real reviews |
| Accuracy on scans, handwriting and other languages is unknown | Test on 200 real documents |
| Form types are not defined | List them; each needs an analyzer |
| Text in a document could try to steer an agent | Keep agents read-only; test with hostile documents |
| Purchase order direction and Dynamics 365 edition are assumed | Confirm |
