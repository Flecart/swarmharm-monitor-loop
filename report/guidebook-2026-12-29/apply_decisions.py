#!/usr/bin/env python3
"""Apply offline review choices to a fresh copy of the ACL manuscript (2026-12-29 v1).

python3 -IB apply_decisions.py MARKED_SOURCE CHANGES_JSON DECISIONS_JSON NEW_SOURCE
Use '-' for an empty decision map. Always start with the original marked source.
--clean accepts remaining edits, including legacy edits, and resolves AI notes.
It refuses to touch a manuscript with active author comments. This is a preview,
not evidence of human approval. No TeX commands are run and no data are uploaded.
--manifest FILE verifies a JSON object mapping source paths to SHA-256 digests.
Include a "changes.json" entry to bind the change list to this source version.
Hidden files, version-control data and supplied review JSONs stay out of copies.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys


LIVE = ("specification.tex", "spec-results.tex", "spec-appendix.tex", "spec-tables.tex")
MARKS = {r"\AIadd", r"\AIdel", r"\AIdelmoved", r"\AInote", r"\ANG"}
DEFS = {r"\def", r"\gdef", r"\edef", r"\xdef", r"\newcommand", r"\renewcommand",
        r"\providecommand", r"\DeclareRobustCommand"}
TOKEN = re.compile(r"%[^\r\n]*|\\(?:[A-Za-z@]+|.)|[{}]", re.S)
SPACE = re.compile(r"(?:\s+|%[^\r\n]*)*")


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def read(path):
    return json.loads(path.read_bytes().decode("utf-8-sig"), object_pairs_hook=unique)


def group(text, start):
    """Return the index after a braced argument. Ignore comments and escaped braces."""
    if not text.startswith("{", start):
        raise ValueError(f"missing braced argument near {text[start:start+32]!r}")
    depth = 1
    for m in TOKEN.finditer(text, start + 1):
        depth += (m[0] == "{") - (m[0] == "}")
        if depth == 0:
            return m.end()
    raise ValueError(f"unclosed argument near {text[start:start+32]!r}")


def definition(text, m):
    # Skip a TeX definition or a LaTeX declaration, including its body.
    pos = SPACE.match(text, m.end()).end()
    if text.startswith("*", pos):
        pos = SPACE.match(text, pos + 1).end()
    if text.startswith("{", pos):
        pos = group(text, pos)
    for token in TOKEN.finditer(text, pos):
        if token[0] == "{":
            return group(text, token.start())
    raise ValueError("incomplete TeX definition")


def edit(text, seen, choices, clean=False):
    """Resolve the manuscript's braced review macros, including nested legacy marks."""
    parts, last, pos = [], 0, 0
    while (m := TOKEN.search(text, pos)):
        cmd, pos = m[0], m.end()
        if cmd in DEFS:
            pos = definition(text, m)
            continue
        if cmd not in MARKS:
            continue
        pos = SPACE.match(text, pos).end()
        tag = ""
        if text.startswith("[", pos):
            close = text.index("]", pos + 1)
            tag = text[pos + 1:close]
            pos = SPACE.match(text, close + 1).end()
        if cmd == r"\AIdelmoved":
            pos = SPACE.match(text, group(text, pos)).end()
        end = group(text, pos)
        body = text[pos + 1:end - 1]
        if cmd == r"\ANG":
            if clean:
                raise ValueError(r"resolve author comments (\ANG) before using --clean")
            pos = end
            continue
        old = cmd in (r"\AIdel", r"\AIdelmoved")
        if tag in seen:
            seen[tag][0 if old else 1] += 1
        elif tag.startswith(("V", "F", "T")):
            raise ValueError(f"unlisted source tag {tag!r}")
        decision = choices.get(tag, "accept" if clean else None)
        parts.append(text[last:m.start()])
        if decision is None:
            parts.extend((text[m.start():pos + 1], edit(body, seen, choices), "}"))
        elif cmd != r"\AInote" and (decision == "reject") == old:
            parts.append(edit(body, seen, choices, clean))
        elif any(t[0] == r"\ANG" for t in TOKEN.finditer(body)):
            raise ValueError(f"decision for {tag!r} would remove an author comment")
        last = pos = end
    return "".join(parts) + text[last:]


def apply(source, changes, decisions, dest, clean=False, manifest=None):
    source = source.resolve(strict=True)
    if dest.resolve().is_relative_to(source) or dest.exists() or dest.is_symlink():
        raise ValueError("choose a new destination outside the original source")
    rows = read(changes)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty reader change list")
    expected = {}
    for row in rows:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str)
                                                for k in ("tag", "before", "after")):
            raise ValueError("invalid change list entry")
        tag = row["tag"]
        if not tag.strip() or tag in expected:
            raise ValueError(f"duplicate or empty tag {tag!r}")
        expected[tag] = [int(bool(row[k] or row.get(k + "Image"))) for k in ("before", "after")]
    choices = {} if decisions == Path("-") else read(decisions)
    if not isinstance(choices, dict):
        raise ValueError("expected a JSON object of decisions")
    for tag, value in choices.items():
        if tag not in expected or value not in ("accept", "reject"):
            raise ValueError(f"invalid decision {tag!r} = {value!r}")

    files = {}
    private = {p.resolve() for p in (changes, decisions, manifest) if p and p != Path("-")}
    for folder, dirs, names in os.walk(source):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
        for name in dirs + names:
            path = Path(folder, name)
            if name.startswith("."):
                continue
            if path.is_symlink():
                raise ValueError(f"unexpected symbolic link {path.relative_to(source)}")
            if path.is_file() and path not in private:
                files[path.relative_to(source).as_posix()] = path.read_bytes()
    if not set(LIVE) <= files.keys():
        raise ValueError(f"missing manuscript files {sorted(set(LIVE) - files.keys())}")
    if manifest:
        hashes = read(manifest)
        if not isinstance(hashes, dict) or not set(LIVE) <= hashes.keys():
            raise ValueError("manifest must cover all four manuscript files")
        for name, digest in hashes.items():
            data = changes.read_bytes() if name == "changes.json" else files.get(name)
            if data is None or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"missing file or SHA-256 mismatch for {name}")

    seen = {tag: [0, 0] for tag in expected}
    for name in LIVE:
        result = edit(files[name].decode("utf-8"), seen, choices, clean)
        if clean and name == "specification.tex":
            result = "\\ifdefined\\clean\\else\\def\\clean{}\\fi\n" + result
        files[name] = result.encode("utf-8")
    for tag in expected:
        if seen[tag] != expected[tag] or not any(seen[tag]):
            raise ValueError(f"{tag!r} expected old/new {expected[tag]}, found {seen[tag]}")

    dest.mkdir(parents=True, exist_ok=False)
    for name, content in files.items():
        out = dest / name
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("xb") as handle:
            handle.write(content)
    pending = len(rows) - len(choices)
    print(f"Copied to {dest}. Applied {len(choices)} decisions. "
          + (f"Preview accepts {pending} undecided changes and legacy edits."
             if clean else f"{pending} changes and legacy edits remain pending."))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for arg in ("source", "changes", "decisions", "dest"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--clean", action="store_true", help="accept all remaining suggestions")
    parser.add_argument("--manifest", type=Path, help="verify hashes before applying changes")
    try:
        apply(**vars(parser.parse_args()))
    except (OSError, ValueError) as error:
        sys.exit(f"Review aborted. {error}")


if __name__ == "__main__":
    main()
