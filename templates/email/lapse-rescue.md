# Email: Lapse Rescue (+3 / +7 / +14 Days)

**Slot:** Lapse rescue sequence — the email variant of the
+3 / +7 / +14 day touches (crm-pipeline.md). One send per touch
point, only while the broker's rescue sequence is running.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{lapseDate}}, {{policyType}}

## Subject
Your {{policyType}} policy lapsed on {{lapseDate}}

## Body
Hi {{firstName}},

Our records show your {{policyType}} policy lapsed on
{{lapseDate}}. I wanted you to hear that from us directly,
because while a policy is lapsed it isn't in force — and I'd
rather you know where things stand than find out later.

If you'd like to talk about your options, call the office and
ask for me, or reply to this email and I'll call you myself.
No pressure either way — I just didn't want this to sit
unnoticed.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- Facts only: the lapse and the date. What the client should do
  about it is a broker conversation, not an email.
- Never state or hint at a price, a reinstatement outcome, or
  that coverage can be restored — the broker confirms what's
  possible, live.
- After the +14 send, the rescue sequence stops. Any reply hands
  the record to the broker immediately.
