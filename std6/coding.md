# Coding standard std6

Part of tehas-standard std6. A repository follows it when its
`.tehas/tehas.toml` (or, before it moves, `tehas.toml` at the root) says
`[standard] version` names the std6 line: `"std6"`, which follows the
line's latest stamp, or freezes at one stamp with `stamp` (see
[std6/repository.md](repository.md) §1).

v3 is v2 plus rules for code that runs in a browser or in a plugin
(R11 to R16), with the plugin rules written for the plugin standard of
their version ([std6/plugins.md](plugins.md); manifest `"plugin": 3` here).

std4 is v3 with stronger proof: property tests for every model (R13),
the Rust proofs before a release candidate as well as a final, and
decisions with weight made in proved Rust
([std6/repository.md](repository.md) §7; §8 below). It is the first
major named `stdN`, never `vN`, so a version of the standard is not read
as a product's release.

std5 is std4 with the changes of §9 below to R11, R12 and R13, beside
the confinement rules A9 to A11 of the architecture standard.

std6 is std5 with two subjects changed: how a view gets onto a page, and
who owns what a program holds while it runs (R17 to R19, and R5 measured
by what crosses an interface) (§10 below). It is a draft, and no repository follows it yet. It names:

| With coding standard std6 | Valid version |
| --- | --- |
| Architecture standard | [std6/architecture.md](architecture.md) |
| External contracts | [std6/contracts.md](contracts.md) |
| Plugin standard | [std6/plugins.md](plugins.md), manifest `"plugin": 3` |
| View standard | [std6/views.md](views.md), with [the HTML list's reasons](html-list.md) |
| Repository conventions | [std6/repository.md](repository.md) |
| Architecture patterns | [std6/patterns.md](patterns.md): the published patterns the rules rest on |
| Check libraries | [std6/checks/rust.toml](checks/rust.toml) (repository conventions §1.3) |
| The architecture script | [std6/architecture-script.md](architecture-script.md) |
| Jigs | [std6/jigs/](jigs/README.md) (repository conventions §10) |
| Codemods | [std6/codemods/](codemods/) (repository conventions §10) |

So a reader who finds `std6` in a repository knows every rule its code
follows from the directory `std6/` alone.

## Conformance language

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and
"OPTIONAL" in this document are to be interpreted as described in BCP 14
[RFC 2119] [RFC 8174] when, and only when, they appear in all capitals, as
shown here.

A plain statement of what a conformant repository, plugin or host does
("the host refuses", "a plugin never writes") is a requirement, read as
MUST or MUST NOT. A section marked *informative* explains and adds no
requirement.

## Normative references

- BCP 14: [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174), the key words.
- The other parts of this tag: [std6/architecture.md](architecture.md), [std6/contracts.md](contracts.md), [std6/plugins.md](plugins.md), [std6/repository.md](repository.md), [std6/patterns.md](patterns.md).
- The host's front-end standard for the kit (tehas `host/docs/frontend.md`) at the host release a repository pins.
- [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance) 1.x, its release tags `v1.*`, the web platform guides front-end work is reviewed against (R16).

## 1. Aim and scope

**Aim.** A resilient architecture, not a code style:

- a supplier changes, one module changes;
- a supplier fails, the program carries on and reports it once;
- a crash loses nothing;
- a contract changes without a flag day.

**Scope.** Every repository of the tehas system that holds a program,
plugins included. Skills, prose and settings repositories are out of
scope.

**Not in scope.** Naming, formatting, function length, comment style and
the rest of a repository's style stay as its `AGENTS.md` says. The
standard sets where knowledge lives and how the parts meet, not how a line
reads.

## 2. Terms

| Term | Meaning |
| --- | --- |
| a piece of knowledge | One design decision that could change on its own: a supplier's request and answer shapes, a file format, a directory layout, the words of a set of states, a route table, a wire format, a rule of the business |
| its owner | The one module that knows a piece of knowledge. Everyone else asks it |
| a module | A unit with an interface: a crate, a Rust module, a JavaScript or WebAssembly module. Never a plugin |
| deep, shallow | Deep: the interface is small against what it hides. Shallow: the interface is nearly as large as the body |
| a seam | Where two modules or two programs meet |
| a port | An interface named in our terms for what a program needs from outside |
| an adapter | The one implementation of a port for one outside system. It alone knows that system's shapes. It may be delivered as an adapter plugin, `kind: "adapter"` ([std6/plugins.md](plugins.md) §2a) |
| a fake | An implementation of a port for tests, written against the port, never against the outside system's wire |
| the core | The pure decisions: no network, clock or files |
| the shell | The code that reads, calls the core, and writes |
| a contract | What a release promises outside the repository: a CLI, a file format, an HTTP route, a schema, a public item |
| a page | Code a program serves to a browser from its own origin |
| a plugin | An addition to a host, written by anyone, pinned by commit, run with the grants a person or the vetted list gave it ([std6/plugins.md](plugins.md)) |
| `src/`, `dist/` | In a plugin: the source people read, and the deployable code the host vets and runs |
| a part | One program of the system with a repository of its own, released on its own: the factory, the industry, the obeya, a plugin, an annex |
| structure | How a part's code is built and how the parts meet: its modules, seams, contracts, checks and tests. The standard defines structure, and only structure |
| function | What a part does: its features and their behaviour. The standard does not define it |
| order | When a part is released and in what sequence its changes ship. The standard does not define it |
| a version of the standard | Which text of the standard a repository follows: `v2`, `v3.2`, `std4.1`, `std6`, `std6.1`. From std4 a major is named `stdN`. It says nothing of a part's function or order |
| a part's version | A part's release number, such as `v2.2.0`, by Semantic Versioning of its external API ([std6/contracts.md](contracts.md) C3, C4). It tracks function and order, never the standard ([std6/repository.md](repository.md) §7) |
| a line | A major of the standard that lives: one directory (`std6/`) whose text changes through pull requests |
| a stamp | A date tag (`2026-12-06`, `.2` and up the same day) naming one version of a line. It never moves. The line's head tag (`std6`) sits on its latest stamp |

MUST marks a rule a conformant repository meets. SHOULD marks the default,
departed from with a reason written in the repository's
`docs/architecture.md`.

## 3. The rules of v2, kept

**R1. One owner for each piece of knowledge.** MUST. A supplier's paths,
field names and query strings, a file's layout, a set of state words, a
route list: each is written in one module. A change to one piece of
knowledge touches its owner and nothing else.
*Checked:* the outside names (a host name, a path prefix, a label word)
are listed in `.tehas/architecture.toml` and may appear only in their
owner.

*Patterns* ([patterns.md](patterns.md) §1): information hiding, information leakage.

**R2. Outside systems behind ports, in our terms.** MUST. A program names
what it needs (`tickets_of(factory)`, `ask(chat)`), not how a supplier
serves it. The adapter is the only module that knows the supplier. A port
is general enough for two suppliers and no further.
*Checked:* no port method takes a method, a path, a URL or untyped data.

*Patterns* ([patterns.md](patterns.md) §1, §2): ports and adapters, anti-corruption layer, ubiquitous language, somewhat general-purpose interfaces.

**R3. A pure core, effects at the edge.** MUST. Decisions are pure
functions with their own tests. The shell reads, asks the core, then
writes. Where losing work to a crash matters, the shell writes what it
will do before doing it, so a restart picks up.
*Checked:* the core's modules do not depend on the network, clock, file or
process libraries.

*Patterns* ([patterns.md](patterns.md) §2): functional core, imperative shell; write-ahead journal.

**R4. Typed seams, parsed at the edge.** MUST. What crosses a seam is a
type of ours. Outside data is parsed into those types where it enters,
every field the program reads required, unknown fields ignored, and what
fails to parse is refused and shown as unreadable. No untyped value
(`serde_json::Value`, an object of unknown shape, an argv string) travels
past the adapter.
*Checked:* a count of untyped values in the signatures of ports, core
functions and public items outside the adapters, kept until it is zero.

*Patterns* ([patterns.md](patterns.md) §3): parse, don't validate; make illegal states unrepresentable; fail closed.

**R5. Deep modules.** SHOULD. A module's public surface is small against
what it hides. A module that only passes calls on is folded into its
caller or callee. A module grouped by kind of code ("all the helpers") is
regrouped by what it knows.
A module's width is what crosses its interface and what a caller must
know to use it: the operations, the shapes of their data, the callbacks,
what a caller must keep alive or close, and the order the calls must come
in. One generic operation (`dispatch(any)`, a large context object, a
bundle of callbacks) is as wide as the protocol it carries.
*Checked:* public items per module are reported; a rise is a question in
review, not a failure. Review counts the rest of the width (R4's count
holds the untyped part).

*Patterns* ([patterns.md](patterns.md) §1): deep modules; decomposition by knowledge, not by time order; width counts the protocol.

**R6. Failures handled where they can be.** MUST for adapters. An adapter
sets its own time limits, retries what is safe to retry, keeps a
supplier's budget, and answers edge cases as normal results. A failure it
cannot absorb becomes one of a few named outcomes of the port
(`Unreachable`, `SignIn`, `Refused`), reported once, never a raw status
passed up.
*Checked:* a fake of each port that times out, refuses and answers oddly,
and a test that the program carries on with one report.

*Patterns* ([patterns.md](patterns.md) §4): define errors out of existence; pull complexity downward; timeouts, bulkheads, circuit breakers; named failure outcomes.

**R7. Tests at the interface.** MUST. A module is tested through its
public interface and fakes of its ports. Only an adapter's own tests pin a
supplier's call shapes, against recorded samples of its real answers. The
tests come before the moves they protect.
*Checked:* fakes implement the port; only adapter tests name the
supplier's paths.

*Patterns* ([patterns.md](patterns.md) §6): test at the interface, with fakes; contract tests from recorded samples.

**R8. Dependencies point inward.** MUST. The core depends on nothing of
the shell or the adapters. Adapters depend on the port types, never the
other way.
*Checked:* the crate graph, or a check of the import lines.

*Patterns* ([patterns.md](patterns.md) §2): the dependency rule.

**R9. Contracts change by expand, then contract.** MUST. A new term goes
in beside the old one, callers move to it, and the old term goes in the
next major release. Inside a repository a move goes in beside the old
module and the old is removed once nothing calls it.
*Checked:* the repository's contract file lists what is frozen and since
which release.

*Patterns* ([patterns.md](patterns.md) §5): parallel change; branch by abstraction.

**R10. Small, behaviour-keeping steps.** MUST. A move keeps behaviour,
lands as an ordinary pull request, and is green on its own. No big
rewrite.
*Checked:* in review.

*Patterns* ([patterns.md](patterns.md) §5): preparatory refactoring.

## 4. The rules v3 adds

R11 to R16 bind the code a repository ships to a browser or runs as a
plugin. A repository with neither (a Rust service with no pages) is at
`std6` as soon as it meets R1 to R10, R17 to R19 and the std6 repository
conventions.

**Where the checks look.** A page is checked where it is served from,
since a page's files load as they are written. A plugin is checked in
`src/`, since `dist/` is what the builder's tools made from it; `dist/`,
shipped in the release package, is the host's to vet, under
[std6/plugins.md](plugins.md) §3a and §7.

### R11. The host's kit, nothing else

MUST. A page or a plugin view that does more than show static HTML is
built on the tehas kit:

- islands from the kit's `island()`; each kind as `<name>.js`, a pure
  `<name>.model.js` and the only drawing file `<name>.render.js`;
- drawing with the kit's Solid 2, data through `feed.js` or `stream.js`,
  changes through `press.js`, shared state through `state.js`;
- styles on `kit.css` and the `tehas-` custom properties.

Under architecture rule A7 only the industry's release serves pages,
through the Interface's program. Another part's
page that predates its move to v3 is held to R11 while it stays, and takes
no new features.

A plugin view loads the kit from the host, never a copy. A plugin view
may be written as Solid JSX in `src/`; its compiled output imports only
the names the kit exports (`solid-js`, `@solidjs/web`), mapped to the
kit by the host.

Third-party code is allowed only as a **verified vendor library**: a
published release, kept unchanged in `dist/vendor/<lib>/` (a plugin) or
`vendor/<lib>/` (a page), named in the manifest or the repository's
vendor list with its version, upstream source and a sha256 for each file.
A changed file counts as the repository's own code. No other UI or
general-purpose runtime library: not React, not a second Solid, not
Effect, not lodash or RxJS. A page or view that needs something the kit
lacks asks the host for it (a plugin surface request).

An annex's component and a plugin's `component` view are held to R11 as a
page is: islands, drawn only in render files. An `html` or a `data` view has
no code to hold; the element that shows it is the host's, and is held. A view that builds its DOM by hand, with its own
CSS beside `kit.css`, does not meet R11, and the plugin is not listed
`vetted` (§5) until it does.

*Checked* (`.tehas/architecture.toml`, each `max` 0 unless a `why` says
otherwise):

- `kit-solid-import`: an import of `solid-js`, `@solidjs/web` or any
  `solid*.js` outside render files (pages) or outside `src/` view files
  (plugins);
- `kit-copy`: a file named `solid*.js` or a kit file outside the kit's
  own home;
- `kit-own-fetch`: `fetch(` in island and render files (data goes through
  the kit);
- `kit-raw-html`: `innerHTML`, `outerHTML`, `insertAdjacentHTML` or
  `document.write` outside the kit (a ratchet where it is above 0, with a
  `why`);
- `vendor-unlisted`: a file under a vendor folder that the vendor list
  does not name with its hash;
- `kit-dom-outside-render`: `createElement`, `createElementNS`,
  `appendChild`, `insertBefore`, `replaceChildren`, `.append(`,
  `.prepend(`, `.style.` or `setAttribute(` outside render files and the
  kit, in pages and in a plugin's `src/` (a ratchet where it is above 0,
  with a `why`).

*Patterns* ([patterns.md](patterns.md) §9): islands architecture; origin isolation.

### R12. Typed sources

**The languages.** The tehas system is written in four languages, each
for its own work: Rust for programs, built for a native target or for
WebAssembly; TypeScript and JavaScript for the functions of a page and
for backend glue (plugins, a harness's extensions, a page's build and
browser tests); Python for the command lines of tools and for scripts;
Shell for scripts that hold no logic a test needs. A program of ours is
Rust, and so are its command lines; a tool's command line may be
Python. Our own code uses no other language (below).

MUST. Every module a person writes is type-checked by the one pinned
checker for its language, in strict mode, in a CI job named `types`.

| Language | Where | Checker | Escape hatch counted |
| --- | --- | --- | --- |
| JavaScript and TypeScript | pages: `.js`/`.mjs` with JSDoc, no compile step; plugins: `.ts`, `.tsx`, `.js`, `.jsx` in `src/`; other backend glue: `.ts`, `.js` | TypeScript's native `tsc` 7.x (`[platform] typescript = "7.x"`), pinned exactly by the repository, `--strict` (`--checkJs` for `.js`), against the host's generated types (`tehas.d.ts`) and the kit's (`solid.d.ts`, and `kit.d.ts` once the kit ships it); a plugin that types `.tsx` adds `@solidjs/web` at the kit's version as a type-only dev dependency | `@ts-ignore`, `@ts-nocheck`, `any`, `{*}` |
| Rust | programs and their command lines, native; the source of a plugin's WebAssembly module in `src/`, or of an adapter plugin built as one component | `cargo clippy -- -D warnings`, on Rust 1.x (`[platform] rust = "1.x"`) | `#[allow(` |
| Python | the command lines of tools, and scripts (not a tehas plugin language) | `mypy --strict` on Python 3.11 or later | `# type: ignore`, `Any` |
| Shell | scripts that hold no logic a test needs | `shellcheck` | `# shellcheck disable` |

Another language enters the table by a minor version of this standard,
before its first use. The source of a plugin's WebAssembly module may be
in any language its toolchain supports; a language outside the table is
allowed for a third-party plugin and refused for our own.

**Unsafe Rust.** MUST. A Rust workspace denies unsafe code: its root
`Cargo.toml` sets `[workspace.lints.rust] unsafe_code = "deny"` (or
`"forbid"`), and every member crate inherits it with `[lints]
workspace = true`, so no crate falls outside the lint. A single crate
outside a workspace sets the same lint in its own `[lints.rust]`. Where
unsafe code is needed, it is allowed on the smallest item that holds
it, with `#[allow(unsafe_code)]`. Each `unsafe` block and impl
carries a `// SAFETY:` comment that says why it is sound, and each
`unsafe fn` a `# Safety` section in its documentation: the workspace
sets clippy's `undocumented_unsafe_blocks` and `missing_safety_doc` to
warn, so `-D warnings` fails without them. In test code that allowance is enough. Outside test code it is a
departure, recorded with its `why` and approved by a person's review
before it lands. A repository that needs no unsafe code MAY use
`"forbid"`, which no allowance can lift.

*Checked:* `rs-unsafe-lint`: the workspace lint is `deny` or `forbid`
and no member crate leaves out `[lints] workspace = true`, a ratchet
at 0 when the repository writes `std6`;
`rs-escape` counts each `#[allow(unsafe_code)]` like any other allow.

**Strict, and when.** New code is strict from its first commit. A
repository with code already is checked at once, and its strict error
count is a ratchet (`ts-strict`, and its twins for other languages) that
only falls. It writes `std6` when the count is 0.

*Checked:* the `types` job; `ts-strict`; `ts-escape` (and `rs-escape`,
`py-escape`, `sh-escape` where the language is there), max 0 in new code
and a ratchet in old.

*Patterns* ([patterns.md](patterns.md) §3, §5): make illegal states unrepresentable; ratchet.

### R13. Pure models, tested

MUST. R3 holds for JavaScript too.

- An island's `<name>.model.js` is `(data, props, nowMs) -> model`. It
  reads no DOM, Solid, network, clock, randomness or storage.
- A model imports only other models and pure modules: a pure module is a
  `<name>.pure.js` (or `.pure.ts`) file of the repository, held to the
  same rule as a model. So a model is pure through every import, not by
  its own text alone. Shared code a model needs is moved into a pure
  module, never imported from a render file, an island or a shell.
- A plugin's driver keeps its decisions in pure modules and its effects
  at the edge: the calls to the host API (`tehas.fs`, `tehas.git`,
  `tehas.model`, `tehas.wasm`, and `tehas.http` for an adapter plugin),
  made in one shell module that `run(ctx)` drives.
- Each model and each pure driver module has tests. A plugin's tests are
  built into `dist/test/` and run in the host's engine with fake host
  functions (`tehas plugin test`); a page's run with `node --test`.
- Each model and each pure driver module also has property tests: a
  stated property, such as a bound the result keeps or a round trip,
  checked on generated inputs by a property-based testing library the
  repository pins exactly (fast-check for JavaScript and TypeScript).
  Where a model's inputs are few and small (enums, flags, short ranges),
  its test MAY enumerate every input within a bound it states instead,
  which checks every case in the bound. A pull request runs a small
  number of cases from a fixed seed; the release gate of a release
  candidate or a final runs the larger number the repository writes
  beside the test ([std6/repository.md](repository.md) §7). A failure
  prints its seed and its shrunk input.
- Every model and every pure module or pure driver module has its
  property test before the repository writes `std6`. std4 let a module
  older than the move stand without one as a departure; std6 does not.
  A new one has its property test from its first commit.

*Checked:*

- `model-pure`, max 0: `document`, `window`, `globalThis`, `self`,
  `navigator`, `fetch`, `XMLHttpRequest`, `WebSocket`, `Date.now`,
  `new Date()`, `performance.now`, `Math.random`, `crypto`,
  `localStorage`, `sessionStorage`, `indexedDB`, `solid` or a `tehas.`
  call in `*.model.js`, in `*.pure.js` and `*.pure.ts`, and in the files
  `.tehas/architecture.toml` names as a plugin's core;
- `model-imports`, max 0: an `import`, `export ... from`, `import(` or
  `require(` in those files whose target is not a model or a pure
  module of the repository;
- `model-property-test`, max 0: a model or pure module that no test
  file names beside an import of the pinned property-based testing
  library;
- CI runs the tests, and the release gate runs the property tests at
  their larger number; review asks for the property test
  ([std6/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §2, §6): functional core, imperative shell; property-based testing.

### R14. A plugin uses the host's surfaces

MUST, for plugins. Where the host offers a feature, a plugin uses it and
does not make its own:

- the model only through `tehas.model.chat`, never a provider's client,
  address or key;
- files, state and code only through the host API (`fs.*`, `git.*`);
  there is no other I/O inside the engine, except `http.request` (an
  adapter plugin's, or a driver's under `net:`) to its destinations, the
  credential held by the host;
- heavy pure compute in a WebAssembly module of its own (`wasm.load`),
  never a second engine; a hot path two plugins share is asked of the
  host as a host function;
- the view on the kit (R11), its buttons as the kit's presses to the
  host's actions;
- events by their names in the plugin standard (§10 there), as
  `hook:<when>:<event>`; a gate's answer as the object the run returns, in
  the host's gate-answer schema, never a file;
- its manifest, `ctx` and outputs checked against the host's `api/`
  schemas in its own tests, and the host's `dist/` checks (`tehas plugin
  check`) run in its own CI before a commit is pinned.

*Checked:* `plugin-provider`, max 0: a model provider's host name or key
variable in `src/`; a `plugin` CI job that builds `dist/` fresh, fails on
a tracked `dist/` and runs the host's checks on it.

`dist/` is never committed: the release workflow builds it from the
tagged commit and ships it as the release package, and the audit
rebuilds that package from source ([std6/plugins.md](plugins.md) §3a). The
host itself never builds.

*Patterns* ([patterns.md](patterns.md) §7, §8): microkernel; capabilities and least authority.

### R15. The prototype is the oracle

SHOULD, for interface work: a repository that serves pages (under
architecture rule A7, the industry) and a plugin with a view. A
repository MAY develop its interface without the oracle; where it keeps
one, the rest of this rule holds. The interface is designed in a prototype first, and the prototype stays
binding:

- **One prototype.** `prototype/index.html`: one file with sample data,
  drawn with the kit, served without a build, that shows every view as
  people see it.
- **Its behaviour as named scenarios.** `prototype/oracle/scenarios.js`
  holds each behaviour as a scenario that acts as a person would (presses,
  types, waits) and checks what the page shows, through a driver only,
  never the page's internals.
- **The same scenarios on both.** The oracle runs every scenario on the
  prototype and on the built pages (a fixture of the program, with sample
  data, on a free port). A scenario designed in the prototype only is
  marked so, with the reason.
- **Enforced or disabled.** A repository that keeps the oracle declares
  one setting for each prototype it keeps: the file
  `prototype/oracle/enforcement` (for an embedded UI plugin,
  `plugin/<name>/prototype/oracle/enforcement`), one line holding one
  word, `enforced` or `disabled`; an absent file means `disabled`. With
  `enforced`, the oracle job fails on a difference, or on a scenario not
  run on both without its reason. With `disabled`, the oracle and the
  sync check may still run in CI and report their numbers (differing
  scenarios, scenarios not run on both, designed only count), and they
  never fail a gate. The repository's own unit tests are not part of the
  setting: they gate in both values. The setting lives in the repository
  only, beside the oracle: never in a release package or a manifest,
  as the prototype is never in a package ([std6/plugins.md](plugins.md) §3a). A repository MAY turn `enforced` on in a later
  release, and says so in that release's notes. The kit does not read
  the file; the repository's CI step that runs the oracle reads it.
- **The prototype belongs to the view, not to the program.** A plugin
  with a view keeps its prototype at the plugin root, `prototype/`. An
  annex that carries an embedded UI plugin keeps it in that plugin's own
  root, `plugin/<name>/prototype/`, never `plugin/prototype/` and never
  at the annex root, because not every annex has a UI
  ([std6/plugins.md](plugins.md) §9, §11). For a plugin view the built
  side is the built view under a stub host on the view port; for an
  embedded UI plugin the stub host relays the view's calls to the
  annex's own fixture.
- **Where they disagree, the build is wrong,** unless a decision changes
  the prototype first; then both change in the same pull request. When a
  pull request merges, the prototype and the build agree. A `disabled`
  repository records the disagreement in the oracle's report instead of
  failing on it.
- **A change to the prototype adds or updates the scenario that shows
  it.**

The work goes in three steps. 1: bring the prototype up to the build, if
it is behind. 2: design in the prototype, fast, shown to the person who
decides, round after round, without the deep checks between rounds.
3: build the settled design into the code with every check, its
scenarios in the oracle, before the pull request opens.

*Checked:* where a repository keeps the oracle, an `oracle` CI job that runs the scenarios on the prototype and
on the built pages; the job reads the enforcement setting above, and
fails on a difference or a scenario that is not run on both without its
reason only when it is `enforced`; with `disabled` the job runs and
reports its numbers and never fails a gate; in review ([std6/repository.md](repository.md)
§5). A pull request that changes a page's files and nothing under
`prototype/` answers the R15 review question.

*Patterns* ([patterns.md](patterns.md) §9): test oracle; specification by
example.

### R16. Front ends: existing code, native features, Modern Web Guidance

MUST: a repository that serves pages, an annex with a component, and a
plugin with a view of any method but `frame`. [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance) 1.x is the
source for the web platform under the kit: guides for HTML, CSS, forms,
accessibility, performance and security, with browser support for each
feature, kept by the Chrome, Edge, Firefox and MDN teams. Front-end work
goes in this order, and is reviewed against it:

- **Existing code first.** Before writing a module or a function, whoever
  writes it searches the repository and the kit for code that already
  does the task, and uses or extends that. A second copy of the same
  behaviour is the defect R1 counts.
- **Read before writing.** Whoever writes a page or a view, a person or
  an agent, reads the guides for the features the change touches, at a
  1.x release, before writing, and again in review.
- **Native features, always.** Where the browser has a native feature
  for the task (an element, an attribute, a CSS property, a web API),
  the page uses it, never an older pattern, a hand-written replacement
  or a library. New script is written only for what neither the
  existing code nor the platform does.
- **Named in `AGENTS.md`.** The repository's `AGENTS.md` names Modern
  Web Guidance 1.x in its architecture section and tells agents to
  review it for any front-end change.
- **The kit still decides.** Where a guide and R11 to R15 differ, the
  rule holds: a guide that brings in a library or a pattern the kit does
  not export is not taken.

*Checked:* `AGENTS.md` names Modern Web Guidance 1.x; in review
([std6/repository.md](repository.md) §5): a pull request that changes a
page's or a view's files answers the R16 review question.

*Patterns* ([patterns.md](patterns.md) §1, §9): information leakage;
Baseline.

## 5. Where std6 is enforced

| Place | What it holds |
| --- | --- |
| The repository's architecture test | R1 to R14's mechanical checks (R15 is checked by its CI job and review, R16 in review), from `.tehas/architecture.toml` merged with the vendored check libraries by id ([std6/repository.md](repository.md) §1.3), by the canonical `scripts/architecture.py` |
| The repository's CI | the `architecture`, `types` and, for plugins, `plugin` jobs; for pages and plugin views that keep the oracle, `oracle` (R15) |
| The host, at vetting | the plugin standard's `dist/` rules (§7 there): it refuses unsafe code, never code for its style |
| The vetted list | a plugin of ours is listed `vetted` only at `v3` or later with its architecture test green at the vetted commit |
| The starter | `tehas plugin new`, which scaffolds and checks `src/` and `dist/`, from a template repository at `std6`: `.tehas/tehas.toml` with the pin, `.tehas/architecture.toml`, the script at its stamp's hash, one view island on the kit, a pure model with a test, a `prototype/` with its oracle and one scenario (R15, recommended), the `types` and `plugin` jobs, `src/`, and the release workflow that builds, packs and attests the release package (plugin standard §3a) |
| Review | the review questions of [std6/repository.md](repository.md) §5, R11 to R19 and the proofs question included; R17 to R19 are checked in review only |
| The release gate | the Rust proofs and the property tests at their larger number, before a release candidate or a final ([std6/repository.md](repository.md) §7) |

## 6. Isolation is the frame, not the component

A plugin's view is isolated by the browser: it is served from an origin of
its own, framed by the host's page, under a policy the host writes. R11's
islands are custom elements for structure, not isolation: a shadow root is
no security boundary. Plugin code never runs in the host's own page. A
plugin that wants to change how the host's page looks asks for a surface;
it does not ship a component into that page.

An annex's component does run in the host's page, with the person's session.
Nothing in the browser holds it in: the approval of the annex, by its
package's digest, is the boundary ([std6/views.md](views.md) §2). An `html`
view runs no code at all: the cleaning and the page's policy hold it (§4
there).

## 7. Changes from v2

| v2 | v3 |
| --- | --- |
| No rule for front ends | R11: the host's kit and verified vendor libraries |
| No type rule | R12: one pinned strict checker per language, with a ratchet |
| R3 for Rust only, in practice | R13: R3 for JavaScript models and plugin drivers |
| No plugin rule | R14 and the plugin standard (`"plugin": 2`) |
| No method for interfaces | R15: the prototype is the oracle, its scenarios run on the prototype and the build |
| No source for the web platform | R16: existing code first, native features always, front-end work reviewed against Modern Web Guidance 1.x |
| `.tehas/coding-standard`: `v1` or `v2`, one line | `.tehas/tehas.toml`, `[standard] version`: adds the line `"v3"`, followed at each run or frozen with `stamp`; one owner per table ([std6/repository.md](repository.md) §1.1) |
| `tehas.toml` and `architecture.toml` at the root, every check defined in the repository | the metadata under `.tehas/`, the check libraries ([std6/checks/rust.toml](checks/rust.toml)) and the pin ([std6/repository.md](repository.md) §1.3); taking a version by `tools/dot_tehas.py` (§1.4) |

## 8. Changes from v3, made in std4

std6 keeps them, but for what §9 changes.

| v3 | std4 |
| --- | --- |
| R13: each model and pure driver module has tests | R13: and property tests, pinned, with a small number of cases on each pull request and a larger number in the release gate; an older module without one is a departure (std6 ends that, §9) |
| The Rust proofs before a final; a release candidate MAY skip them | The proofs, and the property tests at their larger number, before a release candidate and a final; an alpha or a beta MAY skip them ([std6/repository.md](repository.md) §7) |
| The proofs rule names Rust code | It names Rust built into a WebAssembly module too |
| No rule for where a weighty decision lives | A permission, a record's state transition, money-like arithmetic or a limit SHOULD be decided in Rust with proofs, in the serving program or a plugin's WebAssembly module; review asks on every pull request ([std6/repository.md](repository.md) §5, §7) |
| The proofs run in one job | The release gate MAY split them across runners; the tag waits for every one |

## 9. Changes from std4

| std4 | std5 |
| --- | --- |
| R13: a model reads no DOM, Solid, network, clock or storage, checked in its own text | R13: and no randomness; a model imports only models and pure modules (`*.pure.js`), held to the same rule, so it is pure through every import (`model-imports`); `model-pure` names more of the browser's globals |
| R13: a module older than the move without a property test is a departure | R13: every model and pure module has its property test before the repository writes `std5` (`model-property-test`) |
| R11: a plugin view on the kit, checked by its imports | R11: and drawn only in render files (`kit-dom-outside-render`); a view drawn by hand is not vetted |
| A7: a part's screens reach people as views it declares | A7: a declared view is data against the industry's view schema, drawn from the renderer's catalog, one island per component, with an oracle scenario per component; what the catalog cannot express is a plugin view or a new component, never code shipped into the shell |
| R12: no rule for unsafe Rust; an `#[allow(` is counted, and a crate may forbid `unsafe_code` on its own | R12: every Rust workspace denies `unsafe_code` and every member inherits it (`rs-unsafe-lint`); an allowance sits on the smallest item with a `// SAFETY:` comment, and outside test code it is a departure a person approves |

## 10. Changes from std5

| std5 | std6 |
| --- | --- |
| A7: a part never ships code into the shell, and its screens are drawn from one catalog | A7: an annex brings components that run in the page; a plugin brings HTML, data, a framed component or an app's address; the catalog holds for `data` views alone |
| R11: a plugin view is held as a page is | R11: so are an annex's component and a `component` view; an `html` or a `data` view has no code to hold |
| R16: SHOULD, strongly | R16: MUST, for each view but a `frame` too |
| Plugin standard, the manifest: `"plugin": 2` | `"plugin": 3`: each view names its `method`, and what it `reads` and `acts` on. A host MAY go on reading 2 |
| Plugin standard §2, guarantee 7: a view loads nothing from another site itself | But for a `frame` view, which shows an app from the one address an admin approved |
| Plugin standard §5: an admin may grant a device to any plugin | Only to a plugin on the vetted list, and so for the new `stream:<source>` |
| Plugin standard §9: a page view is one frame the size of the page | For a `component` or a `frame` view; an `html` or a `data` view scrolls with the page |
| Plugin standard §14: HTML in a run's output is escaped | But for the page of an `html` view, which is cleaned against the HTML list and shown |
| Plugin standard §14: a view's module only computes, in a worker | It may draw, inside the view's frame |
| Plugin standard §14: a device is delegated to the frame | The host's element uses it, and passes on what it records |
| No text on names, links, a full page, who pressed or how old a view is | [std6/views.md](views.md) §1, §9, §11 and §13 |
| R5: width is the count of public items | R5: width also counts what crosses the interface: data shapes, callbacks, what a caller must keep alive or close, and call order |
| No rule for who decides a fact that changes while a program runs | R17: one authority for each changing fact (§11) |
| No rule for what an operation promises | R18: an operation states its contract (§11) |
| No rule for fallbacks | R19: fail fast on a broken invariant (§11) |

How a follower of std5 moves is in [std6/views.md](views.md) §15. For
R17 to R19 a follower lists, in `docs/architecture.md`, the authority of
each changing fact that crosses a seam and every fallback it keeps
(§11), and takes the rest pull request by pull request under R10.

## 11. The rules std6 adds

R1 to R10 say who owns each piece of knowledge: a decision written in
code that could change. R17 to R19 say who owns what a program holds while
it runs: a fact that changes, an operation's promise, and what happens
when the code's own invariants break. They apply to every repository in
scope, with or without pages. They are checked in review
([std6/repository.md](repository.md) §5) and graded like the other rules
([std6/repository.md](repository.md) §6).

### R17. One authority for each changing fact

MUST. Each fact that changes while a program runs (a ticket's state,
whether a worker is ready, who holds a lease) has one authority: the
module that decides each change to it and keeps its invariants. The
authority also owns the fact's lifetime: what creates it and what
retires it. A module that only uses a shared resource for a while uses
it; it does not retire it, and replacing it does not rebuild state that
does not depend on it.

Other modules may keep a view derived from the authority, refreshed from
it, and never decide a change of the same fact themselves. A result or an
event says the state the authority reached: an operation the authority
refuses was not reported as done before, and no caller keeps state to
undo such a report. Two flags that say the same thing and can disagree
are one fact with two owners. A cache names what it is derived from,
when it is refreshed and when it goes.

*Checked:* in review. The knowledge map in `docs/architecture.md` names
the authority of each changing fact that crosses a seam
([std6/repository.md](repository.md) §2.1).

*Patterns* ([patterns.md](patterns.md) §2): single writer; one authority for each changing fact.

### R18. An operation states its contract

MUST for a port's operations and an external API's commands and routes;
SHOULD for every other public operation. Each operation says, where its
caller reads it (its doc comment, the contract document):

- **before:** what must hold when it is called. A condition the operation
  can bring about or check itself is not the caller's.
- **success:** what holds when it returns, and which kind of success it
  is: checked, queued, applied, or stored to survive a crash.
- **failure:** each failure, and what it leaves behind: the state, and the
  effects seen outside. An operation is atomic only where the code makes
  it so.
- **time:** for work that goes on after the call, when results arrive,
  whether a callback can come back into the caller, and what cancelling
  or closing does to work in flight.

A caller hands over its intent and the inputs; the owner carries out the
whole operation. A caller does not set fields, register callbacks and
call a finish in an order it has to know. A value that is all a module
needs is passed as a value, not fetched through a callback.

*Checked:* in review; for a port, the fakes of R6 fail at each named
failure and a test checks what each leaves behind.

*Patterns* ([patterns.md](patterns.md) §2): design by contract; tell, don't ask.

### R19. Fail fast on a broken invariant

MUST. A condition the code's own invariants rule out is not handled as a
case: no fallback, no invented default, no older code path kept for it.
Where it is found, the program stops the work it affects and reports it
once, with what is needed to find the cause. One catch at the edge of a
unit of work (a request, a cycle, a job) MAY hold it there, so the rest
of the program goes on.

An expected failure is a different thing: input that does not parse, a
supplier that does not answer, a case the contract supports. Those are
handled, under R4 and R6. That a fallback is old or seldom taken does not
show that it can go; its callers, the contract and the tests do. Code
kept "just in case" is removed.

A fallback kept for a known defect that the change cannot fix names the
defect and the issue that removes it.

*Checked:* in review. Each fallback kept is listed in
`docs/architecture.md` (arc42 section 11) with its defect and issue; an
unlisted one is a break of the rule when graded.

*Patterns* ([patterns.md](patterns.md) §4): fail fast.
