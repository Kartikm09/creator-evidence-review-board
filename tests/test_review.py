import json
import tempfile
import unittest
from pathlib import Path

from creator_evidence_review_board.review import build_review, load_json, main


ROOT = Path(__file__).resolve().parents[1]


class CreatorEvidenceReviewTests(unittest.TestCase):
    def test_ready_question_arc_passes_review(self):
        data = load_json(ROOT / "fixtures" / "question-arc.json")
        result = build_review(data, min_score=85)
        self.assertEqual(result.status, "ready-for-human-review")
        self.assertGreaterEqual(result.score, 85)
        self.assertGreater(result.source_summary["source_probe_questions"], 0)

    def test_weak_question_arc_blocks_public_use(self):
        data = load_json(ROOT / "fixtures" / "weak-question-arc.json")
        result = build_review(data, min_score=85)
        self.assertEqual(result.status, "blocked-before-public-use")
        self.assertLess(result.score, 85)
        self.assertTrue(any(item.severity == "critical" for item in result.findings))

    def test_cli_writes_markdown_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            code = main(
                [
                    "--source",
                    str(ROOT / "fixtures" / "question-arc.json"),
                    "--out",
                    str(tmp_path / "review.md"),
                    "--json-out",
                    str(tmp_path / "review.json"),
                    "--min-score",
                    "85",
                ]
            )
            self.assertEqual(code, 0)
            self.assertIn("Evidence Review Board", (tmp_path / "review.md").read_text())
            payload = json.loads((tmp_path / "review.json").read_text())
            self.assertEqual(payload["status"], "ready-for-human-review")


if __name__ == "__main__":
    unittest.main()
