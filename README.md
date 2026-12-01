<p align="center">
  <img src="assets/banner.svg" alt="Insurance Caller Pack — plug-and-play AI outreach for insurance brokerages" width="100%">
</p>

# Insurance Caller Pack

**Plug-and-play AI outreach for insurance brokerages** — outbound
review calls, appointment booking, document signing, text follow-up,
and CRM logging, run by one assistant the broker directs in plain
language.

<p>
  <img src="https://img.shields.io/badge/License-MIT-C9A84C" alt="License: MIT">
  <img src="https://img.shields.io/badge/Review-Panel%20Reviewed-2E7D32" alt="Panel reviewed">
  <img src="https://img.shields.io/badge/Format-Markdown%20Pack-555555" alt="Format: Markdown pack">
  <img src="https://img.shields.io/badge/Edition-USB%20Ready-0E1A2B" alt="Edition: USB ready">
</p>
<p>
  <img src="https://img.shields.io/badge/Vapi-Voice%20Calls-0E1A2B" alt="Vapi: voice calls">
  <img src="https://img.shields.io/badge/Twilio-SMS%20%26%20Telephony-F22F46" alt="Twilio: SMS and telephony">
  <img src="https://img.shields.io/badge/DocuSeal-Document%20Signing-0E1A2B" alt="DocuSeal: document signing">
</p>

**Start here:** [START-HERE.md](START-HERE.md) ·
**Setup:** [SETUP.md](SETUP.md) ·
**Flow maps:** [docs/flows.md](docs/flows.md) ·
**Gap review:** [GAP-REVIEW.md](GAP-REVIEW.md) ·
**USB edition:** [USB-EDITION.md](USB-EDITION.md)

---

## The product

**What it is:** a complete AI calling system for an insurance
brokerage — outbound review calls, appointment booking, document
signing, text follow-ups, and CRM logging — packaged so it can be
installed at any brokerage in about a day.

**Who it's for:** licensed Ontario insurance brokers and brokerages
(solo or small team) who lose renewals and cross-sell opportunities to
follow-up they don't have time to make. It is a product, not a custom
build: the first installation is the showcase deployment, and the same
pack — rebranded through the placeholder table below — installs at the
next brokerage unchanged.

**What's in it:** six ready-to-run call scripts (auto, home, life),
the Vapi assistant configuration and tool contracts, the CRM pipeline
and follow-up cadences, a step-by-step setup with a master prompt for
any AI assistant, and a gap review documenting the compliance,
deliverability, and broker-practice decisions baked into the scripts.

**The conductor — Broker Buddy:** the broker doesn't operate this
pack tool by tool; she talks to Broker Buddy (spec:
`broker-buddy.md`). She gives an instruction in plain language —
"work my auto renewals expiring in March" — the buddy builds the
plan (list, template, cadence, channel mix, spend), shows it once
for her go, then delegates: email sends, Twilio SMS sequences, Vapi
call batches, DocuSeal envelope triggers, CRM stage moves and
logging — and reports back per channel: sent, replied, booked,
signed, opted out. Standing campaigns (renewal touches at 90/60/30/7,
missed-call text-back, lapse rescue) run without asking once she's
approved them. Hard limits are enforced by the buddy itself: never
quotes, binds, or advises; an opt-out stops every channel instantly;
the spend envelope is a wall; a test batch precedes any new list.

**What it is not:** it is not a quoting engine, not a broker
replacement, and not a lead list. The licensed broker quotes, binds,
and advises. The pack books the conversations where that happens.

---

A complete, ready-to-run cold-calling and follow-up system for a local
insurance brokerage. Hand this folder to any AI assistant (or follow
SETUP.md yourself) and it can stand the whole thing up: AI phone calls,
document signing, text follow-ups, and CRM logging — with the broker
always making the final decisions.

**Presentation: corporate-grade. Operation: local.** A local area-code
number and a hometown-broker feel. Signed documents stay on the
broker's own server; call recordings and transcripts are processed by
Vapi and Twilio — see "Where call data actually lives" below, and
don't let anyone tell you different.

---

## How it works — the stack

1. **Vapi** runs the AI phone call (one of the six templates in
   `templates/`). The assistant introduces the agency, asks permission,
   qualifies in three questions, and books a review call with the broker.
2. **On a yes, DocuSeal** sends the signing link. The envelope is
   pre-filled from the CRM record; DocuSeal is self-hosted, so signed
   documents stay on the broker's own server.
3. **Twilio** delivers the signing link by SMS — and the signing
   reminders too. The webhook server schedules the reminders when
   the envelope goes out and sends them as texts on **Day 2 / 4 / 6**,
   until the document is signed or the sequence ends. DocuSeal sends
   the envelope only; its own automated reminders are a Pro-only
   extra the pack does not use (see `costs.md`).
4. **Everything logs back to the CRM** — disposition, summary, next step —
   using the pipeline in `crm-pipeline.md`. The broker works from one list.

Signing and reminders are automatic. **Quoting, binding, and coverage
advice are never automatic** — those stay with the licensed broker.

---

## Where call data actually lives

The local promise in this pack is real, and it has a boundary. Here
is the whole picture, plainly:

- **Signed documents stay home.** DocuSeal is self-hosted, so
  envelopes and signed PDFs are created and stored on the broker's
  own server. CRM records live in the broker's own CRM/BMS accounts.
- **Call data does not stay home.** Vapi processes every call, and
  the recording, transcript, and AI summary sit in Vapi's cloud until
  they are exported. Twilio carries the calls and texts, and message
  content and logs sit in Twilio's systems the same way. Both are
  US-based processors. Anyone who tells a broker "all your client
  data stays on your server" about a system like this is leaving
  this part out.
- **Pull the records into the client file.** The end-of-call webhook
  writes the recording URL and transcript link to the CRM record;
  export or download recordings into the BMS client file on a set
  schedule, and set a retention/deletion period in Vapi and Twilio
  that matches the agency's own retention policy, so the vendor
  copies don't outlive the file.
- **PIPEDA — this is cross-border processing, and it's the broker's
  duty to say so.** Using US-based processors means client personal
  information is processed and stored outside Canada. Under PIPEDA
  the broker stays accountable for that information while a
  processor holds it. Her own client privacy wording — the notice
  and consent language she gives clients — has to reflect it:
  that service providers may process and store their information in
  the United States, and that clients can ask her where their
  information is processed. That wording is hers to update with her
  own compliance advice before the first batch; the pack does not
  ship a privacy policy for her.

---

## Quick start

1. **Read [START-HERE.md](START-HERE.md)** — the five-minute version.
2. **Fill in `my-brokerage/`** — the brokerage's real facts, in the
   broker's own files. The system states agency facts from that
   folder only.
3. **Swap the placeholders** (table below) across the pack.
4. **Follow [SETUP.md](SETUP.md)** — connect Vapi, Twilio, and
   DocuSeal; keys go in a secure vault, never in these files.
5. **Test call to the broker's own number.** Then a small first batch.

Also on a USB stick: the whole pack copies onto a stick as the
hand-it-to-a-broker edition — see [USB-EDITION.md](USB-EDITION.md).

---

## Flow maps

How one call runs, end to end. The Broker Buddy orchestration map
and the CRM pipeline map are in [docs/flows.md](docs/flows.md).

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
    Q --> R[Reminder texts via Twilio, Day 2 / 4 / 6<br/>webhook-scheduled, until signed or sequence ends]
    P -- No --> L
    M --> L[log_call_outcome<br/>disposition, summary, next step to CRM]
    O --> L
    R --> L
```

---

## Swap-in placeholders — replace these before anything runs

Find/replace each token below across every file in this pack. Nothing
dials, sends, or signs until all of them are replaced.

| Placeholder | Replace with | Example shape |
|---|---|---|
| `[BROKER NAME]` | The licensed broker's full name | First + last name |
| `[AGENCY NAME]` | The brokerage's legal/trading name | As clients know it |
| `[CITY]` | The city / area the agency serves | Local market name |
| `[PHONE]` | The agency's public callback number | Local area code |
| `[AGENCY ADDRESS]` | The agency's mailing address (email footer only) | Street address + postal code |

One more token appears in the email set: `[UNSUBSCRIBE LINK]`, in the
CASL footer defined in `templates/email/README.md`. It is **not** a
swap-in — the email provider generates it per send. Leave it exactly
as written.

Per-call facts (lead's first name, renewal month, current carrier-free
policy type, etc.) are NOT edited into the scripts — they are passed as
variables at call time. See `assistant-config.md`.

---

## Hard gates — these never bend

1. **No dialing real people without approval.** The broker approves the
   exact lead list, the exact script, and the spend envelope for each
   campaign. One campaign's approval is not permission for the next.
2. **Test call first.** Any new or changed assistant, script, or number
   gets a test call to the broker's own number before a single real
   contact is dialed. Confirm the audio, the opener, the booking tool,
   and the signing-link tool end to end.
3. **Opt-out is absolute and instant.** "Remove me," "don't call again,"
   "stop" — the call ends immediately with a brief confirmation, the
   number is flagged never-contact, and it is removed from every future
   list. No persuasion runs after an opt-out. Lists are scrubbed against
   the never-contact list before every batch.
4. **The AI never quotes, binds, or advises.** The assistant never states
   a price or premium, never binds coverage, and never gives coverage
   advice or opinions. Its whole job: book a review call with the broker,
   send documents for signing, log the outcome, and escalate anything
   else to the broker.
5. **Honest identification.** Every call opens by naming the agency and
   stating plainly that the caller is an AI assistant working for it.
   The assistant never claims to be human and never invents rates,
   savings, testimonials, results, or carrier names.
6. **Calling hours and consent are the operator's responsibility.**
   Consent basis, permitted calling hours, do-not-call registries, and
   AI-disclosure rules vary by jurisdiction. The broker/operator confirms
   the rules for their market before the first batch. These gates are a
   floor, not legal advice.
7. **Keys stay in the vault.** Vapi, Twilio, and DocuSeal credentials
   live in a secure vault or environment variables — never in these
   files, never in chat. If a key is ever exposed, roll it.
8. **Ontario / Canada compliance — the short version** (full detail in
   GAP-REVIEW.md; the broker confirms all of this for her market):
   - **Licensing boundary:** In Ontario, insurance brokers are licensed
     through RIBO and agents through FSRA. Only a licensed person may
     sell, solicit, or negotiate insurance. This AI does none of those
     things — it books review calls with the licensed broker, sends
     documents, and logs. It never holds itself out as a broker, never
     recommends a product, and never discusses terms.
   - **CASL:** Voice calls are not CASL messages, but every follow-up
     **text and email is**. Send them only with consent on file
     (existing-client relationship or express consent), always identify
     the agency, and honour STOP/unsubscribe instantly.
   - **CRTC telemarketing rules:** Scrub lists against the National
     Do-Not-Call List where it applies, keep an internal do-not-call
     list and honour requests promptly (and permanently in this pack —
     stricter than the legal minimum), display a real caller-ID number,
     and call only inside permitted hours (see assistant-config.md).
   - **AI disclosure:** Every call identifies the agency and states the
     caller is an AI assistant in the first seconds — before any pitch.
   - **Recording:** Every call opens with a recording notice; recordings
     and transcripts are stored with the client record under the
     agency's privacy practices (PIPEDA).
   - **Framing that matters:** Treat the AI exactly the way Ontario
     treats an unlicensed staff member — it can book appointments, take
     messages, send documents, and log. The moment a conversation needs
     product knowledge, a licensed person takes it. Every script is
     written to that line.
9. **Broker controls stay with the broker.** Scripts run only in the
   version the broker signed off; changes are versioned, never edited
   live. The broker (or a licensed designate) reviews 100% of call
   recordings for the first batch and a sample thereafter. A single
   kill switch stops all calling immediately. Any complaint raised on
   any call is escalated to the broker the same day and its recording
   is preserved untouched. Before the first real batch, the broker
   notifies her errors-and-omissions insurer that AI-assisted calling
   is in use — her step, her policy.

---

## What's in the pack

| File | What it is |
|---|---|
| `START-HERE.md` | The five-minute start — order of operations, where data lives |
| `SETUP.md` | Step-by-step setup, including the master copy-paste prompt |
| `broker-buddy.md` | Broker Buddy, the conductor — how the broker runs the pack in plain language |
| `assistant-config.md` | Vapi assistant settings and the three tool contracts |
| `crm-pipeline.md` | Pipeline stages, call-log fields, follow-up cadence |
| `templates/` | Six complete call scripts (2 auto, 2 home, 2 life) |
| `templates/email/` | The email set — cadence follow-ups, quote follow-up, renewals, lapse rescue, booking confirmation, all with the CASL footer |
| `costs.md` | Running costs at dated list prices, a worked campaign budget, and how to size the spend envelope |
| `my-brokerage/` | **The brokerage's own files** — profile, carriers and lines, service area and hours, voice and rules, FAQ. The system's only source for agency facts |
| `dashboard.md` | The dashboard spec — calls, email/text tracking, CRM board, scheduling, signing, money, compliance log, reports |
| `docs/flows.md` | Flow maps — the call flow, Buddy orchestration, CRM pipeline, dashboard data flow |
| `USB-EDITION.md` | The hand-it-to-a-broker USB edition and its handover checklist |
| `GAP-REVIEW.md` | Gap review and panel record — what was checked, patched, and left as the broker's decision |

Start with START-HERE.md.

---

## License

MIT — see [LICENSE](LICENSE). The pack's scripts and documents may be
used and rebranded per installation through the placeholder table
above; credentials, lead lists, and client data are never part of
this repository.
