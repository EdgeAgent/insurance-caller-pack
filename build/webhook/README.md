# CRM Webhook — Reference Server

This is the missing piece from `SETUP.md` step 6 ("Point the tools at
your CRM"). The pack documented three tool contracts in
`assistant-config.md` but shipped nothing a broker could actually point
Vapi's server URL at. This folder is that something: a small,
dependency-free reference server that implements the three contracts
exactly as documented, against a local store that uses the pipeline
from `crm-pipeline.md`.

It is a **reference implementation**, not a production CRM. It proves
the contracts, the stage movements, and the pack's hard rules end to
end, so the broker (or whoever wires her real BMS) can see exactly
what the webhook has to do.

## What it is

- `server.py` — Python 3, **standard library only** (`http.server`,
  `sqlite3`, `urllib`). No pip installs, nothing to supply-chain.
- Local store: a SQLite file (`crm.db`) holding contacts, bookings,
  envelopes, and call logs.
- Pipeline stages are the pack's exact names from `crm-pipeline.md`:
  **New Lead → Contacted → Review Booked → Docs Sent via DocuSeal →
  Signed → Bound by Broker → Renewal Armed**, plus the dead exits
  **Opt-Out**, **Not Interested**, and **Wrong Number / Deceased /
  Moved**. Contacts move stages **only** through the endpoints below —
  there is no other write path.
- Configuration is environment variables only (see `.env.example`).
  No real keys anywhere in this folder; placeholders only.

## How to run it

```bash
cd build/webhook
python3 server.py            # listens on http://127.0.0.1:8787
PORT=9000 python3 server.py  # different port
```

Optional config (all placeholders — see `.env.example`):

| Variable | Purpose |
|---|---|
| `PORT` | Listen port (default `8787`, localhost only) |
| `WEBHOOK_DB_PATH` | SQLite file location (default `./crm.db`) |
| `DOCUSEAL_BASE_URL` | Base URL of the broker's self-hosted DocuSeal |
| `DOCUSEAL_API_TOKEN` | DocuSeal API token (vault-held in production) |
| `DOCUSEAL_TEMPLATE_ID` | Template used for signing envelopes |

Then set the Vapi assistant's **server URL** to this server's address
and wire the three tools, per `SETUP.md` step 6. The endpoints also
accept a Vapi-style tool-call envelope
(`message.toolCallList[].function.arguments`) and unwrap it, so they
can be pointed at Vapi directly for a test call.

## The three endpoints

### 1. `POST /book_appointment`

Books the review call. Payload is the documented contract, plus the
two enforcement fields explained under *Ambiguities resolved* below.

```bash
curl -s -X POST http://127.0.0.1:8787/book_appointment \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Jordan Lee",
    "service": "Auto policy renewal review",
    "date": "2026-12-08",
    "time": "14:30",
    "timezone": "America/Toronto",
    "phone": "+1 555 0100",
    "notes": "Renewal in March; asked about a second vehicle",
    "crmRecordId": "lead_1234",
    "readBackConfirmed": true
  }'
```

Success — `200`:

```json
{
  "ok": true,
  "eventId": "evt_69d5633d2bec41bb",
  "crmRecordId": "lead_1234",
  "stage": "Review Booked",
  "confirmationSms": "stubbed (logged, not sent)"
}
```

Rules enforced:

- **Read-back rule:** without `"readBackConfirmed": true` the booking
  is refused (`400`). The assistant must read the date and time back
  to the caller and get a yes *before* calling the tool.
- **Calendar is the source of truth:** the local bookings table stands
  in for the broker's calendar. An already-taken slot is rejected
  truthfully (`409`) with alternative slots offered — the server never
  invents availability.
- On success the record moves to **Review Booked** and the
  confirmation SMS is logged as a would-be Twilio send (stubbed).

### 2. `POST /send_signing_link`

Triggers document signing for a broker-approved document.

```bash
curl -s -X POST http://127.0.0.1:8787/send_signing_link \
  -H 'Content-Type: application/json' \
  -d '{
    "name": "Jordan Lee",
    "phone": "+1 555 0100",
    "documentType": "broker-of-record letter",
    "crmRecordId": "lead_1234",
    "brokerApproved": true
  }'
```

Success — `200` (stub mode):

```json
{
  "ok": true,
  "envelopeId": "env_sim_854b3941dd564bb9",
  "signingLink": "https://docuseal-stub.local/sign/env_sim_854b3941dd564bb9",
  "simulated": true,
  "crmRecordId": "lead_1234",
  "stage": "Docs Sent via DocuSeal",
  "smsDelivery": "stubbed (logged, not sent)",
  "remindersScheduled": [
    {"id": 1, "day": 2, "dueAt": "2026-12-10T19:04:11+00:00", "status": "scheduled"},
    {"id": 2, "day": 4, "dueAt": "2026-12-12T19:04:11+00:00", "status": "scheduled"},
    {"id": 3, "day": 6, "dueAt": "2026-12-14T19:04:11+00:00", "status": "scheduled"}
  ],
  "reminderChannel": "Twilio SMS via webhook scheduler (Day 2 / 4 / 6, until signed)"
}
```

Behaviour:

- Builds the envelope request in **DocuSeal's API shape**
  (`POST /api/submissions`, `X-Auth-Token` header, one submitter
  pre-filled with the name and phone **from the CRM record**, plus the
  document type and CRM record id as values).
- **Stub behaviour:** when `DOCUSEAL_BASE_URL` or `DOCUSEAL_API_TOKEN`
  is unset, **no HTTP call is made**. The server logs the full
  would-be request and returns a simulated envelope id
  (`env_sim_…`) and a clearly fake link (`docuseal-stub.local`).
  When both are set, it makes the real call to the configured
  (self-hosted) DocuSeal instance.
- The phone in the payload must match the number on the CRM record —
  the link is never sent to any other number (`400` otherwise).
- On success the record advances to **Docs Sent via DocuSeal** (the
  pack's exact stage name), and delivery of the link by SMS is logged
  as a would-be Twilio send (stubbed).
- The same success **schedules the signing reminders**: three tasks
  at Day 2 / 4 / 6, returned in the response as `remindersScheduled`.
  This server — not DocuSeal — owns the reminders (decision
  2026-11-30, Kevin-approved; DocuSeal's native reminders are a
  Pro-only extra). See *Signing reminders* below.

### 3. `POST /log_call_outcome`

Writes the outcome of every call, answered or not.

```bash
curl -s -X POST http://127.0.0.1:8787/log_call_outcome \
  -H 'Content-Type: application/json' \
  -d '{
    "crmRecordId": "lead_1234",
    "disposition": "booked",
    "summary": "Caller agreed to a renewal review and confirmed the time read back.",
    "nextStep": "review call 2026-12-08 14:30",
    "optOut": false
  }'
```

Success — `200`:

```json
{
  "ok": true,
  "crmRecordId": "lead_1234",
  "disposition": "booked",
  "stage": "Review Booked",
  "neverContact": false,
  "removedFromLists": false,
  "complaintFlagged": false,
  "locked": false
}
```

Rules applied, as far as the pack specifies them:

- Dispositions are validated against the documented enum
  (`booked | callback | not-interested | opt-out | voicemail |
  no-answer | wrong-number`, plus `human-requested` — see below).
  Anything else is rejected (`400`).
- **Opt-out stops everything:** `optOut: true` (or disposition
  `opt-out`) flags the number never-contact, removes it from all
  lists, and moves the record to the **Opt-Out** dead exit —
  immediately, overriding every cadence rule. Later booking/signing
  calls for that record are refused (`409`).
- `not-interested` → **Not Interested** exit; `wrong-number` →
  **Wrong Number / Deceased / Moved** exit (the specific cause stays
  on the call log's disposition).
- `booked` → **Review Booked**; `callback` / `human-requested` →
  **Contacted**. `voicemail` / `no-answer` do **not** move the stage:
  no live conversation happened, and a voicemail is logged as
  voicemail, never as a conversation.
- **Complaint flagging:** pass `"complaint": true` and the record is
  flagged and **locked** (complaint preservation — recording and
  transcript uneditable) and logged for same-business-day routing to
  the broker. Locked records refuse further booking/signing calls.

### Signing reminders (webhook-scheduled, Twilio SMS)

Decision (2026-11-30, Kevin-approved): **DocuSeal sends the
envelope; this server sends the reminders.** DocuSeal's own
automated reminders are Pro-only on the self-hosted edition
($240/user/year), so the pack schedules them here instead and
self-hosted DocuSeal stays $0. A broker who prefers native
DocuSeal reminders can buy Pro and not use this scheduler.

- When `send_signing_link` fires an envelope, three reminder tasks
  are stored (`reminder_tasks` table) due **Day 2 / 4 / 6** after
  the send.
- `POST /send_due_reminders` is the scheduler tick — in production
  a cron job calls it; it "sends" every due reminder through the
  same Twilio stub as every other SMS here (the would-be text is
  logged, including the signing link, to the number on the CRM
  record only). An optional `{"at": "<iso timestamp>"}` body drives
  a simulated clock for local testing.
- Reminders stop when the envelope is signed: `POST
  /envelope_completed` (standing in for DocuSeal's
  `submission.completed` webhook) cancels the pending tasks and
  advances the record to **Signed**. An opt-out logged through
  `log_call_outcome` cancels them too, and a due sweep skips (and
  cancels) reminders for never-contact or complaint-locked records.
- `GET /reminders/<crmRecordId>` lists a contact's reminder tasks
  with their states (`scheduled` / `sent` / `cancelled`).

### Vapi wiring routes (how `build/vapi-assistant.json` reaches this server)

- `POST /vapi/tools` — the single URL all three tools in the Vapi
  assistant config point at. The server reads the function name out
  of the Vapi tool-call envelope and dispatches to the matching
  contract above. (Calling the three contract paths directly, as
  the smoke test does, works identically.)
- `POST /vapi/webhook` — the assistant-level server URL. Receives
  Vapi server messages, including the end-of-call report; the
  server logs what arrived and acknowledges it. The call's outcome
  itself is written during the call by `log_call_outcome`.

### Local-reference helpers (not pack tool contracts)

So the tools above can be exercised locally, the server also exposes:

- `GET /health` — liveness + the stage list.
- `POST /contacts` — seed a contact
  (`{"crmRecordId": "lead_1234", "name": "Jordan Lee", "phone": "+1 555 0100", "source": "existing book"}`),
  created at **New Lead**. A real deployment replaces this with the
  broker's BMS import, with the provenance rules in `crm-pipeline.md`.
- `GET /contacts/<crmRecordId>` — read a record back (stage, flags).

## Smoke test

```bash
python3 smoke-test.py
```

Starts the server on port 8799 with a throwaway database and the
DocuSeal env vars removed (guaranteed stub mode), runs 28 checks over
all three endpoints — read-back refusal, booking + stage move,
double-slot rejection, broker-approval gate, wrong-number refusal,
stubbed envelope + stage move, disposition validation, callback /
voicemail stage behaviour, opt-out enforcement, complaint locking,
the reminder scheduler (Day 2 / 4 / 6 scheduling, due sweep,
cancellation on signing and on opt-out), and log assertions that
DocuSeal was stubbed and a reminder went out through the Twilio
stub — prints PASS/FAIL per check, and shuts the server down. Exit
code 0 means every check passed. No live service is touched.

## Ambiguities in `assistant-config.md`, and how they were resolved

1. **Read-back has no field.** Tool 1's rule says the assistant reads
   the date/time back and confirms *before* calling the tool, but the
   documented payload carries no confirmation field, so a server
   cannot verify the rule from the contract alone. **Resolution:**
   this server requires an extra `readBackConfirmed: true` field and
   refuses the booking without it. It's additive — every documented
   field is accepted exactly as specified.
2. **`book_appointment` has no `crmRecordId`.** Tools 2 and 3 key off
   `crmRecordId`; tool 1's payload doesn't include one. **Resolution:**
   an optional `crmRecordId` is accepted; otherwise the record is
   matched by phone number, and if none exists a **New Lead** record
   is created from the booking payload.
3. **`send_signing_link`'s stage wording is circular.** The config
   says the tool is "called only after the broker has approved the
   document (stage: **Docs Sent via DocuSeal**)", while
   `crm-pipeline.md` says a record *enters* that stage when the tool
   fires. **Resolution:** the precondition is broker approval, carried
   as a required extra field `brokerApproved: true`; on success the
   record advances to **Docs Sent via DocuSeal**, per the pipeline.
4. **Complaints have no disposition.** The config requires complaint
   calls to be flagged and locked, but the disposition enum has no
   complaint value. **Resolution:** an optional `complaint: true`
   flag on `log_call_outcome`, independent of disposition.
5. **`human-requested` is used but not enumerated.** The handoff
   section instructs logging disposition `human-requested`, which the
   tool-3 enum omits. **Resolution:** accepted as a valid disposition;
   it moves the record to **Contacted**.

## What a production deployment still needs

- **A real CRM/BMS behind it.** This store is a local SQLite file for
  reference. Production records, call logs, and signed documents must
  sync into the broker's BMS client file (the pack is explicit: the
  BMS is home base).
- **A real calendar check.** `book_appointment` must check the
  broker's actual calendar, not a local table, before confirming.
- **Real DocuSeal.** Point `DOCUSEAL_BASE_URL` / `DOCUSEAL_API_TOKEN`
  at the broker's self-hosted instance, create the real templates,
  and handle DocuSeal's completion webhook so signed envelopes move
  records to **Signed** and file the signed PDF back automatically.
- **Real Twilio SMS.** Booking confirmations, signing-link
  delivery, and the Day 2 / 4 / 6 signing reminders are log-only
  stubs here; production sends them via Twilio with credentials
  from the vault, honouring STOP instantly.
- **A scheduler for the reminders.** Something (cron, a timer, the
  campaign layer) must call `POST /send_due_reminders` regularly —
  hourly is plenty — or scheduled reminders sit unsent.
- **The end-of-call report webhook.** `assistant-config.md` also
  specifies Vapi's end-of-call report (status, `endedReason`,
  duration, cost, transcript, recording URL) landing on the same
  server URL. That ingestion endpoint — matched to the CRM record by
  the call's variable values — is production work beyond these three
  tool contracts.
- **Auth and transport security.** This server listens on localhost
  with no authentication, for local reference use. Anything exposed
  to the internet needs HTTPS, a shared-secret/signature check on
  incoming tool calls, and rate limiting.
- **Dedupe, scrubbing, and cadence.** List import with provenance,
  phone-normalised dedupe, DNCL/never-contact scrubbing, and the
  11-touch cadence in `crm-pipeline.md` belong to the CRM worker /
  campaign layer, not this webhook.
