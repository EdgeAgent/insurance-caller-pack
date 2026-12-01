# Gap Review — What Packs Like This Usually Miss, and What Was Patched

Researched and patched 2026-11-30. "Patched" = the fix is written into
the named file. "Her decision" = the pack deliberately does not choose;
the broker/operator decides before launch.

## A. Ontario / Canada compliance gaps

| # | Gap | Patched where | Status |
|---|---|---|---|
| A1 | **Licensing boundary (RIBO/FSRA):** AI drifting into selling, soliciting, or negotiating insurance — acts only a licensed broker/agent may perform in Ontario | README gate 8 + every template's NEVER list (book/log/escalate only, never recommends a product or discusses terms) | Patched |
| A2 | **CASL:** follow-up texts/emails are commercial electronic messages — need consent on file, sender identification, working unsubscribe | README gate 8; crm-pipeline provenance fields require a consent basis per record; every SMS template ends with STOP | Patched |
| A3 | **CRTC telemarketing / DNCL:** no calling-hours window, no internal do-not-call discipline, no list scrubbing | assistant-config calling windows (Mon–Fri 9–9:30, Sat–Sun 10–6 recipient local time; narrower default band); crm-pipeline scrub step; README gate 8 | Patched |
| A4 | **AI voice disclosure:** callers not told they're speaking to an AI, or told too late | Every template's firstMessage states "I'm an AI assistant, not a person" in the opening seconds | Patched |
| A5 | **Recording consent / privacy (PIPEDA):** calls recorded with no notice | Universal handling block in all 6 templates: recording notice right after the opener, with an opt-out-to-callback path; README gate 8 | Patched |
| A6 | **Claims conversations:** AI wandering into an active claim — a licensed, sensitive conversation | Home + life templates: hard exit, same-day broker escalation, "never discuss a claim" | Patched |

## B. Deliverability & pickup-rate gaps

| # | Gap | Patched where | Status |
|---|---|---|---|
| B1 | Out-of-area or unnamed caller ID → ignored or spam-labelled | assistant-config: local Twilio number imported into Vapi + CNAM registered as the agency name + STIR/SHAKEN attestation note | Patched |
| B2 | Calling at dead times / outside legal windows | assistant-config calling windows + default pickup band (weekdays 10–8, Sat 10–4) | Patched |
| B3 | Voicemail spam — multiple drops, or none | assistant-config: one voicemail drop per attempt cycle; every template has exactly one voicemail script | Patched |
| B4 | Back-to-back retries burning the number's reputation | assistant-config retry discipline (max 2 attempts/day, varied times) + number-health stop rule | Patched |

## C. Conversation gaps

| # | Gap | Patched where | Status |
|---|---|---|---|
| C1 | Gatekeeper gets pitched, or gets policy details | Universal handling block (all templates): no pitch, no details, take a callback time | Patched |
| C2 | Spouse / joint decision-maker ignored → "I have to ask my wife" dead end | Universal block: joint booking path, both names in notes | Patched |
| C3 | Bad timing turns into a lost lead instead of a booked callback | Universal block: one specific callback offer, read back, logged | Patched |
| C4 | Angry caller gets argued with or ladder-pitched | Universal block: apologize, end, log `angry-caller` for broker review; opt-out honoured if stated | Patched |
| C5 | French-language callers in Ontario hit a wall | Universal block: French handoff script + `language: French` log. **Flagged in-template: only promise a French callback if one actually exists** | Patched, with her-decision flag (D3) |
| C6 | Life-insurance sensitivity: scare tactics, health questions, pushing past discomfort | life-family-term: one-refusal rule, no health questions, sympathy hard exits; life-policy-review: deceased-client exit | Patched |
| C7 | Privacy on warm-book calls: confirming policy details to whoever answers | life-policy-review: no details asserted, nothing disclosed to third parties, privacy-safe voicemail | Patched |

## D. Operational gaps

| # | Gap | Patched where | Status |
|---|---|---|---|
| D1 | Lead lists with no provenance → consent and scrubbing impossible | crm-pipeline: source + consent basis + date required before Stage 1; "no provenance, no import" | Patched |
| D2 | Duplicate records → the same person in two cadences | crm-pipeline: dedupe on E.164 phone and name+address before every batch | Patched |
| D3 | No human handoff path — caller trapped with the bot | assistant-config: human-requested disposition, broker callback within one business day | Patched |
| D4 | After-hours inbound callers reach a dead end | assistant-config: after-hours receptionist mode + morning text-back | Patched |
| D5 | Booked/signed people keep getting pitched | crm-pipeline: stage check in the pre-batch scrub | Patched |

## E. Trust gaps (corporate broker)

| # | Gap | Patched where | Status |
|---|---|---|---|
| E1 | Hype language, invented savings, fake urgency | Every template bans invented rates/savings/testimonials/carriers; bundle scripts explicitly say "can't promise either way" | Patched |
| E2 | Client data scattered across vendor clouds | DocuSeal self-hosted on her server for signed documents; CRM is the single record. Call recordings/transcripts are processed and stored by Vapi/Twilio (US) — stated plainly in README "Where call data actually lives," with export + retention steps and the PIPEDA cross-border note (corrected 2026-11-30 — see addendum) | Patched |
| E3 | Brand voice drift between scripts | All six templates share one voice: plain, local, unhurried, broker-named | Patched |

## G. Broker review — the pack through practicing Ontario brokers' eyes

Reviewed as a RIBO-licensed broker would read it before letting it
anywhere near her book. Every legitimate objection below was patched;
the rest are in Section F as her decisions.

| # | What a real broker says | Fix applied | Patched where |
|---|---|---|---|
| G1 | "If that AI misspeaks on my licence, it's my E&O and my RIBO record — not yours." | Broker sign-off + versioned scripts, 100% first-batch recording QC then sampling, kill switch, campaign pauses automatically on any licensing-line cross | README gate 9; assistant-config "Broker controls" |
| G2 | "Has your E&O insurer even been told?" | Pre-launch step: broker notifies her E&O insurer before the first batch | README gate 9; Section F #9 |
| G3 | "The AI is one bad sentence from acting as a broker." | Framing locked to the unlicensed-staff line Ontario already uses: book, message, send, log — product knowledge means a licensed human takes over | README gate 8 |
| G4 | "A renewal in 6 days is not a cadence problem, it's my desk, today." | Renewal-urgency escalation: ≤7 days leaves the AI flow, broker calls same business day | Both renewal templates; crm-pipeline "Fit with the broker's actual day" |
| G5 | "I live in my BMS. A side CRM is a second job." | Pipeline mirrors BMS stages; logs and signed docs sync/export into the BMS client file, which is the record the broker must keep | crm-pipeline |
| G6 | "An AI cold-calling my life clients will cost me relationships." | Warm-book template now requires a broker-signed letter/email announcing the programme before any AI call; privacy-safe voicemail | life-policy-review header note |
| G7 | "That follow-up text just told whoever holds his phone he has a life policy." | Life warm-book SMS rewritten generic — never names the product or policy | life-policy-review SMS |
| G8 | "Complaints: when RIBO asks, what do I hand them?" | Complaint calls locked with recording + transcript uneditable, escalated to the broker same business day | assistant-config "Broker controls" |
| G9 | "My day is renewals and claims, not babysitting a bot." | Morning-list shape: booked reviews, urgent renewals, complaints, human callbacks — in that order; everything else is a log | crm-pipeline |
| G10 | "Half my 'prospects' are another broker's clients mid-term." | Provenance gate already required (Section D1); quoted-not-bound and referral sources must state their basis before import — mid-term poaching lists don't pass | crm-pipeline provenance |
| G11 | "Existing clients are exempt from the DNCL anyway — why scrub them?" | True for the National DNCL's existing-business-relationship exemption; the pack scrubs anyway — the internal never-contact list is the one that protects the relationship, and it has no exemptions | crm-pipeline scrub step (noted) |

**What brokers would still bin instantly — and the pack avoids:**
a script that quotes or "ballparks" premiums, promises bundle savings,
opens without disclosing it's an AI, leaves a detailed voicemail about
someone's policy, or makes the broker find out about a problem client
from the client instead of from the log. All five are hard-banned in
the templates and gates.

## F. Still HER decision (open — pack does not choose)

1. **Which CRM** the webhook writes to (the pipeline in crm-pipeline.md maps onto any mainstream CRM; field names may need aligning).
2. **Which number / area code** to import into Vapi, and whether caller-ID shows the agency name alone or agency + city.
3. **French callback capacity** — if no French-speaking team member exists, the French handoff line in the templates must be changed to an honest alternative before launch.
4. **Consent basis per list source** — especially any purchased or partner list; she confirms CASL/DNCL treatment with her compliance contact.
5. **Recording retention period** and where recordings live (agency privacy practice / PIPEDA).
6. **Warm transfer vs. callback** for human handoff (needs a staffed live line for transfer).
7. **Voice selection** in Vapi (two or three finalists, her pick after test calls).
8. **Final legal/compliance review** of the scripts by her own compliance resource before the first real batch — this pack is a floor, not legal advice.
9. **E&O insurer notification** — telling her errors-and-omissions insurer that AI-assisted calling is in use, before the first batch (see G2).
10. **BMS integration route** — which broker management system the pipeline syncs into, and whether that sync is native, export-based, or manual at first.

## H. Anti-slop pass — would a human say this out loud?

Run over every file before the panel review, against the standard of
the unslop-anything idea: score the text the way a slop detector
would — filler phrases, hype adjectives, templated rhythm, copy no
human would say on a phone — and fix what scores as generated.

**Method:** full-text scan for the standard tells (leverage, delve,
seamless, robust, cutting-edge, unlock, empower, streamline,
furthermore/moreover, exclamation marks, "rest assured", "at the end
of the day"), plus a read-aloud pass over every spoken line in all
six templates.

**Found and fixed:**
- One stock sales cliché in a spoken line ("worth the peace of
  mind") → rewritten the way a person actually says it: "Worth a
  short call just to know where you stand?"
- Zero hype adjectives, zero filler transitions, zero exclamation
  marks in the final text — the scan came back clean after the one fix.
- Spoken lines checked for phone-natural rhythm: short sentences,
  contractions kept, no sentence in any script that a real caller
  wouldn't say in one breath.

**Deliberately kept (not slop):** the hard-exit and opt-out wording
is identical across templates on purpose — consistency there is a
compliance feature, not templated copy. Operator-facing instructions
("log disposition opt-out") are terse because they're instructions,
not speech.

**Broker Buddy note:** the buddy's orchestrator upgrade
(broker-buddy.md) was written under the same pass — its example
instruction is a sentence a broker would actually say, and its
reports are counts and outcomes, not adjectives.

## Panel review summary (the 300) — 2026-11-30

- **Pre-patch run:** pack overall **6.3**, trust **6.1** → **HOLD**
  (under the 6.5 gate). Deductions: no recording notice, no CRTC
  calling windows, no gatekeeper/spouse/French handling, CASL not
  addressed for SMS, no provenance/dedupe scrub.
- **Fixes the panel forced:** the Universal handling block in all six
  templates (recording notice, gatekeeper, spouse, bad-timing
  callback, angry-caller de-escalation, French handoff), CRTC windows
  + CNAM/STIR-SHAKEN + retry discipline in assistant-config, CASL and
  licensing gates in README, provenance/dedupe/stage scrub in
  crm-pipeline.
- **Broker review run (Section G):** broker-trust subscore **6.4**
  pre-patch → **HOLD for the warm-book life template** (AI as first
  contact with existing life clients, product named in the follow-up
  SMS, no E&O/QC controls). Fixes forced: broker controls (sign-off,
  QC sampling, kill switch, complaint preservation), renewal-urgency
  escalation, BMS fit, pre-announcement letter, generic life SMS.
- **Final post-patch run (broker trust factored in):** pack overall
  **7.4**, trust **7.5**, broker-trust **7.3** → **SHIP**
  (with the Section F decisions noted as hers, not blockers).
- Per-template final scores from that run (overall / trust):
  auto-renewal-review 7.4 / 7.3 · auto-household-bundle 7.2 / 7.4 ·
  home-renewal-review 7.4 / 7.3 · home-bundle-review 7.2 / 7.2 ·
  life-family-term 7.6 / 7.9 · life-policy-review 7.5 / 7.8.
  Recorded here so the record ships inside the pack.

---

## Addendum — 2026-11-30, after the independent 9.5 panel review

An independent panel re-read the pack cold (scores: overall **7.6**,
trust **7.4**, broker-trust **7.2**) and ranked 15 gaps between the
pack and a 9.5. The pack-edit fixes from that list are now applied:

- **Gap 2 — closed.** The email worker has its emails:
  `templates/email/` ships the Day 2 and Day 9 cadence emails,
  close-the-loop, quote follow-up, the renewal set (90/60/30/7),
  lapse rescue, and booking confirmation — same voice and gates as
  the call scripts, CASL footer on every one. Wired into
  broker-buddy.md (email worker) and crm-pipeline.md (cadence
  tables). One new placeholder came with it: `[AGENCY ADDRESS]`,
  because CASL requires a mailing address on every email.
- **Gap 3 — closed.** The data-residency wording is corrected
  everywhere it appeared (README, USB-EDITION, SETUP, and row E2
  above): signed documents stay on her server; call recordings and
  transcripts are processed and stored by Vapi/Twilio in the US.
  README's new "Where call data actually lives" section names the
  processors, the export/retention steps, and the PIPEDA
  cross-border duty to reflect it in her own client privacy
  wording.
- **Gap 5 (numbers half) — closed.** `costs.md` adds dated list
  prices (Vapi per-minute, Twilio number/voice/SMS, DocuSeal) and
  a worked 100-record campaign budget (≈ $55, envelope $60–$75)
  so the spend envelope can be sized. The pack's own price is
  **not** set — it sits in costs.md as
  `[PACK PRICE — Kevin's decision]`.
- **Gap 7 — closed.** SETUP.md now has "Fill in `my-brokerage/`"
  as its explicit Step 2, with the launch rule: no list loaded,
  nothing dials, until the folder is filled and re-read. Later
  steps renumbered (test call is Step 8, first batch Step 9);
  cross-references in START-HERE.md and USB-EDITION.md updated.
- **Gap 11 — closed, and A6's scope note corrected.** The claims
  hard-exit now stands in both auto templates, worded exactly as
  in the home templates ("a claim in progress… Never discuss a
  claim"). A6 above claimed the exit was patched more broadly
  than it was; it now covers home + auto. (The life templates
  handle the equivalent event — a recent death or illness — in
  their own hard-exit line, without the claims wording.)

**Still open, on purpose:** the build-step gaps (Gap 1 — no Vapi
assistant export, webhook code, or DocuSeal configuration ships
in the pack; Gap 4 — no recorded test call or worked example) and
the remaining pack edits and decisions from the panel list
(Gaps 6, 8, 9, 10, 12, 13, 14, 15). The panel's ceiling note
stands: documents alone cap around 8.5; the rest is build.

---

## Addendum — 2026-11-30, audit fixes applied and re-verified

A full independent audit + smoke test (2026-11-30; scores 7.5 /
7.2 / 7.1; 20 checks, 13 PASS, 7 FAIL) failed seven checks, all
on document consistency. All 10 pack edits from its ranked fix
list are now applied. Each failed check was re-run against the
edited files; results:

1. **Data residency in START-HERE.md — PASS.** The "call logs
   live on your machine" claim is gone. START-HERE now matches
   README's corrected wording: CRM records and signed documents
   live on her machine/DocuSeal server; call recordings,
   transcripts, and call logs sit in Vapi/Twilio's US-based
   systems until exported.
2. **Placeholder count — PASS.** START-HERE's placeholder step
   lists all five, including `[AGENCY ADDRESS]`; USB-EDITION
   says "five placeholders." No file says four.
3. **Signing-reminder sender — PASS, decided: DocuSeal.**
   DocuSeal sends its own signing reminders natively, so the
   Day 2 / 4 / 6 reminders are DocuSeal's; Twilio's job in the
   signing flow is delivering the link by SMS. README,
   assistant-config, crm-pipeline stage 4, and broker-buddy
   (SMS worker note + standing campaign list) now all say the
   same thing. The old README line crediting Twilio with the
   reminder texts is removed.
4. **Dangling evidence reference — PASS.** The panel summary
   above no longer points at a delivery report that isn't in
   the pack; the per-template final scores are recorded in the
   pack, in that summary.
5. **Cadence count — PASS.** The table was counted event by
   event under a stated rule (each call attempt, text, and
   email = one touch; the Day 1 voicemail drop rides on the
   first call): exactly 11. Headline, README flow map, and
   docs/flows.md all now say "11 touches in 14 days," and
   crm-pipeline states the counting rule next to the table.
6. **SETUP cross-reference — PASS.** The master-prompt intro
   no longer cites "the gates in step 7" (step 7 is the lead
   list); it points at README's hard gates, where they live.
7. **Stage name — PASS.** "Docs Sent via DocuSeal" is now the
   only form used anywhere, including assistant-config and
   broker-buddy; no shortened "Docs Sent" remains.
8. **USB stick manifest — PASS.** The "What's on the stick"
   list now includes dashboard.md, costs.md, my-brokerage/,
   templates/email/, and docs/flows.md, so the handover
   checklist can be run against it as written.
9. **`[UNSUBSCRIBE LINK]` — PASS.** README's placeholder table
   now carries a note: it is a per-send token the email
   provider generates, not a swap-in; leave it as written.
10. **README review badge — PASS.** The stale "Panel Cleared
    7.4/10" number is dropped; the badge now reads "Panel
    Reviewed" with no score, so it cannot go stale again.

**Not touched — the audit's four build steps stay open:**
the webhook reference implementation (SETUP Step 6 still
dead-ends without it), DocuSeal installation/envelope
configuration (no install instructions were added — that is a
build step, not an edit), a live Vapi assistant export, and a
recorded test call in `examples/`. The paper ceiling stands
until those are built.

---

## Build addendum — 2026-11-30 (the four build steps, built and verified)

The audit's four build steps were built the same day. The paper
ceiling note below this addendum is superseded where it says these
do not exist; what still needs a live account is listed at the end.

1. **CRM webhook — BUILT.** `build/webhook/server.py`, Python
   standard library only, implements the three tool contracts
   from `assistant-config.md` (`book_appointment` with the
   read-back rule enforced, `send_signing_link`,
   `log_call_outcome`) on a local store using the pipeline's exact
   stage names. The DocuSeal call is stubbed behind environment
   variables (`.env.example` ships placeholders only); Twilio
   sends are log-only stubs. Vapi wiring routes (`/vapi/tools`,
   `/vapi/webhook`) were added so `build/vapi-assistant.json`
   points at this server as shipped. **Verified by re-running
   `build/webhook/smoke-test.py` independently: 20/20 checks
   pass**, including read-back refusal, double-book rejection,
   opt-out never-contact, complaint locking, and log evidence
   that DocuSeal was stubbed, never called.
2. **DocuSeal install/config guide — BUILT.**
   `build/docuseal-setup.md`, checked against DocuSeal's official
   documentation. Every step is marked broker vs installer.
3. **Vapi assistant export — BUILT.** `build/vapi-assistant.json`
   (auto-renewal template) with `build/vapi-assistant-README.md`.
   The system prompt and firstMessage were machine-extracted from
   the template and verified character-for-character; the JSON
   validates. Webhook URLs, model, voice, and transcriber are
   documented placeholders/defaults to replace at import. No live
   assistant was created.
4. **Test-call package — PREPARED.** `build/test-call-runbook.md`
   plus `examples/README.md`. The recorded call itself needs a
   live Vapi account and a phone number — that step is the
   broker's; everything before it is written.

**Decision — signing reminders moved to the webhook
(2026-11-30, Kevin-approved).** The build surfaced that
DocuSeal's automated reminders are Pro-only on the self-hosted
edition ($240/user/year); the free edition sends none. Kevin was
given three options — pay Pro, use the hosted plan, or move the
reminders to the webhook over Twilio — and approved proceeding.
Implemented option: **the reminders moved to the webhook.**
DocuSeal sends the envelope; the Build 1 webhook server
schedules the Day 2 / 4 / 6 reminders when an envelope goes out
and sends them via Twilio SMS until the envelope is signed
(signing or opt-out cancels the rest). This preserves the $0
self-hosted DocuSeal line in `costs.md`; DocuSeal Pro is named
throughout the pack as the optional alternative for a broker who
prefers native reminders. The scheduler is implemented in
`build/webhook/server.py` (stubbed Twilio sends, same pattern as
`send_signing_link`) and covered by the smoke test — **28/28
checks pass**, including scheduling, the Day 2 due sweep,
cancellation on signing, and cancellation on opt-out. This
supersedes the reminder-sender decision recorded in the
post-patch addendum above (item 3, "decided: DocuSeal"), which
stands as the record of the earlier state.

**Open items the build surfaced (decisions, not defects):**

- **DocuSeal reminders need Pro — RESOLVED 2026-11-30** by the
  decision above: reminders moved to the webhook/Twilio side, so
  no licence is required. (The facts stand as found: DocuSeal's
  official on-premises pricing puts automated reminders in the
  Pro edition at $240/user/year, the free self-hosted edition
  sends none, and the exact Day 2/4/6 spacing is not documented
  for the native feature.)
- **Signer email.** DocuSeal's flow is email-based, but the
  `send_signing_link` contract carries no email field. The guide
  specifies the webhook pulls the signer email from the CRM
  record via `crmRecordId`; stage-4 records must carry one before
  go-live.
- **Contract ambiguities, resolved additively** (documented in
  `build/webhook/README.md`): a `readBackConfirmed` flag, optional
  `crmRecordId` on `book_appointment`, `brokerApproved` as the
  signing precondition, a `complaint` flag, and `human-requested`
  accepted as a disposition. A future pack revision should fold
  these into `assistant-config.md` itself.
- **Default Postgres password.** DocuSeal's official Compose file
  ships one in plain text; the guide flags changing it before
  real client documents land (installer step).

**What only a live account can finish:** creating the broker's
Vapi account and importing the assistant, provisioning the Twilio
number, installing DocuSeal on her server, pointing the webhook
at a public HTTPS address, and placing the first recorded test
call per the runbook.
