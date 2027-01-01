# Repository conventions std6

Part of tehas-standard std6. What every repository that follows std6 keeps, so
an agent or a person picking up any repository finds the same things in
the same places.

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
- [MADR 4.0](https://adr.github.io/madr), for decision records.
- [SLSA v1.1](https://slsa.dev/spec/v1.1/), Build track, for release workflows a host trusts (§8).
- Informative: [arc42](https://arc42.org/overview) and the [C4 model](https://c4model.com/), for `docs/architecture.md`; [Diátaxis](https://diataxis.fr/), for `docs/`.

## 1. The pointer: `.tehas/tehas.toml`

tehas's own metadata lives in `.tehas/` at the repository root; the root
keeps only what the language and its ecosystem expect. The pointer is
`.tehas/tehas.toml`, and it says how the repository is kept, for the tehas
system. The script reads each of these files in `.tehas/` when it is
there, and else at the root (`tehas.toml`, `architecture.toml`), so a
repository moves its files in one pull request of its own; it never keeps
both copies of one file, and the script refuses that, also when
`--config` names either path. With `--base`, the pull request that
moves the files is compared with the base's root files. A later version
drops the root fallback. Its `[standard]`
table names the standard by its full URL and the version the repository
follows:

```toml
# How this repository is kept. Each table has one owner.
[standard]
url = "https://github.com/tehas-app/tehas-standard"
version = "std6"      # the line: each run resolves its latest stamp
# stamp = "2026-12-05"   # optional: freezes the repository at that stamp
```

| `version` | Means |
| --- | --- |
| no file, or `"v1"` | the code as it is, with no formal definition. The architecture test is skipped and passes, saying so |
| `"v2"` or `"std2"` | tehas-standard v2: coding standard v2, the architecture standard and the external contracts |
| `"v3"` or `"std3"`, with or without `stamp` | the v3 line, as [../v3/repository.md](../v3/repository.md) §1 defines it; `std3` is the same line spelled as the majors from std4 are |
| `"std4"`, with or without `stamp` | the std4 line, as [../std4/repository.md](../std4/repository.md) §1 defines it |
| `"std6"` | the std6 line, followed: `std6/coding.md` at the line's latest stamp, and the files it names: the architecture, contract and plugin standards std6 and these conventions. Each run of the architecture test resolves the latest stamp and reads its check libraries (§1.3) |
| `"std6"`, with `stamp = "<date tag>"` | the std6 line, frozen at that stamp: `std6/coding.md` in the stamp's tree and the files it names. The libraries are vendored and pinned, and the run reads nothing from the network |
| `"v4"` and later | refused: from std4 a major is named `stdN` (`"std4"`, `"std5"`), so a standard's version is never read as a product's release |
| anything else | refused by name: a repository can't claim a standard nothing checks |

`url` names the standard; a script checks only its own, and another
standard brings its own script. `.tehas/` holds tehas's metadata and the
project's own items tehas reads (what a factory reads, such as
`needs.toml` and `definition/`). The value
of `version` names the line, and `stamp` MAY freeze it at one stamp: a
run always prints the stamp it checked against. A file that exists MUST have a `[standard]` table: an empty
file, a near miss (`[Standard]`, `[standards]`, a top-level `version`) or a
file with other tables only is refused, so a typo can't switch the checks
off; so is a symlink. A repository that names no standard has no file.

### 1.1 One owner for each table

The file grows one table per subject, never one key per whim. Each table
has one owner, the program that reads it:

- the owner is strict about its own table: an unknown key there is refused,
  so a newer file is never half read;
- every other reader leaves the table alone;
- a table and its keys enter by a minor of this standard, which names the
  owner. `[standard]` is the architecture script's.

`[platform]` names what the repository needs from its platform. From v2 it
holds the toolchains it builds with, at the majors this version allows, and
the architecture script owns it:

```toml
[platform]
rust = "1.x"
typescript = "7.x"
```

A repository lists only the toolchains it uses and pins the exact version
where it always has (`rust-toolchain.toml`, its versions file, CI); the
script checks that each pin is within the major. The infrastructure the
program needs to run (operating system, init system, container runtimes,
CPU architectures, resources) joins the table by a later minor, with the
infrastructure tooling as its reader.

Tables that may come, each once its owner exists: `[plugin]` (that the repository is a plugin, and its
manifest number), `[kit]` (the kit version a repository pins), `[release]`
(the surface step's settings, contracts C3). What a factory needs to build
and preview a product stays in `.tehas/needs.toml`, the factory's own file.

### 1.2 The old pointer

Before v2 the pointer was the one line of `.tehas/coding-standard`. It is read
only when it says `v1`. A repository that writes `"v2"` or later deletes it in
the same commit that writes the pointer, and never keeps both.

### 1.3 The check libraries and the pin

Each architecture check is split in two: tehas-standard defines it - `id`,
`rule`, `what`, and what is counted (`pattern` or `standard`, `mode`,
`comment`, `start`, `end`) - in one library per language profile,
[std6/checks/rust.toml](checks/rust.toml), vendored byte for byte as
`.tehas/checks/<profile>.toml`; the repository keeps the scope and counts
(`files`, `allowed`, `only`, `never`, `max`, `why`) in a check of the same
`id` in `.tehas/architecture.toml`. The script merges the two by `id`, and
refuses a repository check that sets a key the library defines: the
repository may narrow or widen a check's scope, never its pattern. A
library check that no repository check names counts nothing.

A follower (`version = "std6"`, no `stamp`) vendors no library: each run
reads the libraries from the line's latest stamp, one shallow fetch of
the public standard into a cache in the user's cache directory. With no
network it uses the cached resolution and says so; with no cache it
stops. A frozen repository vendors its libraries as below, and its run
fetches nothing.

A library check MAY carry `binding = "YYYY-MM-DD"`, the day it starts to
fail. Until that day (UTC) a count above or below the repository's
`max` is shown as a warning and does not fail the run. A minor that
changes a pattern that moves counts SHOULD give the changed check a
binding day, so followers see the move before it fails them; the
changelog entry names it. Checked by the script; a repository's own
check MUST NOT set `binding`.

A library holds only external knowledge - a supplier's paths, its programs'
argument lists, its statuses, a language's shapes - never a repository's
own modules, paths, helpers or words. A repository MAY keep checks of its
own, with ids the libraries do not use.

std6's library is [checks/rust.toml](checks/rust.toml): the five of v2.1,
`github-rest`, `gh-argv`, `raw-statuses`, `docker-argv` and `systemd-calls`.
Four have the same definitions as in v2.1 and v3, so a part that takes std6
keeps their counts. `github-rest` counts `--json` only as an argument of
`gh`, with the fields after it: the same flag of another program does not
count, and a flag and its fields on two lines count once, so a part lowers
its `max` by those. Its checks also count in the shell scripts a repository
names in `files`.

The pointer pins what the repository vendors. A follower lists its
profiles and pins only its scripts; a frozen repository pins its
libraries too:

```toml
[checks]
profiles = ["rust"]

[sha256]
".tehas/checks/rust.toml" = "<sha256 of the file at the tag>"
"scripts/architecture.py" = "<sha256 of tools/architecture.py at the tag>"
```

A follower's names the stamp in place of the library:

```toml
[checks]
profiles = ["rust"]
synced = "2026-12-05"

[sha256]
"scripts/architecture.py" = "<sha256 of tools/architecture.py at the stamp>"
```

- `[checks] profiles` names the libraries the repository uses, and only
  those: the script refuses a profile that no check uses.
- `[checks] synced` is a follower's: the stamp that its pinned files were
  synced from, written by `dot_tehas.py sync`. A hash stands in the same
  repository as its file, so a change to both would pass on the hash
  alone. Each run therefore compares the pinned files with those of that
  stamp, and names each one that differs, that the standard doesn't give,
  or that could not be compared; in std6 that is a warning. A run that
  compares none says so in the same place. A file that a repository
  changes on purpose isn't vendored: it leaves `[sha256]`, and each run
  notes that it was not compared. A frozen repository's
  `[standard] stamp` says where its files are from; its runs fetch nothing
  and compare nothing, and say so.
- That comparison has its limits. `scripts/architecture.py` makes it, so a
  changed one judges itself: review reads a change to it. Any stamp of the
  line may be named, an old one too; how far the scripts are behind is a
  note of its own. Without a network the stamp as it was last read is
  used.
- `[sha256]` maps each vendored file to its sha256: every library named
  (the script refuses one with no hash), and every script the repository
  copies from the standard's `tools/` and runs, in CI or in its own
  verify script. A repository vendors only what it runs; its own scripts
  are not listed. That each script it runs is listed is checked in
  review.
- The script refuses a run when a pinned file is not tracked, is a
  symlink, is changed in the work tree, or differs from its hash. It
  hashes the file as git holds it, so line-ending conversion on checkout
  does not change the hash. For a frozen repository it fetches nothing:
  CI stays offline. A follower's run fetches the line's latest stamp.
- Both tables are v2.1's and later: a pointer naming an earlier version
  that holds one is refused; a pointer at `v2.1` or later that vendors
  nothing may leave both out. Every repository of the tehas system pins
  the same version at a time, so the same code is counted the same way
  everywhere.

### 1.4 Taking a version

Taking a version is one pull request, made by the standard's
`tools/dot_tehas.py`: `migrate --version <version>` for the move to
`.tehas/`, then `sync` when the repository changes how it follows. A
bare `--version std6` makes a follower: the pointer says `version = "std6"`
with no `stamp`, the vendored libraries are taken out, and the scripts
are taken from the line's latest stamp, found through the head tag `std6`.
`--version std6 --stamp <date tag>` freezes at that stamp: it writes
`stamp` and vendors the libraries of that stamp's tree. A follower takes
new library versions at each run without a pull request; it takes a
newer script by `sync --version std6`, and `dot_tehas.py check` says when
its scripts are not the latest stamp's. Both fetch tehas-standard at the stamp (one shallow
`git fetch` of the public standard into a temporary repository, no
token), copy the pinned files byte for byte, rewrite the version, the stamp and
the hashes in the pointer, and run the architecture script. The move takes
the two files with `git mv`, takes the library's definitions out of the
checks that match them exactly, writes the pin, vendors the files and
rewrites the known mentions of the old paths. The output is
deterministic, so the pull request can be made again on a newer tip
instead of resolving conflicts by hand.

**The upgrade rule.** A version that changes a library's pattern says in
its changelog entry which checks' counts move. The repository that takes
it re-measures, and sets each moved `max` to the measured count with a
`why` naming the version; that the `why` names it is checked in review.
With `--base`, the base's checks are read with the base's own libraries,
held to the base's own pin, so a changed pattern is a changed scope and
needs a new `why`. A library the base names that is missing, differs
from the base's pin or cannot be read stops the run: the head's
libraries are never read in its place. A base that follows the line is
read with the same latest libraries as the head: for a follower the
moved count shows at the stamp's binding day, and its pull request
writes the new `max` and `why`.

A follower takes each minor as it is stamped. A frozen repository takes
one by writing a later stamp, in a pull request of its own (`sync`
writes it, with the hashes). The value only goes up: a pull request that
writes a lower version, or an earlier stamp, than its base has fails
the `architecture` job; following the line is never lower than one of
its stamps. A minor is a small step, so that pull request is small; a major is a
larger one, planned from the diff of the two version directories (see
[../VERSIONS.md](../VERSIONS.md)).

## 2. The files each repository keeps

| File | What |
| --- | --- |
| `.tehas/tehas.toml` | the pointer: the standard, the toolchains, the pin (§1) |
| `.tehas/architecture.toml` | the repository's checks: scope and counts (§1.3) |
| `.tehas/checks/<profile>.toml` | a check library, vendored byte for byte from the tag (§1.3) |
| `.tehas/features.toml` | the feature record: every feature with its state, and the removed ones ([std6/contracts.md](contracts.md) C11) |
| `.tehas/jigs/` | optional: `jigs.toml`, the repository's own jigs, the specs, the lock `lock.toml`, and for a frozen repository the standard's jigs it names, vendored and pinned (§10) |
| `AGENTS.md` | first, the standard and its exact version ("This repository follows tehas-standard std6 (`.tehas/tehas.toml`)" and a link to `std6/` at the line's head, `tehas-standard/tree/std6/std6`, or at the frozen stamp, `tehas-standard/tree/<date tag>/std6`), so an agent reads it before anything else; then an architecture section: the rules in short and every departure the repository takes. The architecture script checks that the version named matches `[standard] version`. Style stays the repository's own |
| `docs/architecture.md` | the repository's architecture description (§2.1): the knowledge map (each piece of knowledge, its owner, where else it is known, with counts); the ports with their adapters and fakes; the departures with their reasons; the table of grades, appended, never rewritten |
| `docs/adr/` | decision records, one per decision, `NNNN-<slug>.md`, in the MADR 4.0 template, each with its status (§2.3) |
| `docs/architecture-review.md` | the review questions (§5), copied from this standard's tag |
| `docs/architecture-rubric.md` | the grading rubric (§6), copied from this standard's tag |
| `scripts/architecture.py` | the canonical script, byte for byte as this standard's tag ships it ([std6/architecture-script.md](architecture-script.md)) |
| `docs/contract.md` | for a repository with an external API: what is public, internal and building, the exit statuses, "Changed in <major>" ([std6/contracts.md](contracts.md) C1) |
| `api/` | the schemas, samples, `openapi.yaml`, `asyncapi.yaml` and surface list of its external API ([std6/contracts.md](contracts.md) C2, C3) |
| `prototype/` | recommended for a repository with pages, or a plugin with a view: `index.html` and `oracle/` (its scenarios, and `enforcement`, coding standard R15); in an annex with an embedded UI plugin it lives at `plugin/<name>/prototype/`, inside that plugin's own root, never at `plugin/prototype/` or the annex root |
| `docs/plans/`, `docs/specs/` | plans and specs, dated (`YYYY-MM-DD-<slug>.md`), each with a status line (§2.3) |

### 2.1 The architecture description

`docs/architecture.md` follows the arc42 template's sections, in arc42's
order and numbering, with the knowledge map, ports and grades in their
places:

| arc42 section | What it holds here |
| --- | --- |
| 1 Introduction and goals | what the part is for, its stakeholders and the quality goals |
| 3 Context and scope | the part's external APIs and the parts on their other side ([std6/contracts.md](contracts.md) §2) |
| 5 Building block view | the knowledge map, with the authority of each changing fact that crosses a seam (coding standard R17), the ports with their adapters and fakes |
| 8 Crosscutting concepts | the departures, with their reasons |
| 9 Architecture decisions | a list of `docs/adr/`, linked |
| 10 Quality requirements | the table of grades |
| 11 Risks and technical debt | the architecture test's counts above zero, with their `why`; each fallback kept for a known defect, with the defect and its issue (coding standard R19) |

Sections 1, 3, 5, 8, 9 and 10 are REQUIRED; the others are OPTIONAL and
are left out, not left empty. Diagrams SHOULD follow the C4 model's levels
(context, container, component) and say which level they draw.

### 2.2 Documentation

A repository's `docs/` is sorted by what a reader needs, after Diátaxis:
**reference** (the contract, the API pages, the specs), **how-to** guides
(a task, in steps), **explanation** (why it is so: the architecture
description, the ADRs) and, where the part has new users, **tutorials**. A
page is one of the four and says which in its first lines. The standard's
own files are reference.

The first lines name the kind as one line, `Kind: reference`,
`Kind: how-to`, `Kind: explanation` or `Kind: tutorial`. A page under
`docs/adr/` or `docs/plans/` and a dated page under `docs/specs/` names
it too: a decision record is explanation, a plan or a spec is
reference.

*Checked:* in review (§5).

### 2.3 Dated records

A decision record, a plan and a dated spec are dated records. Others,
in this repository and outside it, cite one by its path and a commit,
so its path and its status line are what they read.

- A dated record MUST NOT be renamed, moved or deleted once it is on
  the default branch. A record that is replaced stays at its path, its
  status names the record that replaces it, and the new record links
  back to it.
- A plan or a spec MUST carry one status line in its first lines,
  `Status: <word>`, with one of these words:

  | Word | Meaning |
  | --- | --- |
  | `draft` | written, not agreed |
  | `accepted` | agreed, not built |
  | `building` | being built; some of it merged |
  | `built` | merged and released, at the release the line names |
  | `superseded by <path>` | replaced by the record at that path |
  | `withdrawn` | dropped, not built |

  A line MAY add a date and a short note after the word:
  `Status: built in v2.2.0 (2026-12-07)`.
- A decision record keeps MADR 4.0's status, one of `proposed`,
  `rejected`, `accepted`, `deprecated` or `superseded by <path>`.
- The status line changes in the pull request that changes what it
  says: the one that starts building a spec, the one that releases it,
  the one that replaces it.

*Checked:* in review (§5). The rename rule is mechanical where git
shows it: a pull request that renames or deletes a file under
`docs/adr/`, `docs/plans/` or `docs/specs/` is a "no" to the question.

### 2.4 Package names

A part of the tehas system is named the same way in every repository:
by its name, with no article, and with its repository in brackets at
its first mention in a file. A core package is its name alone: Factory
(tehas-factory), Industry (tehas-industry), Interface (tehas-interface),
Infra (tehas-infra). An annex is its name and the word Annex, as Obeya
Annex (tehas-annex-obeya). A plugin is its name and the word Plugin, as
GitHub Plugin (tehas-plugin-github). Never "the Factory" or "the
Industry".

The README's first line is the heading `# <Name> (<repository>)`, as
`# Interface (tehas-interface)`. A repository's GitHub description
starts with the name, as "Shipping Annex: ...".

Lower case "the factory" (one running install) and "the industry" (one
running tehas-industry) name a running thing, not a package, and stay.
Dated records (§2.3) and changelogs keep the names they were written
with.

*Checked:* in review (§5).

## 3. CI jobs

Named the same in every repository, run on every pull request, with no
network:

| Job | Runs |
| --- | --- |
| `architecture` | `scripts/architecture.py` with `--base` on a pull request |
| `types` | the pinned checker for each language present (coding standard R12) |
| `plugin` | for a plugin: builds `dist/` fresh, fails on a tracked `dist/`, runs the host's `dist/` checks and the tests in the engine, and packs the release package and checks its index ([std6/plugins.md](plugins.md) §3a) |
| `oracle` | for a repository with pages, or a plugin with a view, that keeps the oracle (recommended): the scenarios of `prototype/oracle/` (or `plugin/<name>/prototype/oracle/` for an embedded UI plugin) on the prototype and on the built pages or the built view; the job reads `prototype/oracle/enforcement` (or `plugin/<name>/prototype/oracle/enforcement`), and fails on a difference only when it says `enforced` (coding standard R15) |
| the surface check | for a repository with an external API: the surface list is what the generator writes, nothing listed is gone, nothing retired is back |
| `jigs` | for a repository with `.tehas/jigs/`: the pinned program's `check` (§10) |

## 4. The architecture test

- One check per piece of knowledge with a name a grep can find, its files
  allowed, its `max`, and a `why` when the `max` is above zero.
- Each check is a **ratchet**: it holds today's count and may only fall. A
  count below its `max` fails too, so the pull request that lowers a count
  lowers its `max`.
- With `--base`, a `max` raised over the base's, a check removed, or a
  check whose scope changed needs a new `why`. A departure is always a
  written reason in the diff.
- A repository is conformant when every count is zero or at a floor its
  `docs/architecture.md` explains.

## 5. Review

Every pull request is reviewed against these questions by whoever reviews
it today. A "no" is fixed or answered in the pull request with a reason; a
reason that holds becomes a departure in `docs/architecture.md`. The test
answers what is mechanical; a review never re-checks it by hand.

| Rule | The question |
| --- | --- |
| R1 | Does a piece of knowledge this change touches now live in more than one module? |
| R2 | Does code outside an adapter now name a supplier's path, field, header or command? |
| R3 | Does a decision now read the clock, the network, a file or the environment? |
| R4 | Does untyped data now cross a seam? |
| R5 | Did a module's width grow more than what it hides: its operations, data shapes, callbacks, what a caller must keep alive or close, the order of calls? Is there a new pass-through, or a generic operation or context object that carries a wider protocol? Does the description give the change in production lines apart from tests, documentation and generated files, and does growth there pay for the complexity it removes? |
| R6 | Does a supplier's failure now reach a caller as a raw status? |
| R7 | Does a new test pin a supplier's call shape outside the adapter's own tests? Does a move come with its tests first? Does a test's expectation change only to match changed behaviour, or a new test only mirror the new arrangement? Does testing a local invariant need the whole program set up, a sign that a responsibility sits in the wrong place? |
| R8 | Does the core now depend on the shell or an adapter? |
| R9 | Does a contract term change or go without its parallel step and the release that allows it? |
| R10 | Does the change keep behaviour where it says it does, and is it small enough to review alone? Did a move leave the state, checks, retries or lifetime it needs behind, so either side still tells the other how to do its half, or does a caller pass an old object through the new interface to reach inside it? Does glue kept for a move lack the change that removes it? Did the change alter behaviour it only found suspicious, instead of keeping it and reporting the finding with its evidence to whoever decides? |
| §8 fixes | Does a fix leave its cause or the module it was fixed in unnamed, or come without a test that fails without it? Does the same defect stay in code built the same way, neither fixed nor filed? |
| §8 tests | Does the pull request lack its quoted targeted runs, or a green CI run (where no CI runs, a quoted changed-only run), or show the whole gate run after each edit? |
| §8 test time | Does the gate hide tests over 30 seconds? Does a new test take longer without saying why, or without the pull request naming it? Does it sleep where it could wait on the event? |
| §8 shared state | Does a test change the environment, the working directory, a global switch or a signal handler where another test can see it, at the same time or after it ends? |
| R11 | Does a page or view now draw without the kit, or load a library that is not verified? |
| R12 | Does new code skip the checker, or add an escape hatch? |
| R13 | Does a model or a plugin's core now read the DOM, clock, network or the host API? Does a new or changed model or pure driver module go without its property test? |
| R14 | Does a plugin now make its own copy of a surface the host offers? |
| R15 | Where the repository keeps the oracle: does the interface change here without the prototype and its scenario changing first, or do the prototype and the build disagree at merge? With the oracle `enforced`, a disagreement at merge is a finding; with `disabled`, the oracle's report is in the pull request, its numbers in the description. |
| [Views](views.md) | Does a view take a method further down the list than it needs, or a style of its own where the kit has a part? Does it name the person, or show an old output as new? |
| R16 | Does a page or a view add code the repository or the kit already has, use a script, an older pattern or a library where the browser has a native feature, or change without the Modern Web Guidance 1.x guides for the features it touches being read? |
| §7 proofs | Does the change add or change a decision with weight (a permission, a record's state transition, money-like arithmetic, a limit) in JavaScript or TypeScript, where Rust with proofs, in the serving program or a plugin's WebAssembly module, would hold it? Does it move code into WebAssembly whose boundary costs more than the proof buys? Does Rust that makes such a decision change without its proofs? |
| R17 | Does a module now decide a change to a fact another module is the authority for, or keep a second flag for a fact that already has one? Is an operation reported as done before its authority accepted it? Does a short-lived user now retire a shared resource? |
| R18 | Does a port's operation, or an external command or route, change without saying what must hold before it, which kind of success it returns, what each failure leaves behind, and what cancelling does? Must a caller now set fields, register callbacks or call in an order to complete one operation? |
| R19 | Does the change add a fallback, default or older code path for a condition the code's invariants rule out? Does a fallback kept for a known defect lack its defect and issue in `docs/architecture.md`? |
| C1-C9 | Does an external API change without its document, schema, surface line or "Changed in" entry? Does a private one change without its readers' version pins and the manifest's new set? |
| A7 | Does any program other than the Interface's `industry-interface` now serve a new page, or does a part add a feature that only a page reaches? |
| A8 | Does a program now take a command for a second task, copy or vendor another program's code, depend on another repository by path or unpinned reference, or read another program's files? |
| C10 | Does a command now print its help, version, wrong usage, errors, prompts or files other than the common way, or use an exit status outside the table? |
| §2.2, §2.3 | Does a new or changed page under `docs/` lack its `Kind:` line? Does the change rename, move or delete a dated record, or leave a plan's, spec's or decision record's status line saying what is no longer so? |
| C11 | Does a feature now turn on or off other than by its flag in the record, is a flag read outside the shell or tested at more than one place, does a building or experimental feature pass its `retire-by` without a reason, is a feature on by default while it has a flag, or does a shipped feature's branch for "off" stay in the code? |
| §10 | Does the change edit a file a jig writes other than through its spec or the jig? (`check` answers it for generated files and regions; review asks it for a scaffold copied by hand.) |

## 6. Grading

Each rule is graded on four bands, at adoption, before each release, and
when the owner asks:

| Band | Score | Means |
| --- | --- | --- |
| `absent` | 0 | the code breaks the rule widely, and nothing measures it |
| `partial` | 0.25 | the rule holds in some modules only, or its breaks are not all listed |
| `mostly` | 0.75 | the rule holds in most modules, and every break is listed with its count or reason |
| `met` | 1 | the rule holds, or holds to a written floor, and CI checks it where it can |

How far a rule holds and whether its breaks are listed both count: listing
alone does not lift a band, and widespread breaks are `partial` even when
listed.

The grade is the bands, not a sum. Two pass lines:

- **Adopting:** every rule at `partial` or better, the architecture test in
  CI, the knowledge map written.
- **Conformant:** every MUST rule at `met`, R5 at `mostly` or better.

The judged bands are scored by a reviewer who sees only the code at that
commit and the rubric, not the session that wrote it. A person confirms
the grade. Each band names its evidence: a count, a file and line, a test.

**Release gates.** A part's first release and a major are not tagged below
conformant unless the owner says so and the departure is written. A minor
may be tagged at any grade, but no band may fall below the last grade's.

## 7. Releases of a part

- A part's version is its own: the standard defines the part's
  structure and what the stages of its release mean (below), not its
  function, nor what a release holds or when it comes. It names the
  tehas-standard version it follows in `.tehas/tehas.toml`, not in its version number, and the
  two never imply each other ([../VERSIONS.md](../VERSIONS.md)): a
  part at `v2.2.0` may follow std5, and a part at `v3.0.0` may still
  follow std6. A part's number moves by its own external API
  ([contracts.md](contracts.md) C4), never by the standard it follows.
  The standard's majors are named `stdN` from std4 so its
  versions are never read as a part's.
- A part may move to a new standard version in any of its releases, in a
  pull request of its own with the checks that enforce it, and its release
  notes say so.
- Within a part's major, its external API only adds
  ([contracts.md](contracts.md) C4). A major lists what changed, with its
  readers.
- Tagging runs the surface step of [contracts.md](contracts.md) C3: a new
  minor or major is tagged only with its `api/surface-X.Y.txt` committed and
  current; a patch only when its surface is unchanged. The step lives in the
  release workflow, a gate file.
- **Proofs before a release candidate or a final tag.** A part with
  Rust code MUST keep Kani proofs
  ([Kani](https://model-checking.github.io/kani/)) beside the code they
  prove, in `#[cfg(kani)]` modules, and MUST run every one of them, at a
  pinned Kani version, in its release gate. Rust built into a
  WebAssembly module, such as a plugin's own module (R14), is Rust code
  here: its proofs are in its Rust source. A **final** release, a
  version with no prerelease part (`v2.4.0`, `v2.4.1`), and a **release
  candidate** (`-rc.N`, such as `v2.5.0-rc.1`) are tagged only on a gate
  run on that exact commit in which every proof passed and every
  property test (R13) passed at its larger number. No option of the
  tagging tool skips them for either, a local gate included. An
  **alpha** or a **beta** (`-alpha.N`, `-beta.N`) MAY be tagged without
  them. The proofs run **last**: the release gate starts them only once
  every other check of the run has passed, so a failure a quicker check
  finds is reported first and no proof time is spent on a commit that
  fails anyway. The gate MAY split the proofs across runners, one or
  more proofs to each (Kani lists its proofs and checks one by name), on
  whatever machines the part has, each using all of its cores; the tag
  waits for every one of them on that commit. The gate MAY take a
  proof's result from a store of earlier results instead of running it
  again, when the result was recorded under a key that matches this
  commit exactly: the hash of the program Kani compiled for that proof,
  the Kani version, the options Kani passes to the solver, and the
  solver and its version. A result from a Kani version withdrawn for a
  soundness fault MUST NOT be used. The first final of each minor
  version (`v2.4.0`) MUST run every proof fresh. A release candidate,
  and a later final of the same minor (`v2.4.1`), MAY use stored
  results, and then MUST also run fresh a random sample of the stored
  ones, two or a tenth of them, whichever is more; if a fresh result
  differs from the stored one, every stored result of that Kani version
  MUST be dropped and every proof run fresh. The gate keeps a receipt
  with the tag's run: each proof, its key, its result, and whether it
  ran fresh or came from the store, naming the run that recorded it. The proofs run on CPUs:
  their solvers have no GPU back end in use today, but a machine rented
  for its GPU has cores the proofs can use. Pull requests do not run the
  proofs: they are long and need runners of their own. A part that has
  no proofs yet writes that as a departure in `docs/architecture.md`,
  with the code it plans to prove first; the proofs SHOULD start with
  the pure core (R3), where a decision has no input but its arguments.
  How it is checked: the release gate and the tagging tool, gate files,
  refuse a release candidate or a final without a green run with proofs
  and property tests, and read the receipt when results came from a
  store; in the release gate the proofs jobs depend on every other job;
  review checks the departure. The standard does not set the store's
  form or the receipt's: a part says in `docs/architecture.md` where its
  store is, who may write to it, and where its receipts are kept.
  Patterns: [patterns.md](patterns.md) §6.
- **Decisions with weight are made in proved Rust.** A decision whose
  error costs more than a wrong screen, such as a permission, a
  record's state transition, money-like arithmetic or a limit, SHOULD
  be made in Rust with Kani proofs: in the program that serves the page,
  or in a plugin's own WebAssembly module (R14), not in a page's or a
  view's JavaScript. A model that only shapes what a page or a view
  shows stays in JavaScript with its property tests (R13). A move into
  WebAssembly costs a serialised call at the boundary and a second
  build, so review weighs that cost against what the proof buys, on
  every pull request, whoever reviews it. How it is checked: in review,
  §5's proofs question. Patterns: [patterns.md](patterns.md) §2, §6.
- **One name and one shape for release files.** A part that releases a
  program publishes, for each architecture it ships, a file
  `<repository>-<tag>-linux-<arch>.tar.gz`: `<repository>` is the
  repository's own name and `<tag>` the release's tag. Its `.sha256`
  and its `.minisig` sit beside it. Everything in the tarball MUST be
  under one top folder `<repository>-<tag>/`, with `VERSION`, `COMMIT`
  and `LICENSE` at its top and what a person runs under `bin/`. The
  signature's trusted comment MUST be `<repository> <tag> <file>`,
  `<file>` the asset's full name, and a reader MUST compare it whole.
  A plugin's release package keeps its own shape
  ([plugins.md](plugins.md) §3a). An annex's program tarball and its
  requires file carry the same name and the same top folder, as
  [plugins.md](plugins.md) §11a gives them. A part that attaches its
  proof receipt to a release names it
  `<repository>-<tag>-proof-receipt.json`, with its `.sha256` beside it
  and its `.minisig` where the release's files are signed. How it is
  checked: the release workflow writes the names and compares the
  comment whole,
  and the tool `tools/annex_package.py` holds an annex's tarball to
  the shape (§11a); what no checker can reach is asked in review (§5).
  Patterns: [patterns.md](patterns.md) §8.

### The stages of a release

A minor or a major goes through stages, in this order, and each stage has
one purpose. The stages say what a tag means to a reader; how many tags a
stage takes, and when, is the release's own plan.

| Stage | Tag | Purpose | Moves on when |
| --- | --- | --- | --- |
| Pre-alpha | `vX.Y.0-alpha.0.N` | Experiment and build: the code may be in pieces, and the API changes freely | the core function works from a new install to one finished piece of work |
| Alpha | `vX.Y.0-alpha.N` | Test the core and settle the API; features may be missing | every planned feature is in and the API has settled ([contracts.md](contracts.md) C15) |
| Beta | `vX.Y.0-beta.N` | Real use on the frozen API | every feature is complete, and no known fault breaks a feature, an upgrade, security or the release procedure |
| Release candidate | `vX.Y.0-rc.N` | Final verification, alone and with the releases it ships beside | the whole verification has passed on that commit, and no such fault is open |
| Final | `vX.Y.0` | The release | |

- **In order, never back.** N starts at 1 in each stage and goes up by one,
  and no tag of a stage follows a tag of a later one. A release MAY leave
  out the pre-alphas. A stage left out, or begun again because the API has
  to change, is the owner's decision, written in the release's plan.
- **A pre-alpha is a git tag alone.** It is an annotated tag on a commit
  whose checks passed, and its message says what works now. It is no
  release: it has no page, no assets and no notes, no release workflow
  starts on it, and nothing pins or installs it. It is written `alpha.0.N`
  because Semantic Versioning sorts that before `alpha.1`, and a
  `pre-alpha.N` after every beta.
- **What may land narrows.** A feature lands up to the last beta, which is
  feature complete. A release candidate takes only fixes and reductions: a
  reduction removes code and changes no behaviour. A fault that breaks none
  of a feature, an upgrade, security and the release procedure does not
  hold the final; it goes to the first patch.
- **Where a tag stands.** A release candidate and a final are tagged on the
  default branch. A pre-alpha, an alpha or a beta MAY be tagged on the
  branch where its version is made, so the next version is made while the
  one before it is verified. Its first beta waits for the final of the
  version before it, and that version's fixes are merged into its branch.
- **A patch has no stages.** `vX.Y.Z` with Z above 0 holds fixes only and
  is tagged as a final is. It MAY have release candidates.

How it is checked: the release workflow takes a tag of an alpha, a beta, a
release candidate or a final in exactly these forms, on the branches named
here, and no pre-alpha; the tagging tool counts N itself and refuses a tag
of an earlier stage than one already out for that version; review reads the
release's plan for the rest.

### Release notes

A part's release notes have one shape, so every release of every part
reads the same way.

- The opening line names the program, the tag and which release of its
  line it is. It carries one sentence about the line, the same sentence
  in every release of that line, the audience of a prerelease, and how
  to install it, by naming the tag. The part's repository names its own
  line sentence and its own install line, so the opening reads the same
  in every release of a line.
- A heading `### Changes since <previous tag>` follows. Under it, one
  plain sentence per landed change, each ending with that change's own
  pull request cited as `owner/repo#N`: the citation stands in
  parentheses at the line end, with at most a full stop after it. A
  bullet MUST NOT merge several changes into one sentence, and MUST NOT
  be the version bump. A number range inside a sentence is that
  sentence's own numbering, not a merge title.
- A heading `### Known in this release` follows, or its prerelease
  variant, `### Known in this alpha` or `### Known in this beta`. Under
  it, what does not work yet, as behaviour, with the issue that cures
  it. Red tests are counted, never listed by name. When nothing is
  known, the section holds one line saying nothing is known.
- A line `**Full changelog**:` ends the file, with the compare link
  from the previous tag to this one.

How it is checked: `tools/release_notes.py --tag T --previous P --repo
owner/repo FILE` reads one notes file against this shape and fails,
naming each fault: the opening line does not name the tag; a heading is
missing or out of order, or the Changes heading does not name the
previous tag; a Changes bullet lacks exactly one `owner/repo#N`
citation at its end, or reads as a merge title or a version bump; a
line under Known reads as a test name; the compare link does not name
the previous tag and the tag; a sentence carries dash punctuation. The
wording a script cannot reach, the line sentence and the install line
above all, is asked in review (§5).

## 8. Commits and pull requests

- Plain messages that say what changed and why. No tool-generated trailers,
  footers or "generated with" lines.
- One change per pull request, green on its own (R10).
- A fix, a pull request that corrects a defect, MUST name in its
  description the defect's cause and the module it was fixed in, and that
  module SHOULD be the one that owns the knowledge (R1), not the place where
  the defect showed. It MUST carry a test that fails without the fix, unless
  no test can show the defect, which the description then says. Its review
  looks for the same defect in code built the same way (the other adapters
  of a port, the other commands, the other plugins): one found is fixed in
  the same pull request when it is the same change, and filed as an issue
  when it is not. *Checked:* in review (§5).
- Tests while working are targeted. Between edits an agent runs only the
  tests of what it changes: one test, one test file or one package, by
  name. It MUST NOT run the whole gate after each edit. Working by hand,
  it opens the pull request with those targeted runs quoted, and the
  repository's CI run on the pull request is the gate: the agent does not
  run the changed-only check or the whole gate itself before it. Where a
  driver runs the gate on an agent's work, the driver's rule holds. Where
  no CI runs the gate, the agent runs the changed-only check (the mode of
  its verify script that runs what a change can affect) once, when the
  change is done, and quotes it, and the whole gate once on the final
  state. A repository's verify script SHOULD offer a changed-only mode;
  until it does, the check is the tests of the packages the change
  touched. *Checked:* in review (§5): the pull request quotes its targeted
  runs and its CI run is green, with no whole-gate run repeated per edit.
- Test time is seen. The gate MUST print the tests that took longer than
  30 seconds: nextest with `slow-timeout = "30s"`, pytest with
  `--durations=0 --durations-min=30`, Vitest with `slowTestThreshold`
  set to 30000 milliseconds. Jest reports slow test files, not tests, so
  a Jest gate lists its slowest files instead. A test that takes more
  than 30 seconds on the CI runner SHOULD say in a comment why it needs
  that time, and a pull request that adds one names it. *Checked:* in
  review (§5), from the gate's output.
- A test waits for an event, not for the clock. It SHOULD NOT sleep to
  let something happen: it waits on the event itself, a channel or a
  socket, with a time limit, or it drives a fake clock. A short poll with
  a deadline, for a file or a state that has no event, counts as waiting
  on the event. A sleep that stays says in a comment what it waits for
  and why no event shows it. *Checked:* in review (§5).
- A test that changes what the whole process shares (environment
  variables, the working directory, a global switch, a signal handler)
  MUST keep any other test from seeing the change. It runs in a process
  of its own, or under a lock that every test reading that state takes,
  or under a runner that runs no other test in that process at the same
  time, as pytest without workers and Jest within one file do. In every
  case it puts the state back before it ends, as pytest's `monkeypatch`
  or a Jest `afterEach` does. Under `cargo test`, which runs tests in
  threads of one process, it needs a process of its own (nextest gives
  one): a lock does not guard the C library's readers of the environment.
  *Checked:* in review (§5).
- A gate file (the release workflow, signer lists, the vetting pipeline)
  changes only in a pull request of its own, with the owner's yes.
- A release workflow whose output a host trusts (an engine, a signed list,
  a release asset another part installs) produces SLSA v1.1 Build Level 2
  provenance or better: signed, from a hosted build platform.
- Secrets, tokens, private host names and client names never enter a
  repository, a log or an issue.

## 9. Moving a feature between parts

A move of a feature from one part to another
([contracts.md](contracts.md) C12) is planned and done in these steps.
Each step is a pull request, or a set of them, green on its own.

1. **The plan.** The new part's repository holds a plan under
   `docs/plans/` that lists, per piece: what moves, what stays, the
   feature and its `replaces` pair, the seam, the release set it ships
   in, and every surface name it changes, marked as a name only the set
   calls or as one an outside caller uses.
2. **The copy.** The new part takes the code as it is, behind a
   `building` feature, with its tests. Nothing in a release reaches it.
   This step MAY run before the release that ships it, in the new
   part's own prereleases, without touching the old part.
3. **The update.** The first task of the release that ships the move
   brings the copy up to date from the old part's newest release tag.
4. **The seam.** Where the moved code read the old part's internals, it
   reads plain data instead: the old part fills a model the new part
   draws, or the new part calls the old part's API. The new part never
   depends on the old part's internal modules.
5. **The hand-over.** In one release set the new part's feature is
   `shipped` and its flag goes (C11 item 8), the old part's code is
   purged, the departures file lists the changed names, and the callers
   of those names move. The release-set check of C12 passes.

Work that changes behaviour (a new design, a router built from
registrations, a new internal API) is its own features beside the copy,
each with its own flag and pair, so it runs in parallel with the move and
lands in any minor. How it is checked: the release-set check and the
surface step (C12); review checks the plan and that each pull request
keeps to one step.

## 10. Generated files and jigs

A repository MAY keep jigs: a template and the schema of its spec, for
one shape it repeats (a program's C10 test, a schema and its sample, a
feature's entry, a dated record, a port), so an agent or a person writes
the spec and the program writes the shape. `.tehas/jigs/jigs.toml` lists
the jigs the repository uses, each with its `source` and where its specs
are:

```toml
[jigs.binary]
source = "std6"          # the standard's: std6/jigs/binary/
specs = ".tehas/jigs/specs/binary"   # the default when left out

[jigs.route]
source = "own"           # the repository's own: .tehas/jigs/route/
```

1. **The standard's jigs** are served as its check libraries are (§1.3,
   §1.4). This line defines them in [`std6/jigs/<name>/`](jigs/), and a
   repository names one with `source` set to the line it follows. A
   follower (`version = "std6"`, no `stamp`) keeps no copy: each run
   reads the jig at the line's latest stamp, through the same cache the
   architecture script keeps. A frozen repository vendors each jig it
   names byte for byte into `.tehas/jigs/<name>/`, with
   `.tehas/jigs/program.toml`, each file pinned in `[sha256]`;
   `tools/dot_tehas.py sync` writes and removes them with the libraries.
   A vendored jig is never edited: a repository that needs another shape
   adds a jig of its own.
2. **A repository's own jigs** (`source = "own"`) live in
   `.tehas/jigs/<name>/` (`jig.toml`, `spec.schema.toml`, `templates/`)
   and are reviewed like code. The standard's `jig` jig writes a new one
   from a spec. A jig earns its place with three existing instances, or
   a rule of this standard that makes the shape; its first test is that
   it writes each existing instance again with only its marker line
   added, in a pull request that changes no product code.
3. **The program.** Jigs are applied by
   [tehas-jig](https://github.com/tehas-app/tehas-jig) (Apache-2.0):
   `list`, `show`, `new`, `apply`, `check` and `update`. The stamp names
   the release its jigs need in `std6/jigs/program.toml`
   (`version = "x.y.z"`), and an older program refuses to run them. The
   same spec, jig and program give the same bytes on any host.
4. **Three kinds of output.** A *generated* file carries, in its first
   lines, a marker line naming its spec and jig, and is never edited by
   hand: its spec or its jig is changed and the program run. A *region*
   is a block between `@jig:begin <name>` and `@jig:end <name>` lines in
   a hand-written file, written from all of a jig's specs; the block is
   never edited by hand, the rest of the file is. A *scaffold* is
   written once and is then the author's.
5. **The record.** `.tehas/jigs/lock.toml`, written by the program,
   holds the version and hash each output was written at. The generated
   files are listed as `linguist-generated` in `.gitattributes`, in a
   block the program keeps.
6. **The check.** CI runs the program's `check` (job `jigs`, §3). It
   fails on a generated file or region that is missing, stale or edited
   by hand; a generated file whose spec is gone; a scaffold that still
   holds `TODO(jig)` or an unresolved merge; a stale lock or
   `.gitattributes` block; and a vendored jig that is edited or not
   pinned.
7. **A jig's next version.** A stamp that changes a jig changes its
   `version`. Generated files and regions follow at the next `apply`;
   `update <jig>` also merges the change into each scaffold, three-way
   (the base is the version that wrote it, which the lock records), and
   leaves a conflict for a person.
8. **Formatters.** What a jig writes is already as the repository's
   pinned formatter writes it, so running the formatter never makes a
   hand edit. The jig's own tests hold this.
9. **Review.** A generated file or a region is reviewed through its
   spec's diff, and the jig's diff where the jig changed.
10. **Codemods.** A change of this line that moves a shape SHOULD ship a
   codemod beside the rule it carries out, in
   [`std6/codemods/<name>/`](codemods/), with before and after samples
   as its tests. The first is `status-line`, for §2.3.

How it is checked: the CI job `jigs`, `dot_tehas.py sync` and `check`
for the vendored copies, the program's tests of each jig this line
ships, and the review question of §5.
