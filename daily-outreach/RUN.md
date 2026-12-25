<!-- Template: replace {{PLACEHOLDERS}} with your own details. -->
# Daily outreach run

This run makes the day's outreach drafts in one unattended morning session. It sweeps the inbox first, then finds new companies, checks every address, drafts emails and logs everything. **It never sends anything.**

**Volume.** Set a daily target per track, for example `{{CONSULTING_TARGET}}` consulting drafts and `{{PRODUCT_TARGET}}` product drafts. Section 0 (inbox sweep and replies) runs before any new research. All drafts are made in this one run, never split across the day.

**Reach the target by adding sources, never by loosening checks or padding.** Every quality check in this file stays. If fewer than the target pass, make only the ones that pass and end the summary with a "Shortfall" note: the count per track and why it fell short (which source ran dry, which check dropped how many).

**Search budget.** Web search is limited per session. Read named source pages with WebFetch first and keep WebSearch for gaps. Split the budget across tracks. Each helper works one search thread at a time.

**Scripts: run them exactly as written.** The headless allowlist matches only the exact command, for example `python3 -I tools/email-finder/find_email.py ...` or `python3 -I daily-outreach/company_gate.py ...`. No `cd`, no pipes, no `2>&1`, no `&&`, no other interpreter path. Pass this rule word for word to every helper that runs a script.

You are running unattended, so nobody can answer questions. Never ask. Decide, note the assumption in the summary and carry on. `DATE` means today's date from the prompt (YYYY-MM-DD).

## Guardrails (all sections)
- **Drafts only.** Never send, reply to or forward an email. A follow-up is a draft created in the thread, never a sent reply. If a helper hits a blocker, record it in the summary and move on.
- **CRM writes are limited** to the standing approval in section 0e (contacts, companies, lead status, notes). Never create, change or delete a deal.
- **One draft per thread, never two.** Before any in-thread draft, list drafts and check that thread has none. Write the text right the first time (run the section 4 checks before saving). If a saved draft is wrong, do not save a second copy: put the corrected text in the daily file and flag it. If the owner already sent that step today, draft nothing.
- **No free work.** Never offer or imply anything produced for the reader at no charge (plans, audits, samples, "happy to send"). The only next step on offer is a short call (and, in replies only, `{{PAID_OFFER}}`). Keep a banned-phrases list in `shared/client-acquisition-os.md` and check every draft against it. If a prospect asks for free work, draft nothing and flag it.
- **Credential line.** Every new first email states `{{CREDENTIAL_LINE}}` once, in a fresh sentence. Never in replies or in-thread follow-ups. Proof points come only from `shared/owner-background.md`.

## Two sending accounts (warm-up cap)
Use two accounts so a new outreach domain can warm up while volume stays the same.
- **Outreach account (`{{OUTREACH_EMAIL}}`).** New first emails are drafted here, up to a daily warm-up cap, through `tools/gmail-outreach/gmail2.py` only (draft-only wrapper; never call the connector CLI directly). Commands: `search`, `thread`, `list_drafts`, `get_draft`, `create_draft`. A new-thread draft gets the saved signature automatically; add `"thread_id"` only for a reply inside an outreach-account thread.
- **Main account (`{{MAIN_EMAIL}}`).** Drafts over the cap go here through the Gmail connector. Replies stay in the account where the thread started. Never answer a thread from the other account.
- **Warm-up cap.** Example: 5 first emails a day in week 1, 10 in week 2, 20 from week 3, all tracks together. Fill the outreach account in track priority order (for example consulting, then product). Each draft goes in one account only. Mark each draft line "Account: outreach" or "Account: main" in the daily file and the outreach log. Raising the cap past the last step is the owner's call: add it to `shared/questions-for-owner.md`.
- **Read both accounts everywhere Gmail is read:** the sweep, open loops, the company-gate cache, the bounce check and the section 4 checks. Merge the results.
- **PR pitches** (pr/RUN.md) are outside the cap. Threads whose recipient is in `pr/pr-log.md` belong to the PR helper, not this sequence.

## Unsubscribe link
- Every outreach-account email ends with a small "Unsubscribe" mailto line. `gmail2.py create_draft` adds it itself. Never add it by hand.
- Main-account drafts get no footer (optional rule; set it to match your own policy).
- **Unsubscribe sweep (every run).** Search both accounts for the last 7 days for `subject:unsubscribe` and "remove me" / "stop emailing" replies. For each match: close the tracker row, add the person to `shared/do-not-contact.md`, set the CRM lead status to unqualified with a note, and list any unsent draft to them under "Unsubscribed, delete this draft". Never reply.

## Email addresses
- **Step 1, public sources:** the company site (contact, about, team, press, privacy, imprint), the person's own posts, press releases, launch posts, GitHub commits, podcast or event pages, or the job posting. Record the source URL.
- **Step 1b, find the domain's real format:** look for any real personal address at the domain and pass it to the checker as `--known`.
- **Try up to 3 people per company** (for example CEO, other co-founder, marketing lead).
- **Step 2, the free checker:** `python3 -I tools/email-finder/find_email.py --first <First> --last <Last> --domain <domain>` (add `--known <address>`). It asks the mail server whether each common format exists and sends nothing.
  - `valid`: use it. Source = "mail-server check, DATE".
  - `catch_all`: never build an address from it and never use `best_guess`. Try the next person.
  - `not_found`, `unknown`, `no_mx`: try the next person, then a published generic inbox, or drop.
  - Cap the number of checker calls per run.
- **Only two kinds of address qualify:** published in a public source (with URL) or checker `valid`. No pattern-built or catch-all guesses.
- **Bounce check before every draft.** In both accounts, search `from:mailer-daemon "<address>"` and `"<domain>"`. If the address ever bounced, drop it.
- **An email is a selection requirement.** Never save a draft with no recipient.
- **Accepted, best first:** a personal address for the decision-maker; a published founders@/hello@/contact@ inbox (with URL). Cap generic drafts per track per day. Never use support@, legal@, privacy@, billing@, noreply@ and similar service inboxes.
- **Source more than you need** (for example 60 candidates per track) and stop when the target qualifies. List good fits with no accepted address under "Find email manually".

## Links and signature
- **No links or bare domain names in email bodies.** The connector rewrites them into long redirect links. The saved signature carries the owner's links. After saving, check no draft contains a redirect link.
- **New-thread drafts** use the saved signature (connector `includeSignature: true`; gmail2.py adds it itself). Never paste signature HTML into a body.
- **In-thread drafts** use no signature (it would appear twice). End with the sign-off and `{{OWNER_FIRST_NAME}}`.
- Re-read every saved draft and confirm the signature is present (new threads) and no redirect link appears.

## 0. Sequence: inbox sweep, replies, follow-ups (do this first)
Tracker: `shared/outreach-sequence.md`. Copy guide: `shared/outreach-sequence-playbook.md` (one section per track).

**Cadence** (counted from the date the previous step was actually sent, from the Sent folder):
- Outreach-account contacts: D0 first email · D1 LinkedIn touch (owner sends it by hand) · D3 step 2 · D7 step 3 · D14 close-out · D104 nurture (new thread), then `closed`. Steps 2 to 4 are in-thread drafts. Never skip a step, never draft one before the previous one was sent, weekends roll to Monday.
- Main-account contacts: first email and LinkedIn touch only (protects the main account's reputation).

**0a. Inbox sweep (pipeline helper, read-only).** For every active tracker row and the newest outreach-log rows:
- Sent? Record the sent date, thread ID and message ID; set `drafted` to `active`.
- Reply? Human reply → `replied`, stop the sequence, classify it (positive, not now, referral, not interested). Out of office → pause until the return date. Bounce → `bounced`, list under Problems. "Not interested" or "unsubscribe" → `closed` and add to the exclusion list.
- A draft unsent after 3 days → "Unsent drafts". Don't draft the next step.
- Update Next step and Next due on every row.

**0b. Follow-up drafts.** For outreach-account rows due today, draft the next step from the playbook after reading the whole thread, so nothing is repeated. Stop on any reply, bounce or unsubscribe. Pause outreach-account drafting if bounces pass 2% of the last 100 sends or 2 in one day, and say so first in the summary.

**0c. Replies.** For each new `replied` row, draft a suggested answer in the thread. A positive reply offers two short call slots in the next 3 working days. Mark these "REPLY: review first".

**0d. LinkedIn.** This run does not build the LinkedIn page (see pipeline/linkedin-prospecting/RUN.md). It only saves each contact's LinkedIn URL at drafting time from a source the company publishes or a matched web search. Never fetch linkedin.com, never guess.

**0e. CRM (standing approval: contacts, companies, lead status, notes).** For each change the sweep finds, update lead status and add a short note (step sent, replied, not now, closed, bounced). For each new contact sent yesterday, search first, then create the contact and company if missing, with outreach channel and legal basis set (`{{LEGAL_BASIS}}`). Never touch deals. Only log emails that are in Sent.

**0f. Open loops (both tracks, read-only, then nudge drafts).** "Inbox" means Inbox, Sent and Drafts. Comb the last 30 days, read every thread with a human on the other side and classify: **A.** they owe the owner something and are 2+ working days late · **B.** the owner owes a reply · **C.** meeting booked or pending · **E.** unsent human-reply draft older than 2 days. Draft a nudge for each A and a suggested reply for each B. Keep `shared/open-loops.md` (company, person, thread ID, who owes what, since, next nudge date). Never nudge before the "Next nudge" date. After two nudges, park it. These go first in the summary.

**0g. Service inboxes.** If an active row's address is a service inbox, pause it and find a personal contact instead.

## 1. Build the exclusion list
Collect every company name and domain from `shared/outreach-log.md`, `shared/outreach-sequence.md`, Gmail Sent and Drafts (via the cache in 1a), the CRM companies cache (1a), `shared/do-not-contact.md` and any always-excluded list you keep. Pass it to each helper as "Do not include these companies".

## 1a. One company, one track, ever (company gate)
Each company gets one email from one track, ever. Whichever track reaches it first keeps it.
- **Same company means:** the same email or website domain, the same normalized name (no Inc/Ltd/GmbH/AI/HQ/app/io/labs), or the same domain name on another TLD. Co-founders at one company are one company.
- **History counts in every status**, including unsent drafts.
- **Step 1, Gmail cache (read-only, before research).** Write `shared/daily/DATE-gmail-cache.tsv`: one line per recipient of every Sent thread since the first outreach and every current draft, both accounts: `kind<TAB>address<TAB>date<TAB>subject<TAB>thread_id<TAB>draft_id`. Copy yesterday's cache forward and add only the new days.
- **Step 1b, CRM cache.** Write `shared/daily/DATE-crm-companies.tsv`: every CRM company, `name<TAB>domain`.
- **Step 2, track gate.** Each helper writes its shortlist to `shared/daily/DATE-gate-<track>.json` (list of `{"company", "domain", "email", "track", "contact"}`) and runs exactly:
  `python3 -I daily-outreach/company_gate.py --date DATE --candidates shared/daily/DATE-gate-<track>.json`
  Write briefs only for `PASS`. Claim companies in `shared/daily/DATE-claims.md` before research.
- **Step 3, final gate, all tracks, right before the first draft:**
  `python3 -I daily-outreach/company_gate.py --date DATE --candidates shared/daily/DATE-gate-final.json --final`
  Draft only `PASS` lines. Never draft past a gate that did not print a result. A dropped company is reported as "already contacted" or "already contacted on another track".

## 2. Research

**lead-researcher, consulting track**
- Every company must pass all targeting checks for `{{IDEAL_CUSTOMER}}`. Example: "SaaS or AI company, seed to Series A, round announced in the last 120 days with a source URL, no senior marketing lead, team of 5 to 50 from two public sources." A company that fails any check is dropped.
- **Source types (examples):** regional startup funding news sites, same-day press wires, accelerator batch and demo-day pages, founder-posted roles with an email (for example Hacker News "Who is hiring"), and careers pages or ATS boards for an optional open-role hook. Read each source only for items since its "last read" date in `shared/source-scorecard.md`, and work the scorecard's "Work these sources first" list in order.
- **Funding source link required** before any brief. A funding database counts only with a second source.
- Each brief opens with a **Targeting check** line: checks passed · stage · funding URL · date · country · open role URL (if any) · copy version · **Found via: <source> · <URL>**.
- Record the decision-maker's LinkedIn URL (`LinkedIn: <url> (<source>)` or `LinkedIn: not found`) and an accepted email with its source.
- Run the track gate, then write all briefs to `shared/daily/DATE-prospects.md`. Rank by market order, then by recency.

## 3. cmo writes the consulting emails
- Draft only for briefs with a complete Targeting check line.
- Give cmo `shared/daily/DATE-prospects.md`, the voice rules and the first-touch template in `shared/client-acquisition-os.md`.
- **First-email shape:** open with something specific the founder can check on their own public pages; one matched proof point from `shared/owner-background.md`; one line on what the owner sells; close with one specific question or a short-call ask. Word limit (for example 50 to 80). No price, no links, no free work.
- **Swap test:** if line 1 still works with another company's name, rewrite it. Don't reuse one story too often in a morning.
- If you run an A/B test, assign arms in the prospects file before drafting and log the arm on every draft line.
- cmo saves each draft to the address in the brief and writes `shared/daily/DATE-consulting-emails.md`.

## 3b. Product track (optional second offer)
Use this section if you sell a packaged product (`{{OFFER}}`) alongside services.
- Define one or two buyer segments with a **dated trigger** (example: "a founder who posted their first sales role in the last 30 days" or "a solo marketer who started 1 to 4 months ago"). Never pad a segment from another.
- Same shared checks as consulting: market, team size, LinkedIn URL, not contacted before (track gate), accepted email.
- Each brief opens with a check line naming the segment, trigger and its URL, and "Found via". Write briefs to `shared/daily/DATE-product-prospects.md`.
- **Email shape:** opening line on the trigger (a fact the reader can check), one line on what the company does, one paragraph on the offer (no price, no past-client claims), the credential line, then a yes/no question with a time frame. Keep a word limit.
- cmo writes `shared/daily/DATE-product-emails.md` with segment, arm (if testing) and account on each line.

## 4. Check the work (chief of staff)
Open each file and check that:
- each track hits its target or states a reason; no draft was made only to reach it
- no follow-up was drafted to a main-account contact; outreach follow-ups are in the right thread, for a due step, with no reply in the thread
- the final gate ran right before drafting and no `DROP` company was drafted (re-run it now on today's kept drafts)
- no draft breaks the no-free-work rule (search for every banned phrase)
- every email has a real, specific first line and no invented facts
- word limits, punctuation rules (for example no em dashes or semicolons) and the sign-off are respected
- no in-thread draft repeats what the thread already said
- every draft exists and has a To address matching an accepted email with a source
- no draft goes to a service inbox or a pattern-built address; no body has a redirect link
- **no thread holds more than one draft** (group today's drafts by thread ID)
- outreach-account drafts have the unsubscribe footer; main-account drafts don't
- open-loops were rebuilt and every A item has a nudge or a reason

If a check fails, send the helper back once with specific fixes. If it still fails, note it in the summary.

## 5. Log and summarise
- Append one row per company to `shared/outreach-log.md` (status `drafted`, track, account, Source and Source URL from "Found via").
- Append one row per consulting first touch to `shared/outreach-experiment.md`: date, company, copy version, hook pattern, signal type and age, proof point used, close (and arm), address type, contact role, market. The sweep fills sent date, bounce and reply later.
- Append one row per outreach company to `shared/outreach-sequence.md` with Account, Steps sent 0, Status `drafted`, LinkedIn `to do`, segment, country, email, subject and LinkedIn URL.
- CRM is updated in 0e the morning after the owner sends.
- Write `shared/daily/DATE.md`, short and scannable, replies first:
  - **Learning and questions** (only if there is something new)
  - **Open loops (act today)**
  - **Replies (act today):** company · person · gist · "Suggested reply in Gmail"
  - **LinkedIn:** one line pointing to the 07:00 page
  - **Unsent drafts**
  - **Sequence totals:** active · replied · bounced · closed · nurture
  - **Follow-ups (n)**, **Consulting (n)**, **Product (n)**: one line each, with account and "Draft ready"
  - **Find email manually**, **Check before sending**, **Problems**
  - **Shortfall** (last, only if a track is under target): count per track, sources worked, candidates checked, how many each check dropped

**Done means:** the daily file exists with every section; every draft passed section 4 or is listed under Problems; the logs have today's rows; the Gmail cache was written; company_gate.py printed a result for each shortlist and the final gate; no draft went to a company the final gate dropped.

## 6. Learning loop
Runs inside this run. The owner should never have to ask for it.
- **Every morning, after 0a:** for each new human reply, add one line to `shared/learning-log.md`: date, company, track, reply type, outcome, source, copy version and arm, signal age, and what that email did differently.
- **Source scorecard.** Rebuild `shared/source-scorecard.md` every morning, one row per source per track: drafts, sent, bounces, replies, positive, calls, proposals, paid, score, last read. Example score per 100 sent: paid 10, proposal 6, call 5, positive 3, neutral 1, bounce minus 1. Under 30 sends = "testing". Write a "Work these sources first" list: about 60% of effort to the top 3 sources, 30% to the rest, 10% to one new test source. The scorecard decides where to look, never who passes.
- **Every Friday:** ask pipeline for a message review (message-review skill) of the last 7 days, saved to `pipeline/reviews/message-review-DATE.md`.
- **The loop never changes copy or targeting rules on its own.** It writes the learning log, the scorecard, the review and questions. Any rule change it supports goes to `shared/questions-for-owner.md` under "Open" (date, question, why, 2 to 3 options, source file). Never ask the same question twice.
- **Scheduled reads:** each A/B test gets a read date in this section. Raise it on the day. Until a rule has 5 positive replies behind it, call every finding a hint.

## Writing structure: Minto Pyramid
All writing: answer first, then 2 to 4 non-overlapping supporting points, then the evidence. Longer pieces open with SCQA (Situation, Complication, Question, Answer). One idea per paragraph. For outreach, the hook is the main claim.

## Spelling style by country
UK and Ireland readers get UK business English ("Kind regards"). Everyone else, and unknown, gets US business English ("Best"). Decide from the company's or person's location. Never mix styles in one piece.
