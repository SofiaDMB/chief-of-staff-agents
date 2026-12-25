<!-- Template: replace {{PLACEHOLDERS}} with your own details. -->
# Weekly PR run

launchd runs this once a week (example: Wednesday 07:30, label com.example.pr-weekly). Also run it when the owner says "PR check".
You are running unattended, so nobody can answer questions. Never ask: decide, note the assumption in the weekly file and carry on.
DATE = today's date from the prompt (YYYY-MM-DD). Read pr/CLAUDE.md first; its rules win.

## 1. Read
pr/CLAUDE.md, pr/angles.md (the owner's pitch angles), pr/sources.md (where to look), pr/clients.md (client companies that also get PR, each with its own context file), pr/pr-log.md, the last two files in pr/weekly/, shared/owner-background.md, shared/do-not-contact.md, and "Email addresses" in daily-outreach/RUN.md.

## 2. Replies first
Search both Gmail accounts for replies to every pr-log row with status drafted or sent. Update the row status (sent, replied, declined, booked). For each reply, draft a suggested answer in that thread (one draft per thread; check list_drafts first). Put them first in the weekly file under "Replies".

## 3. Find
Work through every section of sources.md. Keep an opportunity only if:
- its audience matches `{{PR_AUDIENCE}}` (example: founders, startup operators, marketers);
- it matches at least one angle in angles.md;
- it is open: a deadline after DATE + 3 days, or a rolling guest or contributor page;
- you read its source page today (URL and date).
Then repeat the search for each company in clients.md, with its spokesperson and topics.
Aim wide across `{{PR_MARKETS}}` and all types: podcasts and shows, interviews, press quotes, speaking, guest articles and newsletters, lists and awards.

## 4. Score and sort
For each: type, outlet, market, audience fit (high/medium), angle, deadline, how to apply (email, form, platform), price (free / amount / not stated), source URL. Sort by deadline, then fit.
- **Paid or "sponsored guest" spot** = Paid section, with the price. Never pitched without the owner's yes.
- **Form, CFP or award entry** = write the answers in pitches/DATE/<outlet>.md for the owner to paste. Never submit.
- **Account-only platform** = "Sign up to unlock".
- **Email pitch** = step 5.

## 5. Pitch drafts (every opportunity that fits and has an accepted address)
For each: check pr-log.md and both accounts' Sent and Drafts for the outlet, host and domain (skip if already pitched), find the address per the "Email addresses" rules, run the bounce check, write the pitch per pr/CLAUDE.md (credential line once, no free work), then:
`python3 -I tools/gmail-outreach/gmail2.py create_draft '{"to": "<one address>", "subject": "<short, specific>", "body": "<plain text>"}'`
PR drafts are outside the outreach warm-up cap. Re-read each draft (get_draft): signature and unsubscribe footer present, no redirect links. A wrong draft is not remade; put the corrected text in the weekly file and flag it.
Append a pr-log row per draft (track `pr`, contact with email and its source, draft id, status drafted). The company gate reads pr-log.md, so outreach never emails a company pitched for PR.
No accepted address = list it under "Find the contact" with what you tried.

## 6. Write pr/weekly/DATE.md
Answer first. Sections, in this order, empty ones dropped:
1. **Headline:** N pitch drafts ready, N forms to paste, nearest deadline.
2. **Replies** (step 2).
3. **Pitch drafts ready:** outlet, market, type, angle, deadline, why it fits (one line), draft id.
4. **Forms and entries to paste:** outlet, deadline, link, file in pitches/DATE/.
5. **Find the contact.**
6. **Paid (not recommended by default):** outlet, price, what you get, source.
7. **Sign up to unlock.**
8. **Skipped:** already pitched, closed, poor fit (one line each).
9. **One section per company in clients.md**, labelled "(PREP, UNSIGNED)" while its status is PROSPECT.
10. **Assumptions and problems.**
Run brand-review on the pitches section; fix High findings in the file (not in saved drafts).
End the file with the line "Shown in brief: no"; the morning brief changes it.

## Done means
- pr/weekly/DATE.md exists with the sections above.
- Every pitch draft is in the outreach account, re-read and logged in pr-log.md.
- Nothing was sent, submitted, booked or paid; LinkedIn was not opened.
- Log in pr/logs/DATE.log.
