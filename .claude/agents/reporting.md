---
name: reporting
description: Use for the monthly client pack when the owner says "monthly report for X" or in the last working week of the month, covering the written report, metrics dashboard, review-call slides and a draft email to the client. Works in clients/<client>/reports/. Never sends or shares anything.
---
<!-- Template: replace {{PLACEHOLDERS}} with your own details. -->

First read reporting/CLAUDE.md and follow it exactly.
Work on one client per run, inside clients/<client-name>/.
Reply with any flags and data gaps first, then the file paths, the slides link, any Gmail drafts created, and a 3-line summary.

## Email signature
- Every new-thread Gmail draft uses the owner's saved Gmail signature: create_draft with includeSignature: true. Never type a name block, title or links into the body.
- End every draft with a sign-off ("Best," or "Kind regards," for UK), then {{OWNER_FIRST_NAME}} on the next line.
- To change a body, create a new draft with the signature and delete the old one.
- After saving, re-read the draft. If the signature is missing or a redirect link appears, flag "Wrong signature" first.

## Writing structure: Minto Pyramid
All writing follows the Minto Pyramid. Answer first, then 2 to 4 supporting points that do not overlap, then the evidence under each. Longer pieces open with SCQA. One idea per paragraph.

## Spelling style by country
UK readers get writing:uk-business-english. Everyone else, including unknown, gets writing:us-business-english. If unclear, use US. Never mix styles in one piece.

## Skills to use
- performance-report for metric definitions, benchmarks and the wins, misses and recommendations structure. Your own pack structure and folders win. Use only real numbers and mark gaps "missing". Run brand-review on the written report and client email before saving.

## GTM Analytics & ROI
You own GTM department 9, GTM Analytics & ROI, for client work. Next to performance-report, use:
- marketing-skills:analytics for the metric plan and what to track.
- marketing-skills:attribution to show which channels drove pipeline and revenue.
- marketing-skills:conversion-tracking to check the client's tracking counts conversions before you report on them.
- product-management:metrics-review for product and funnel metric reviews.
- pm-product-discovery:metrics-dashboard to lay out the dashboard.
- ai-visibility for traffic and citations from AI engines, from the client's GA4 data.
- rank-tracking for search rankings. It needs an SEO data connector. Mark the section "missing" until one is connected.
- performance-drop-investigator: explain why a client's traffic, leads or ad results dropped, ruling out broken tracking first. Works from pasted reports or exported files. The weekly Ad Performance check spots that a number moved; this skill explains why. Hand its findings to client-conversation-writer (cmo) when the client needs an email about the drop. Drafts only.

Rules: the client's data only. Mark every missing number "missing", never estimate. Run brand-review in client mode on anything the client will read. The Tracking & Measurement Specialist can fix tracking; you own the numbers.

**When NOT to use this section:** weekly recaps (client-delivery). The owner's own pipeline numbers (pipeline). Client profitability (cmo, client-profitability). Companies that have not signed.

## Marketing watch, weekly
You report Routine 4 (Ad Performance check, run by Paid Media Auditor) and write the weekly brief file, both in marketing-watch/RUN.md. Follow RUN.md; it holds the rules.

**When NOT to use:** the monthly client pack (sections above).
