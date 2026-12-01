# Dashboard — The Screen the System Runs On

The dashboard is the broker's one screen for the whole pack. The
callers call, the texts and emails send, DocuSeal signs, the CRM
moves — and all of it lands here, readable at a glance, with Broker
Buddy in the side panel taking instructions.

**One rule under every view: the dashboard is built from provider
records only.** Call data comes from Vapi's call records. Text data
comes from Twilio's message records. Signing data comes from
DocuSeal events. Email data comes from the email provider's events.
The CRM store holds the pipeline, the touch history, and the logs.
Nothing on this dashboard is typed in from memory, estimated, or
reconstructed after the fact — if a provider didn't record it, the
dashboard doesn't show it.

| View | Fed by |
|---|---|
| Calls | Vapi call records (status, endedReason, cost, transcript, recording) |
| Email Tracking | Email provider events (send, delivery, bounce, open, reply) |
| Text Tracking | Twilio message records (status, replies) |
| CRM Board | The pack's CRM store |
| Scheduling | CRM store + booking tool events |
| Signing | DocuSeal envelope events |
| Broker Buddy | The buddy's campaign and report log |
| Money | Vapi + Twilio + email provider billing records |
| Lists & Suppression | CRM store (list imports, never-contact list) |
| Library | The pack's files on disk (`templates/`, `my-brokerage/`) |
| Compliance Log | CRM store (append-only) |
| Reports | All of the above, rolled up |

---

## 1. Calls — the recording library

Every call the system placed or took, one row per call:

- **Playable recording** in the browser, with the full transcript
  beside it
- AI summary, disposition, duration, and cost (from the Vapi call
  record — a call that reached voicemail is labelled voicemail,
  never dressed up as a conversation)
- The **template and script version** used on that call
- Contact, campaign, date/time, and outcome, linked to the CRM
  record
- Search and filter: by contact, campaign, disposition, date

**Complaint calls are flagged and locked.** The moment a complaint
is raised on a call, that call's recording and transcript are
preserved read-only, marked in the list, and surfaced to the broker
the same day (see Compliance Log).

## 2. Email Tracking

Per campaign and per contact:

- Sent, delivered, bounced, opened, replied — from the email
  provider's events, not from the sender's hopes
- **Bounce and complaint rates shown against the sending limits.**
  When a rate approaches the provider's threshold, the view says
  so in plain words and the buddy pauses the campaign before the
  account is at risk — a suspended sending account helps no one
- Reply text lands on the contact's CRM timeline

## 3. Text Tracking

- Every SMS sequence, per contact: each message with delivery
  status and timestamp (Twilio message records)
- Replies shown in sequence, on the contact's timeline
- Sequence state visible: which step a contact is on, what fires
  next, and what stopped it (reply, opt-out, sequence end)
- STOP replies take effect across every channel at once and are
  visible here the moment they land

## 4. CRM Board

- The seven pipeline stages as a board: **New Lead → Contacted →
  Review Booked → Docs Sent via DocuSeal → Signed → Bound by
  Broker → Renewal Armed**
- Drag or move a record and the move is logged; stage changes made
  by the system (booking succeeded, envelope signed) appear on
  their own, from the tool and provider events
- **Contact record:** one timeline per person — every call (with
  recording link), text, email, document, and note, in order. The
  whole relationship on one screen

## 5. Scheduling

One calendar holding:

- Booked review calls (from the booking tool, with the contact and
  the call that booked them)
- Callbacks promised on calls — a promised callback is a
  commitment; it sits on the calendar until it's kept
- **Renewal dates coming due**, flagged at 90 / 60 / 30 / 7 days,
  matching the renewal cadence
- **Broker Buddy books and reschedules from chat:** the broker
  says "move Thursday's review to Friday morning," the buddy
  checks the slot, moves it, and the confirmation text goes out —
  date and time always read back before anything is confirmed

## 6. Signing

DocuSeal envelope status per client:

- **Sent → Viewed → Signed → Filed**, from DocuSeal events
- The signed copy filed back to the contact's CRM record
- Reminder state visible (Day 2 / 4 / 6 chase texts, scheduled by
  the webhook and sent via Twilio) and who is
  stalled at which step, so the broker can step in personally
  when a signature matters

## 7. Broker Buddy panel

The conductor lives in the dashboard as a chat panel:

- The broker gives instructions in plain language; new campaigns
  show their plan here once for her go (see `broker-buddy.md`)
- **Campaign approvals live here** — approved, running, paused,
  and the kill switch, one tap, stops everything
- **The per-channel report:** after every campaign run — sent,
  replied, booked, signed, opted out — plus spend against the
  approved envelope, in one summary instead of five tools

## 8. Money

- Spend against the **approved envelope**, per channel (Vapi
  minutes, Twilio messages, email) and per campaign
- Cost per booked review, per signed document — the numbers a
  broker actually judges the pack by
- The envelope is a wall: at the limit, sending and calling stop
  and the buddy reports it. No silent overrun

## 9. Lists & Suppression

- Every lead list with its **provenance** (where it came from,
  when, consent basis) and dedupe status — who was removed as a
  duplicate, who was scrubbed, and why
- The **never-contact / opt-out list, visible and searchable.**
  Anyone on it is excluded from every batch automatically; the
  broker can check any name or number in seconds
- Scrub results shown before a batch runs, not after

## 10. Library

- The call templates and scripts, each with its **version and
  broker sign-off state** — unsigned versions cannot run
- The **`my-brokerage/` folder, editable from here:** profile,
  carriers and lines, service area and hours, voice and rules,
  FAQ. Edits save to the same plain files the system reads, so
  what she changes here is what the callers say

## 11. Compliance Log

Append-only. Nothing in this log is edited or deleted:

- Every opt-out, with timestamp and channel
- Every complaint, with its locked recording reference
- Recording notices given, per call
- Escalations to the broker, and when she took them
- Built to be handed over: this is the record the broker produces
  if RIBO asks, and what her E&O insurer expects to exist

## 12. Reports

- **The morning list:** today's scheduled calls, yesterday's
  outcomes, bookings on the calendar, renewals coming due, and
  anything waiting on the broker — one page to start the day
- **The weekly broker report:** campaigns run, contacts worked,
  reviews booked, documents signed, spend against envelope, and
  the compliance count (opt-outs, complaints, escalations)
- Both reports are generated from the same provider records as
  every other view — the weekly numbers always match the call
  library, because they are the call library, rolled up

---

## What the dashboard is not

It is not a quoting tool, not a policy system, and not a second
CRM fighting the broker's BMS — the pipeline mirrors the stages
she already works (see `crm-pipeline.md`), and the record of a
policy lives where it always lived. The dashboard runs the
outreach. The broker runs the brokerage.
