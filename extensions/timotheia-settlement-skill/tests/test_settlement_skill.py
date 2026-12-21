#!/usr/bin/env python3
"""Reference test for the Timotheia Settlement Skill A2A extension proposal.

Validates the example artifacts against the normative JSON Schemas shipped
with this proposal:

  1. examples/agent-card-valid.json   -> its capabilities.extensions[0]
     entry MUST validate against schemas/agent-card-extension.json.
  2. examples/agent-card-invalid.json -> the same entry MUST FAIL
     validation (it is missing the required `uri` field).
  3. examples/escrow-offer.json       -> MUST validate against
     schemas/escrow-offer.json.
  4. examples/settlement-confirmation.json -> MUST validate against
     schemas/settlement-confirmation.json.
  5. Negative payload checks: an escrow offer on an unsupported chain, and
     a `released` confirmation without `releasedAt`, MUST FAIL validation.

Exit code is 0 only when every check behaves as expected; any unexpected
result exits non-zero and prints which check failed.

Run from anywhere: python3 extensions/timotheia-settlement-skill/tests/test_settlement_skill.py
Requires: jsonschema (pip install jsonschema)
"""

import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError:  # pragma: no cover
    print("ERROR: the 'jsonschema' package is required (pip install jsonschema)")
    sys.exit(2)

BASE = Path(__file__).resolve().parent.parent
SCHEMAS = BASE / "schemas"
EXAMPLES = BASE / "examples"


def load(path: Path):
    with path.open() as f:
        return json.load(f)


def check(name, fn, expect_valid):
    """Run one validation check.

    fn() must raise jsonschema.ValidationError when the artifact is invalid
    and return normally when it is valid. expect_valid states which outcome
    is correct for this check.
    """
    try:
        fn()
    except jsonschema.ValidationError as e:
        if expect_valid:
            print(f"FAIL: {name} — expected valid, got: {e.message}")
            return False
        print(f"PASS: {name} — rejected as expected ({e.message})")
        return True
    else:
        if expect_valid:
            print(f"PASS: {name}")
            return True
        print(f"FAIL: {name} — expected rejection, but validation passed")
        return False


def main():
    card_schema = load(SCHEMAS / "agent-card-extension.json")
    offer_schema = load(SCHEMAS / "escrow-offer.json")
    confirmation_schema = load(SCHEMAS / "settlement-confirmation.json")

    valid_card = load(EXAMPLES / "agent-card-valid.json")
    invalid_card = load(EXAMPLES / "agent-card-invalid.json")
    offer = load(EXAMPLES / "escrow-offer.json")
    confirmation = load(EXAMPLES / "settlement-confirmation.json")

    results = []

    results.append(check(
        "valid Agent Card extension entry validates",
        lambda: jsonschema.validate(
            valid_card["capabilities"]["extensions"][0], card_schema),
        expect_valid=True))

    results.append(check(
        "invalid Agent Card extension entry (missing uri) is rejected",
        lambda: jsonschema.validate(
            invalid_card["capabilities"]["extensions"][0], card_schema),
        expect_valid=False))

    results.append(check(
        "valid escrow-offer DataPart validates",
        lambda: jsonschema.validate(offer, offer_schema),
        expect_valid=True))

    results.append(check(
        "valid settlement-confirmation DataPart validates",
        lambda: jsonschema.validate(confirmation, confirmation_schema),
        expect_valid=True))

    bad_chain_offer = dict(offer, chain="ethereum")
    results.append(check(
        "escrow offer on unsupported chain is rejected",
        lambda: jsonschema.validate(bad_chain_offer, offer_schema),
        expect_valid=False))

    released_without_time = {k: v for k, v in confirmation.items()
                             if k != "releasedAt"}
    results.append(check(
        "released confirmation without releasedAt is rejected",
        lambda: jsonschema.validate(released_without_time,
                                    confirmation_schema),
        expect_valid=False))

    passed = sum(results)
    print(f"\n{passed}/{len(results)} checks passed")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
