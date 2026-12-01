# examples/ — test-call evidence lives here

This folder holds the evidence from **test calls only** — the
broker's own test calls to her own number, run with
`build/test-call-runbook.md` before any script version goes live.

## What belongs here

- The recording (audio file) of the happy-path test call for each
  signed-off script version.
- Transcripts of the test calls — happy path plus the deliberate
  branch calls (objection, claim mention, opt-out, urgency,
  voicemail).
- A short QC note per version: date, script version, which branches
  were run, pass/fail against the runbook's Step 5 checklist, and
  the broker's sign-off.

Name files so the version is obvious, e.g.
`2026-12-01_auto-renewal-review-v1.0_call1-recording.mp3`,
`2026-12-01_auto-renewal-review-v1.0_call1-transcript.txt`,
`2026-12-01_auto-renewal-review-v1.0_qc-note.md`.

## What does NOT belong here

- **Real client calls.** Recordings and transcripts of calls with
  actual clients are client personal information. They live in the
  client's file in the BMS/CRM under the agency's retention policy
  (exported from Vapi on schedule — see "Where call data actually
  lives" in the pack README) — never copied into this pack folder.
- Credentials, API keys, or lead lists. Never, in any folder of
  this pack.

Until the first test call is run (which needs the broker's live
Vapi account and phone number — her step), this folder contains
only this README. That is expected, not a gap.
