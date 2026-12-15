# /// script
# dependencies = ["jsonschema>=4.18"]
# ///
"""Run `uv run scripts/test_json_schema.py` after generating a2a.json."""

import json
import unittest

from pathlib import Path

from jsonschema import Draft202012Validator


class SchemaTest(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        path = root / 'specification/json/a2a.json'
        self.bundle = json.loads(path.read_text(encoding='utf-8'))
        Draft202012Validator.check_schema(self.bundle)

    def validator(self, name):
        return Draft202012Validator({**self.bundle, '$ref': f'#/$defs/{name}'})

    def test_part_content(self):
        part = self.validator('Part')
        part.validate({'data': None})
        part.validate({'text': 'hello', 'mediaType': 'text/plain'})
        self.assertFalse(part.is_valid({}))
        self.assertFalse(
            part.is_valid({'text': 'hello', 'url': 'https://example.org'})
        )

    def test_required_fields(self):
        request = self.validator('SendMessageRequest')
        message = {
            'messageId': 'm',
            'role': 'ROLE_USER',
            'parts': [{'text': 'hi'}],
        }
        request.validate({'message': message})
        self.assertFalse(request.is_valid({}))
        self.assertFalse(
            request.is_valid({'message': {**message, 'parts': []}})
        )
        del message['messageId']
        self.assertFalse(request.is_valid({'message': message}))

    def test_list_tasks(self):
        self.validator('ListTasksRequest').validate({})
        page = self.validator('ListTasksResponse')
        fields = {'nextPageToken': '', 'pageSize': 10, 'totalSize': 0}
        page.validate({**fields, 'tasks': []})
        self.assertFalse(page.is_valid(fields))


if __name__ == '__main__':
    unittest.main()
