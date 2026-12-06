# Architecture standard std4

Part of tehas-standard std4. The coding standard's rules hold inside one
repository. These eight rules carry the same ideas across repositories:
across the factory, the industry, the annexes and the plugins.

## Terms

This standard uses the terms of ISO/IEC/IEEE 42010:2022. The **entity of
interest** is the tehas system, or one of its parts. Its **stakeholders**
are the people and programs that build, run or use it; their
**concerns** are what each needs to know. An **architecture description**
expresses the architecture: in each repository it is
`docs/architecture.md`, with its knowledge map. A **view** shows the entity
for some concerns, under the rules of a **viewpoint**. In those terms
tehas-standard is an architecture description framework: the coding
standard sets the viewpoint for one repository, this standard the
viewpoint across repositories, and the contracts standard the viewpoint
of the seams. tehas-standard does not claim conformance to 42010.

## The rules

**A1. One owner for each piece of knowledge, across the system.** As R1
does inside a repository. A ticket's states, an event's name, a manifest's
fields, a model call's shape: each is decided in one repository, and every
other repository reads it from there. Two parts that need the same rule
ask its owner; neither keeps a copy.

*Patterns* ([patterns.md](patterns.md) §1): information hiding.

**A2. Every contract between programs is a schema in its owner's `api/`.**
Read by the others at a pinned release, never re-declared. Types in
another language are generated from it. Inside the owner the schema and
its types have one source and the other is generated and drift-tested,
in either direction ([std4/contracts.md](contracts.md) C2). The rules for contracts, and the
catalogue of the system's external APIs, are in
[std4/contracts.md](contracts.md).

*Patterns* ([patterns.md](patterns.md) §3): schema first; single source of truth.

**A3. Event names in the ports' words, not a supplier's.** An event says
what happened in our terms (`cycle.started`, `change.offered`,
`ticket.closed`), not how a supplier said it (no `pull_request.opened`).
An event has two sides: the `after` side notifies (nothing waits), the
`before` side of a few points is a gate (the act waits for an answer). A
listener names a point as `hook:<when>:<event>`; a gate holds when no
answer comes. Event APIs are described in AsyncAPI 3.0 ([std4/contracts.md](contracts.md) C2).

*Patterns* ([patterns.md](patterns.md) §2, §7): ubiquitous language; event notification and hooks.

**A4. A contract changes by parallel change, never on a flag day.** The
new term ships beside the old in a minor release, readers move, the old
term goes in the next major ([std4/contracts.md](contracts.md) C4). No release
of one part may require a simultaneous release of another. This binds the
public APIs; a private one MAY change in any release, with its readers
pinned to the versions they fit ([std4/contracts.md](contracts.md), Public and private).

*Patterns* ([patterns.md](patterns.md) §5): parallel change.

**A5. An end-to-end check that the released versions still fit.** The
released versions of the parts are run together before a release is
tagged, and the manifest of versions that work together is kept. A part's
release that breaks a seam is not tagged.

*Patterns* ([patterns.md](patterns.md) §6): end-to-end fit check.

**A6. A checklist each extension standard meets before it is tagged.**
Plugins, adapters and events each have their terms, guarantees, contracts,
host-side split and conformance checklist written before they enter a
tehas-standard tag ([std4/contracts.md](contracts.md) §4).

*Patterns* ([patterns.md](patterns.md) §7): microkernel.

**A7. One UI layer: the industry serves the pages, every other part offers
APIs.** Only the industry serves pages to people. The factory, an annex's
plant and every other part offer their features through external APIs
(commands and their `--json` objects, HTTP routes, events, MCP), and no
feature is reachable through a page alone. A part's screens reach people
as views it declares, an A2UI surface or a plugin view
([std4/plugins.md](plugins.md) §9), which the industry draws in its one
shell: the industry keeps the shell and the renderer, the part keeps its
views beside its API.

Outside this rule: the products a factory builds and their previews, the
code host's own pages, terminals (the CLI, a session over SSH), and a
static site of documentation.

A page a part served before it moved to v3 MAY stay until that part's
next major release. It takes no new features, and the seam it rests on
(the host bridge) is frozen ([std4/contracts.md](contracts.md) §2).

*Checked:* in review ([std4/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §9): micro frontends in one
application shell; islands architecture.

**A8. One program, one task; programs compose, never embed.** Each
program of the tehas system that a person or another program runs does
one task, said in one sentence at the top of its README and of its
`docs/contract.md`. A command that serves another task belongs to
another program. A program that needs another's task depends on it as
an independent part, in one of two ways:

- its released program, run through its external API (its commands and
  their `--json` objects, its routes), at the versions the caller states
  it fits; a caller refuses to run with another (fail closed,
  [std4/contracts.md](contracts.md) C7);
- a library its owner publishes for that use, as an external API of the
  owner under C1 to C3, at a pinned release.

A program never embeds another: no copied or vendored source, no
dependency by path or by an unpinned git reference on another
repository, no reading of another program's files, state or cache
(A1). When a task moves out of a program into one of its own, the old
command stays for the program's current major as a pointer that names
the new program, and goes in its next major (A4).

*Checked:* in review ([std4/repository.md](repository.md) §5); a
dependency on another repository is read in the build manifest
(`Cargo.toml`, `package.json`), where a path or an unpinned git
reference shows.

*Patterns* ([patterns.md](patterns.md) §7): the Unix philosophy; rule of
composition.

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
- [std4/contracts.md](contracts.md) and [std4/patterns.md](patterns.md) of this tag.
- Informative: ISO/IEC/IEEE 42010:2022, *Software, systems and enterprise: architecture description*, for its terms (§ Terms).

## What follows from them

- **Small cores.** The factory and the industry keep their core features;
  additions come as plugins or annexes, each through a documented external
  API. Code used by one plugin lives with that plugin; a service two
  plugins share stays in the host, and reaches them as a grant input read
  with `fs.read` or, where it must compute, as a host function.
- **The factory runs alone.** It never needs an industry, and its APIs
  never name one. An industry adds what many factories share. Alone, a
  factory is run through its CLI, its API and MCP; the pages are the
  industry's (A7).
- **An annex** (a plant and its plugin, ours) reaches factories only
  through the industry and the factory API, and shows only as a plugin,
  whose views the industry draws (A7).
- **A plugin** reaches its host only through the plugin host API
  ([std4/plugins.md](plugins.md)).
- **Suppliers sit behind ports.** The code host, the ticket tracker, the
  model server: each is a port with an adapter (R2), so a second supplier
  touches only adapter code.

## What stays out of this standard

The concrete map of one deployment of the tehas system (which part owns
which knowledge today, which private part reads which seam) is kept by its
owner, not here. Each program keeps the manual of its own implementation
and names the tehas-standard version it follows in
`.tehas/tehas.toml`.
