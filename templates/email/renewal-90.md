# Email: Renewal — 90 Days Out

**Slot:** Renewal cadence, 90 days out — the review invitation,
email variant (crm-pipeline.md, Renewal Armed records).
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{renewalDate}}, {{policyType}}

## Subject
Your {{policyType}} policy renews on {{renewalDate}} — a free review before it does

## Body
Hi {{firstName}},

Your {{policyType}} policy comes up for renewal on
{{renewalDate}}. That's still a few months out, which is the
right time to look at it — no rush, and plenty of time to change
anything that needs changing.

I'd like to offer you a free review with me before it renews:
about fifteen minutes, we go through your current coverage and
your options together. If everything's set up the way you want
it, the review just confirms that.

Reply here and we'll find a time, or call the office any time.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- Never state or hint at a price, a saving, or a rate change.
- Any reply stops the cadence and hands the record to the broker.
