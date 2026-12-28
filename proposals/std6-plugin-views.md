# Proposal: how a view gets onto a page

Status: taken into the std6 draft on 2026-12-28, as
[std6/views.md](../std6/views.md), which is the text to read and to change.
What follows is kept as it was proposed.

A draft proposal of 2026-12-27. It is not standard text, changes no
rule, and asks nothing of any repository. The direction is the owner's of
the same day; the rule text below is a draft for review. Nothing here is
built.

## 1. What changes, in short

std5 has one way for a plugin's view to reach a person: a sandboxed frame.
A frame does not grow with its content, and focus, links and sign-in each
need special handling. This proposal keeps the sandbox and stops making
every view pay for it.

- **An annex's view** is a web component in the page. An annex is our own
  code.
- **A plugin's view** uses one of four methods: `html` (the default),
  `data`, `component` or `frame`.
- **Every view** has a name that says where it comes from, and a list of
  what it reads and does.
- **A plugin's code** still never runs in the host's own page.

## 2. Why a new major

A minor only adds and refines ([VERSIONS.md](../VERSIONS.md)). These std5
rules would change what they require:

| std5 rule | What it says | What this proposal needs |
| --- | --- | --- |
| Architecture A7 | A part never ships code into the shell, and its screens are drawn from one catalog | A7 is rewritten: Industry, through Interface, is the only page server; parts bring components or HTML under the methods here; the catalog holds for `data` alone |
| Plugin standard §14, output | HTML in a run's output is escaped | A view's HTML is cleaned against a list and shown |
| Plugin standard §9, placement | A page view is one frame the size of the page | Only `component` and `frame` views are in a frame |
| Plugin standard §14, WebAssembly | A view's module only computes, in a worker, and binds no web API | A module may draw, inside the view's sandbox |
| Plugin standard §2, guarantee 7 | A view loads nothing from another site itself | A `frame` view shows an app from its own address |
| Coding rule R16 | Modern Web Guidance is a strong SHOULD | A MUST for every front end |
| Plugin standard §5, devices | An admin may grant a device to any plugin | Only a plugin on the vetted list may hold one |

What does not conflict, such as names and the list of methods, could go to
std5 alone. It is kept here so that the subject changes once.

## 3. Definitions

| Term | Meaning |
| --- | --- |
| the page | The host's own page, in the host's origin, with the person's session |
| a view | One piece of a page that a part other than the host supplies |
| the element | The custom element that stands for one view in the page. For a plugin it is always the host's code |
| a method | How a plugin's view reaches its element: `html`, `data`, `component` or `frame` |
| cleaning | Keeping only what the HTML list names, before a plugin's HTML enters the page |
| the sandbox | An opaque frame served by the host, as std5 plugin standard §14 defines it |
| the HTML list | The elements, attributes and style rules a plugin's HTML may use, kept in this standard |
| an extra | A power the sandbox takes away that the element carries out for a vetted plugin's view: `stream:<source>` or `device:<feature>` |
| a vetted plugin | A plugin on the host's signed list (std5 plugin standard §11), also called blessed |

## 4. Draft rules

The key words are BCP 14's. "Host" is the program that serves the page.

### 4.1 Names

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

### 4.2 An annex's component

- An annex's view is one custom element, run in the page.
- The host MUST serve its script from the host's own address, and only
  after the annex package's digest matches the approved one.
- The page's policy MUST name the script by hash. An annex's script MUST
  NOT load code from elsewhere.
- The element takes attributes and data in, gives events out, and cleans up
  when removed. It is drawn with the host's kit (coding rule R11).
- This is for annexes only. A plugin MUST NOT use it, a vetted one
  included.
- In manifest number 3 the view of an annex has no `method`, and its `entry` is
  that script, not a page. A host that cannot run it yet MUST refuse the view
  and say so.

An annex's component runs with the person's session. Its declared access
(4.8) catches mistakes and does not contain hostile code. The approval of
the annex is the boundary.

*Checked:* host tests refuse a script whose digest differs, and one that a
plugin offers.

### 4.3 A plugin's methods

- The manifest's number moves to `"plugin": 3`. It names each view's
  `method`. With none named, it is `html`.
- A host MAY go on reading number 2, where every view is `component`.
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

### 4.4 `html`

- A run writes the view's HTML as output, in the file `<view id>.html`, and its
  style sheet, if any, in `<view id>.css`. The names are fixed, so the manifest
  does not name them. Each new output replaces the one before. No plugin code
  stays running to feed the page.
- **The HTML list is this standard's.** It is one file in the line's
  `checks/`, written as a configuration of the browser's Sanitizer API, with
  a pattern for the values of some attributes and a set of hostile documents
  beside it. A host or a plugin MUST NOT widen it. The reason for each unusual
  entry is in [std6/html-list.md](../std6/html-list.md).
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
  view's own file, an inline image or an `https` link (4.9); a form's `action`; a password field.
- A plugin's style sheet is an output of its own, never inside the HTML. It
  loads nothing: no `@import`, no `@font-face`, no `url()`, and no escape that
  could hide one. The host MUST refuse a sheet that breaks this, whole, and
  show the view without it.
- The host MUST put the result in a shadow root of the element, with the
  kit's styles and the theme's variables inside, so a plugin's styles do not
  reach the page. The host MUST clip the view with a box outside the element:
  a plugin's `:host` rule can undo a clip on the element itself.
- A button names an action of the manifest and its arguments. The element
  sends the press; std5's rules on presses hold, the host's own confirm for
  a press that acts as the person included.
- **People who use a keyboard or a screen reader.** Replacing the HTML MUST
  NOT move or lose the focus, move what the person is reading, or open or
  close a part they closed or opened. The host puts these back by `id`. While
  the person has text selected in the view, the host MUST hold the new output:
  a selection can be put back only where its text is still the same. An output that is the same as the last
  changes nothing. While a view loads, the element sets
  `aria-busy="true"`; a progress note stands outside the busy part, in a
  live region, and never uses `role="alert"`.
- The page's policy MUST refuse inline script, so a fault in the cleaning
  is stopped a second time.

A shadow root keeps styles apart. It is not what makes this safe: the
cleaning and the page's policy are.

*Checked:* the standard's check in the plugin's CI. Host tests run the
hostile documents through the cleaning in each supported browser, with
`setHTML()` and with DOMPurify, and show that what is left is on the list,
that nothing runs, loads or is drawn outside the view's box, and that focus,
place and selection stay.

### 4.5 `data`

- The view is a document checked against the view schema and drawn from the
  renderer's catalog. This is the one method the catalog of architecture rule
  A7 holds for (section 2).
- This settles an open point of std5's plugin standard: a plugin's view MAY
  be an A2UI surface.

*Checked:* the host's schema and catalog tests.

### 4.6 `component`

- This is std5's plugin view, kept: an opaque frame with `allow-scripts`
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

*Checked:* std5's checks for a view, plus host tests that a module gets no
page, session, storage or network.

### 4.7 `frame`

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

### 4.8 Declared access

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

A draft of the shape:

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

### 4.9 Links and extras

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
  the caps on ordinary messages: a draft is 4 MiB a second to the view and
  256 KiB a second from it, 200 messages a second each way, and 256 KiB in one
  message. The view acknowledges what it has used, and the host sends at most
  1 MiB ahead of that, so a slow view slows its source and nothing is lost.
- `device:<feature>`, such as `device:microphone`: std5's two keys stay.
  The admin grants it, the browser asks the person, and the element shows a
  sign while the device is in use. **The element uses the device, not the
  view:** browsers refuse a microphone to an opaque frame, whatever its
  `allow` says. The element records and passes the sound over the port as a
  `stream`.
- Both are for `component` views.

*Checked:* host tests that a link opens on a click only, that a plugin off
the list is refused each extra, and that a stream over its cap is ended.

### 4.10 The look

- A view takes its design from the host's page: the theme, then the kit's
  parts, then its own layout of them.
- A view SHOULD add a style of its own only where no part of the kit fits.
- A `frame` view keeps its own look.

*Checked:* in review.

### 4.11 A full page

A full page is the same view with more room. The method does not change.

- A view's manifest says how it opens, as in std5: `dock`, a panel among
  others; `page`, a page of its own; `full`, over the whole page.
- **The industry and the factory** supply data, so their full page is a page
  of the host, or a `data` view they declare (4.5). They ship no page code.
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

### 4.12 Modern Web Guidance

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

## 5. Tried before any of this is a rule

Each is a small throwaway test, in every browser a host supports. On
2026-12-27 they ran in headless Chrome 159, Firefox 162 and WebKit 27.2:

| | What was tried | Result |
| --- | --- | --- |
| 1 | The cleaning, against the hostile documents | Holds with both cleaners once values are checked too (4.4). Without that, 21 to 23 faults |
| 1 | A page of 1 MiB, cleaned and shown | 0.24 to 0.47 s; at worst 0.68 s |
| 2 | Replacing the HTML under a person | Focus, place and closed parts can be put back by `id`, and selected text only where it is still the same |
| 3 | A WebAssembly module that draws in the sandbox | Works, its bytes handed over the port |
| 4 | The microphone in an opaque frame | Refused in all three. Recorded by the element and passed on: works in Chrome, 50 messages and 31 KiB a second |
| 5 | A terminal over `stream` | 1 MiB a second for a minute, and a key answered within 0.05 s |

**Not tried yet:** real Safari, a screen reader over a replacement, and a
person's speech, in Firefox and Safari too. Each needs a person at the
device. The results are on tehas-app/tehas-interface#193, #194 and #195.

## 6. To decide in review

- The first contents of the HTML list ([std6/html-list.md](../std6/html-list.md)).
- What some words of `asks` give: `viewer:login`, `issue:draft`, `pages`,
  `cycles` and `industry:logs`
  ([tehas-factory #5828](https://github.com/tehas-app/tehas-factory/issues/5828)).
  Until a word is settled, a host MUST NOT grant it to a view.
- How long a host goes on reading manifest number 2.
- The address of a plugin's page, and whether the path joins the view's
  context.

Decided by the owner on 2026-12-27: only apps with no sign-in at first,
links for every plugin, manifest number 3, the HTML list in this
standard with a check that fails a plugin that goes off it, and A7 rewritten
in std6 with its catalog kept for `data` alone.

The cleaning and the accessibility rules follow
[Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance)
1.0.5, its guides on sanitizing HTML and on streaming it.

## 7. Moving from std5

- A plugin's view written for std5 is a `component` view. Its manifest moves
  to number 3 and adds `method` and its lists. Its code does not have to
  change.
- An embedded annex plugin's framed view becomes the annex's component. The
  relay that carries its calls stays until then.
- A host's own elements take their prefix. `<tehas-plugin-view>` has to be
  renamed, since it reads as a plugin named `view`.
