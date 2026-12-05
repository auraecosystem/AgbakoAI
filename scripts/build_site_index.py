from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_HEADINGS = (
    "## Architecture",
    "### Runtime contract",
    "## Development",
    "## Container",
    "## Security",
    "## Status",
)


def extract_section(markdown: str, heading: str, next_headings: tuple[str, ...]) -> str:
    pattern = rf"^{re.escape(heading)}\s*\n(.*?)(?=^(?:{'|'.join(re.escape(h) for h in next_headings)})\s*$|\Z)"
    match = re.search(pattern, markdown, flags=re.MULTILINE | re.DOTALL)
    if match is None:
        raise ValueError(f"Missing required heading or empty section: {heading}")
    return match.group(1).strip()


def render_site_index(readme_text: str) -> str:
    normalized = readme_text.replace("\r\n", "\n").strip()
    if not normalized.startswith("# AgbakoAI"):
        raise ValueError("README.md must begin with '# AgbakoAI'")

    arch = extract_section(normalized, "## Architecture", ("### Runtime contract", "## Development"))
    contract = extract_section(normalized, "### Runtime contract", ("## Development",))
    dev = extract_section(normalized, "## Development", ("## Container",))
    container = extract_section(normalized, "## Container", ("## Security",))
    security = extract_section(normalized, "## Security", ("## Status",))
    status = extract_section(normalized, "## Status", ())

    rendered = "\n".join(
        [
            "# AgbakoAI",
            "",
            "Canonical generated documentation index for `auraecosystem/AgbakoAI`.",
            "",
            "## Architecture & Boundaries",
            "",
            arch,
            "",
            "### Runtime Contract",
            "",
            contract,
            "",
            "## Development & Runtime",
            "",
            dev,
            "",
            "## Container",
            "",
            container,
            "",
            "## Security",
            "",
            security,
            "",
            "## Release & Migration Status",
            "",
            status,
            "",
        ]
    )
    return rendered


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Emit or check deterministic _site/index.md.")
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    parser.add_argument("--out", type=Path, default=Path("_site/index.md"))
    parser.add_argument("--check", action="store_true", help="Exit non-zero if _site/index.md differs.")
    args = parser.parse_args(argv)

    try:
        readme_text = args.readme.read_text(encoding="utf-8")
        expected = render_site_index(readme_text)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.check:
        if not args.out.exists():
            print(f"DRIFT: Missing target artifact {args.out}", file=sys.stderr)
            return 1
        actual = args.out.read_text(encoding="utf-8").replace("\r\n", "\n")
        if actual != expected:
            print(f"DRIFT: {args.out} is out of sync with {args.readme}", file=sys.stderr)
            return 1
        print(f"OK: {args.out} matches {args.readme}")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(expected, encoding="utf-8", newline="\n")
    print(f"WROTE: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
