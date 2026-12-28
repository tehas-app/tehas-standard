#!/usr/bin/env python3
"""Checks a UI plugin's package against the view rules of the std6 draft.

    python3 -I tools/ui_plugin.py PACKAGE [PACKAGE ...]
    python3 -I tools/ui_plugin.py --third-party PACKAGE
    python3 -I tools/ui_plugin.py --annex NAME PACKAGE

PACKAGE is a folder as it ships: `tehas-plugin.json` and `dist/`, after the
build. An `html` view also needs samples, the HTML and the style sheets its
own tests produce, in `tests/views/<view>/`.

It reads files and nothing else: no network, no browser, no clock, no model,
so the same files give the same answer. It prints one line for each break,
`<rule> <file>:<line> <what>`, and ends with 1 when there is one. A thing it
cannot read is a break, never a pass.

The rules (std6/views.md, and which rule holds which section in its §14):

  U1  the manifest is number 3, and its views fit the closed shape
  U2  a name starts with its source's prefix, and no two sources share one
  U3  a view with no code of its own ships none
  U4  HTML holds only what the HTML list names, written strictly, and is
      at most 1 MiB
  U5  an address is an https link, a path below the view's own route, or a
      file of the view's own
  U6  a style sheet stays in its view: nothing loaded, nothing outside it;
      a plugin's is at most 256 KiB
  U7  code reaches nothing but its port: no network, storage, page or person
  U8  what a view does is on its list, and its list fits its grants
  U9  an extra is for a component view of a vetted plugin
  U10 a frame view is one https origin and nothing more
  U11 a component's page loads only its own files

This is a test of conformance. It is not what keeps a page safe: the host
cleans every output and runs a component in the sandbox all the same.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path, PurePosixPath
from typing import Any, Iterator, NamedTuple

LIST = Path(__file__).with_name("ui_plugin_html_list.json")
HTML_NS = "http://www.w3.org/1999/xhtml"
METHODS = ("html", "data", "component", "frame")
SOURCES = ("industry", "factory", "self")
OPENS = ("dock", "page", "full")
# The largest page and style sheet that every host takes, in bytes.
PAGE_MAX = 1024 * 1024
SHEET_MAX = 256 * 1024
VOID = {"br", "col", "hr", "img", "wbr"}

NAME = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*\Z")
NAME_MAX = 32
ACTION = re.compile(r"[a-z][a-z0-9-]*\Z")
# A word of `asks`, and a file of a run's output.
ASK = re.compile(r"[a-z][a-z0-9-]*(:[a-z0-9][a-z0-9.-]*)*\Z")
OUTPUT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_-]*(\.[A-Za-z0-9_-]+)*(/[A-Za-z0-9_][A-Za-z0-9_-]*(\.[A-Za-z0-9_-]+)*)*\Z")
EXTRA = re.compile(r"(stream:[a-z][a-z0-9-]*|device:[a-z][a-z-]*)\Z")
ORIGIN = re.compile(r"https://[a-z0-9]([a-z0-9.-]*[a-z0-9])?(:[0-9]{1,5})?\Z")

# The keys of a view, for every method and for each.
COMMON = {"id", "label", "method", "open", "reads", "acts", "area", "group", "order"}
KEYS = {
    "html": COMMON,
    "data": COMMON,
    "component": COMMON | {"entry", "modules", "extras"},
    "frame": {"id", "label", "method", "open", "area", "group", "order", "origin"},
}


class Break(NamedTuple):
    rule: str
    file: str
    line: int
    what: str

    def __str__(self) -> str:
        return f"{self.rule} {self.file}:{self.line} {self.what}"


# --- HTML -----------------------------------------------------------------

# Strict on purpose. Browsers repair broken HTML each in their own way, so text
# that needs a repair is refused: what passes here reads the same everywhere.
TAG = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9-]*)((?:\s+[A-Za-z_:][A-Za-z0-9_:.-]*(?:=\"[^\"<]*\")?)*)\s*(/?)>")
ATTR = re.compile(r"([A-Za-z_:][A-Za-z0-9_:.-]*)(?:=\"([^\"<]*)\")?")
REF = re.compile(r"&(#[0-9]{1,7}|#x[0-9A-Fa-f]{1,6}|[A-Za-z][A-Za-z0-9]*)?(;?)")
REFS = {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'", "nbsp": "\u00a0"}


VALUE_SAYS = {
    "href": "an https address",
    "src": "a file of the view's own",
    "data-tehas-path": "a path below the view's own route",
    "fill": "a colour by name or number, or a variable",
    "stroke": "a colour by name or number, or a variable",
    "tabindex": "0 or -1",
}


class HtmlList:
    """The HTML list: a configuration of the browser's Sanitizer API, which
    names elements and attributes. That API ignores the other two parts:
    `values`, the pattern the whole value of an attribute must match, and
    `styles`, the at-rules and functions a style sheet may use."""

    def __init__(self, path: Path = LIST) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        self.every = set(data["attributes"])
        self.values = {name: re.compile(rule) for name, rule in data["values"].items()}
        self.html: dict[str, set[str]] = {}
        self.svg: dict[str, set[str]] = {}
        for e in data["elements"]:
            into = self.html if e["namespace"] == HTML_NS else self.svg
            into[e["name"]] = set(e["attributes"])


def line_of(text: str, at: int) -> int:
    return text.count("\n", 0, at) + 1


def plain(value: str) -> str | None:
    """`value` with its references read, or None when one is not strict."""
    bad = False

    def read(m: re.Match[str]) -> str:
        nonlocal bad
        ref, end = m[1], m[2]
        if ref is None or not end:
            bad = True
            return ""
        if ref.startswith("#"):
            n = int(ref[2:], 16) if ref[1] in "xX" else int(ref[1:])
            if n < 0x20 and n not in (9, 10) or 0x7F <= n <= 0x9F or 0xD800 <= n <= 0xDFFF or n > 0x10FFFF:
                bad = True
                return ""
            return chr(n)
        if ref not in REFS:
            bad = True
            return ""
        return REFS[ref]

    out = REF.sub(read, value)
    return None if bad else out


def check_html(text: str, file: str, allowed: HtmlList, acts: set[str] | None = None) -> Iterator[Break]:
    """U4, U5 and U8 over one document of a view's HTML."""
    open_tags: list[str] = []
    at = 0
    for ch in re.finditer(r"[\x00-\x08\x0b-\x1f\x7f]", text):
        yield Break("U4", file, line_of(text, ch.start()), "a control character")
    while at < len(text):
        nxt = text.find("<", at)
        words = text[at:] if nxt < 0 else text[at:nxt]
        if plain(words) is None:
            yield Break("U4", file, line_of(text, at), "a reference that is not strict: write &amp; for &")
        if nxt < 0:
            break
        m = TAG.match(text, nxt)
        if not m:
            what = "a comment, a doctype or a tag that is not strict" if text[nxt + 1 : nxt + 2] else "a lone <"
            yield Break("U4", file, line_of(text, nxt), what)
            return  # What follows cannot be read for sure.
        at = m.end()
        here = line_of(text, nxt)
        closing, tag, attrs, self_closed = m[1], m[2], m[3], m[4]
        in_svg = "svg" in open_tags
        if closing:
            if attrs.strip() or not open_tags or open_tags[-1] != tag:
                yield Break("U4", file, here, f"</{tag}> closes nothing that is open there")
                return
            open_tags.pop()
            continue
        names = allowed.svg if in_svg or tag == "svg" else allowed.html
        if tag not in names:
            yield Break("U4", file, here, f"<{tag}> is not on the HTML list" + (" inside an svg" if in_svg else ""))
        void = tag in VOID and not in_svg
        if self_closed and not (void or in_svg or tag == "svg"):
            yield Break("U4", file, here, f"<{tag}/> does not close itself in HTML")
            return
        seen: set[str] = set()
        for a in ATTR.finditer(attrs):
            name, raw = a[1], a[2]
            value = plain(raw or "")
            if name in seen:
                yield Break("U4", file, here, f"{name} twice on <{tag}>")
            seen.add(name)
            if name not in allowed.every and name not in names.get(tag, set()):
                yield Break("U4", file, here, f"{name} on <{tag}> is not on the HTML list")
                continue
            if value is None:
                yield Break("U4", file, here, f"{name} on <{tag}> holds a reference that is not strict")
                continue
            if name in allowed.values and not allowed.values[name].fullmatch(value):
                rule = "U4" if name == "tabindex" else "U5"
                yield Break(rule, file, here, f"{name} is {value[:60]!r}: only {VALUE_SAYS.get(name, 'what the list names')}")
            if name == "data-tehas-action" and acts is not None and value not in acts:
                yield Break("U8", file, here, f"the button names {value!r}, which the view's acts do not")
            if name == "data-tehas-args":
                try:
                    fits = isinstance(json.loads(value), dict)
                except ValueError:
                    fits = False
                if not fits:
                    yield Break("U8", file, here, "data-tehas-args is not a JSON object")
        if tag == "button" and "data-tehas-action" not in seen:
            yield Break("U8", file, here, "a button that names no action does nothing")
        if not self_closed and not void:
            open_tags.append(tag)
    if open_tags:
        yield Break("U4", file, line_of(text, len(text)), f"<{open_tags[-1]}> is never closed")


# --- CSS ------------------------------------------------------------------

STYLES = json.loads(LIST.read_text(encoding="utf-8"))["styles"]
AT_RULES = set(STYLES["atRules"])
CSS_CALLS = set(STYLES["functions"])
OUTSIDE = re.compile(r":(host(-context)?|root)\b|::(slotted|part|backdrop|view-transition[a-z-]*)\b", re.I)


def blank_css(text: str) -> str:
    """`text` with its comments and strings blanked, the same length."""
    return re.sub(
        r"/\*.*?(\*/|\Z)|\"[^\"\n]*(\"|\n|\Z)|'[^'\n]*('|\n|\Z)",
        lambda m: re.sub(r"[^\n]", " ", m[0]),
        text,
        flags=re.S,
    )


def css_rules(css: str) -> Iterator[tuple[int, str]]:
    """Each selector of blanked `css` with its place; not a keyframe's steps."""
    stack: list[str] = []
    start = 0
    for i, ch in enumerate(css):
        if ch == "{":
            head = css[start:i]
            word = re.match(r"\s*@([a-z-]+)", head)
            kind = word[1] if word else "rule"
            if kind == "rule" and "keyframes" not in stack:
                yield start + len(head) - len(head.lstrip()), head.strip()
            stack.append(kind)
            start = i + 1
        elif ch == "}":
            if stack:
                stack.pop()
            start = i + 1
        elif ch == ";":
            start = i + 1


def check_css(text: str, file: str, scope: str | None = None) -> Iterator[Break]:
    """U6 over one style sheet. `scope` is an annex's element, whose sheet is
    in the page: each selector must begin with it."""
    css = blank_css(text)
    for m in re.finditer(r"\\", css):
        yield Break("U6", file, line_of(text, m.start()), "an escape: it can hide a word from this check")
    for m in re.finditer(r"@([A-Za-z-]+)", css):
        if m[1].lower() not in AT_RULES:
            yield Break("U6", file, line_of(text, m.start()), f"@{m[1]} is not on the list of at-rules")
    for m in re.finditer(r"([A-Za-z-]+)\(", css):
        if m[1].lower() not in CSS_CALLS:
            yield Break("U6", file, line_of(text, m.start()), f"{m[1]}() is not on the list of functions")
    for m in OUTSIDE.finditer(css):
        yield Break("U6", file, line_of(text, m.start()), f"{m[0]} styles what is outside the view")
    for m in re.finditer(r"position\s*:\s*fixed", css, re.I):
        yield Break("U6", file, line_of(text, m.start()), "position: fixed places a thing on the page, not in the view")
    if scope is None:
        return
    for at, rule in css_rules(css):
        for one in split_top(rule):
            if not re.match(re.escape(scope) + r"(?![a-z0-9-])", one.strip()):
                yield Break("U6", file, line_of(text, at), f"{one.strip()[:60]!r} does not begin with {scope}")


def split_top(selector: str) -> Iterator[str]:
    """`selector` cut at its commas, not at those inside brackets."""
    depth = start = 0
    for i, ch in enumerate(selector):
        depth += (ch in "([") - (ch in ")]")
        if ch == "," and depth == 0:
            yield selector[start:i]
            start = i + 1
    yield selector[start:]


# --- JavaScript -----------------------------------------------------------

REGEX_AFTER = re.compile(r"(?:^|[=(,\[!&|?:{};+\-*%~^<>]|\b(?:return|typeof|case|in|of|delete|void|throw|new|else|do))\s*\Z")


def blank_js(text: str) -> tuple[str, list[tuple[int, str]]]:
    """Built JavaScript with comments, strings and regular expressions blanked,
    the same length, and the strings with their places. The code inside a
    template's `${}` stays."""
    out = list(text)
    strings: list[tuple[int, str]] = []
    braces: list[int] = []  # For each open `${`, the braces open inside it.
    i, n = 0, len(text)

    def blank(a: int, b: int) -> None:
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    def template(i: int) -> int:
        start = i
        while i < n:
            if text[i] == "\\":
                i += 2
            elif text[i] == "`":
                strings.append((start, text[start:i]))
                blank(start, i)
                return i + 1
            elif text.startswith("${", i):
                strings.append((start, text[start:i]))
                blank(start, i)
                braces.append(0)
                return i + 2
            else:
                i += 1
        blank(start, n)
        return n

    while i < n:
        ch = text[i]
        if text.startswith("//", i):
            end = text.find("\n", i)
            end = n if end < 0 else end
            blank(i, end)
            i = end
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            blank(i, end)
            i = end
        elif ch in "\"'":
            k = i + 1
            while k < n and text[k] != ch and text[k] != "\n":
                k += 2 if text[k] == "\\" else 1
            strings.append((i, text[i + 1 : k]))
            blank(i + 1, k)
            i = k + 1
        elif ch == "`":
            i = template(i + 1)
        elif ch == "/" and REGEX_AFTER.search("".join(out[max(0, i - 40) : i])):
            k, group = i + 1, False
            while k < n and text[k] != "\n" and (group or text[k] != "/"):
                if text[k] == "\\":
                    k += 1
                elif text[k] in "[]":
                    group = text[k] == "["
                k += 1
            blank(i, k + 1)
            i = k + 1
        elif ch == "{" and braces:
            braces[-1] += 1
            i += 1
        elif ch == "}" and braces:
            if braces[-1] == 0:
                braces.pop()
                i = template(i + 1)
            else:
                braces[-1] -= 1
                i += 1
        else:
            i += 1
    return "".join(out), strings


# A name of the browser's, on its own or as a member of anything: the window
# can go by another name once it is handed on. No field of ours is so called.
GLOBAL = r"(?<![\w$#])"
REACHES = [
    ("the network", GLOBAL + r"(?:fetch|XMLHttpRequest|WebSocket|WebSocketStream|EventSource|WebTransport|RTCPeerConnection|importScripts)\b(?!\s*:(?!:))"),
    ("the network", r"\bsendBeacon\b"),
    ("storage", GLOBAL + r"(?:localStorage|sessionStorage|indexedDB|cookieStore|caches)\b(?!\s*:)"),
    ("storage", r"\bdocument\s*\??\.\s*cookie\b"),
    ("storage", r"\bnavigator\s*\??\.\s*(?:serviceWorker|storage)\b"),
    ("a device", r"\bnavigator\s*\??\.\s*(?:mediaDevices|geolocation|usb|serial|hid|bluetooth|clipboard|credentials|xr)\b|\bgetUserMedia\b"),
    ("the page around it", r"\b(?:window|self|globalThis)\s*\??\.\s*(?:parent|top|opener|open)\s*(?:\??\.|\()|(?<![\w$.#])(?:parent|top)\s*\??\.\s*(?:postMessage|document|location|frames)\b"),
    ("the page's address", r"\b(?:window|self|globalThis|document)\s*\??\.\s*location\b|(?<![\w$.#])(?<!const )(?<!let )(?<!var )location\s*(?:=(?!=)|\??\.\s*(?:href\s*=(?!=)|assign|replace|reload))"),
    ("a name this check cannot read", r"\b(?:window|self|globalThis)\s*(?:\?\.)?\s*\["),
    ("a name this check cannot read", r"(?<![\w$.#])(?<!typeof )(?:window|self|globalThis)\b(?!\s*(?:\?\.|\.|\[|:|[=!]==?|instanceof\b))(?!(?<=\(window)\s*[),])|\bdefaultView\b"),
    ("code made from text", r"(?<![\w$.#])eval\s*\(|(?<![\w$.#])(?:new\s+)?Function\s*\("),
    ("shared memory", r"\bSharedArrayBuffer\b"),
]
UNSAFE = r"\.\s*(?:innerHTML|outerHTML|srcdoc)\s*\+?=(?!=)|\binsertAdjacentHTML\b|\b\w+HTMLUnsafe\b|\bdocument\s*\.\s*write(?:ln)?\b|\bcreateContextualFragment\b"


def check_js(text: str, file: str, acts: set[str] | None, prefix: str, in_page: bool) -> Iterator[Break]:
    """U2, U7 and U8 over one built script. `in_page` for an annex's, which
    runs in the page itself."""
    code, strings = blank_js(text)
    said = {at: value for at, value in strings}

    def literal(at: int) -> str | None:
        k = at
        while k < len(code) and code[k].isspace():
            k += 1
        return said.get(k, said.get(k + 1) if code[k : k + 1] == "`" else None)

    for what, pattern in REACHES:
        for m in re.finditer(pattern, code):
            yield Break("U7", file, line_of(text, m.start()), f"reaches {what}: {' '.join(m[0].split())}")
    for m in re.finditer(r"\bimport\s*\(", code):
        name = literal(m.end())
        if name is None or not name.startswith("./"):
            yield Break("U7", file, line_of(text, m.start()), "import() of what is not a file beside it")
    for at, value in strings:
        before = code[max(0, at - 60) : at]
        if re.search(r"\b(?:from|import)\s*\Z", before) and re.match(r"[a-z]+:|//", value, re.I):
            yield Break("U7", file, line_of(text, at), f"code from another address: {value[:60]!r}")
        if re.match(r"\s*(?:i?frame|object|embed)\s*\Z", value, re.I) and re.search(r"createElement(?:NS)?\s*\([^)]*\Z", before):
            yield Break("U7", file, line_of(text, at), f"makes a frame of its own: {value.strip()!r}")
        if re.search(r"<\s*(?:iframe|object|embed|script)\b", value, re.I):
            yield Break("U7", file, line_of(text, at), "markup with a frame or a script")
    if in_page:
        for m in re.finditer(UNSAFE, code):
            yield Break("U7", file, line_of(text, m.start()), f"text made into markup in the page: {' '.join(m[0].split())}")
    for m in re.finditer(r"(\bcustomElements\s*\.\s*|(?<![\w$.#]))define\s*\(", code):
        name = literal(m.end())
        if name is None:
            if in_page and m[1]:
                yield Break("U2", file, line_of(text, m.start()), "an element whose name is not written out")
        elif (m[1] or "-" in name) and not (name == prefix or name.startswith(prefix + "-")):
            yield Break("U2", file, line_of(text, m.start()), f"the element {name!r} does not begin with {prefix}")
    if acts is not None:
        for m in re.finditer(r"\bpress\s*\(", code):
            name = literal(m.end())
            if name is not None and name not in acts:
                yield Break("U8", file, line_of(text, m.start()), f"presses {name!r}, which the view's acts do not name")


# --- The package ----------------------------------------------------------


def check_entry(text: str, file: str) -> Iterator[Break]:
    """U11 over a component's own page."""
    for m in re.finditer(r"<script\b([^>]*)>", text, re.I):
        if not re.search(r"\bsrc\s*=", m[1], re.I):
            yield Break("U11", file, line_of(text, m.start()), "a script written in the page")
    for m in re.finditer(r"\s(on[a-z]+)\s*=", text):
        yield Break("U11", file, line_of(text, m.start(1)), f"a handler written in the page: {m[1]}")
    for m in re.finditer(r"\b(?:src|href|action|srcset)\s*=\s*[\"']?\s*([^\s\"'>]+)", text, re.I):
        if re.match(r"[a-z][a-z0-9+.-]*:|//|/", m[1], re.I) or ".." in m[1]:
            yield Break("U11", file, line_of(text, m.start()), f"loads {m[1][:60]!r}, which is not beside it")
    for m in re.finditer(r"<\s*(iframe|object|embed|base)\b|<meta[^>]+http-equiv", text, re.I):
        yield Break("U11", file, line_of(text, m.start()), "a frame, a base or a refresh in the page")


def view_prefix(name: str, annex: str | None) -> str:
    return f"tehas-annex-{annex}" if annex else f"tehas-plugin-{name}"


class Package:
    """One package on disk, and what it breaks."""

    def __init__(self, root: Path, annex: str | None = None, third_party: bool = False) -> None:
        self.root, self.annex, self.third_party = root, annex, third_party
        self.name = root.name
        self.elements: dict[str, str] = {}
        self.allowed = HtmlList()

    def text(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def shown(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def inside(self, name: Any, under: str) -> Path | None:
        """The file `name` of the package, or None when it is not one below
        `under`, by its real path."""
        if not isinstance(name, str) or ".." in PurePosixPath(name).parts:
            return None
        path = self.root / name
        base = (self.root / under).resolve()
        return path if path.is_file() and path.resolve().is_relative_to(base) else None

    def breaks(self) -> Iterator[Break]:
        manifest = "tehas-plugin.json"
        try:
            data = json.loads(self.text(self.root / manifest))
        except (OSError, ValueError) as why:
            yield Break("U1", manifest, 1, f"cannot be read: {type(why).__name__}")
            return
        if not isinstance(data, dict):
            yield Break("U1", manifest, 1, "is not an object")
            return
        number = data.get("plugin")
        if number != 3:
            yield Break("U1", manifest, 1, f"the manifest's number is {number!r}, not 3")
        name = data.get("name")
        if not isinstance(name, str) or not NAME.match(name) or len(name) > NAME_MAX:
            yield Break("U2", manifest, 1, f"the name {name!r} cannot begin an element's name")
            return
        self.name = name
        views = data.get("views", [])
        if not isinstance(views, list) or not all(isinstance(v, dict) for v in views):
            yield Break("U1", manifest, 1, "views is not a list of objects")
            return
        for view in views:
            yield from self.view(view, data, number)

    def view(self, view: dict[str, Any], data: dict[str, Any], number: Any) -> Iterator[Break]:
        at = "tehas-plugin.json"
        ident = view.get("id")
        if not isinstance(ident, str) or not NAME.match(ident):
            yield Break("U2", at, 1, f"the view id {ident!r} cannot end an element's name")
            return
        prefix = view_prefix(self.name, self.annex)
        element = f"{prefix}-{ident}"
        if element in self.elements:
            yield Break("U2", at, 1, f"two views are {element}")
        self.elements[element] = ident
        # Number 2 has no method: every view of it is a component.
        method = "component" if number == 2 or self.annex else view.get("method", "html")
        if method not in METHODS:
            yield Break("U1", at, 1, f"view {ident}: method {method!r} is not one of {', '.join(METHODS)}")
            return
        if view.get("open", "dock") not in OPENS:
            yield Break("U1", at, 1, f"view {ident}: open {view.get('open')!r} is not one of {', '.join(OPENS)}")
        extras = view.get("extras", [])
        for extra in extras if isinstance(extras, list) else [extras]:
            if not isinstance(extra, str) or not EXTRA.match(extra):
                yield Break("U9", at, 1, f"view {ident}: {extra!r} is not an extra")
            elif method != "component":
                yield Break("U9", at, 1, f"view {ident}: {extra} is for a component view, not {method}")
            elif self.third_party:
                yield Break("U9", at, 1, f"view {ident}: {extra} is for a vetted plugin only")
        for key in sorted(set(view) - KEYS[method] - {"extras"}):
            yield Break("U10" if method == "frame" else "U1", at, 1, f"view {ident}: a {method} view has no {key!r}")
        if method == "frame":
            origin = view.get("origin")
            if not isinstance(origin, str) or not ORIGIN.match(origin):
                yield Break("U10", at, 1, f"view {ident}: {origin!r} is not one exact https origin")
            return
        acts: set[str] | None = None
        if number != 2:
            acts = set()
            yield from self.access(view, ident, data, acts)
        if method == "component":
            yield from self.component(view, ident, prefix, acts, data.get("view_wasm", {}))
        else:
            yield from self.no_code(ident, method)
            if method == "html":
                yield from self.samples(ident, acts or set())

    def access(self, view: dict[str, Any], ident: str, data: dict[str, Any], acts: set[str]) -> Iterator[Break]:
        at = "tehas-plugin.json"
        asks = data.get("asks", [])
        actions = data.get("actions", {})
        for kind in ("reads", "acts"):
            entries = view.get(kind)
            if not isinstance(entries, list):
                yield Break("U8", at, 1, f"view {ident}: {kind} is not a list; write [] for none")
                continue
            for entry in entries:
                fits = isinstance(entry, dict) and set(entry) == {"name", "from"} and isinstance(entry["name"], str)
                own = fits and entry["from"] == "self"
                if not fits or not (ACTION if own and kind == "acts" else OUTPUT if own else ASK).match(entry["name"]):
                    yield Break("U8", at, 1, f"view {ident}: {kind} holds {json.dumps(entry)[:80]}, not a name and a source")
                    continue
                if entry["from"] not in SOURCES:
                    yield Break("U8", at, 1, f"view {ident}: {entry['name']} is from {entry['from']!r}, not one of {', '.join(SOURCES)}")
                    continue
                if entry["from"] != "self" and not self.annex and entry["name"] not in asks:
                    yield Break("U8", at, 1, f"view {ident}: no ask covers {entry['name']!r}")
                if kind == "acts":
                    acts.add(entry["name"])
                    if entry["from"] == "self" and not self.annex:
                        if entry["name"] not in actions or f"action:{entry['name']}" not in asks:
                            yield Break("U8", at, 1, f"view {ident}: the act {entry['name']!r} is not among the plugin's actions and asks")

    def no_code(self, ident: str, method: str) -> Iterator[Break]:
        folder = self.root / "dist" / "view" / ident
        for path in sorted(folder.rglob("*")) if folder.is_dir() else []:
            if path.suffix.lower() in (".js", ".mjs", ".cjs", ".wasm", ".html", ".htm", ".svg", ".xml"):
                yield Break("U3", self.shown(path), 1, f"a {method} view ships no code and no page")

    def samples(self, ident: str, acts: set[str]) -> Iterator[Break]:
        folder = self.root / "tests" / "views" / ident
        pages = sorted(folder.glob("*.html"))
        if not pages:
            yield Break("U4", f"tests/views/{ident}", 1, "no sample of the view's HTML, so nothing shows that it fits")
        for path in pages:
            if (size := path.stat().st_size) > PAGE_MAX:
                yield Break("U4", self.shown(path), 1, f"the page is {size} bytes, over {PAGE_MAX}")
            try:
                yield from check_html(self.text(path), self.shown(path), self.allowed, acts)
            except UnicodeDecodeError:
                yield Break("U4", self.shown(path), 1, "is not UTF-8")
        for path in sorted({*folder.glob("*.css"), *(self.root / "dist" / "view" / ident).glob("*.css")}):
            if (size := path.stat().st_size) > SHEET_MAX:
                yield Break("U6", self.shown(path), 1, f"the style sheet is {size} bytes, over {SHEET_MAX}")
            yield from check_css(self.text(path), self.shown(path))

    def component(self, view: dict[str, Any], ident: str, prefix: str, acts: set[str] | None, listed: Any) -> Iterator[Break]:
        at = "tehas-plugin.json"
        entry = self.inside(view.get("entry"), "dist/view")
        if entry is None:
            yield Break("U11", at, 1, f"view {ident}: its entry {view.get('entry')!r} is no file under dist/view; build first")
            return
        for module in view.get("modules", []):
            known = listed.get(module) if isinstance(listed, dict) and isinstance(module, str) else None
            if not isinstance(known, dict):
                yield Break("U11", at, 1, f"view {ident}: its module {module!r} is not a name in view_wasm")
            elif self.inside(known.get("path"), "dist/view/wasm") is None:
                yield Break("U11", at, 1, f"view {ident}: its module {module!r} has no file under dist/view/wasm")
        if entry.suffix == ".html":
            if self.annex:
                yield Break("U11", self.shown(entry), 1, "an annex's view is a script the page loads, not a page")
            yield from check_entry(self.text(entry), self.shown(entry))
        vendor = self.root / "dist" / "vendor"
        scope = f"{prefix}-{ident}" if self.annex else None
        for path in sorted((self.root / "dist" / "view").rglob("*")):
            if path.is_relative_to(vendor) or not path.is_file():
                continue
            if path.suffix in (".js", ".mjs"):
                yield from check_js(self.text(path), self.shown(path), acts, prefix, bool(self.annex))
            elif path.suffix == ".css" and scope:
                yield from check_css(self.text(path), self.shown(path), scope)


def check(packages: list[Package]) -> list[Break]:
    """Every break of every package, each once, and the names two share."""
    found: list[Break] = []
    owner: dict[str, str] = {}
    for p in packages:
        found += p.breaks()
        for element in p.elements:
            if owner.setdefault(element, p.name) != p.name:
                found.append(Break("U2", "tehas-plugin.json", 1, f"{element} is a view of {owner[element]} and of {p.name}"))
    return list(dict.fromkeys(found))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Checks a UI plugin's package against the view rules of the std6 draft.")
    parser.add_argument("packages", nargs="+", type=Path, metavar="PACKAGE")
    parser.add_argument("--annex", metavar="NAME", help="the package is the UI of this annex, which runs in the page")
    parser.add_argument("--third-party", action="store_true", help="the plugin is not on the vetted list")
    args = parser.parse_args(argv)
    found = check([Package(p, args.annex, args.third_party) for p in args.packages])
    for one in found:
        print(one)
    print(f"{len(found)} breaks" if found else "ok: the views fit the rules")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
