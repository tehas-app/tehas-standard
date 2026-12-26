#!/usr/bin/env python3
# Copyright 2026 Jani Tarvainen
# SPDX-License-Identifier: Apache-2.0
"""The API changes between two commits of a part, from its `api/` files.

Python 3.11 or later and git; no network, no third-party packages.

What it reads, at each of the two commits (contracts C2 and C3):

- the newest `api/surface-<major>.<minor>.txt`: one public name per line;
- `api/commands.txt`: a command per line, its flags and its marks. Only
  what is public is compared: a command marked `building=<feature>`, a flag
  marked `--flag:building=<feature>` and a flag named in
  `internal=<flag>,...` are not, so a feature that ships shows as added;
- every other list `api/<name>.txt` (`events.txt`, `features.txt`, ...),
  one entry per line, except the frozen `<name>-<x.y.z>.txt` records;
- every `api/*.schema.json`: each property's path, type, enum, const,
  `$ref`, whether it is required, and the keywords that bound its values
  (`format`, `pattern`, `minLength`, `maxLength`, `minimum`, `maximum`,
  `exclusiveMinimum`, `exclusiveMaximum`, `multipleOf`, `minItems`,
  `maxItems`, `uniqueItems`, `minProperties`, `maxProperties`). A change
  to a bound says whether it narrowed or widened what the schema accepts,
  when that can be told: a new lower bound above the old narrows, a
  removed `pattern` widens, a changed `pattern` is only changed. Under C3
  a narrowing or a widening is a change to the contract;
- `api/openapi.yaml`: each path and method, its parameters (those of the
  path count for each of its methods), its body, its answers by status with
  their headers, the schema of each of these by media type, and its security
  with the schemes that it names. A `$ref` into the document is followed, and
  one to a file is kept as written, as that file is compared by itself. What
  carries `x-building` is not compared, like a command that is being built.
  Not compared: texts, examples, `servers`, `links`, `callbacks`, `webhooks`
  and `deprecated`. The script reads the part of YAML that such a document
  needs, and refuses any other with its line and column (class Yaml).

Lines that are empty or start `#` are comments. A name is compared as
written, so a reworded comment is no change.

What it writes: Markdown (or JSON with `--format json`) listing what was
added, removed and changed. A CI job appends it to the job summary on every
pull request; a release workflow writes it as "API changes in vX.Y.Z".

When it knows what kind of release the head is (`--kind`, or `--from` and
`--to` versions), it marks what C4 and C3 forbid:

- a major: nothing is marked;
- a minor: every removal and change is marked (only additions are allowed),
  and of a route also an addition that callers must send: a required
  parameter, body or property of a body;
- a patch: every difference is marked (a patch changes no surface).

A pre-release is judged as the release it leads to: `2.0.0-alpha.2` is a
major, `2.1.0-beta.1` a minor.

Exit 0, or 1 with `--strict` when something is marked, or 2 on a usage or
git error, or when a file at the head can't be read. An `openapi.yaml` at the
base that can't be read is said, and its routes are not compared.

    api_changes.py --base v2.0.0 --head HEAD --to 2.1.0
    api_changes.py --base origin/main            # head: the working tree
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
import typing
from dataclasses import dataclass, field

SURFACE = re.compile(r"surface-([0-9]+)\.([0-9]+)\.txt")
FROZEN = re.compile(r".+-[0-9]+\.[0-9]+\.[0-9]+\.txt")
SEMVER = re.compile(
    r"v?([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?"
)
KINDS = ("major", "minor", "patch")
OPENAPI = "openapi.yaml"


class Failure(Exception):
    """A usage or git error: exit 2."""


# --- reading a commit ------------------------------------------------------


class Tree:
    """The `api/` files of one commit, or of the working tree."""

    def __init__(self, repo: pathlib.Path, ref: str | None, api: str):
        self.repo, self.ref, self.api = repo, ref, api.strip("/")

    def names(self) -> list[str]:
        """The file names directly under `api/`."""
        if self.ref is None:
            folder = self.repo / self.api
            if not folder.is_dir():
                return []
            return sorted(p.name for p in folder.iterdir() if p.is_file())
        git(self.repo, "rev-parse", "--verify", "--quiet", f"{self.ref}^{{commit}}")
        out = git(self.repo, "ls-tree", "--name-only", self.ref, "--", f"{self.api}/")
        prefix = f"{self.api}/"
        return sorted(line[len(prefix):] for line in out.splitlines()
                      if line.startswith(prefix) and "/" not in line[len(prefix):])

    def read(self, name: str) -> str:
        if self.ref is None:
            return (self.repo / self.api / name).read_text(encoding="utf-8")
        return git(self.repo, "show", f"{self.ref}:{self.api}/{name}")


def git(repo: pathlib.Path, *args: str) -> str:
    run = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                         text=True)
    if run.returncode != 0:
        why = run.stderr.strip() or f"exit {run.returncode}"
        raise Failure(f"git {' '.join(args)}: {why}")
    return run.stdout


def entries(text: str) -> list[str]:
    """The lines of a list that are not comments, stripped, in order."""
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.append(line)
    return out


# --- reading api/openapi.yaml -----------------------------------------------

# The words that one reader of YAML takes for a string and another for a
# boolean, nothing or a number.
DOUBTFUL = re.compile(
    r"~|yes|no|on|off|[Tt]rue|TRUE|[Ff]alse|FALSE|[Nn]ull|NULL"
    r"|[-+]?\.(?:inf|nan)|[-+]?0[0-9_]+|[-+]?0[xob][0-9a-f_]+|\+[0-9.].*|[-+]?[0-9][0-9_]*_[0-9_.]*"
    r"|[-+]?[0-9]+(?::[0-5]?[0-9])+|[-+]?(?:[0-9]+\.|\.[0-9]+)(?:e[-+]?[0-9]+)?",
    re.IGNORECASE)
NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(\.[0-9]+)?([eE][-+]?[0-9]+)?")
WORDS = {"true": True, "false": False, "null": None}
ESCAPES = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "0": "\0"}
HEADER = re.compile(r"([|>])(?:([1-9])([-+]?)|([-+])([1-9]?))?")
DEEP = 60


class Yaml:
    """The part of YAML that an OpenAPI document needs, read as YAML 1.2.

    Maps and lists by their indentation, plain and quoted scalars over one or
    more lines, `|` and `>` texts, lists and maps in brackets, and a value
    named with `&name` that `*name` repeats further down. What is not read is
    refused with its line and never guessed at: tabs, tags, merge keys, `?`
    keys, a key given twice, a second document, and a plain word that readers
    of YAML take differently (`no`, `010`).
    A key is always its text, as in JSON: `200:` is "200".
    """

    def __init__(self, text: str):
        self.lines = text.removesuffix("\n").split("\n")
        self.is_ended = text.endswith("\n")
        self.at = 0
        self.names: set[str] = set()
        self.named: dict[str, object] = {}  # those whose value is read
        for i, line in enumerate(self.lines):
            if (bad := re.search(r"[^\x20-\x7e\x85\xa0-\ud7ff\ue000-\ufefe\uff00-\ufffd\U00010000-\U0010ffff]", line)):
                self.refuse("a tab" if bad.group() == "\t" else f"the character {ascii(bad.group())}", i,
                            bad.start())

    def refuse(self, why: str, line: int | None = None, column: int | None = None) -> typing.NoReturn:
        line = min(self.at if line is None else line, len(self.lines) - 1)
        if column is None:
            column = len(self.lines[line]) - len(self.lines[line].lstrip())
        raise Failure(f"line {line + 1}, column {column + 1}: {why}")

    def read(self) -> object:
        if self.look() and self.lines[self.at].split(" #")[0].rstrip() == "---":
            self.at += 1
        if not self.look() or self.is_item(self.indent()) or self.key(self.indent()) is None:
            self.refuse("no key: the document is a map")
        value = self.mapping(self.indent(), 0)
        if self.look():
            self.refuse("this does not belong to what is above it")
        return value

    def look(self) -> bool:
        """Goes to the next line that says something. False at the end."""
        while self.at < len(self.lines):
            if (line := self.lines[self.at].strip()) and not line.startswith("#"):
                if re.match(r"(---|\.\.\.)( |$)", self.lines[self.at]) and self.at and any(
                        x.strip() and not x.startswith("#") for x in self.lines[:self.at]):
                    self.refuse("a second document")
                return True
            self.at += 1
        return False

    def indent(self) -> int:
        line = self.lines[self.at]
        return len(line) - len(line.lstrip())

    def node(self, above: int, depth: int) -> object:
        """What begins on this line, as part of something indented by `above`."""
        if depth > DEEP:
            self.refuse(f"more than {DEEP} levels")
        column = self.indent()
        if self.is_item(column):
            return self.sequence(column, depth)
        if self.key(column) is not None:
            return self.mapping(column, depth)
        return self.value(column, above, depth)

    def is_item(self, column: int) -> bool:
        return re.match(r"-( |$)", self.lines[self.at][column:]) is not None

    def sequence(self, column: int, depth: int) -> list:
        out = []
        while self.look() and self.indent() == column and self.is_item(column):
            line = self.lines[self.at]
            rest, name = self.naming(line[column + 1:])
            if not rest.strip() or rest.lstrip().startswith("#"):
                self.at += 1
                out.append(self.node(column, depth + 1) if self.look() and self.indent() > column else None)
            else:
                # What follows the dash stands there as on a line of its own.
                self.lines[self.at] = line[:column] + " " + rest
                if name and (self.is_item(self.indent()) or self.key(self.indent()) is not None):
                    self.refuse(f"'&{name}' before a key or a dash of the same line")
                out.append(self.node(column, depth + 1))
            self.keep(name, out[-1])
            self.shallower(column)
        return out

    def naming(self, rest: str) -> tuple[str, str]:
        """What follows a `&name`, at the same places of the line, and that name."""
        found = re.match(r" *&([A-Za-z0-9_-]+)(?= |$)", rest)
        if not found:
            return rest, ""
        if found[1] in self.names:
            self.refuse(f"'&{found[1]}' is there twice")
        self.names.add(found[1])
        return " " * found.end() + rest[found.end():], found[1]

    def keep(self, name: str, value: object) -> None:
        if name:
            self.named[name] = value

    def shallower(self, column: int) -> None:
        if self.look() and self.indent() > column:
            self.refuse("this does not belong to what is above it")

    def key(self, column: int) -> tuple[str, int] | None:
        """The key that the line has at `column`, and where its value begins."""
        line = self.lines[self.at]
        if line[column] in "\"'":
            begun = self.at
            text, end = self.quoted(column)
            is_key = self.at == begun and re.match(r" *:( |$)", line[end:])
            self.at = begun
            return (text, line.index(":", end) + 1) if is_key else None
        if line[column] in "[{":
            return None
        found = re.match(r"((?:(?! #|:(?: |$)).)+):(?= |$)", line[column:])
        if not found:
            return None
        name = found[1].rstrip()
        if name[0] in "&*!|>%@`,]}#" or re.match(r"[?-]( |$)", name) or name == "<<":
            self.refuse(f"{name.split()[0]!r} where a key is")
        return name, column + found.end()

    def mapping(self, column: int, depth: int) -> dict:
        out: dict = {}
        while self.look() and self.indent() == column:
            found = None if self.is_item(column) else self.key(column)
            if found is None:
                self.refuse("no key, where the lines above have one")
            name, end = found
            if name in out:
                self.refuse(f"the key {name!r} is there twice")
            rest, label = self.naming(self.lines[self.at][end:])
            if rest.strip() and not rest.lstrip().startswith("#"):
                out[name] = self.value(end + len(rest) - len(rest.lstrip()), column, depth)
            else:
                self.at += 1
                is_there = self.look() and (self.indent() > column or self.indent() == column and self.is_item(column))
                out[name] = self.node(column, depth + 1) if is_there else None
            self.keep(label, out[name])
            self.shallower(column)
        return out

    def value(self, column: int, above: int, depth: int) -> object:
        """A scalar or something in brackets. It ends with its line."""
        first = self.lines[self.at][column]
        if first in "|>":
            return self.block(column, above)
        if first in "\"'":
            text, end = self.quoted(column, above)
        elif first in "[{":
            text, end = self.bracket(column, depth)
        elif first == "*":
            found = re.match(r"\*([A-Za-z0-9_-]+)(?= |$)", self.lines[self.at][column:])
            if not found or found[1] not in self.named:
                self.refuse("'*' with no such '&' above", column=column)
            text, end = self.named[found[1]], column + found.end()
        elif first in "&!%@`,]}#" or re.match(r"[?:-]( |$)", self.lines[self.at][column:]):
            self.refuse(f"{first!r} where a value is", column=column)
        else:
            return self.plain(column, above)
        if not re.fullmatch(r" *| +#.*", self.lines[self.at][end:]):
            self.refuse("more after the end of a value", column=end)
        self.at += 1
        return text

    def plain(self, column: int, above: int) -> object:
        begun, words, blank = self.at, "", 0
        text, begins = self.lines[self.at][column:], column
        while True:
            is_last = " #" in text
            text = text.split(" #")[0].rstrip()
            if (colon := re.search(r":( |$)", text)):
                self.refuse("': ' in a plain text begins a key: quote the text, or write it with '>-'",
                            column=begins + colon.start())
            text = text.lstrip()
            words += ("\n" * blank or " ") * bool(words) + text
            self.at += 1
            blank = 0
            while self.at < len(self.lines) and not self.lines[self.at].strip():
                self.at += 1
                blank += 1
            if (is_last or self.at == len(self.lines) or self.indent() <= above
                    or self.lines[self.at].lstrip().startswith("#")):
                break
            text, begins = self.lines[self.at], 0
        return self.word(words, begun, column)

    def word(self, text: str, line: int | None = None, column: int | None = None) -> object:
        if text in WORDS:
            return WORDS[text]
        if (number := NUMBER.fullmatch(text)):
            return float(text) if number[1] or number[2] else int(text)
        if DOUBTFUL.fullmatch(text):
            self.refuse(f"{text!r} is a word to one reader of YAML and something else to another: "
                        "quote it, or write true, false, null or a plain number", line, column)
        return text

    def quoted(self, column: int, above: int = -1) -> tuple[str, int]:
        """The text in quotes that begins at `column`, and where its last line goes on."""
        begun, mark = self.at, self.lines[self.at][column]
        line, i, out = self.lines[self.at], column + 1, ""
        hard = 0  # what is before it came from an escape, and is no blank at a line's end
        while True:
            if i >= len(line):
                blank = 0
                out = out[:hard] + out[hard:].rstrip(" ")
                self.at += 1
                while self.at < len(self.lines) and not self.lines[self.at].strip():
                    self.at += 1
                    blank += 1
                if self.at == len(self.lines) or self.indent() <= above:
                    self.refuse("the quote never ends", begun, column)
                out += "\n" * blank or " "
                hard, line, i = len(out), self.lines[self.at], self.indent()
            elif line[i] == mark == "'" and line[i + 1:i + 2] == "'":
                out, i = out + "'", i + 2
            elif line[i] == mark:
                return out, i + 1
            elif line[i] == "\\" and mark == '"':
                code = re.match(r"x([0-9a-fA-F]{2})|u([0-9a-fA-F]{4})", line[i + 1:])
                if code:
                    number = int(code[1] or code[2], 16)
                    if 0xD800 <= number < 0xE000:
                        self.refuse("half of a character: write the character itself", column=i)
                    out, i = out + chr(number), i + 1 + code.end()
                elif line[i + 1:i + 2] in ESCAPES and i + 1 < len(line):
                    out, i = out + ESCAPES[line[i + 1]], i + 2
                else:
                    self.refuse(f"{line[i:i + 2]!r} in a quoted text", column=i)
                hard = len(out)
            else:
                out, i = out + line[i], i + 1

    def block(self, column: int, above: int) -> str:
        """A text after `|` or `>`."""
        head = self.lines[self.at][column:]
        found = HEADER.fullmatch(re.sub(r"( +#.*| *)$", "", head))
        if not found:
            self.refuse(f"{head!r} at the head of a text", column=column)
        chomp = found[3] or found[4] or ""
        self.at += 1
        deep = max(above, 0) + int(found[2] or found[5]) if found[2] or found[5] else None
        lines: list[str] = []
        while self.at < len(self.lines):
            line = self.lines[self.at]
            if line.strip():
                if deep is None:
                    deep = self.indent()
                    if deep > above and any(len(x) > deep for x in lines):
                        self.refuse("an empty line above has more blanks than the text")
                if self.indent() < deep or deep <= above:
                    if not any(x.strip() for x in lines):
                        deep = None
                    break
            lines.append(line)
            self.at += 1
        lines = ["" if deep is None else line[deep:] for line in lines]
        # The last line of a file may have no end of its own.
        is_cut = self.at == len(self.lines) and not self.is_ended
        count = len(lines)
        while lines and not lines[-1]:
            lines.pop()
        ends = count - len(lines)
        if found[1] == "|":
            out = "\n".join(lines)
        else:
            out = lines[0] if lines else ""
            blank, last = (0, lines[0]) if lines and lines[0] else (1, None)
            for line in lines[1:]:
                if not line:
                    blank += 1
                    continue
                if last is None:  # nothing but empty lines before it
                    out = "\n" * blank + line
                elif line[0] == " " or last[0] == " ":
                    out += "\n" * (blank + 1) + line
                else:
                    out += ("\n" * blank or " ") + line
                blank, last = 0, line
        if chomp == "+":
            return out + "\n" * max(ends + bool(lines) - is_cut, 0)
        return out + "\n" * (chomp == "" and bool(lines) and not (is_cut and not ends))

    def bracket(self, column: int, depth: int) -> tuple[object, int]:
        """A list or a map in brackets, over as many lines as it takes."""
        if depth > DEEP:
            self.refuse(f"more than {DEEP} levels")
        begun, is_map = self.at, self.lines[self.at][column] == "{"
        end = "}" if is_map else "]"
        out: typing.Any = {} if is_map else []
        i = self.gap(column + 1, begun)
        while self.lines[self.at][i] != end:
            line = self.at
            value, i = self.flow(i, depth)
            i = self.gap(i, begun)
            if is_map:
                if self.lines[self.at][i] != ":" or self.at != line or not isinstance(value, Text):
                    self.refuse("no key with a value, inside '{'", column=i)
                if value in out:
                    self.refuse(f"the key {str(value)!r} is there twice")
                if value == "<<":
                    self.refuse("'<<' where a key is")
                i = self.gap(i + 1, begun)
                if self.lines[self.at][i] in ",}":
                    self.refuse("no key with a value, inside '{'", column=i)
                out[str(value)], i = self.flow(i, depth)
                i = self.gap(i, begun)
                out[str(value)] = self.said(out[str(value)])
            else:
                out.append(self.said(value))
            if self.lines[self.at][i] == ",":
                i = self.gap(i + 1, begun)
            elif self.lines[self.at][i] != end:
                self.refuse(f"no ',' and no '{end}'", column=i)
        return out, i + 1

    def said(self, value: object) -> object:
        if isinstance(value, Text):
            return str(value) if value.is_quoted else self.word(str(value))
        return value

    def gap(self, i: int, begun: int) -> int:
        """The next place inside brackets that says something."""
        while True:
            line = self.lines[self.at]
            while line[i:i + 1] == " ":
                i += 1
            if i < len(line) and not (line[i] == "#" and (i == 0 or line[i - 1] == " ")):
                return i
            self.at, i = self.at + 1, 0
            if self.at == len(self.lines):
                self.refuse("the bracket never ends", begun)

    def flow(self, i: int, depth: int) -> tuple[object, int]:
        line = self.lines[self.at]
        if line[i] in "[{":
            return self.bracket(i, depth + 1)
        if line[i] in "\"'":
            text, i = self.quoted(i)
            return Text(text, True), i
        found = re.match(r"(?:(?! #|:(?:[ ,\[\]{}]|$))[^,\[\]{}])+", line[i:])
        if not found or found[0][0] in "&*!|>%@`#" or re.match(r"[?-]( |$)", found[0]):
            self.refuse(f"{line[i]!r} inside brackets", column=i)
        return Text(found[0].rstrip(), False), i + found.end()


class Text(str):
    """A scalar inside brackets, before it is known whether it is a key."""

    is_quoted: bool

    def __new__(cls, text: str, is_quoted: bool) -> "Text":
        self = super().__new__(cls, text)
        self.is_quoted = is_quoted
        return self


# --- what a commit's API is ------------------------------------------------


@dataclass
class Api:
    surface_file: str | None = None
    surface: list[str] = field(default_factory=list)
    commands: dict[str, "Command"] = field(default_factory=dict)
    lists: dict[str, list[str]] = field(default_factory=dict)
    schemas: dict[str, dict[str, dict]] = field(default_factory=dict)
    routes: dict[str, "Facts"] | None = None
    unread: str = ""  # why `routes` is None though the document is there


def load(tree: Tree) -> Api:
    api = Api()
    names = tree.names()
    surfaces = [(tuple(map(int, m.groups())), n) for n in names
                if (m := SURFACE.fullmatch(n))]
    if surfaces:
        api.surface_file = max(surfaces)[1]
        api.surface = entries(tree.read(api.surface_file))
    for name in names:
        if name == "commands.txt":
            api.commands = commands(tree.read(name))
        elif (name.endswith(".txt") and not SURFACE.fullmatch(name)
              and not FROZEN.fullmatch(name)):
            api.lists[name] = entries(tree.read(name))
        elif name.endswith(".schema.json"):
            try:
                doc = json.loads(tree.read(name))
            except json.JSONDecodeError as err:
                raise Failure(f"{tree.api}/{name} at {tree.ref or 'the working tree'}"
                              f": not JSON ({err})") from err
            api.schemas[name] = doc
        elif name == OPENAPI:
            try:
                api.routes = routes(Yaml(tree.read(name)).read())
            except Failure as err:
                api.unread = f"{tree.api}/{name} at {tree.ref or 'the working tree'}: {err}"
    return api


@dataclass
class Command:
    public: bool
    flags: dict[str, bool]  # flag -> public


def commands(text: str) -> dict[str, Command]:
    """`api/commands.txt`: the command words, then its flags and marks.

    A line is `<command> [<subcommand>] [--flag[:building=f] ...]
    [building=f] [internal=--a,--b]`; the words before the first flag or
    mark name the command.
    """
    out: dict[str, Command] = {}
    for line in entries(text):
        words: list[str] = []
        flags: dict[str, bool] = {}
        public, internal = True, set()
        for token in line.split():
            if token.startswith("-"):
                name, _, mark = token.partition(":")
                flags[name] = not mark.startswith("building=")
            elif token.startswith("building="):
                public = False
            elif token.startswith("internal="):
                internal |= {f for f in token[len("internal="):].split(",") if f}
            elif "=" in token or flags:
                raise Failure(f"api/commands.txt: cannot read {token!r} in {line!r}")
            else:
                words.append(token)
        for name in internal:
            flags[name] = False
        out[" ".join(words)] = Command(public, flags)
    return out


LOWER = ("minLength", "minimum", "exclusiveMinimum", "minItems", "minProperties")
UPPER = ("maxLength", "maximum", "exclusiveMaximum", "maxItems", "maxProperties")
SHAPE = ("format", "pattern", "multipleOf", "uniqueItems")  # direction only when added or removed
BOUNDS = SHAPE + LOWER + UPPER


def direction(key: str, old: object, new: object) -> str:
    """"narrowed", "widened" or "" for a change to a bound."""
    if key == "uniqueItems":
        old, new = (old or None), (new or None)  # false is no bound
    if old is None:
        return "narrowed"
    if new is None:
        return "widened"
    numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (old, new))
    if key in LOWER and numbers:
        return "narrowed" if new > old else "widened"
    if key in UPPER and numbers:
        return "narrowed" if new < old else "widened"
    return ""


COMPOSITIONS = ("allOf", "anyOf", "oneOf")
NESTED = ("properties", "$defs")
FOLLOWED = ("items", *COMPOSITIONS)


def same(a: object, b: object) -> bool:
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def aligned(base: object, head: object) -> object:
    """`head` with each composition's branches put in `base`'s order where
    they can be paired, so reordering branches is no change. A head branch
    identical to a base branch takes that branch's index; the branches
    left over fill the indexes left over in their own order, and are
    compared there; extra head branches follow. The walk goes on into
    paired properties, items, `$defs` and branches."""
    if not (isinstance(base, dict) and isinstance(head, dict)):
        return head
    out = dict(head)
    for key in NESTED:
        if isinstance(base.get(key), dict) and isinstance(head.get(key), dict):
            out[key] = {name: aligned(base[key].get(name), sub) for name, sub in head[key].items()}
    if isinstance(base.get("items"), dict) and isinstance(head.get("items"), dict):
        out["items"] = aligned(base["items"], head["items"])
    for key in COMPOSITIONS:
        was, now = base.get(key), head.get(key)
        if not (isinstance(was, list) and isinstance(now, list)):
            continue
        slots: list[object] = [None] * len(was)
        taken, left = set(), []
        for branch in now:
            match = next((i for i, b in enumerate(was) if i not in taken and same(b, branch)), None)
            if match is None:
                left.append(branch)
            else:
                taken.add(match)
                slots[match] = branch
        free = [i for i in range(len(was)) if i not in taken]
        for i, branch in zip(free, left):
            slots[i] = aligned(was[i], branch)
        extra = left[len(free):]
        # a branch with no partner stays a gap (None), so the branches after
        # it keep their indexes and its own paths read as removed
        out[key] = slots + extra
    return out


def flatten(doc: object, path: str = "", required: bool = False,
            out: dict[str, dict] | None = None) -> dict[str, dict]:
    """Each property of a JSON Schema by its path: `a.b`, `a[]` for items.

    The root is `.`. Each branch of a composition has a path of its own,
    `oneOf[1].source`, so a change in one branch is never hidden by
    another; `$defs` entries are walked as `$defs.<name>`. A `$ref` is
    kept as written, not followed, so a change in the referenced file
    shows there. Before the walk, branches are paired (aligned()), so a
    reorder is no change.
    """
    out = {} if out is None else out
    if not isinstance(doc, dict):
        return out
    here = out.setdefault(path or ".", {})
    if path:
        here["required"] = here.get("required", False) or required
    for key in ("type", "const", "$ref") + BOUNDS:
        if key in doc:
            here[key] = doc[key]
    if "enum" in doc and isinstance(doc["enum"], list):
        here["enum"] = sorted(json.dumps(v, sort_keys=True) for v in doc["enum"])
    needed = set(doc.get("required", []) if isinstance(doc.get("required"), list)
                 else [])
    props = doc.get("properties")
    if isinstance(props, dict):
        for name, sub in props.items():
            flatten(sub, f"{path}.{name}" if path else name, name in needed, out)
    items = doc.get("items")
    if isinstance(items, dict):
        flatten(items, f"{path}[]" if path else "[]", False, out)
    for key in ("allOf", "anyOf", "oneOf"):
        for i, sub in enumerate(doc.get(key, []) if isinstance(doc.get(key), list) else []):
            flatten(sub, f"{path}.{key}[{i}]" if path else f"{key}[{i}]", False, out)
    defs = doc.get("$defs")
    if isinstance(defs, dict):
        for name, sub in defs.items():
            flatten(sub, f"$defs.{name}", False, out)
    return out


# --- the delta -------------------------------------------------------------


@dataclass
class Change:
    where: str      # "surface", "commands", "events.txt", "x.schema.json"
    what: str       # "added", "removed", "changed"
    name: str
    detail: str = ""
    marked: str = ""  # why C3/C4 forbids it for this release, or empty
    breaks: str = ""  # why callers can't take it, though it is added
    part: str = ""  # of a route: what changed, without where

    def as_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v and k not in ("breaks", "part")}


def diff(base: Api, head: Api) -> list[Change]:
    out: list[Change] = []
    out += diff_names("surface", base.surface, head.surface)
    out += diff_commands(base.commands, head.commands)
    for name in sorted(base.lists.keys() | head.lists.keys()):
        if name not in head.lists:
            out.append(Change(name, "removed", name, "the list"))
        elif name not in base.lists:
            out.append(Change(name, "added", name, "the list"))
        out += diff_names(name, base.lists.get(name, []), head.lists.get(name, []))
    for name in sorted(base.schemas.keys() | head.schemas.keys()):
        if name not in head.schemas:
            out.append(Change(name, "removed", name, "the schema"))
        elif name not in base.schemas:
            out.append(Change(name, "added", name, "the schema"))
        else:
            was, now = base.schemas[name], head.schemas[name]
            out += diff_schema(name, flatten(was), flatten(aligned(was, now)))
    if base.unread:
        pass  # said by note_of()
    elif (base.routes is None) != (head.routes is None):
        out.append(Change(OPENAPI, "added" if base.routes is None else "removed", OPENAPI, "the document"))
    elif base.routes is not None and head.routes is not None:
        out += diff_routes(OPENAPI, base.routes, head.routes)
    return out


def diff_commands(base: dict[str, Command], head: dict[str, Command]
                  ) -> list[Change]:
    out: list[Change] = []
    for name in sorted(base.keys() | head.keys()):
        was, now = base.get(name), head.get(name)
        was_public = bool(was and was.public)
        now_public = bool(now and now.public)
        if was_public and not now_public:
            out.append(Change("commands", "removed", name,
                              "now building" if now else ""))
            continue
        if now_public and not was_public:
            assert now is not None
            flags = sorted(f for f, public in now.flags.items() if public)
            detail = ("was building; " if was else "") + " ".join(flags)
            out.append(Change("commands", "added", name, detail.strip("; ")))
            continue
        if not (was_public and now_public):
            continue
        assert was is not None and now is not None
        old = {f for f, public in was.flags.items() if public}
        new = {f for f, public in now.flags.items() if public}
        for flag in sorted(new - old):
            out.append(Change("commands", "added", f"{name} {flag}",
                              "flag, was building or internal" if flag in was.flags
                              else "flag"))
        for flag in sorted(old - new):
            out.append(Change("commands", "removed", f"{name} {flag}",
                              "flag, now building or internal" if flag in now.flags
                              else "flag"))
    return out


def diff_names(where: str, base: list[str], head: list[str]) -> list[Change]:
    was, now = set(base), set(head)
    return ([Change(where, "added", n) for n in head if n not in was]
            + [Change(where, "removed", n) for n in base if n not in now])


def diff_schema(where: str, base: dict[str, dict], head: dict[str, dict]
                ) -> list[Change]:
    out: list[Change] = []
    for path in sorted(base.keys() | head.keys()):
        if path not in head:
            out.append(Change(where, "removed", path))
            continue
        if path not in base:
            out.append(Change(where, "added", path, describe(head[path])))
            continue
        was, now = base[path], head[path]
        for key in ("type", "const", "$ref"):
            if was.get(key) != now.get(key):
                out.append(Change(where, "changed", path,
                                  f"{key}: {show(was.get(key))} -> {show(now.get(key))}"))
        for key in BOUNDS:
            if was.get(key) != now.get(key):
                way = direction(key, was.get(key), now.get(key))
                if way or key != "uniqueItems":
                    out.append(Change(where, "changed", path,
                                      f"{key}: {show(was.get(key))} -> {show(now.get(key))}"
                                      + (f", {way}" if way else "")))
        old, new = set(was.get("enum", [])), set(now.get("enum", []))
        if "enum" not in was and "enum" in now:
            out.append(Change(where, "changed", path,
                              f"enum: none -> {', '.join(sorted(new))}, narrowed"))
        elif "enum" in was and "enum" not in now:
            out.append(Change(where, "changed", path,
                              f"enum: {', '.join(sorted(old))} -> none, widened"))
        elif "enum" in was:
            for value in sorted(new - old):
                out.append(Change(where, "added", path, f"enum value {value}"))
            for value in sorted(old - new):
                out.append(Change(where, "removed", path, f"enum value {value}"))
        if was.get("required", False) != now.get("required", False):
            out.append(Change(where, "changed", path,
                              "now required" if now.get("required") else "now optional"))
    return out


def describe(prop: dict) -> str:
    bits = []
    if "type" in prop:
        bits.append(f"type {show(prop['type'])}")
    if prop.get("required"):
        bits.append("required")
    return ", ".join(bits)


def show(value: object) -> str:
    return "none" if value is None else json.dumps(value)


# --- what an OpenAPI document says --------------------------------------------

METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
Facts = dict[str, dict]


def routes(doc: object) -> dict[str, Facts]:
    """Each public operation, `GET /a/{b}`, with its parts by name: "" for
    itself, then `query limit`, `body application/json`, `200`,
    `200 header Retry-After`, each property of a schema after those."""
    if not isinstance(doc, dict) or not isinstance(doc.get("paths", {}), dict):
        raise Failure("no OpenAPI document: `paths` is a map")
    out: dict[str, Facts] = {}
    for path, item in (doc.get("paths") or {}).items():
        item = whole(doc, item)
        for method in METHODS:
            deed = item.get(method)
            # One that is being built is not public yet (C6).
            if isinstance(deed, dict) and not deed.get("x-building", item.get("x-building")):
                out[f"{method.upper()} {path}"] = operation(doc, item, deed)
    return out


def whole(doc: dict, part: object, seen: tuple[str, ...] = ()) -> dict:
    """`part`, or what its `$ref` into the document points to."""
    if not isinstance(part, dict):
        return {}
    ref = part.get("$ref")
    if not isinstance(ref, str) or not ref.startswith("#"):
        return part
    if ref in seen:
        raise Failure(f"{ref} points to itself")
    return whole(doc, target(doc, ref), (*seen, ref))


def target(doc: dict, ref: str) -> object:
    at: object = doc
    for name in ref.removeprefix("#").split("/")[1:]:
        name = name.replace("~1", "/").replace("~0", "~")
        if not isinstance(at, dict) or name not in at:
            raise Failure(f"{ref} points to nothing")
        at = at[name]
    return at


def followed(doc: dict, schema: object, seen: tuple[str, ...] = ()) -> object:
    """The schema with what each `$ref` into the document points to in its
    place. One to a file is kept, as that file is compared by itself; so is
    one that is inside what it points to."""
    if isinstance(schema, list):
        return [followed(doc, part, seen) for part in schema]
    if not isinstance(schema, dict):
        return schema
    ref = schema.get("$ref")
    if isinstance(ref, str) and ref.startswith("#") and ref not in seen:
        there = followed(doc, target(doc, ref), (*seen, ref))
        beside = {k: v for k, v in schema.items() if k not in ("$ref", "description", "summary")}
        return {"allOf": [there, followed(doc, beside, seen)]} if beside else there
    return {key: followed(doc, part, seen) if key in FOLLOWED else
            {name: followed(doc, sub, seen) for name, sub in part.items()}
            if key in NESTED and isinstance(part, dict) else part
            for key, part in schema.items()}


def operation(doc: dict, item: dict, deed: dict) -> Facts:
    out: Facts = {"": {"security": secured(doc, deed.get("security", doc.get("security", [])))}}

    def shaped(name: str, part: dict) -> None:
        """The schema of a parameter, a header or a media type."""
        if "schema" in part:
            out[name]["schema"] = followed(doc, part["schema"])

    def media(name: str, part: dict) -> None:
        for kind, one in (part.get("content") or {}).items():
            out[f"{name} {kind.lower()}"] = {}
            shaped(f"{name} {kind.lower()}", whole(doc, one))

    parameters = {}
    for one in (*(item.get("parameters") or []), *(deed.get("parameters") or [])):
        one = whole(doc, one)
        parameters[f"{one.get('in')} {one.get('name')}"] = one
    for name, one in parameters.items():
        out[name] = {"required": one.get("required") is True,
                     **{key: one[key] for key in ("style", "explode", "allowReserved") if key in one}}
        shaped(name, one)
        media(name, one)
    if "requestBody" in deed:
        body = whole(doc, deed["requestBody"])
        out["body"] = {"required": body.get("required") is True}
        media("body", body)
    for status, answer in (deed.get("responses") or {}).items():
        answer = whole(doc, answer)
        out[status] = {}
        media(status, answer)
        for header, one in (answer.get("headers") or {}).items():
            one = whole(doc, one)
            out[f"{status} header {header.lower()}"] = {"required": one.get("required") is True}
            shaped(f"{status} header {header.lower()}", one)
            media(f"{status} header {header.lower()}", one)
    return out


def secured(doc: dict, security: object) -> list[str]:
    """Each way in, in a form that its order does not change."""
    schemes = (doc.get("components") or {}).get("securitySchemes") or {}

    def scheme(name: str) -> dict:
        if name not in schemes:
            raise Failure(f"the security scheme {name!r} is not in the document")
        return {k: v for k, v in whole(doc, schemes[name]).items() if k != "description"}

    ways = [{name: [sorted(scopes or []), scheme(name)] for name, scopes in way.items()}
            for way in security or []]
    return sorted(json.dumps(way, sort_keys=True) for way in ways)


def diff_routes(where: str, base: dict[str, Facts], head: dict[str, Facts]) -> list[Change]:
    out: list[Change] = []
    for name in sorted(base.keys() | head.keys()):
        if name not in head or name not in base:
            out.append(Change(where, "removed" if name in base else "added", name))
            continue
        was, now = base[name], head[name]
        for part in sorted(was.keys() | now.keys()):
            full = f"{name} {part}".rstrip()
            if part not in now:
                if not is_under(part, was, now):
                    out.append(Change(where, "removed", full, part=part))
                continue
            if part not in was:
                is_needed = bool(now[part].get("required")) and " header " not in part
                if not is_under(part, now, was):
                    out.append(Change(where, "added", full, "required" if is_needed else "",
                                      breaks="an asker without it is refused" if is_needed else "", part=part))
                continue
            out += diff_part(where, full, was[part], now[part], part.split(" ")[0])
    return gathered(out)


def gathered(changes: list[Change]) -> list[Change]:
    """The same change in more than three places, as of a shape that many
    answers share, is told once, with their number and the first of them."""
    alike: dict[tuple, list[Change]] = {}
    for i, c in enumerate(changes):
        alike.setdefault((c.what, c.part or i, c.detail, c.breaks), []).append(c)
    out = []
    for same_ones in alike.values():
        first, many = same_ones[0], len(same_ones)
        if many > 3:
            places = f"in {many} places, the first {first.name.removesuffix(first.part).rstrip()}"
            first.name, first.detail = first.part, "; ".join(x for x in (first.detail, places) if x)
            same_ones = [first]
        out += same_ones
    return out


def is_under(part: str, one: Facts, other: Facts) -> bool:
    """Whether what `part` belongs to, as an answer's header does to the
    answer, is not in `other` either: then that alone is told."""
    return any(part.startswith(above + " ") and above not in other for above in one if above and above != part)


def diff_part(where: str, name: str, was: dict, now: dict, kind: str) -> list[Change]:
    out: list[Change] = []
    if was.get("security") != now.get("security"):
        out.append(Change(where, "changed", name, "security"))
    if was.get("required") != now.get("required"):
        out.append(Change(where, "changed", name, "now required" if now.get("required") else "now optional"))
    for key in ("style", "explode", "allowReserved"):
        if was.get(key) != now.get(key):
            out.append(Change(where, "changed", name, f"{key}: {show(was.get(key))} -> {show(now.get(key))}"))
    if ("schema" in was) != ("schema" in now):
        out.append(Change(where, "changed", name, "a schema now" if "schema" in now else "no schema now"))
    elif "schema" in was:
        old = flatten(was["schema"])
        is_asked = kind in ("body", "query", "path", "header", "cookie")
        for change in diff_schema(where, old, flatten(aligned(was["schema"], now["schema"]))):
            # Inside something that is new and may be left out, it breaks nobody.
            is_inside_old = (change.name.rpartition(".")[0] or ".") in old
            if is_asked and is_inside_old and change.what == "added" and change.detail.endswith("required"):
                change.breaks = "an asker without it is refused"
            change.part = "" if change.name == "." else change.name
            change.name = f"{name} {change.part}".rstrip()
            out.append(change)
    return out


# --- what the release may change -------------------------------------------


def kind_of(base: str | None, head: str) -> str:
    """The release kind of `head` against the version `base`."""
    to = SEMVER.fullmatch(head)
    if not to:
        raise Failure(f"--to {head!r} is not a SemVer version")
    major, minor, patch = (int(x) for x in to.groups()[:3])
    if base is not None:
        frm = SEMVER.fullmatch(base)
        if not frm:
            raise Failure(f"--from {base!r} is not a SemVer version")
        was = tuple(int(x) for x in frm.groups()[:3])
        if (major, minor, patch) < was:
            raise Failure(f"--to {head} is lower than --from {base}")
        if major != was[0]:
            return "major"
        if minor != was[1]:
            return "minor"
        if patch != was[2]:
            return "patch"
    # Same core (a pre-release step) or no base: the release it leads to.
    if minor == 0 and patch == 0:
        return "major"
    return "minor" if patch == 0 else "patch"


def mark(changes: list[Change], kind: str | None) -> None:
    for change in changes:
        if kind == "patch":
            change.marked = "a patch changes no surface (C3)"
        elif kind == "minor" and change.what != "added":
            change.marked = f"{change.what} in a minor; only additions (C4)"
        elif kind == "minor" and change.breaks:
            change.marked = f"added in a minor, and {change.breaks} (C4)"


# --- writing ---------------------------------------------------------------


def note_of(base: Api) -> str:
    """What was released can't be mended, so a document of the base that
    can't be read stops nothing. It is said, and never passes for no change."""
    return f"The routes are not compared: {base.unread}." if base.unread else ""


def markdown(changes: list[Change], title: str, kind: str | None,
             base: Api, head: Api) -> str:
    lines = [f"## {title}", ""]
    if kind:
        lines += [f"Judged as a {kind} release.", ""]
    if base.surface_file != head.surface_file:
        lines += [f"Surface list: `{base.surface_file or 'none'}` -> "
                  f"`{head.surface_file or 'none'}`.", ""]
    if (note := note_of(base)):
        lines += [f"**{note}**", ""]
    if not changes:
        lines += ["No other API changes." if note else "No API changes.", ""]
        return "\n".join(lines)
    marked = [c for c in changes if c.marked]
    if marked:
        lines += [f"**{len(marked)} not allowed in this release.**", ""]
    order = {"surface": 0, "commands": 1}
    groups: dict[str, list[Change]] = {}
    for change in changes:
        groups.setdefault(change.where, []).append(change)
    for where in sorted(groups, key=lambda w: (order.get(w, 2 if w.endswith(".txt") else 3), w)):
        label = {"surface": "Surface", "commands": "Commands and flags"}.get(
            where, f"`{where}`")
        lines += [f"### {label}", ""]
        for what in ("added", "removed", "changed"):
            for c in (c for c in groups[where] if c.what == what):
                text = f"- {what}: `{c.name}`"
                if c.detail:
                    text += f" ({c.detail})"
                if c.marked:
                    text += f" **not allowed: {c.marked}**"
                lines.append(text)
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="List the API changes between two commits from api/.")
    parser.add_argument("--repo", default=".", help="the repository (default .)")
    parser.add_argument("--base", required=True, help="the earlier commit or tag")
    parser.add_argument("--head", help="the later commit (default: the working tree)")
    parser.add_argument("--api", default="api", help="the API folder (default api)")
    parser.add_argument("--kind", choices=KINDS, help="the head's release kind")
    parser.add_argument("--from", dest="frm", metavar="VERSION",
                        help="the base's version, with --to")
    parser.add_argument("--to", metavar="VERSION", help="the head's version")
    parser.add_argument("--title", help="the heading (default from the versions)")
    parser.add_argument("--format", choices=("md", "json"), default="md")
    parser.add_argument("--strict", action="store_true",
                        help="exit 1 when something is not allowed")
    args = parser.parse_args(argv)
    try:
        if args.kind and args.to:
            raise Failure("give --kind or --to, not both")
        if args.frm and not args.to:
            raise Failure("--from needs --to")
        repo = pathlib.Path(args.repo)
        kind = args.kind or (kind_of(args.frm, args.to) if args.to else None)
        base = load(Tree(repo, args.base, args.api))
        head = load(Tree(repo, args.head, args.api))
        if head.unread:
            raise Failure(head.unread)
    except Failure as err:
        print(f"api_changes: {err}", file=sys.stderr)
        return 2
    changes = diff(base, head)
    mark(changes, kind)
    title = args.title or (f"API changes in {'v' + args.to.lstrip('v')}" if args.to
                           else f"API changes against {args.base}")
    if args.format == "json":
        print(json.dumps({"title": title, "kind": kind,
                          "surface": [base.surface_file, head.surface_file],
                          **({"note": note} if (note := note_of(base)) else {}),
                          "changes": [c.as_dict() for c in changes]}, indent=2))
    else:
        print(markdown(changes, title, kind, base, head))
    if (note := note_of(base)):  # last too, where the end of a run is read
        sys.stdout.flush()
        print(f"api_changes: {note}", file=sys.stderr)
    return 1 if args.strict and any(c.marked for c in changes) else 0


if __name__ == "__main__":
    sys.exit(main())
