# Email Templates — The Email Worker's Scripts

These are the emails Broker Buddy's email worker sends. They carry
the same rules as the call scripts in `templates/`: the email never
quotes a price, never binds coverage, never gives coverage advice,
and never invents rates, savings, testimonials, results, or carrier
names. Numbers and advice belong to the broker, live. Every email
exists to book a review call with the broker, confirm one, or close
a file politely.

## Shared rules — every email, no exceptions

1. **Consent first.** An email is a CASL message. Send only to
   records with a consent basis on file (existing-client
   relationship or express consent), recorded in the record's
   provenance (crm-pipeline.md). No consent basis, no email.
2. **The footer never changes.** Every email ends with the CASL
   footer below: who sent it, a real mailing address, a phone
   number, why the person is receiving it, and a working
   unsubscribe. The contact information in the footer has to stay
   valid for at least 60 days after the send.
3. **Unsubscribe is absolute and instant.** One unsubscribe — link
   or a reply saying so — stops that record's emails immediately
   and flags it in the CRM. If the person asks to be removed from
   everything, it syncs to the never-contact list and stops calls
   and texts too.
4. **Any reply stops the cadence.** A reply hands the record to the
   broker. The email worker never argues, never re-pitches.
5. **Written from the broker.** These are the broker's emails,
   written in the first person where the cadence says "from the
   broker." The system sends them; the words are hers, approved by
   her before any campaign runs — same sign-off rule as the call
   scripts.

## The CASL footer (appended to every email, unchanged)

```
—
[BROKER NAME], [AGENCY NAME]
[AGENCY ADDRESS], [CITY] · [PHONE]
You are receiving this because you are a client of [AGENCY NAME] —
or because you asked us for a quote. Use the line that matches the
record's consent basis, and keep the basis on file.
Don't want emails like this? Unsubscribe here: [UNSUBSCRIBE LINK]
— or reply to this email with the word "unsubscribe" and we will
remove you right away.
```

`[AGENCY ADDRESS]` is a pack placeholder like the other four: the
agency's real mailing address. CASL requires it on every commercial
email — fill it in during setup, before the first send.

## The set

| File | Cadence slot (crm-pipeline.md) |
|---|---|
| `day-2-follow-up.md` | New-lead cadence, Day 2 — email from the broker |
| `day-9-follow-up.md` | New-lead cadence, Day 9 — email |
| `close-the-loop.md` | New-lead cadence, Day 14 — email variant of the close-the-loop touch |
| `quote-follow-up.md` | Open quote / review follow-up — never silent more than 48–72 hours |
| `renewal-90.md` | Renewal cadence, 90 days out — review invitation |
| `renewal-60.md` | Renewal cadence, 60 days out — book the review |
| `renewal-30.md` | Renewal cadence, 30 days out — email alongside the call + SMS |
| `renewal-7.md` | Renewal cadence, 7 days out — the broker's own final note |
| `lapse-rescue.md` | Lapse rescue, +3 / +7 / +14 days — email variant |
| `booking-confirmation.md` | Sent when `book_appointment` succeeds — email companion to the confirmation SMS |

Per-send facts (first name, renewal month, appointment time) are
passed as `{{variables}}`, exactly like the call templates — never
edited into the copy.
