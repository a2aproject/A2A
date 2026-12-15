"""Regression tests for the consolidated documentation export."""

import io
import unittest

from unittest.mock import patch

from render_llms_tables import main


def render(source: str) -> str:
    output = io.StringIO()
    with patch('sys.stdin', io.StringIO(source)), patch('sys.stdout', output):
        main()
    return output.getvalue()


class RenderTablesTest(unittest.TestCase):
    def test_proto_tables(self):
        for call, expected in [
            ('proto_to_table("Message")', 'messageId'),
            ('proto_enum_to_table("Role")', 'ROLE_USER'),
            ('proto_service_to_table("A2AService")', 'SendMessage'),
        ]:
            with self.subTest(call=call):
                self.assertIn(expected, render('{{ ' + call + ' }}\n'))

    def test_preserves_examples_and_other_expressions(self):
        source = (
            '```markdown\n{{ proto_to_table("Message") }}\n```\n'
            '{{ unrelated() }}\n'
        )
        self.assertEqual(render(source), source)

    def test_missing_type_fails_export(self):
        with self.assertRaisesRegex(ValueError, 'MissingType'):
            render('{{ proto_to_table("MissingType") }}\n')
