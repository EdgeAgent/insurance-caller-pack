# Vapi Assistant Configuration

One assistant per template, or one assistant whose system prompt is
swapped per campaign. Either way, the settings and tools below are the
same — only the script (from `templates/`) changes.

**Grounding source — `my-brokerage/`:** the only agency facts an
assistant may state are the ones in the broker's filled-in
`my-brokerage/` folder (profile and licence details, carriers and
lines, service area and hours, voice and rules, FAQ). Load the
relevant facts from there into the call variables (below). A fact
that isn't in `my-brokerage/` is not said — the assistant hands the
question to the broker instead. Nothing about the agency comes from
the model's general knowledge.

## Core settings

| Setting | Value |
|---|---|
| Model | A current flagship chat model (fast, follows long scripts) |
| Voice | A natural, professional North American voice; moderate pace |
| `firstMessage` | Taken verbatim from the active template — never improvise it |
| System prompt | The full template script, pasted unchanged |
| Temperature | Low (0.3–0.5) — consistency over creativity |
| Max duration | 5 minutes — these are booking calls, not consultations |
| End-call phrases | "goodbye", "bye", plus any opt-out phrase (see tools) |
| Voicemail detection | On — if a machine answers, use the template's voicemail drop and hang up |
| Recording + transcript | On — every call must be reviewable |
| Server URL (webhook) | Your CRM webhook — receives tool calls and the end-of-call report |

## Per-call variables

Never edit the prompt per call. Pass facts in `assistantOverrides.variableValues`:

```json
{
  "firstName": "Jordan",
  "brokerName": "[BROKER NAME]",
  "agencyName": "[AGENCY NAME]",
  "city": "[CITY]",
  "renewalMonth": "March",
  "policyType": "auto"
}
```

Use only variables the contact record actually supports. If a value is
unknown, leave it out — the scripts are written to work without it, and
the assistant is instructed never to guess a missing fact.

## The three tools

### 1. `book_appointment`
Books the review call with the broker. Data contract (all strings):

```json
{
  "name": "Jordan Lee",
  "service": "Auto policy renewal review",
  "date": "2026-12-08",
  "time": "14:30",
  "timezone": "America/Toronto",
  "phone": "+1 555 0100",
  "notes": "Renewal in March; asked about a second vehicle"
}
```

Rules: the assistant collects the fields conversationally and **reads
the date and time back to the caller for confirmation before calling
the tool**. It never invents availability. If the webhook rejects the
slot, the assistant says so truthfully and offers alternatives. On
success, a confirmation SMS goes out via Twilio (see tool 2's transport)
and the event ID is logged against the call.

### 2. `send_signing_link`
Triggers document signing. Called only after the broker has approved
the document for this client (stage: **Docs Sent via DocuSeal** — see `crm-pipeline.md`).

```json
{
  "name": "Jordan Lee",
  "phone": "+1 555 0100",
  "documentType": "broker-of-record letter",
  "crmRecordId": "lead_1234"
}
```

Behaviour: the webhook asks **DocuSeal** to create an envelope
pre-filled from the CRM record and returns the signing link; **Twilio**
delivers that link by SMS. The webhook schedules the signing
reminders when the envelope fires and sends them via Twilio SMS on
Day 2 / 4 / 6, until the envelope is signed. (DocuSeal's native
reminders are a Pro-only extra; this pack does not use them.)
The assistant confirms on the call (or by SMS) that the link was sent —
it never reads the link aloud and never sends it to any number other
than the one on the CRM record.

### 3. `log_call_outcome`
Called at the end of every call, answered or not.

```json
{
  "crmRecordId": "lead_1234",
  "disposition": "booked | callback | not-interested | opt-out | voicemail | no-answer | wrong-number",
  "summary": "One or two factual sentences. No opinions, no invented details.",
  "nextStep": "review call 2026-12-08 14:30 | retry in 2 days | none",
  "optOut": false
}
```

If `optOut` is true, the CRM flags the number never-contact and removes
it from all lists immediately — this overrides every cadence rule.

## End-of-call summary webhook

Enable Vapi's end-of-call report to the same server URL. On each call
end, store from the provider record — never from memory: status,
`endedReason`, duration, cost, transcript, AI summary, and recording
URL, matched to the CRM record by the call's variable values. A call
that reached voicemail is logged as voicemail, never as a conversation.

## Calling windows (recipient's local time — CRTC telemarketing hours)

| Days | Permitted window used by this pack |
|---|---|
| Monday–Friday | 9:00 a.m. – 9:30 p.m. |
| Saturday–Sunday | 10:00 a.m. – 6:00 p.m. |

This pack calls inside a narrower, pickup-friendly band by default —
weekdays 10 a.m.–8 p.m., Saturdays 10 a.m.–4 p.m. — and never outside
the permitted window. The operator confirms the rules for her market
before the first batch (see GAP-REVIEW.md).

## Deliverability & pickup rate

- **Local number, named caller ID:** Call from the imported Twilio
  number with the agency's local area code, and register the caller-ID
  name (CNAM) as the agency name so the phone shows "[AGENCY NAME]",
  not a bare number. Canadian carriers use STIR/SHAKEN attestation —
  an imported, properly registered number keeps full attestation and
  off spam labels.
- **One voicemail, ever, per attempt cycle:** If voicemail detection
  fires, drop the template's voicemail script once and hang up. Never
  leave a second voicemail in the same cycle; alternate call → SMS →
  call per the cadence in `crm-pipeline.md`.
- **Retry discipline:** Max 2 call attempts per day per record, at
  different times of day. Busy/no-answer is logged from the provider
  record, never retried back-to-back.
- **Number health:** If pickup rates collapse or the number gets
  flagged, stop, check the number's reputation, and rotate only with
  the broker's approval — never burn through numbers silently.

## Human handoff & after-hours inbound

- **Live handoff:** If a caller asks for a person at any point, the
  assistant stops pitching, offers a personal callback from the broker
  within one business day, logs disposition `human-requested`, and ends
  the call. (Warm transfer to a live line can be added if the agency
  staffs one — operator's choice, see GAP-REVIEW.md.)
- **After-hours inbound:** Outside business hours the same number
  answers with the receptionist configuration: greeting + agency name
  + AI disclosure, take a message or book a review with
  `book_appointment`, and fire the missed-call text-back in the
  morning. No after-hours caller reaches a dead end or a personal
  voicemail.

## Broker controls (the licence holder stays in charge)

- **Script versioning:** Each assistant runs a named script version
  (e.g. `auto-renewal-review v1.2`) signed off by the broker. The
  version is stored on every call log. No live edits — a change is a
  new version, a new test call, a new sign-off.
- **Recording QC:** The broker or a licensed designate reviews 100% of
  recordings from the first batch of any new version, then a random
  sample (suggested 10%) on an ongoing basis. Any call where the
  assistant crossed the licensing line pauses the campaign until the
  script is fixed and re-tested.
- **Kill switch:** One action — pause the assistant / pull the number —
  stops all outbound calling immediately. Know where it is before the
  first batch, not during the first problem.
- **Calendar is the source of truth:** `book_appointment` checks the
  broker's real calendar through the webhook. The assistant never
  books from its own sense of availability, and a rejected slot is
  reported honestly with alternatives offered.
- **Complaint preservation:** A call flagged as a complaint is locked
  in the CRM with its recording and transcript uneditable, and routed
  to the broker the same business day (RIBO complaint handling starts
  with the broker's own records being clean).

## Spend and limits

- Know the Vapi balance and the per-minute cost before dialing; log
  cost per call against the approved campaign envelope.
- Free/platform numbers carry daily outbound caps and cannot call
  internationally — import the agency's own Twilio number into Vapi
  (see SETUP.md) before any real batch.
