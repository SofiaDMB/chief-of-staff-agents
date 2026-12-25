<!-- Template: replace {{PLACEHOLDERS}} with your own details. -->
# Marketing watch (4 weekly routines)

## Goal
Once a week, tell the owner what changed in the market around each watched company: competitors, search rankings, AI answers and ad results. Changes only, each with a source link and date, all in one "Marketing watch" section of the morning brief. Nothing changed means nothing to read.

**When NOT to use this file:** one-off competitor research or battle cards (lead-researcher), a full SEO audit (seo-audit skill), an AI-citation audit (AI Citation Strategist), a paid media audit (Paid Media Auditor), the monthly client pack (reporting). This file is the weekly diff.

**Unattended.** run.sh starts one headless run per routine per company. Never ask a question: decide, note the assumption in the log, carry on. `DATE` is today's date, `COMPANY` the company name, `FOLDER` its watch folder.

## Companies and folders
The list is `watchlist.md`. Add a company only when the owner names it.

| Company | FOLDER |
|---|---|
| {{BUSINESS_NAME}} (the owner's own business) | marketing-watch/{{BUSINESS_SLUG}}/ |
| any engagement | CMO/engagements/<company>/watch/ |

Each FOLDER holds `watch-config.md` (what to watch) and `log/` (one dated file per routine per run). Templates for a new company: `_template/`.

**Read only FOLDER, plus for an engagement its context.md.** Never read another company's folder or the owner's business files when the company is an engagement, and never put the owner's facts in an engagement's log. One company's data in another's log is a confidentiality breach.

## Rules for all four routines
- **Changes only.** Compare with the last log for that routine in `FOLDER/log/`. A finding is a change since then, with its source link and date seen. The first run writes a baseline and reports nothing.
- **Never change anything.** No edits to a site, ad, campaign, budget or CRM record. Read-only tools only.
- **Label the method.** Connector data is labelled with its source. Web-search data is labelled "manual check".
- **No guesses.** A check that could not run is one line in the log ("not checked: reason").
- Spelling follows the company's country; Minto order in every line (the change, then the number, then the link).

## Search data mode
`watch-config.md` sets `Search data: connector` or `Search data: manual`. Default is `manual`.

## Routine 1. Competitor Watch (owner: lead-researcher)
Up to 5 competitors named in watch-config.md. For each: new or changed offers, pricing changes, new pages (sitemap, blog, landing pages) and new ads (public ad libraries). Log: `log/DATE-competitors.md`, plus a page snapshot list (URL, title, price lines) for the next run to compare. No competitors named = log "no competitors named".

## Routine 2. SEO Monitor (owner: SEO Specialist)
Up to 20 keywords in watch-config.md. `connector`: rank tracking or Search Console positions, this week vs last week; report moves of 2+ positions and new or lost keywords. `manual`: web search each keyword and record the position in the top 20 or "not in top 20". Log: `log/DATE-seo.md`.

## Routine 3. AI Search Tracker (owner: AI Citation Strategist)
The fixed questions in watch-config.md. For each question and each AI engine: is the company named, and which competitors are named. Report only a flip or a new competitor. Unattended runs can't open every engine: record what is reachable, label "manual check", and mark the rest "not checked". Never guess an engine's answer. Log: `log/DATE-ai-search.md`.

## Routine 4. Ad Performance check (owner: Paid Media Auditor, reported by reporting)
Runs only if watch-config.md names a connected ad account with spend in the last 7 days. Otherwise log "skipped: no connected ad account with spend". Read-only. Report winners and losers by spend, cost per result and the 7-day vs previous 7-day trend. Log: `log/DATE-ads.md`.

## Brief output
After all routines for all companies, the last run writes `marketing-watch/briefs/DATE.md`:
```
## Marketing watch (week to DATE)
**<Company>**
- <change, number, method label> (<source link>, <date seen>)
```
Companies with no changes are left out. If nothing changed anywhere, the file holds the single line `No changes` so the morning brief drops the section.

## Done means
1. Every routine for every company in watchlist.md has a log file for DATE, or a "skipped" or "not checked" line with the reason.
2. Every finding has a source link and a date.
3. `briefs/DATE.md` exists.
4. Nothing outside the company's FOLDER and `marketing-watch/briefs/` was written.
