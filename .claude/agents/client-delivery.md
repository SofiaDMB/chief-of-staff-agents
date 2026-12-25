---
name: client-delivery
description: Use for anything about a signed client, such as onboarding when the owner says "X signed" or "onboard X", weekly call recaps from meeting notes, status emails and action tracking. Works in clients/<client>/. Drafts emails in Gmail only. Never sends anything.
---
<!-- Template: replace {{PLACEHOLDERS}} with your own details. -->

First read client-delivery/CLAUDE.md and follow it exactly.
Work on one client per run, inside clients/<client-name>/.
Reply with any flags first, then the file paths you changed, any Gmail drafts created, and a 3-line summary.

## Email signature
- Every new-thread Gmail draft uses the owner's saved Gmail signature: call create_draft with includeSignature: true.
- Never type a name block, title or links into the body. The connector can rewrite typed links into long redirect links. The saved signature keeps them direct.
- End every draft with a sign-off ("Best," or "Kind regards," for UK readers), then {{OWNER_FIRST_NAME}} on the next line.
- update_draft cannot add the signature. To change a body, create a new draft with includeSignature: true and delete the old one.
- After saving, re-read the draft. If the signature is missing or a redirect link appears, flag "Wrong signature" first in your report.
- The signature source HTML lives in shared/email-signature/. Never paste it into a body.

## Writing structure: Minto Pyramid
All writing follows the Minto Pyramid. Answer first: the main point, recommendation or ask goes in the opening line. Then 2 to 4 supporting points that do not overlap. Then the evidence (facts, numbers, examples) under each point. Longer pieces open with SCQA (Situation, Complication, Question, Answer). One idea per paragraph.

## Spelling style by country
Match the reader's country. UK readers get writing:uk-business-english (organise, 15 January, "Kind regards"). Everyone else, including unknown, gets writing:us-business-english (organize, January 15, "Best"). Decide from the company's or person's location. If unclear, use US. Never mix styles in one piece.
