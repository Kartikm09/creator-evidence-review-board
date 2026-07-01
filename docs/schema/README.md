# Creator Evidence Review Board Schema

Input: question-plan JSON from `creator-question-forge`.

Required fields:

- `title`
- `question_arcs`
- `evidence_table`
- `approval_gates`

Recommended fields:

- `guest`
- `topic`
- `risk_review`
- `segment_plan`
- `short_form_angles`
- `limits`

Output: review-board Markdown and JSON with score, status, source summary, question-level readiness, short-form angle review, findings, approval gates, claim boundaries, and next actions.

The score is a local review-readiness rubric. It does not verify facts or certify public safety.
