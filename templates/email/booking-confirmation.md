# Email: Booking Confirmation

**Slot:** Sent when `book_appointment` succeeds — the email
companion to the confirmation SMS in the call templates
(crm-pipeline.md, Stage 3: Review Booked).
**From:** the agency.
**Variables:** {{firstName}}, {{brokerName}}, {{agencyName}}, {{city}}, {{appointmentDate}}, {{appointmentTime}}, {{reviewType}}

## Subject
Your {{reviewType}} with {{brokerName}} — {{appointmentDate}} at {{appointmentTime}}

## Body
Hi {{firstName}},

You're booked: your {{reviewType}} with {{brokerName}} is on
{{appointmentDate}} at {{appointmentTime}}. It takes about
fifteen minutes, and there's no cost and no obligation.

It helps to have your current policy documents handy for the
call — declarations page if you have it. If you don't, don't
worry; {{brokerName}} can work from what's on your file.

Need to move it? Just reply to this email or call the office
and we'll find another time.

Thanks,
{{agencyName}}, {{city}}

## Footer
The CASL footer from `templates/email/README.md`, unchanged.

## Rules for this email
- The date and time in this email come from the booking record —
  the same ones read back to the client on the call. Never typed
  by hand, never rounded.
- This is a service email about an appointment the client booked;
  it still carries the footer, because every email in this pack
  does.
