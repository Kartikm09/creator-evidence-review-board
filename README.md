# Creator Evidence Review Board

Local CLI for reviewing `creator-question-forge` question-plan JSON before questions, clips, captions, or public claims move into a human approval packet.

## Workflow Chain

```text
intake/source capture
  -> research/eval agents
  -> evidence store
  -> automation/action generator
  -> verification dashboard
  -> human approval
```

## Agent-Tech Workflow Fit

- Workflow role: verification dashboard + human approval gate for creator question outputs.
- Upstream connection: `personal-memory-goal-brain` -> `ai-automation-service-dashboard` -> `creator-question-forge`.
- Downstream connection: `content-credibility-radar`, `approval-packet-publisher-kit`, portfolio/GitHub/LinkedIn approval packets.
- Proof artifact: Markdown and JSON review boards in `docs/demo-output/`.
- Test command: `python3 -B -m unittest discover -s tests`.
- LinkedIn story: "I added a review board that checks creator question plans for source rows, risky claims, and approval gates before anything becomes public."
- License / inspiration risk: original local implementation; no copied third-party code or assets.

## Quick Start

Run from this folder:

```bash
python3 -B -m creator_evidence_review_board --print-schema

python3 -B -m creator_evidence_review_board \
  --source fixtures/question-arc.json \
  --out docs/demo-output/evidence-review-board.md \
  --json-out docs/demo-output/evidence-review-board.json \
  --min-score 85

python3 -B -m creator_evidence_review_board \
  --source fixtures/weak-question-arc.json \
  --out docs/demo-output/weak-evidence-review-board.md \
  --json-out docs/demo-output/weak-evidence-review-board.json \
  --min-score 85

python3 -B -m unittest discover -s tests
```

Expected behavior:

- Source-backed fixture exits `0` with `status=ready-for-human-review`.
- Weak fixture exits `1` with `status=blocked-before-public-use`.
- Outputs are local review artifacts only. Nothing is posted, pushed, uploaded, scraped, scheduled, or sent to a remote service.

## Inputs

Primary input is a question-plan JSON object from `creator-question-forge`, including:

- `question_arcs`
- `evidence_table`
- `risk_review`
- `short_form_angles`
- `approval_gates`
- `limits`

The fixture `fixtures/question-arc.json` is copied from the Batch 05 `creator-question-forge` demo output.

Sample/example proof files are included in `docs/demo-output/` so the review board can be inspected without real guest data.

## Outputs

Each run can write:

- Markdown review board
- JSON review board

The review board includes:

- source summary
- score and status
- question-level readiness
- short-form angle review
- findings
- approval gates
- claim boundaries
- next actions

## Privacy And Safety

- Local JSON input only.
- No browser automation.
- No scraping.
- No posting or scheduling.
- No guest outreach.
- No external APIs or model calls.
- No API keys are required. Any future Kimi/NVIDIA use must read `NVIDIA_API_KEY` through backend/local-server code only.
- Human approval is required before public questions, clips, captions, LinkedIn posts, GitHub claims, or portfolio use.

## Limits

- Does not verify facts automatically.
- Does not judge guest truthfulness.
- Does not certify public safety.
- Score is a local rubric for review readiness, not a claim of correctness.
