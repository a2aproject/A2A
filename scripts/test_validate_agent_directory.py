#!/usr/bin/env python3
# Copyright 2026 The Linux Foundation
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Unit tests for validate_agent_directory.py and build_llms_full.sh."""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path
from unittest import mock
from urllib import robotparser


SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import validate_agent_directory  # noqa: E402


class TestFirstPartyAllowlist(unittest.TestCase):
    """Tests for is_first_party_url fail-closed checks."""

    def test_valid_first_party_urls(self) -> None:
        """Accept official a2a-protocol.org and a2aproject GitHub URLs."""
        valid = [
            'https://a2a-protocol.org/',
            'https://a2a-protocol.org/latest/topics/agent-directory/',
            'https://a2a-protocol.org/@scoped/path',
            'https://github.com/a2aproject/a2a-cli',
            'https://github.com/a2aproject/a2a-cli/blob/main/README.md',
            'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md',
            'https://raw.githubusercontent.com/a2aproject/a2a-cli/refs/heads/main/SKILL.md',
        ]
        for url in valid:
            with self.subTest(url=url):
                self.assertTrue(
                    validate_agent_directory.is_first_party_url(url)
                )

    def test_rejects_traversal_malformed_and_spoofing(self) -> None:
        """Reject traversal, bad ports, SHAs, issues/PRs, and spoofed hosts."""
        sha = 'a' * 40
        invalid = [
            'http://a2a-protocol.org/',
            'https://a2a-protocol.org.evil.com/',
            'https://a2a-protocol.org:8443/ard.json',
            'https://github.com:abc/a2aproject/repo',
            'https://github.com:99999/a2aproject/repo',
            'https://[bad',
            'https://:80/card.json',
            'https://a2a-protocol.org/foo bar',
            'https://a2a-protocol.org/foo\n' + 'bar',
            'https://github.com/other-org/a2a-cli',
            'https://github.com/a2aproject/A2A/issues/1',
            'https://github.com/a2aproject/A2A/ISSUES/1',
            'https://github.com/a2aproject/A2A/pull/1',
            'https://github.com/a2aproject/A2A/Pull/1',
            'https://github.com/a2aproject/A2A/Discussions/1',
            'https://github.com/a2aproject/A2A/wiki/Home',
            f'https://github.com/a2aproject/A2A/blob/{sha}/SKILL.md',
            f'https://github.com/a2aproject/A2A/raw/{sha}/SKILL.md',
            f'https://github.com/a2aproject/A2A/commit/{sha}',
            'https://github.com/a2aproject/A2A/tree/refs/pull/1/head/x',
            'https://github.com/a2aproject/a2a-cli;x/../other-org/repo',
            f'https://raw.githubusercontent.com/a2aproject/a2a-cli/{sha}/SKILL.md',
            'https://raw.githubusercontent.com/a2aproject/A2A/refs/pull/123/head/SKILL.md',
            'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/a;x/../../other/repo/main/SKILL.md',
            'https://github.com/a2aproject/../other-org/repo',
            'https://raw.githubusercontent.com/a2aproject/%2e%2e/other/SKILL.md',
            'https://raw.githubusercontent.com/a2aproject/%2E%2E/other/SKILL.md',
            'https://raw.githubusercontent.com/a2aproject\\..\\other',
            'https://a2aproject@evil.example/a2aproject/repo',
            'https://raw.githubusercontent.com/a2aproject//a2a-cli/main/SKILL.md',
            'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md?x=1',
            'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md#frag',
            'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/%00x',
            'https://a2a-protocol.org:/ard.json',
            'https://localhost/ard.json',
            'https://a2a-protocol.org/has\x85c1',
        ]
        for url in invalid:
            with self.subTest(url=url):
                self.assertFalse(
                    validate_agent_directory.is_first_party_url(url)
                )


class TestValidateEntry(unittest.TestCase):
    """Tests for happy and fail-closed rejection paths in validate_entry."""

    def _base_entry(self) -> dict[str, object]:
        return {
            '@context': validate_agent_directory.ARD_CONTEXT,
            'identifier': 'urn:air:a2a-protocol.org:skills:a2a-cli',
            'displayName': 'A2A CLI Skill',
            'type': 'application/agent-skills+md',
            'url': (
                'https://raw.githubusercontent.com/'
                'a2aproject/a2a-cli/main/SKILL.md'
            ),
        }

    def test_happy_paths_return_expected_tuples(self) -> None:
        """First-party skills and curated cards return expected tuples."""
        skill_res = validate_agent_directory.validate_entry(
            0, self._base_entry(), 'a2a-protocol.org', set()
        )
        self.assertEqual(skill_res, (True, None))

        card_url = 'https://a2a.atlassian.com/.well-known/agent.json'
        card_entry = {
            '@context': validate_agent_directory.ARD_CONTEXT,
            'identifier': 'urn:air:a2a-protocol.org:directory:atlassian-rovo',
            'displayName': 'Atlassian Rovo',
            'type': 'application/a2a-agent-card+json',
            'url': card_url,
            'metadata': {
                'curatedListing': True,
                'publisherUrl': 'https://www.atlassian.com',
            },
        }
        card_res = validate_agent_directory.validate_entry(
            1, card_entry, 'a2a-protocol.org', set()
        )
        self.assertEqual(card_res, (False, card_url))

    def test_rejects_non_dict_entry(self) -> None:
        """Non-object entries must fail."""
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, 'not-a-dict', 'a2a-protocol.org', set()
            )

    def test_rejects_invalid_and_newline_urn(self) -> None:
        """Malformed URN identifiers and trailing newlines must fail."""
        for bad_urn in (
            'not-a-urn',
            'urn:air:a2a-protocol.org:skills:a2a-cli\n',
        ):
            with self.subTest(urn=bad_urn):
                entry = self._base_entry()
                entry['identifier'] = bad_urn
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_bad_context_and_unknown_media_type(self) -> None:
        """Invalid @context or unsupported ARD media type must fail."""
        bad_ctx = self._base_entry()
        bad_ctx['@context'] = 'https://example.org/wrong-context'
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, bad_ctx, 'a2a-protocol.org', set()
            )

        bad_type = self._base_entry()
        bad_type['type'] = 'application/agent-skill+md'
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, bad_type, 'a2a-protocol.org', set()
            )

    def test_rejects_bad_optional_fields(self) -> None:
        """Malformed description or non-string-list tags/capabilities fail."""
        bad_desc = self._base_entry()
        bad_desc['description'] = 123
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, bad_desc, 'a2a-protocol.org', set()
            )

        bad_tags = self._base_entry()
        bad_tags['tags'] = 'a2a'
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, bad_tags, 'a2a-protocol.org', set()
            )

        empty_caps = self._base_entry()
        empty_caps['capabilities'] = []
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, empty_caps, 'a2a-protocol.org', set()
            )

    def test_rejects_missing_required_fields(self) -> None:
        """Empty or missing displayName, type, or url must fail."""
        for field in ('displayName', 'type', 'url'):
            with self.subTest(field=field):
                entry = self._base_entry()
                entry[field] = '   '
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_invalid_urls(self) -> None:
        """Non-HTTPS, malformed ports, IPv6, and whitespace URLs must fail."""
        bad_urls = [
            'http://a2a-protocol.org/ard.json',
            'https://:80/card.json',
            'https://github.com:abc/a2aproject/repo',
            'https://github.com:99999/a2aproject/repo',
            'https://[bad',
            'https://a2a-protocol.org/has space',
            'https://a2a-protocol.org/has\x00null',
            'https://a2a-protocol.org/has\x85c1',
            'https://user:pass@example.org/card.json',
            'https://example.org\\card.json',
            'https://example.org:/card.json',
            'https://localhost/card.json',
            'https://a2a-protocol.org/' + 'a' * 2048,
        ]
        for bad_url in bad_urls:
            with self.subTest(url=bad_url):
                entry = self._base_entry()
                entry['url'] = bad_url
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_non_dict_metadata(self) -> None:
        """Non-object or explicit null metadata must fail."""
        for bad_meta in (['not-a-dict'], None):
            with self.subTest(meta=bad_meta):
                entry = self._base_entry()
                entry['metadata'] = bad_meta
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_curated_metadata_leaks_on_first_party(self) -> None:
        """Non-boolean, false curatedListing, or publisherUrl on 1P fails."""
        for bad_meta in (
            {'curatedListing': 'false'},
            {'curatedListing': False},
            {'publisherUrl': 'https://example.org'},
        ):
            with self.subTest(meta=bad_meta):
                entry = self._base_entry()
                entry['metadata'] = bad_meta
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_curated_without_valid_https_publisher_url(self) -> None:
        """Curated listings require an HTTPS metadata.publisherUrl."""
        for meta in (
            {'curatedListing': True},
            {'curatedListing': True, 'publisherUrl': 'http://example.org'},
        ):
            with self.subTest(meta=meta):
                entry = self._base_entry()
                entry['identifier'] = (
                    'urn:air:a2a-protocol.org:directory:example'
                )
                entry['url'] = 'https://example.org/agent-card.json'
                entry['metadata'] = meta
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_two_way_curated_classification_mismatches(self) -> None:
        """Curated flag, :directory: namespace, and URL origin must agree."""
        cases = [
            (
                'urn:air:a2a-protocol.org:skills:misclassified',
                'https://example.org/agent-card.json',
                {'curatedListing': True, 'publisherUrl': 'https://example.org'},
            ),
            (
                'urn:air:a2a-protocol.org:directory:official-mistake',
                'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md',
                {'curatedListing': True, 'publisherUrl': 'https://example.org'},
            ),
            (
                'urn:air:a2a-protocol.org:directory:missing-flag',
                'https://raw.githubusercontent.com/a2aproject/a2a-cli/main/SKILL.md',
                None,
            ),
            (
                'urn:air:a2a-protocol.org:skills:third-party-unflagged',
                'https://a2a.atlassian.com/.well-known/agent.json',
                None,
            ),
            (
                'urn:air:a2a-protocol.org:skills:traversal',
                'https://raw.githubusercontent.com/a2aproject/../other/main/SKILL.md',
                None,
            ),
        ]
        for ident, url, meta in cases:
            with self.subTest(ident=ident):
                entry = self._base_entry()
                entry['identifier'] = ident
                entry['url'] = url
                if meta is not None:
                    entry['metadata'] = meta
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_shell_unsafe_or_overlong_agent_card_url(self) -> None:
        """Non-ASCII, shell-unsafe, or >2048-char Agent Card URLs fail."""
        for bad_url in (
            'https://example.org/card.json?x&y=1',
            'https://example.org/{id}/card.json',
            'https://example.org/agent-\u00e9/card.json',
            'https://example.org/' + 'a' * 2048,
        ):
            with self.subTest(url=bad_url[:60]):
                entry = {
                    '@context': validate_agent_directory.ARD_CONTEXT,
                    'identifier': 'urn:air:a2a-protocol.org:directory:bad',
                    'displayName': 'Bad Card',
                    'type': 'application/a2a-agent-card+json',
                    'url': bad_url,
                    'metadata': {
                        'curatedListing': True,
                        'publisherUrl': 'https://example.org',
                    },
                }
                with self.assertRaises(SystemExit):
                    validate_agent_directory.validate_entry(
                        0, entry, 'a2a-protocol.org', set()
                    )

    def test_rejects_publisher_mismatch_and_duplicates(self) -> None:
        """URN publisher mismatch and duplicate identifiers must fail."""
        entry = self._base_entry()
        entry['identifier'] = 'urn:air:other.example:skills:a2a-cli'
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, entry, 'a2a-protocol.org', set()
            )

        seen = {'urn:air:a2a-protocol.org:skills:a2a-cli'}
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                0, self._base_entry(), 'a2a-protocol.org', seen
            )

        base = self._base_entry()
        seen_urls = {str(base['url'])}
        with self.assertRaises(SystemExit):
            validate_agent_directory.validate_entry(
                1, base, 'a2a-protocol.org', set(), seen_urls
            )


class TestManifestAndWellKnown(unittest.TestCase):
    """Tests for load_manifest, main() guards, --write-well-known, and sync."""

    def test_load_manifest_rejects_invalid_files(self) -> None:
        """Bad JSON, missing specVersion, and bad host.identifier fail."""
        bad_payloads = [
            '{not valid json',
            '{"specVersion": "1.0", "specVersion": "1.0"}',
            json.dumps(
                {
                    'host': {
                        'displayName': 'A2A',
                        'identifier': 'https://a2a-protocol.org',
                    }
                }
            ),
            json.dumps(
                {
                    'specVersion': '2.0',
                    'host': {
                        'displayName': 'A2A',
                        'identifier': 'https://a2a-protocol.org',
                    },
                }
            ),
            json.dumps(
                {
                    'specVersion': '1.0',
                    'host': {'identifier': 'https://a2a-protocol.org'},
                }
            ),
            json.dumps(
                {
                    'specVersion': '1.0',
                    'host': {
                        'displayName': 'A2A',
                        'identifier': 'https://a2a-protocol.org:8443',
                    },
                }
            ),
            json.dumps(
                {
                    'specVersion': '1.0',
                    'host': {
                        'displayName': 'A2A',
                        'identifier': 'https://a2a-protocol.org/sub',
                    },
                }
            ),
            json.dumps(
                {
                    'specVersion': '1.0',
                    'host': {
                        'displayName': 'A2A',
                        'identifier': 'https://a2a-protocol.org',
                        'documentationUrl': 'http://insecure.example/',
                    },
                }
            ),
            json.dumps(
                {
                    'specVersion': '1.0',
                    'host': {
                        'displayName': 'A2A',
                        'identifier': 'https://evil.example',
                    },
                }
            ),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for idx, payload in enumerate(bad_payloads):
                with self.subTest(idx=idx):
                    path = Path(tmp) / f'ard_{idx}.json'
                    path.write_text(payload, encoding='utf-8')
                    with self.assertRaises(SystemExit):
                        validate_agent_directory.load_manifest(path)

    def test_main_rejects_zero_first_party_entries(self) -> None:
        """Manifest with only curated third-party entries must fail main()."""
        curated_only = {
            'specVersion': '1.0',
            'host': {
                'displayName': 'A2A Protocol Curated Directory',
                'identifier': 'https://a2a-protocol.org',
            },
            'entries': [
                {
                    '@context': validate_agent_directory.ARD_CONTEXT,
                    'identifier': 'urn:air:a2a-protocol.org:directory:ext',
                    'displayName': 'External',
                    'type': 'application/a2a-agent-card+json',
                    'url': 'https://example.org/card.json',
                    'metadata': {
                        'curatedListing': True,
                        'publisherUrl': 'https://example.org',
                    },
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            ard_file = Path(tmp) / 'ard.json'
            ard_file.write_text(json.dumps(curated_only), encoding='utf-8')
            doc_file = Path(tmp) / 'agent-directory.md'
            doc_file.write_text(
                '[ARD](../ard.json){ data-ard-manifest }\n'
                '[Public Agent Card](https://example.org/card.json)\n',
                encoding='utf-8',
            )
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    validate_agent_directory, 'ARD_PATH', ard_file
                ),
                mock.patch.object(
                    validate_agent_directory, 'DIR_DOC_PATH', doc_file
                ),
                mock.patch.object(sys, 'argv', ['validate_agent_directory.py']),
                contextlib.redirect_stderr(stderr),
                self.assertRaises(SystemExit),
            ):
                validate_agent_directory.main()
            self.assertIn('at least one first-party entry', stderr.getvalue())

    def test_cli_write_well_known_matches_non_curated_subset(self) -> None:
        """Generated .well-known/ard.json matches exact first-party subset."""
        source = json.loads(
            validate_agent_directory.ARD_PATH.read_text(encoding='utf-8')
        )
        expected_entries = [
            e
            for e in source['entries']
            if not (e.get('metadata') or {}).get('curatedListing')
        ]
        expected_manifest = dict(source)
        expected_host = dict(source['host'])
        expected_host['displayName'] = 'A2A Protocol'
        expected_manifest['host'] = expected_host
        expected_manifest['entries'] = expected_entries
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / '.well-known' / 'ard.json'
            subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / 'validate_agent_directory.py'),
                    '--write-well-known',
                    str(dest),
                ],
                cwd=ROOT_DIR,
                check=True,
                capture_output=True,
                text=True,
            )
            data = json.loads(dest.read_text(encoding='utf-8'))
            self.assertEqual(data, expected_manifest)
            for entry in data['entries']:
                self.assertNotIn(':directory:', entry['identifier'])
                self.assertTrue(
                    validate_agent_directory.is_first_party_url(entry['url'])
                )

    def test_validate_directory_sync_rejects_missing_marker(self) -> None:
        """Missing { data-ard-manifest } on ../ard.json link must fail."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / 'agent-directory.md'
            doc.write_text(
                '[ARD](../ard.json)\n'
                '**[Public Agent Card](https://example.org/card.json)**\n',
                encoding='utf-8',
            )
            with self.assertRaises(SystemExit):
                validate_agent_directory.validate_directory_sync(
                    {'https://example.org/card.json'}, doc
                )

    def test_validate_directory_sync_rejects_invalid_utf8(self) -> None:
        """Unreadable or non-UTF-8 directory doc must fail cleanly."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / 'agent-directory.md'
            doc.write_bytes(bytes([255, 254, 255, 254]))
            with self.assertRaises(SystemExit):
                validate_agent_directory.validate_directory_sync(set(), doc)

    def test_validate_directory_sync_rejects_url_drift(self) -> None:
        """Out-of-sync or duplicate Public Agent Card URLs must fail."""
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / 'agent-directory.md'
            doc.write_text(
                '[ARD](../ard.json){ data-ard-manifest }\n'
                '[Public Agent Card](https://example.org/other.json)\n',
                encoding='utf-8',
            )
            with self.assertRaises(SystemExit):
                validate_agent_directory.validate_directory_sync(
                    {'https://example.org/card.json'}, doc
                )

            doc.write_text(
                '[ARD](../ard.json){ data-ard-manifest }\n'
                '[Public Agent Card](https://example.org/card.json)\n'
                '[Public Agent Card](https://example.org/card.json)\n',
                encoding='utf-8',
            )
            with self.assertRaises(SystemExit):
                validate_agent_directory.validate_directory_sync(
                    {'https://example.org/card.json'}, doc
                )


class TestBuildLlmsFullStrip(unittest.TestCase):
    """Tests for strip_layout_markup in scripts/build_llms_full.sh."""

    def test_strips_ard_finder_widget_and_attr_list(self) -> None:
        """Verify agent-directory.md strips widget HTML and attr_list tokens."""
        script = (
            'source <(sed -n "/^strip_layout_markup()/,/^}/p" '
            'scripts/build_llms_full.sh); '
            'strip_layout_markup docs/topics/agent-directory.md'
        )
        proc = subprocess.run(
            ['bash', '-c', script],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            check=True,
        )
        out = proc.stdout
        for forbidden in (
            '<form',
            '<select',
            '<option',
            '<input',
            '<button',
            '<noscript',
            'data-ard-manifest',
        ):
            self.assertNotIn(forbidden, out)
        self.assertIn('## Curated Public A2A Agents', out)
        self.assertIn('LangGraph', out)


class TestRobotsAndSiteAssembly(unittest.TestCase):
    """Tests for docs/robots.txt ARD rules and scripts/assemble_site.sh."""

    @staticmethod
    def _parse_robots_groups(
        text: str,
    ) -> list[tuple[list[str], list[tuple[str, str]]]]:
        groups: list[tuple[list[str], list[tuple[str, str]]]] = []
        agents: list[str] = []
        rules: list[tuple[str, str]] = []
        for raw in text.splitlines():
            line = raw.split('#', 1)[0].strip()
            if not line or ':' not in line:
                continue
            key, val = (p.strip() for p in line.split(':', 1))
            lower = key.lower()
            if lower == 'user-agent':
                if rules:
                    groups.append((agents, rules))
                    agents, rules = [], []
                agents.append(val)
            elif lower in {'allow', 'disallow'} and agents:
                rules.append((lower, val))
        if agents:
            groups.append((agents, rules))
        return groups

    @staticmethod
    def _rule_matches(pattern: str, path: str) -> bool:
        end_anchored = pattern.endswith('$')
        core = pattern[:-1] if end_anchored else pattern
        regex = (
            '^'
            + '.*'.join(re.escape(part) for part in core.split('*'))
            + (r'\Z' if end_anchored else '')
        )
        return re.match(regex, path) is not None

    def test_rule_matcher_handles_anchors_cleanly(self) -> None:
        """Anchor helper rejects double-segment paths on non-wildcard $."""
        for pattern, path, expected in (
            ('/foo$', '/foo', True),
            ('/foo$', '/foo/foo', False),
            ('/$', '/', True),
            ('/$', '/anything/', False),
            ('/*/ard.json$', '/v1.0.0/ard.json', True),
            ('/*/ard.json$', '/v1.0.0/ard.json-notes', False),
            ('/dev/ard.json', '/v1.0.0/ard.json', False),
        ):
            with self.subTest(pattern=pattern, path=path):
                self.assertEqual(self._rule_matches(pattern, path), expected)

    def _is_allowed_first_match(
        self, rules: list[tuple[str, str]], path: str
    ) -> bool:
        for directive, pattern in rules:
            if pattern and self._rule_matches(pattern, path):
                return directive == 'allow'
        return True

    def _is_allowed_longest_match(
        self, rules: list[tuple[str, str]], path: str
    ) -> bool:
        best_len = -1
        allowed = True
        for directive, pattern in rules:
            if pattern and self._rule_matches(pattern, path):
                plen = len(pattern)
                if plen > best_len or (
                    plen == best_len and directive == 'allow'
                ):
                    best_len = plen
                    allowed = directive == 'allow'
        return allowed

    def test_robots_txt_disallows_versioned_ard_for_every_group(self) -> None:
        """Every robots group disallows /*/ard.json and allows well-known."""
        robots = (ROOT_DIR / 'docs' / 'robots.txt').read_text(encoding='utf-8')
        groups = self._parse_robots_groups(robots)
        self.assertGreaterEqual(len(groups), 2)
        rp = robotparser.RobotFileParser()
        rp.parse(robots.splitlines())
        seen_agents: set[str] = set()
        for agents, rules in groups:
            for agent in agents:
                key = agent.lower()
                self.assertNotIn(key, seen_agents, f'Duplicate agent: {agent}')
                seen_agents.add(key)
                self.assertFalse(
                    rp.can_fetch(agent, '/dev/ard.json'),
                    f'robotparser allowed /dev/ard.json for {agent}',
                )
                self.assertFalse(
                    rp.can_fetch(agent, '/latest/ard.json'),
                    f'robotparser allowed /latest/ard.json for {agent}',
                )
                self.assertTrue(
                    rp.can_fetch(agent, '/.well-known/ard.json'),
                    f'robotparser disallowed well-known for {agent}',
                )
            for path in (
                '/dev/ard.json',
                '/latest/ard.json',
                '/v1.0.0/ard.json',
            ):
                self.assertFalse(
                    self._is_allowed_longest_match(rules, path),
                    f'Longest-match allowed {path} for {agents}',
                )
                self.assertFalse(
                    self._is_allowed_first_match(rules, path),
                    f'First-match allowed {path} for {agents}',
                )
            self.assertTrue(
                self._is_allowed_longest_match(rules, '/v1.0.0/ard.json-notes'),
                f'Wildcard over-blocked /v1.0.0/ard.json-notes for {agents}',
            )
            self.assertTrue(
                self._is_allowed_longest_match(rules, '/.well-known/ard.json')
            )
            self.assertTrue(
                self._is_allowed_first_match(rules, '/.well-known/ard.json')
            )

    def test_assemble_site_rewrites_llms_links_conditionally(self) -> None:
        """assemble_site.sh honors DOCS_DIR end-to-end and rewrites llms."""
        latest_url = 'https://a2a-protocol.org/latest/topics/agent-directory/'
        dev_url = 'https://a2a-protocol.org/dev/topics/agent-directory/'
        targets = (
            'llms.txt',
            'llms-full.txt',
            'dev/llms.txt',
            'dev/llms-full.txt',
        )
        fixture_skill = {
            '@context': validate_agent_directory.ARD_CONTEXT,
            'identifier': 'urn:air:a2a-protocol.org:skills:fixture-skill',
            'displayName': 'Fixture 1P Skill',
            'type': 'application/agent-skills+md',
            'url': (
                'https://raw.githubusercontent.com/'
                'a2aproject/a2a-cli/main/skills/fixture/SKILL.md'
            ),
        }
        fixture_manifest = {
            'specVersion': '1.0',
            'host': {
                'displayName': 'Fixture Curated Directory',
                'identifier': 'https://a2a-protocol.org',
            },
            'entries': [
                fixture_skill,
                {
                    '@context': validate_agent_directory.ARD_CONTEXT,
                    'identifier': 'urn:air:a2a-protocol.org:directory:ext',
                    'displayName': 'Fixture Curated Card',
                    'type': 'application/a2a-agent-card+json',
                    'url': 'https://example.org/card.json',
                    'metadata': {
                        'curatedListing': True,
                        'publisherUrl': 'https://example.org',
                    },
                },
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            docs_fixture = base / 'docs'
            (docs_fixture / 'topics').mkdir(parents=True)
            (docs_fixture / 'ard.json').write_text(
                json.dumps(fixture_manifest), encoding='utf-8'
            )
            (docs_fixture / 'topics' / 'agent-directory.md').write_text(
                '[ARD](../ard.json){ data-ard-manifest }\n'
                '[Public Agent Card](https://example.org/card.json)\n',
                encoding='utf-8',
            )
            for name in ('llms.txt', 'llms-full.txt'):
                (docs_fixture / name).write_text(
                    f'Index: {latest_url}\n', encoding='utf-8'
                )
            env = {**os.environ, 'DOCS_DIR': str(docs_fixture)}

            site_pre = base / 'site_pre'
            (site_pre / 'dev').mkdir(parents=True)
            (site_pre / 'v0.3.0').mkdir(parents=True)
            (site_pre / 'v0.3.0' / 'llms.txt').write_text(
                'Legacy index without agent directory\n', encoding='utf-8'
            )
            for name in ('llms.txt', 'llms-full.txt'):
                (site_pre / 'dev' / name).write_text(
                    f'Index: {latest_url}\n', encoding='utf-8'
                )
            subprocess.run(
                ['bash', 'scripts/assemble_site.sh', str(site_pre)],
                cwd=ROOT_DIR,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            for rel in targets:
                content = (site_pre / rel).read_text(encoding='utf-8')
                self.assertNotIn(latest_url, content)
                self.assertIn(dev_url, content)
            self.assertEqual(
                (site_pre / 'v0.3.0' / 'llms.txt').read_text(encoding='utf-8'),
                'Legacy index without agent directory\n',
            )
            wk = json.loads(
                (site_pre / '.well-known' / 'ard.json').read_text(
                    encoding='utf-8'
                )
            )
            self.assertEqual(wk['entries'], [fixture_skill])

            site_post = base / 'site_post'
            (site_post / 'dev').mkdir(parents=True)
            (site_post / 'latest' / 'topics' / 'agent-directory').mkdir(
                parents=True
            )
            (
                site_post
                / 'latest'
                / 'topics'
                / 'agent-directory'
                / 'index.html'
            ).write_text('<html></html>', encoding='utf-8')
            for name in ('llms.txt', 'llms-full.txt'):
                (site_post / 'dev' / name).write_text(
                    f'Index: {latest_url}\n', encoding='utf-8'
                )
            subprocess.run(
                ['bash', 'scripts/assemble_site.sh', str(site_post)],
                cwd=ROOT_DIR,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            for rel in targets:
                content = (site_post / rel).read_text(encoding='utf-8')
                self.assertIn(latest_url, content)


if __name__ == '__main__':
    unittest.main()
