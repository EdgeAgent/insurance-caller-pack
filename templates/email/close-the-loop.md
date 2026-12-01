# Email: Close the Loop (New-Lead Cadence, Day 14)

**Slot:** New-lead cadence, Day 14 — the email variant of the
close-the-loop touch (crm-pipeline.md). The last automated email in
the 14-day cadence.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{policyType}}

## Subject
I'll close your file, {{firstName}} — unless you'd like that review

## Body
Hi {{firstName}},

I've tried a few times about a free review of your {{policyType}}
policy and haven't heard back, so I'll close your file on my end
and stop reaching out about it.

If you'd still like the review — or if anything changes down the
road — call the office or reply to this email and we'll pick it
right back up. The door stays open.

Thanks for your time,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- After this send, the record leaves the 14-day cadence. It moves
  to monthly nurture only if the broker has approved that list —
  otherwise, no further outreach.
- Never state or hint at a price, a saving, or a rate change.
- Any reply stops everything and hands the record to the broker.
