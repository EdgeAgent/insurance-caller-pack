#!/usr/bin/env python3
"""
Smoke test for the Insurance Caller Pack CRM webhook reference server.

Starts server.py on a local port with a throwaway database and the
DocuSeal env vars REMOVED (stub mode), exercises all three documented
endpoints plus the pack rules around them and the webhook's signing-
reminder scheduler (Day 2 / 4 / 6 Twilio SMS reminders: scheduling,
due sweep, signing cancellation, opt-out cancellation), asserts
responses and stage movements, prints PASS/FAIL per check, and shuts
the server down.

No live service is touched: DocuSeal is stubbed, Twilio is log-only,
and the database is a temp file that is deleted afterwards.

Usage:  python3 smoke-test.py
Exit code 0 = all checks passed, 1 = at least one failure.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8799
BASE = f"http://127.0.0.1:{PORT}"

results = []


def check(label, condition, evidence=""):
    results.append((label, bool(condition)))
    print(f"{'PASS' if condition else 'FAIL'}  {label}" + (f"  [{evidence}]" if evidence else ""))


def call(method, path, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def stage_of(crm_id):
    _, body = call("GET", f"/contacts/{crm_id}")
    return body["contact"]["stage"], body["contact"]


def main():
    tmpdir = tempfile.mkdtemp(prefix="webhook-smoke-")
    env = dict(os.environ)
    env["PORT"] = str(PORT)
    env["WEBHOOK_DB_PATH"] = os.path.join(tmpdir, "smoke.db")
    # Force stub mode regardless of the caller's shell.
    env.pop("DOCUSEAL_BASE_URL", None)
    env.pop("DOCUSEAL_API_TOKEN", None)

    proc = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "server.py")],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    try:
        # Wait for health.
        healthy = False
        for _ in range(50):
            try:
                status, body = call("GET", "/health")
                if status == 200 and body.get("ok"):
                    healthy = True
                    break
            except Exception:
                time.sleep(0.2)
        check("server starts and /health responds", healthy)

        # --- Seed two contacts (local helper, not a pack tool) --------------
        status, body = call("POST", "/contacts", {
            "crmRecordId": "lead_1234", "name": "Jordan Lee",
            "phone": "+1 555 0100", "source": "smoke-test",
        })
        check("seed contact lead_1234 created at 'New Lead'",
              status == 201 and body["contact"]["stage"] == "New Lead",
              f"status={status} stage={body.get('contact', {}).get('stage')}")

        status, _ = call("POST", "/contacts", {
            "crmRecordId": "lead_5678", "name": "Sam Ortiz",
            "phone": "+1 555 0200", "source": "smoke-test",
        })
        check("seed contact lead_5678 created", status == 201, f"status={status}")

        # --- 1. book_appointment -------------------------------------------
        # Read-back rule: no confirmation -> refused, nothing booked.
        status, body = call("POST", "/book_appointment", {
            "name": "Jordan Lee", "service": "Auto policy renewal review",
            "date": "2026-12-08", "time": "14:30", "timezone": "America/Toronto",
            "phone": "+1 555 0100", "notes": "Renewal in March; asked about a second vehicle",
            "crmRecordId": "lead_1234",
        })
        check("book_appointment without read-back confirmation is rejected (400)",
              status == 400 and "Read-back" in body.get("error", ""), f"status={status}")
        stage, _ = stage_of("lead_1234")
        check("stage unchanged after rejected booking", stage == "New Lead", f"stage={stage}")

        # With read-back confirmation -> booked, stage moves.
        status, body = call("POST", "/book_appointment", {
            "name": "Jordan Lee", "service": "Auto policy renewal review",
            "date": "2026-12-08", "time": "14:30", "timezone": "America/Toronto",
            "phone": "+1 555 0100", "notes": "Renewal in March; asked about a second vehicle",
            "crmRecordId": "lead_1234", "readBackConfirmed": True,
        })
        check("book_appointment succeeds with read-back confirmed",
              status == 200 and body.get("ok") and body.get("eventId", "").startswith("evt_"),
              f"status={status} eventId={body.get('eventId')}")
        stage, _ = stage_of("lead_1234")
        check("stage moved to 'Review Booked'", stage == "Review Booked", f"stage={stage}")

        # Same slot again -> truthful rejection with alternatives (calendar rule).
        status, body = call("POST", "/book_appointment", {
            "name": "Sam Ortiz", "service": "Home policy review",
            "date": "2026-12-08", "time": "14:30", "timezone": "America/Toronto",
            "phone": "+1 555 0200", "crmRecordId": "lead_5678", "readBackConfirmed": True,
        })
        check("double-booked slot rejected (409) with alternatives offered",
              status == 409 and bool(body.get("alternatives")), f"status={status}")

        # --- 2. send_signing_link -------------------------------------------
        # Broker-approval gate.
        status, body = call("POST", "/send_signing_link", {
            "name": "Jordan Lee", "phone": "+1 555 0100",
            "documentType": "broker-of-record letter", "crmRecordId": "lead_1234",
        })
        check("send_signing_link without broker approval is rejected (400)",
              status == 400 and "Broker approval" in body.get("error", ""), f"status={status}")

        # Phone that doesn't match the CRM record -> refused.
        status, body = call("POST", "/send_signing_link", {
            "name": "Jordan Lee", "phone": "+1 555 9999",
            "documentType": "broker-of-record letter", "crmRecordId": "lead_1234",
            "brokerApproved": True,
        })
        check("send_signing_link to a non-CRM phone number is rejected (400)",
              status == 400 and "CRM record" in body.get("error", ""), f"status={status}")

        # Happy path (DocuSeal stubbed): simulated envelope, stage advances.
        status, body = call("POST", "/send_signing_link", {
            "name": "Jordan Lee", "phone": "+1 555 0100",
            "documentType": "broker-of-record letter", "crmRecordId": "lead_1234",
            "brokerApproved": True,
        })
        check("send_signing_link succeeds in stub mode with simulated envelope",
              status == 200 and body.get("simulated") is True
              and body.get("envelopeId", "").startswith("env_sim_")
              and "docuseal-stub.local" in body.get("signingLink", ""),
              f"status={status} envelopeId={body.get('envelopeId')}")
        stage, _ = stage_of("lead_1234")
        check("stage moved to 'Docs Sent via DocuSeal'", stage == "Docs Sent via DocuSeal",
              f"stage={stage}")
        envelope_id = body.get("envelopeId")

        # --- 2b. Signing reminders (webhook scheduler, Twilio SMS) ----------
        # The envelope going out schedules Day 2 / 4 / 6 reminder tasks.
        status, body = call("GET", "/reminders/lead_1234")
        tasks = body.get("reminders", [])
        check("envelope schedules Day 2/4/6 signing reminders",
              status == 200 and [t["day"] for t in tasks] == [2, 4, 6]
              and all(t["status"] == "scheduled" for t in tasks),
              f"status={status} days={[t.get('day') for t in tasks]}")

        # A scheduler tick at Day 2 sends exactly the Day 2 reminder.
        day2_due = tasks[0]["dueAt"] if tasks else ""
        status, body = call("POST", "/send_due_reminders", {"at": day2_due})
        check("due sweep at Day 2 sends exactly the Day 2 reminder",
              status == 200 and body.get("count") == 1
              and body.get("sent", [{}])[0].get("day") == 2,
              f"status={status} count={body.get('count')}")
        status, body = call("GET", "/reminders/lead_1234")
        by_day = {t["day"]: t["status"] for t in body.get("reminders", [])}
        check("Day 2 task marked sent; Day 4/6 still scheduled",
              by_day == {2: "sent", 4: "scheduled", 6: "scheduled"},
              f"states={by_day}")

        # Signing the envelope cancels whatever reminders are left and
        # advances the record to Signed.
        status, body = call("POST", "/envelope_completed", {"envelopeId": envelope_id})
        check("envelope completion cancels pending reminders, stage 'Signed'",
              status == 200 and body.get("remindersCancelled") == 2
              and body.get("stage") == "Signed",
              f"status={status} cancelled={body.get('remindersCancelled')} stage={body.get('stage')}")
        status, body = call("GET", "/reminders/lead_1234")
        check("no reminders remain scheduled after signing",
              all(t["status"] != "scheduled" for t in body.get("reminders", [])),
              f"states={[t['status'] for t in body.get('reminders', [])]}")

        # --- 3. log_call_outcome --------------------------------------------
        # Ordinary outcome: callback -> Contacted on the second contact.
        status, body = call("POST", "/log_call_outcome", {
            "crmRecordId": "lead_5678", "disposition": "callback",
            "summary": "Reached Sam Ortiz; he asked for a call back tomorrow morning.",
            "nextStep": "retry in 2 days", "optOut": False,
        })
        check("log_call_outcome 'callback' logged, stage 'Contacted'",
              status == 200 and body.get("stage") == "Contacted",
              f"status={status} stage={body.get('stage')}")

        # Voicemail must not advance a fresh record (never a conversation).
        status, body = call("POST", "/log_call_outcome", {
            "crmRecordId": "lead_5678", "disposition": "voicemail",
            "summary": "Voicemail answered; template voicemail drop left.",
            "nextStep": "retry in 2 days", "optOut": False,
        })
        # lead_5678 is already Contacted from the live callback above; a
        # voicemail log must not move it backwards or forwards.
        check("log_call_outcome 'voicemail' does not move the stage",
              status == 200 and body.get("stage") == "Contacted",
              f"status={status} stage={body.get('stage')}")

        # Unknown disposition -> rejected.
        status, body = call("POST", "/log_call_outcome", {
            "crmRecordId": "lead_5678", "disposition": "maybe-later",
            "summary": "x", "nextStep": "none", "optOut": False,
        })
        check("log_call_outcome with unknown disposition is rejected (400)",
              status == 400, f"status={status}")

        # Opt-out: overrides everything - never-contact, removed from lists,
        # stage becomes the Opt-Out dead exit, and later sends are refused.
        status, body = call("POST", "/log_call_outcome", {
            "crmRecordId": "lead_1234", "disposition": "opt-out",
            "summary": "Caller said 'remove me, don't call again.'",
            "nextStep": "none", "optOut": True,
        })
        check("log_call_outcome opt-out flags never-contact + removes from lists",
              status == 200 and body.get("neverContact") is True
              and body.get("removedFromLists") is True,
              f"status={status} neverContact={body.get('neverContact')}")
        check("opt-out moves stage to 'Opt-Out'", body.get("stage") == "Opt-Out",
              f"stage={body.get('stage')}")

        status, body = call("POST", "/send_signing_link", {
            "name": "Jordan Lee", "phone": "+1 555 0100",
            "documentType": "broker-of-record letter", "crmRecordId": "lead_1234",
            "brokerApproved": True,
        })
        check("send_signing_link to an opted-out contact is refused (409)",
              status == 409, f"status={status}")

        # Complaint flagging: record locks (complaint preservation).
        status, body = call("POST", "/log_call_outcome", {
            "crmRecordId": "lead_5678", "disposition": "callback",
            "summary": "Caller raised a complaint about call frequency.",
            "nextStep": "broker to review same business day", "optOut": False,
            "complaint": True,
        })
        check("complaint flag locks the record",
              status == 200 and body.get("complaintFlagged") is True and body.get("locked") is True,
              f"status={status} complaintFlagged={body.get('complaintFlagged')} locked={body.get('locked')}")

        # --- 4. Opt-out cancels pending reminders ---------------------------
        status, _ = call("POST", "/contacts", {
            "crmRecordId": "lead_9999", "name": "Pat Noel",
            "phone": "+1 555 0300", "source": "smoke-test",
        })
        status, body = call("POST", "/send_signing_link", {
            "name": "Pat Noel", "phone": "+1 555 0300",
            "documentType": "broker-of-record letter", "crmRecordId": "lead_9999",
            "brokerApproved": True,
        })
        check("second envelope schedules its own Day 2/4/6 reminders",
              status == 200 and len(body.get("remindersScheduled", [])) == 3,
              f"status={status} scheduled={len(body.get('remindersScheduled', []))}")
        status, body = call("POST", "/log_call_outcome", {
            "crmRecordId": "lead_9999", "disposition": "opt-out",
            "summary": "Caller opted out while documents were outstanding.",
            "nextStep": "none", "optOut": True,
        })
        status, body = call("GET", "/reminders/lead_9999")
        check("opt-out cancels all pending reminders",
              len(body.get("reminders", [])) == 3
              and all(t["status"] == "cancelled" for t in body["reminders"]),
              f"states={[t['status'] for t in body.get('reminders', [])]}")
    finally:
        proc.terminate()
        try:
            out, _ = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, _ = proc.communicate()
        # Evidence that DocuSeal was stubbed, not called.
        stubbed = "DOCUSEAL STUB" in out
        check("server log confirms DocuSeal was STUBBED (no live call)", stubbed)
        # Evidence that the Day 2 reminder went out through the Twilio stub.
        check("server log confirms a reminder was 'sent' via the Twilio stub",
              "REMINDER sent" in out and "TWILIO STUB" in out)

    failed = [label for label, ok in results if not ok]
    print()
    print(f"{len(results) - len(failed)}/{len(results)} checks passed")
    if failed:
        print("FAILED: " + "; ".join(failed))
        return 1
    print("SMOKE TEST: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
