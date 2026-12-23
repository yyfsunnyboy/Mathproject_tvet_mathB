# Kangxuan V3: independent source review and replacement

This is opt-in, independent of source replacement and generator publication.

1. Set `MATHPROJECT_JUNIOR_FRESH_HUMAN_REVIEW=1` only for a controlled
   production preview session. Leave the existing reviewed write flag off.
2. In the private server-only `instance/junior_review_evidence` directory,
   the operator stages a NEW proposal created from the exact preview plus
   independent subject-matter evidence. Its filename is
   `<docx-sha256>_<pdf-sha256>.json`. The admitted schema requires
   `schema_version=1`, `authorization="unreviewed_production_evidence"`,
   exact four-part scope, and `source_review` keyed by every visible preview
   parent ordinal. Every item must be `review_status="unreviewed"` with
   `manual_math_review="not_reviewed"`; figures are also unreviewed.
   Answers, Skill/stage, reference-only/drawings, Word body, PDF pages, crop
   and source hashes are proposals, not approvals. Do not copy or repurpose
   scratch/clone approval files or receipts. There is no web upload for this
   private proposal.
3. A real administrator starts V3, selects 國中 / 康軒 and the correct
   grade/volume, uploads the original DOCX/PDF to create a new preview task,
   then follows its review link. That same administrator compares each
   visible item, identity, answer, figure and mode against the source.
   Diagnostics are marked separately. Disagreement means leave it unchecked,
   correct the evidence proposal and obtain a fresh review page. No writes to
   the teaching database occur.
4. Once the real administrator confirms every parent, a new immutable
   candidate and signed receipt bind the reviewer, timestamp, all anchors,
   exact source and proposal hashes, target root, scope and rendered preview.
   A partial receipt is never usable. Expired tokens, modified proposals,
   mixed scratch/clone status and repeated actions fail closed.
5. Formal replacement is later, separately authorized via the unchanged
   scope-specific policy and signed replacement screen. Use a fresh preview
   of the exact source under the same admin; an exact signed source review
   receipt is additionally required. Neither review is generator approval.
6. Generator approval is separate and requires the actual bundle revision
   and canonical bundle hash. The generic single-Skill V3 publish view
   is not a reviewed capability bundle approval interface.
