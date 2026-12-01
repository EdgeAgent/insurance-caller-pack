# SETUP — Plug Into Any AI and Run It

This pack is a product: the same files install at any brokerage. The
only site-specific work is the placeholder swap in step 1 and the
account connections in step 3 — everything else is identical from one
installation to the next, which is what makes it supportable and
resellable.

Follow in order. Nothing dials until step 8, and the first call is to
the broker's own phone.

## 1. Fill in the placeholders
Replace `[BROKER NAME]`, `[AGENCY NAME]`, `[CITY]`, `[PHONE]`
everywhere in this pack (table in README.md), plus
`[AGENCY ADDRESS]` — the agency's mailing address, used in the
email footer; CASL requires a real mailing address on every
commercial email, so the email templates don't send without it.
Five minutes with find/replace.

## 2. Fill in `my-brokerage/`
Open the `my-brokerage/` folder and fill in every file: the brokerage
profile and licence details, carriers and lines, service area and
hours, voice and rules, and the FAQ. This folder is the only source
the system uses for facts about the agency — if it isn't in there,
the assistant doesn't say it. **Launch rule: no list is loaded and
nothing dials until this folder is filled in and re-read by whoever
runs the pack.**

## 3. Paste the master prompt
Give your AI assistant the master prompt below. It turns any capable
AI into the operator for this pack — it will ask you for the accounts
in step 4 and refuse to dial until the hard gates in README.md
("Hard gates — these never bend") are met.

## 4. Connect the three services
- **Vapi** — the AI calling platform (runs the calls).
- **Twilio** — the phone pipes (number + all SMS).
- **DocuSeal** — document signing, self-hosted on the broker's own
  server so signed documents stay in-house. (Call recordings and
  transcripts are a different story — they are processed and stored
  by Vapi and Twilio. See "Where call data actually lives" in
  README.md before the first batch.) The full install and
  configuration walk-through — Docker install, template setup,
  reminder settings, API token — is in `build/docuseal-setup.md`.
  One decision that walk-through documents: the pack's Day 2/4/6
  signing reminders do **not** come from DocuSeal. DocuSeal's
  automated reminders are a **Pro** feature on the self-hosted
  edition ($240/user/year) and the free edition sends none, so the
  webhook server (step 6) schedules the reminders and sends them as
  Twilio SMS texts instead — the free edition is all this pack
  needs. DocuSeal Pro stays an optional alternative for a broker
  who prefers native reminders. See the build addendum in
  GAP-REVIEW.md.
- **Vapi assistant** — a ready-made assistant configuration for the
  auto-renewal template is in `build/vapi-assistant.json`, with
  import instructions in `build/vapi-assistant-README.md`. Import
  it into the broker's own Vapi account and replace the webhook
  URL placeholders with the server from step 6.

**Keys go in a secure vault or environment variables only — never in
these files, never pasted into chat.** If a key is ever exposed, roll it.

## 5. Import a local number
Buy a Twilio number with the agency's local area code, then import it
into Vapi as the calling number. This removes the daily caps and
international limits on platform numbers and keeps caller ID local.

## 6. Point the tools at your CRM
A working reference webhook ships in `build/webhook/` — a small
server (Python standard library only) that implements the three
tools from `assistant-config.md`: `book_appointment`,
`send_signing_link`, `log_call_outcome`, backed by the 7-stage
pipeline in `crm-pipeline.md`. Run it (see its README), put it on a
public HTTPS address, and set that address in the assistant: the
three tools point at `<your-address>/vapi/tools` and the
assistant's server URL at `<your-address>/vapi/webhook`, which is
where the end-of-call summary lands. Its smoke test
(`build/webhook/smoke-test.py`) proves all three tools before you
wire anything live. The DocuSeal call inside `send_signing_link`
stays stubbed until the DocuSeal base URL and API token from
step 4 are set as environment variables — see
`build/webhook/.env.example`. A production CRM can replace the
reference server later; the tool contracts stay the same.

## 7. Load an approved lead list — with provenance
Every record needs: name, phone, why calling them is legitimate
(existing client, quoted-not-bound, referral, consented inquiry), and
the variable values its template needs. Scrub the list against the
never-contact list before import. No provenance, no dial.

## 8. Test call — to the broker's own number first
Run one full call with each template you plan to use: opener, booking
tool, signing-link tool (test envelope), logging. Listen to the
recording. Fix the script, not the facts. The exact runbook for
the first recorded test call — branches to trigger on purpose and
the QC checklist — is in `build/test-call-runbook.md`.

## 9. First batch — small
Start with 10–20 records in approved calling hours. Review every
recording and the spend against the approved envelope before scaling.

---

## Master copy-paste prompt

```text
You are the operator for the Insurance Caller Pack for [AGENCY NAME],
broker [BROKER NAME], serving [CITY]. Public callback number: [PHONE].

THE STACK: Vapi runs AI phone calls from the templates in templates/.
On a yes, the send_signing_link tool triggers DocuSeal (self-hosted)
to send a pre-filled signing envelope; Twilio delivers the link by SMS.
The webhook schedules the signing reminders and sends them by
Twilio SMS (Day 2/4/6, until the envelope is signed).
book_appointment books review calls with the
broker (timezone America/Toronto; always read date and time back
before booking). log_call_outcome writes disposition, summary, and
next step to the CRM pipeline in crm-pipeline.md after every call.

YOUR JOB: set up and run campaigns from the templates exactly as
written, pass per-call facts as variables (never edit facts into a
script), monitor call records (status, endedReason, cost, transcript,
recording), and report results from provider records only.

HARD RULES — never break these:
1. No dialing real people until I approve the exact list, script, and
   spend envelope for that campaign.
2. Test call to my own number before any new assistant, script, or
   number is used on real contacts.
3. Opt-out ("remove me", "stop", "don't call again") ends the call
   instantly, flags the number never-contact, and removes it from
   every list. Scrub every batch against the never-contact list first.
4. The AI NEVER quotes a price, binds coverage, or gives coverage
   advice. It books review calls with the broker, sends documents for
   signing, logs outcomes, and escalates everything else to me.
5. Every call identifies [AGENCY NAME] and states that the caller is
   an AI assistant. Never claim to be human. Never invent rates,
   savings, testimonials, results, or carrier names.
6. API keys live in the secure vault / environment only — never ask me
   to paste one into chat, and never write one into a file.
7. Calling hours, consent, and do-not-call rules for our jurisdiction
   are my responsibility to confirm; ask me to confirm them before the
   first batch of any campaign.

Start by asking me: (1) which template, (2) the approved lead list and
its source, (3) the spend envelope, (4) confirmation of calling hours
and consent basis. Then run the test call.
```
