#!/usr/bin/env python3
"""
Insurance Caller Pack - CRM webhook reference server.

Implements the three tool contracts from ../../assistant-config.md:
  POST /book_appointment
  POST /send_signing_link
  POST /log_call_outcome

Plus local-reference helpers (NOT part of the pack's tool contracts):
  GET  /health
  POST /contacts          create/seed a contact record (for local testing)
  GET  /contacts/<id>     read a contact record back (for verification)
  POST /send_due_reminders  scheduler tick: send Day 2/4/6 signing
                            reminders that are due (Twilio, stubbed)
  POST /envelope_completed  stands in for DocuSeal's submission.completed
                            webhook: cancels pending reminders, -> Signed
  GET  /reminders/<id>    list a contact's signing-reminder tasks

Python standard library ONLY (http.server + sqlite3 + urllib).
No pip dependencies. No live service is contacted unless the operator
explicitly sets DOCUSEAL_BASE_URL + DOCUSEAL_API_TOKEN (see README.md).
When those are unset, the DocuSeal call is STUBBED: the would-be request
is logged and a simulated envelope id + link are returned.

Pipeline stage names are copied EXACTLY from ../../crm-pipeline.md.
Contacts move stages only via these endpoints.
"""

import json
import os
import sqlite3
import sys
import urllib.request
import urllib.error
import uuid
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

# ---------------------------------------------------------------------------
# Pipeline stages — EXACT names from crm-pipeline.md. Do not rename.
# ---------------------------------------------------------------------------
STAGE_NEW_LEAD = "New Lead"
STAGE_CONTACTED = "Contacted"
STAGE_REVIEW_BOOKED = "Review Booked"
STAGE_DOCS_SENT = "Docs Sent via DocuSeal"
STAGE_SIGNED = "Signed"
STAGE_BOUND = "Bound by Broker"
STAGE_RENEWAL_ARMED = "Renewal Armed"

PIPELINE_STAGES = [
    STAGE_NEW_LEAD,
    STAGE_CONTACTED,
    STAGE_REVIEW_BOOKED,
    STAGE_DOCS_SENT,
    STAGE_SIGNED,
    STAGE_BOUND,
    STAGE_RENEWAL_ARMED,
]

# Dead exits, as named in crm-pipeline.md ("Dead exits from any stage").
EXIT_OPT_OUT = "Opt-Out"
EXIT_NOT_INTERESTED = "Not Interested"
# crm-pipeline.md groups these three as one dead-exit line; the specific
# cause is preserved on the call log's disposition field.
EXIT_CLOSED = "Wrong Number / Deceased / Moved"

# Dispositions documented for log_call_outcome in assistant-config.md.
# "human-requested" is added because assistant-config.md's human-handoff
# section instructs the assistant to log that disposition; see README.
DISPOSITIONS = {
    "booked",
    "callback",
    "not-interested",
    "opt-out",
    "voicemail",
    "no-answer",
    "wrong-number",
    "human-requested",
}

DB_PATH = os.environ.get("WEBHOOK_DB_PATH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "crm.db"))


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def log(msg):
    print(f"[webhook] {msg}", flush=True)


# ---------------------------------------------------------------------------
# Store (SQLite, stdlib)
# ---------------------------------------------------------------------------
def db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def db_init():
    with db_connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS contacts (
                crm_record_id   TEXT PRIMARY KEY,
                name            TEXT NOT NULL,
                phone           TEXT NOT NULL,
                stage           TEXT NOT NULL DEFAULT 'New Lead',
                never_contact   INTEGER NOT NULL DEFAULT 0,
                complaint_flag  INTEGER NOT NULL DEFAULT 0,
                locked          INTEGER NOT NULL DEFAULT 0,
                removed_from_lists INTEGER NOT NULL DEFAULT 0,
                source          TEXT,
                created_at      TEXT NOT NULL,
                updated_at      TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS bookings (
                event_id        TEXT PRIMARY KEY,
                crm_record_id   TEXT,
                name            TEXT NOT NULL,
                service         TEXT NOT NULL,
                date            TEXT NOT NULL,
                time            TEXT NOT NULL,
                timezone        TEXT NOT NULL,
                phone           TEXT NOT NULL,
                notes           TEXT,
                read_back_confirmed INTEGER NOT NULL DEFAULT 0,
                created_at      TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS envelopes (
                envelope_id     TEXT PRIMARY KEY,
                crm_record_id   TEXT NOT NULL,
                document_type   TEXT NOT NULL,
                signing_link    TEXT,
                simulated       INTEGER NOT NULL DEFAULT 1,
                created_at      TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS reminder_tasks (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                envelope_id     TEXT NOT NULL,
                crm_record_id   TEXT NOT NULL,
                day_offset      INTEGER NOT NULL,
                due_at          TEXT NOT NULL,
                status          TEXT NOT NULL DEFAULT 'scheduled',
                sent_at         TEXT,
                created_at      TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS call_logs (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                crm_record_id   TEXT NOT NULL,
                disposition     TEXT NOT NULL,
                summary         TEXT,
                next_step       TEXT,
                opt_out         INTEGER NOT NULL DEFAULT 0,
                complaint       INTEGER NOT NULL DEFAULT 0,
                created_at      TEXT NOT NULL
            );
            """
        )


def get_contact(conn, crm_record_id):
    row = conn.execute("SELECT * FROM contacts WHERE crm_record_id = ?", (crm_record_id,)).fetchone()
    return dict(row) if row else None


def find_contact_by_phone(conn, phone):
    row = conn.execute("SELECT * FROM contacts WHERE phone = ? ORDER BY created_at LIMIT 1", (phone,)).fetchone()
    return dict(row) if row else None


def create_contact(conn, crm_record_id, name, phone, source=None):
    ts = now_iso()
    conn.execute(
        "INSERT INTO contacts (crm_record_id, name, phone, stage, source, created_at, updated_at)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        (crm_record_id, name, phone, STAGE_NEW_LEAD, source, ts, ts),
    )
    return get_contact(conn, crm_record_id)


def set_stage(conn, crm_record_id, stage):
    conn.execute(
        "UPDATE contacts SET stage = ?, updated_at = ? WHERE crm_record_id = ?",
        (stage, now_iso(), crm_record_id),
    )


def stage_rank(stage):
    """Rank of a live pipeline stage; dead exits / unknown = -1."""
    return PIPELINE_STAGES.index(stage) if stage in PIPELINE_STAGES else -1


# ---------------------------------------------------------------------------
# DocuSeal (stubbed unless configured)
# ---------------------------------------------------------------------------
def build_docuseal_envelope_request(contact, payload):
    """Build the request in DocuSeal's API shape (POST /api/submissions).

    The envelope is pre-filled from the CRM record: the signer name/phone
    come from the stored contact record, never from anywhere else, and the
    signing link is only ever delivered to the phone on the CRM record
    (assistant-config.md, tool 2).
    """
    return {
        "method": "POST",
        "path": "/api/submissions",
        "headers": {
            "X-Auth-Token": "$DOCUSEAL_API_TOKEN",  # placeholder in logs; real value only in the live call
            "Content-Type": "application/json",
        },
        "body": {
            # Template id for the document type, from config (placeholder when unset).
            "template_id": os.environ.get("DOCUSEAL_TEMPLATE_ID", "REPLACE_WITH_TEMPLATE_ID"),
            # The pack delivers the link by Twilio SMS itself, so DocuSeal
            # is not asked to email the signer.
            "send_email": False,
            "submitters": [
                {
                    "role": "First Party",
                    "name": contact["name"],
                    "phone": contact["phone"],
                    "values": {
                        "documentType": payload["documentType"],
                        "crmRecordId": contact["crm_record_id"],
                    },
                }
            ],
        },
    }


def create_docuseal_envelope(contact, payload):
    """Returns (envelope_id, signing_link, simulated: bool).

    STUB behaviour: when DOCUSEAL_BASE_URL or DOCUSEAL_API_TOKEN is unset,
    no HTTP call is made. The would-be request is logged and a simulated
    envelope id + link are returned.
    """
    request_shape = build_docuseal_envelope_request(contact, payload)
    base_url = os.environ.get("DOCUSEAL_BASE_URL", "").strip()
    token = os.environ.get("DOCUSEAL_API_TOKEN", "").strip()

    if not base_url or not token:
        envelope_id = "env_sim_" + uuid.uuid4().hex[:16]
        signing_link = f"https://docuseal-stub.local/sign/{envelope_id}"
        log("DOCUSEAL STUB (DOCUSEAL_BASE_URL / DOCUSEAL_API_TOKEN unset) - "
            "no HTTP call made. Would-be request: " + json.dumps(request_shape))
        log(f"DOCUSEAL STUB - simulated envelope {envelope_id}, link {signing_link}")
        return envelope_id, signing_link, True

    # Live path - only reached when the operator has explicitly configured
    # a real (e.g. self-hosted) DocuSeal instance. Never used by the smoke test.
    body = json.dumps(request_shape["body"]).encode("utf-8")
    req = urllib.request.Request(
        base_url.rstrip("/") + request_shape["path"],
        data=body,
        method="POST",
        headers={"X-Auth-Token": token, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:  # noqa: S310 - operator-configured URL only
        data = json.loads(resp.read().decode("utf-8"))
    submitters = data.get("submitters") or [{}]
    envelope_id = str(data.get("id", ""))
    signing_link = submitters[0].get("embed_src") or submitters[0].get("submission_url") or ""
    return envelope_id, signing_link, False


def stub_sms(phone, text):
    """Twilio is not integrated in this reference server. Every SMS the pack
    describes (booking confirmation, signing-link delivery) is logged as a
    would-be send. See README.md, 'What production still needs'."""
    log(f"TWILIO STUB - no SMS sent. Would send to {phone}: {text}")


# ---------------------------------------------------------------------------
# Signing reminders — scheduled by THIS server, sent via Twilio SMS.
#
# Decision (2026-11-30, Kevin-approved; see GAP-REVIEW.md build addendum):
# DocuSeal sends the envelope; the webhook schedules the signing
# reminders when the envelope goes out and sends them as Twilio SMS
# texts on Day 2 / 4 / 6, until the envelope is signed or the sequence
# ends. DocuSeal's own automated reminders are a Pro-only feature on
# the self-hosted edition ($240/user/year) — a broker who prefers
# native DocuSeal reminders can buy Pro instead; the pack does not
# require it, and self-hosted DocuSeal stays $0.
# ---------------------------------------------------------------------------
REMINDER_DAYS = (2, 4, 6)


def schedule_reminders(conn, envelope_id, crm_record_id, sent_at_iso):
    """Create the Day 2 / 4 / 6 reminder tasks for a freshly sent envelope."""
    sent_dt = datetime.fromisoformat(sent_at_iso)
    tasks = []
    for day in REMINDER_DAYS:
        due = (sent_dt + timedelta(days=day)).isoformat()
        cur = conn.execute(
            "INSERT INTO reminder_tasks (envelope_id, crm_record_id, day_offset, due_at, status, created_at)"
            " VALUES (?, ?, ?, ?, 'scheduled', ?)",
            (envelope_id, crm_record_id, day, due, now_iso()),
        )
        tasks.append({"id": cur.lastrowid, "day": day, "dueAt": due, "status": "scheduled"})
    log(f"REMINDERS scheduled for envelope {envelope_id} ({crm_record_id}): "
        "Day 2 / 4 / 6 via Twilio SMS (webhook scheduler)")
    return tasks


def cancel_reminders(conn, crm_record_id=None, envelope_id=None):
    """Cancel every still-scheduled reminder for a contact and/or envelope.
    Used when an envelope is signed and when a contact opts out."""
    clauses, params = [], []
    if crm_record_id:
        clauses.append("crm_record_id = ?")
        params.append(crm_record_id)
    if envelope_id:
        clauses.append("envelope_id = ?")
        params.append(envelope_id)
    if not clauses:
        return 0
    cur = conn.execute(
        "UPDATE reminder_tasks SET status = 'cancelled' WHERE status = 'scheduled' AND ("
        + " OR ".join(clauses) + ")",
        params,
    )
    return cur.rowcount


def run_due_reminders(at_iso=None):
    """Send every reminder whose day has arrived, through the same Twilio
    stub as every other SMS in this server. In production a scheduler
    (cron) hits POST /send_due_reminders; the optional `at` value lets
    the smoke test drive it with a simulated clock."""
    at = at_iso or now_iso()
    sent = []
    with db_connect() as conn:
        rows = conn.execute(
            "SELECT t.id, t.envelope_id, t.crm_record_id, t.day_offset,"
            " e.document_type, e.signing_link, c.phone AS contact_phone,"
            " c.never_contact, c.locked"
            " FROM reminder_tasks t"
            " JOIN envelopes e ON e.envelope_id = t.envelope_id"
            " JOIN contacts c ON c.crm_record_id = t.crm_record_id"
            " WHERE t.status = 'scheduled' AND t.due_at <= ? ORDER BY t.due_at",
            (at,),
        ).fetchall()
        for row in rows:
            task = dict(row)
            if task["never_contact"] or task["locked"]:
                # Opted out or complaint-locked after scheduling: the
                # reminder must not go out; cancel it instead.
                conn.execute("UPDATE reminder_tasks SET status = 'cancelled' WHERE id = ?",
                             (task["id"],))
                log(f"REMINDER cancelled (contact unreachable) - envelope "
                    f"{task['envelope_id']} day {task['day_offset']}")
                continue
            stub_sms(task["contact_phone"],
                     f"Reminder: your document ({task['document_type']}) is still "
                     f"waiting for your signature: {task['signing_link']}")
            conn.execute("UPDATE reminder_tasks SET status = 'sent', sent_at = ? WHERE id = ?",
                         (now_iso(), task["id"]))
            log(f"REMINDER sent - envelope {task['envelope_id']} day "
                f"{task['day_offset']} to {task['contact_phone']}")
            sent.append({"id": task["id"], "envelopeId": task["envelope_id"],
                         "crmRecordId": task["crm_record_id"], "day": task["day_offset"]})
        conn.commit()
    return sent


# ---------------------------------------------------------------------------
# Tool handlers. Each takes the documented payload dict and returns
# (http_status, response_dict).
# ---------------------------------------------------------------------------
def handle_book_appointment(payload):
    required = ["name", "service", "date", "time", "phone"]
    missing = [f for f in required if not payload.get(f)]
    if missing:
        return 400, {"ok": False, "error": f"Missing required field(s): {', '.join(missing)}"}

    # READ-BACK RULE (assistant-config.md, tool 1): the assistant reads the
    # date and time back to the caller for confirmation BEFORE calling the
    # tool. The documented payload has no field carrying that confirmation
    # (see README 'Ambiguities resolved'), so this server requires an
    # explicit `readBackConfirmed: true`. Without it the booking is refused.
    if payload.get("readBackConfirmed") is not True:
        return 400, {
            "ok": False,
            "error": "Read-back not confirmed: the date and time must be read back "
                     "to the caller and confirmed before booking (readBackConfirmed must be true).",
        }

    # Basic shape checks - the server never invents availability or facts.
    try:
        datetime.strptime(payload["date"], "%Y-%m-%d")
        datetime.strptime(payload["time"], "%H:%M")
    except ValueError:
        return 400, {"ok": False, "error": "date must be YYYY-MM-DD and time must be HH:MM (24h)."}

    tz_name = payload.get("timezone") or "America/Toronto"

    with db_connect() as conn:
        # Resolve the contact: explicit crmRecordId if supplied, else match
        # by phone, else create a New Lead record (see README ambiguities).
        contact = None
        if payload.get("crmRecordId"):
            contact = get_contact(conn, payload["crmRecordId"])
            if not contact:
                return 404, {"ok": False, "error": f"Unknown crmRecordId: {payload['crmRecordId']}"}
        if contact is None:
            contact = find_contact_by_phone(conn, payload["phone"])
        if contact is None:
            contact = create_contact(
                conn, "lead_" + uuid.uuid4().hex[:12], payload["name"], payload["phone"],
                source="book_appointment",
            )
        if contact["never_contact"]:
            return 409, {"ok": False, "error": "Contact is flagged never-contact (opt-out). Booking refused."}
        if contact["locked"]:
            return 409, {"ok": False, "error": "Record is locked (complaint preservation). Booking refused."}

        # The local bookings table stands in for the broker's calendar, which
        # assistant-config.md names the source of truth: a taken slot is
        # rejected truthfully, with alternatives offered.
        clash = conn.execute(
            "SELECT event_id FROM bookings WHERE date = ? AND time = ?", (payload["date"], payload["time"])
        ).fetchone()
        if clash:
            return 409, {
                "ok": False,
                "error": "That slot is already booked.",
                "alternatives": [
                    {"date": payload["date"], "time": "10:00"},
                    {"date": payload["date"], "time": "15:00"},
                ],
            }

        event_id = "evt_" + uuid.uuid4().hex[:16]
        conn.execute(
            "INSERT INTO bookings (event_id, crm_record_id, name, service, date, time, timezone,"
            " phone, notes, read_back_confirmed, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)",
            (event_id, contact["crm_record_id"], payload["name"], payload["service"],
             payload["date"], payload["time"], tz_name, payload["phone"],
             payload.get("notes", ""), now_iso()),
        )
        # Pipeline: a successful booking puts the record at Review Booked.
        if stage_rank(contact["stage"]) < stage_rank(STAGE_REVIEW_BOOKED):
            set_stage(conn, contact["crm_record_id"], STAGE_REVIEW_BOOKED)
        conn.commit()

    stub_sms(payload["phone"],
             f"Booking confirmed: {payload['service']} on {payload['date']} at {payload['time']} ({tz_name}).")
    return 200, {
        "ok": True,
        "eventId": event_id,
        "crmRecordId": contact["crm_record_id"],
        "stage": STAGE_REVIEW_BOOKED,
        "confirmationSms": "stubbed (logged, not sent)",
    }


def handle_send_signing_link(payload):
    required = ["name", "phone", "documentType", "crmRecordId"]
    missing = [f for f in required if not payload.get(f)]
    if missing:
        return 400, {"ok": False, "error": f"Missing required field(s): {', '.join(missing)}"}

    # assistant-config.md: this tool is "called only after the broker has
    # approved the document for this client". The documented payload has no
    # approval field (see README ambiguities), so `brokerApproved: true`
    # is required.
    if payload.get("brokerApproved") is not True:
        return 400, {
            "ok": False,
            "error": "Broker approval required: send_signing_link fires only after the "
                     "broker has approved the document for this client (brokerApproved must be true).",
        }

    with db_connect() as conn:
        contact = get_contact(conn, payload["crmRecordId"])
        if not contact:
            return 404, {"ok": False, "error": f"Unknown crmRecordId: {payload['crmRecordId']}"}
        if contact["never_contact"]:
            return 409, {"ok": False, "error": "Contact is flagged never-contact (opt-out). Nothing is sent."}
        if contact["locked"]:
            return 409, {"ok": False, "error": "Record is locked (complaint preservation). Nothing is sent."}
        # The link goes only to the number on the CRM record, never to a
        # number supplied ad hoc (assistant-config.md, tool 2).
        if payload["phone"] != contact["phone"]:
            return 400, {
                "ok": False,
                "error": "Phone does not match the CRM record; the signing link is only "
                         "ever sent to the number on the CRM record.",
            }

        try:
            envelope_id, signing_link, simulated = create_docuseal_envelope(contact, payload)
        except (urllib.error.URLError, ValueError) as exc:
            return 502, {"ok": False, "error": f"DocuSeal request failed: {exc}"}

        sent_at = now_iso()
        conn.execute(
            "INSERT INTO envelopes (envelope_id, crm_record_id, document_type, signing_link, simulated, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (envelope_id, contact["crm_record_id"], payload["documentType"], signing_link,
             1 if simulated else 0, sent_at),
        )
        # Pipeline: a fired signing link puts the record at the signing stage,
        # using the pack's exact stage name.
        set_stage(conn, contact["crm_record_id"], STAGE_DOCS_SENT)
        # Signing reminders: this server schedules Day 2 / 4 / 6 Twilio SMS
        # reminders the moment the envelope goes out (see the reminder
        # section above). They run until the envelope is signed.
        reminder_tasks = schedule_reminders(conn, envelope_id, contact["crm_record_id"], sent_at)
        conn.commit()

    # Twilio delivers the link by SMS (stubbed here). The link itself is
    # returned to the webhook caller but, per the pack, is never read aloud
    # on a call.
    stub_sms(contact["phone"], f"Your document ({payload['documentType']}) is ready to sign: {signing_link}")
    return 200, {
        "ok": True,
        "envelopeId": envelope_id,
        "signingLink": signing_link,
        "simulated": simulated,
        "crmRecordId": contact["crm_record_id"],
        "stage": STAGE_DOCS_SENT,
        "smsDelivery": "stubbed (logged, not sent)",
        "remindersScheduled": reminder_tasks,
        "reminderChannel": "Twilio SMS via webhook scheduler (Day 2 / 4 / 6, until signed)",
    }


def handle_log_call_outcome(payload):
    required = ["crmRecordId", "disposition", "summary", "nextStep"]
    missing = [f for f in required if payload.get(f) is None]
    if missing:
        return 400, {"ok": False, "error": f"Missing required field(s): {', '.join(missing)}"}
    disposition = payload["disposition"]
    if disposition not in DISPOSITIONS:
        return 400, {
            "ok": False,
            "error": f"Unknown disposition '{disposition}'. Allowed: {', '.join(sorted(DISPOSITIONS))}",
        }
    opt_out = payload.get("optOut") is True or disposition == "opt-out"
    complaint = payload.get("complaint") is True

    with db_connect() as conn:
        contact = get_contact(conn, payload["crmRecordId"])
        if not contact:
            return 404, {"ok": False, "error": f"Unknown crmRecordId: {payload['crmRecordId']}"}

        conn.execute(
            "INSERT INTO call_logs (crm_record_id, disposition, summary, next_step, opt_out, complaint, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (contact["crm_record_id"], disposition, payload["summary"], payload["nextStep"],
             1 if opt_out else 0, 1 if complaint else 0, now_iso()),
        )

        new_stage = contact["stage"]
        if opt_out:
            # Pack rule: opt-out stops everything. The CRM flags the number
            # never-contact and removes it from all lists immediately; this
            # overrides every cadence rule (assistant-config.md, tool 3).
            conn.execute(
                "UPDATE contacts SET never_contact = 1, removed_from_lists = 1 WHERE crm_record_id = ?",
                (contact["crm_record_id"],),
            )
            # Any signing reminders still scheduled for this contact die
            # with the opt-out — nothing sends to a never-contact number.
            cancelled = cancel_reminders(conn, crm_record_id=contact["crm_record_id"])
            if cancelled:
                log(f"OPT-OUT on {contact['crm_record_id']} - {cancelled} pending "
                    "signing reminder(s) cancelled")
            set_stage(conn, contact["crm_record_id"], EXIT_OPT_OUT)
            new_stage = EXIT_OPT_OUT
        elif disposition == "not-interested":
            set_stage(conn, contact["crm_record_id"], EXIT_NOT_INTERESTED)
            new_stage = EXIT_NOT_INTERESTED
        elif disposition == "wrong-number":
            set_stage(conn, contact["crm_record_id"], EXIT_CLOSED)
            new_stage = EXIT_CLOSED
        elif disposition == "booked":
            if stage_rank(contact["stage"]) < stage_rank(STAGE_REVIEW_BOOKED):
                set_stage(conn, contact["crm_record_id"], STAGE_REVIEW_BOOKED)
                new_stage = STAGE_REVIEW_BOOKED
        elif disposition in ("callback", "human-requested"):
            # A live conversation / reply, not yet booked -> Contacted.
            if stage_rank(contact["stage"]) < stage_rank(STAGE_CONTACTED):
                set_stage(conn, contact["crm_record_id"], STAGE_CONTACTED)
                new_stage = STAGE_CONTACTED
        # voicemail / no-answer: no live conversation happened (a voicemail
        # is logged as voicemail, never as a conversation), so the stage
        # does not advance.

        if complaint:
            # Complaint preservation (assistant-config.md): the record is
            # locked (recording/transcript uneditable) and routed to the
            # broker the same business day.
            conn.execute(
                "UPDATE contacts SET complaint_flag = 1, locked = 1 WHERE crm_record_id = ?",
                (contact["crm_record_id"],),
            )
            log(f"COMPLAINT flagged on {contact['crm_record_id']} - record locked, "
                "route to the broker the same business day.")
        conn.commit()
        updated = get_contact(conn, contact["crm_record_id"])

    return 200, {
        "ok": True,
        "crmRecordId": contact["crm_record_id"],
        "disposition": disposition,
        "stage": new_stage,
        "neverContact": bool(updated["never_contact"]),
        "removedFromLists": bool(updated["removed_from_lists"]),
        "complaintFlagged": bool(updated["complaint_flag"]),
        "locked": bool(updated["locked"]),
    }


def handle_envelope_completed(payload):
    """Stands in for DocuSeal's `submission.completed` webhook (local
    reference helper, not a pack tool contract): the envelope is signed,
    so any still-scheduled reminders are cancelled — reminders run only
    until signed — and the record advances to Signed."""
    envelope_id = payload.get("envelopeId")
    crm_id = payload.get("crmRecordId")
    if not envelope_id and not crm_id:
        return 400, {"ok": False, "error": "envelopeId or crmRecordId is required."}
    with db_connect() as conn:
        if envelope_id:
            row = conn.execute("SELECT * FROM envelopes WHERE envelope_id = ?",
                               (envelope_id,)).fetchone()
            if not row:
                return 404, {"ok": False, "error": f"Unknown envelopeId: {envelope_id}"}
            crm_id = row["crm_record_id"]
        contact = get_contact(conn, crm_id)
        if not contact:
            return 404, {"ok": False, "error": f"Unknown crmRecordId: {crm_id}"}
        cancelled = cancel_reminders(conn, crm_record_id=crm_id, envelope_id=envelope_id)
        if contact["stage"] == STAGE_DOCS_SENT:
            set_stage(conn, crm_id, STAGE_SIGNED)
        conn.commit()
        stage = get_contact(conn, crm_id)["stage"]
    log(f"ENVELOPE COMPLETED {envelope_id or crm_id} - {cancelled} pending "
        "reminder(s) cancelled, stage now " + stage)
    return 200, {
        "ok": True,
        "crmRecordId": crm_id,
        "envelopeId": envelope_id,
        "remindersCancelled": cancelled,
        "stage": stage,
    }


# ---------------------------------------------------------------------------
# HTTP plumbing
# ---------------------------------------------------------------------------
def unwrap_payload(raw):
    """Accept the documented payload directly, or a Vapi-style tool-call
    envelope (message.toolCallList[].function.arguments / .parameters)."""
    if not isinstance(raw, dict):
        return {}
    message = raw.get("message")
    if isinstance(message, dict):
        calls = message.get("toolCallList") or []
        if calls:
            fn = calls[0].get("function") or {}
            args = fn.get("arguments") or fn.get("parameters") or {}
            return args if isinstance(args, dict) else json.loads(args)
    return raw


def extract_tool_name(raw):
    """Function name from a Vapi-style tool-call envelope, if present."""
    if not isinstance(raw, dict):
        return None
    message = raw.get("message")
    if isinstance(message, dict):
        calls = message.get("toolCallList") or []
        if calls:
            fn = calls[0].get("function") or {}
            return fn.get("name") or calls[0].get("name")
    return None


def handle_vapi_webhook(raw):
    """Sink for Vapi assistant-level server messages (end-of-call-report,
    status-update). Logs what arrived and acknowledges; the per-call outcome
    itself is written by the log_call_outcome tool during the call."""
    message = raw.get("message") if isinstance(raw, dict) else None
    mtype = (message or {}).get("type") if isinstance(message, dict) else None
    if mtype == "end-of-call-report":
        call = (message or {}).get("call") or {}
        log(f"VAPI WEBHOOK end-of-call-report received "
            f"(call id={call.get('id', 'unknown')}, "
            f"endedReason={(message or {}).get('endedReason', 'unknown')})")
    else:
        log(f"VAPI WEBHOOK message received (type={mtype or 'unknown'})")
    return 200, {"ok": True, "received": mtype}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send_json(self, status, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        try:
            raw = self._read_json()
            payload = unwrap_payload(raw)
        except (ValueError, json.JSONDecodeError):
            return self._send_json(400, {"ok": False, "error": "Request body must be valid JSON."})
        try:
            if path == "/vapi/tools":
                # Single-URL Vapi wiring (build/vapi-assistant.json points all
                # three tools here): dispatch on the envelope's function name.
                handlers = {
                    "book_appointment": handle_book_appointment,
                    "send_signing_link": handle_send_signing_link,
                    "log_call_outcome": handle_log_call_outcome,
                }
                handler = handlers.get(extract_tool_name(raw) or "")
                if handler is None:
                    status, obj = 400, {"ok": False, "error": "Unknown or missing tool name in Vapi envelope."}
                else:
                    status, obj = handler(payload)
            elif path == "/vapi/webhook":
                status, obj = handle_vapi_webhook(raw)
            elif path == "/book_appointment":
                status, obj = handle_book_appointment(payload)
            elif path == "/send_signing_link":
                status, obj = handle_send_signing_link(payload)
            elif path == "/log_call_outcome":
                status, obj = handle_log_call_outcome(payload)
            elif path == "/send_due_reminders":
                # Scheduler tick (production: cron). Optional {"at": iso}
                # drives a simulated clock for local testing.
                sent = run_due_reminders(payload.get("at"))
                status, obj = 200, {"ok": True, "sent": sent, "count": len(sent)}
            elif path == "/envelope_completed":
                status, obj = handle_envelope_completed(payload)
            elif path == "/contacts":
                status, obj = self._create_contact(payload)
            else:
                status, obj = 404, {"ok": False, "error": f"No such endpoint: POST {path}"}
        except Exception as exc:  # keep the reference server debuggable
            status, obj = 500, {"ok": False, "error": f"Internal error: {exc}"}
        self._send_json(status, obj)

    def _create_contact(self, payload):
        # Local-reference helper (not a pack tool contract): seed a record so
        # the tools that key off crmRecordId can be exercised locally.
        if not payload.get("name") or not payload.get("phone"):
            return 400, {"ok": False, "error": "name and phone are required."}
        crm_id = payload.get("crmRecordId") or ("lead_" + uuid.uuid4().hex[:12])
        with db_connect() as conn:
            if get_contact(conn, crm_id):
                return 409, {"ok": False, "error": f"Contact already exists: {crm_id}"}
            contact = create_contact(conn, crm_id, payload["name"], payload["phone"],
                                     source=payload.get("source", "local-test"))
            conn.commit()
        return 201, {"ok": True, "contact": contact}

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/")
        if path.startswith("/reminders/"):
            crm_id = path[len("/reminders/"):]
            with db_connect() as conn:
                rows = conn.execute(
                    "SELECT id, envelope_id, day_offset, due_at, status, sent_at"
                    " FROM reminder_tasks WHERE crm_record_id = ? ORDER BY day_offset",
                    (crm_id,),
                ).fetchall()
            reminders = [
                {"id": r["id"], "envelopeId": r["envelope_id"], "day": r["day_offset"],
                 "dueAt": r["due_at"], "status": r["status"], "sentAt": r["sent_at"]}
                for r in rows
            ]
            return self._send_json(200, {"ok": True, "crmRecordId": crm_id, "reminders": reminders})
        if path == "/health":
            return self._send_json(200, {"ok": True, "service": "insurance-caller-pack-webhook",
                                         "stages": PIPELINE_STAGES})
        if path.startswith("/contacts/"):
            crm_id = path[len("/contacts/"):]
            with db_connect() as conn:
                contact = get_contact(conn, crm_id)
            if not contact:
                return self._send_json(404, {"ok": False, "error": f"Unknown crmRecordId: {crm_id}"})
            contact["never_contact"] = bool(contact["never_contact"])
            contact["complaint_flag"] = bool(contact["complaint_flag"])
            contact["locked"] = bool(contact["locked"])
            contact["removed_from_lists"] = bool(contact["removed_from_lists"])
            return self._send_json(200, {"ok": True, "contact": contact})
        return self._send_json(404, {"ok": False, "error": f"No such endpoint: GET {path}"})

    def log_message(self, fmt, *args):  # quieter logs
        sys.stderr.write("[http] %s\n" % (fmt % args))


def main():
    db_init()
    port = int(os.environ.get("PORT", "8787"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    docuseal_mode = "LIVE (env configured)" if (os.environ.get("DOCUSEAL_BASE_URL") and os.environ.get("DOCUSEAL_API_TOKEN")) else "STUBBED"
    log(f"Listening on http://127.0.0.1:{port}  db={DB_PATH}  docuseal={docuseal_mode}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
