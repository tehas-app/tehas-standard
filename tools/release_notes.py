#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""Check a part's release notes against the one shape of the standard.

    release_notes.py --tag T --previous P --repo owner/repo FILE

The repository conventions (std5/repository.md §7) give a part's release
notes one shape: one opening line naming the program, the tag and which
release of its line it is; the heading `### Changes since <previous tag>`,
with one plain sentence per landed change, each ending with that change's
own pull request cited as `owner/repo#N`; the heading `### Known in this
release` or its prerelease variant (`### Known in this alpha`,
`### Known in this beta`), where what does not work yet is said as
behaviour, red tests are counted and never listed by name, and one line
says nothing is known when nothing is; and the line `**Full changelog**:`,
carrying the compare link from the previous tag to this one.

This tool checks what a checker can reach, and no more. It checks that
the opening line names the tag, that the two headings are there, in
order and named for the right tags, that every bullet under Changes ends
with exactly one `owner/repo#N` citation and reads as neither a merge
title nor a version bump, that no line under Known reads as a test name,
that the compare link names the previous tag and the tag, and that no
sentence carries dash punctuation. A bullet may end with its citation in
parentheses followed by at most a full stop. A hyphen inside a word, a
name or a tag is not a punctuation dash; an em dash, an en dash and a
dash standing between words are. A number range inside a sentence is
that sentence's own numbering; only a range standing for the whole
bullet reads as a merge title.

The opening line's line sentence, its audience for a prerelease and its
install line are the repository's own and read the same in every release
of its line: review (§5) holds that, not this tool.

`--repo` names the repository the citations must name. Exit 0 when the
file holds the shape; otherwise each fault is named on its own line, on
stderr, and the exit is 1. A bad command line or an unreadable file
exits 2. Nothing is fetched: the tool reads only the file it is given.
"""
# tehas-standard std5

import argparse
import re
import sys

# owner/repo#N, the citation form. Owner and repository names carry
# letters, digits, dots, underscores and hyphens.
CITATION = re.compile(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+#\d+")
# A bullet's end: its citation in parentheses, at most a full stop after.
CITATION_AT_END = re.compile(r" \((?:[A-Za-z0-9._-]+/[A-Za-z0-9._-]+#\d+)\)\.?$")
# A merge title: a line that names a merge or a set of pull requests
# rather than one change.
MERGE_TITLE = re.compile(r"(?:^\s*merge\b|\bmerge (?:of|pull request)\b|🚂|\btrain\b)",
                         re.IGNORECASE)
# A number range standing for the whole bullet, with at most its
# citation after it, reads as a merge title. A number range inside
# the sentence is the sentence's own numbering, not a merge.
NUMBER_RANGE_TITLE = re.compile(
    r"\A\d+-\d+(?:\s+\([A-Za-z0-9._-]+/[A-Za-z0-9._-]+#\d+\)\.?)?\s*\Z")
# A version bump: the release's own version change, never a change line.
VERSION_BUMP = re.compile(r"\bbumps?\b|\bbumped\b|\bversion bump\b", re.IGNORECASE)
# A test name: an underscored identifier, or a path with ::.
TEST_NAME = re.compile(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+|::")
# Dash punctuation: an em or en dash, or a hyphen standing as punctuation
# between words. A hyphen inside a word, a name or a tag does not match.
DASH = re.compile(r"[—–]|(?<=\s)-(?=\s)")
FULL_CHANGELOG = "**Full changelog**:"
KNOWN_HEADINGS = ("### Known in this release",
                  "### Known in this alpha",
                  "### Known in this beta")


def short(text, width=72):
    """The text for a fault line: clipped, one line."""
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 1] + "…"


def opening_fault(text, tag):
    """The fault when the opening line does not name the tag, else None."""
    for line in text.splitlines():
        if line.strip():
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(tag)}(?![A-Za-z0-9])", line):
                return None
            return f"opening line does not name the tag {tag}"
    return f"opening line does not name the tag {tag}: the file is empty"


def find_heading(lines, wanted):
    """The index of the first line equal to WANTED, or None."""
    for i, line in enumerate(lines):
        if line.strip() == wanted:
            return i
    return None


def section(lines, start):
    """The non-empty lines after heading index START, up to the next
    heading or the full changelog line."""
    out = []
    for i in range(start + 1, len(lines)):
        stripped = lines[i].strip()
        if not stripped:
            continue
        if stripped.startswith("#") or stripped.startswith(FULL_CHANGELOG):
            break
        out.append((i + 1, stripped))
    return out


def change_bullet_faults(number, text, repo):
    """The faults of one bullet under Changes, as lines."""
    faults = []
    body = text[2:].strip() if text.startswith("- ") else text
    if MERGE_TITLE.search(body) or NUMBER_RANGE_TITLE.match(body):
        faults.append(f"line {number}: bullet under Changes reads as a merge title: \"{short(body)}\"")
    elif VERSION_BUMP.search(body):
        faults.append(f"line {number}: bullet under Changes reads as a version bump: \"{short(body)}\"")
    found = CITATION.findall(body)
    ends = bool(CITATION_AT_END.search(body))
    if len(found) != 1 or not ends or found[0].rsplit("#", 1)[0] != repo:
        faults.append(f"line {number}: bullet under Changes lacks exactly one "
                      f"{repo}#N citation at its end: \"{short(body)}\"")
    return faults


def known_line_faults(number, text):
    """The faults of one line under Known, as lines."""
    if TEST_NAME.search(text):
        return [f"line {number}: line under Known reads as a test name: \"{short(text)}\""]
    return []


def compare_faults(text, repo, previous, tag):
    """The faults of the full changelog line, as lines."""
    want = f"https://github.com/{repo}/compare/{previous}...{tag}"
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(FULL_CHANGELOG):
            url = stripped[len(FULL_CHANGELOG):].strip()
            if want not in url:
                return [f"compare link does not name the previous tag and the tag: "
                        f"expected {want}, found \"{short(url)}\""]
            return []
    return [f"compare link missing: the \"{FULL_CHANGELOG} <url>\" line is absent"]


def check(text, tag, previous, repo):
    """The faults of notes file TEXT against the shape, as printable
    lines; empty when the file holds the shape."""
    faults = []
    opening = opening_fault(text, tag)
    if opening:
        faults.append(opening)
    lines = text.splitlines()
    changes_at = find_heading(lines, f"### Changes since {previous}")
    known_at = None
    for wanted in KNOWN_HEADINGS:
        at = find_heading(lines, wanted)
        if at is not None:
            known_at = at
            break
    if changes_at is None:
        standing = next((line.strip() for line in lines
                         if line.strip().startswith("### Changes since ")), None)
        if standing is not None:
            faults.append(f"the Changes heading does not name the previous tag {previous}: "
                          f"\"{standing}\", expected \"### Changes since {previous}\"")
        else:
            faults.append(f"heading missing: \"### Changes since {previous}\"")
    if known_at is None:
        faults.append("heading missing: \"### Known in this release\" or its prerelease "
                      "variant (\"### Known in this alpha\", \"### Known in this beta\")")
    if changes_at is not None and known_at is not None and changes_at > known_at:
        faults.append("headings out of order: the Changes heading must come before the Known heading")
    if changes_at is not None:
        stop = known_at if known_at is not None and known_at > changes_at else None
        for number, stripped in section(lines, changes_at):
            if stop is not None and number > stop:
                break
            if not stripped.startswith("- "):
                continue
            faults += change_bullet_faults(number, stripped, repo)
    if known_at is not None:
        for number, stripped in section(lines, known_at):
            faults += known_line_faults(number, stripped)
    faults += compare_faults(text, repo, previous, tag)
    for number, line in enumerate(text.splitlines(), 1):
        for sentence in re.split(r"(?<=[.!?])(?=\s)", line):
            if DASH.search(sentence):
                faults.append(f"line {number}: dash punctuation in a sentence: \"{short(sentence.strip())}\"")
    return faults


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check a part's release notes against the one shape (std5/repository.md §7).")
    parser.add_argument("--tag", required=True, metavar="T", help="this release's tag")
    parser.add_argument("--previous", required=True, metavar="P", help="the previous tag of the line")
    parser.add_argument("--repo", required=True, metavar="owner/repo",
                        help="the repository the citations name")
    parser.add_argument("file", metavar="FILE", help="the notes file")
    args = parser.parse_args(argv)
    try:
        with open(args.file, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as err:
        print(f"release_notes: {args.file}: {err.strerror}", file=sys.stderr)
        return 2
    faults = check(text, args.tag, args.previous, args.repo)
    for fault in faults:
        print(f"{args.file}: {fault}", file=sys.stderr)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
