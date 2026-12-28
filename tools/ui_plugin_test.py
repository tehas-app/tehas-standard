"""Tests of ui_plugin.py: a plugin that keeps the rules passes, and each way of
breaking one fails under that rule's number. The last test fails when a rule
has no case here, so a rule can't be added without one that breaks it."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ui_plugin as up  # noqa: E402

GOOD = {
    "plugin": 3,
    "name": "coverage",
    "asks": ["view:report", "action:run-again", "live:status"],
    "actions": {"run-again": {"label": "Run again"}},
    "views": [
        {
            "id": "report",
            "open": "page",
            "reads": [{"name": "notes.json", "from": "self"}, {"name": "live:status", "from": "factory"}],
            "acts": [{"name": "run-again", "from": "self"}],
        }
    ],
}
HTML = """<section class="panel" aria-labelledby="t">
<h2 id="t">Coverage &amp; more</h2>
<table><tbody><tr><th scope="row">checkout</th><td><meter min="0" max="100" value="91">91%</meter></td></tr></tbody></table>
<details open><summary>Files</summary><p>12<br>13</p></details>
<svg viewBox="0 0 10 10" width="10" height="10"><rect width="4" height="9" fill="var(--good)"/><path d="M0 0L1 1"></path></svg>
<img src="chart.png" alt="A chart"><a href="https://example.org/run?a=1&amp;b=2">The run</a> <a data-tehas-path="pages/files.a">Files</a>
<button type="button" data-tehas-action="run-again" data-tehas-args="{&quot;all&quot;:true}">Run again</button>
</section>"""
CSS = """@layer view { .panel > h2:not(.x) { color: var(--ink); padding: calc(1rem + 2px) } }
@media (min-width: 40rem) { .panel { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)) } }"""
PAGE = '<!doctype html><html lang="en"><head><link rel="stylesheet" href="term.css"><script type="module" src="term.js"></script></head><body><tehas-plugin-coverage></tehas-plugin-coverage></body></html>'
JS = """// fetch( in a comment is no call, and neither is "localStorage" in a string
import { render } from "@solidjs/web";
import { view } from "./term.model.js";
const words = { fetch: "fetch(x)", open: 1 }, link = "https://example.org/";
const parent = words; const location = parent.open;
const re = /['"`]fetch\\(/, half = 4 / 2;
const text = `a ${ { a: `${half}` }.a } localStorage`;
class E extends HTMLElement { connectedCallback() { listen(window); this.port.ask(link); channel.press("run-again", {}); } }
customElements.define("tehas-plugin-coverage", E);
"""


def component(**more: object) -> dict:
    m = copy.deepcopy(GOOD)
    m["views"][0] |= {"method": "component", "entry": "dist/view/term.html"} | more
    return m


class Case(unittest.TestCase):
    broken: set[str] = set()

    def run_on(self, manifest: object, files: dict[str, str], **how: object) -> list[up.Break]:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, text in ({"tehas-plugin.json": json.dumps(manifest)} | files).items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return up.check([up.Package(root, **how)])

    def html(self, text: str = HTML, css: str = CSS, manifest: object = GOOD, **more: str) -> list[up.Break]:
        files = {"tests/views/report/a.html": text, "tests/views/report/a.css": css}
        return self.run_on(manifest, files | {k.replace("__", "/"): v for k, v in more.items()})

    def code(self, js: str = JS, page: str = PAGE, manifest: object = None, **how: object) -> list[up.Break]:
        files = {"dist/view/term.html": page, "dist/view/term.js": js, "dist/view/term.css": "p{}"}
        return self.run_on(manifest or component(), files, **how)

    def annex(self, js: str, css: str = "") -> list[up.Break]:
        m = {"plugin": 3, "name": "room", "views": [{"id": "room", "entry": "dist/view/room.js", "reads": [], "acts": []}]}
        return self.run_on(m, {"dist/view/room.js": js, "dist/view/room.css": css}, annex="obeya")

    def only(self, rule: str, found: list[up.Break], says: str = "") -> None:
        """`found` breaks `rule`, and nothing else."""
        self.assertTrue(found, "nothing was found")
        self.assertEqual({b.rule for b in found}, {rule}, "\n".join(map(str, found)))
        if says:
            self.assertIn(says, " ".join(b.what for b in found))
        Case.broken.add(rule)


class Passes(Case):
    def test_each_method_that_keeps_the_rules(self) -> None:
        self.assertEqual(self.html(), [])
        self.assertEqual(self.code(), [])
        self.assertEqual(self.code(manifest=component(extras=["stream:terminal", "device:microphone"])), [])
        data = copy.deepcopy(GOOD)
        data["views"][0]["method"] = "data"
        self.assertEqual(self.run_on(data, {}), [])
        frame = {"plugin": 3, "name": "load-test", "views": [{"id": "app", "method": "frame", "open": "page", "origin": "https://app.example.org"}]}
        self.assertEqual(self.run_on(frame, {}), [])

    def test_an_annex_element_that_keeps_to_its_own(self) -> None:
        js = 'customElements.define("tehas-annex-obeya-room", class extends HTMLElement {});'
        css = "@layer page { tehas-annex-obeya-room .a, tehas-annex-obeya-room:has(.b, .c) { color: red } }\n@keyframes x { from { opacity: 0 } }"
        self.assertEqual(self.annex(js, css), [])

    def test_the_same_files_give_the_same_answer(self) -> None:
        bad = HTML.replace("<h2", "<h2 onclick=\"x\" style=\"y\"")
        self.assertEqual(self.html(bad), self.html(bad))


class Html(Case):
    def test_what_is_off_the_list(self) -> None:
        for text in (
            "<script>x</script>", '<iframe src="a.html"></iframe>', '<object data="a"></object>', '<embed src="a">',
            '<base href="https://a.example/">', '<meta charset="utf-8">', '<link href="a.css">', "<style>p{}</style>",
            '<form action="x"></form>', '<input type="password">', "<template><p>x</p></template>", "<dialog>x</dialog>",
            "<noscript>x</noscript>", "<math></math>", "<slot></slot>", "<tehas-plugin-view></tehas-plugin-view>",
            "<svg><script>x</script></svg>", "<svg><foreignObject></foreignObject></svg>", '<svg><use href="#a"></use></svg>',
            "<svg><animate></animate></svg>", "<svg><p>x</p></svg>", "<svg><style>x</style></svg>", "<rect></rect>",
            '<p onclick="x">a</p>', '<img src="a.png" onerror="x">', '<p style="color:red">a</p>', '<div popover="auto">a</div>',
            '<p popovertarget="a">a</p>', '<p command="show-modal">a</p>', '<p commandfor="a">a</p>', '<p slot="a">a</p>',
            '<p is="a-b">a</p>', '<p part="a">a</p>', '<p autofocus="">a</p>', '<p name="cookie">a</p>', '<p data-other="1">a</p>',
            '<a href="https://a.example/" target="_top">a</a>', '<a href="https://a.example/" ping="https://a.example/">a</a>',
            '<img src="a.png" srcset="b.png 2x">', "<P>a</P>",
        ):
            with self.subTest(text):
                self.only("U4", self.html(text))

    def test_what_browsers_would_have_to_repair(self) -> None:
        for text in (
            "<p>a", "a</p>", "<p><b>a</p></b>", "<p class=a>a</p>", "<p class='a'>a</p>", "a < b", "<!-- a -->", "<!doctype html>",
            "<div/>", '<p class="a" class="b">a</p>', "a & b", "a &copy b", "<p title=\"a<b\">a</p>", "a &#x0; b", "a \x00 b", "<p", "<",
            "<![CDATA[a]]>", "<?php a ?>", "<svg></p><style><a id=\"</style><img src=1 onerror=x>\">",
        ):
            with self.subTest(text):
                self.only("U4", self.html(text))

    def test_an_address_of_somewhere_else(self) -> None:
        for href in ("javascript:x", "JAVASCRIPT:x", " javascript:x", "java&#9;script:x", "&#106;avascript:x", "data:text/html,x", "http://a.example/",
                     "//a.example/", "/auth/signout", "a.html", "#t", "mailto:a@a.example", "https://user@a.example/", "https:\\\\a.example", "blob:https://a.example/1", ""):
            with self.subTest(href):
                self.only("U5", self.html(f'<a href="{href}">a</a>'))
        for src in ("https://a.example/a.png", "/api/state", "//a.example/a.png", "../a.png", "a/../../b.png", "data:image/png;base64,AA", "a.png?x=1", ".hidden", ""):
            with self.subTest(src):
                self.only("U5", self.html(f'<img src="{src}" alt="">'))
        for path in ("../x", "/x", "https://a.example/", "a//b", "a/../b", "a?b", "a#b", ""):
            with self.subTest(path):
                self.only("U5", self.html(f'<a data-tehas-path="{path}">a</a>'))
        for colour in ("url(https://a.example/)", "url(#a)", "\\75rl(/a)", "rgb(1 2 3)", "red;", ""):
            for name in ("fill", "stroke"):
                with self.subTest(colour, on=name):
                    self.only("U5", self.html(f'<svg><rect {name}="{colour}"></rect></svg>'))
        self.only("U4", self.html('<p tabindex="3">a</p>'))

    def test_no_sample_is_no_pass(self) -> None:
        self.only("U4", self.run_on(GOOD, {}), "no sample")

    def test_a_page_at_the_cap_and_one_over_it(self) -> None:
        """In bytes, not characters: the letter here is two bytes."""
        at = "<p>" + "\u00e4" * ((up.PAGE_MAX - 7) // 2)
        at += "a" * (up.PAGE_MAX - 4 - len(at.encode())) + "</p>"
        self.assertEqual(len(at.encode()), up.PAGE_MAX)
        self.assertEqual(self.html(at), [])
        self.only("U4", self.html(at.replace("</p>", "a</p>")), "over")

    def test_code_beside_a_view_that_has_none(self) -> None:
        for name in ("view.js", "view.mjs", "app.wasm", "index.html", "deep/a.js", "a.svg"):
            with self.subTest(name):
                self.only("U3", self.html(**{"dist__view__report__" + name.replace("/", "__"): "x"}))


class Css(Case):
    def test_what_leaves_the_view(self) -> None:
        for css in (
            '@import "a.css";', "@import url(a.css);", "@font-face { font-family: a }", "p { background: url(/auth/signout) }",
            'p { background: image-set("a.png" 1x) }', "p { background: URL(a.png) }", "p { background: u\\72l(a.png) }", ":host { contain: none }",
            ":host(.a) { color: red }", ":host-context(p) { color: red }", ":root { --ink: red }", "::slotted(p) { color: red }",
            "p { position: fixed }", "p { position : FIXED }", "p { width: expression(1) }", "@namespace a url(b);", "@charset \"a\";", "p { background: paint(a) }",
        ):
            with self.subTest(css):
                self.only("U6", self.html(css=css))

    def test_a_sheet_at_the_cap_and_one_over_it(self) -> None:
        at = "p{}" + " " * (up.SHEET_MAX - 3)
        self.assertEqual(self.html(css=at), [])
        self.only("U6", self.html(css=at + " "), "over")

    def test_an_annex_sheet_that_styles_the_page(self) -> None:
        for css in ("body { margin: 0 }", "* { margin: 0 }", ".row { margin: 0 }", "tehas-annex-obeya-room .a, .b { margin: 0 }",
                    "tehas-annex-obeya-rooms { margin: 0 }", "@media print { .row { margin: 0 } }", "@layer page { h1 { margin: 0 } }"):
            with self.subTest(css):
                self.only("U6", self.annex("", css))


class Code(Case):
    def test_what_reaches_out_of_the_sandbox(self) -> None:
        for js in (
            'fetch("/api/x")', "window.fetch(x)", "self?.fetch(x)", "globalThis . fetch(x)", "const f = fetch;", "new XMLHttpRequest()",
            "new WebSocket(x)", "new EventSource(x)", "new WebTransport(x)", "new RTCPeerConnection()", "navigator.sendBeacon(x)", 'importScripts("a.js")',
            "localStorage.a = 1", "window.sessionStorage", "indexedDB.open(x)", "document.cookie", "caches.open(x)", "navigator.serviceWorker",
            "navigator.mediaDevices.getUserMedia({})", "navigator.clipboard.writeText(x)", "navigator.geolocation", "parent.postMessage(x)",
            "window.parent.document", "window.top.location", "top.location", "window.open(x)", "window.opener.a", 'location.href = "x"', "location = x",
            "window.location", "document.location", "location.assign(x)", 'window["fe" + "tch"](x)', "globalThis[x]", "self [x]", "const w = globalThis; w.fetch(x)", "const { fetch: f } = window;", "document.defaultView.fetch(x)", "run(window); function run(w) { w.fetch(x) }", "function run(w) { w.localStorage.a = 1 }", "eval(x)", "new Function(x)",
            "Function(x)()", "new SharedArrayBuffer(1)", 'import("https://a.example/a.js")', "import(x)", 'import a from "https://a.example/a.js";',
            'export { a } from "//a.example/a.js";', 'document.createElement("iframe")', 'document.createElement("i" + `frame`), document.createElement(`iframe`)',
            'const t = "<iframe src=a>";', "const t = `a ${ fetch(x) } b`;", "a = b / c; fetch(x) / 2", "if (a) { /x/.test(b); fetch(x) }",
        ):
            with self.subTest(js):
                self.only("U7", self.code(js))

    def test_an_annex_runs_in_the_page_and_reaches_no_further(self) -> None:
        for js in ("fetch(x)", "localStorage.a", "a.innerHTML = b", "a.outerHTML += b", "a.insertAdjacentHTML(b, c)", "a.setHTMLUnsafe(b)",
                   "document.write(a)", "range.createContextualFragment(a)", "a.srcdoc = b", 'document.createElement("iframe")'):
            with self.subTest(js):
                self.only("U7", self.annex(js))

    def test_a_name_of_somebody_else(self) -> None:
        for name in ("tehas-industry-menu", "tehas-plugin-other", "tehas-plugin-coverages", "coverage-view"):
            with self.subTest(name):
                self.only("U2", self.code(f'customElements.define("{name}", E);'), name)
        self.only("U2", self.code('define("plugin-coverage", mount);'), "plugin-coverage")
        self.only("U2", self.annex('customElements.define("tehas-plugin-obeya-room", E);'))
        self.only("U2", self.annex("customElements.define(name, E);"), "not written out")

    def test_a_page_that_loads_from_elsewhere(self) -> None:
        for page in ("<script>x</script>", '<script src="https://a.example/a.js"></script>', '<script src="/fun/a.js"></script>', "<script src=//a.example/a.js></script>",
                     '<link href="../a.css">', '<body onload="x">', '<iframe src="a.html"></iframe>', '<base href="a">', '<meta http-equiv="refresh" content="0">', '<img src="data:image/png,x">'):
            with self.subTest(page):
                self.only("U11", self.code(page=page))
        self.only("U11", self.run_on(component(), {}), "build first")
        self.only("U11", self.code(manifest=component(entry="dist/view/../../tehas-plugin.json")))
        for listed in ({}, {"app": "dist/view/wasm/app.wasm"}, {"app": {"path": "dist/view/wasm/app.wasm"}}, {"app": {"path": "dist/view/term.js"}}):
            with self.subTest(listed):
                self.only("U11", self.code(manifest=component(modules=["app"]) | {"view_wasm": listed}), "module 'app'")


class Manifest(Case):
    def change(self, view: dict | None = None, **top: object) -> dict:
        m = copy.deepcopy(GOOD) | top
        m["views"][0] |= view or {}
        return m

    def test_a_shape_that_does_not_fit(self) -> None:
        self.only("U1", self.html(manifest=self.change({"method": "iframe"})))
        self.only("U1", self.html(manifest=self.change({"open": "popup"})))
        self.only("U1", self.html(manifest=self.change({"entry": "dist/view/a.html"})), "'entry'")
        self.only("U1", self.html(manifest=self.change({"surprise": 1})))
        self.only("U1", self.run_on([], {}))
        self.only("U1", self.run_on(GOOD | {"views": {}}, {}))
        self.only("U1", self.code(manifest=component() | {"plugin": 2}), "not 3")
        with tempfile.TemporaryDirectory() as empty:
            self.only("U1", up.check([up.Package(Path(empty))]))

    def test_names(self) -> None:
        for name in ("Coverage", "-a", "a--b", "a_b", "", 1, "a" * 33):
            with self.subTest(name):
                self.only("U2", self.html(manifest=self.change(name=name)))
        self.only("U2", self.html(manifest=self.change({"id": "Report"})))
        twice = copy.deepcopy(GOOD)
        twice["views"].append(twice["views"][0])
        self.only("U2", self.html(manifest=twice), "two views")

    def test_two_plugins_that_lead_to_one_name(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            packages = []
            for name, view in (("a", "b-c"), ("a-b", "c")):
                root = Path(folder, name)
                root.mkdir()
                views = [{"id": view, "method": "data", "reads": [], "acts": []}]
                (root / "tehas-plugin.json").write_text(json.dumps({"plugin": 3, "name": name, "views": views}))
                packages.append(up.Package(root))
            self.only("U2", up.check(packages), "tehas-plugin-a-b-c is a view of a and of a-b")

    def test_access_that_is_not_declared(self) -> None:
        for view in ({"reads": None}, {"acts": "run-again"}, {"reads": ["queue"]}, {"reads": [{"name": "queue"}]}, {"reads": [{"name": "queue", "from": "github"}]},
                     {"reads": [{"name": "https://a.example/", "from": "self"}]}, {"reads": [{"name": "queue", "from": "factory", "url": "x"}]}):
            with self.subTest(view):
                self.only("U8", self.html(manifest=self.change(view)))
        for kind, name, source in (("reads", "live:running", "factory"), ("reads", "cycles", "industry"), ("acts", "issue:draft", "factory")):
            with self.subTest(name):
                self.only("U8", self.html(manifest=self.change({kind: GOOD["views"][0][kind] + [{"name": name, "from": source}]})), f"no ask covers '{name}'")
        for name in ("live:status", "../a.json", "/a.json", "a//b"):
            with self.subTest(name):
                self.only("U8", self.html(manifest=self.change({"reads": [{"name": name, "from": "self"}]})))
        self.only("U8", self.html(manifest=self.change({"acts": []})), "'run-again'")
        self.only("U8", self.html(manifest=self.change(asks=[])), "asks")
        self.only("U8", self.html(manifest=self.change(actions={})), "actions")
        self.only("U8", self.html('<button type="button">a</button>'), "names no action")
        self.only("U8", self.html('<button data-tehas-action="delete-all">a</button>'), "delete-all")
        self.only("U8", self.html('<button data-tehas-action="run-again" data-tehas-args="x">a</button>'))
        self.only("U8", self.code('channel.press("delete-all", {})'), "delete-all")
        self.only("U8", self.code("channel.press(`delete-all`, {})"), "delete-all")

    def test_extras(self) -> None:
        for method in ("html", "data"):
            with self.subTest(method):
                self.only("U9", self.html(manifest=self.change({"method": method, "extras": ["stream:terminal"]})))
        self.only("U9", self.code(manifest=component(extras=["stream:terminal"]), third_party=True), "vetted")
        for extra in ("links", "device:", "stream", "stream:", 1):
            with self.subTest(extra):
                self.only("U9", self.code(manifest=component(extras=[extra])))

    def test_a_frame(self) -> None:
        for origin in (None, "http://a.example", "https://a.example/", "https://a.example/app", "https://*.example", "https://a@b.example", "https://", "self"):
            with self.subTest(origin):
                view = {"id": "app", "method": "frame", "origin": origin}
                self.only("U10", self.run_on({"plugin": 3, "name": "a", "views": [view]}, {}))
        view = {"id": "app", "method": "frame", "origin": "https://a.example", "reads": []}
        self.only("U10", self.run_on({"plugin": 3, "name": "a", "views": [view]}, {}), "'reads'")


class Program(Case):
    def test_it_ends_with_1_on_a_break_and_0_without(self) -> None:
        for html, code in ((HTML, 0), ("<script>x</script>", 1)):
            with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as said:
                root = Path(folder)
                (root / "tests/views/report").mkdir(parents=True)
                (root / "tehas-plugin.json").write_text(json.dumps(GOOD))
                (root / "tests/views/report/a.html").write_text(html)
                self.assertEqual(up.main([folder]), code)
                self.assertIn("U4 tests/views/report/a.html:1" if code else "ok", said.getvalue())

    def test_the_list_itself(self) -> None:
        allowed = up.HtmlList()
        never = {"script", "iframe", "object", "embed", "base", "meta", "link", "style", "form", "input", "template", "dialog", "slot", "use", "foreignObject", "animate", "set", "image"}
        self.assertFalse(never & (set(allowed.html) | set(allowed.svg)))
        names = set(allowed.every).union(*allowed.html.values(), *allowed.svg.values())
        bad = [n for n in names if n.startswith("on") or n in {"style", "srcdoc", "srcset", "action", "formaction", "target", "ping", "is", "slot", "part", "autofocus", "popover", "popovertarget", "command", "commandfor", "nonce", "xlink:href"}]
        self.assertEqual(bad, [])
        self.assertEqual([n for n in names if n.startswith("data-") and n not in {"data-state", "data-tehas-action", "data-tehas-args", "data-tehas-path"}], [])


class Whole(Case):
    def test_every_rule_has_a_case_that_breaks_it(self) -> None:
        """Runs the cases again on its own, so it holds in any order."""
        Case.broken.clear()
        result = unittest.TestResult()
        for case in (Html, Css, Code, Manifest):
            unittest.defaultTestLoader.loadTestsFromTestCase(case).run(result)
        self.assertTrue(result.wasSuccessful())
        rules = set(re.findall(r"^  (U[0-9]+) ", up.__doc__ or "", re.M))
        self.assertEqual(rules, set(re.findall(r'"(U[0-9]+)"', Path(up.__file__).read_text(encoding="utf-8"))))
        self.assertEqual(Case.broken, rules)


class Hostile(Case):
    """The hostile documents, which a host runs through its own cleaning."""

    documents = json.loads(Path(__file__).with_name("ui_plugin_hostile.json").read_text(encoding="utf-8"))

    def test_each_document_is_whole_and_named_once(self) -> None:
        for d in self.documents:
            self.assertEqual(set(d), {"name", "why", "html", "shows"}, d)
            self.assertIn("", d["shows"], d["name"])
        names = [d["name"] for d in self.documents]
        self.assertEqual(len(names), len(set(names)))

    def test_no_document_would_pass_as_a_plugins_own(self) -> None:
        for d in self.documents:
            with self.subTest(d["name"]):
                self.assertTrue(self.html(d["html"]))

    def test_the_values_read_the_same_in_a_browser(self) -> None:
        """`values` is read here and as a JavaScript RegExp: only what both take alike."""
        data = json.loads(up.LIST.read_text(encoding="utf-8"))
        named = set(data["attributes"]).union(*(e["attributes"] for e in data["elements"]))
        self.assertLessEqual(set(data["values"]), named)
        self.assertEqual(set(data["values"]), set(up.VALUE_SAYS))
        for name, rule in data["values"].items():
            self.assertNotRegex(rule, r"\(\?|\\[AZzdDwWbB]|[\^$]\Z|\A\^", name)


if __name__ == "__main__":
    unittest.main()
