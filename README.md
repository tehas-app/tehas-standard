# tehas-standard

The standards of the tehas system, current and past: how code is built in
any repository of the system, how the parts meet, and how a plugin is
written and run.

## The standard's version is not a product's version

The standard has versions of its own: `v1`, `v2`, `v3`, and from the
fourth major `std4`, `std5`, and so on. A product has releases of its
own, such as `v2.2.0`. The standard defines structure: how the code
is built and how the parts meet. It does not define function, what a
product does, or order, when and in what sequence it is released. A
product's version tracks those. The two are not related:

- tehas 2.2 may follow std4, and so may tehas 2.3 or 3.0.
- A new standard makes no product release, and a product release needs
  no new standard.
- A repository names the standard in `.tehas/tehas.toml` and its own
  version in its release tags. Neither number says anything about the
  other.

From std4 the standard's majors are named `stdN` so the two are never
mixed up. `v1`, `v2` and `v3` keep their names; a pointer may write
`std2` or `std3` for them.

## The one pointer

Each repository says which standard it follows, by its full URL, and which
version, in one file. From v2.1 it is `.tehas/tehas.toml`, beside the
repository's other tehas metadata (`.tehas/architecture.toml`, the vendored
check libraries); before v2.1 it is `tehas.toml` at the root:

```toml
# .tehas/tehas.toml
[standard]
url = "https://github.com/tehas-app/tehas-standard"
version = "std4"    # the standard's line, not the product's version
# stamp = "2026-12-06"   # optional: freezes the repository at that stamp
```

From that line a person or an agent picking up any piece of code finds
every rule it follows: the version's `coding.md` names the architecture,
contract and plugin standards, the patterns and the repository conventions
valid with it.

The URL makes the file useful beyond tehas-standard: another standard can be
named the same way, and its own script checks it. `tehas.toml` holds more
than the standard as time goes on,
one table per subject, each with one owner (a later `[platform]`, say, for
the infrastructure a program needs). Before v2 the pointer was the one line
of `.tehas/coding-standard`; that file is read only for `v1`.

## What a version holds

| | v2 | v3 | std5 |
| --- | --- | --- | --- |
| [Coding standard](std5/coding.md): rules for code inside one repository | R1 to R10 | R1 to R16: v2 and v2.1 plus pages, types, pure models, plugins, the prototype as oracle, native features and Modern Web Guidance for front ends | R1 to R16: std4's rules, with models pure through every import and their property tests (R13), plugin views drawn only in render files (R11), unsafe Rust denied (R12) |
| [Architecture standard](std5/architecture.md): rules across repositories | A1 to A6 | A1 to A8: v2 plus one UI layer, one task for each program | A1 to A11: A9 to A11 the confinement rules |
| [External contracts](std5/contracts.md): the rules for external APIs and the catalogue of the system's seams | C1 to C9 | C1 to C11, the plugin host API added, public and private APIs, one command line, a flag for every feature | C1 to C16: moving a feature between parts, transports, names, settling an API, majors |
| [Architecture patterns](std5/patterns.md): the published patterns the rules rest on (deep modules, ports and adapters, functional core, parse don't validate, parallel change, ...) | §1 to §6 | §1 to §9: v2's plus microkernel, capabilities, islands, micro frontends | §1 to §9, with property-based testing in §6 |
| [Plugin standard](std5/plugins.md): what a plugin and its host meet | none | manifest `"plugin": 2` | manifest `"plugin": 2`, with adapter and embedded annex plugins |
| [Repository conventions](std5/repository.md): the files, CI jobs, review and grading every repository keeps | in v2/coding.md | v3/repository.md | std5/repository.md, with release stages, proofs before a release candidate, generated files and jigs |
| [The architecture script](std5/architecture-script.md) | knows v1, v2 | knows v1 to v3 | knows v1 to std5 |

The std5 line is stamped. `std5/` holds std4's text and the
architecture standard's confinement rules A9 to A11, and four changes
for front ends to the coding rules R11 and R13 and the architecture
rule A7, with what its minors added since. Its first stamp, std5.0, is
`2026-12-14`, and its latest, std5.10, is `2026-12-29`, where the head
`std5` sits. Each stamp is not verified: no release of a reference
declares std5 yet. The released 2.1 and 2.2 of the factory and the
industry declare std4. On 2026-12-27 the `v2.3` branches of
tehas-app/tehas-factory and tehas-app/tehas-industry declare
`version = "std5"`, and so does tehas-app/tehas-interface. How a
follower meets A9 to A11 before their build gates in
[proposals/std5-confinement.md](proposals/std5-confinement.md) hold is
open.

The std6 line is stamped. Its first stamp, std6.0, is `2027-01-01`; the
latest, std6.1, is `2027-01-01.2`, where the head `std6` sits. Neither is verified: no release of a reference
declares std6 yet. tehas-app/tehas-industry's 2.6, 2.7 and 2.8 follow it
(the owner, 2027-01-01). It is std5 with two subjects changed: how a view gets onto a page
([std6/views.md](std6/views.md)), and who owns what a program holds while
it runs (R17 to R19, and R5's width). [std6/coding.md](std6/coding.md) §10
lists every std5 rule that changes.

[VERSIONS.md](VERSIONS.md) says how versions are numbered (a major is a
line, a minor a step within one: minors add and refine, removals open a
new major) and what each holds. [CHANGELOG.md](CHANGELOG.md) says what
changed.

## How the rules are written

- Each standard file opens with its scope (its first paragraphs), its
  conformance language
  (BCP 14: MUST, SHOULD, MAY) and its normative references, then its
  terms and its rules, in the manner of ISO/IEC Directives Part 2.
- Each rule states the requirement, then how to check it (*Checked:*), as
  the Standard for Public Code pairs each requirement with a test. A rule
  nothing can check is a review question.
- The files are reference documentation in Diátaxis's sense. Why a rule is
  so lives in its sources' decision records, not here.
- External formats are standards of their own, named, not re-specified:
  JSON Schema 2020-12, OpenAPI 3.1, AsyncAPI 3.0, WIT, MADR 4.0, SLSA v1.1.

## Lines: frozen copies, then living directories

`v2/` turned living at its stamp `v2.1` (ruled 2026-12-03): it holds
v2.1's text and lives on main. The tag `2026-11-26` keeps the frozen
`v2`, and the tag `2026-11-30` keeps the frozen `v2.1/` directory, which
is no longer on main. From `v3` a major is one directory
that lives: `v3/` holds the whole v3 line, a minor is a change to it
plus a stamp, and the stamp is a date tag (`2026-12-05`) whose note
names the version and says whether the references held (v3.0 is
`2026-12-05`, v3.1 `2026-12-05.2`, v3.2 `2026-12-05.3`, v3.3 `2026-12-05.5`, v3.4 `2026-12-05.6`, v3.5 `2026-12-06.3`, the last: v3 is closed, and std4 takes what comes next). The bare `v3` marks the
line's head, the latest stamp; it only ever moves forward. Reading the
standard is reading main; a repository that writes `version = "v3"`
follows the line, resolving its latest stamp at each run, and one that
adds `stamp` is frozen there.
Moving a repository between lines is planned from the diff of two
directories, within a line from the diff of two stamps.
[VERSIONS.md](VERSIONS.md) has the rules.

## Layout

```
README.md           this page
VERSIONS.md         the versions and what each holds
CHANGELOG.md        what each tag changed
v2/                 the v2 line, living from v2.1: coding, architecture,
                    contracts, patterns, the check libraries (v2/checks/)
v3/                 tehas-standard v3: v2 and v2.1 plus R11 to R16: coding,
                    architecture, contracts, plugins, repository conventions,
                    patterns, the check libraries (v3/checks/), the architecture
                    script's spec
std4/               tehas-standard std4: v3 plus proofs before a release
                    candidate, property tests (R13) and decisions with
                    weight in proved Rust
std5/               tehas-standard std5, the current line: std4 plus the
                    confinement rules A9 to A11 and the front-end changes
                    to R11 to R13, its check libraries (std5/checks/), jigs
                    (std5/jigs/) and codemods (std5/codemods/)
std6/               the latest line: std5 plus the view standard
                    (std6/views.md) and the HTML list's reasons
proposals/          drafts for a later line; a proposal changes no rule
changelog.d/        one file for each change's changelog entry, until the
                    pull request that readies a version collects them
scripts/check.py    the repository's own check: links, frozen directories
                    unchanged, living-line stamps and head,
                    the architecture script's hash, the oracle kit's hashes
scripts/collect_changelog.py
                    moves the entries of changelog.d/ into a section of
                    CHANGELOG.md
scripts/tag.py      the rounds and the stamp: verify runs each reference
                    (the latest stable release declaring the version)
                    under the canonical script; <version> makes the
                    date tag, its note telling whether the round was
                    clean, and moves the line's head onto it
tools/              tools a part runs (tools/README.md): architecture.py, the
                    architecture script; api_changes.py, the API delta
                    between two commits; dot_tehas.py, which moves a
                    repository to .tehas/ and takes a version;
                    release_notes.py and annex_package.py, which hold the
                    shape of release notes and of an annex's package;
                    oracle/, the oracle kit; ui_plugin.py, the check of
                    a UI plugin's package for the std6 draft
.github/workflows/  the jobs every pull request passes: check, oracle, zizmor
AGENTS.md           the rules for changing this repository
LICENSE             CC-BY-4.0, for the text
LICENSES/           Apache-2.0, for the scripts
NOTICE              the copyright and which licence covers what
```

## What is not here

- **Internal APIs.** Only external APIs, used by another program or by a
  person, are in the contracts standard. A repository's internal APIs are
  its own and are never promised.
- **One deployment's map.** Which part owns which knowledge in one
  deployment, and the private parts' details, stay with their owners.
- **A host's implementation.** A plugin host keeps the spec of its own
  runner (engine, limits, settings, signing) and names the version it
  meets.
- **Style.** Naming, formatting and comments stay each repository's own,
  in its `AGENTS.md`.

## Licence

The standards' text is licensed under
[CC-BY-4.0](LICENSE): adopt it, adapt it, with attribution. The scripts are
licensed under [Apache-2.0](LICENSES/Apache-2.0.txt). [NOTICE](NOTICE) says
which covers what.
