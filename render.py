#!/usr/bin/env python3
"""Render an accomplishments-log prompt template against a YAML config.

Usage:
    ./render.py prompts/praise-log-weekly.md
    ./render.py prompts/praise-log-weekly.md --config my.yaml --output out.md

Supported placeholder forms in the template:
    {{a.b.c}}           dot-path lookup, scalar or list (joined with ", " by default)
    {{a.b[0]}}          indexed lookup into a list
    {{a.b_csv}}         look up a.b (list), join with ", "
    {{a.b_list}}        look up a.b (list), format as markdown bullet list
    {{a.list}}          shorthand for {{a_list}} when the key itself is a list

Requires PyYAML (`pip install pyyaml`).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("error: PyYAML not installed. Run: pip install pyyaml")


PLACEHOLDER_RE = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")
INDEX_RE = re.compile(r"^([^\[]+)\[(\d+)\]$")
LEADING_COMMENT_RE = re.compile(r"\A<!--.*?-->\s*", re.DOTALL)


def lookup(config: dict, path: str):
    """Resolve a dot-path against the config, with optional `[N]` indexing
    and `_csv` / `_list` / `.list` formatting suffixes.

    Returns a string ready to substitute into the template.
    """
    formatter = None

    if path.endswith(".list"):
        formatter = "list"
        path = path[: -len(".list")]
    elif path.endswith("_list"):
        formatter = "list"
        path = path[: -len("_list")]
    elif path.endswith("_csv"):
        formatter = "csv"
        path = path[: -len("_csv")]

    cur = config
    for part in path.split("."):
        m = INDEX_RE.match(part)
        if m:
            key, idx = m.group(1), int(m.group(2))
            cur = cur[key][idx]
        else:
            cur = cur[part]

    if formatter == "csv":
        if not isinstance(cur, list):
            raise ValueError(f"`{path}` is not a list — can't apply _csv")
        return ", ".join(str(x) for x in cur)

    if formatter == "list":
        if not isinstance(cur, list):
            raise ValueError(f"`{path}` is not a list — can't apply _list/.list")
        return "\n".join(f"- {x}" for x in cur)

    # Default scalar formatting; if a list slipped through, CSV-join it
    if isinstance(cur, list):
        return ", ".join(str(x) for x in cur)
    return str(cur)


def render(template: str, config: dict) -> str:
    # Strip the template-author comment block first — it documents placeholders
    # for contributors and contains illustrative `{{placeholder}}` strings that
    # would otherwise trip the substitution pass.
    template = LEADING_COMMENT_RE.sub("", template, count=1)

    # Walk the template manually so we can detect the placeholder's column
    # and re-indent multi-line substitutions to match.
    out: list[str] = []
    cursor = 0
    for match in PLACEHOLDER_RE.finditer(template):
        out.append(template[cursor:match.start()])

        path = match.group(1).strip()
        try:
            value = lookup(config, path)
        except (KeyError, IndexError, TypeError, ValueError) as e:
            raise SystemExit(f"error rendering {{{{{path}}}}}: {e}")

        # Indent-aware: if the placeholder sits at column N preceded by only
        # whitespace, indent continuation lines by that same whitespace.
        line_start = template.rfind("\n", 0, match.start()) + 1
        indent = template[line_start:match.start()]
        if "\n" in value and indent.strip() == "":
            value = value.replace("\n", "\n" + indent)

        out.append(value)
        cursor = match.end()

    out.append(template[cursor:])
    rendered = "".join(out)

    # Detect any leftover unrendered placeholders so users notice typos early
    leftover = PLACEHOLDER_RE.findall(rendered)
    if leftover:
        unique = sorted(set(leftover))
        msg = "warning: unresolved placeholders remain:\n  " + "\n  ".join(unique)
        print(msg, file=sys.stderr)

    return rendered


def main() -> None:
    p = argparse.ArgumentParser(
        description="Render a prompt template against a YAML config.",
    )
    p.add_argument("template", type=Path, help="Path to prompt template (e.g. prompts/praise-log-weekly.md)")
    p.add_argument("--config", "-c", type=Path, default=Path("config.yaml"),
                   help="Path to config (default: config.yaml)")
    p.add_argument("--output", "-o", type=Path, default=None,
                   help="Write to file instead of stdout")
    args = p.parse_args()

    if not args.config.exists():
        sys.exit(f"error: config file not found: {args.config}\n"
                 f"hint: `cp config.example.yaml config.yaml` and edit it")
    if not args.template.exists():
        sys.exit(f"error: template not found: {args.template}")

    config = yaml.safe_load(args.config.read_text())
    template = args.template.read_text()

    rendered = render(template, config)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
        print(f"wrote {len(rendered)} chars to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(rendered)


if __name__ == "__main__":
    main()
