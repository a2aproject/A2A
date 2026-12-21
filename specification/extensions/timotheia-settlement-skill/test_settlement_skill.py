"""Reference tests for the Timotheia settlement skill extension."""

import copy
import json
import pathlib
import unittest

import validate


HERE = pathlib.Path(__file__).resolve().parent


def load_example() -> dict:
    return json.loads((HERE / 'agent-card.example.json').read_text())


def example_params() -> dict:
    card = load_example()
    return card['capabilities']['extensions'][0]['params']


class SettlementSkillTest(unittest.TestCase):
    def test_example_card_is_valid(self) -> None:
        self.assertEqual(validate.validate_agent_card(load_example()), [])

    def test_schema_and_example_share_uri(self) -> None:
        schema = json.loads((HERE / 'params.schema.json').read_text())
        expected = validate.EXTENSION_URI
        self.assertEqual(schema['$id'], expected + '/params.schema.json')

    def test_missing_extension_entry(self) -> None:
        card = load_example()
        card['capabilities']['extensions'] = []
        errors = validate.validate_agent_card(card)
        self.assertIn('extension entry is missing', errors)

    def test_rejects_wrong_provider_and_version(self) -> None:
        params = example_params()
        params['provider'] = 'other'
        params['version'] = '2'
        errors = validate.validate_params(params)
        self.assertIn('provider must be timotheia', errors)
        self.assertIn('version must be 1', errors)

    def test_rejects_chain_asset_mismatch(self) -> None:
        params = example_params()
        params['skills']['summarize-report']['asset'] = 'usdg'
        errors = validate.validate_params(params)
        self.assertTrue(
            any('asset is not accepted on chain base' in e for e in errors)
        )

    def test_rejects_bad_prices(self) -> None:
        for price in ['0', '-1', '1.1234567', '1e3', 10]:
            params = example_params()
            params['skills']['summarize-report']['price'] = price
            self.assertTrue(validate.validate_params(params), price)

    def test_rejects_unknown_block_and_extra_fields(self) -> None:
        params = example_params()
        skill = params['skills']['summarize-report']
        skill['block'] = 'magic'
        skill['extra'] = True
        errors = validate.validate_params(params)
        self.assertTrue(any('unknown block' in e for e in errors))
        self.assertTrue(any('unknown fields' in e for e in errors))

    def test_milestones_required_and_sum_to_10000(self) -> None:
        params = example_params()
        brief = params['skills']['write-brief']
        brief['milestones'][0]['shareBps'] = 2000
        errors = validate.validate_params(params)
        self.assertTrue(any('must sum to 10000' in e for e in errors))
        del brief['milestones']
        errors = validate.validate_params(params)
        self.assertTrue(any('needs at least 2 milestones' in e for e in errors))

    def test_milestones_only_for_milestone_block(self) -> None:
        params = example_params()
        params['skills']['summarize-report']['milestones'] = [
            {'shareBps': 5000},
            {'shareBps': 5000},
        ]
        errors = validate.validate_params(params)
        self.assertTrue(
            any('only allowed with milestones' in e for e in errors)
        )

    def test_rejects_expiry_and_api_base(self) -> None:
        params = example_params()
        params['expiryHours'] = 1
        params['apiBase'] = 'http://example.com'
        params['skills']['summarize-report']['expiryHours'] = 721
        errors = validate.validate_params(params)
        self.assertIn('apiBase must be an https URL', errors)
        self.assertTrue(any('expiryHours' in e for e in errors))

    def test_rejects_skill_missing_from_card(self) -> None:
        card = load_example()
        card['skills'] = [s for s in card['skills'] if s['id'] != 'write-brief']
        errors = validate.validate_agent_card(card)
        self.assertIn('skills[write-brief] is not declared in skills', errors)

    def test_accepts_minimal_params(self) -> None:
        params = example_params()
        params = copy.deepcopy(params)
        params['skills'] = {
            'summarize-report': {
                'chain': 'solana',
                'asset': 'usdc',
                'price': '1',
                'block': 'optimistic',
            }
        }
        self.assertEqual(validate.validate_params(params), [])


if __name__ == '__main__':
    unittest.main()
