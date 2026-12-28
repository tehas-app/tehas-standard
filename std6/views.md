# View standard std6

Part of tehas-standard std6. How a piece of a page that a part other than
the host supplies gets onto that page: its name, how it is drawn, what it
may read and do, and what holds it in. A draft: no part follows it yet.

- **An annex's view** is a web component in the page. An annex is our own
  code.
- **A plugin's view** uses one of four methods: `html` (the default),
  `data`, `component` or `frame`.
- **Every view** has a name that says where it comes from, and a list of
  what it reads and does.
- **A plugin's code** never runs in the host's own page.

## Conformance language

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and
"OPTIONAL" in this document are to be interpreted as described in BCP 14
[RFC 2119] [RFC 8174] when, and only when, they appear in all capitals, as
shown here.

A plain statement of what a conformant plugin or host does ("the element
sends the press") is a requirement, read as MUST or MUST NOT. A section
marked *informative* explains and adds no requirement.

## Normative references

- BCP 14: [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174), the key words.
- The HTML Sanitizer API, for `setHTML()` and the form of the HTML list.
- [DOMPurify](https://github.com/cure53/DOMPurify), where a browser has no `setHTML()`.
- [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance) 1.x (§12).
- [std6/plugins.md](plugins.md), [std6/coding.md](coding.md), [std6/architecture.md](architecture.md) and [html-list.md](html-list.md) of this tag.

## Terms

| Term | Meaning |
| --- | --- |
| the page | The host's own page, in the host's origin, with the person's session |
| a view | One piece of a page that a part other than the host supplies |
| the element | The custom element that stands for one view in the page. For a plugin it is always the host's code |
| a method | How a plugin's view reaches its element: `html`, `data`, `component` or `frame` |
| cleaning | Keeping only what the HTML list names, before a plugin's HTML enters the page |
| the sandbox | An opaque frame served by the host, as the plugin standard's §14 defines it |
| the HTML list | The elements, attributes and style rules a plugin's HTML may use, kept in this standard |
| an extra | A power the sandbox takes away that the element carries out for a vetted plugin's view: `stream:<source>` or `device:<feature>` |
| a vetted plugin | A plugin on the host's signed list (plugin standard §11), also called blessed |

"Host" is the program that serves the page.

## 1. Names

- An element's name MUST start with the prefix of its source:

  | Source | Prefix | Example |
  | --- | --- | --- |
  | The factory's data | `tehas-factory-` | `tehas-factory-queue` |
  | The industry's data | `tehas-industry-` | `tehas-industry-model-time` |
  | An annex | `tehas-annex-<name>` | `tehas-annex-example-board` |
  | A plugin | `tehas-plugin-<name>` | `tehas-plugin-example` |
  | The host's own page parts | `tehas-interface-` | `tehas-interface-menu` |

- An annex's and a plugin's view always adds its id after the prefix, also
  when there is one view: `tehas-plugin-example-report`. A plugin's name in
  number 3 is up to 32 characters, words of small letters and digits joined by
  single hyphens.
- The host MUST derive a plugin's or an annex's prefix from its approved
  entry, never from what the view says, and MUST refuse a name outside it.
- Two sources can lead to one name: plugin `a` with view `b-c`, and plugin
  `a-b` with view `c`. The host MUST refuse the second to be turned on, and
  say which name clashes.
- Where a host gives plugins addresses of their own, no two plugins, of one
  factory or of two, may get the same one. A name and a domain joined by a
  hyphen can: the host MUST tell them apart in some other way, or refuse the
  second. An `html` or a `data` view needs no address.

*Checked:* host tests refuse a name outside the prefix and a clash.

## 2. An annex's component

- An annex's view is one custom element, run in the page.
- The host MUST serve its script from the host's own address, and only
  after the annex package's digest matches the approved one.
- The page's policy MUST name the script by hash. Where the script is more
  than one module, the host MUST hold each module to a hash of its own, one
  loaded by an `import` included, and MUST refuse one that has none. An
  annex's script MUST NOT load code from elsewhere.
- **Frames inside it.** An annex's component MUST NOT put a frame of its own
  around content that a person, a plugin or a model wrote, unless the frame
  has `sandbox` without `allow-same-origin`. It MUST NOT frame an address
  of the host. To show a plugin's view it uses the host's element.
- The element takes attributes and data in, gives events out, and cleans up
  when removed. It is drawn with the host's kit (coding rule R11).
- This is for annexes only. A plugin MUST NOT use it, a vetted one
  included.
- In manifest number 3 the view of an annex has no `method`, and its `entry` is
  that script, not a page. A host that cannot run it yet MUST refuse the view
  and say so.

An annex's component runs with the person's session. Its declared access
(§8) catches mistakes and does not contain hostile code. The approval of
the annex is the boundary.

*Checked:* host tests refuse a script whose digest differs, and one that a
plugin offers.

## 3. A plugin's methods

- The manifest's number is `"plugin": 3`. It names each view's `method`.
  With none named, it is `html`.
- A host MAY go on reading number 2, where every view is `component`, and
  says in its own contract until which release. A plugin with no view needs
  nothing of number 3: a host that reads number 2 MUST NOT refuse one for
  its number.
- A plugin SHOULD use the first method in this list that can do the job:

  | Method | The plugin supplies | Its code in the browser |
  | --- | --- | --- |
  | `html` | HTML, made by a run | None |
  | `data` | Data the host's parts draw | None |
  | `component` | A custom element, in JavaScript or WebAssembly | Only in the sandbox |
  | `frame` | The address of an app that runs on its own | Only in the app's frame |

- Any plugin MAY use any method, a third-party plugin included.
- A view uses one method. The host MUST NOT fall back from one to another.

*Checked:* the host's closed manifest schema.

## 4. `html`

- A run writes the view's HTML as output, in the file `<view id>.html`, and its
  style sheet, if any, in `<view id>.css`. The names are fixed, so the manifest
  does not name them. Each new output replaces the one before. No plugin code
  stays running to feed the page.
- **The HTML list is this standard's.** It is one file,
  [`tools/ui_plugin_html_list.json`](../tools/ui_plugin_html_list.json),
  written as a configuration of the browser's Sanitizer API, with a pattern
  for the values of some attributes and a set of hostile documents beside it. A host or a plugin MUST NOT widen it. The reason for each unusual
  entry is in [html-list.md](html-list.md).
- **A plugin that uses anything off the list does not conform.** A check of
  this standard runs over the HTML and the style sheets the plugin's tests
  produce, and fails on the first thing the list does not name. A plugin
  that fails is not vetted.
- **The host cleans all the same,** at every output, since a run can write
  what no test showed. It MUST use `setHTML()` with the list. Where a
  browser lacks it, the host MUST use DOMPurify, as a verified vendor
  library (coding rule R11), with the same list. It MUST NOT use a
  cleaner of its own in their place, `innerHTML` with uncleaned text, or a
  method whose name ends in `Unsafe`. What is dropped is recorded, so the
  plugin's author can see it.
- **The cleaning happens in a document that is not shown,** so nothing in it
  loads. Before the host moves the result into the page it MUST go through
  what is left once more: an element or an attribute the list does not name,
  by namespace and name, is removed, and so is an attribute whose value does
  not match the list's pattern. This is needed with both cleaners: they keep
  `src="/sign-out"` and `fill="url(/anything)"`, and a browser fetches both
  with the person's cookies.
- The two cleaners do not leave the same text for every hostile document, and
  need not. What is left MUST be on the list, and MUST show nothing the
  hostile document's entry does not allow.
- The list MUST NOT hold: `script`, `iframe`, `object`, `embed`, `base`,
  `meta`, `link`; any event handler attribute; any address that is not the
  view's own file, an inline image or an `https` link (§9); a form's `action`; a password field.
- A plugin's style sheet is an output of its own, never inside the HTML. It
  loads nothing: no `@import`, no `@font-face`, no `url()`, and no escape that
  could hide one. The host MUST refuse a sheet that breaks this, whole, and
  show the view without it.
- The host MUST put the result in a shadow root of the element, with the
  kit's styles and the theme's variables inside, so a plugin's styles do not
  reach the page. The host MUST clip the view with a box outside the element:
  a plugin's `:host` rule can undo a clip on the element itself.
- A button names an action of the manifest and its arguments. The element
  sends the press; the plugin standard's rules on
  presses hold (§14 there), the host's own confirm for
  a press that acts as the person included.
- **People who use a keyboard or a screen reader.** Replacing the HTML MUST
  NOT move or lose the focus, move what the person is reading, or open or
  close a part they closed or opened. The host puts these back by `id`. While
  the person has text selected in the view, the host MUST hold the new output:
  a selection can be put back only where its text is still the same. An output that is the same as the last
  changes nothing. While a view loads, the element sets
  `aria-busy="true"`; a progress note stands outside the busy part, in a
  live region, and never uses `role="alert"`.
- **Size.** A plugin's page MUST be at most 1 MiB and its style sheet at most
  256 KiB, in bytes. The host MUST take a page and a sheet of that size. It
  MAY take more, and MUST refuse one over its own cap whole, never cut.
- The page's policy MUST refuse inline script, so a fault in the cleaning
  is stopped a second time.

A shadow root keeps styles apart. It is not what makes this safe: the
cleaning and the page's policy are.

*Checked:* the standard's check in the plugin's CI. Host tests run the
hostile documents through the cleaning in each supported browser, with
`setHTML()` and with DOMPurify, and show that what is left is on the list,
that nothing runs, loads or is drawn outside the view's box, and that focus,
place and selection stay.

## 5. `data`

- The view is a document checked against the view schema and drawn from the
  renderer's catalog. This is the one method the catalog of architecture rule
  A7 holds for ([std6/architecture.md](architecture.md)).
- The document MAY be an A2UI surface.
- **An annex** declares a `data` view as any part does under A7, through its
  API. It is not in the annex's plugin manifest, whose views are components
  (§3).

*Checked:* the host's schema and catalog tests.

## 6. `component`

- The view is framed as the plugin standard says ([std6/plugins.md](plugins.md)
  §9, §14): an opaque frame with `allow-scripts`
  and never `allow-same-origin`, a policy written from hashes,
  `connect-src 'none'`, and one message port to the element.
- The element MUST show the plugin's name outside the frame, and MUST set
  the frame's size from the size the view reports, up to a cap of the
  host's.
- **WebAssembly.** A view MAY run a module that draws, on the frame's main
  thread or in a worker:
  - the view's `modules` holds names of the manifest's `view_wasm`, which has
    each module's path, source and recipe, and only then does the policy allow
    `'wasm-unsafe-eval'`;
  - the host hands the module's bytes over the port, from the approved
    package;
  - its imports MAY bind web APIs through the plugin's own script, since
    the frame is the boundary; vetting lists them;
  - threads and shared memory stay refused.

*Checked:* the plugin standard's checks for a view, plus host tests that a module gets no
page, session, storage or network.

## 7. `frame`

- For an app that runs on its own, has its own pages and **needs no
  sign-in**. An app that needs one is not supported in this version.
- Such an app is open to anyone who can reach its address, so it MUST NOT
  show private data on the strength of being framed.
- The manifest names one exact `https` origin, and an admin MUST approve
  that origin. The ask is `view:<id>`, as for any view; there is no other.
- The origin MUST NOT be the host's, and MUST NOT be able to read a cookie
  of the host.
- The host SHOULD show it on a route of its own, in one frame the size of
  the page, or open it in a new tab. Where it stands among other views, its
  frame has a fixed size the host sets.
- The host MUST NOT give the app a session, a token or the person's
  identity.
- The frame gets no message port and none of the extras.

*Checked:* host tests of the route, the refused origins and the absent
credentials.

## 8. Declared access

- Each view MUST list what it reads and what it does, each by name and with
  its source: `industry`, `factory` or `self`. It MUST NOT hold an address.
- The list is approved with the version. A version that adds an entry waits
  for a new approval, and the approved version keeps running.
- The host MUST refuse a call the list does not name, before any work is
  done, and MUST check that this person may make it. A view never gets more
  than the person has.
- A view's list MUST fit within its plugin's grants, by the same words. `asks`
  says what the plugin may have, and `reads` and `acts` the part one view uses:

  | Entry | Its `name` is | Needs |
  | --- | --- | --- |
  | A read from `factory` or `industry` | the word of the ask, such as `live:status` | that word in `asks` |
  | A read from `self` | a file of the run's output, such as `notes.json` | nothing more |
  | An act from `self` | an action of the manifest | `action:<name>` in `asks` |
  | An act from `factory` or `industry` | the word of the ask, such as `issue:draft` | that word in `asks` |

  An `html` view does not list its own page. A manifest whose view names what
  no ask covers is refused when it is read. An annex has no asks: its grants
  are its approved entry's.

The shape:

```json
{
  "id": "report",
  "method": "html",
  "reads": [{"name": "live:status", "from": "factory"}],
  "acts": [{"name": "run-again", "from": "self"}]
}
```

*Checked:* host tests of a call off the list, a call the person may not
make, and a version that asks for more.

## 9. Links and extras

- **Links are for every plugin,** vetted or not, in an `html`, `data` or
  `component` view. The element opens an `https` address in a new tab, with
  no opener and no referrer, only on the person's own click, and shows the
  address first. A view cannot open one by itself.
- Only a vetted plugin MAY hold an extra, and only for a view that asks for
  it by name. A third-party plugin off the list MUST NOT.
- An extra on a plugin that is not vetted refuses that view, and the host says
  so. The plugin's other views and parts go on: what is vetted can change, and
  the manifest does not.
- `stream:<source>`, such as `stream:terminal`: a live two-way stream with that
  named source of the host. The
  element holds the connection and passes messages over the port. The view
  never learns an address. The host sets caps in bytes a second, apart from
  the caps on ordinary messages: 4 MiB a second to the view and
  256 KiB a second from it, 200 messages a second each way, and 256 KiB in one
  message. The view acknowledges what it has used, and the host sends at most
  1 MiB ahead of that, so a slow view slows its source and nothing is lost.
- `device:<feature>`, such as `device:microphone`: the plugin standard's two
  keys hold (§14 there).
  The admin grants it, the browser asks the person, and the element shows a
  sign while the device is in use. **The element uses the device, not the
  view:** browsers refuse a microphone to an opaque frame, whatever its
  `allow` says. The element records and passes the sound over the port as a
  `stream`.
- Both are for `component` views.

*Checked:* host tests that a link opens on a click only, that a plugin off
the list is refused each extra, and that a stream over its cap is ended.

## 10. The look

- A view takes its design from the host's page: the theme, then the kit's
  parts, then its own layout of them.
- A view SHOULD add a style of its own only where no part of the kit fits.
- A `frame` view keeps its own look.

*Checked:* in review.

## 11. A full page

A full page is the same view with more room. The method does not change.

- A view's manifest says how it opens: `dock`, a panel among
  others; `page`, a page of its own; `full`, over the whole page.
- **The industry and the factory** supply data, so their full page is a page
  of the host, or a `data` view they declare (§5). They ship no page code.
- **An annex or a plugin** that opens a view as `page` gets a route of the
  host's, one address for each source and view (tehas: `/v/<annex>/<view>`
  today for an annex; `/p/<plugin>/<view>` is proposed for a plugin). The
  factory it is shown for is in the query.
- The host MUST keep its own menu and sign-in around the page. The element
  fills the area below the menu: for `html` and `data` the page scrolls as
  any page does; for `component` and `frame` one frame fills the area, so
  there is no content size to follow.
- The source supplies the menu entry's label. The host draws the entry and
  decides where it stands.
- **Pages within a page.** A view MAY have paths below its own route. The
  host passes the path to the view with its context, and for `html` to the
  run that makes the HTML. A view asks the host to go to another of its
  paths; it never changes the address itself. Back, reload and a shared
  link then work.
- `full` is for a view that needs the whole window for a while, such as a
  terminal. The host draws the way out, and the view cannot remove it.
- A view that is wanted both as a panel and as a page is two views in the
  manifest.

*Checked:* host tests of the route, the menu and the way out around each
method, a path passed to the view, and a view that cannot change the
address.

## 12. Modern Web Guidance

- Coding rule R16 becomes a MUST. It holds for every front end: a host's
  pages, an annex's component, and a plugin's view in any method but
  `frame`.
- Whoever changes a page or a view reads the
  [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance)
  1.x guides for the features the change touches, before writing and again
  in review. The repository's `AGENTS.md` says so.
- R16's last point stays: where a guide and the kit's rules differ, the
  kit's rules hold.

*Checked:* as R16. The architecture test also reads `AGENTS.md` for the
name, in a repository that has a page or a view.

## 13. Whose name counts, who sees an answer, and how old a view is

- **The person is the host's to say.** The host takes who is asking from its
  own session, for every read and every press. A name, a login or an id that
  a view, a page or a message carries MUST NOT count as the person.
- **A run is not a person.** A view's HTML or data made by a run is the same
  for everyone who may see the view. It MUST NOT be made for one person, and
  the host MUST NOT give a run the name of whoever has the view open. A run
  that a press starts may learn who pressed, under `viewer:login` alone.
- **An answer goes to the one who pressed.** What a press returns is shown
  only in the page load that pressed, and never goes into the output that
  others see. For `html` and `data` the element shows it, as text, outside the
  view's own content.
- **How old it is.** The element MUST show when the output it shows was made,
  by the host's clock. When a later run failed, or its output was refused, the
  element keeps the last good output and MUST say that it is an old one and
  why. It never shows an old output as new.
- With no good output yet, the element says that there is none and why. It
  does not stay empty.

*Checked:* host tests of a press whose arguments name another person, of an
answer that a second page load does not get, and of a failed and a refused
run after a good one, each with its note.

## 14. How each rule is checked

`tools/ui_plugin.py` reads a built package and holds what can be known without
a browser. It is the plugin's own gate, in its CI. The rest is a test of the
host's, in each browser it supports.

| Section | The package check | The host's tests |
| --- | --- | --- |
| §1 names | U2 | A name outside the prefix, a clash, two plugins at one address |
| §2 an annex's component | U6, U7 | A script or a module whose hash differs, one a plugin offers, a frame without a sandbox |
| §3 methods | U1, U3 | The closed manifest schema |
| §4 `html` | U4, U5, U6 | The hostile documents, `tools/ui_plugin_hostile.json`, with both cleaners; the size caps; focus, place and selection at a new output |
| §5 `data` | U1, U3 | The view schema and the catalog |
| §6 `component` | U7, U11 | No page, session, storage or network, for a module too |
| §7 `frame` | U10 | The route, the refused origins, no credentials |
| §8 declared access | U8 | A call off the list, a call the person may not make, a version that asks for more |
| §9 links and extras | U5, U9 | A link on a click only, an extra refused, a stream over its cap ended |
| §10 the look | none | None: in review ([std6/repository.md](repository.md) §5) |
| §11 a full page | U1 | The route, the menu, the way out, a path passed on |
| §12 Modern Web Guidance | none | None: `AGENTS.md` names it, and review asks |
| §13 person, answer, age | none | As §13 says |

The host cleans every output and frames every component all the same: a
package that passes the check is still not trusted.

## 15. Moving from std5

*Informative.*

- **A plugin with no view** changes nothing for this standard, and moves to
  number 3 when its host stops reading number 2.
- **A plugin's view written for std5** is a `component` view. Its manifest
  moves to number 3 and adds `method`, `reads` and `acts`. Its code does not
  have to change. Where a run can write the view as HTML, `html` is the
  method to move to.
- **An embedded annex plugin's framed view** becomes the annex's component.
  The relay that carries its calls ([std6/plugins.md](plugins.md) §9) stays
  until then.
- **A host** reads number 3 beside number 2 first, then draws each method. Its
  own elements take their prefix: `<tehas-plugin-view>` has to be renamed,
  since it reads as a plugin named `view`.
- **A repository with pages** names Modern Web Guidance 1.x in its
  `AGENTS.md` before it writes `std6` (R16).

What std6 changes in std5's rules is listed in
[std6/coding.md](coding.md) §10.

## 16. What was tried

*Informative.* On 2026-12-27 in headless Chrome 159, Firefox 162 and WebKit
27.2, and on 2026-12-28 by a person in Safari 27.2 on a Mac. The results are on
tehas-app/tehas-interface#193, #194 and #195.

| What was tried | Result |
| --- | --- |
| The cleaning, against 56 hostile documents | Holds with both cleaners once values are checked too (§4). Without that, 21 to 23 faults. Safari holds, with DOMPurify |
| A page of 1 MiB, cleaned and shown | 0.24 to 0.47 s, at worst 0.68 s; at most 0.15 s in Safari |
| Replacing the HTML under a person | Focus, place and closed parts can be put back by `id`, and selected text only where it is still the same. VoiceOver kept its place |
| A WebAssembly module that draws in the sandbox | Works, its bytes handed over the port |
| The microphone in an opaque frame | Refused in all three. Recorded by the element and passed on: every message arrives, in Chrome and Safari |
| Real speech, recorded and passed on, in Safari | **Not good enough.** Understandable, not good; live speech was cut off or had gaps. The cause is not known |
| A terminal over `stream` | 1 MiB a second for a minute, and a key answered within 0.05 s |

Not tried: other screen readers, a phone, and real speech in Firefox.

## Open

- **How sound is recorded:** the rate, and the browser's own processing
  (tehas-app/tehas-interface#194). That the element records, and never the
  view, does not hang on it.
- What some words of `asks` give: `viewer:login`, `issue:draft`, `pages`,
  `cycles` and `industry:logs`
  ([tehas-factory #5828](https://github.com/tehas-app/tehas-factory/issues/5828)).
  Until a word is settled, a host MUST NOT grant it to a view.
- The address of a plugin's page, and whether the path joins the view's
  context.
