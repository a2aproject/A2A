"""Expand standalone proto table calls in the consolidated Markdown export."""

import re
import sys

from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace

from macros import define_env


TABLE_CALL = re.compile(
    r'\s*\{\{\s*(proto_(?:enum_|service_)?to_table)\("([\w.]+)"\)\s*\}\}\s*'
)


def main() -> None:
    """Reuse the site macros without evaluating Markdown as a template."""
    macros = {}

    def register(func: Callable) -> Callable:
        macros[func.__name__] = func
        return func

    define_env(SimpleNamespace(conf={'docs_dir': Path('docs')}, macro=register))
    in_fence = False
    for line in sys.stdin:
        if line.lstrip().startswith(('```', '~~~')):
            in_fence = not in_fence
        match = None if in_fence else TABLE_CALL.fullmatch(line)
        if match:
            name, target = match.groups()
            table = macros[name](target)
            if table.startswith('**Error:**'):
                raise ValueError(table)
            print(table)
        else:
            sys.stdout.write(line)


if __name__ == '__main__':
    main()
