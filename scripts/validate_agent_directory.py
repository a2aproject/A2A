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
"""Validate docs/ard.json and generate the first-party .well-known/ard.json."""

from __future__ import annotations

import argparse
import json
import re
import sys

from pathlib import Path
from typing import Any, NoReturn
from urllib.parse import SplitResult, urlsplit


ROOT = Path(__file__).resolve().parent.parent
ARD_PATH = ROOT / 'docs' / 'ard.json'
DIR_DOC_PATH = ROOT / 'docs' / 'topics' / 'agent-directory.md'

FIRST_PARTY_HOST = 'a2a-protocol.org'
FIRST_PARTY_ORIGIN = f'https://{FIRST_PARTY_HOST}'
SPEC_VERSION = '1.0'
ARD_CONTEXT = 'https://agenticresourcediscovery.org/context/v1'
ALLOWED_MEDIA_TYPES = frozenset(
    {
        'application/a2a-agent-card+json',
        'application/agent-skills+md',
    }
)
OPTIONAL_STRING_LIST_FIELDS = ('tags', 'capabilities', 'representativeQueries')
URN_RE = re.compile(r'\Aurn:air:[a-z0-9.-]+:[a-z0-9._-]+:[a-z0-9._-]+\Z')
PUBLIC_CARD_RE = re.compile(r'\[Public Agent Card\]\((https?://[^)]+)\)')
MANIFEST_LINK_RE = re.compile(
    r'\[[^\]]+\]\(\.\./ard\.json\)\{\s*data-ard-manifest\s*\}'
)
UNSAFE_URL_CHARS_RE = re.compile(r'[\s\x00-\x1f\x7f-\x9f]')
UNSAFE_SHELL_CHARS_RE = re.compile(r'[&|<>^%!$`\'"\\]')
ASCII_RFC3986_URL_RE = re.compile(r'\A[A-Za-z0-9:/?#@!$&\'()*+,;=._~%-]+\Z')
ASCII_UNENCODED_URL_RE = re.compile(r'\A[A-Za-z0-9:/?#@!$&\'()*+,;=._~-]+\Z')
HOSTNAME_RE = re.compile(
    r'\A(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+'
    r'(?:[a-z]{2,63}|xn--[a-z0-9-]{2,59})\Z'
)
MAX_URL_LEN = 2048
GITHUB_REPO_SEGMENTS = 2
MIN_GITHUB_MAIN_SEGMENTS = 5
MIN_RAW_MAIN_SEGMENTS = 4
MIN_RAW_REFS_HEADS_SEGMENTS = 6


def fail(msg: str) -> NoReturn:
    """Print an error message to stderr and exit with status 1."""
    print(f'ERROR: {msg}', file=sys.stderr)
    sys.exit(1)


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject JSON objects with repeated keys."""
    result: dict[str, Any] = {}
    for key, val in pairs:
        if key in result:
            fail(f'Duplicate JSON key in ARD manifest: {key!r}')
        result[key] = val
    return result


def parse_https_url(url: str) -> SplitResult | None:
    """Parse an HTTPS URL, returning None if malformed, unsafe, or userinfo."""
    if (
        not url
        or len(url) > MAX_URL_LEN
        or '\\' in url
        or UNSAFE_URL_CHARS_RE.search(url)
        or not ASCII_RFC3986_URL_RE.fullmatch(url)
    ):
        return None
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError:
        return None
    host = (parsed.hostname or '').lower()
    if (
        parsed.scheme != 'https'
        or not host
        or not HOSTNAME_RE.fullmatch(host)
        or (':' in parsed.netloc and port is None)
        or '@' in parsed.netloc
        or parsed.username
        or parsed.password
    ):
        return None
    return parsed


def is_first_party_github_url(host: str, segments: list[str]) -> bool:
    """Allow only a2aproject repo roots or main-branch content paths."""
    if not segments or segments[0] != 'a2aproject':
        return False
    if host == 'github.com':
        return len(segments) == GITHUB_REPO_SEGMENTS or (
            len(segments) >= MIN_GITHUB_MAIN_SEGMENTS
            and segments[2] in ('blob', 'tree')
            and segments[3] == 'main'
        )
    if host == 'raw.githubusercontent.com':
        is_main = (
            len(segments) >= MIN_RAW_MAIN_SEGMENTS and segments[2] == 'main'
        )
        is_refs_main = len(
            segments
        ) >= MIN_RAW_REFS_HEADS_SEGMENTS and segments[2:5] == [
            'refs',
            'heads',
            'main',
        ]
        return is_main or is_refs_main
    return False


def is_first_party_url(url: str) -> bool:
    """Return True if url resolves to an allowlisted a2aproject origin/path."""
    parsed = parse_https_url(url)
    if parsed is None:
        return False
    if (
        '%' in url
        or parsed.query
        or parsed.fragment
        or parsed.port is not None
        or '//' in parsed.path
        or ';' in parsed.path
    ):
        return False
    raw_path = parsed.path[1:] if parsed.path.startswith('/') else parsed.path
    segments = raw_path.split('/') if raw_path else []
    host = (parsed.hostname or '').lower()
    if host == FIRST_PARTY_HOST:
        return not any(seg in ('.', '..') for seg in segments)
    if any(seg in ('', '.', '..') for seg in segments):
        return False
    return is_first_party_github_url(host, segments)


def parse_curated_flag(ident: str, entry: dict[str, Any]) -> bool:
    """Return metadata.curatedListing as a strict boolean."""
    if 'metadata' not in entry:
        return False
    meta = entry['metadata']
    if not isinstance(meta, dict):
        fail(f'Entry {ident} metadata must be a JSON object')
    has_flag = 'curatedListing' in meta
    raw = meta.get('curatedListing', False)
    if not isinstance(raw, bool):
        fail(f'Entry {ident} metadata.curatedListing must be a boolean')
    if raw:
        pub_url = meta.get('publisherUrl')
        if not isinstance(pub_url, str) or parse_https_url(pub_url) is None:
            fail(f'Entry {ident} curatedListing requires https publisherUrl')
    else:
        if has_flag:
            fail(
                f'Entry {ident} metadata.curatedListing: false is not '
                'permitted on first-party entries'
            )
        if 'publisherUrl' in meta:
            fail(
                f'Entry {ident} metadata.publisherUrl is only valid with '
                'curatedListing: true'
            )
    return raw


def check_classification(
    ident: str,
    namespace: str,
    url: str,
    *,
    is_curated: bool,
) -> None:
    """Enforce the two-way curated vs first-party classification rules."""
    if is_curated:
        if namespace != 'directory':
            fail(
                f'Entry {ident} with metadata.curatedListing: true '
                'must use the :directory: URN namespace'
            )
        if is_first_party_url(url):
            fail(
                f'Entry {ident} with metadata.curatedListing: true '
                'must not use a first-party url'
            )
    else:
        if namespace == 'directory':
            fail(
                f'Entry {ident} uses :directory: namespace '
                'without metadata.curatedListing: true'
            )
        if not is_first_party_url(url):
            fail(
                f'Entry {ident} has non-first-party url {url!r} '
                'without metadata.curatedListing: true'
            )


def validate_optional_fields(ident: str, entry: dict[str, Any]) -> None:
    """Validate optional ARD descriptive and string-list fields if present."""
    if 'description' in entry:
        desc = entry['description']
        if not isinstance(desc, str) or not desc.strip():
            fail(f'Entry {ident} description must be a non-empty string')
    for field in OPTIONAL_STRING_LIST_FIELDS:
        if field not in entry:
            continue
        val = entry[field]
        if (
            not isinstance(val, list)
            or not val
            or not all(isinstance(item, str) and item.strip() for item in val)
        ):
            fail(
                f'Entry {ident} {field} must be a non-empty list of '
                'non-empty strings'
            )


def validate_entry(
    idx: int,
    entry: object,
    host_domain: str,
    seen_ids: set[str],
    seen_urls: set[str] | None = None,
) -> tuple[bool, str | None]:
    """Validate one ARD entry and return (is_first_party, card_url_or_none)."""
    if not isinstance(entry, dict):
        fail(f'Entry #{idx} is not a JSON object')
    ident = entry.get('identifier')
    if not isinstance(ident, str) or not URN_RE.fullmatch(ident):
        fail(f'Entry #{idx} has invalid ARD URN identifier: {ident!r}')
    if ident in seen_ids:
        fail(f'Duplicate ARD identifier: {ident}')
    seen_ids.add(ident)

    parts = ident.split(':')
    if parts[2] != host_domain:
        fail(
            f'Entry {ident} publisher {parts[2]!r} '
            f'does not match host {host_domain!r}'
        )

    for field in ('displayName', 'type', 'url'):
        val = entry.get(field)
        if not isinstance(val, str) or not val.strip():
            fail(f'Entry {ident} missing non-empty string field {field!r}')

    if entry.get('@context') != ARD_CONTEXT:
        fail(
            f'Entry {ident} @context must be {ARD_CONTEXT!r}, '
            f'got {entry.get("@context")!r}'
        )
    if entry['type'] not in ALLOWED_MEDIA_TYPES:
        fail(f'Entry {ident} has unsupported ARD media type: {entry["type"]!r}')
    validate_optional_fields(ident, entry)

    url = entry['url']
    if parse_https_url(url) is None:
        fail(f'Entry {ident} url must be a valid https URL: {url!r}')
    if seen_urls is not None:
        if url in seen_urls:
            fail(f'Duplicate ARD entry url: {url}')
        seen_urls.add(url)

    is_curated = parse_curated_flag(ident, entry)
    check_classification(ident, parts[3], url, is_curated=is_curated)

    is_card = entry['type'] == 'application/a2a-agent-card+json'
    if is_card and (
        len(url) > MAX_URL_LEN
        or not ASCII_UNENCODED_URL_RE.fullmatch(url)
        or UNSAFE_SHELL_CHARS_RE.search(url)
    ):
        fail(
            f'Entry {ident} Agent Card url must be unencoded ASCII, '
            f'<= {MAX_URL_LEN} chars, and free of shell metacharacters'
        )
    card_url = url if is_card else None
    return (not is_curated, card_url)


def load_manifest(ard_path: Path | None = None) -> tuple[dict[str, Any], str]:
    """Load an ARD manifest and return (manifest_dict, host_domain)."""
    path = ARD_PATH if ard_path is None else ard_path
    if not path.is_file():
        fail(f'Missing ARD manifest: {path}')
    try:
        manifest = json.loads(
            path.read_text(encoding='utf-8'),
            object_pairs_hook=reject_duplicate_keys,
        )
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
        fail(f'Invalid JSON in {path}: {exc}')

    if not isinstance(manifest, dict):
        fail('ARD manifest root must be a JSON object')
    spec_ver = manifest.get('specVersion')
    if spec_ver != SPEC_VERSION:
        fail(
            f'ARD manifest specVersion must be {SPEC_VERSION!r}, '
            f'got {spec_ver!r}'
        )

    host = manifest.get('host')
    if not isinstance(host, dict):
        fail('ARD manifest missing host object')
    host_name = host.get('displayName')
    if not isinstance(host_name, str) or not host_name.strip():
        fail('ARD manifest missing non-empty host.displayName')
    host_id = host.get('identifier')
    if host_id != FIRST_PARTY_ORIGIN:
        fail(
            f'ARD host.identifier must be {FIRST_PARTY_ORIGIN!r}, '
            f'got {host_id!r}'
        )
    if 'documentationUrl' in host:
        doc_url = host['documentationUrl']
        if not isinstance(doc_url, str) or parse_https_url(doc_url) is None:
            fail(
                'ARD host.documentationUrl must be a valid https URL, '
                f'got {doc_url!r}'
            )

    return manifest, FIRST_PARTY_HOST


def validate_directory_sync(
    manifest_card_urls: set[str],
    doc_path: Path | None = None,
) -> None:
    """Verify agent-directory.md matches docs/ard.json public Agent Cards."""
    path = DIR_DOC_PATH if doc_path is None else doc_path
    if not path.is_file():
        fail(f'Missing directory doc: {path}')
    try:
        doc_text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as exc:
        fail(f'Unable to read directory doc {path}: {exc}')
    if not MANIFEST_LINK_RE.search(doc_text):
        fail(
            'agent-directory.md must mark ../ard.json link '
            'with { data-ard-manifest }'
        )

    raw_doc_cards = PUBLIC_CARD_RE.findall(doc_text)
    doc_card_urls = set(raw_doc_cards)
    if len(raw_doc_cards) != len(doc_card_urls):
        fail('Duplicate Public Agent Card URL in agent-directory.md')
    if doc_card_urls != manifest_card_urls:
        only_doc = sorted(doc_card_urls - manifest_card_urls)
        only_ard = sorted(manifest_card_urls - doc_card_urls)
        fail(
            'Public Agent Card URLs out of sync: '
            f'only_in_doc={only_doc}, only_in_ard={only_ard}'
        )


def write_well_known(
    manifest: dict[str, Any],
    first_party_entries: list[dict[str, Any]],
    dest: Path,
) -> None:
    """Write the first-party-only manifest to dest."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    host = dict(manifest['host'])
    host['displayName'] = 'A2A Protocol'
    out = dict(manifest)
    out['host'] = host
    out['entries'] = first_party_entries
    dest.write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')


def main() -> None:
    """Validate docs/ard.json and optionally write .well-known/ard.json."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--ard-path',
        type=Path,
        default=None,
        help='Optional path to the ARD manifest (defaults to docs/ard.json).',
    )
    parser.add_argument(
        '--doc-path',
        type=Path,
        default=None,
        help='Optional path to agent-directory.md.',
    )
    parser.add_argument(
        '--write-well-known',
        type=Path,
        default=None,
        help='Optional path to write the first-party /.well-known/ard.json.',
    )
    args = parser.parse_args()

    ard_path = ARD_PATH if args.ard_path is None else args.ard_path
    doc_path = DIR_DOC_PATH if args.doc_path is None else args.doc_path

    manifest, host_domain = load_manifest(ard_path)
    entries = manifest.get('entries')
    if not isinstance(entries, list) or not entries:
        fail('ARD manifest missing non-empty entries array')

    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    manifest_card_urls: set[str] = set()
    first_party_entries: list[dict[str, Any]] = []

    for idx, entry in enumerate(entries):
        is_first_party, card_url = validate_entry(
            idx, entry, host_domain, seen_ids, seen_urls
        )
        if is_first_party:
            first_party_entries.append(entry)
        if card_url is not None:
            manifest_card_urls.add(card_url)

    if not first_party_entries:
        fail('ARD manifest needs at least one first-party entry')

    validate_directory_sync(manifest_card_urls, doc_path)

    if args.write_well_known is not None:
        write_well_known(manifest, first_party_entries, args.write_well_known)

    print(
        f'OK: {ard_path} valid ({len(entries)} entries, '
        f'{len(manifest_card_urls)} public Agent Cards in sync, '
        f'{len(first_party_entries)} first-party entries).'
    )


if __name__ == '__main__':
    main()
