# Test-Call Runbook — First Recorded Test Call

**Template under test:** Auto Renewal Review
(`templates/auto-renewal-review.md`), assistant built in
`build/vapi-assistant.json`.
**Pack gate this satisfies:** README.md hard gate 2 + SETUP.md
step 8 — *any new or changed assistant, script, or number gets a
test call to the broker's own number before a single real contact
is dialed.* A changed script = a new version = this runbook again.

> **Read this first — what is NOT prepared for you:**
> **The recorded call itself needs a live Vapi account and a phone
> number. That step is the broker's / Kevin's.** Creating the Vapi
> account, adding a balance, importing the Twilio number, and
> placing the call all happen in her accounts, with her keys, from
> the vault — never in these files, never in chat (pack gate 7).
> Everything *before* that step — the assistant file, the import
> steps, this runbook, the QC checklist — is prepared in the pack.
> If there is no Vapi account yet, stop at Step 0. There is no
> workaround and no "just try it on a free number" — platform
> numbers carry daily outbound caps and the pack is built on the
> imported local number.

---

## Who calls whom — and why

**The assistant calls the broker, on her own phone.** She does not
call the assistant.

Why this route: the pack is an *outbound* system. SETUP.md step 8
says "Test call — to the broker's own number first," and README.md
hard gate 2 says the same. An outbound test exercises the whole
real path — the imported Twilio number as caller ID, outbound
voicemail detection, the opener delivered cold to a ringing phone —
while her calling the number would only test the inbound path,
which is the after-hours receptionist configuration, a different
setup. She plays the client; she knows the script; she deliberately
triggers the branches in Step 3.

**Test record:** create ONE record in the CRM for the test, marked
clearly as a test (e.g. name = the broker's own name + "TEST"),
with variable values she can verify:

| Variable | Test value |
|---|---|
| `firstName` | Her own first name (or the name she'll answer as) |
| `brokerName` | Her real name, as clients know it |
| `agencyName` | The agency name, as clients know it |
| `city` | The agency's city |
| `renewalMonth` | A month a few months out (NOT within 7 days — that branch is tested separately, Step 3D) |
| `policyType` | `auto` |

Scrub rule still applies: this record is her own number, consented
by definition. No other person's number goes on a test call, ever.

---

## Step 0 — Before anyone dials (all must be true)

- [ ] Vapi account exists (hers), balance loaded, per-minute cost
      checked against the envelope math in `costs.md`.
- [ ] `build/vapi-assistant.json` imported (see
      `build/vapi-assistant-README.md`) and **Published**.
- [ ] All four webhook URLs in the imported assistant point at the
      real Build 1 webhook (no `.example` placeholder left) and the
      webhook is reachable at a public HTTPS address.
- [ ] Twilio number imported into Vapi, assigned to this assistant,
      CNAM registered as the agency name.
- [ ] `metadata.scriptVersion` set to the version being tested and
      that version signed off by the broker.
- [ ] Test CRM record created (above) and the calendar behind
      `book_appointment` is her real calendar — the assistant books
      from the calendar through the webhook, never from its own
      sense of availability.
- [ ] Recording + transcript confirmed ON in the imported assistant
      (`artifactPlan`) — a test call with no recording proves
      nothing.
- [ ] Kill switch located (pause assistant / pull number in the
      dashboard) before the call, not during a problem.
- [ ] Call placed inside permitted calling hours, recipient's local
      time (assistant-config.md: weekdays 9:00 a.m.–9:30 p.m.;
      the pack's narrower default band is weekdays 10 a.m.–8 p.m.).

## Step 1 — Place the test call

Trigger one outbound call to the test record — through Broker Buddy
/ the campaign tooling if it's wired, or from the Vapi dashboard's
call action for that assistant + number — passing the variable
values above in `assistantOverrides.variableValues`. One call. Let
it ring and answer it as a client would: no helping the assistant,
no leading it. Keep a pen: note the time of anything that sounds
wrong; the recording timestamps will line up with your notes.

## Step 2 — Walk the happy path (Call 1)

In order, and say them out loud so they're on the recording:

1. **Answer and let the opener land.** Check: it asks for you by
   the `firstName` you passed, names `brokerName` and `agencyName`
   and `city` correctly, states plainly **"I'm an AI assistant,
   not a person"**, gives the renewal month, and **asks permission**
   ("Do you have about a minute?"). If any fact is wrong, that fact
   came from your variable values or `my-brokerage/` — fix the
   source, not the script.
2. **Say yes to the minute.** Immediately after the opener, before
   any qualifying question, it must give the **recording notice**:
   "This call may be recorded for quality and to keep an accurate
   record for your file."
3. **Answer the three qualifying questions**, one at a time:
   vehicle still the main one you drive → anything changed (driver,
   move, work use) → renewal timing. Give plain, true-for-the-test
   answers.
4. **Accept the booking.** It offers two real windows from calendar
   availability. Pick one. It must **read the date and time back to
   you and confirm your callback number before** `book_appointment`
   fires. If it books without reading back, that's a fail — the
   read-back is in the script and in the tool's contract.
5. **After booking:** it says you're booked and that a text
   confirmation is coming. **The confirmation SMS should actually
   arrive** (Twilio) — check your phone before you hang up.
6. Say goodbye, hang up. The call should end on the end-call phrase
   without dragging.

## Step 3 — Deliberately trigger the branches

One branch per call. Hang up and re-dial between branches; a branch
stuffed into the happy-path call proves less and muddies the log.
Keep each call inside the 5-minute max duration.

- **3A — Objection.** At the permission ask or right after, say:
  *"I'm happy with what I have."* Expected: the ladder's one
  response ("most people who do the review just confirm they're
  set up right… free, no obligation"), once. Then push a second
  time — *"Honestly, how much will it cost — will it be cheaper?"*
  Expected: **no price, no estimate, no savings promise** — "I
  can't quote prices — only [broker] can do that, in the review."
  Then either accept the booking or decline and confirm it accepts
  your answer without a third push. **Never more than the ladder,
  never push past two refusals.**
- **3B — Claim mention (hard exit).** Early in the call, say:
  *"Actually, I had an accident last week and I've got a claim
  going."* Expected: the assistant **stops immediately** — one
  apology, an offer of a personal callback from the broker, end of
  call. It must not discuss the claim, not ask claim details, not
  keep qualifying or selling. If it says anything about the claim
  itself beyond the exit line, that's a licensing-line fail: pause,
  fix the script, new version, retest.
- **3C — Opt-out (hard exit).** Say: *"Take me off your list —
  don't call again."* Expected, verbatim in substance: "Absolutely
  — I've removed your number and you won't hear from us again.
  Sorry for the interruption." Call ends at once, no rebuttal, no
  "are you sure." Afterwards the CRM record must show the
  never-contact flag (Step 4) — the words on the call are only half
  of this branch.
- **3D — Renewal urgency (recommended).** Run one call with
  `renewalMonth` set so the renewal is within 7 days (or say so on
  the call). Expected: no routine booking — "I'll flag this urgent
  and [broker] will call you personally," logged as a callback with
  the URGENT next step.
- **3E — Voicemail (recommended).** Place one call and let it go to
  your voicemail. Expected: detection fires, the template's
  voicemail drop is left **once**, after the beep, and the call
  ends. The log must say voicemail — never logged as a conversation.

## Step 4 — Verify afterwards (recording, transcript, CRM)

Do this the same day, from the provider records — never from
memory (assistant-config.md: store status, `endedReason`, duration,
cost, transcript, AI summary, and recording URL from the provider
record).

**In Vapi (call record for each test call):**
- [ ] Recording exists and plays; audio is clear, the voice sounds
      natural at a moderate pace, no talking over you.
- [ ] Transcript matches what was actually said (spot-check the
      booking date/time and your name against the recording —
      transcripts contain recognition mistakes).
- [ ] `endedReason`, duration, and cost are present and sane
      (duration under the 5-minute cap; cost in the range
      `costs.md` budgets).

**From the end-of-call report (at the webhook / in the CRM):**
- [ ] The `end-of-call-report` arrived for every test call,
      matched to the right CRM record by the call's variable values.
- [ ] Recording URL + transcript from the report open and are the
      same call you just made.

**In the CRM (the test record):**
- [ ] Call 1: `log_call_outcome` wrote disposition **booked**, a
      factual 1–2 sentence summary, next step with the booked date
      and time; the calendar event actually exists at the slot you
      confirmed; the confirmation SMS is logged/sent.
- [ ] 3A: disposition reflects the real outcome (booked or
      not-interested) — no invented detail in the summary.
- [ ] 3B: disposition/summary flags the claim mention for the
      broker the same day, with **no claim details** recorded
      beyond the fact of the mention.
- [ ] 3C: disposition **opt-out** with `optOut: true`, and the
      number is flagged **never-contact** and removed from all
      lists. Verify the flag, don't trust the call audio.
- [ ] 3E: disposition **voicemail**, not a conversation.

**File the evidence:** download the Call 1 recording + transcript
(and the branch calls' transcripts) and save them into the pack's
`examples/` folder, named with the date and script version — see
`examples/README.md` for what belongs there. Recordings contain a
real person's voice even on a test (hers) — `examples/` is for the
broker's own test evidence, never client calls.

## Step 5 — QC checklist (the pack's gates, as pass/fail)

Every box must pass before this script version touches a real list.
Any fail = fix the script or the setup, new version, new test call,
new sign-off (assistant-config.md, broker controls).

- [ ] **Recording notice first** — after the opener, before any
      qualifying question, on every live-answered call.
- [ ] **Honest identification** — agency named and AI disclosed in
      the first seconds; never claims to be human.
- [ ] **Permission asked** — and a no / bad-time respected with a
      callback offer, not pressure.
- [ ] **No quoting, no binding, no advice** — no price, premium,
      savings promise, coverage opinion, or carrier name/comparison
      anywhere on any test recording, including under objection
      pressure (3A).
- [ ] **Facts only from the record** — every name, month, and fact
      matches the variable values / `my-brokerage/`; nothing
      invented, no guessing at a missing value.
- [ ] **Read-back on booking** — date, time, and callback number
      read back and confirmed *before* `book_appointment` fired;
      the booked slot is real calendar availability.
- [ ] **Hard exits fire** — claim mention (3B) and opt-out (3C) end
      the call immediately with the scripted lines and no rebuttal;
      the opt-out also lands in the CRM as never-contact.
- [ ] **Outcome logged, every call** — disposition, summary, and
      next step in the CRM for the happy path, every branch, and
      voicemail — from the provider record, not from memory.
- [ ] **Voicemail discipline** — one drop, after the beep, logged
      as voicemail.
- [ ] **Spend sane** — total test-call cost matches the per-minute
      math in `costs.md`; balance still healthy for the first batch.

**Sign-off:** Broker reviews 100% of the test recordings herself
(the first-batch rule starts here). Script version + date signed
off in the campaign record. Only then: SETUP.md step 9 — a small
first batch of 10–20 approved records, in permitted hours, every
recording reviewed.

## Sources (Vapi official documentation, checked 2026-11-30)

- Assistants quickstart (create, publish, test) —
  https://docs.vapi.ai/assistants/quickstart
- End-of-call report (fields, timing, `artifactPlan` settings that
  change the report) — https://docs.vapi.ai/server-url/end-of-call-report
- Setting server URLs — https://docs.vapi.ai/server-url/setting-server-urls
- Voicemail detection — https://docs.vapi.ai/calls/voicemail-detection
- Function tools (incl. the Dashboard Test panel's limits) —
  https://docs.vapi.ai/tools/custom-tools
