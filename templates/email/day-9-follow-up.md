# Email: Day 9 Follow-Up (New-Lead Cadence)

**Slot:** New-lead cadence, Day 9 — email (crm-pipeline.md). Sent if
the record is still unbooked after the Day 4 text and Day 6 call.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{renewalMonth}}, {{policyType}}

## Subject
Your {{policyType}} renewal in {{renewalMonth}} — still happy to review it with you

## Body
Hi {{firstName}},

I've reached out a couple of times about your {{policyType}}
renewal coming up in {{renewalMonth}}, and I don't want to keep
chasing you — so just a short note.

The free review is still on the table: fifteen minutes with me,
we look at your current policy together, and you decide what to
do with it. If you're happy with what you have, the review just
confirms that.

Reply here and we'll book a time that suits you, or call the
office any time.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- One send. No follow-up email after this one except the Day 14
  close-the-loop touch.
- Never state or hint at a price, a saving, or a rate change.
- Any reply stops the cadence and hands the record to the broker.
