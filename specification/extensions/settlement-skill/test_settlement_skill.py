"""Reference tests for the proposed Settlement Skill extension."""

import copy
import json
import pathlib
import unittest

from validate_settlement_skill import (
    EXTENSION_URI,
    MODES,
    SettlementSkillError,
    validate_agent_card,
)

HERE = pathlib.Path(__file__).parent


def load_example():
    return json.loads((HERE / "agent-card.example.json").read_text())


def settlement_of(card):
    for ext in card["capabilities"]["extensions"]:
        if ext["uri"] == EXTENSION_URI:
            return ext["params"]["settlement"]
    raise AssertionError("extension not declared")


class SettlementSkillReferenceTests(unittest.TestCase):
    def test_example_agent_card_is_valid(self):
        settlement = validate_agent_card(load_example())
        self.assertEqual(
            settlement["modes"], ["arbiter", "milestone", "two-of-three"]
        )

    def test_schema_enum_matches_validator_modes(self):
        schema = json.loads(
            (HERE / "settlement-params.schema.json").read_text()
        )
        enum = schema["properties"]["settlement"]["properties"]["modes"][
            "items"
        ]["enum"]
        self.assertEqual(tuple(enum), MODES)

    def test_unknown_mode_is_rejected(self):
        card = load_example()
        settlement_of(card)["modes"] = ["send-and-hope"]
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)

    def test_milestone_shares_must_sum_to_10000(self):
        card = load_example()
        settlement_of(card)["milestones"][0]["shareBps"] = 3000
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)

    def test_two_of_three_requires_quorum(self):
        card = load_example()
        del settlement_of(card)["quorum"]
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)

    def test_arbiter_mode_requires_arbiter_block(self):
        card = load_example()
        del settlement_of(card)["arbiter"]
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)

    def test_non_positive_price_is_rejected(self):
        card = load_example()
        settlement_of(card)["price"]["amount"] = "0"
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)

    def test_missing_extension_declaration_is_rejected(self):
        card = load_example()
        card["capabilities"]["extensions"] = []
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)

    def test_missing_agent_card_field_is_rejected(self):
        card = copy.deepcopy(load_example())
        del card["skills"]
        with self.assertRaises(SettlementSkillError):
            validate_agent_card(card)


if __name__ == "__main__":
    unittest.main()
