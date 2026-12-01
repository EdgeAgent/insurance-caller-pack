# Email: Quote / Open-Review Follow-Up

**Slot:** Any open quote or open review — sent so a live file is
never silent for more than 48–72 hours (crm-pipeline.md). Repeats
on the same interval, broker-approved, until the client decides or
asks us to stop.
**From:** the broker, first person.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{policyType}}

## Subject
Your {{policyType}} quote from {{agencyName}} — next step

## Body
Hi {{firstName}},

Just following up on the {{policyType}} quote we put together for
you. It's still open on my desk, and I don't want it to go stale
sitting there.

If you'd like to go ahead, or you'd like me to walk through any of
it with you, reply here or call the office and ask for me — I'm
happy to go through the details with you personally. If you've
decided to stay where you are, that's fine too; just let me know
and I'll close the file.

Thanks,
{{brokerName}}
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- **No numbers in this email.** The quote itself is never restated
  by email — the broker goes through figures live, with the client.
  This email asks for the conversation; it is not the quote.
- Never promise the quote can be held past any date the broker
  hasn't confirmed — if a real expiry exists, the broker adds it
  herself before the send.
- Any reply stops the follow-up sequence and hands the record to
  the broker.
