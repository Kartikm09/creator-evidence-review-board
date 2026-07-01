# Workflow Map

Package: `creator-evidence-review-board`

Role: verification dashboard + human approval gate for creator question outputs.

```text
input/source
  -> agent/eval
  -> evidence
  -> synthesis/action
  -> verification dashboard
  -> human approval
```

## Upstream

- `personal-memory-goal-brain`: memory/proof becomes an operating brief.
- `ai-automation-service-dashboard`: operating brief becomes service scope and risk matrix.
- `creator-question-forge`: operating brief, service dashboard, and dossier become question arcs.

## This Repo

`creator-evidence-review-board` checks whether the question-plan artifact has source rows, source-probe questions, risk notes, limits, approval gates, and safe short-form draft boundaries.

## Downstream

- `content-credibility-radar`: deeper claim/source review.
- `approval-packet-publisher-kit`: public-review draft artifacts.
- Human approval packet before GitHub, LinkedIn, portfolio, clip, caption, or creator-use claims.

## Proof Artifact

- `docs/demo-output/evidence-review-board.md`
- `docs/demo-output/evidence-review-board.json`
- `docs/demo-output/weak-evidence-review-board.md`
- `docs/demo-output/weak-evidence-review-board.json`
