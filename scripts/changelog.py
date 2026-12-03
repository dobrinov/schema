#!/usr/bin/env python3
"""CHANGELOG.md helpers.

  changelog.py release X.Y.Z [DATE] turn [Unreleased] into [X.Y.Z] - DATE and start a new Unreleased
  changelog.py notes X.Y.Z          print the body of one version (for the GitHub release)

Versions are `## [version] - date` headings.
"""
import datetime
import pathlib
import re
import sys

PATH = pathlib.Path(__file__).resolve().parent.parent / "CHANGELOG.md"
VERSION_RE = re.compile(r"^## \[([^\]]+)\](?:\s*-\s*(\S+))?\s*$")


def sections(text):
    """[(version, date, body_lines)] in file order; the preamble is dropped."""
    out = []
    for line in text.splitlines():
        m = VERSION_RE.match(line)
        if m:
            out.append((m.group(1), m.group(2), []))
        elif out and not re.match(r"^\[[^\]]+\]:\s", line):
            out[-1][2].append(line)
    return out


def release(text, version, date):
    if not re.search(r"^## \[Unreleased\]", text, re.M):
        sys.exit("CHANGELOG.md has no ## [Unreleased] section")
    unreleased = next((b for v, _, b in sections(text) if v.lower() == "unreleased"), [])
    if not any(l.startswith("- ") for l in unreleased):
        sys.exit("CHANGELOG.md: nothing under [Unreleased] — add the changes for this release first")
    text = re.sub(r"^## \[Unreleased\].*$", f"## [Unreleased]\n\n## [{version}] - {date}", text, count=1, flags=re.M)
    # link references: Unreleased compares from the new tag; the new version gets its own
    m = re.search(r"^\[Unreleased\]:\s*(\S+)/compare/(\S+)\.\.\.HEAD\s*$", text, re.M)
    if m:
        base, prev = m.group(1), m.group(2)
        text = text.replace(
            m.group(0),
            f"[Unreleased]: {base}/compare/v{version}...HEAD\n[{version}]: {base}/compare/{prev}...v{version}",
        )
    return text


def notes(text, version):
    for v, _, body in sections(text):
        if v == version:
            return "\n".join(body).strip() + "\n"
    sys.exit(f"CHANGELOG.md has no [{version}] section")


def main():
    args = sys.argv[1:]
    text = PATH.read_text()
    if args[:1] == ["release"] and len(args) >= 2:
        date = args[2] if len(args) > 2 else datetime.date.today().isoformat()
        PATH.write_text(release(text, args[1], date))
    elif args[:1] == ["notes"] and len(args) == 2:
        sys.stdout.write(notes(text, args[1].lstrip("v")))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
