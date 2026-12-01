# DocuSeal — Install and Configuration Guide

This is the DocuSeal build for the Insurance Caller Pack (SETUP.md
step 4). It covers installation and configuration only. No accounts
are created by following it, and nothing here changes a live service
until the broker and the installer run the steps themselves.

Every step is marked **[BROKER]** or **[INSTALLER]**. The broker is
the licensed broker who owns the server and the data. The installer
is whoever sets the system up for her.

Two things to read before starting, because they change the plan:

1. **The signing reminders in this pack do NOT come from
   DocuSeal.** The pack's decision (2026-11-30, Kevin-approved;
   README, SETUP, crm-pipeline) is that the webhook server
   schedules the reminders when an envelope goes out and sends
   them as Twilio SMS texts on Day 2 / 4 / 6, until the envelope
   is signed. The reason: DocuSeal's own automated reminders are
   a **Pro-only** feature on the self-hosted edition — the
   official pricing page lists **Automated reminders: No** for
   the free self-hosted (open source) edition and **Yes** only on
   **Pro**, at $240 / user / year. The free install below sends
   and signs everything the pack needs; the reminders ride the
   webhook instead, so no Pro licence is required. A broker who
   prefers DocuSeal's native reminders can buy Pro as an optional
   alternative — see section 4.
2. **The Day 2 / 4 / 6 spacing is exact on the pack's plan**
   because the webhook sets it. It is only the Pro alternative
   whose spacing is unconfirmed: DocuSeal's official Quick Start
   says only that reminder emails are sent "at the cadence that
   is set in your DocuSeal account" and that "you can set up to
   3 email reminders." No official page checked for this guide
   states the selectable intervals. See section 4.

Everything else in this guide is taken from DocuSeal's official
documentation and its official GitHub repository, cited in
section 8. Where the official documentation does not state
something this pack needs, this guide says so instead of guessing.

---

## 1. Self-host install (Docker)

DocuSeal's official install page gives two Docker routes: a single
`docker run` container (SQLite database by default), and Docker
Compose (PostgreSQL + Caddy for HTTPS under your own domain). For
a server that will hold real client documents, use the Compose
route — it is the one that puts the instance on the broker's own
domain over HTTPS. The single-container route is fine for a first
look on a local machine.

### 1a. If Docker is not installed — [INSTALLER]

The official install page gives this command to install Docker on
Linux:

```sh
curl -sSL https://get.docker.com | sh
```

### 1b. Quick local run (single container, SQLite) — [INSTALLER]

Exactly as documented on the official install page and in the
official GitHub README:

```sh
sudo docker run --name docuseal -p 3000:3000 -v.:/data docuseal/docuseal
```

- The app serves on port **3000**.
- The `-v.:/data` mount is the data volume: the official install
  page states the container uses an **SQLite** database by default
  to store data and configurations.
- The official install page also states PostgreSQL or MySQL can be
  used instead by specifying the **`DATABASE_URL`** environment
  variable. It does not give the format of that variable on the
  install page; the Compose file in section 1c shows the shape the
  project itself uses.

### 1c. Production run (Docker Compose, own domain + HTTPS) — [INSTALLER]

Prerequisite — **[BROKER]**: the domain name is the broker's to
choose and own (for example a `sign.` subdomain of the agency
domain). **[INSTALLER]**: point that domain's DNS at the server
before starting — the official instructions state the DNS must
point to the server so SSL certificates are issued automatically.

Download the official Compose file, exactly as documented:

```sh
curl https://raw.githubusercontent.com/docusealco/docuseal/master/docker-compose.yml > docker-compose.yml
```

Run the app under the custom domain, exactly as documented:

```sh
sudo HOST=your-domain-name.com docker compose up
```

What that Compose file contains (read from the official repository
file itself, so the installer knows what is about to run):

- Three services: `app` (image `docuseal/docuseal:latest`, port
  `3000:3000`, volume `./docuseal:/data/docuseal`), `postgres`
  (image `postgres:18`, volume `./pg_data:/var/lib/postgresql/18/docker`),
  and `caddy` (image `caddy:latest`, ports `80:80`, `443:443`,
  `443:443/udp`), with Caddy reverse-proxying the domain to
  `app:3000`.
- The `app` service is given `FORCE_SSL=${HOST}` and a
  `DATABASE_URL` pointing at the bundled `postgres` service.
- The file ships with the database user, password, and database
  name all set to `postgres` / `postgres` / `docuseal` in plain
  text in the file. **[INSTALLER]**: that is the project's sample
  value sitting in a downloaded file — change the password in the
  file before this server holds real client documents, and keep
  the changed file off any public repository. (The official docs
  do not themselves call this step out; it is flagged here because
  the default is visible in the file.)

When it is up, the instance answers at `https://<the domain>` —
that address is the instance's base URL for everything in
section 5.

---

## 2. First-run configuration

### 2a. Admin account — [BROKER]

Open the instance in a browser and create the first account on it.
That account is the administrator and the owner of every template
and document on the server, so:

- It is created by the broker, in her name, with her email address.
- The password goes in her password manager / secure vault — never
  in this pack's files, never in chat (pack rule, SETUP step 4).

Honest note: DocuSeal's official install page and Quick Start do
not walk through the first-run account-creation screens step by
step — the Quick Start simply begins "Once you have logged in to
DocuSeal." The account creation itself happens in the product on
first visit; this guide does not invent clicks the official docs
don't describe. If the first screen does not offer account
creation, stop and check the container is fully up before changing
any settings.

### 2b. Email sending (SMTP) — [INSTALLER] sets it up, [BROKER] provides the mailbox

Signing invitations leave this server by email, so the instance
needs a mail account to send from (the pack's signing reminders
are not DocuSeal emails — the webhook sends them as Twilio texts;
see section 4):

- The official GitHub README lists "Automated emails via SMTP" as
  a core feature, and the official pricing page describes the
  self-hosted open-source edition as "**Own SMTP for emails**" —
  the broker's own mail server/account is the sending route; there
  is no DocuSeal sending service in a self-hosted install.
- **[BROKER]**: provide the agency mailbox the invitations should
  come from (address + its credentials, handed over through the
  secure vault, not chat).
- **[INSTALLER]**: enter those SMTP details in the instance's
  settings and send a test signing invitation to the broker's own
  address before any template goes live.

The official pages checked for this guide do not publish the exact
SMTP settings screen or SMTP environment-variable names for the
self-hosted edition, so this guide does not list any. Configure it
in the running instance's own settings screens; if the instance
offers both in-app settings and environment variables, use one
route, not both.

### 2c. Signing templates — [BROKER] approves the documents, [INSTALLER] builds them

The pack's flow assumes one DocuSeal **template** per document type
the broker sends for signing. The `send_signing_link` contract
(assistant-config.md) carries a `documentType` — for example
`"broker-of-record letter"`. DocuSeal's API does not take a
document type name; it takes a numeric **`template_id`**. So one
template is built per document type, and the webhook keeps the
mapping:

| Pack `documentType` | DocuSeal template | `template_id` |
|---|---|---|
| broker-of-record letter | *(name the template when built)* | *(record the ID)* |
| *(each further document type the broker approves)* | | |

**[INSTALLER]** builds each template the way the official Quick
Start describes:

1. Log in to DocuSeal and click **Upload** to upload the PDF (or
   DOCX) document.
2. Drag and drop the fields from the panel on the right — text,
   date, signature, and the other field types the document needs.
   Multiple documents can belong to one template via **Add
   Document**.
3. Name the template, note its `template_id`, and record the
   mapping in the table above (kept with the webhook's
   configuration, not in this pack).

**[BROKER]** approves the document itself before it becomes a
template. The pack never sends a document the broker has not
approved for that client (crm-pipeline stage 4: "Broker approved
documents; `send_signing_link` fired").

Field names matter — they are the pre-fill contract. Name the
template's fields for the values the webhook will fill from the
CRM record, and keep the names stable once live. The fields the
pack's flow expects a template to accept from the CRM record are:

- Signer full name
- Signer email address — see the note below
- Signer phone number (E.164, e.g. `+1…` — the API documents the
  submitter phone in E.164 format)
- The document's own client/policy fields the broker wants
  pre-filled (for example policy type, renewal date) — only fields
  that exist on the CRM record; the pack's rule is that a value the
  record doesn't support is left out, never guessed.

A note on email: the `send_signing_link` contract carries `name`,
`phone`, `documentType`, and `crmRecordId` — no email address. But
DocuSeal's documented submission flow is built around the
submitter's **email** (the API examples all send the invitation to
an email address). The webhook therefore has to take the signer's
email from the CRM record itself, using `crmRecordId` — the
record must carry one for the invitation email to land. The
signing reminders do not depend on it: they are webhook-scheduled
Twilio texts to the phone number on the record (section 4).
**[BROKER]** decision, recorded before go-live: every record that
enters stage 4 carries a signer email address.

### 2d. How pre-filling works (what the webhook relies on)

From the official API reference for `POST /submissions` and the
official pre-fill guide:

- Each submitter in the request can carry a `values` object —
  pre-filled values keyed by field name — and/or a `fields` list
  of `{ name, default_value, readonly }` entries. `readonly: true`
  makes a pre-filled value uneditable by the signer. Use `fields`
  for the values that must arrive exactly as the CRM holds them
  (names, dates, policy details); use the signer's own fields
  (signature, initials, signing date) with no pre-fill.
- Each submitter can carry an **`external_id`** — documented as
  "your application-specific unique string key to identify this
  submitter within your app." The webhook sets this to the pack's
  `crmRecordId`, which is how a completed envelope finds its way
  back to the right CRM record.
- The response to a successful `POST /submissions` returns one
  entry per submitter, including its `id`, `submission_id`,
  `external_id`, `status`, and **`embed_src`** — the signing link
  for that submitter (shape: `https://<instance>/s/<slug>`). That
  `embed_src` is the link the pack's flow hands to Twilio for SMS
  delivery. The assistant never reads the link aloud and it goes
  only to the number on the CRM record (assistant-config.md).

---

## 3. (Reserved — pipeline stage)

Stage names and what moves a record are in `crm-pipeline.md` and
are not repeated here. The DocuSeal side of stage 4 → stage 5 is:
envelope sent (stage 4, **Docs Sent via DocuSeal**) → the webhook's
reminder texts run (section 4) → `submission.completed` webhook
arrives → pending reminders are cancelled and the record moves
to stage 5, **Signed**, with the signed PDF filed back to the
record (section 5c).

---

## 4. Reminder settings — the pack's Day 2 / 4 / 6 decision

The pack's decision, stated the same way in README.md, SETUP.md,
assistant-config.md, and crm-pipeline.md (2026-11-30,
Kevin-approved): **DocuSeal sends the envelope. The webhook
server schedules the signing reminders when the envelope goes out
and sends them via Twilio SMS on Day 2 / 4 / 6, until the
document is signed or the sequence ends.** Nothing in this
section asks DocuSeal to remind anybody.

Why the reminders live in the webhook, plainly:

1. **DocuSeal's automated reminders are a Pro feature on a
   self-hosted install.** The official pricing page's on-premises
   table lists "Automated reminders: **No**" for Open Source and
   "**Yes**" for Pro. On-premises Pro is listed at
   **$240 / user / year** ($20 / user / month billed annually).
   The free install in section 1 will not send automated
   reminders at all — which is exactly why the pack doesn't ask
   it to. Self-hosted DocuSeal stays **$0**, as `costs.md` says.
2. **The webhook schedule is exact.** Day 2 / 4 / 6 is set by the
   webhook's own scheduler (`build/webhook/`), not by a vendor
   setting — the spacing is whatever the pack says it is.

So the configuration is:

- **[INSTALLER]**: nothing to configure in DocuSeal for
  reminders. The webhook schedules the three reminder texts the
  moment `send_signing_link` fires an envelope, and its scheduler
  (a periodic `POST /send_due_reminders` tick in production)
  sends each one via Twilio when its day arrives. Signing the
  envelope cancels the rest (the `submission.completed` webhook,
  section 5c), and an opt-out cancels them too.
- **[INSTALLER]**: verify with a test envelope before go-live:
  send it to the broker's own number, leave it unsigned, and
  confirm the Day 2 text actually arrives. A reminder schedule
  that has never been seen firing is not configured, it is
  assumed.
- The API's `expire_at` on a submission (documented in the API
  reference) is how an end date is put on an envelope if the
  broker wants one; it is separate from the reminder schedule.

**The Pro alternative.** A broker who prefers DocuSeal's native
email reminders can buy the Pro licence for the self-hosted
instance instead (her purchase, her account — the installer does
not buy it) and turn the webhook reminders off. Two honest
caveats from the official documentation: the Quick Start says
only that "you can set up to 3 email reminders" sent "at the
cadence that is set in your DocuSeal account" — no official page
checked for this guide states that Day 2 / 4 / 6 specifically can
be entered, so whoever sets it up must write down what was
actually set and not report Day 2 / 4 / 6 unless the settings
literally say so. The pack's default plan does not depend on
any of that.

---

## 5. API and webhook connection points

Configuration instructions only — this section tells the
installer what to create and hand to the pack's webhook server
(Build 1). It does not change the webhook's code.

### 5a. API token — [BROKER] owns it, [INSTALLER] creates it with her

- DocuSeal's API authenticates with a single header:
  **`X-Auth-Token: <API key>`** (official API reference).
- For DocuSeal Cloud, the official docs point to the API console
  at `https://console.docuseal.com/api` to obtain the key. This
  pack is self-hosted: **[INSTALLER]** create the API token inside
  the broker's own instance (its API/settings area) while signed
  in as the admin from section 2a. The official pages checked do
  not give the exact click path inside a self-hosted instance, so
  no path is invented here — find the API token screen in the
  running instance's settings.
- **[BROKER]**: the token goes into the secure vault / the webhook
  server's environment variables only. Never into this pack's
  files, never into chat. If it is ever exposed, roll it (create a
  new one, replace it, delete the old one).

### 5b. Base URL — [INSTALLER]

- Cloud base URLs are `https://api.docuseal.com` (global) and
  `https://api.docuseal.eu` (EU). **Neither is used here.**
- The official API reference states: "On-premises installations
  use their own host." DocuSeal's official n8n documentation gives
  the shape for a self-hosted instance: the API URL of the
  instance, e.g. `https://docuseal.example.com/api`.
- So the webhook server is configured with:
  - **Base URL:** `https://<the broker's DocuSeal domain>/api`
    (the domain from section 1c)
  - **Token:** the `X-Auth-Token` value from section 5a, from the
    vault/environment
- The endpoint the webhook calls to create an envelope is
  **`POST /submissions`** with the `template_id` from the mapping
  in section 2c, `send_email` left enabled for the initial
  invitation unless the broker directs otherwise, and the
  submitter built from the CRM record: `name`, `email`, `phone`
  (E.164), `external_id` = `crmRecordId`, and the pre-fill
  `fields`/`values` from section 2d. The response's `embed_src`
  is the signing link Twilio delivers by SMS.

### 5c. Completion webhooks — [INSTALLER] registers, [BROKER] approves the address

DocuSeal can POST event notifications to a URL the instance
controls. The pack's webhook server is that URL's owner; DocuSeal
just has to be pointed at it.

- **[INSTALLER]**: in the instance's webhook settings, add the
  webhook server's DocuSeal endpoint URL (the exact URL comes from
  the Build 1 webhook's configuration — it is not invented here),
  and enable the events below. The official API reference does not
  publish the self-hosted webhook settings click path in the pages
  checked; register the URL in the instance's own webhook settings
  screen.
- Events the pack needs, from the official API reference:
  - **`submission.completed`** — "triggered when the submission is
    completed by all signing parties." This is the event that
    moves the CRM record to stage 5, **Signed**. Its payload
    carries the submission, its submitters (with the
    `external_id` set in section 2d), and the template — enough to
    file the signed document back to the right record. The signed
    documents themselves are retrieved via
    `GET /submissions/{id}/documents` (official API reference:
    "If the submission has been completed, the final signed
    documents are returned").
  - **`submission.created`** — confirms the envelope exists;
    useful for logging the envelope ID against the record
    (crm-pipeline call-log fields include the DocuSeal envelope
    ID).
  - **`submission.expired`** and **`submission.archived`** — the
    other documented submission events; enable them so an expired
    envelope does not sit in stage 4 forever.
  - **`form.completed`** / **`form.declined`** (form webhook,
    official API reference) — per-signer events: one signer has
    signed, or a signer has declined. Worth enabling on multi-
    signer documents; on the pack's usual single-signer envelope,
    `form.completed` and `submission.completed` arrive close
    together and the CRM should act on `submission.completed`.
- Delivery behaviour, from the official form-webhook page: failed
  webhook requests (4xx, 5xx) are automatically retried multiple
  times within 48 hours (every 2^attempt minutes) for production
  accounts. The webhook server should therefore expect duplicate
  deliveries of the same event and handle them idempotently —
  that requirement belongs to Build 1; the configuration point
  here is only that retries are DocuSeal's documented behaviour,
  not an error to "fix" in DocuSeal.
- Edition note: the official pricing page lists **Webhooks: Yes**
  for the self-hosted **open-source** edition (unlike Cloud Basic,
  where webhooks are Pro-only), and the on-premises eSignature API
  as "Free Basic" for open source, with Pro API completions at
  $0.20 / document. So the API + webhook wiring in this section
  works on the free self-hosted edition — and reminders do not
  force a Pro decision either, because the pack's webhook sends
  them (section 4). Pro is optional.

---

## 6. Who does what — summary

| Step | Broker | Installer |
|---|---|---|
| Domain for the instance | Chooses and owns it | Points DNS at the server |
| Docker install + Compose run | — | Runs section 1 |
| Database password in Compose file | — | Changes the shipped default |
| Admin account | Creates it; keeps the password in her vault | — |
| SMTP mailbox | Provides the agency mailbox via the vault | Enters SMTP settings; sends the test invitation |
| Document templates | Approves each document | Builds templates; records `template_id` mapping |
| Signer email on CRM records | Decides the stage-4 rule (section 2c) | — |
| Pro licence (optional — native reminders) | May buy it if she prefers DocuSeal-native reminders; the pack does not require it | — |
| Reminder texts | — | Nothing to set in DocuSeal: the webhook schedules Day 2 / 4 / 6 automatically; installer verifies with a test envelope that the Day 2 text fires |
| API token | Owns it; stores it in the vault | Creates it in the instance; configures the webhook server from the vault |
| Webhook registration | Approves the endpoint address | Registers the URL + events in the instance |

---

## 7. Data stays here

The local promise, stated the way README.md states it:

Signed documents stay home. DocuSeal is self-hosted on the
broker's own server, so envelopes, signed PDFs, and the audit log
are created and stored there — in the data volume from section 1
(`./docuseal` for the app files, `./pg_data` for the database, on
the Compose route) — not in DocuSeal's cloud. DocuSeal's own
on-premises page puts it the same way: customers "maintain full
control over their data," and files can be stored locally on disk.

That promise has the same boundary it has everywhere else in this
pack: it covers the signed documents. Call recordings and
transcripts are processed and stored by Vapi and Twilio — see
"Where call data actually lives" in README.md. And inside
DocuSeal itself, two flows leave the server by design: the signing
invitation **emails**, which go out through the
broker's own SMTP account to the signer's inbox, and the signing
**link**, which the webhook hands to Twilio for SMS delivery —
the webhook's reminder texts travel that same Twilio route. The
document lives at home; the invitations travel. Backups of the
server — including both data volumes above — are the broker's
own, on her own schedule; a signed document that exists only on
one disk is one disk failure from not existing.

---

## 8. Sources (official DocuSeal documentation)

Checked 2026-11-30 (America/Toronto) against the live official
pages:

- Install — https://www.docuseal.com/install.md
  (Docker run command, SQLite default, `DATABASE_URL`, Compose
  download + `HOST=` run command, Docker install command)
- GitHub README — https://raw.githubusercontent.com/docusealco/docuseal/master/README.md
  (same Docker commands; SMTP automated emails; API and webhooks)
- Official Compose file — https://raw.githubusercontent.com/docusealco/docuseal/master/docker-compose.yml
  (services, ports, volumes, `FORCE_SSL`, `DATABASE_URL` shape,
  shipped database values)
- Quick Start — https://www.docuseal.com/resources/quick-start
  (template upload and field placement, Send options,
  Settings → Personalization, up-to-3 email reminders at the
  account-set cadence, completion notification)
- API Reference — https://www.docuseal.com/docs/api.md
  (servers incl. "on-premises installations use their own host,"
  `X-Auth-Token` authentication, webhook event families)
- Create a Submission — https://www.docuseal.com/docs/api/create-a-submission.md
  (`POST /submissions` body: `template_id`, submitter `email` /
  `phone` (E.164), `values`, `fields`, `external_id`, `expire_at`;
  response incl. `embed_src`)
- Pre-fill guide — https://www.docuseal.com/guides/pre-fill-pdf-document-form-fields-with-api.md
  (`fields[]` with `name` / `default_value` / `readonly`)
- Submission Webhook — https://www.docuseal.com/docs/api/submission-webhook.md
  (`submission.created` / `.completed` / `.expired` / `.archived`
  and payload shape)
- Form Webhook — https://www.docuseal.com/docs/api/form-webhook.md
  (`form.viewed` / `.started` / `.completed` / `.declined`;
  48-hour retry behaviour)
- Pricing — https://www.docuseal.com/pricing.md
  (on-premises Open Source vs Pro: automated reminders No/Yes,
  webhooks Yes on both, $240 / user / year Pro, $0.20 per API
  completion on Pro, "Own SMTP for emails")
- On-premises — https://www.docuseal.com/on-premises.md
  (self-hosted data control, local file storage, Pro features
  incl. automated reminders)
- Automate with n8n — https://www.docuseal.com/resources/automate-with-n8n
  (self-hosted API URL shape, e.g. `https://docuseal.example.com/api`)

### Not confirmed by the official documentation

- That DocuSeal's native reminders (the Pro alternative) can be
  set to exactly Day 2 / 4 / 6 — the pack's own schedule is the
  webhook's and is exact by construction (section 4).
- That automated reminders exist at all on the free self-hosted
  edition — the official pricing says they do not, which is why
  the pack's reminders run through the webhook (section 4).
- The first-run admin account-creation screens, step by step
  (section 2a).
- The exact in-instance click paths for SMTP settings, API token
  creation, and webhook registration on a self-hosted install
  (sections 2b, 5a, 5c).
- Any SMTP environment-variable names for the self-hosted edition.
