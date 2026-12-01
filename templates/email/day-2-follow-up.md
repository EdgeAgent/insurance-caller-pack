# Email: Day 2 Follow-Up (New-Lead Cadence)

**Slot:** New-lead cadence, Day 2 — the "email from the broker" touch
(crm-pipeline.md). Sent the day after the Day 1 call attempts if the
record hasn't replied or booked.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{renewalMonth}}, {{policyType}}

## Subject
Tried to reach you yesterday, {{firstName}}

## Body
Hi {{firstName}},

I had my assistant try you yesterday about your {{policyType}}
policy, which comes up for renewal in {{renewalMonth}}. Sorry we
missed each other.

Before it renews, I'd like to offer you a free review of the policy
with me — about fifteen minutes, we go through what you have and
whether it's still set up the way you want it. No obligation either
way.

Just reply to this email and we'll find a time, or call the office
and ask for me directly.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- Sent only if the Day 1 touches got no reply and no booking.
- Never state or hint at a price, a saving, or a rate change.
- Any reply stops the cadence and hands the record to the broker.
