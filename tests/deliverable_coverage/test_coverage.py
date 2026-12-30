"""Opt-in client tests for the two-deliverable contract in vectors.json."""

import json
import unittest
from itertools import combinations, product
from pathlib import Path

VECTORS = json.loads(
    Path(__file__).with_name("vectors.json").read_text(encoding="utf-8")
)


def coverage(task, required, assignments, complete):
    """Evaluate a validated Task and external evidence for this exact snapshot."""
    if not required or complete is not True or not assignments:
        return "unclear"
    if task["status"]["state"] != "TASK_STATE_COMPLETED":
        return "unclear"
    artifacts = task.get("artifacts")
    if not isinstance(artifacts, list):
        return "unclear"
    ids = {item["artifactId"] for item in artifacts}
    if len(ids) != len(artifacts):
        return "unclear"
    allowed = set(required) | {"other"}
    for row in assignments:
        if row.keys() != ids or any(role not in allowed for role in row.values()):
            return "unclear"

    # Check a whole assignment before comparing conclusions across alternatives.
    results = {set(required).issubset(row.values()) for row in assignments}
    if len(results) != 1:
        return "unclear"
    return "covered" if True in results else "missing"


class DeliverableCoverage(unittest.TestCase):
    def test_vectors(self):
        for case in VECTORS["cases"]:
            with self.subTest(case=case["name"]):
                task = VECTORS["tasks"][case["task"]]
                actual = coverage(
                    task,
                    VECTORS["requiredRoles"],
                    case["assignments"],
                    case["complete"],
                )
                self.assertEqual(actual, case["expected"])

    def test_same_id_cannot_count_twice(self):
        task = VECTORS["tasks"]["one"]
        duplicate = dict(task, artifacts=task["artifacts"] * 2)
        rows = [{"a": "checklist"}]
        self.assertEqual(
            coverage(duplicate, VECTORS["requiredRoles"], rows, True), "unclear"
        )

    def test_two_artifact_families(self):
        # Independent oracle: with two IDs exactly two ordered pairs cover both.
        pairs = list(product(("checklist", "signoff", "other"), repeat=2))
        good = {("checklist", "signoff"), ("signoff", "checklist")}
        task = VECTORS["tasks"]["two"]
        for size in range(1, len(pairs) + 1):
            for family in combinations(pairs, size):
                hits = len(good.intersection(family))
                expected = "missing" if not hits else "unclear"
                if hits == size:
                    expected = "covered"
                rows = [{"a": a, "b": b} for a, b in family]
                with self.subTest(family=family):
                    self.assertEqual(
                        coverage(task, VECTORS["requiredRoles"], rows, True), expected
                    )
