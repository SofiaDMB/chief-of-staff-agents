# Chief of Staff agent system for Claude Code

A template for running a one-person consulting or marketing practice with Claude Code. A "chief of staff" agent plans the work, hands each task to a specialist helper, and checks the result before you see it. Everything it writes is a draft. Nothing is sent, posted or submitted without you.

## What is inside

| Part | Where | What it does |
|---|---|---|
| Chief of staff | `CLAUDE.md` | Routing, handoffs, rules, writing style, project structure |
| Helpers | `.claude/agents/` | cmo, lead-researcher, content-engine, pipeline, proposal, client-delivery, reporting, finance, pr, cpo, legal |
| Helper rules | `<helper>/CLAUDE.md` | Each helper's detailed instructions |
| Daily routines | `daily-outreach/`, `pipeline/linkedin-prospecting/`, `morning-brief/`, `marketing-watch/`, `pr/` | Unattended runs started by launchd (or cron), each with a `RUN.md` and a "Done means" list |
| Client folders | `CMO/engagements/_template/` | One folder per company, marked PROSPECT or CLIENT, so client facts never mix |
| Skills | `.claude/skills/` | message-review (why outreach gets replies) and deal-clinic (where open conversations stand) |
| Scripts | `tools/`, `daily-outreach/company_gate.py` | Draft-only email helper, email checker, one-company-one-offer gate |

## Guardrails built in

- **Drafts only.** Emails are saved as drafts; `settings.json` denies send, reply and forward.
- **Verified addresses.** Only a public-source or checker-verified address goes in To.
- **One company, one offer.** The company gate stops a second email to any company already contacted.
- **Ask before CRM changes.** Contacts and notes can sync; deals need your yes.
- **Learning loop.** Every reply is logged, a weekly review proposes changes, and open questions go to `shared/questions-for-owner.md`. Rules never change without your yes.
- **Answer first.** All writing follows the Minto Pyramid: main point, then reasons, then evidence.

## Set up

1. Copy this repo into your own working folder and open it with Claude Code.
2. Search for `{{` and replace every placeholder with your details (business name, offers, ideal customer, credential line, country, time zone).
3. Fill in `shared/owner-background.md` with your confirmed background and proof points. Helpers only use facts from this file.
4. Connect the tools you use (email, calendar, CRM, meeting notes) as MCP connectors. Set the environment variables listed at the top of each script.
5. Remove helpers you don't need (for example pr) from `CLAUDE.md` and `.claude/agents/`.
6. To run routines on a schedule, point a launchd or cron job at each `run.sh`. The labels use `com.example.*`; rename them.

## Optional add-ons

The setup works well with the 50 specialist agents from the open-source agency-agents repo (msitarzewski) and with marketing and product skill packs. Install them from their own sources under their own licenses. They are not copied here.

## Keep private

Do not commit client folders, logs, leads, CVs, finance details, brand files or `.env` files. The `.gitignore` covers the usual ones.
