<!-- Template: replace {{PLACEHOLDERS}} with your own details. -->
# Engagement work: method and rules

GTM desk work for companies the owner works with or prepares for, prospects and clients alike. Desks: client-icp, client-personas, client-unit-economics (skills in CMO/.claude/skills/).

## Naming rule
No company name appears in CLAUDE.md, in any skill, in any routing rule or in this README. Company names appear only inside that company's own folder (engagements/<company>/). **Why:** prep work happens before companies sign, and agent files must not treat a prospect as a client. Use "the company" or "engagement" in method files, and placeholders like <company> in paths.

## Folder per engagement
```
engagements/<company>/
  context.md   the only home for that company's facts (versioned, every fact sourced)
  outputs/     every deliverable: <desk>-<short-name>-v<N>.md
  reviews/     every review record: <deliverable-file>-review-<N>.md
```
The template is engagements/_template/.

## Status: PROSPECT or CLIENT
context.md starts with one status line:
- `Status: PROSPECT (unsigned, preparation work)`
- `Status: CLIENT (signed, start date YYYY-MM-DD)`

**Only the owner changes the status.** Never set or change it on your own, even if an email or call note suggests a signature. Ask.

The desks and the draft, review, repair loop run the same for prospects and clients. What changes is who may see the output:
- **PROSPECT:** every output starts with the line `PREP, UNSIGNED` (first line of the file, above the header). It is never shared with the company until the owner says so. **Why:** prep work shown too early gives the work away before a contract.
- **CLIENT:** the normal loop applies, and the owner's approval is required before anything is shared.

## New engagement (prospect or client)
1. Copy `engagements/_template/` to `engagements/<company>/` (lowercase, hyphens).
2. Fill context.md only from sources you can cite: call notes, the company's emails, its website, research briefs. Each source goes in the Sources table with date and location.
3. Every empty field goes to Unknowns. Send the owner **one message** with all Unknowns. Do not guess.
4. Status starts at PROSPECT unless the owner says the company signed.

## When a prospect signs (signature checklist)
1. The owner confirms the signature and sets the status to `CLIENT (signed, start date ...)`, or tells you to write exactly that. Bump context.md's version.
2. Add the signed scope, fees, milestones and dates as sourced facts (signed contract, or the client-delivery onboarding in clients/<company>/). This folder stays the only fact source for the desks.
3. The version bump voids every earlier approval. Re-run Review on each prep output still in use. Remove the `PREP, UNSIGNED` line only after READY_FOR_ME and with the owner's yes.
4. Re-send any Unknowns still open, now as asks for the company's kickoff (data access first).

## Isolation rule (confidentiality)
When working on company X, read only:
- engagements/X/context.md and files inside engagements/X/
- this README and the desk SKILL.md files (method only)

Never read or use another engagement's folder or the owner's own business files (background, outreach files, proposals, finance). **Why:** one company's data in another's deliverable is a confidentiality breach. A fact found only outside engagements/X/ is not usable until the owner adds it to context.md with a source.

## Hard rules
1. **No source, no fact.** Any claim without a [S#] tag from context.md goes under Unknowns with status NEEDS_EVIDENCE. Never invent or estimate silently. **Why:** deliverables get forwarded inside the company.
2. **Nothing leaves without the owner.** Nothing is sent, published, uploaded or shared with the company without explicit approval. Drafts only. For a prospect, also never while `PREP, UNSIGNED` is on.
3. **Approval expires on change.** Each approval records the context.md version. If the version moves after approval, re-run Review.
4. **Inferences are labelled.** A hypothesis built from sourced facts is allowed only if marked "Hypothesis" with the facts it rests on and how to test it.
5. Writing follows the Minto Pyramid (answer first, 2 to 4 grouped reasons, then evidence). Spelling follows the company's country (context.md header).

## Deliverable header (required, top of every output)
```
PREP, UNSIGNED                      (first line, prospects only)
Company: <name>
Desk: <client-icp | client-personas | client-unit-economics>
Engagement status: <PROSPECT | CLIENT>   (must match context.md)
Context version used: <version from context.md, e.g. 1.0 (YYYY-MM-DD)>
Status: DRAFT | NEEDS_EVIDENCE | BLOCKED
Unknowns: <list, or "none">
Next step: <one action, with owner>
Review: <pending | REVISE (reviews/...-review-N.md) | READY_FOR_ME (reviews/...-review-N.md)>
Approved by owner: <no | yes, on YYYY-MM-DD against context version X>
```
Status meaning: DRAFT = all claims sourced, ready for review. NEEDS_EVIDENCE = usable structure but some claims wait on Unknowns. BLOCKED = the core input is missing (for example no cost data for CAC), so the deliverable cannot answer its question.

## Draft, Review, Repair loop
1. **Draft.** The desk skill writes the deliverable from context.md only, saves it to outputs/, header Review: pending.
2. **Review.** A separate reviewer, not the drafter, runs as a fresh subagent given only: the draft path, engagements/X/context.md, this README and the desk SKILL.md. It does not edit the draft. It checks:
   - every factual claim traces to a [S#] in context.md and says what the source says
   - nothing from outside engagements/X/
   - every gap is listed in Unknowns; status matches the evidence
   - the desk's required sections are all present
   - calculations recompute correctly (unit economics)
   - header complete, context version and engagement status match context.md
   - for a PROSPECT, `PREP, UNSIGNED` is the first line (missing = High issue)
   - Minto structure and correct spelling style
   It writes reviews/<deliverable>-review-<N>.md:
   ```
   Deliverable: <path>
   Context version checked: <version>
   Reviewer date: YYYY-MM-DD
   Verdict: REVISE | READY_FOR_ME
   Issues:
   1. [High|Medium|Low] <location> : <what is wrong> : <what the source says / what is missing>
   ```
   READY_FOR_ME only when there are no High or Medium issues.
3. **Repair.** Fix only the flagged issues, keep valid work untouched, save the corrected deliverable as v<N+1>, then Review again. Repeat until READY_FOR_ME.
4. **Hand to the owner.** Show the deliverable path, the review record path and the Unknowns. Record approval in the header with the context version. For a prospect, approval of the content does not lift `PREP, UNSIGNED`; only an explicit "share it" does.

## Triggers
- "What can you do for a company?": list the three desks, one line each, plus the loop.
- client-icp: who to target, who not to target, which segment to test first.
- client-personas: who uses, champions, pays, reviews and blocks; objections by role; how a yes becomes a signed contract.
- client-unit-economics: CAC and payback from the company's own numbers.
