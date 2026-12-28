# Architecture standard std6

Part of tehas-standard std6. The coding standard's rules hold inside one
repository. These eleven rules carry the same ideas across repositories:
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
in either direction ([std6/contracts.md](contracts.md) C2). The rules for contracts, and the
catalogue of the system's external APIs, are in
[std6/contracts.md](contracts.md).

*Patterns* ([patterns.md](patterns.md) §3): schema first; single source of truth.

**A3. Event names in the ports' words, not a supplier's.** An event says
what happened in our terms (`cycle.started`, `change.offered`,
`ticket.closed`), not how a supplier said it (no `pull_request.opened`).
An event has two sides: the `after` side notifies (nothing waits), the
`before` side of a few points is a gate (the act waits for an answer). A
listener names a point as `hook:<when>:<event>`; a gate holds when no
answer comes. Event APIs are described in AsyncAPI 3.0 ([std6/contracts.md](contracts.md) C2).

*Patterns* ([patterns.md](patterns.md) §2, §7): ubiquitous language; event notification and hooks.

**A4. A contract changes by parallel change, never on a flag day.** The
new term ships beside the old in a minor release, readers move, the old
term goes in the next major ([std6/contracts.md](contracts.md) C4). No release
of one part may require a simultaneous release of another. This binds the
public APIs; a private one MAY change in any release, with its readers
pinned to the versions they fit ([std6/contracts.md](contracts.md), Public and private).

*Patterns* ([patterns.md](patterns.md) §5): parallel change.

**A5. An end-to-end check that the released versions still fit.** The
released versions of the parts are run together before a release is
tagged, and the manifest of versions that work together is kept. A part's
release that breaks a seam is not tagged.

*Patterns* ([patterns.md](patterns.md) §6): end-to-end fit check.

**A6. A checklist each extension standard meets before it is tagged.**
Plugins, adapters and events each have their terms, guarantees, contracts,
host-side split and conformance checklist written before they enter a
tehas-standard tag ([std6/contracts.md](contracts.md) §4).

*Patterns* ([patterns.md](patterns.md) §7): microkernel.

**A7. One UI layer: the industry's release serves the pages, every other
part offers APIs.** One program serves pages to people: the Interface's,
`industry-interface` (tehas-app/tehas-interface), shipped inside the
industry's release (owner, 2026-12-27). It asks the industry for all it
shows, and has no setting, secret or store of its own. Where this
standard says the industry serves a page, draws a view or keeps the
shell, it means the industry's release with that program in it. The
factory, an annex's plant and every other part offer their features through external APIs
(commands and their `--json` objects, HTTP routes, events, MCP), and no
feature is reachable through a page alone. A part's screens reach people
as views ([std6/views.md](views.md)), which the industry shows in its one
shell: the industry keeps the shell, the part keeps its views beside its
API.

What a part brings depends on what it is:

- **The factory, and any part that is no annex and no plugin,** declares
  `data` views and ships no page code.
- **An annex** brings web components that run in the page, or declares `data`
  views. An annex is our own code, approved whole, by its package's digest.
- **A plugin** brings HTML, data, a component in a sandboxed frame or the
  address of an app. Its code never runs in the page.

A `data` view is data, never code: a document checked against the view
schema the industry owns in its `api/` ([std6/contracts.md](contracts.md),
schema first), naming only components of the renderer's catalog. The
renderer draws each catalog component as one kit island under coding
rule R11, with a pure model under R13. The catalog holds for `data` views
alone. Each catalog component has an oracle scenario of the shell's
prototype (coding rule R15), run on the renderer, and each part's `data`
views are checked against the schema in the part's own CI.

Outside this rule: the products a factory builds and their previews, the
code host's own pages, terminals (the CLI, a session over SSH), and a
static site of documentation.

A page a part served before it moved to v3 MAY stay until that part's
next major release. It takes no new features, and the seam it rests on
(the host bridge) is frozen ([std6/contracts.md](contracts.md) §2).

*Checked:* in review ([std6/repository.md](repository.md) §5); the
industry's `oracle` job runs a scenario for each catalog component, a
part's CI validates its `data` views against the view schema, and the
checks of [std6/views.md](views.md) §14 hold the rest.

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
  [std6/contracts.md](contracts.md) C7);
- a library its owner publishes for that use, as an external API of the
  owner under C1 to C3, at a pinned release.

A program never embeds another: no copied or vendored source, no
dependency by path or by an unpinned git reference on another
repository, no reading of another program's files, state or cache
(A1). When a task moves out of a program into one of its own, the old
command stays for the program's current major as a pointer that names
the new program, and goes in its next major (A4).

*Checked:* in review ([std6/repository.md](repository.md) §5); a
dependency on another repository is read in the build manifest
(`Cargo.toml`, `package.json`), where a path or an unpinned git
reference shows.

*Patterns* ([patterns.md](patterns.md) §7): the Unix philosophy; rule of
composition.

**A9. One runtime port runs every confined one-shot.** A program that
starts a confined run it does not live in, a plugin's app, a cycle, a
worker's task, a factory's container, starts it through one port, never
by composing its own command line. The port has six step words:

- `start(class, image, argv, env, mounts, limits)` returns a run id;
- `confirm(run_id)` reads the started run back from the runtime and
  fails closed when reality differs from the request
  ([std6/contracts.md](contracts.md) C7);
- `poll(run_id)` reports state without assuming it;
- `kill(run_id)` stops it;
- `wipe(run_id)` removes its root, its network and its record;
- `owned_by(run_id)` answers who may act on it, and no one else.

A runtime answers the port as an adapter, and one conformance kit
checks every adapter against the same words. The factory's runner
commands and the bodyshop's task runtime are adapters of it, not
siblings of it; composing container arguments ad hoc beside the sandbox
code is what this retires.

*Checked:* in the conformance kit run against every adapter in CI; a
composed runtime command line shows in review as the pattern this rule
retires.

*Patterns* ([patterns.md](patterns.md) §1, §8): information hiding,
ports and adapters; sandboxing.

**A10. The classes are policy on the port, not mechanisms beside it.**
Every run belongs to one class, and the class fixes its policy: which
runtime may answer, what network it may reach, what it may mount, what
identity it holds. Four classes; adding one, or changing one's policy,
is a change to this standard.

- `plugin-app`: an image of ours, pinned by digest; read-only root,
  unprivileged uid, no capabilities, only the plugin's own mounts; no
  network, no model socket, no identity in the guest.
- `cycle`: repo code with its agent, `tehas dev`, a person's sandbox,
  test runners; an own-kernel microVM; network only through the swap
  gateway (A11); placeholders in the guest, never a real credential.
- `worker-task`: the bodyshop's tasks, on worker hosts untrusted in
  principle; confined on that host, a microVM where it has KVM and a
  gVisor-class runtime where it has none; network only through the
  swap gateway; placeholders only.
- `machine`: a program that lives, a factory, the industry, a plant,
  the swap gateway; one VM of the platform's own, its services to
  itself, its own identity.

A host that cannot meet a class's policy refuses the `start` with a
reason; it does not downgrade. One runtime family carries the design:
microVMs for the one-shots, the platform's own VM for machines; a
gVisor-class runtime only where a worker host has no KVM.

*Checked:* in the conformance kit: a class's policy as a checklist per
adapter, its refusal a named case.

*Patterns* ([patterns.md](patterns.md) §4, §8): fail closed; sandboxing.

**A11. A confined run reaches the network only through the swap
gateway.** A run of a class whose network is "only the swap gateway"
MUST get no route anywhere else: a deny-by-default allow-list,
refusals resolved on the address actually connected and never on a
client-supplied name, and no DNS rebinding around the list. The
gateway holds the real credentials and the guest holds placeholders.

- Substitution is into HTTPS request headers only, per allow-listed
  host. Bodies, URLs and query strings are never rewritten.
- A response containing a value the gateway injected MUST be rewritten
  back to its placeholder before the guest sees it.
- The gateway authenticates the run, not its host: a per-run identity
  minted at `start` through the port (A9) and retired at `kill` or
  `wipe`, carrying its budgets and its spend. A long-lived secret
  never sits in a guest, and a stolen placeholder buys nothing outside
  its run.
- Every decision the gateway makes is a log line naming the run, the
  host, the header and the outcome.

Flows that sign request bodies, or speak protocols the gateway cannot
terminate, stay outside the confined classes until an answer for them
exists; a `start` of such a flow under a confined class is refused.

*Checked:* in the gateway's own test suite, its refusals a named case
per escape tried (off-list address, rebinding name, body, response).

*Patterns* ([patterns.md](patterns.md) §3, §8): data at the edges;
sandboxing.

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
- [std6/contracts.md](contracts.md) and [std6/patterns.md](patterns.md) of this tag.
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
  ([std6/plugins.md](plugins.md)).
- **Suppliers sit behind ports.** The code host, the ticket tracker, the
  model server: each is a port with an adapter (R2), so a second supplier
  touches only adapter code.

## What stays out of this standard

The concrete map of one deployment of the tehas system (which part owns
which knowledge today, which private part reads which seam) is kept by its
owner, not here. Each program keeps the manual of its own implementation
and names the tehas-standard version it follows in
`.tehas/tehas.toml`.
