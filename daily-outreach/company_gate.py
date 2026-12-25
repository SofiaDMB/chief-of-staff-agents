#!/usr/bin/env python3
"""One company, one track, one email, ever.

Each company gets one email from one outreach track (for example consulting or product).
Whichever track reaches it first keeps it.

Modes
  Check a track's candidates (before briefs are written):
    python3 -I daily-outreach/company_gate.py --date DATE --candidates shared/daily/DATE-gate-consulting.json
  Final gate over all of today's drafts together (right before any draft is created):
    python3 -I daily-outreach/company_gate.py --date DATE --candidates shared/daily/DATE-gate-final.json --final
  Read-only audit of history (log, tracker, Gmail cache):
    python3 -I daily-outreach/company_gate.py --audit --gmail-cache <tsv>

Candidates file: JSON list of objects
  {"company": "Acme", "domain": "acme.ai", "email": "jane@acme.ai",
   "track": "<one of OUTREACH_TRACKS>", "contact": "Jane Doe"}

Gmail cache (written by the run before this script is called), default
  shared/daily/DATE-gmail-cache.tsv
  one line per recipient address, tab-separated, '#' lines ignored:
  kind<TAB>address<TAB>date<TAB>subject<TAB>thread_id<TAB>draft_id   (kind = sent | draft)
  Only the first two columns are required.

What it checks (match = same email address, same email domain or website domain, same
normalized name (2+ letters, exact), the same domain name on another TLD, the same contact
person (first + last name), or a 5+ letter name that is the first word of the other name,
e.g. "Acme" vs "Acme Robotics"; co-founders at one company count as one company):
  - always-excluded companies (ALWAYS_EXCLUDE) and shared/do-not-contact.md
  - shared/outreach-log.md, every row, any track, any status (drafted included)
  - pr/pr-log.md, every PR pitch, so outreach never emails a company pitched for PR
  - shared/outreach-sequence.md, every row, any status
  - the Gmail cache (Sent and Drafts, every sending account)
  - the CRM companies cache: every CRM company, default
    shared/daily/DATE-crm-companies.tsv, lines name<TAB>domain ('#' lines ignored)
  - today's files in shared/daily/ (TODAY_FILES below) and DATE-claims.md, other tracks only
  - the candidates list itself (the same company twice)
Who keeps a company claimed by two tracks today: the track with the earlier line in
DATE-claims.md; with no claim line, the order of OUTREACH_TRACKS.

Configuration (environment variables):
  AGENTS_DIR        repo root (default: the folder above this script)
  OUTREACH_TRACKS   comma-separated track names in priority order (default: consulting,product)
  ALWAYS_EXCLUDE    comma-separated company names never to contact (default: none)
  OWN_DOMAINS       comma-separated domains that are yours or your tools', never a prospect
  PRODUCT_SUBJECT_PREFIX  subject prefix of product-track emails, used by --audit to label Gmail rows

Output: one line per candidate, "PASS" or "DROP", with the reason. Exit 0 when it ran,
2 on a usage or input error (nothing is decided then). Reads files only; writes nothing.
"""
import argparse
import json
import os
import re
import sys

# ---- config ----
ROOT = os.environ.get("AGENTS_DIR") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = os.path.join(ROOT, "shared")
DAILY = os.path.join(SHARED, "daily")
LOG = os.path.join(SHARED, "outreach-log.md")
SEQ = os.path.join(SHARED, "outreach-sequence.md")
PR_LOG = os.path.join(ROOT, "pr", "pr-log.md")
DNC = os.path.join(SHARED, "do-not-contact.md")

TRACKS = tuple(t.strip().lower() for t in os.environ.get("OUTREACH_TRACKS", "consulting,product").split(",") if t.strip())
TRACK_PRIORITY = {t: i for i, t in enumerate(TRACKS)}
ALWAYS_EXCLUDE = [n.strip() for n in os.environ.get("ALWAYS_EXCLUDE", "").split(",") if n.strip()]

# Today's working files per track: the gate reads these so two tracks can't take one company today.
TODAY_FILES = {
    "consulting": ["{date}-prospects.md", "{date}-consulting-emails.md"],
    "product": ["{date}-product-prospects.md", "{date}-product-emails.md"],
}
# Gmail subject prefixes that identify a track in the audit, lowercase.
SUBJECT_HINTS = {"product": [os.environ.get("PRODUCT_SUBJECT_PREFIX", "").lower()]}
# ----------------

FREEMAIL = {
    "gmail.com", "googlemail.com", "hotmail.com", "outlook.com", "live.com", "msn.com",
    "yahoo.com", "icloud.com", "me.com", "mac.com", "proton.me", "protonmail.com", "aol.com",
    "gmx.com", "gmx.de", "gmx.net", "mail.com", "sapo.pt", "hotmail.co.uk", "yahoo.co.uk",
}
# Your own and service domains: never a prospect company.
OWN = {"google.com", "linkedin.com", "ycombinator.com", "github.com", "calendly.com", "hubspot.com"} | {
    d.strip().lower() for d in os.environ.get("OWN_DOMAINS", "").split(",") if d.strip()}

NAME_SUFFIXES = {"inc", "ltd", "limited", "llc", "gmbh", "plc", "bv", "sa", "sl", "ab", "as",
                 "oy", "aps", "ag", "corp", "co", "ai", "hq", "app", "io", "labs", "the",
                 "technologies", "tech", "software", "group", "holdings", "company"}
STEM_PREFIXES = ("get", "try", "use", "with", "join", "hello", "go", "run", "meet", "hey")
STEM_SUFFIXES = ("hq", "app", "ai", "labs", "io", "tech")
TWO_PART_TLDS = {"co", "com", "org", "net", "ac", "gov", "ltd", "me"}
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
DOMAIN_RE = re.compile(r"\b((?:[a-z0-9-]+\.)+(?:[a-z]{2,24}))\b", re.I)
FILE_EXT = {"md", "html", "json", "pdf", "png", "jpg", "py", "txt", "csv", "tsv"}


# ---------- normalizing ----------

def reg_domain(d):
    d = (d or "").strip().lower().rstrip(".")
    d = re.sub(r"^https?://", "", d).split("/")[0].split("?")[0]
    if "@" in d:
        d = d.split("@", 1)[1]
    if d.startswith("www."):
        d = d[4:]
    parts = [p for p in d.split(".") if p]
    if len(parts) < 2:
        return ""
    if len(parts) >= 3 and len(parts[-1]) == 2 and parts[-2] in TWO_PART_TLDS:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def stem(domain):
    """acme.ai -> acme; getacme.com -> acme; acmehq.com -> acme."""
    if not domain:
        return ""
    s = domain.split(".")[0]
    s = re.sub(r"[^a-z0-9]", "", s)
    for p in STEM_PREFIXES:
        if s.startswith(p) and len(s) - len(p) >= 4:
            s = s[len(p):]
            break
    for x in STEM_SUFFIXES:
        if s.endswith(x) and len(s) - len(x) >= 4:
            s = s[: -len(x)]
            break
    return s


def name_key(name):
    """Lowercase, drop parentheses, punctuation and trailing suffixes (Inc, Ltd, AI, HQ, app...)."""
    n = (name or "").lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = n.replace("&", " and ")
    n = re.sub(r"[^a-z0-9]+", " ", n).split()
    while len(n) > 1 and n[-1] in NAME_SUFFIXES:
        n.pop()
    while len(n) > 1 and n[0] == "the":
        n.pop(0)
    return "".join(n)


def person_key(p):
    """'Jane Doe, Co-founder (jane@x.com)' -> 'jane doe'. Needs first and last name."""
    p = re.sub(r"\(.*?\)", " ", (p or "").split(",")[0]).lower()
    w = re.sub(r"[^a-z\u00c0-\u024f' -]+", " ", p).split()
    return " ".join(w) if len(w) >= 2 else ""


def norm_track(t):
    t = (t or "").lower().strip()
    for name in TRACKS:
        if t.startswith(name) or name in t:
            return name
    if t.startswith("consult") and "consulting" in TRACKS:
        return "consulting"
    return t or "unknown"


class Entity:
    def __init__(self, name, domains, track, source, detail, status="", emails=(), person=""):
        self.name = (name or "").strip()
        self.names = set()
        self.first_words = set()
        self.person = person_key(person)
        for part in re.split(r"\s+/\s+", self.name):
            k = name_key(part)
            # 2-letter names count, exact match only; a bare suffix word ("ai", "io") never does
            if len(k) >= 2 and k not in NAME_SUFFIXES:
                self.names.add(k)
            # first word of a multi-word name, for the "Acme" vs "Acme Robotics" case (5+ letters)
            words = [w for w in re.sub(r"[^a-z0-9]+", " ", re.sub(r"\(.*?\)", " ", part.lower())).split()
                     if w != "the"]
            if len(words) > 1 and len(words[0]) >= 5 and words[0] not in NAME_SUFFIXES:
                self.first_words = getattr(self, "first_words", set()) | {words[0]}
        # a domain written inside the name, e.g. "Acme Labs (acme.com)"
        domains = set(domains)
        for m in DOMAIN_RE.findall(self.name.lower()):
            if m.split(".")[-1] not in FILE_EXT:
                domains.add(m)
        self.emails = {e.lower() for e in emails}
        self.domains = {reg_domain(d) for d in domains} - {""} - FREEMAIL - OWN
        self.stems = {s for s in (stem(d) for d in self.domains) if len(s) >= 4}
        self.track = track
        self.source = source
        self.detail = detail
        self.status = status

    def label(self):
        dom = ", ".join(sorted(self.domains)) or "-"
        return f"{self.name or '?'} ({dom})"


def match(a, b):
    """Return why two entities are the same company, or None."""
    em = a.emails & b.emails
    if em:
        return "same email address " + sorted(em)[0]
    d = a.domains & b.domains
    if d:
        return "same domain " + sorted(d)[0]
    n = a.names & b.names
    if n:
        return "same name '" + sorted(n)[0] + "'"
    s = a.stems & b.stems
    if s:
        return "same domain name '" + sorted(s)[0] + "' on another TLD"
    x = (a.names & b.stems) | (a.stems & b.names)
    if {v for v in x if len(v) >= 4}:
        return "name matches domain '" + sorted(x)[0] + "'"
    if a.person and a.person == b.person:
        return "same contact person '" + a.person + "'"
    fw = (a.first_words & (b.names | b.stems)) | (b.first_words & (a.names | a.stems))
    if fw:
        return "name '" + sorted(fw)[0] + "' is the first word of the other name (likely renamed or new domain)"
    return None


# ---------- readers ----------

def md_tables(path):
    """Yield (header_cells, row_cells) for every markdown table row in a file."""
    if not os.path.exists(path):
        return
    header = None
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.startswith("|"):
                header = None
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) or c == "" for c in cells):
                continue
            if header is None:
                header = [re.sub(r"[*_`]", "", c).strip().lower() for c in cells]
                continue
            yield header, cells


def col(header, cells, *names):
    for n in names:
        if n in header:
            i = header.index(n)
            if i < len(cells):
                return re.sub(r"\*\*", "", cells[i]).strip()
    return ""


def emails_in(text):
    return [e for e in EMAIL_RE.findall(text or "")]


def read_log():
    out = []
    for path, label in ((LOG, "outreach-log"), (PR_LOG, "pr-log")):
        if not os.path.exists(path):
            continue
        for h, c in md_tables(path):
            comp = col(h, c, "company")
            if not comp or "track" not in h:
                continue
            row = " | ".join(c)
            em = emails_in(row)
            out.append(Entity(comp, [e.split("@")[1] for e in em], norm_track(col(h, c, "track")),
                              label, f"{col(h, c, 'date')} {col(h, c, 'track')} {col(h, c, 'status')}",
                              col(h, c, "status"), em, col(h, c, "contact")))
    return out


def read_seq():
    out = []
    for h, c in md_tables(SEQ):
        comp = col(h, c, "company")
        if not comp or "email" not in h:
            continue
        em = emails_in(col(h, c, "email"))
        seg = col(h, c, "segment").lower()
        track = next((t for t in TRACKS if t in seg), TRACKS[0])
        out.append(Entity(comp, [e.split("@")[1] for e in em], track, "outreach-sequence",
                          f"first sent {col(h, c, 'first sent') or '-'}, status {col(h, c, 'status')}",
                          col(h, c, "status"), em, col(h, c, "contact")))
    return out


def read_dnc():
    out = []
    if not os.path.exists(DNC):
        return out
    for line in open(DNC, encoding="utf-8"):
        m = re.match(r"\s*-\s+([^,(]+)", line)
        if not m:
            continue
        em = emails_in(line)
        doms = [e.split("@")[1] for e in em] + [d for d in DOMAIN_RE.findall(line.lower())
                                                 if d.split(".")[-1] not in FILE_EXT]
        out.append(Entity(m.group(1).strip(), doms, "any", "do-not-contact", line.strip()[:80], "closed", em))
    return out


def read_gmail(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            p = line.rstrip("\n").split("\t")
            kind = p[0].strip().lower()
            addr = p[1].strip().lower() if len(p) > 1 else ""
            if "@" not in addr:
                continue
            date = p[2] if len(p) > 2 else "-"
            subj = p[3] if len(p) > 3 else "-"
            thread = p[4] if len(p) > 4 else "-"
            draft = p[5] if len(p) > 5 else "-"
            e = Entity("", [addr.split("@")[1]], "gmail", f"gmail-{kind}",
                       f"{kind} {date} to {addr} \"{subj}\" thread {thread}" + (f" draft {draft}" if draft not in ("", "-") else ""),
                       kind, [addr])
            e.kind, e.date, e.subject, e.thread, e.draft = kind, date, subj, thread, draft
            if e.domains or e.emails:  # gmail.com etc. have no company domain but still match by address
                out.append(e)
    return out


def read_crm(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            p = line.rstrip("\n").split("\t")
            name = p[0].strip()
            dom = p[1].strip().lower() if len(p) > 1 else ""
            dom = re.sub(r"^https?://", "", dom).split("/")[0]
            if dom.startswith("www."):
                dom = dom[4:]
            if not name and not dom:
                continue
            out.append(Entity(name, [dom] if dom and "." in dom else [], "crm", "crm", f"CRM company {name or dom}"))
    return out


def read_today(date):
    """Companies in today's files, with their track. Returns (entities, claim_order)."""
    ents, claim_order = [], []
    claims = os.path.join(DAILY, f"{date}-claims.md")
    if os.path.exists(claims):
        for line in open(claims, encoding="utf-8"):
            parts = [p.strip() for p in line.strip().split("·")]
            if len(parts) < 3:
                continue
            track = norm_track(parts[2])
            if track not in TRACKS:
                continue
            dom = parts[1] if "." in parts[1] and "?" not in parts[1] else ""
            e = Entity(parts[0], [dom] if dom else [], track, f"{date}-claims.md", line.strip()[:90])
            ents.append(e)
            claim_order.append(e)
    files = [(f.format(date=date), track) for track, names in TODAY_FILES.items() if track in TRACKS for f in names]
    for fname, track in files:
        path = os.path.join(DAILY, fname)
        if not os.path.exists(path):
            continue
        for h, c in md_tables(path):
            comp = col(h, c, "company")
            if not comp or comp.lower() in ("none", "-", ""):
                continue
            em = emails_in(" | ".join(c))
            ents.append(Entity(comp, [e.split("@")[1] for e in em], track, fname, "table row", "", em))
        # numbered brief headings: "## 1. Acme (UK, London) · v4" with an **Email:** line below
        cur = None
        for line in open(path, encoding="utf-8"):
            m = re.match(r"^#{2,3}\s+\d+\.\s+(.+?)(?:\s+\(|\s+·|\s+-\s|$)", line)
            if m:
                cur = Entity(m.group(1).strip(), [], track, fname, "brief")
                ents.append(cur)
                continue
            if line.startswith("## "):
                cur = None
            if cur is not None and re.search(r"\*\*Email:?\*\*|^Email:", line):
                for e in emails_in(line):
                    cur.emails.add(e.lower())
                    d = reg_domain(e)
                    if d and d not in FREEMAIL:
                        cur.domains.add(d)
                        s = stem(d)
                        if len(s) >= 4:
                            cur.stems.add(s)
    return ents, claim_order


# ---------- decisions ----------

def precedence(track, cand, claim_order):
    """Lower wins: position of the earliest claim line for this company and track, else track order."""
    for i, e in enumerate(claim_order):
        if e.track == track and match(cand, e):
            return (0, i)
    return (1, TRACK_PRIORITY.get(track, 9))


def load_candidates(path):
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception as ex:  # noqa: BLE001
        print(f"ERROR: cannot read candidates file {path}: {ex}", file=sys.stderr)
        sys.exit(2)
    if isinstance(data, dict):
        data = data.get("candidates", [])
    out = []
    for i, d in enumerate(data):
        track = norm_track(d.get("track", ""))
        if track not in TRACKS:
            print(f"ERROR: candidate {i + 1} ({d.get('company')}) has track '{d.get('track')}'; use one of {', '.join(TRACKS)}",
                  file=sys.stderr)
            sys.exit(2)
        if not d.get("company"):
            print(f"ERROR: candidate {i + 1} has no company", file=sys.stderr)
            sys.exit(2)
        email = (d.get("email") or "").strip().lower()
        doms = [d.get("domain") or ""] + ([email.split("@")[1]] if "@" in email else [])
        e = Entity(d["company"], doms, track, "candidate", d.get("contact", ""), "", [email] if email else [],
                   d.get("contact", ""))
        e.raw = d
        out.append(e)
    return out


def check(args):
    cache = args.gmail_cache or os.path.join(DAILY, f"{args.date}-gmail-cache.tsv")
    if not os.path.exists(cache):
        print(f"ERROR: Gmail cache {cache} is missing. Write it first (RUN.md section 1a): "
              "every recipient in Gmail Sent since the first outreach and in Drafts.", file=sys.stderr)
        sys.exit(2)
    hcache = args.crm_cache or os.path.join(DAILY, f"{args.date}-crm-companies.tsv")
    if not os.path.exists(hcache):
        print(f"ERROR: CRM cache {hcache} is missing. Write it first (RUN.md section 1a, step 1b): "
              "every CRM company, name<TAB>domain.", file=sys.stderr)
        sys.exit(2)
    crm = read_crm(hcache)
    cands = load_candidates(args.candidates)
    always = [Entity(n, [], "any", "always excluded", "always excluded by config", "closed") for n in ALWAYS_EXCLUDE]
    history = read_log() + read_seq()
    dnc = read_dnc()
    gmail = read_gmail(cache)
    today, claim_order = read_today(args.date)

    results = []
    kept = []
    for c in cands:
        reason = None
        for e in always + dnc:
            why = match(c, e)
            if why:
                reason = f"do not contact: {e.name} ({e.source}; {why})"
                break
        if not reason:
            for e in history:
                why = match(c, e)
                if not why:
                    continue
                # its own row, logged earlier in this same run
                if c.emails & e.emails and e.status.lower().startswith("drafted") and e.track == c.track \
                        and (args.date in e.detail or e.source == "outreach-sequence"):
                    continue
                if e.track == c.track:
                    reason = f"already contacted: {e.source} {e.name} [{e.detail}] ({why})"
                else:
                    reason = f"already contacted on another track: {e.track} via {e.source} {e.name} [{e.detail}] ({why})"
                break
        if not reason:
            for e in gmail:
                why = match(c, e)
                if why:
                    reason = f"already contacted on another track or off-run: Gmail {e.detail} ({why})"
                    break
        if not reason:
            for e in crm:
                why = match(c, e)
                if why:
                    reason = f"already in CRM: {e.name or e.detail} ({why})"
                    break
        if not reason:
            mine = precedence(c.track, c, claim_order)
            for e in today:
                if e.track == c.track:
                    continue
                why = match(c, e)
                if why and precedence(e.track, c, claim_order) < mine:
                    reason = f"already contacted on another track: taken today by {e.track} ({e.source}; {why})"
                    break
        if not reason:
            for k in kept:
                why = match(c, k)
                if not why:
                    continue
                if k.track == c.track:
                    reason = f"same company twice in this list: {k.name} ({why}); first one keeps it"
                    break
                if precedence(k.track, c, claim_order) < precedence(c.track, c, claim_order):
                    reason = f"already contacted on another track: {k.track} keeps {k.name} today ({why})"
                    break
                # c wins over an earlier-listed lower-precedence entry: flip that one
                for r in results:
                    if r[1] is k and r[0] == "PASS":
                        r[0] = "DROP"
                        r[2] = f"already contacted on another track: {c.track} keeps {c.name} today ({why})"
                kept.remove(k)
                break
        if reason:
            results.append(["DROP", c, reason])
        else:
            results.append(["PASS", c, "clean: no match in log, tracker, Gmail Sent/Drafts, CRM or today's other tracks"])
            kept.append(c)

    mode = "FINAL GATE" if args.final else "TRACK GATE"
    print(f"# company_gate {mode} {args.date}: {sum(r[0] == 'PASS' for r in results)} PASS, "
          f"{sum(r[0] == 'DROP' for r in results)} DROP (history {len(history)} rows, Gmail {len(gmail)} addresses, CRM {len(crm)} companies, "
          f"today {len(today)} entries)")
    for verdict, c, reason in results:
        print(f"{verdict} · {c.track} · {c.label()} · {reason}")
    if args.json:
        print(json.dumps([{"verdict": v, "company": c.name, "track": c.track, "reason": r} for v, c, r in results],
                         ensure_ascii=False))


# ---------- audit ----------

def audit(args):
    if not args.gmail_cache or not os.path.exists(args.gmail_cache):
        sys.exit("ERROR: --audit needs --gmail-cache <tsv>")
    log, seq, gmail = read_log(), read_seq(), read_gmail(args.gmail_cache)
    ents = log + seq + gmail
    parent = list(range(len(ents)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    index = {}
    for i, e in enumerate(ents):
        keys = [("e", m) for m in e.emails] + ([("p", e.person)] if e.person else []) + [("d", d) for d in e.domains] + [("n", n) for n in e.names] + [("s", s) for s in e.stems] \
            + [("s", n) for n in e.names if len(n) >= 4] + [("n", s) for s in e.stems]
        for k in keys:
            if k in index:
                a, b = find(i), find(index[k])
                if a != b:
                    parent[a] = b
            else:
                index[k] = i
    groups = {}
    for i, e in enumerate(ents):
        groups.setdefault(find(i), []).append(e)

    def gtrack(e, group):
        if e.source.startswith("gmail"):
            for o in group:
                if not o.source.startswith("gmail") and e.emails & o.emails:
                    return o.track
            s = getattr(e, "subject", "").lower()
            for track, hints in SUBJECT_HINTS.items():
                if track in TRACKS and any(h and h in s for h in hints):
                    return track
            return "unknown"
        return e.track

    clashes = []
    for g in groups.values():
        tracks = {e.track for e in g if not e.source.startswith("gmail")}
        tracks.discard("unknown")
        drafts = [e for e in g if e.source == "gmail-draft"]
        sent = [e for e in g if e.source == "gmail-sent"]
        unsent_log = [e for e in g if e.source == "outreach-log" and e.status.lower().startswith("drafted")]
        multi = len(tracks) > 1
        draft_clash = drafts and ({gtrack(d, g) for d in drafts} | {gtrack(s, g) for s in sent} | tracks) - {"unknown"} \
            and len(({gtrack(d, g) for d in drafts} | {gtrack(s, g) for s in sent} | tracks) - {"unknown"}) > 1
        if multi or draft_clash or len(drafts) > 1:
            clashes.append((g, tracks, drafts, sent, unsent_log))
    print(f"# company_gate AUDIT: {len(ents)} entries ({len(log)} log rows, {len(seq)} tracker rows, "
          f"{len(gmail)} Gmail addresses), {len(groups)} companies, {len(clashes)} with more than one track or draft")
    for g, tracks, drafts, sent, unsent_log in sorted(clashes, key=lambda x: x[0][0].label().lower()):
        names = sorted({e.name for e in g if e.name})
        doms = sorted(set().union(*[e.domains for e in g]))
        print(f"\n## {' / '.join(names) or '?'} ({', '.join(doms)}) · tracks: {', '.join(sorted(tracks)) or '-'}"
              f" · Gmail drafts now: {len(drafts)} · Gmail sent threads: {len({getattr(s, 'thread', '') for s in sent})}")
        for e in g:
            if e.source.startswith("gmail"):
                print(f"  - {e.source} [{gtrack(e, g)}]: {e.detail}")
            else:
                print(f"  - {e.source} [{e.track}]: {e.name} · {e.detail} · {', '.join(sorted(e.emails)) or '-'}")


def main():
    ap = argparse.ArgumentParser(description="One company, one track: PASS or DROP per candidate.")
    ap.add_argument("--date", help="run date, YYYY-MM-DD")
    ap.add_argument("--candidates", help="JSON list of {company, domain, email, track, contact}")
    ap.add_argument("--final", action="store_true", help="final gate over all of today's drafts, all tracks")
    ap.add_argument("--gmail-cache", help="TSV of Gmail Sent and Drafts recipients (default shared/daily/DATE-gmail-cache.tsv)")
    ap.add_argument("--crm-cache", "--hubspot-cache", dest="crm_cache",
                    help="TSV of CRM companies, name<TAB>domain (default shared/daily/DATE-crm-companies.tsv)")
    ap.add_argument("--audit", action="store_true", help="read-only audit of history")
    ap.add_argument("--json", action="store_true", help="also print the results as one JSON line")
    args = ap.parse_args()
    if args.audit:
        audit(args)
        return
    if not args.date or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date) or not args.candidates:
        print("ERROR: need --date YYYY-MM-DD and --candidates <json>", file=sys.stderr)
        sys.exit(2)
    check(args)


if __name__ == "__main__":
    main()
