#!/usr/bin/env python3
"""Draft-only access to a second (outreach) Gmail account through the Composio CLI.

Unattended runs call ONLY this script for the outreach account, never `composio`
directly, so they can never send, reply, forward or delete.

Usage (JSON args are optional unless noted):
  python3 -I gmail2.py search '{"query": "in:sent after:2026/01/01", "max_results": 50, "page_token": "..."}'
  python3 -I gmail2.py thread '{"thread_id": "..."}'
  python3 -I gmail2.py list_drafts '{"max_results": 50, "page_token": "...", "verbose": false}'
  python3 -I gmail2.py get_draft '{"draft_id": "..."}'
  python3 -I gmail2.py create_draft '{"to": "a@b.com", "subject": "...", "body": "plain text", "thread_id": "(only for in-thread replies)"}'
  python3 -I gmail2.py update_draft '{"draft_id": "r-...", "find": "old text", "replace": "new text"}'
    edits the text of an existing draft in place. Keeps its To, subject, thread and footer.

create_draft rules (mirror daily-outreach/RUN.md "Links and signature"):
  - new thread  -> the account's saved Gmail signature (read live from send-as settings)
  - thread_id   -> no signature (in-thread reply, no second signature)
  - every draft ends with the unsubscribe footer, added here so no run can forget it.
    The link is a mailto to this account, subject "Unsubscribe"; the daily run sweeps for those.
  - exactly one To address, no cc/bcc, no attachments.
  - body may be plain text (converted to HTML here) or HTML with is_html true.
  - "lang": "alt" uses the alternative-language footer (UNSUB_FOOTER_ALT) instead.

Configuration (environment variables):
  OUTREACH_COMPOSIO_ACCOUNT  Composio connected-account id or alias for the outreach Gmail
  OUTREACH_EMAIL             the outreach address, e.g. you@yourdomain.com
  COMPOSIO_BIN               path to the composio CLI (default: "composio" on PATH)
  PRIVACY_URL                optional privacy link shown in the alternative-language footer
"""
import html
import json
import os
import subprocess
import sys

# ---- config ----
ACCOUNT = os.environ.get("OUTREACH_COMPOSIO_ACCOUNT", "gmail_outreach")
EXPECTED_ADDRESS = os.environ.get("OUTREACH_EMAIL", "you@example.com").lower()
COMPOSIO_BIN = os.environ.get("COMPOSIO_BIN", "composio")
PRIVACY_URL = os.environ.get("PRIVACY_URL", "https://example.com/privacy")
# ----------------

READ_TOOLS = {
    "search": ("GMAIL_FETCH_EMAILS", {"query", "max_results", "page_token", "ids_only", "include_payload", "verbose", "label_ids", "include_spam_trash"}),
    "thread": ("GMAIL_FETCH_MESSAGE_BY_THREAD_ID", {"thread_id", "page_token"}),
    "list_drafts": ("GMAIL_LIST_DRAFTS", {"max_results", "page_token", "verbose"}),
    "get_draft": ("GMAIL_GET_DRAFT", {"draft_id", "format"}),
}


UNSUB_FOOTER = (
    '<div style="font-size:11px;color:#8a8f96;margin-top:14px">Don\'t want these emails? '
    '<a href="mailto:' + EXPECTED_ADDRESS + '?subject=Unsubscribe&amp;body=Please%20remove%20me%20from%20your%20list." '
    'style="color:#8a8f96">Unsubscribe</a></div>'
)

# Optional second-language footer with a privacy link. Translate the text for your market.
UNSUB_FOOTER_ALT = (
    '<div style="font-size:11px;color:#8a8f96;margin-top:14px">'
    '<a href="' + PRIVACY_URL + '" style="color:#8a8f96">Privacy</a> · '
    'Don\'t want these emails? '
    '<a href="mailto:' + EXPECTED_ADDRESS + '?subject=Unsubscribe&amp;body=Please%20remove%20me%20from%20your%20list." '
    'style="color:#8a8f96">Unsubscribe</a></div>'
)


def composio(slug, args):
    return subprocess.run(
        [COMPOSIO_BIN, "execute", slug, "--account", ACCOUNT, "-d", json.dumps(args)],
        capture_output=True, text=True, timeout=180,
    )


def to_html(body, is_html):
    if is_html:
        return body
    return "<div>" + html.escape(body).replace("\n", "<br>") + "</div>"


def signature_html():
    out = composio("GMAIL_LIST_SEND_AS", {})
    try:
        data = json.loads(out.stdout)
        for sa in data["data"]["sendAs"]:
            if sa.get("sendAsEmail", "").lower() == EXPECTED_ADDRESS and sa.get("signature"):
                return sa["signature"]
    except Exception:
        pass
    fail("could not read the saved Gmail signature; no draft made")


def run(slug, args):
    out = composio(slug, args)
    sys.stdout.write(out.stdout)
    sys.stderr.write(out.stderr)
    return out.returncode


def fail(msg):
    print(json.dumps({"successful": False, "error": msg}))
    sys.exit(2)


def main():
    if len(sys.argv) < 2:
        fail("command required: " + ", ".join(list(READ_TOOLS) + ["create_draft", "update_draft"]))
    cmd = sys.argv[1]
    try:
        args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    except json.JSONDecodeError as e:
        fail(f"bad JSON: {e}")

    if cmd in READ_TOOLS:
        slug, allowed = READ_TOOLS[cmd]
        extra = set(args) - allowed
        if extra:
            fail(f"not allowed for {cmd}: {sorted(extra)}")
        sys.exit(run(slug, args))

    if cmd == "create_draft":
        allowed = {"to", "subject", "body", "thread_id", "is_html", "lang"}
        extra = set(args) - allowed
        if extra:
            fail(f"not allowed for create_draft: {sorted(extra)}")
        to = (args.get("to") or "").strip()
        if not to or "," in to or ";" in to or " " in to or "@" not in to:
            fail("create_draft needs exactly one To address")
        if to.lower() == EXPECTED_ADDRESS:
            fail("refusing to draft to the outreach account itself")
        if not args.get("body"):
            fail("body required")
        in_thread = bool(args.get("thread_id"))
        body = to_html(args["body"], bool(args.get("is_html", False)))
        if not in_thread:
            body += '<div><br></div><div>-- <br><div class="gmail_signature">' + signature_html() + "</div></div>"
        body += UNSUB_FOOTER_ALT if args.get("lang") == "alt" else UNSUB_FOOTER
        payload = {
            "recipient_email": to,
            "subject": args.get("subject", ""),
            "body": body,
            "is_html": True,
            "include_signature": False,
        }
        if in_thread:
            payload["thread_id"] = args["thread_id"]
        sys.exit(run("GMAIL_CREATE_EMAIL_DRAFT", payload))

    if cmd == "update_draft":
        allowed = {"draft_id", "find", "replace", "thread_id"}
        extra = set(args) - allowed
        if extra:
            fail(f"not allowed for update_draft: {sorted(extra)}")
        if not args.get("draft_id") or not args.get("find") or "replace" not in args:
            fail("update_draft needs draft_id, find and replace")
        out = composio("GMAIL_GET_DRAFT", {"draft_id": args["draft_id"], "format": "full"})
        try:
            msg = json.loads(out.stdout)["data"]["message"]
        except Exception:
            fail("could not read the draft; nothing changed")
        body = msg.get("messageText") or ""
        find = html.escape(args["find"], quote=False)
        if body.count(find) != 1:
            fail(f"the text to replace occurs {body.count(find)} times in the draft; nothing changed")
        body = body.replace(find, html.escape(args["replace"], quote=False))
        if "Unsubscribe" not in body:
            fail("draft has no unsubscribe footer; nothing changed")
        payload = {"draft_id": args["draft_id"], "body": body, "is_html": True}
        thread = args.get("thread_id") or msg.get("threadId")
        if thread and thread != msg.get("messageId"):
            payload["thread_id"] = thread
        if msg.get("subject"):
            payload["subject"] = msg["subject"]
        sys.exit(run("GMAIL_UPDATE_DRAFT", payload))

    fail(f"unknown or blocked command: {cmd}. This tool cannot send, reply, forward or delete.")


if __name__ == "__main__":
    main()
