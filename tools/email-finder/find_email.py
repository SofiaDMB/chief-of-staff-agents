#!/usr/bin/env python3
"""Free email finder: guesses common address patterns and checks each one
against the company's mail server (SMTP RCPT check). No email is ever sent.

Usage:
  find_email.py --first Jane --last Doe --domain example.com
  find_email.py --first Jane --last Doe --domain example.com --known john.smith@example.com
  find_email.py --verify jane@example.com

Configuration (environment variables):
  EMAIL_CHECK_HELO   hostname sent in the SMTP HELO (use a domain you own), default example.com
  EMAIL_CHECK_TIMEOUT  seconds per SMTP step, default 15

Prints one JSON object. status is one of:
  valid      the mail server confirmed this mailbox exists  -> safe to use
  catch_all  the server accepts any address, so nothing can be confirmed
  not_found  the server rejected every pattern tried
  unknown    the server blocked or timed out the check
  no_mx      the domain does not receive email
"""
import argparse, json, os, random, re, smtplib, socket, string, subprocess, sys, time, unicodedata

FROM = ""  # null sender: the standard for address checks
# ---- config ----
HELO = os.environ.get("EMAIL_CHECK_HELO", "example.com")
TIMEOUT = int(os.environ.get("EMAIL_CHECK_TIMEOUT", "15"))
# ----------------


def ascii_name(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def mx_hosts(domain):
    try:
        out = subprocess.run(["dig", "+short", "MX", domain], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return []
    rows = []
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0].isdigit():
            rows.append((int(parts[0]), parts[1].rstrip(".")))
    return [h for _, h in sorted(rows)]


def patterns(first, last):
    f, l = ascii_name(first), ascii_name(last)
    if not f:
        return []
    if not l:
        return [f]
    return list(dict.fromkeys([
        f, f"{f}.{l}", f"{f}{l}", f"{f[0]}{l}", f"{f[0]}.{l}", f"{f}{l[0]}",
        f"{f}_{l}", f"{l}", f"{l}.{f}", f"{l}{f}", f"{f}-{l}", f"{f[0]}{l[0]}",
    ]))


def pattern_of(known_email, domain):
    """Turn a known address (jane.doe@x.com) into a template we can rank first."""
    local = known_email.split("@")[0].lower()
    if "." in local:
        a, b = local.split(".", 1)
        return "f.l" if len(a) == 1 else "first.last"
    if "_" in local:
        return "first_last"
    if "-" in local:
        return "first-last"
    return None  # can't tell first vs firstlast without the name


def rank(cands, first, last, known):
    f, l = ascii_name(first), ascii_name(last)
    hints = {"first.last": f"{f}.{l}", "f.l": f"{f[0]}.{l}" if f else "", "first_last": f"{f}_{l}", "first-last": f"{f}-{l}"}
    preferred = [hints[p] for p in (pattern_of(k, None) for k in known) if p in hints]
    return list(dict.fromkeys(preferred + cands))


class Probe:
    def __init__(self, domain):
        self.domain, self.smtp, self.host = domain, None, None

    def open(self):
        for host in mx_hosts(self.domain)[:3]:
            try:
                s = smtplib.SMTP(host, 25, timeout=TIMEOUT)
                s.ehlo(HELO)
                code, _ = s.mail(FROM)
                if code != 250:
                    s.quit()
                    continue
                self.smtp, self.host = s, host
                return True
            except (socket.error, smtplib.SMTPException):
                continue
        return False

    def check(self, addr):
        """Returns (code, message). 250/251 = accepted, 550-ish = no such user."""
        try:
            code, msg = self.smtp.rcpt(addr)
            return code, msg.decode(errors="ignore")[:200]
        except (socket.error, smtplib.SMTPException) as e:
            return 0, str(e)[:200]

    def close(self):
        try:
            self.smtp.quit()
        except Exception:
            pass


def blocked(code, msg):
    # Our IP or the check itself was refused, rather than the mailbox.
    m = msg.lower()
    return code == 0 or code in (421, 450, 451, 452, 554) or any(w in m for w in ("spamhaus", "blocked", "blacklist", "policy", "reputation", "denied"))


def run(domain, candidates):
    if not mx_hosts(domain):
        return {"status": "no_mx", "domain": domain}
    p = Probe(domain)
    if not p.open():
        return {"status": "unknown", "domain": domain, "reason": "could not open a session with any mail server"}
    tried = []
    try:
        junk = "zq" + "".join(random.choices(string.ascii_lowercase + string.digits, k=14)) + "@" + domain
        code, msg = p.check(junk)
        if code in (250, 251):
            return {"status": "catch_all", "domain": domain, "mx": p.host,
                    "note": "server accepts any address; no pattern can be confirmed", "best_guess": candidates[0] if candidates else None}
        if blocked(code, msg):
            return {"status": "unknown", "domain": domain, "mx": p.host, "reason": f"{code} {msg}"}
        for addr in candidates:
            code, msg = p.check(addr)
            tried.append({"email": addr, "code": code})
            if code in (250, 251):
                return {"status": "valid", "email": addr, "domain": domain, "mx": p.host, "tried": tried}
            if blocked(code, msg):
                return {"status": "unknown", "domain": domain, "mx": p.host, "reason": f"{code} {msg}", "tried": tried}
            time.sleep(1)  # be gentle with the server
    finally:
        p.close()
    return {"status": "not_found", "domain": domain, "mx": p.host, "tried": tried}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first"); ap.add_argument("--last", default="")
    ap.add_argument("--domain"); ap.add_argument("--verify")
    ap.add_argument("--known", action="append", default=[], help="a real address at the same domain, to rank its pattern first")
    a = ap.parse_args()
    if a.verify:
        res = run(a.verify.split("@")[1].lower(), [a.verify.lower()])
    elif a.first and a.domain:
        cands = rank(patterns(a.first, a.last), a.first, a.last, a.known)
        res = run(a.domain.lower().removeprefix("www."), [f"{c}@{a.domain.lower().removeprefix('www.')}" for c in cands])
        res["name"] = f"{a.first} {a.last}".strip()
    else:
        ap.error("give --first/--last/--domain, or --verify")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
