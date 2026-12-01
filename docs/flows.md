# Flow Maps — Insurance Caller Pack

Four diagrams: how a single call runs, how Broker Buddy runs a
campaign across every channel, how a record moves through the CRM
pipeline, and where the dashboard gets its data. Facts behind each step live in the linked documents.

## A. The call flow

From lead to booked review — one call, end to end.
Detail: `assistant-config.md` and the scripts in `templates/`.

```mermaid
flowchart TD
    A[Lead loaded<br/>provenance + consent recorded] --> B[Broker Buddy builds the plan<br/>list, template, cadence, spend]
    B --> C{Broker approves<br/>the campaign}
    C -- No --> Z[Plan stops here]
    C -- Yes --> D[Vapi places the call<br/>local number, permitted hours]
    D --> E{Who answers?}
    E -- Voicemail --> F[Template voicemail drop<br/>one per cycle, then hang up]
    F --> L
    E -- A person --> G[AI disclosure + recording notice<br/>permission to continue]
    G --> H{Opt-out stated?}
    H -- Yes --> I[Call ends at once<br/>number flagged never-contact]
    I --> L
    H -- No --> J[Qualify: three questions<br/>facts only from my-brokerage/]
    J --> K{Ready to book?}
    K -- Yes --> M[book_appointment<br/>date and time read back first]
    M --> N[Confirmation SMS via Twilio]
    K -- Not yet --> O[Stay in follow-up cadence<br/>11 touches in 14 days]
    N --> P{Broker sends documents?}
    P -- Yes --> Q[DocuSeal envelope sent<br/>signing link by Twilio SMS]
    Q --> R[Reminder texts Day 2 / 4 / 6<br/>webhook-scheduled, via Twilio SMS<br/>until signed or sequence ends]
    P -- No --> L
    M --> L[log_call_outcome<br/>disposition, summary, next step to CRM]
    O --> L
    R --> L
```

## B. Broker Buddy — orchestration across channels

She gives one instruction; the buddy plans once, delegates to every
channel worker, and reports back in one summary.
Detail: `broker-buddy.md`.

```mermaid
flowchart TD
    A[Broker instruction<br/>in plain language] --> B[Broker Buddy builds the plan<br/>list, templates, cadence, channel mix, spend]
    B --> C{New campaign?}
    C -- Yes --> D[Plan shown once<br/>for the broker's go]
    C -- No: standing campaign --> E
    D -- Approved --> E[Buddy delegates]
    D -- Not approved --> Z[Nothing sends]
    E --> W1[Email worker<br/>campaign sends]
    E --> W2[SMS worker — Twilio<br/>campaign sequences]
    E --> W3[Phone worker — Vapi<br/>call batches from templates/]
    E --> W4[Signing worker — DocuSeal<br/>envelopes; webhook schedules the reminders]
    E --> W5[CRM worker<br/>stage moves and call logs]
    W1 --> R[One report back to the broker<br/>sent, replied, booked, signed, opted out]
    W2 --> R
    W3 --> R
    W4 --> R
    W5 --> R
    R --> S{Limit, opt-out,<br/>or exception?}
    S -- Yes --> T[Buddy stops and<br/>brings it to the broker]
    S -- No --> E
```

## C. CRM pipeline stages

Every record sits in exactly one stage. Only the licensed broker
quotes and binds. Detail: `crm-pipeline.md`.

```mermaid
flowchart LR
    S1[1. New Lead<br/>provenance recorded] --> S2[2. Contacted<br/>live conversation or reply]
    S2 --> S3[3. Review Booked<br/>appointment confirmed by SMS]
    S3 --> S4[4. Docs Sent via DocuSeal<br/>reminder texts Day 2 / 4 / 6 via webhook + Twilio]
    S4 --> S5[5. Signed<br/>signed copy filed to the record]
    S5 --> S6[6. Bound by Broker<br/>the broker quotes and binds]
    S6 --> S7[7. Renewal Armed<br/>touches at 90 / 60 / 30 / 7 days]
    S7 -. renewal window opens .-> S2
```

## D. Dashboard data flow

Every dashboard view is fed by provider records — nothing is typed
in from memory. Full spec: `dashboard.md`.

```mermaid
flowchart TD
    V[Vapi call records<br/>recordings, transcripts, cost] --> DB[(Dashboard)]
    T[Twilio message records<br/>delivery and replies] --> DB
    EM[Email provider events<br/>sent, bounced, opened, replied] --> DB
    DS[DocuSeal events<br/>sent, viewed, signed, filed] --> DB
    CRM[(CRM store<br/>pipeline, lists, compliance log)] --> DB
    DB --> V1[Calls library]
    DB --> V2[Email + Text tracking]
    DB --> V3[CRM board + Scheduling]
    DB --> V4[Signing]
    DB --> V5[Money: spend vs envelope]
    DB --> V6[Compliance log + Reports]
    BB[Broker Buddy panel<br/>approvals and per-channel report] --- DB
```

