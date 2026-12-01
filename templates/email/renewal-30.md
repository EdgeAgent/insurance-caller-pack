# Email: Renewal — 30 Days Out

**Slot:** Renewal cadence, 30 days out — email sent alongside the
call + SMS touch (crm-pipeline.md, Renewal Armed records). Sent
if the review still isn't booked.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{renewalDate}}, {{policyType}}

## Subject
One month to your {{policyType}} renewal on {{renewalDate}}

## Body
Hi {{firstName}},

Your {{policyType}} policy renews on {{renewalDate}} — about a
month from now. We haven't had a chance to do your free review
yet, and I'd rather we look at the policy before the renewal
than after it.

It's fifteen minutes with me, no obligation either way. Reply
here and we'll book it this week, or call the office and ask
for me directly.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- Never state or hint at a price, a saving, or a rate change.
- Any reply stops the cadence and hands the record to the broker.
