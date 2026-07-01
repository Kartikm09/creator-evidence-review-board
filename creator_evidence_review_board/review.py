from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


INPUT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "required": ["title", "question_arcs", "evidence_table", "approval_gates"],
    "properties": {
        "title": {"type": "string"},
        "guest": {"type": "string"},
        "topic": {"type": "string"},
        "question_arcs": {"type": "array"},
        "evidence_table": {"type": "array"},
        "risk_review": {"type": "array"},
        "segment_plan": {"type": "array"},
        "short_form_angles": {"type": "array"},
        "approval_gates": {"type": "array"},
        "limits": {"type": "array"},
    },
}


RISKY_PUBLIC_TERMS = (
    "viral",
    "certain-outcome",
    "growth",
    "income",
    "client",
    "buyer",
    "scrape",
    "private",
    "post automatically",
    "auto-post",
    "fact-check automatically",
)


SOURCE_TERMS = ("source", "evidence", "proof", "claim", "supports", "checklist")


@dataclass
class Finding:
    area: str
    severity: str
    message: str
    action: str


@dataclass
class ReviewResult:
    title: str
    guest: str
    topic: str
    generated_at: str
    score: int
    status: str
    workflow_role: str
    source_summary: dict[str, Any]
    question_reviews: list[dict[str, Any]]
    short_form_reviews: list[dict[str, Any]]
    findings: list[Finding] = field(default_factory=list)
    approval_gates: list[str] = field(default_factory=list)
    next_actions: list[str] = field(default_factory=list)
    claim_boundaries: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "guest": self.guest,
            "topic": self.topic,
            "generated_at": self.generated_at,
            "score": self.score,
            "status": self.status,
            "workflow_role": self.workflow_role,
            "source_summary": self.source_summary,
            "question_reviews": self.question_reviews,
            "short_form_reviews": self.short_form_reviews,
            "findings": [finding.__dict__ for finding in self.findings],
            "approval_gates": self.approval_gates,
            "next_actions": self.next_actions,
            "claim_boundaries": self.claim_boundaries,
        }


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("source JSON must be an object")
    return data


def text_has_any(text: str, terms: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(term in lowered for term in terms)


def review_questions(arcs: list[dict[str, Any]], evidence_count: int) -> list[dict[str, Any]]:
    reviews: list[dict[str, Any]] = []
    for arc in arcs:
        arc_name = str(arc.get("arc", "untitled arc"))
        intent = str(arc.get("intent", ""))
        questions = arc.get("questions", [])
        if not isinstance(questions, list):
            questions = []
        for question in questions:
            question_text = str(question)
            asks_for_source = text_has_any(question_text, SOURCE_TERMS)
            risky_public_claim = text_has_any(question_text, RISKY_PUBLIC_TERMS)
            if evidence_count == 0:
                readiness = "blocked-no-evidence"
            elif asks_for_source:
                readiness = "strong-source-probe"
            elif risky_public_claim:
                readiness = "needs-extra-approval"
            else:
                readiness = "review-ready"
            reviews.append(
                {
                    "arc": arc_name,
                    "intent": intent,
                    "question": question_text,
                    "readiness": readiness,
                    "source_prompt": asks_for_source,
                    "risky_public_claim_language": risky_public_claim,
                }
            )
    return reviews


def review_short_form(angles: list[Any], evidence_count: int) -> list[dict[str, Any]]:
    reviews: list[dict[str, Any]] = []
    for angle in angles:
        text = str(angle)
        risky = text_has_any(text, RISKY_PUBLIC_TERMS)
        status = "needs-human-caption-approval" if risky or evidence_count == 0 else "draft-only-review-ready"
        reviews.append(
            {
                "angle": text,
                "status": status,
                "requires_source_table": True,
                "risky_public_claim_language": risky,
            }
        )
    return reviews


def build_review(data: dict[str, Any], min_score: int) -> ReviewResult:
    evidence = data.get("evidence_table", [])
    arcs = data.get("question_arcs", [])
    risks = data.get("risk_review", [])
    gates = data.get("approval_gates", [])
    limits = data.get("limits", [])
    short_angles = data.get("short_form_angles", [])

    evidence = evidence if isinstance(evidence, list) else []
    arcs = arcs if isinstance(arcs, list) else []
    risks = risks if isinstance(risks, list) else []
    gates = gates if isinstance(gates, list) else []
    limits = limits if isinstance(limits, list) else []
    short_angles = short_angles if isinstance(short_angles, list) else []

    findings: list[Finding] = []
    score = 100

    if not evidence:
        score -= 35
        findings.append(
            Finding(
                "evidence",
                "critical",
                "No evidence table was supplied.",
                "Add source rows before moving questions into public review.",
            )
        )

    if not arcs:
        score -= 25
        findings.append(
            Finding(
                "questions",
                "critical",
                "No question arcs were supplied.",
                "Generate or provide question arcs before review.",
            )
        )

    if not gates:
        score -= 20
        findings.append(
            Finding(
                "approval",
                "critical",
                "No human approval gates were supplied.",
                "Add approval gates for publishing, clipping, captions, and public claims.",
            )
        )

    if not risks:
        score -= 10
        findings.append(
            Finding(
                "risk",
                "warning",
                "No risk review was supplied.",
                "Add platform, privacy, AI, and public-claim risk notes.",
            )
        )

    if not limits:
        score -= 10
        findings.append(
            Finding(
                "limits",
                "warning",
                "No limits were supplied.",
                "Add limits explaining what the tool does not verify or automate.",
            )
        )

    question_reviews = review_questions(arcs, len(evidence))
    source_probe_count = sum(1 for item in question_reviews if item["source_prompt"])
    risky_question_count = sum(1 for item in question_reviews if item["risky_public_claim_language"])

    if question_reviews and source_probe_count == 0:
        score -= 8
        findings.append(
            Finding(
                "questions",
                "warning",
                "No questions directly ask for sources, evidence, proof, or claim support.",
                "Add at least one source-probe question before public use.",
            )
        )

    if risky_question_count:
        score -= min(12, risky_question_count * 3)
        findings.append(
            Finding(
                "questions",
                "warning",
                "Some question wording touches risky public-claim terms.",
                "Review wording before publishing, clipping, or captioning.",
            )
        )

    short_form_reviews = review_short_form(short_angles, len(evidence))
    risky_angle_count = sum(1 for item in short_form_reviews if item["risky_public_claim_language"])
    if risky_angle_count:
        score -= min(10, risky_angle_count * 2)
        findings.append(
            Finding(
                "short_form",
                "warning",
                "Some short-form angles contain risky public-claim terms.",
                "Keep angles as drafts until evidence and wording are approved.",
            )
        )

    score = max(0, min(100, score))
    has_critical = any(finding.severity == "critical" for finding in findings)
    status = "ready-for-human-review" if score >= min_score and not has_critical else "blocked-before-public-use"

    next_actions = [
        "Review every question against the source table before recording or publishing.",
        "Keep short-form angles as drafts until exact captions are approved.",
        "Route any public claims through content credibility review before posting.",
    ]
    if status != "ready-for-human-review":
        next_actions.insert(0, "Fix critical findings before using this question set publicly.")

    return ReviewResult(
        title=str(data.get("title", "Untitled Creator Review")),
        guest=str(data.get("guest", "Unknown guest")),
        topic=str(data.get("topic", "Unknown topic")),
        generated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        score=score,
        status=status,
        workflow_role="creator question output -> evidence review board -> approval packet -> human approval",
        source_summary={
            "evidence_rows": len(evidence),
            "question_arcs": len(arcs),
            "questions": len(question_reviews),
            "source_probe_questions": source_probe_count,
            "risk_rows": len(risks),
            "short_form_angles": len(short_form_reviews),
        },
        question_reviews=question_reviews,
        short_form_reviews=short_form_reviews,
        findings=findings,
        approval_gates=[str(item) for item in gates],
        next_actions=next_actions,
        claim_boundaries=[
            "Fixture-based review only unless a human approves real guest/source data.",
            "Does not verify facts automatically.",
            "Does not scrape, post, schedule, contact guests, or call remote APIs.",
            "Human approval required before public questions, clips, captions, LinkedIn posts, or GitHub claims.",
        ],
    )


def render_markdown(result: ReviewResult) -> str:
    data = result.to_dict()
    lines = [
        f"# {result.title} - Evidence Review Board",
        "",
        f"Generated: {result.generated_at}",
        f"Guest: {result.guest}",
        f"Topic: {result.topic}",
        f"Status: `{result.status}`",
        f"Score: `{result.score}`",
        f"Workflow role: {result.workflow_role}",
        "",
        "## Source Summary",
        "",
    ]
    for key, value in data["source_summary"].items():
        lines.append(f"- {key.replace('_', ' ')}: {value}")

    lines.extend(["", "## Findings", ""])
    if result.findings:
        for finding in result.findings:
            lines.append(f"- {finding.severity.upper()} / {finding.area}: {finding.message} Action: {finding.action}")
    else:
        lines.append("- No blocking findings. Human approval is still required.")

    lines.extend(["", "## Question Review", ""])
    for item in result.question_reviews:
        lines.append(f"- {item['arc']} | {item['readiness']} | {item['question']}")

    lines.extend(["", "## Short-Form Review", ""])
    if result.short_form_reviews:
        for item in result.short_form_reviews:
            lines.append(f"- {item['status']} | {item['angle']}")
    else:
        lines.append("- No short-form angles supplied.")

    lines.extend(["", "## Approval Gates", ""])
    if result.approval_gates:
        for gate in result.approval_gates:
            lines.append(f"- {gate}")
    else:
        lines.append("- Missing approval gates.")

    lines.extend(["", "## Claim Boundaries", ""])
    for boundary in result.claim_boundaries:
        lines.append(f"- {boundary}")

    lines.extend(["", "## Next Actions", ""])
    for action in result.next_actions:
        lines.append(f"- {action}")

    return "\n".join(lines) + "\n"


def write_outputs(result: ReviewResult, out_path: Path | None, json_out_path: Path | None) -> None:
    if out_path:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(render_markdown(result), encoding="utf-8")
    if json_out_path:
        json_out_path.parent.mkdir(parents=True, exist_ok=True)
        json_out_path.write_text(json.dumps(result.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Review creator question plans for evidence and approval readiness.")
    parser.add_argument("--source", type=Path, help="Question-plan JSON from creator-question-forge.")
    parser.add_argument("--out", type=Path, help="Markdown review-board output path.")
    parser.add_argument("--json-out", type=Path, help="JSON review-board output path.")
    parser.add_argument("--min-score", type=int, default=85, help="Minimum score required for ready-for-human-review.")
    parser.add_argument("--print-schema", action="store_true", help="Print the expected input schema.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.print_schema:
        print(json.dumps(INPUT_SCHEMA, indent=2, sort_keys=True))
        return 0
    if not args.source:
        raise SystemExit("--source is required unless --print-schema is used")
    result = build_review(load_json(args.source), args.min_score)
    write_outputs(result, args.out, args.json_out)
    if not args.out and not args.json_out:
        print(render_markdown(result))
    return 0 if result.status == "ready-for-human-review" else 1
