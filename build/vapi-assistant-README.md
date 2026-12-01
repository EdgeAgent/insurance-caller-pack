# vapi-assistant.json — what it is and how to import it

**What this file is:** a single, import-ready Vapi assistant
configuration for ONE template — **Auto Renewal Review**
(`templates/auto-renewal-review.md`) — generated from
`assistant-config.md` (settings + the three tool contracts) and the
template itself. The system prompt and `firstMessage` in the JSON are
the template's text **verbatim** (verified character-for-character
against the template file at build time — the script, permission ask,
three qualifying questions, objection ladder, renewal-urgency rule,
Universal handling block, and hard exits are all in there unchanged).
The SMS follow-up section of the template is **not** in the prompt —
that is a post-call Twilio step, not something the assistant says.

**What it is not:** a live assistant. Nothing has been created in any
Vapi account, no key has been used, and no call has been placed.
Importing it is the broker's step, inside her own Vapi account.

---

## How to import it (once she has a Vapi account)

Two routes — pick one:

1. **API (keeps the file as the source of truth — recommended).**
   With her own Vapi private key in her environment (never in this
   file, never in chat — pack gate 7):

   ```bash
   curl -X POST https://api.vapi.ai/assistant \
     -H "Authorization: Bearer $VAPI_API_KEY" \
     -H "Content-Type: application/json" \
     -d @build/vapi-assistant.json
   ```

   Save the returned assistant `id`. Later script changes are a new
   version: edit the template, regenerate this file, PATCH the
   assistant — never edit live (assistant-config.md, broker controls).

2. **Dashboard (field by field).** Assistants → Create Assistant
   (blank), then copy in: First Message, System Prompt, model +
   temperature, voice, transcriber, the three Function tools
   (Tools → Create Tool → Function tool), the assistant Server URL
   (Advanced tab → Webhook Server), voicemail detection + voicemail
   message, end-call phrases, 5-minute max duration, and recording /
   transcript on (Advanced → artifact settings). Publish when done.
   The dashboard route is slower and easier to drift — if she uses
   it, diff the result against this file before the test call.

Then attach the assistant to the imported Twilio number
(SETUP.md step 5) — the assistant alone cannot dial.

## Replace these before the first live call

| In the JSON | Replace with |
|---|---|
| `https://YOUR-WEBHOOK-URL.example/vapi/webhook` (assistant `server.url`) | The real public HTTPS URL of the Build 1 CRM webhook. It must resolve to a public address — Vapi refuses localhost / private addresses. This one URL receives the tool calls AND the `end-of-call-report` (status, `endedReason`, duration, cost, transcript, AI summary, recording URL). |
| `https://YOUR-WEBHOOK-URL.example/vapi/tools` (each tool's `server.url`) | The same webhook base, at whatever path the Build 1 webhook exposes for tool calls. A tool-level server URL takes priority over the assistant-level one for that tool's calls — that is deliberate, so tool traffic and end-of-call reports can be routed separately if the webhook wants them separate. If Build 1 uses one path for everything, set all four URLs to that one path. |
| Phone number | Not in this file at all — phone numbers are a separate Vapi resource. Import the agency's local Twilio number into Vapi and assign this assistant to it (SETUP.md step 5). No number, no calls. |
| `metadata.scriptVersion` = `REPLACE-WITH-SIGNED-OFF-VERSION` | The signed-off script version (e.g. `auto-renewal-review v1.0`). The version is stored on every call log — set it before the test call so the test is recorded against the version she approved. |
| Per-call facts | **Never edited into this file.** At call time, pass `assistantOverrides.variableValues` — `firstName`, `brokerName`, `agencyName`, `city`, `renewalMonth`, `policyType` — from the CRM record (see `assistant-config.md`). Only pass values the record actually supports; the scripts work without a missing value and the assistant is instructed never to guess one. Note: Vapi substitutes `{{variables}}` using LiquidJS syntax, which is exactly the `{{firstName}}` style the templates already use. |

## Choices made where the pack didn't name a product

The pack specifies behaviour, not brand names, for three settings.
These are the picks in the JSON — all are placeholders she can swap
in the dashboard without touching the script:

| Setting | In the JSON | Why / note |
|---|---|---|
| Model | `openai` / `gpt-4o`, temperature **0.4** | assistant-config.md says "a current flagship chat model" and temperature 0.3–0.5, but names no model. `gpt-4o` is the documented example model across Vapi's own docs. Swap for any current flagship she prefers; keep the temperature in range. |
| Voice | `11labs` / voiceId `sarah`, model `eleven_turbo_v2`, stability 0.5, similarityBoost 0.75, speed 1.0 | assistant-config.md says "a natural, professional North American voice; moderate pace" and names no voice. `sarah` is ElevenLabs' documented default voiceId in Vapi. Listen to it on the test call — if it doesn't sound like the agency, pick a different voiceId; that is a voice choice, not a script change. |
| Transcriber | `deepgram` / `nova-3`, language `multi`, smartFormat on | The pack requires recording + transcript but names no transcriber. Nova 3 is Vapi's documented current Deepgram model, and `multi` is its documented multilingual mode — chosen deliberately so a French-speaking caller (the template's French handling block) is actually understood well enough to trigger that block. |

## Recording, transcripts, and where they actually live

- `artifactPlan.recordingEnabled: true` and
  `artifactPlan.transcriptPlan.enabled: true` — every call is
  recorded and transcribed, as assistant-config.md requires.
  `videoRecordingEnabled` is false (these are phone calls).
- **Where recordings live: Vapi's US cloud** — not the broker's
  server. Exactly as README.md ("Where call data actually lives")
  states: Vapi processes every call, and the recording, transcript,
  and AI summary sit in Vapi's cloud until they are exported; Twilio
  carries the calls the same way. DocuSeal being self-hosted keeps
  *signed documents* at home — it does not move call data home.
- The end-of-call webhook writes the recording URL and transcript
  into the CRM record; export/download recordings into the BMS
  client file on a set schedule, and set a retention/deletion period
  in Vapi and Twilio that matches the agency's own retention policy.
  This is cross-border (US) processing of client personal
  information under PIPEDA — the broker's client privacy wording has
  to reflect it (README.md has the full wording of that duty; the
  pack does not ship a privacy policy for her).
- Every call opens with the template's recording notice
  ("This call may be recorded for quality and to keep an accurate
  record for your file"), immediately after the opener and before
  any qualifying question — that notice is inside the system prompt
  in this file, not a separate setting.

## Check before the first live call

- [ ] Webhook URLs replaced (all four) and the webhook answers a
      test POST — use each Function tool's Dashboard **Test** panel
      as well as a real test call; the Test panel does not reproduce
      the in-call `tool-calls` message shape.
- [ ] Twilio number imported, assigned to this assistant, caller-ID
      name (CNAM) registered as the agency name.
- [ ] `my-brokerage/` filled in and re-read; placeholders swapped
      pack-wide (README.md table).
- [ ] Script version set in `metadata.scriptVersion` and signed off.
- [ ] The test-call runbook (`build/test-call-runbook.md`) completed
      and passed — including the objection, claim, and opt-out
      branches — before any real contact is dialed.
- [ ] Kill switch located: pause the assistant / pull the number in
      the Vapi dashboard. Know where it is before the first batch.
- [ ] Vapi balance and per-minute cost checked against the approved
      campaign envelope (`costs.md`).

## Field notes — pack instructions that needed translation

1. **Server URL is an object now.** Older Vapi examples use a flat
   `serverUrl` string. Current docs put it at `server.url` (with
   `timeoutSeconds`, optional `credentialId`) on the assistant, and
   the same `server` object on each tool. This file uses the current
   shape.
2. **Recording is `artifactPlan`, not a top-level switch.** Older
   examples show `recordingEnabled` at the assistant root; the
   current documented home is `artifactPlan.recordingEnabled` +
   `artifactPlan.transcriptPlan.enabled`. Both are set here.
3. **Voicemail detection shape.** Current shape is
   `voicemailDetection: { provider: "vapi", beepMaxAwaitSeconds,
   backoffPlan }` — `vapi` is Vapi's recommended provider;
   `beepMaxAwaitSeconds: 30` is the documented default (the message
   waits for the beep). The template's voicemail drop is set twice,
   deliberately: as the assistant's `voicemailMessage` (what Vapi
   speaks when detection fires) and inside the system prompt (where
   the template puts it).
4. **Disposition list vs. dispositions actually used.** The
   `log_call_outcome` contract lists seven dispositions, but the
   template and assistant-config.md also use `angry-caller` and
   `human-requested`. The tool's `disposition` parameter is
   therefore a free string whose description lists all of them —
   no strict enum — so those two paths can actually be logged.
   The coordinator may want to reconcile the contract list in
   `assistant-config.md` at the next pack revision.
5. **`policyType` variable.** assistant-config.md's example
   variables include `policyType`, but the auto-renewal template
   doesn't reference it (auto is baked into the script). It's
   harmless to pass; the other templates use their own variables.

## Sources (Vapi official documentation, checked 2026-11-30)

- Assistants quickstart — https://docs.vapi.ai/assistants/quickstart
- Function tools — https://docs.vapi.ai/tools/custom-tools
- Setting server URLs — https://docs.vapi.ai/server-url/setting-server-urls
- End-of-call report — https://docs.vapi.ai/server-url/end-of-call-report
- Voicemail detection — https://docs.vapi.ai/calls/voicemail-detection
- Deepgram transcriber — https://docs.vapi.ai/providers/transcriber/deepgram
- ElevenLabs voice — https://docs.vapi.ai/providers/voice/elevenlabs
