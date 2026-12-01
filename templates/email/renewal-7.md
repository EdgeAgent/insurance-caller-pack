# Email: Renewal — 7 Days Out (The Broker's Own Final Note)

**Slot:** Renewal cadence, 7 days out — final touch
(crm-pipeline.md, Renewal Armed records). By pack rule, a renewal
this close has already left the automated cadence and been
flagged urgent to the broker the same business day. This email is
the broker's own note that goes with her personal call — she
reviews it before it sends, every time.
**From:** the broker, first person. This one is personal.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{renewalDate}}, {{policyType}}

## Subject
Your {{policyType}} renewal is on {{renewalDate}} — please call me directly

## Body
Hi {{firstName}},

Your {{policyType}} policy renews on {{renewalDate}}, a week
from now, and we haven't had the chance to review it together.

I'd rather we talk before that date than after it. Please call
me directly at the office, or reply to this email and I'll call
you myself — no assistant, no booking link, just me.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- Never sent as part of an automated batch. The record is in the
  broker's hands at this point; this email supports her call.
- Never state or hint at a price, a saving, or a rate change.
- Any reply goes straight to the broker — nothing automated
  follows it.
