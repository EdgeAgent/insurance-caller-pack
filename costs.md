# Costs — What Running This Pack Actually Costs

Broker Buddy enforces a spend envelope on every campaign. This page
is how the broker sizes that envelope: the real per-unit prices,
where they come from, and one worked campaign budget.

**All figures are US dollars** (Vapi and Twilio both bill in USD)
and are list prices **checked 2026-11-30** against the vendors'
published pricing. Vendors change prices; check the console before
a big campaign. These are costs, not promises — the pack never
quotes a client a price, and it doesn't promise the broker one
either. It shows her the meter.

## The pack itself

**[PACK PRICE — Kevin's decision]**

The running costs below are what the services charge on top of the
pack, whoever installs it.

## Per-unit running costs

| Item | Cost | Notes |
|---|---|---|
| Vapi hosting | **$0.05 / call minute** | The orchestration fee only. Speech-to-text, the language model, and the voice are passed through at the providers' cost. |
| Vapi all-in (typical stack) | **≈ $0.08–$0.13 / minute** | Vapi's own pricing calculator, with common transcriber/model/voice choices: 1,000 minutes ≈ $82–$129. Budget at the top of the range; be pleasantly surprised, not caught short. |
| Vapi package (optional) | $0 usage-only, or Core $29/mo | Usage-only is fine to start. Core adds concurrency and longer recording retention. |
| Twilio local number (Canada) | **$1.15 / month** | The agency's local calling number. Toll-free is $2.15/mo. |
| Twilio voice (Canada, outbound) | **$0.014 / minute** | The carrier leg of every call, on top of Vapi. Inbound is $0.0085/min. |
| Twilio SMS (Canada) | **$0.0083 / segment + carrier fee ≈ $0.006–$0.009** | Call it **≈ $0.017 per text** all-in. A segment is 160 plain characters; longer texts bill as more segments. |
| DocuSeal | **$0 licence self-hosted** | Open source, runs on the broker's own server — her costs are the server itself (a small VPS, roughly $5–$20/mo, or a machine she already has) plus her time keeping it updated. The hosted DocuSeal Pro cloud, if she ever prefers it, lists at $20/user/mo + $0.20 per completed document — but the pack is built on the self-hosted install. **Reminder decision (2026-11-30, Kevin-approved): DocuSeal's automated reminders are a Pro feature — the free self-hosted edition sends none — so the pack does not use them. The webhook server schedules the Day 2/4/6 signing reminders and sends them as Twilio texts (priced in the Twilio SMS row above); DocuSeal itself stays $0 self-hosted. Self-hosted Pro at $240/user/year remains an optional alternative for a broker who prefers DocuSeal-native reminders. See the build addendum in GAP-REVIEW.md.** |

## Worked example — one renewal campaign, 100 records

A normal month's renewal batch for a solo broker: 100 records run
through the renewal cadence. Assumptions, stated so she can argue
with them:

- **Call time:** about 400 billable minutes total across all
  attempts — live conversations run 3–4 minutes; voicemail drops
  and no-answers are short, but they still bill.
- **Texts:** about 250 across the batch — voicemail follow-ups,
  booking confirmations, reminders, signing links.
- **Documents:** a handful of DocuSeal envelopes, self-hosted.

| Line | Math | Cost |
|---|---|---|
| Vapi all-in call time | 400 min × $0.11 (mid-range) | ≈ $44 |
| Twilio voice leg | 400 min × $0.014 | ≈ $5.60 |
| Twilio SMS | 250 × $0.017 | ≈ $4.25 |
| Twilio number | 1 month | $1.15 |
| DocuSeal (self-hosted) | licence | $0 |
| **Campaign total** | | **≈ $55** |

**Set the envelope at $60–$75 for a batch this size** — a little
headroom for a chatty month, and the wall still stops a runaway
campaign cold. Scale the math, not the guesswork: double the
records, roughly double the call and text lines. The number line
stays $1.15.

## The rule that goes with the numbers

The envelope is approved per campaign, on the plan screen, before
anything dials (README gate 1, broker-buddy.md hard limit 3). When
spend reaches the envelope, the workers pause and report where
they stopped. A broker who wants a bigger batch approves a bigger
envelope — the system never decides that for her.
