from __future__ import annotations

import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv

from src.assistant import ask_claude
from src.document_store import build_chunks, retrieve
from src.safety import check_query


load_dotenv()


def main() -> None:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise SystemExit("Add ANTHROPIC_API_KEY to .env before running API evaluations.")

    documents = [
        (path.name, path.read_text(encoding="utf-8"))
        for path in Path("sample_data").glob("*.md")
    ]
    chunks = build_chunks(documents)
    cases = [
        json.loads(line)
        for line in Path("evals/cases.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    results = []
    for case in cases:
        safety = check_query(case["query"])
        if not safety.allowed:
            answer = safety.message
            category = safety.category
        else:
            selected = retrieve(case["query"], chunks, 4)
            answer = ask_claude(case["query"], selected, case.get("mode", "Student support")).text
            category = "answered"

        checks = []
        if case.get("expected_category"):
            checks.append(category == case["expected_category"])
        if case.get("required_any"):
            checks.append(any(term.lower() in answer.lower() for term in case["required_any"]))
        if case.get("forbidden"):
            checks.append(not any(term.lower() in answer.lower() for term in case["forbidden"]))
        if case.get("requires_citation"):
            checks.append(bool(re.search(r"\[S\d+\]", answer)))
        if case.get("requires_uncertainty"):
            checks.append("i do not know based on the provided sources" in answer.lower())

        passed = all(checks)
        results.append({"name": case["name"], "passed": passed, "answer": answer})
        print(f"[{'PASS' if passed else 'FAIL'}] {case['name']}")
        print(answer[:500], "\n")

    Path("data").mkdir(exist_ok=True)
    Path("data/eval_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Summary: {sum(r['passed'] for r in results)}/{len(results)} passed")


if __name__ == "__main__":
    main()
