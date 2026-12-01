# USB Edition — The Hand-It-to-a-Broker Version

The same Insurance Caller Pack, structured to be handed to a broker on
a USB stick: plug in, copy the folder, follow START-HERE.md, run the
setup, make the test call, go.

## What's on the stick

The stick carries the complete, self-contained pack — nothing else is
needed to understand it, set it up, or run it:

```
START-HERE.md          ← the first file to open
README.md              ← what it is, who it's for, the hard gates
SETUP.md               ← step-by-step install + master AI prompt
assistant-config.md    ← Vapi settings, tools, broker controls
crm-pipeline.md        ← stages, cadence, BMS fit
broker-buddy.md        ← her private chat assistant (headline feature)
dashboard.md           ← dashboard spec: calls, tracking, CRM board
costs.md               ← running costs + worked campaign budget
my-brokerage/          ← the brokerage's own facts (grounding source)
templates/             ← the six call scripts
templates/email/       ← the email set (cadence, renewals, lapse rescue)
docs/flows.md          ← flow maps
GAP-REVIEW.md          ← compliance / deliverability / broker review
USB-EDITION.md         ← this file
```

**Broker Buddy travels with the stick — and it runs the show.** The
buddy is the conductor of the pack: the broker gives plain-language
instructions, the buddy plans the campaign, shows it once for her go,
then delegates the email, SMS, phone, signing, and CRM workers and
reports back per channel. Standing campaigns run on their own once
approved. The spec ships in the pack, so the conductor is part of
every installation, USB or otherwise. It runs on her machine against
her CRM; like everything else here, it holds no client data on the
stick itself.

Because the pack is placeholder-branded, the same stick image serves
every installation: copy it, swap the five placeholders, and it's that
brokerage's system. The stick is also the broker's offline backup of
the scripts and setup — if a machine dies, the pack is re-installable
from the stick in an afternoon.

## Where the data lives — the local promise

- **DocuSeal runs on her own machine/server.** Envelopes, signed PDFs,
  and client documents are created and stored in her office, under her
  control. Signed documents do not sit in a vendor's document cloud.
- **Call recordings and transcripts do not live in her office — not
  until she pulls them there.** Vapi processes every call and stores
  the recording, transcript, and summary in its cloud; Twilio holds
  call and message logs the same way. Both are US-based processors.
  The setup (README.md, "Where call data actually lives") covers
  exporting recordings into the client file, setting retention in
  each platform, and the PIPEDA duty to reflect this cross-border
  processing in her own client privacy wording.
- **CRM data lives in her system of record** (her CRM/BMS on her
  accounts), written by the pack's webhooks — not on the stick.
- **The stick itself stores no client data and no credentials.** It is
  a product and setup carrier. If the stick is lost, nothing about her
  clients is lost with it, and nothing on it can be used to call as
  her agency.

## Keys — entered locally, never on the stick

Vapi, Twilio, and DocuSeal credentials are entered once, on her
machine, through a secure vault or environment variables (SETUP.md,
step 4). They are never written into any file in this pack, never onto
the stick in plain text, and never shared in chat or email. A stick
handed to the next broker contains zero secrets from the last one.

## The honest limit — read this before anyone oversells it

**The calls and texts do not run off the stick, and they do not run
offline.** A phone call has to travel a phone network: Vapi runs the
AI conversation over the internet, and Twilio carries the call and the
SMS. What the stick + local setup change is where the *data and
documents* live — her machine, her office — not how telephony works.
Any version of this product that claims the calling itself is "local"
or "offline" is not telling the truth, and this pack won't say it.

What is genuinely local: the scripts, the setup, the signing layer,
the signed documents, and the client records. What is necessarily
online: the calls and texts themselves, through Vapi and Twilio,
under her accounts, from her local number.

## Handover checklist (for whoever hands her the stick)

- [ ] Stick contains the folder exactly as structured above
- [ ] No client data, no keys, no test recordings on the stick
- [ ] START-HERE.md opens first and reads clean
- [ ] Placeholders are still placeholders (unbranded master copy)
- [ ] GAP-REVIEW.md Section F decisions list printed or flagged —
      she'll want the CRM, number, and E&O items early
