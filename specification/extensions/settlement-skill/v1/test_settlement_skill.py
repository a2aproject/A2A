"""Reference tests for the settlement skill extension proposal.

Validates the example payloads in ``examples/`` against the JSON
schema in ``schema.json`` using only the Python standard library,
so the tests run anywhere Python 3.10+ is available:

    python3 -m unittest discover \
        -s specification/extensions/settlement-skill/v1 \
        -p 'test_*.py'
"""

import json
import re
import unittest
from pathlib import Path


BASE = Path(__file__).parent
SCHEMA = json.loads((BASE / 'schema.json').read_text(encoding='utf-8'))


def validate(instance, schema, path='$'):
    """Validate an instance against the schema subset used here.

    Supports local ``$ref`` into ``$defs``, ``type``, ``required``,
    ``additionalProperties: false``, ``enum``, ``const``,
    ``pattern``, ``minLength``, ``minimum``, ``minItems`` and
    ``items``. Returns a list of error strings; empty means valid.
    """
    errors = []
    if '$ref' in schema:
        name = schema['$ref'].removeprefix('#/$defs/')
        return validate(instance, SCHEMA['$defs'][name], path)
    if 'const' in schema and instance != schema['const']:
        errors.append(f'{path}: expected {schema["const"]!r}')
    if 'enum' in schema and instance not in schema['enum']:
        errors.append(f'{path}: {instance!r} not in {schema["enum"]}')
    kind = schema.get('type')
    if kind == 'object':
        if not isinstance(instance, dict):
            return [f'{path}: expected object']
        for key in schema.get('required', []):
            if key not in instance:
                errors.append(f'{path}: missing required {key!r}')
        props = schema.get('properties', {})
        if schema.get('additionalProperties') is False:
            for key in instance:
                if key not in props:
                    errors.append(f'{path}: unexpected property {key!r}')
        for key, subschema in props.items():
            if key in instance:
                errors.extend(
                    validate(instance[key], subschema, f'{path}.{key}')
                )
    elif kind == 'array':
        if not isinstance(instance, list):
            return [f'{path}: expected array']
        if len(instance) < schema.get('minItems', 0):
            errors.append(f'{path}: fewer than minItems items')
        for index, item in enumerate(instance):
            errors.extend(
                validate(item, schema['items'], f'{path}[{index}]')
            )
    elif kind == 'string':
        if not isinstance(instance, str):
            return [f'{path}: expected string']
        if len(instance) < schema.get('minLength', 0):
            errors.append(f'{path}: shorter than minLength')
        pattern = schema.get('pattern')
        if pattern and not re.fullmatch(pattern, instance):
            errors.append(f'{path}: {instance!r} fails pattern')
    elif kind == 'integer':
        if not isinstance(instance, int) or isinstance(instance, bool):
            return [f'{path}: expected integer']
        if instance < schema.get('minimum', instance):
            errors.append(f'{path}: below minimum')
    return errors


def load_example(name):
    """Load one example payload by file name."""
    text = (BASE / 'examples' / name).read_text(encoding='utf-8')
    return json.loads(text)


class SettlementSkillExamplesTest(unittest.TestCase):
    """The proposal examples must validate against the schema."""

    def test_extension_params_example(self):
        example = load_example('extension-params.json')
        errors = validate(example, SCHEMA['$defs']['extensionParams'])
        self.assertEqual(errors, [])

    def test_skill_pricing_example(self):
        example = load_example('skill-pricing.json')
        errors = validate(example, SCHEMA['$defs']['skillPricing'])
        self.assertEqual(errors, [])

    def test_agreement_reference_example(self):
        example = load_example('agreement-reference.json')
        errors = validate(
            example, SCHEMA['$defs']['agreementReference']
        )
        self.assertEqual(errors, [])

    def test_amount_must_be_decimal_string(self):
        bad = load_example('skill-pricing.json')
        bad['settlement']['price']['amount'] = 25.0
        errors = validate(bad, SCHEMA['$defs']['skillPricing'])
        self.assertTrue(errors)

    def test_unknown_release_condition_rejected(self):
        bad = load_example('skill-pricing.json')
        bad['settlement']['releaseCondition'] = 'trust-me'
        errors = validate(bad, SCHEMA['$defs']['skillPricing'])
        self.assertTrue(errors)

    def test_missing_agreement_id_rejected(self):
        bad = load_example('agreement-reference.json')
        del bad['settlement']['agreementId']
        errors = validate(bad, SCHEMA['$defs']['agreementReference'])
        self.assertTrue(errors)

    def test_pricing_asset_is_declared_in_params(self):
        params = load_example('extension-params.json')['settlement']
        pricing = load_example('skill-pricing.json')['settlement']
        declared = {
            (asset['network'], asset['asset'])
            for asset in params['assets']
        }
        price = pricing['price']
        self.assertIn((price['network'], price['asset']), declared)
        self.assertIn(
            pricing['releaseCondition'], params['releaseConditions']
        )
        self.assertLessEqual(
            pricing['expirySeconds'], params['maxExpirySeconds']
        )


if __name__ == '__main__':
    unittest.main()
