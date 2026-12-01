# CRM Pipeline — Stages, Call Logs, Cadence

Every call, text, and signature in this pack moves one record through
one pipeline. The broker works from this list and nothing else.

## Pipeline stages

| # | Stage | What puts a record here | What happens next |
|---|---|---|---|
| 1 | **New Lead** | Lead imported with provenance (source + consent basis recorded) | First call attempt within the cadence below; speed matters — aim for under 5 minutes for inbound/web leads |
| 2 | **Contacted** | Any live conversation or reply, not yet booked | Qualify; if not ready, stay in cadence |
| 3 | **Review Booked** | `book_appointment` succeeded | Confirmation SMS via Twilio; broker prepares the review |
| 4 | **Docs Sent via DocuSeal** | Broker approved documents; `send_signing_link` fired | Webhook-scheduled reminder texts via Twilio, Day 2 / 4 / 6, until signed; broker notified on signing |
| 5 | **Signed** | DocuSeal envelope completed; signed PDF filed back to the record automatically | Broker completes the file |
| 6 | **Bound by Broker** | The licensed broker — and only the broker — quotes and binds | Onboarding sequence starts (welcome, policy delivery, review call) |
| 7 | **Renewal Armed** | Policy bound; renewal date on the record | Renewal touches at 90 / 60 / 30 / 7 days (below) |

Dead exits from any stage: **Opt-Out** (never-contact, permanent),
**Not Interested** (cadence stops; long-cycle nurture only if the
broker approves), **Wrong Number / Deceased / Moved** (record closed).

## Lead-list provenance & dedupe (before Stage 1)

Every imported record must carry: **source** (existing book, referral,
quoted-not-bound, consented inquiry, purchased list — with vendor and
date), **consent basis** for calls and for CASL-covered texts/emails,
and **date added**. No provenance, no import. Before every batch:

1. **Dedupe** on phone number (normalized to E.164) and on name+address
   — one person, one record, across all lists. A duplicate import
   merges into the existing record; it never creates a second cadence.
2. **Scrub** against the never-contact / internal do-not-call list and,
   where it applies, the National DNCL.
3. **Verify stage** — anyone already Booked, Signed, or Bound is out of
   outreach cadences automatically.

Internal do-not-call requests are honoured promptly and kept on the
internal list permanently in this pack (stricter than the legal
minimum retention), with the date and the call recording reference
that captured the request.

## Call-log fields (written by `log_call_outcome` + the end-of-call webhook)

- Date/time, direction, template used, phone number dialed
- Disposition: booked / callback / not-interested / opt-out / voicemail / no-answer / wrong-number
- Summary (1–2 factual sentences), next step + date
- Appointment ID (if booked), DocuSeal envelope ID (if sent)
- Call duration, cost, recording URL, transcript link
- Opt-out flag (syncs to the never-contact list instantly)

## Fit with the broker's actual day

- **The BMS is home base.** Brokers live in their broker management
  system, not in a side spreadsheet. These pipeline stages mirror the
  BMS workflow; records, call logs, and signed documents must sync or
  export into the BMS client file — the call log forms part of the
  client record the broker is required to keep.
- **Renewal urgency overrides cadence.** Any renewal inside 7 days
  leaves the AI cadence entirely and goes straight to the broker the
  same business day (the renewal templates enforce this on the call).
  A broker's renewal duty is advice, given by the broker, with time to
  act — the AI's job is only to make sure the file reaches her desk
  before the date does.
- **Morning-list shape:** Booked reviews, urgent renewals, complaints,
  and human-callback requests surface at the top of the broker's list
  each morning — in that order. Everything else is a log, not an
  interruption.

## Follow-up cadence — new leads (11 touches in 14 days)

Counting rule: every call attempt, text, and email in the table
counts as one touch. The Day 1 voicemail drop rides on the first
call and is not counted separately. Counted that way, the table
below is exactly 11.

| When | Touch |
|---|---|
| Day 1 | Call + voicemail drop, then SMS, then a second call later in the day |
| Day 2 | Call + email from the broker (`templates/email/day-2-follow-up.md`) |
| Day 4 | SMS |
| Day 6 | Call |
| Day 9 | Email (`templates/email/day-9-follow-up.md`) |
| Day 12 | Call + SMS |
| Day 14 | Close-the-loop call/SMS ("I'll close your file unless…"); email variant: `templates/email/close-the-loop.md` |
| After | Monthly nurture touch, broker-approved list only |

Quote/review follow-up is never silent for more than 48–72 hours while
a review is open — the email for it is
`templates/email/quote-follow-up.md` (no numbers in the email; the
broker goes through figures live). Any reply, at any point, stops the
automated cadence and hands the record to the broker. A booking
confirmation email (`templates/email/booking-confirmation.md`) goes
out with the confirmation SMS whenever `book_appointment` succeeds.

## Renewal cadence (records in Renewal Armed)

| When | Touch |
|---|---|
| 90 days out | Review invitation (call, or email: `templates/email/renewal-90.md`) |
| 60 days out | Call — book the renewal review (email variant: `templates/email/renewal-60.md`) |
| 30 days out | Call + SMS if unbooked (email alongside: `templates/email/renewal-30.md`) |
| 7 days out | Final call + SMS — and the record is already with the broker under the urgency rule; her own note: `templates/email/renewal-7.md` |
| Lapsed +3 / +7 / +14 days | Rescue call/SMS sequence, then stop (email variant: `templates/email/lapse-rescue.md`) |

## Missed-call text-back

Any inbound call to the agency number that is missed during business
hours gets an automatic Twilio SMS within seconds: who the agency is,
an apology for missing the call, and an invitation to reply or book a
review. The record enters the pipeline at **Contacted** with the
transcript/voicemail attached.

## Onboarding (after Bound by Broker)

Day 0 welcome from the broker by name · Day 0–1 e-sign + ID/payment
details collected by secure DocuSeal link only · Day 3–5 policy
delivered + portal/eSlip access · Day 7–14 review call · Day 30
check-in · Day 60–90 review and referral ask. The renewal workflow is
armed the day the policy binds.
