# Smoke Test Record

Package: `creator-evidence-review-board`

Commands run:

```bash
python3 -B -m unittest discover -s tests
python3 -B -m creator_evidence_review_board --source fixtures/question-arc.json --out docs/demo-output/evidence-review-board.md --json-out docs/demo-output/evidence-review-board.json --min-score 85
python3 -B -m creator_evidence_review_board --print-schema
```

Expected failure gate run through a Python wrapper:

```bash
python3 -B - <<'PY'
from creator_evidence_review_board.review import main
code = main(['--source','fixtures/weak-question-arc.json','--out','docs/demo-output/weak-evidence-review-board.md','--json-out','docs/demo-output/weak-evidence-review-board.json','--min-score','85'])
print(f'exit_code={code}')
PY
```

Results:

- Unit tests: 3 passed.
- Source-backed question plan: `ready-for-human-review`, score `100`.
- Weak question plan: expected `exit_code=1`, `blocked-before-public-use`, score `9`.
