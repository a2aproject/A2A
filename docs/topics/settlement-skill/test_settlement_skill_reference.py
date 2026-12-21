"""Reference tests for the settlement skill extension proposal.

These tests sketch the conformance rules in
``docs/topics/settlement-skill-extension.md`` using only the Python
standard library. Run them from the repository root with:

    python3 -m unittest discover -s docs/topics/settlement-skill -v
"""

import unittest

EXTENSION_URI = 'https://a2a-protocol.org/extensions/settlement-skill/v1'
METADATA_KEY = EXTENSION_URI + '/settlement'
MAX_TERMS_BYTES = 2000
STATUSES = frozenset(
    {
        'proposed',
        'accepted',
        'funded',
        'released',
        'refunded',
        'disputed',
        'expired',
    }
)
TRANSITIONS = {
    'proposed': frozenset({'accepted', 'expired'}),
    'accepted': frozenset({'funded', 'expired'}),
    'funded': frozenset({'released', 'refunded', 'disputed'}),
    'disputed': frozenset({'released', 'refunded'}),
    'released': frozenset(),
    'refunded': frozenset(),
    'expired': frozenset(),
}


def valid_currency(currency):
    """Return whether a currency code has the proposed shape."""
    if not isinstance(currency, str):
        return False
    if not 2 <= len(currency) <= 10:
        return False
    if not currency[0].isascii() or not currency[0].isupper():
        return False
    return all(
        char.isascii() and (char.isupper() or char.isdigit())
        for char in currency
    )


def validate_settlement(settlement):
    """Return a list of validation errors; empty means valid."""
    errors = []
    if not isinstance(settlement, dict):
        return ['settlement must be an object']
    payer = settlement.get('payer')
    payee = settlement.get('payee')
    if not isinstance(payer, str) or not payer.strip():
        errors.append('payer must be a non-empty string')
    if not isinstance(payee, str) or not payee.strip():
        errors.append('payee must be a non-empty string')
    if (
        isinstance(payer, str)
        and isinstance(payee, str)
        and payer.strip()
        and payer.strip() == payee.strip()
    ):
        errors.append('payer and payee must be different parties')
    amount = settlement.get('amountMinor')
    if not isinstance(amount, int) or isinstance(amount, bool):
        errors.append('amountMinor must be an integer')
    elif amount <= 0:
        errors.append('amountMinor must be greater than zero')
    if not valid_currency(settlement.get('currency')):
        errors.append('currency must be an uppercase currency code')
    deadline = settlement.get('deadlineUnix')
    if not isinstance(deadline, int) or isinstance(deadline, bool):
        errors.append('deadlineUnix must be an integer')
    elif deadline <= 0:
        errors.append('deadlineUnix must be greater than zero')
    terms = settlement.get('terms')
    if not isinstance(terms, str) or not terms.strip():
        errors.append('terms must be a non-empty string')
    elif len(terms.encode('utf-8')) > MAX_TERMS_BYTES:
        errors.append('terms must be at most 2000 bytes')
    if settlement.get('status') not in STATUSES:
        errors.append('status must be a known settlement status')
    reference = settlement.get('reference')
    if reference is not None and not isinstance(reference, str):
        errors.append('reference must be a string when present')
    return errors


def valid_transition(current, next_status):
    """Return whether a lifecycle transition is allowed."""
    return next_status in TRANSITIONS.get(current, frozenset())


def activated_extensions(header_value):
    """Parse an A2A-Extensions header value into a set of URIs."""
    if not header_value:
        return set()
    return {part.strip() for part in header_value.split(',') if part.strip()}


def card_declares_settlement(card):
    """Return whether an Agent Card declares this extension and skill."""
    capabilities = card.get('capabilities') or {}
    extensions = capabilities.get('extensions') or []
    declared = any(
        isinstance(item, dict) and item.get('uri') == EXTENSION_URI
        for item in extensions
    )
    skills = card.get('skills') or []
    skilled = any(
        isinstance(item, dict) and item.get('id') == 'settlement'
        for item in skills
    )
    return declared and skilled


def example_settlement():
    """Return the example settlement object from the proposal."""
    return {
        'payer': 'client-agent',
        'payee': 'research-agent',
        'amountMinor': 1500000,
        'currency': 'USDC',
        'deadlineUnix': 1800000000,
        'terms': 'Pay on delivery of the report.',
        'status': 'proposed',
    }


class SettlementValidationTest(unittest.TestCase):
    """The settlement object validation rules."""

    def test_example_from_proposal_is_valid(self):
        self.assertEqual(validate_settlement(example_settlement()), [])

    def test_unknown_fields_are_ignored(self):
        settlement = example_settlement()
        settlement['futureField'] = {'anything': True}
        self.assertEqual(validate_settlement(settlement), [])

    def test_same_party_is_rejected(self):
        settlement = example_settlement()
        settlement['payee'] = settlement['payer']
        self.assertTrue(validate_settlement(settlement))

    def test_zero_and_float_amounts_are_rejected(self):
        for amount in (0, -5, 1.5, '1500000', True):
            settlement = example_settlement()
            settlement['amountMinor'] = amount
            self.assertTrue(validate_settlement(settlement), amount)

    def test_currency_shape(self):
        for currency in ('USDC', 'USDG', 'ETH', 'A1'):
            settlement = example_settlement()
            settlement['currency'] = currency
            self.assertEqual(validate_settlement(settlement), [], currency)
        for currency in ('usdc', 'U', '1USD', 'US DC', 'TOOLONGCODE1'):
            settlement = example_settlement()
            settlement['currency'] = currency
            self.assertTrue(validate_settlement(settlement), currency)

    def test_empty_and_oversized_terms_are_rejected(self):
        settlement = example_settlement()
        settlement['terms'] = '   '
        self.assertTrue(validate_settlement(settlement))
        settlement = example_settlement()
        settlement['terms'] = 'x' * (MAX_TERMS_BYTES + 1)
        self.assertTrue(validate_settlement(settlement))

    def test_unknown_status_is_rejected(self):
        settlement = example_settlement()
        settlement['status'] = 'paid'
        self.assertTrue(validate_settlement(settlement))


class SettlementLifecycleTest(unittest.TestCase):
    """The settlement lifecycle state machine."""

    def test_happy_path_transitions(self):
        path = ['proposed', 'accepted', 'funded', 'released']
        for current, next_status in zip(path, path[1:], strict=False):
            self.assertTrue(valid_transition(current, next_status))

    def test_release_requires_funding_first(self):
        self.assertFalse(valid_transition('proposed', 'released'))
        self.assertFalse(valid_transition('accepted', 'released'))

    def test_terminal_statuses_have_no_transitions(self):
        for status in ('released', 'refunded', 'expired'):
            for next_status in STATUSES:
                self.assertFalse(valid_transition(status, next_status))

    def test_dispute_can_release_or_refund(self):
        self.assertTrue(valid_transition('funded', 'disputed'))
        self.assertTrue(valid_transition('disputed', 'released'))
        self.assertTrue(valid_transition('disputed', 'refunded'))


class SettlementDiscoveryTest(unittest.TestCase):
    """Agent Card declaration and activation negotiation."""

    def test_card_from_proposal_declares_settlement(self):
        card = {
            'capabilities': {
                'extensions': [{'uri': EXTENSION_URI, 'required': False}]
            },
            'skills': [{'id': 'settlement', 'tags': ['payments']}],
        }
        self.assertTrue(card_declares_settlement(card))

    def test_card_without_skill_does_not_declare_settlement(self):
        card = {
            'capabilities': {'extensions': [{'uri': EXTENSION_URI}]},
            'skills': [{'id': 'research'}],
        }
        self.assertFalse(card_declares_settlement(card))

    def test_activation_header_parsing(self):
        header = EXTENSION_URI + ', https://example.com/ext/other/v1'
        self.assertIn(EXTENSION_URI, activated_extensions(header))
        self.assertEqual(activated_extensions(''), set())
        self.assertEqual(activated_extensions(None), set())

    def test_metadata_key_is_extension_uri_plus_settlement(self):
        self.assertTrue(METADATA_KEY.startswith(EXTENSION_URI + '/'))
        self.assertTrue(METADATA_KEY.endswith('/settlement'))


if __name__ == '__main__':
    unittest.main()
