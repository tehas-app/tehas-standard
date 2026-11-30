# Coding standard v2.1

Part of tehas-standard v2.1. A repository follows it when its
`.tehas/tehas.toml` says `[standard] version = "v2.1"` (see §4). It names:

| With coding standard v2.1 | Valid version |
| --- | --- |
| Architecture standard | [v2.1/architecture.md](architecture.md) |
| Plugin standard | none: v2.1 has no plugin standard |
| External contracts | [v2.1/contracts.md](contracts.md) |
| Architecture patterns | [v2.1/patterns.md](patterns.md): the published patterns the rules rest on |
| Check libraries | [v2.1/checks/rust.toml](checks/rust.toml) (§4.2) |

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
- The other parts of this tag: [v2.1/architecture.md](architecture.md), [v2.1/contracts.md](contracts.md), [v2.1/patterns.md](patterns.md).

## 1. Aim and scope

**Aim.** A resilient architecture, not a code style:

- a supplier changes, one module changes;
- a supplier fails, the program carries on and reports it once;
- a crash loses nothing;
- a contract changes without a flag day.

**Scope.** Every repository of the tehas system that holds a program. Skills, prose and settings repositories are
out of scope.

**Not in scope.** Naming, formatting, function length, comment style and
the rest of a repository's style stay as its `AGENTS.md` says. The
standard sets where knowledge lives and how the parts meet, not how a line
reads.

## 2. Terms

| Term | Meaning |
| --- | --- |
| a piece of knowledge | One design decision that could change on its own: a supplier's request and answer shapes, a file format, a directory layout, the words of a set of states, a route table, a wire format, a rule of the business |
| its owner | The one module that knows a piece of knowledge. Everyone else asks it |
| a module | A unit with an interface: a crate, a Rust module, a JavaScript module |
| deep, shallow | Deep: the interface is small against what it hides. Shallow: the interface is nearly as large as the body |
| a seam | Where two modules or two programs meet |
| a port | An interface named in our terms for what a program needs from outside |
| an adapter | The one implementation of a port for one outside system. It alone knows that system's shapes. Not a plugin: an adapter is defined by the port it answers |
| a fake | An implementation of a port for tests, written against the port, never against the outside system's wire |
| the core | The pure decisions: no network, clock or files |
| the shell | The code that reads, calls the core, and writes |
| a contract | What a release promises outside the repository: a CLI, a file format, an HTTP route, a schema, a public item |

MUST marks a rule a conformant repository meets. SHOULD marks the default,
departed from with a reason written in the repository's
`docs/architecture.md`.

## 3. The rules

**R1. One owner for each piece of knowledge.** MUST. A supplier's paths,
field names and query strings, a file's layout, a set of state words, a
route list: each is written in one module. A change to one piece of
knowledge touches its owner and nothing else.
*Checked:* the outside names (a host name, a path prefix, a label word)
are listed in `.tehas/architecture.toml` and may appear only in their owner.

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
*Checked:* public items per module are reported; a rise is a question in
review, not a failure.

*Patterns* ([patterns.md](patterns.md) §1): deep modules; decomposition by knowledge, not by time order.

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

## 4. The pointer and the files a repository keeps

### 4.1 `.tehas/`: tehas's own metadata

tehas's own metadata lives in `.tehas/` at the repository root. The root
keeps only what the language and its ecosystem expect.

| File | What it holds | Owner |
| --- | --- | --- |
| `.tehas/tehas.toml` | the pointer: the standard, the toolchains, the pin (§4.3) | the repository; the script owns `[standard]`, `[platform]`, `[checks]` and `[sha256]` |
| `.tehas/architecture.toml` | the repository's checks: scope and counts (§5) | the repository |
| `.tehas/checks/<profile>.toml` | a check library, vendored byte for byte from the tag the repository follows (§4.2) | tehas-standard |

The script reads each file in `.tehas/` when it is there, and else at the
root (`tehas.toml`, `architecture.toml`), so a repository moves its files
in one pull request of its own. A repository never keeps both copies of one
file; the script refuses that, also when `--config` names either path.
With `--base`, the pull request that moves the files is compared with the
base's root files. A later version drops the
root fallback.

The pointer names the standard in its `[standard]` table, by its full URL
and the version:

```toml
[standard]
url = "https://github.com/tehas-app/tehas-standard"
version = "v2.1"
```

`"v1"` (or no pointer) is the code as it is, with the architecture test
skipped. `"v2"` and `"v2.1"` are enforced on every pull request. Any other
value is refused by name. `url` must be tehas-standard's: another standard
brings its own script. The script owns the `[standard]` table: an unknown
key in it is refused. A pointer with no `[standard]` table, or a symlink,
is refused, so a typo can't switch the checks off. With `--base` the script
refuses a head that names a lower standard than its base, or none where the
base names one. Before v2 the pointer was the one line of
`.tehas/coding-standard`; it is read only for `v1`, and a repository never
keeps it beside the pointer. An adopted value only goes up: a repository
never writes a lower version than it has adopted.

The `[platform]` table names the toolchains the repository builds with, at
the majors this version allows: `rust = "1.x"` and `typescript = "7.x"`. A
repository lists only the ones it uses, and pins the exact version where it
always has (`rust-toolchain.toml`, its versions file, CI). An unknown key or
another major is refused. With `--base`, a base that is not a commit in the
repository is refused, never read as a base with no standard.

### 4.2 The check libraries: definitions here, scope and counts there

Each architecture check is split in two:

| Part | Owner | Where it lives in a repository |
| --- | --- | --- |
| `id`, `rule`, `what`, and what is counted: `pattern` or `standard`, `mode`, `comment`, `start`, `end` | tehas-standard, one library per language profile: [checks/rust.toml](checks/rust.toml) | `.tehas/checks/<profile>.toml`, byte-identical to the file at the tag |
| `files`, `allowed`, `only`, `never`, `max`, `why` | the repository | `.tehas/architecture.toml`, a `[[check]]` of the same `id` |

The script merges the two by `id`. A repository check that sets a key the
library defines is refused: the repository may narrow or widen a check's
scope, never its pattern. A library check that no repository check names
counts nothing. A repository MAY keep checks of its own, with ids the
libraries do not use.

A library holds only external knowledge: a supplier's paths, its programs'
argument lists, its statuses, a language's shapes. It never names a
repository's own modules, paths, helpers or words; those checks stay in the
repository. Tests and the rules for tests stay in each repository too.

v2.1's library is [checks/rust.toml](checks/rust.toml). Its checks also
count in the shell scripts a repository names in `files`.

### 4.3 The pin

The pointer pins what the repository vendors from the standard:

```toml
[checks]
profiles = ["rust"]

[sha256]
".tehas/checks/rust.toml" = "<sha256 of the file at the tag>"
"scripts/architecture.py" = "<sha256 of tools/architecture.py at the tag>"
```

- `[checks] profiles` names the libraries the repository uses, and only
  those: the script refuses a profile that no check uses.
- `[sha256]` maps each vendored file to its sha256: every library named
  (the script refuses one with no hash), and every script the repository
  copies from the standard's `tools/` and runs, in CI or in its own verify
  script. A repository vendors only what it runs. Its own scripts are not
  listed. That each script it runs is listed is checked in review.
- The script refuses a run when a pinned file is not tracked, is a
  symlink, is changed in the work tree, or differs from its hash. It
  hashes the file as git holds it, so line-ending conversion on checkout
  does not change the hash. It fetches nothing: CI stays offline.
- Both tables are v2.1's: a pointer below `v2.1` that holds one is refused.
  A pointer at `v2.1` that vendors nothing may leave both out.
- Every repository of the tehas system pins the same version at a time, so
  the same code is counted the same way everywhere.

### 4.4 Taking a version

Taking a version is one pull request, made by the standard's
`tools/dot_tehas.py sync --version <tag>` in the repository. It fetches
tehas-standard at that tag (one shallow `git fetch` of the public
standard into a temporary repository, with no token), copies the pinned
files byte for byte, rewrites the version and the hashes in the pointer,
and runs the architecture script.

**The upgrade rule.** A version that changes a library's pattern says in
its changelog entry which checks' counts move. The repository that takes
it re-measures, and sets each moved `max` to the measured count with a
`why` naming the version; that the `why` names it is checked in review.
With `--base`, the base's checks are read with the base's own libraries,
held to the base's own pin, so a changed pattern is a changed scope and
needs a new `why`. A library the base names that is missing, differs from
the base's pin or cannot be read stops the run: the head's libraries are
never read in its place.

A repository moves to `.tehas/` with `tools/dot_tehas.py migrate`. It
moves the two files with `git mv`, takes the library's definitions out of
the checks that match them exactly, writes the pin, vendors the files and
rewrites the known mentions of the old paths. The output is deterministic,
so the pull request can be made again on a newer tip instead of resolving
conflicts by hand.

### 4.5 What a repository keeps

`AGENTS.md` names the standard and its exact version in its first section,
so an agent reads it before anything else:

```
This repository follows tehas-standard v2.1 (`.tehas/tehas.toml`):
https://github.com/tehas-app/tehas-standard/tree/v2.1/v2.1
```

A repository at `v2.1` keeps `AGENTS.md`'s architecture section,
`docs/architecture.md` (the knowledge map, ports, departures, grades),
`docs/architecture-review.md`, `docs/architecture-rubric.md`, the files of
§4.1 and `scripts/architecture.py`, and runs the `architecture` job on
every pull request.

## 5. The architecture test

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

## 6. Review

Every pull request is reviewed against the questions for R1 to R10.
A "no" is fixed or answered in the pull request with a reason; a reason
that holds becomes a departure in `docs/architecture.md`.

| Rule | The question |
| --- | --- |
| R1 | Does a piece of knowledge this change touches now live in more than one module? |
| R2 | Does code outside an adapter now name a supplier's path, field, header or command? |
| R3 | Does a decision now read the clock, the network, a file or the environment? |
| R4 | Does untyped data now cross a seam? |
| R5 | Did a module's public surface grow more than what it hides? Is there a new pass-through? |
| R6 | Does a supplier's failure now reach a caller as a raw status? |
| R7 | Does a new test pin a supplier's call shape outside the adapter's own tests? Does a move come with its tests first? |
| R8 | Does the core now depend on the shell or an adapter? |
| R9 | Does a contract term change or go without its parallel step and the release that allows it? |
| R10 | Does the change keep behaviour where it says it does, and is it small enough to review alone? |

## 7. Grading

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

## 8. Changes from v2

- §4.1: tehas's own metadata moves to `.tehas/`: `.tehas/tehas.toml` and
  `.tehas/architecture.toml`, each read at the root while a repository has
  not moved it.
- §4.2: the check libraries. tehas-standard defines the checks it shares,
  in [checks/rust.toml](checks/rust.toml); each repository keeps their
  scope and counts.
- §4.3 and §4.4: the pin (`[checks]`, `[sha256]`), vendoring only what a
  repository runs, and the upgrade rule.
- No rule, check or requirement is added: a repository at v2 that moves to
  v2.1 keeps every count.
