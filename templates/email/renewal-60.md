# Email: Renewal — 60 Days Out

**Slot:** Renewal cadence, 60 days out — book the renewal review,
email variant (crm-pipeline.md, Renewal Armed records). Sent if
the 90-day touch didn't book.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{renewalDate}}, {{policyType}}

## Subject
Two months to your {{policyType}} renewal — let's get your review booked

## Body
Hi {{firstName}},

Your {{policyType}} renewal is coming up on {{renewalDate}},
about two months from now. I'd still like to get your free
review booked before it arrives — fifteen minutes with me, and
we'll make sure the policy is set up the way you want it for the
year ahead.

Reply to this email with a time that suits you, or call the
office and we'll book it on the spot.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- Never state or hint at a price, a saving, or a rate change.
- Any reply stops the cadence and hands the record to the broker.
