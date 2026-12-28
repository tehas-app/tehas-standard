# Plugin standard std6

Part of tehas-standard std6. The rules every plugin and every plugin host
meet. A manifest that follows this standard says `"plugin": 3`; a host
refuses a manifest number it does not know. tehas's own plugin
specification (2.0.0, "the operator") is the first host's implementation
of it; what is only that host's is in §12.

*Informative:* plugins are additional capability for the core, mostly UI
and integration glue, not an application platform.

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
- The WebAssembly Core Specification and the [Component Model](https://component-model.bytecodealliance.org/) with WIT, for the host API and modules.
- ECMAScript 2023, for drivers and views.
- [JSON Schema 2020-12](https://json-schema.org/draft/2020-12), for the manifest and every object a run exchanges.
- [SLSA v1.1](https://slsa.dev/spec/v1.1/), Build track, for the provenance of what a host trusts (§11).
- The [Agent Skills specification](https://agentskills.io/specification), for a skill's folder and its `SKILL.md` (§3c).
- The [minisign](https://jedisct1.github.io/minisign/) signature format, with its trusted comment, for an annex release's signatures (§11a).
- [std6/views.md](views.md), how a view gets onto a page, and [std6/coding.md](coding.md) and [std6/contracts.md](contracts.md) of this tag.

## 1. Terms

| Term | Meaning |
| --- | --- |
| a plugin | An addition to a host that the host vets, approves and runs with the grants it was given: a git repository pinned by commit, whose release package the host runs (§3a), or a sideloaded release package pinned by its digest (§3b), or a plugin embedded in an annex, pinned with it (§11). What a builder writes |
| a release package | The one archive a plugin's release carries: its manifest, `dist/` and skill files, built by the release workflow from the tagged commit (§3a). What a host runs. Its identity is its digest |
| a host | The program that pins, vets and runs plugins and serves their views. The factory is the host today. Under architecture rule A7 the industry's shell shows the views. In [std6/views.md](views.md) "host" is the program that serves the page |
| the operator | The host's service that runs plugins, each run in a fresh WebAssembly instance |
| a builder | Whoever writes and builds a plugin |
| an admin | The person who manages a host's plugins: pins, approves, grants, turns on |
| a grant | One capability a plugin may use on one host, given for one approved installation: a commit and its package digest, or a sideloaded package's digest, or, for an embedded annex plugin, the vouched annex release (§5, §11) |
| a tool | A function a plugin offers to the chats (`tool:<id>`), which a model calls. Never a name for a plugin |
| a module | An ES module (a file of `dist/`) or a WebAssembly module (`dist/wasm/<name>.wasm`). Never a name for a plugin |
| our own plugins | Plugins on the host's signed vetted list, annexes' plugins included, and embedded annex plugins, which need no entry of their own on the list (§11) |
| a blessed plugin | One of our own that the owner blesses, or an embedded annex plugin, blessed with its annex: trusted like the host's own code, the truth of its answers included (§11) |
| a trust level | `critical`, `standard` or `light`: how much testing a release of one of our own plugins needs before the audit signs its entry, set by a person (§11). It gives no grant and no blessing |
| an embedded annex plugin | A plugin whose items all sit in its own root `plugin/<name>/` under the top level `plugin/` folder of an annex, the same root in its repository and in its annex package; an annex carries one or more; installed, updated and removed only with the annex, never on its own (§11) |
| a vouching party | The program that checks an annex package against the annex's release key and vouches to a host for the embedded annex plugins it delivers (tehas: the industry) (§11) |
| a UI plugin | A plugin with a view (§9), embedded in an annex or not |
| a third-party plugin | Any other plugin |
| a sideloaded plugin | A third-party plugin an admin installs by uploading its release package, with no repository or release behind it on the host's side (§3b). Always shown as not verified |
| an adapter | The one implementation of a port for one outside system (coding standard R2). Delivered as a plugin, it is an adapter plugin (§2a) |
| an adapter plugin | A plugin of `kind: "adapter"`: an adapter the core calls on its own path, under §2a |
| a cycle plugin | A plugin of `kind: "cycle"`: code the host loads into the agent of a cycle, so the agent gains a feature, under §2b |
| an ordinary plugin | Any plugin that is not an adapter plugin or a cycle plugin |

A plugin reaches a host in one of two ways, or, embedded in an annex,
with its annex. What the host records and approves, and when it asks
again, follow from the way (guarantee 2, §3a, §3b, §5, §11):

| Installation | What the host records and approves | When a new approval is needed |
| --- | --- | --- |
| From a release (§3a) | The git URL, the full commit, the release package's digest and the grants given. The host runs only that digest | Before a new commit runs; until then the last approved commit keeps running |
| Sideloaded (§3b) | The uploaded package's digest and the grants given, marked not verified | A new version is a new upload and a new approval |
| Embedded in an annex (§11) | The annex release the vouching party vouched for, and the embedded plugins it delivered; no grant is recorded apart, as the plugin holds every grant its kind may ask | With the annex: a new annex release is vouched again, and turning the annex off or removing it removes the plugin |

## 2. The guarantees

A host gives every ordinary plugin, and every person on the host, these.
An adapter plugin keeps them except where §2a says otherwise, a cycle
plugin except where §2b says otherwise, an embedded annex plugin except
where §11 says otherwise.

1. **Off unless asked.** With plugins off, nothing is fetched, vetted or
   run, and nothing of plugins shows.
2. **Pinned and vetted.** A plugin is a git URL, a full commit and the
   release of that commit, on its own schedule: a plugin is on no host
   release. The host runs exactly the release package that was approved,
   by its digest (§3a), never a `dist/` from the repository's tree. A
   sideloaded plugin (§3b) is pinned by its digest alone. A new
   commit runs only once it is approved; the last approved commit keeps
   running meanwhile.
3. **Fail closed.** A malformed plugin setting stops the settings load. A
   manifest or `dist/` that breaks a rule makes that plugin refused, and
   nothing of it runs.
4. **A refused or unreachable plugin is skipped, not fatal.** The host
   carries on with the rest and says why.
5. **Outside the work.** A plugin never runs inside a cycle, and a cycle is
   given nothing new because a plugin is on.
6. **Nothing without a grant.** Each grant opens one group of host
   functions; a call no grant covers is refused before any work is done.
7. **Signed in, always.** Every address of a plugin is behind the host's
   sign-in, except a view's files, which are public bytes (§9). A view
   loads nothing from another site itself: it reaches one only through the
   host, under `net:`, over its port (§14). A `frame` view is the one
   exception: it shows an app from the one address an admin approved
   ([std6/views.md](views.md) §7). (How a host signs a person in
   is its own.)
8. **Writes only through the host.** A plugin never writes to the product,
   the code host or the host's store; the host writes what a run returns.
   A plugin writes only its own `/out`, and `/state` with `keep` (§6). An
   adapter plugin carries out the core's writes, and only those (§2a).
9. **Approval stays a person's.** A plugin never approves or merges the
   host's work and never removes a person's approval; there is no merge
   grant.
10. **No answer means hold.** A gate or phase that gets no answer, because
   the run failed or the operator is down, holds the act, whatever its
   policy. A person can always lift a hold.
11. **Contained.** A run's failure is that run's. The host's own code never
    runs plugin code, and a plugin can't crash or starve the host.
12. **Removable.** A plugin taken out loses its view, state and schedule at
    the next update. Its run history stays.
13. **Any licence**, closed source included.

Guarantees 1 to 8, 12 and 13 carry tehas's 1.x plugin guarantees into
this version, as plugin spec 2.0.0 reshapes them. 9 is tehas's hard rule 5, which plugin spec 2.0.0 keeps. 10
and 11 are plugin spec 2.0.0's (its decisions 30 and 32).

*Checked:* a host's tests show each guarantee on a running host: plugins
off fetch nothing, an unapproved commit does not run, a malformed setting
stops the load, a refused plugin is skipped, an ungranted call is refused,
a gate with no answer holds. Its spec names the test of each.

*Patterns* ([patterns.md](patterns.md) §3, §4, §7, §8): fail closed, timeouts and bulkheads, microkernel,
capabilities and least authority, vet the artifact you run.

## 2a. Adapter plugins

An adapter plugin is how the core reaches an outside system (a code host,
say) when that adapter ships as a plugin and not inside the host. It is
the core's own code, delivered apart.

- **Blessed only.** An adapter plugin exists only in a blessed plugin
  (§11). A host refuses any other plugin of `kind: "adapter"`.
- **Called, never acting.** It runs on the host's path only when the core
  calls it through the port, and does only what that call asks. It has no
  schedule, hook, view, tool or gate of its own, and never decides to
  write.
- **Not under the plugins switch.** Turning plugins off (guarantee 1)
  leaves adapter plugins running, so the host still reaches its outside
  systems. Guarantee 1 binds ordinary plugins. An adapter plugin embedded
  in an annex is under the switch (§11): with plugins off it does not
  run, and its port fails as a refused adapter's does (below).
- **Inside the work, as the core's hands.** Guarantee 5 binds ordinary
  plugins: an adapter plugin runs inside a cycle when the core calls it.
  Guarantee 8 binds ordinary plugins: an adapter plugin carries out the
  core's writes to its outside system, and only those.
- **Approval stays a person's** (guarantee 9) holds for adapter plugins
  too. A merge is the core's rule, behind a person's gate, and no plugin,
  adapter or not, has a merge grant.
- **Its one way out** is `http.request` (§6), to the origins its manifest
  and its vetted entry both list; for an adapter plugin embedded in an
  annex, the origins its own manifest lists, which the vouched digest
  covers (§11), in place of a vetted entry. The host holds the
  credential; it never enters the engine. Each origin says whether the
  credential may go to it
  (`credential: true` or `false`); the host never sends it to one that
  says `false`, nor on a redirect to one.
- **Destinations: exact in the manifest, narrowed on the host.** See §6.
- **Its routes are vetted.** An adapter plugin's vetted entry carries a
  route table: for each port method, its routes and the credential kind
  allowed. An adapter plugin embedded in an annex carries its route table
  in its own manifest, which the vouched digest covers (§4, §11), in
  place of a vetted entry. A route is an HTTP method and a path
  template, or a persisted GraphQL operation: its name and the sha256 of
  its exact document. The
  host refuses a request that is not in the routes of the port call in
  flight.
  - For GraphQL the adapter sends an operation's name and its variables,
    never a document; the host sends the vetted document (an embedded
    adapter plugin's documents come from its root in the vouched
    package, covered by its package digest, §11, each checked against
    its route's hash). A mutation is
    only in a write method's routes.
  - The target the port call names (a repository, say) is filled in by the
    host, never by the adapter.
  - The credential the host attaches SHOULD be narrowed to what the port
    call needs, where the outside system allows it (its permissions and
    the one target).
- **The credential port.** An adapter plugin MAY implement a credential
  port: the credential calls of its outside system, what its account is
  and what it may do, a token for one target at a time, a person's
  sign-in, and the making of new long-lived credentials, as exports of
  the adapter world. Each export takes no argument: the host fills every
  value into the vetted routes of the call. The port is asked the way
  `http` is (§5): its ask in the manifest and its grant in the vetted
  entry go together, and a credential route without one of the two is
  refused at load. An adapter with no credential routes answers the port
  refused.
- **No function returns a signature.** No host import takes bytes and
  returns a signature, and no host function hands the plugin a key, an
  assertion, a client secret or a token. The one host function that signs
  is `http.request` (§6): asked on a route whose credential the vetted
  entry marks for signing, the host signs the request as it sends it.
  Nothing the plugin can ask takes bytes to sign, so the plugin holds no
  signing oracle.
- **The plugin never holds key material.** A key, an assertion, a client
  secret or a token never enters the engine: not in an argument, not in a
  return, not in an answer the plugin reads. Where an answer carries a
  secret, the host takes it out before the plugin sees the answer and
  gives it to the caller beside the plugin's own result. The making of
  new long-lived credentials keeps the rule: the plugin never holds the
  new key.
- **The host renders, attaches and takes out.** On a route that carries a
  credential, the host renders the path and the body from the vetted
  route, attaches the route's credential, sends the request, takes the
  secrets out of the answer, and shows the plugin only what is left. A
  route that takes a secret names the members of the answer the plugin
  may see; the rest is gone. Where the host sends through an upstream
  (§14), the upstream does these, as the last trusted program of the
  system to hold the request before it leaves; on that road the host
  itself sees no key, assertion, secret or token either.
- **A release may ship a default entry.** Guarantee 2's "on no host
  release" binds ordinary plugins. A host release may ship a default
  vetted-list entry for our own adapter plugin, so a host that has chosen
  no adapter runs that entry. It is an entry like any other: signed, a
  full commit, its package digest (§3a), its origins and routes. It is not a pin
  in the release's code. Being blessed, it changes only with a release's
  default entry or an admin's pin, never because a newer signed entry
  appears.
- **Its own world.** An adapter plugin implements the host's adapter world
  (tehas: `tehas:adapter`), made from the host's port types: the ports as
  exports; `http.request`, `log` and the host state the ports need as
  imports. It has no files, git, model, sockets, environment or arguments.
- **JavaScript or one component.** An adapter plugin is either JavaScript in
  the engine, like any plugin, or one WebAssembly component built from
  Rust that implements the adapter world itself (§8).
- **Refused or unreachable is the port's failure.** Guarantee 4 binds
  ordinary plugins: an adapter plugin that is refused or down fails the
  core's call as an adapter does (coding standard R6), never skipped in
  silence.
- Pinned and vetted (2), fail closed (3), contained (11) and the
  hardening of §14 hold in full.

*Checked:* the host refuses `kind: "adapter"` from a plugin that is not
blessed; its request gate refuses a request outside the routes of the port
call in flight, and its tests show both. The component's imports are listed
from the binary at vetting. For the credential port the tests show no host
import that takes bytes and returns a signature, a credential export that
takes no argument, and a secret of an answer taken out by the host before
the plugin sees it while it reaches the caller; a manifest that asks the
port without a credential route, or names one without the ask, is refused
at load.

*Patterns* ([patterns.md](patterns.md) §2, §8): ports and adapters, anti-corruption layer, capabilities
and least authority.

## 2b. Cycle plugins

A cycle plugin adds a feature to the agent that works a cycle: a check on
each file the agent writes, say, or a feature the agent's own release does
not have yet. The host loads it into that agent, inside the cycle, and
nowhere else.

- **Blessed only.** A cycle plugin exists only in a blessed plugin (§11).
  Code inside the agent's process cannot be fenced by grants, so it is
  trusted like the host's own. A host refuses any other plugin of
  `kind: "cycle"`.
- **Inside the cycle, by the admin's choice or with its annex.**
  Guarantee 5 binds ordinary plugins: a cycle plugin runs inside a cycle.
  A cycle is given a cycle
  plugin only when an admin turned it on for that host, or when the host
  runs a release's default entry for it (below), or when it is embedded
  in an annex that is on: turning the annex on turns it on, with no admin
  step, still only for roles that do not review (below, §11); never
  because some other plugin is on.
- **Under the plugins switch.** Guarantee 1 holds: with plugins off, no
  cycle plugin is fetched or loaded, and a cycle runs as it would without
  them.
- **Contained by the cycle.** Guarantee 11 holds: the host's own processes
  never load it. It runs in the cycle's sandbox, as the cycle's user, under
  the cycle's limits, network rules and credential, and gets nothing the
  cycle does not already have. Its failure is that cycle's.
- **No host API, no grants.** It does not run in the operator and imports
  nothing of the host's worlds (§6). It asks only `cycle:<role>`, once for
  each role of the agent it is loaded into (§5); the roles are the host's,
  listed in its spec. It has no view, schedule, hook, tool, gate or model
  budget of its own.
- **Writes only as the cycle does.** Guarantee 8 binds ordinary plugins:
  a cycle plugin acts through the agent, so what it changes is the cycle's
  work, under every rule the cycle's work is under, the cycle's review and
  gate included.
- **Approval stays a person's** (guarantee 9) holds: a cycle plugin never
  approves or merges, and gives the agent no way to.
- **Never in a role that reviews.** A host never loads a cycle plugin into
  a role that reviews or judges the cycle's work, whatever its manifest
  asks: a plugin inside the agent can bend the agent's output, and the
  review is what checks that output. A host's spec names which of its
  roles review, and refuses `cycle:<role>` for them.
- **Named in the cycle's record.** The record of every cycle names each
  cycle plugin it loaded, by repository and commit, and each one it
  skipped, with why.
- **The host's settings win over the product's.** A product's own
  configuration for a cycle plugin cannot turn on, for that plugin, what
  the host has off: installs, project-local binaries and network access
  keep the host's setting for a cycle plugin whatever the product's file
  asks. The host's spec names these switches (§12).
- **Fetched before, never during.** The host puts `dist/agent/` from the
  pinned release package (an embedded one: from its root in the
  vouched annex package, §11) in the cycle's sandbox, read only, before
  the cycle starts. Nothing of a cycle plugin is downloaded while the
  cycle runs. The tools it calls
  (language servers, linters) come from the host's sandbox, never from the
  plugin's own downloads.
- **Refused or unreachable is skipped, and said.** Guarantee 4 holds: the
  cycle runs without it, and the cycle's record names the plugin and why.
- **A release may ship a default entry.** As for adapter plugins (§2a),
  guarantee 2's "on no host release" binds ordinary plugins: a host release
  may ship a default vetted-list entry for our own cycle plugin, which an
  admin can turn off. Being blessed, it changes only with a release's
  default entry or an admin's pin.
- Pinned and vetted (2), fail closed (3), removable (12) and
  the hardening of §14 that applies to it hold in full.

*Checked:* the host refuses `kind: "cycle"` from a plugin that is not
blessed, and `cycle:<role>` for a role that reviews; its tests show a cycle
with plugins off loads none, a cycle loads only the cycle plugins turned on
for its roles, a cycle with a refused cycle plugin runs without it and
records why, and a product's own config turns on neither installs,
project-local binaries nor network for a cycle plugin the host has off.
Vetting's tests show a package refused on a registry-hash mismatch, on a
provenance that does not verify where one is published, and on an advisory
that flags a pinned package.

*Patterns* ([patterns.md](patterns.md) §7, §8): microkernel, capabilities and least authority,
vet the artifact you run.

## 3. Layout, and who builds

```
tehas-plugin.json   the manifest; its paths point into dist/
src/                source: .ts, .tsx, .jsx, .js, tests, each module's source
dist/               built, never tracked; shipped in the release package (§3a)
dist/driver/        deployable driver JS; main.js exports run(ctx)
dist/view/          deployable view JS, HTML and CSS
dist/view/wasm/     WebAssembly modules the view runs in the browser
dist/vendor/<lib>/  verified third-party libraries
dist/wasm/          WebAssembly modules the driver runs
dist/test/          built tests
dist/agent/         a cycle plugin's package, as the agent loads it (§2b)
skills/<name>/      one skill each, in the Agent Skills format (§3c)
```

- **Builds are the builder's tools, run by the release workflow.** The
  builder picks the tools and names one build command in the repository
  (the template's `bin/build`). The plugin's release workflow runs it on
  the tagged commit and packs the result (§3a). The host ships no build
  command and transforms nothing.
- **`dist/` is never tracked.** A commit whose tree holds `dist/` is
  refused at vetting. The builder builds `dist/` locally to test and run
  the simulator; it is ignored, not committed.
- **The host deploys the release package and nothing else.** It never
  builds, and never reads `dist/` from the repository's tree.
- **`src/` is for people.** It holds the source of all the plugin's own
  code, each WebAssembly module's source and build recipe included, so
  the package rebuilds from it (§3a, §8).
- **Types** come from the host: `tehas.d.ts`, generated from the host API
  (§6), and the kit's `kit.d.ts` and `solid.d.ts`.

*Checked:* the host's checks of §7 run on the package's `dist/` only;
the audit refuses a tracked `dist/` and rebuilds the package from the
tagged commit (§3a).

*Patterns* ([patterns.md](patterns.md) §8): vet the artifact you run.

## 3a. The release package

A plugin ships as one archive attached to a release of its repository.
The release workflow builds it once, from the tagged commit; every host
runs those bytes and no others.

- **One release, one package.** A plugin's release is a tag on its
  protected default branch and a release of that tag on its code host. The
  release carries exactly one asset named `<name>-<tag>.plugin.tgz`
  (`<name>` the manifest's), the release package.
- **Built by the release workflow, on a hosted build platform.** The
  workflow checks out the tagged commit, runs the repository's one build
  command with the toolchains the repository pins, offline from its
  locked and vendored dependencies, and packs the result. Nothing built
  on a person's machine is attached. The release workflow is a gate file
  (repository conventions §8).
- **Provenance.** The workflow publishes SLSA v1.1 Build Level 2
  provenance or better for the package, naming the repository, the
  tagged commit, the workflow and the package's sha256 (on GitHub: an
  artifact attestation). MUST for our own plugins; SHOULD for a
  third-party plugin, whose approver is shown whether it has one.
- **Our own plugins are open source when they ship.** Each of our own
  plugin repositories is made public, under an open source licence, before
  its first package goes on the vetted list (owner, 2026-12-04), so its
  source is readable and its package attested. Until then it is not on the
  list; it is tested by sideloading (§3b), marked not verified. An
  embedded annex plugin's source is its annex's repository, so for one
  this rule binds the annex's repository: it is open source before the
  first annex release whose package carries a plugin is vouched for
  (§11).
- **What it holds.** At its root: `tehas-plugin.json`, `dist/` whole,
  `skills/` when the manifest names skill files, and the index
  `tehas-package.sha256`. Nothing else: no `src/`, no tests' sources, no
  prototype or its oracle, no `.git`, no lockfiles. A prototype and its
  oracle live in the repository only (§9).
- **The index.** `tehas-package.sha256` lists every other file in the
  package, one line each, `<sha256 in lower-case hex>  <path>` (two
  spaces, the `sha256sum` format), sorted by path as bytes, each path
  once, ending with a newline. No file of the package is missing from
  it, and nothing in it is missing from the package.
- **The package digest** is the sha256 of the index file. It is what a
  vetted entry, an admin's approval and a default entry name. It is
  independent of how the archive was compressed, so a package and its
  rebuild compare by digest, not by archive bytes.
- **The archive.** A POSIX tar archive (ustar, or pax for long paths)
  compressed with gzip (RFC 1952), and the host refuses one that breaks
  any of these: every entry a regular file or a directory (no symbolic
  or hard link, no device, no FIFO); paths in UTF-8, relative, with `/`
  and no `.` or `..` segment, no leading `/`, no `\`, no two the same;
  one gzip member; the entry count and the unpacked size under the
  host's caps. Owners, modes and times in the archive mean nothing: the
  host writes every file read only. The builder SHOULD write it
  reproducibly (entries sorted, times, owner and group 0, mode 0644 or
  0755, a gzip header with no name and time 0).
- **It agrees with its commit.** The package's `tehas-plugin.json` and
  skill files are byte for byte those of the tagged commit. A mismatch is
  refused. This item does not bind an embedded annex plugin, whose
  manifest the annex's release workflow writes `repo_id` and `commit`
  into: a host reads that manifest byte for byte as it sits in the
  vouched package (§11).
- **It rebuilds from source.** The audit (§11) rebuilds the package from
  the tagged commit with the same command and pinned toolchains, offline,
  and compares the two digests: "rebuilt from source: matches" or "binary
  only". Our own plugins must match, the JavaScript, HTML and CSS as much
  as the modules, so their builds are reproducible. For a third-party
  plugin the approver decides whether "binary only" is acceptable.
- **The host fetches by pin and checks by digest.** For a pin (git URL,
  full commit), the host finds the release whose tag points at that
  commit, downloads its package, and refuses it unless its index matches
  its files and its digest equals the one approved. It caches the package
  by digest. A tag moved to another commit, or a package replaced on the
  release, changes nothing a host runs: the approved digest no longer
  matches, and the plugin is refused until a new one is approved.

*Informative:* a gzipped tar was chosen because every platform and
language reads it without extra tools, as npm packages and Rust crates
are shipped; xz was weighed and not taken, since packages are small and
gzip needs less memory and time to read. The index gives the package an
identity that does not depend on an archiver's or a compressor's
bytes. The rule exists so that what a host runs is known to be compiled
from the source at one commit, by a build anyone can repeat, and so that
built code stays out of the repository's history.

*Checked:* the host's tests show a package refused for each archive rule,
for an index that does not match its files, for a digest that differs from
the approved one, for a manifest that differs from the tagged commit's,
and for a pin whose commit has no release. The audit's tests show a
tracked `dist/` refused and a rebuild that differs reported as "binary
only". A plugin repository's release workflow builds, packs and attests
in one job.

*Patterns* ([patterns.md](patterns.md) §8): vet the artifact you run.

## 3b. Sideloading

A third-party plugin need not live on a code host the host can reach. An
admin MAY sideload it: upload a release package (§3a) to the host, which
checks it and runs it, always marked as not verified.

- **Only a conforming package.** The upload is a `.plugin.tgz` that meets
  every rule of §3a that the package itself carries: the archive, the
  index, the layout, the size caps. Then every check of §7 and §8 on its
  `dist/`, and the manifest's schema (§4). A package that fails any of
  them is refused, and nothing of it is kept but the refusal.
  A skill follows §3c.
- **Who checks it.** The host that will run it: the factory, or the
  industry for the factories it serves, which checks the package once and
  hands the factories the same bytes. Each factory still checks the
  digest before it runs them.
- **Pinned by digest.** A sideloaded plugin is the package digest the
  admin approved. A new version is a new upload and a new approval; there
  is no update from anywhere else.
- **Not verified, and said so.** A sideloaded plugin has no commit, no
  source the host can read, no rebuild and no provenance, so nothing ties
  it to any source. The host says so wherever the plugin appears: in the
  admin's approval, which names the digest, the grants and "not verified:
  sideloaded, no source, no rebuild, no provenance"; in the plugin list;
  and on each of its views, with a mark the plugin cannot draw over or
  hide (the host draws it outside the view's frame). The mark stays for as
  long as the plugin is installed.
- **Third-party trust only.** A sideloaded plugin is never on the vetted
  list, never blessed, and never an adapter plugin or a cycle plugin; a
  manifest of `kind` `adapter` or `cycle` is refused. Every grant is the
  admin's to give (§5), each one shown with the not-verified mark. A host
  MAY turn sideloading off; it is off unless the admin turns it on.
- **Over MCP, for testing.** A host MAY take the upload over its MCP
  server too, so an agent building a plugin can test it, under the
  caller's own sign-in, which must be an admin's.
  - By default an MCP upload is checked only. The host answers with the
    digest and every finding of the checks above, and installs nothing.
  - Installing over MCP needs its own setting, off unless an admin turns
    it on in the host's own interface, never over MCP. The admin also sets
    there the most grants an MCP install may hold. An MCP install asks for
    no grant beyond them; one that does is refused, not held.
  - A plugin installed over MCP carries the not-verified mark and says it
    came over MCP, and by whose sign-in.
- **Every guarantee holds.** Guarantees 1 and 3 to 13 hold as for any
  plugin; guarantee 2 holds by digest.

*Informative:* sideloading is the hatch for a plugin built where the host
cannot follow, an internal repository on another code host or a vendor
that ships only the package. Verification needs a source and a build the
host can repeat; without them the host can still check that the package
is well formed and safe to contain, and the person decides with the mark
in front of them.

*Checked:* the host's tests show a sideload refused for each package
rule, for each §7 and §8 check, for `kind` `adapter` or `cycle`, and when
sideloading is off; an MCP upload that only checks, an MCP install refused
while its setting is off and when it asks beyond the admin's grants; and the not-verified mark on the approval, the list
and a view, drawn outside the view's frame.

*Patterns* ([patterns.md](patterns.md) §3, §8): fail closed; vet the artifact you run.

## 3c. Skill files

A skill is instructions an agent loads when a task calls for it, with
the files those instructions use. A plugin MAY carry skills, an
embedded annex plugin included. Each one is a folder in the Agent
Skills format, under `skills/` at the plugin's root.

```
skills/<name>/              one skill; <name> is its name
skills/<name>/SKILL.md      the skill: frontmatter, then instructions in Markdown
skills/<name>/references/   further Markdown the skill reads when it needs it
skills/<name>/assets/       templates, data and images the skill uses
skills/<name>/scripts/      the skill's scripts (below; blessed plugins only)
src/skills/<name>/          tests of the skill's scripts; never shipped
```

- **One folder, one skill.** Each skill is the folder `skills/<name>/`,
  and its root holds `SKILL.md`. A folder holds no skill inside it. The
  manifest names each skill by its folder (§4); a host refuses a package
  with a skill folder the manifest does not name, or a named one it
  lacks.
- **The format is Agent Skills.** `SKILL.md` begins with YAML
  frontmatter that meets the Agent Skills specification: `name` and
  `description` present, `name` equal to the folder's name. A host
  refuses a skill whose frontmatter fails the specification. Skill names
  are unique in a package.
- **Only these items.** A skill's folder holds `SKILL.md` and the
  folders `references/`, `assets/` and `scripts/`, each only when used,
  and nothing else. Every file is UTF-8 text except images in `assets/`.
  No file anywhere in a skill is a native executable, a WebAssembly
  module or an archive.
- **Self-contained.** A skill reaches only its own files, by paths
  relative to its folder. A relative link or path in `SKILL.md` or
  `references/` that leaves the folder is refused. A skill names a host
  function or an outside system only through one of its plugin's tools
  (`tool:<id>`).
- **Scripts only in a blessed plugin.** An agent runs a skill's scripts
  in its own process and sandbox, where grants cannot fence them, as
  §2b says of a cycle plugin. So `scripts/` exists only in a blessed
  plugin (§11), and a host refuses any other plugin with a skill that
  holds one. An ordinary plugin's skill that needs code calls one of
  its plugin's tools, which run in the operator under its grants.
- **Scripts are Python or Shell.** As coding standard R12 sets out:
  Python for a script with logic, `.py`, on Python 3.11 or later, using
  only its standard library; Shell for a script that holds no logic a
  test needs, `.sh`, its shell named in its first line. No other
  language. Each script is type-checked in the plugin's `types` job,
  Python with `mypy --strict` and Shell with `shellcheck`, and its tests
  sit in `src/skills/<name>/`, out of the package.
- **Heavy work is the plugin's own code.** Work too heavy for a script,
  in Rust say, is a WebAssembly module of the plugin (§8), its source in
  `src/`, behind one of its tools, which the skill calls. Never a binary
  in the skill.
- **A script installs nothing.** It downloads nothing and installs
  nothing when it runs: what the agent runs is what was vetted, as for
  `dist/agent/` (§7). It runs in the sandbox of the agent that loaded
  the skill, with that agent's user, limits, network rules and
  credential, and gets nothing that agent does not already have. Its
  failure is that agent's run's.
- **Skills ship in plugins.** A skill for working with a part of the
  tehas system SHOULD ship in a plugin of that part, not in a
  repository of its own, so it is vetted, pinned and removed with the
  code it describes.
- **An annex's agent items are in its embedded plugin.** Everything an
  annex adds to an agent, its skills and any package an agent loads
  (§2b), sits in an embedded plugin (§11), never at the annex's top
  level. An annex carries skills only that way, each skill at
  `plugin/<name>/skills/<skill>/` in its repository and its annex
  package, and has no `skills/` of its own at its top level: the
  vouching party refuses an annex package that holds one. The
  plugin's `package_sha256` in the vouched set covers its skills (§11),
  and they are installed, updated and removed with the annex. An
  embedded plugin is blessed, so its skills MAY hold `scripts/`. An
  annex whose plant agents work with SHOULD carry an embedded plugin
  with the skills for that work.
- **Where a skill goes.** An ordinary plugin's skills go only to the
  agents its tools are offered to, never into a cycle (guarantee 5). A
  cycle plugin's skills go to the agent it is loaded into, for the
  roles it asks (§2b). Which agents those are, and how a host tells
  apart two plugins' skills of one name, are the host's (§12).

*Informative:* this section fixes what a host can check, the layout,
the format, the scripts' languages and where they run. How a skill is
written, its wording, its length, when it should trigger and how it
splits into references, is the builder's, like the rest of a
repository's style. The Agent Skills format is the one agents already
load, so a skill written for a plugin is a skill anywhere.
An annex and its plugin always go together: the annex `foobar` does
not ship a plugin `foobar` beside it, it embeds it at `plugin/foobar/`,
and the skills for working with `foobar` sit at
`plugin/foobar/skills/`.

*Checked:* by the host's check of the package at vetting and before
every deploy (tehas: `tehas plugin check`), on a sideloaded package too
(§3b). The host's tests show a package refused for a skill the manifest
does not name, a named skill missing, frontmatter that fails the
specification, a `name` that differs from its folder, an item outside
the four, a binary file, a path that leaves the folder, `scripts/` in a
plugin that is not blessed, a script in another language, and a Python
script that imports a module outside the standard library. The
plugin's `types` job checks each script as R12 says.

*Patterns* ([patterns.md](patterns.md) §3, §8): parse, don't validate;
fail closed; capabilities and least authority; vet the artifact you run.

## 4. The manifest

- One JSON file, `tehas-plugin.json`, under a closed schema the host
  publishes in its `api/`: an unknown field is refused. A size cap holds.
- `"plugin": 3`. A host refuses a number it does not know. It MAY go on
  reading number 2 ([std6/views.md](views.md) §3).
- The exact keys are the host's schema's; this list is what every host's
  manifest names.
- It names: the plugin's `name`, `label` and `kind` (`adapter` for an
  adapter plugin, §2a; `cycle` for a cycle plugin, §2b; other kinds are
  the host's); the revision of the
  host's spec it was built against (`spec`), which its tags state; the
  `runtime` (`"starlingmonkey"`, the engine, the only value for an
  ordinary plugin with this version; `"component"` for an adapter plugin
  built as one component, §8; none for a cycle plugin, which names
  instead the `agent` it is loaded into and its entry under `dist/agent/`,
  the values the host's, §12); the `timeout` of a run; what it `asks`;
  its views, each with its `method`, what it `reads` and what it `acts`
  on ([std6/views.md](views.md) §3, §8); the named `actions` a view may press, each with a JSON
  Schema for its arguments; its skills, each by its folder under
  `skills/` (§3c), the folder written `skills/<name>`, the path the host
  schema's pattern takes; each
  WebAssembly module by name, the driver's apart from the view's, with an
  optional source path and build recipe; each vendor library with its
  version, upstream and per-file hashes; for a plugin that asks `http` or
  `net:`, the `origins` it may reach (§6), each with its `methods`, its
  body policy and whether the credential may go to it;
  the `solid-js` version its compiled view expects; its schedules
  (`every:`, `clock:`); its hook points.
- An embedded annex plugin's manifest (§11) also names the fields
  below. A host refuses at the read a manifest outside an annex package
  that names `requires.annex`, `repo_id` or `commit`:
  - `requires.annex`, a map with exactly one key: its annex's name
    (§11) to that annex's release, the `<major>.<minor>` of its release
    tag (§11, `annex_release`). It sits under `requires`
    beside any part requirement the host's schema puts there;
  - `repo_id`, the immutable id of the repository the plugin was built
    from, and `commit`, the commit it was built from (40 hex), both
    optional in the schema and present in an embedded annex plugin's
    manifest inside the annex package, written there by the annex's
    release workflow;
  - for an adapter plugin, its route table (§2a), which a vetted entry
    carries for any other adapter plugin.
- **Not yet in the manifest:** its licence. Guarantee 13 holds (any
  licence), but no host's schema has the field yet, so a manifest does
  not carry it until one does.
- An endpoint plugin (a model provider) is a manifest only: id, API shape
  (`openai-completions` or `anthropic-messages`) and models. Its address
  comes from the host's or the industry's settings, never from the
  plugin. It has no code, so the rules on `src/`, `dist/`, modules and
  tests (§3, §7, §8 and those items of §13) do not apply to it; the rest
  do.

*Checked:* the host's closed schema in its `api/` refuses a manifest that
does not fit, and an unknown `"plugin"` number.

*Patterns* ([patterns.md](patterns.md) §3): parse, don't validate; schema first; fail closed.

## 5. Capabilities and grants

- A plugin **asks** by name in `asks`; a grant gives a value only on a
  host. Names are `name` or `name:<value>`. A host refuses a name it does
  not know.
- The common names: input grants (`product`, `history`, `files`,
  `cycles`, `issues`, `pages`, `live:<feed>`, `feed:<feed>`,
  `industry:logs`); `keep` (a
  private `/state`); `model:<tokens>` (a token budget per run), with
  `model:images`; `view`, `menu`, `action:<id>`; `every:<interval>` and
  `clock:<when>`; `hook:<when>:<event>`; `tool:<id>`; `record`;
  `issue:draft`; `net:`, a plugin's network on either side, through the
  host only (§6, §14); `viewer:login`, the one piece of a person's data a host
  gives a view: the login of the person who pressed, taken from that
  press's own session, never from the message; a run that holds it can't
  keep it, record it, file issues or call the model; `http`, for an adapter
  plugin only (§2a), refused to any other; `cycle:<role>`, for a cycle
  plugin only (§2b), refused to any other; `device:<feature>`, one
  browser device or powerful feature for a view, and `stream:<source>`, a
  live stream, both for a vetted plugin's `component` view only
  ([std6/views.md](views.md) §9, §14 here). A host may add its
  own; it lists them in its spec.
- **Grants an admin gives by hand.** Turning a plugin on, an embedded
  annex plugin excepted (below), never gives a grant that holds or acts
  on a person's path:
  - `hook:before:<event>=<policy>` (a gate; a gate grant with no policy is
    refused);
  - `phase:<id>` (policy `pass` or `hold`);
  - `answer:<kind>` (one plugin per kind; a person's answer always wins;
    an embedded annex plugin's clash over a kind, §11);
  - `device:<feature>` and `stream:<source>`, for a view of a plugin on the
    vetted list only ([std6/views.md](views.md) §9; the browser still asks
    the person for a device, §14);
  - `cycle:<role>` (a release's default entry for our own cycle plugin
    and an embedded cycle plugin excepted, §2b).

  A review lists them apart, as "needs your grant".
- **Our own plugins:** turning one on gives the grants of its vetted entry,
  less those above. A later commit that asks for more waits for the admin;
  the host keeps running the last commit that fits.
- **Third-party plugins:** the admin gives each grant.
- **Embedded annex plugins:** every grant its kind may ask, those an admin
  otherwise gives by hand included, with the annex and with no admin
  grant (§11).

*Checked:* the host refuses a name it does not know; its tests show that
turning a plugin on gives none of the grants an admin gives by hand,
except to an embedded annex plugin (§11), and that a commit asking for
more keeps the last commit that fits running.

*Patterns* ([patterns.md](patterns.md) §8): capabilities and least authority.

## 6. The host API

- **One interface, written once in WIT** as the world `tehas:plugin`, in the
  host's `api/`; an adapter plugin's is the host's adapter world (§2a),
  written the same way. The host's side and `tehas.d.ts` are generated from it, so
  the types a builder sees can't drift from what the host provides. No
  `u64`: sizes, counts and times are `u32` or `f64`.
- **The functions** and the grant each needs:

  | Function | Grant |
  | --- | --- |
  | `fs.read`, `fs.list`, `fs.stat` | any input grant |
  | `fs.write`, `fs.remove` | `/out` always; `/state` with `keep` |
  | `git.head`, `git.diff`, `git.show`, `git.tree`, `git.blob`, `git.isAncestor`, `git.defaultBranch`, `git.status`, `git.log`, `git.files` | `product` or `history` |
  | `model.chat(req)` | `model:<tokens>` (images: `model:images`) |
  | `run.module(path, argv, env)` | always |
  | `wasm.load(name)` | a module the manifest lists |
  | `http.request(req)` | `http`: an adapter plugin only (§2a); or `net:`, an ordinary plugin's driver; to its destinations (below) |
  | `log(...)` | always |

  The engine's own web APIs (`crypto.subtle.digest`,
  `crypto.getRandomValues`, `TextEncoder`, `URL`) need no grant. Apart
  from `http.request` (an adapter's, or a driver's under `net:`), there is
  no network, socket, environment or host file access.
- **Destinations.** A manifest's origins are exact: a scheme and a host
  (and a port only where the host allows one), no pattern, each with its
  `methods` and its body policy (`none` or `bounded`; the bound is the
  host's, and a host may write it in the manifest as its own extension). The manifest only
  asks: an origin is granted by the signed vetted entry (our own), by
  the manifest itself for every embedded annex plugin, an adapter plugin
  and an ordinary plugin under `net:` alike, since annexes can have
  everything, its manifest covered by the vouched digest (§11), or by
  the person (third party), and vetting signs
  what it grants. A person may set a plugin's destinations in the host's
  configuration, in one
  format for every kind:
  - there, and only there, a pattern may be used (a host MAY support
    none until it has `net:`): a leftmost `*.` label
    alone, never `*`, never a public suffix (`*.com`, `*.co.uk`), never in
    the scheme or the port;
  - for an adapter plugin, the host's configuration only narrows what
    the manifest and the vetted entry allow (an embedded one: its
    manifest);
  - for other code a host lets reach the network (an ordinary plugin under
    `net:`, an annex), the configuration may
    also widen, as an explicit choice the host records and shows in its
    status;
  - widening never adds a credential: an origin the configuration adds
    gets none.
- **One list, one gate, both sides.** A plugin has one list of
  destinations for its server side (`http.request`, a driver under
  `net:`) and its view alike; narrowing closes an origin for both. One
  request gate in the host vets every request from every side, with the
  same rules and one record format. Only the credential kinds differ by
  side.
- **The parent.** The reserved origin id `parent` is the app the plugin
  runs in. It needs no manifest entry, a manifest may not declare it, and
  the host's configuration cannot narrow it away. It reaches only the
  routes the hosting app publishes for plugins, never with the person's
  session cookie. Reach is not authority: each published route names the
  grant it needs, and a request runs at the lesser of the person's
  standing and the plugin's grants. A view never writes to it by a
  request; a write goes only through a persisted `action` with the
  person's confirm (§14).
- **`http.request`** is the host's call, not the plugin's: the host adds
  the credential, which the plugin never sees, sends the request to an
  allowed origin (or through the host's configured upstream), and returns
  the status, the headers it allows and the body. A redirect off the
  allowed origins is refused. On a route of a credential call (§2a) the
  host renders the request from its vetted route, takes every secret out
  of the answer before it returns, and shows the plugin only the members
  the route names.
- **Paths** keep the mount names (`/work`, `/out`, `/state`, `/product`,
  ...). No links, no `..`; a path outside a granted root is refused.
- **`run(ctx)`** is the entry; `ctx` carries the run's context, under the
  host's `plugin-context` schema.
- **A gate's answer is a shape, not a file:** the run returns an object of
  the host's `gate-answer` schema (`{"api": 1, "answer": "allow" |
  "refuse", "why"}`). A return that doesn't fit is no answer, so the gate
  holds.
- **Language.** ES2023 modules; no timers beyond `await`. Whether `run`
  may return a promise is the host's to say in its spec, by its engine: a
  host that cannot settle one refuses a run that returns a promise, with a
  named error, and never takes a half-run result. A plugin meant for every
  host returns its result directly. A plugin that needs to wait asks for `every:` or `clock:`
  (`clock:mon-fri@06:00`).
- New host functions come through a plugin surface request and are added
  only (contracts C4).

*Checked:* the host's side and `tehas.d.ts` are generated from the WIT in
its `api/`, and its surface list for the WIT package only grows within a
major (contracts C3, C4). The request gate's tests show a request outside a
plugin's destinations refused, from either side.

*Patterns* ([patterns.md](patterns.md) §3, §5, §8): schema first, parallel change, capabilities and
least authority, sandboxing in WebAssembly.

## 7. What `dist/` must be

A host checks the release package's `dist/` (§3a) before it runs or
serves anything, and refuses a plugin that fails:

- **Parse.** JS is ES modules the engine parses.
- **Imports.** A driver imports only its own `dist/` files and the host
  API (`tehas`), never a `node:` module or a package. A view imports only its own `dist/view/` files, the host's kit and
  its verified vendor libraries. No outside URLs, no source maps.
- **Readable.** In the plugin's own code: no line over 1,000 characters, no
  packed or mangled code, no `eval` or `new Function`.
- **Vendor libraries verified, not read.** In `dist/vendor/<lib>/`, named in
  the manifest; their bytes must equal the upstream release. A match is
  exempt from the readable and `eval` rules; a mismatch is refused; a
  patched file counts as the plugin's own.
- **Grant fit.** Every host function `dist/` calls is covered by the
  manifest's asks.
- **WebAssembly** follows §8.
- **Size caps** for `dist/view/`, `dist/view/wasm/`, `dist/vendor/`,
  `dist/wasm/` and `dist/agent/`, set by the host.
- **A cycle plugin's package.** `dist/agent/` is loaded by the agent, not
  the engine, so parse and imports are the agent's. Each third-party
  package in it is named in the manifest's `vendor` and verified, not
  read, by version, upstream and per-file hashes, native binaries
  included; the rest is the plugin's own code and readable. Vetting checks
  each package further, package by package, so a person's approval of a
  version bump covers the version change and these checks cover the
  files: the bytes match the registry's own integrity hash for that exact
  published version (npm: the registry's `sha512` for the tarball); the
  package's signed build provenance is verified where the package
  publishes one; and the lockfile the tree was installed from passes an
  advisory scan for the packages it pins. It has no
  install step: what the agent loads is what was vetted.
- **Tests** in `dist/test/` pass in the engine, against fake host
  functions.

*Checked:* by the host's check of `dist/` (tehas: `tehas plugin check`),
which runs on the package at vetting and before every deploy, and in the
builder's CI on a fresh build.

*Patterns* ([patterns.md](patterns.md) §6, §8): vet the artifact you run, test at the interface, with
fakes.

## 8. WebAssembly modules

- Built with any toolchain the repository pins, by the release workflow,
  and shipped in the release package (§3a); never committed. The host
  never compiles one.
- **Pure compute.** A driver's module imports nothing, or only `env.abort`
  or a null WASI preview 1 (no files, no sockets; output to `log`; random
  and a monotonic clock from the host; everything else `ENOSYS`). It gets
  no grants: its whole effect is what it returns. Each is its own
  instance, sharing no memory.
- **Audit, in three layers:** the binary at every deploy (its name section
  kept; imports, exports, memory and data listed; a stripped module
  refused); a rebuild from its source in `src/` with its pinned recipe,
  during vetting and never on a host ("rebuilt from source: matches" or
  "binary only"); and its behaviour through the plugin's tests.
- **Calling.** `wasm.load("<name>")` returns the module's exports. Numbers
  pass straight through; bytes are copied by the host through the module's
  exported `memory` and `alloc(len)`, with a `(ptr, len)` argument and a
  result packed as `ptr << 32 | len`.
- **Features.** wasmtime's defaults (SIMD, bulk memory, multi-value,
  reference types) are allowed. Threads, shared memory and memory64 are
  refused. Core modules only; the component model comes later, with the
  one exception below.
- **An adapter plugin may be one component.** Our own adapter plugin MAY be
  a single WebAssembly component, built from Rust, in `dist/wasm/` and
  named in its manifest, in place of a driver in the engine. The adapter
  world (§2a) is its seam:
  - its imports are exactly the adapter world's, listed from the binary
    (`wasm-tools component wit` or the same), and any other import, a WASI
    interface beyond random and the clocks included, is refused at
    vetting;
  - its host I/O goes only through `http.request`, under §6 and §14;
  - the audit above holds for every core module inside it, and it must
    match its rebuild from source;
  - threads, shared memory and memory64 are refused as above;
  - inside, coding standard R3 and R13 hold: decisions in pure modules,
    the `http.request` calls in one shell module.

  An ordinary plugin keeps core modules only.
- **Our own plugins must match** their rebuild, as the whole package
  must (§3a). For a third-party plugin the approver decides whether
  "binary only" is acceptable.
- **When.** A hot loop of one plugin. Heavy work on data that starts in the
  browser (images, media, files a person picks) runs in the view's own
  module, in a worker. A hot path several plugins share is asked of the
  host.

*Checked:* a module's imports, exports, features and name section are read
from the binary at every deploy; the rebuild from source runs at vetting.

*Patterns* ([patterns.md](patterns.md) §8): sandboxing in WebAssembly, vet the artifact you run.

## 9. Views

[std6/views.md](views.md) says how any view gets onto a page: its name, its
method, its declared access, its links and its extras. This section is what
holds besides for a view that brings code, method `component`, and for an
embedded annex plugin's framed view until it becomes the annex's component.
Its items on the prototype hold for every view of a UI plugin. An `html` or
a `data` view has no code, no frame and no origin of its own.

- **The origin is the boundary.** A `component` view is served by the host on an origin
  of its own, under a policy the host writes from hashes, and framed
  opaque on every placement (§14: `allow-scripts`, never
  `allow-same-origin`). Plugin code never runs in the host's own pages.
- **A view's files are public bytes.** A view's files MUST NOT carry a
  secret or personal data. An opaque frame's module scripts and the kit's
  modules are CORS fetches from origin `null` with no cookie, so a host
  MUST serve a view's files with `Access-Control-Allow-Origin: *` and with
  no session needed, and MUST NOT send `Access-Control-Allow-Credentials`
  with them. It does so under the paths that name a view's version (paths
  that change whenever any file of the view changes; tehas: `/_v/<version>/`),
  and on a site that serves view files alone (tehas: an annex's view site)
  on every file that site serves. A host MUST NOT send either header on
  any other route, API, relay and data routes included. A host MAY keep
  its own page, the one that frames the view, behind the sign-in.
  *Checked:* the plugin's review reads a view's files as public; the
  host's tests show a view file served with no session and the header,
  and every other address of the plugin still refused without a session
  and without the header.
- **The host's wrapper.** In the host's page, a host-owned custom element
  (`<tehas-plugin-view>`) frames the view and owns its size, its loading,
  failed and off states, the theme tokens (through a narrow `postMessage`
  contract) and its removal.
- **The context, on each ready.** A host MUST answer each `ready` of a
  view with the view's context, sent before any output, and the context
  MUST hold exactly these fields, besides the message's own type and
  version: the part the view is shown for (tehas: a factory's name, or
  null where the industry shows the view for no one factory), the view's
  id in its manifest, the theme and the locale of the host's page, the
  version of the view channel the host speaks, and the framed version
  (the version in the path the frame was loaded from, or null when that
  path names none). The view's id, the theme and the locale are null
  where the host's page gives none. A host MUST NOT put the person's
  identity, a session or a token in the context, and MUST NOT add a
  field to it: a field joins the context only in a version of this
  standard. A part the host cannot write in the context's grammar fails
  closed: the host loads no view, and never sends null in its place,
  since null names no one part. A view MUST NOT take its scope from its
  own address: it reads the part and the view from the context, and the
  host scopes every call it relays (below).
  *Checked:* the host's tests show the context sent on each ready before
  the output, with exactly these fields besides its type and version,
  nothing of the person, and a part out of its grammar loading no view;
  the plugin's review shows a view reads its scope from the context,
  never from its address.
- **Placement.** A view's manifest says how it opens (§4; tehas: `open`,
  one of `dock`, `page` and `full`). A view that opens as a page MUST be
  shown on a route of the host's own, one address for each annex, or
  plugin, and view, which names the part the view is shown for apart
  from them (tehas: `/v/<annex>/<view>` on the industry's landing site,
  with the factory in a query; a factory names its own page route in its
  own spec). For a `component` view it holds one frame the size of the page;
  an `html` or a `data` view scrolls with the page
  ([std6/views.md](views.md) §11). A host MUST NOT
  draw a page view inline in a bar, and MUST NOT frame it in a dock: a
  bar or a dock only links to its page. Where two plugins of one annex
  give one view id, neither has a page, so an address never picks one of
  two. A host MAY place a view in a dock or a bar by its manifest's
  `area`, `group` and `order`, where its schema gives them; which of
  them it reads, and how, is its own spec's (§12).
  *Checked:* the host's tests show a page view at its own route in one
  frame the size of the page, no bar or dock holding a frame of it, and
  a view id two plugins of one annex give having no page.
- **Inside its origin,** a view is static HTML, or its entry defines
  exactly one custom element, drawn with Solid 2 from the host's kit, in
  the light DOM. The element may be written as HTML and JS on the kit or
  as JSX.
- **JSX** is allowed in `src/`; the builder compiles it with Solid 2's
  compiler, DOM mode, ESM. Compiled output imports only names the kit
  exports; the host maps them to the kit's Solid and checks every such
  import against the kit's export list. Hydratable output is refused.
- **The Solid version.** The manifest names the `solid-js` version its
  compiled output expects; the host refuses one its kit does not carry.
  A builder who types `.tsx` adds `@solidjs/web` at the kit's version as a
  type-only dev dependency.
- **Heavy view work** SHOULD run in a WebAssembly module in a dedicated worker
  started from a `blob:` URL, under the frame's policy (§14), declared in
  the manifest, under §8's audit. The view's policy allows
  `'wasm-unsafe-eval'` only for a view that declares modules. A view
  module's imports are met by the plugin's own glue JS, and worker code
  does not import the kit. A vendored `.wasm` is verified by its upstream
  hash in place of a name section.
- **An embedded UI plugin's own annex, through the host.** An embedded
  UI plugin reaches its own annex only through the host:
  `request`/`response` and `subscribe`/`event`/`end` on the view port,
  relayed by the host over the annex's bridge (the annex's endpoint for
  the host) with the annex key and the signed in person. The frame keeps
  `connect-src 'none'`. A plugin never names an absolute address and
  never reaches another annex. The view never holds the annex key or the
  person's credential (§14). A `request` or a `subscribe` carries a path
  relative to the annex's own API root (tehas: `/api/` on the annex's
  site), and a relayed call never reaches another path of the annex. The
  host's schemas for the two messages hold the path rule, and the host
  refuses a path outside it; the host's relay also decodes a path once
  and refuses one that then holds a dot or dot dot segment or a
  backslash. A call with no response to give, and a stream that stops,
  end with `end` `{id, why}`, `why` one of `refused`, `lost`, `closed`,
  `down`, `reload`, `no-relay` and `failed`; a view reads a word it does
  not know as an end. The messages' schemas and limits, and the names of
  the headers that carry the person and the version, are the host's wire
  contract (§12; tehas: tehas-app/tehas-factory#4485).
  *Checked:* the host's tests show a path off the schema's rule refused,
  and one that decodes to a dot or dot dot segment refused by the relay.
- **The person on a relayed call.** The host's own code makes every
  relayed call, never the view. It calls the annex's bridge with the
  call's method, path and body, the framed version, the annex key and
  the host's own session header for the signed in person (tehas: the
  industry's frame session of the person, made for the relay), and sends
  nothing else of the browser's headers: no cookie, no origin. A view
  MUST NOT hold a credential for a relayed call, and a host MUST NOT
  give it one: no annex key, no session and no token of the person. An
  annex MUST trust the bridge, the key and the session together, and
  never the view: it reads who is calling from the host's session header
  alone, and no field a view sends names the person. Where the host's
  page sends a relayed call on to a route of the host, that route MUST
  take it only as the page's own call: with a header of the page's own
  that a page of another site cannot send without a preflight the host
  never grants (tehas: the industry's `x-industry-relay: call`), and
  refused when `Sec-Fetch-Site`, when present, is not `same-origin`, or
  `Origin`, when present, is not the host's own.
  *Checked:* the host's tests show a relayed call reaching the annex's
  bridge with the key and a session of the person and nothing else of
  the browser's headers, and a call without the page's header, or from
  another site, refused; the annex's tests show a call through the
  bridge taken as the session's person, and nothing a view sends read as
  the person.
- **The framed version, and `reload`.** A view whose files are served
  under a path that names their version (above) is framed at that
  version. A host that relays MUST carry the framed version with each
  relayed call and stream, and none when the frame's path names no
  version. The annex MUST answer a call whose framed version it does not
  serve with one named refusal, `reload`, before it reads or writes
  anything for the call; it does not refuse a call that carries no
  framed version for its version. On `reload`, the host MUST end the
  view's call or stream with `reload` and MUST offer the reload itself,
  in its own page, outside the frame: a note and a press that loads the
  frame again at the version served, which takes a person's click only,
  as a confirm does (§14). A view MAY say in its own words that a newer
  version is ready; it MUST NOT draw a press of its own for the reload,
  and the press is the host's.
  *Checked:* the host's tests show the framed version carried on a call
  and a stream, and a `reload` ending the view's call and drawing the
  host's note and press outside the frame; the annex's tests show a call
  at a version it does not serve answered `reload` before any read or
  write; the plugin's review shows no reload press in the view.
- **The prototype is the UI plugin's.** A prototype belongs to a UI
  plugin, never to the annex or the program around it: an annex without a
  UI plugin has no prototype. Our own UI plugins, embedded annex plugins
  included, MUST keep their visual prototype and its oracle scenarios
  with the plugin (coding standard R15), where R15 alone says SHOULD; a
  third-party UI plugin SHOULD. An embedded annex plugin keeps them in
  its root in the annex's repository, the prototype in
  `plugin/<name>/prototype/` and its scenarios in
  `plugin/<name>/prototype/oracle/`. The
  prototype and its scenarios are the specification for the plugin's
  feature work: a feature is designed there first.
- **Prototype and build stay in step.** A sync check runs the same oracle
  scenarios against the built plugin and against the prototype. A
  difference on either side fails a gate of the plugin's repository
  (for an embedded one, the annex's) only when the repository says
  `enforced` in `prototype/oracle/enforcement` (for an embedded UI
  plugin, `plugin/<name>/prototype/oracle/enforcement`), its one line
  per prototype (coding standard R15); with `disabled`, the default,
  the sync check still runs and reports its numbers and never fails a
  gate, so neither side drifts without being seen.
  The tools that run it are the repository's own.

*Checked:* the host checks each compiled import against the kit's export
list and the manifest's `solid-js` version against its kit; the frame's
policy is written by the host, from hashes. A host that relays an
embedded UI plugin's calls shows in its tests a call and a stream relayed
to the plugin's own annex only, a path that names an absolute address or
another annex refused, and the frame's `connect-src 'none'` unchanged.
The context, the placement, the person on a relayed call and the framed
version are checked as their items above say.
For our own UI plugins, the
repository's sync check (R15's `oracle` job) runs on every pull request
and fails on a scenario that differs between the prototype and the built
plugin only when the plugin is `enforced`; with `disabled` it runs and
reports.

*Patterns* ([patterns.md](patterns.md) §9): islands architecture, origin isolation.

## 10. Events

- **Names in the ports' words.** The host's event list is in its `api/`
  (`events.txt`). Today: `cycle.started`, `cycle.parked`,
  `question.asked`, `cycle.ended`, `change.offered`,
  `factory.limit-changed`, `ticket.acted`, `ticket.closed`,
  `change.merged`. Names are only added.
- **Two sides of a point.** `hook:after:<event>` is a notify: nothing
  waits. `hook:before:<event>=<policy>` is a gate: the act waits for every
  gate listener's answer (tehas's events spec), and no answer holds. A host's own spec says from which of its releases it raises gates.
- **Each event's object** is under the host's `event-<name>` schema; a
  reader skips an event or field it does not know.
- **A plugin's own events** take the subject `plugin-<name>`, its own
  manifest name; an annex's take `annex-<name>`
  ([contracts.md](contracts.md) §2). A host MUST NOT raise an event under
  either. On a page they are `plugin-<name>:<event>`, never `tehas:`. How a
  plugin declares its events and their schemas, and how a host carries
  them to other plugins and pages, is not yet specified (see Open).

*Checked:* the host's event list is a surface list that only grows; a test
of it shows no event under `plugin-` or `annex-` (contracts §2).

*Patterns* ([patterns.md](patterns.md) §3, §7): event notification and hooks, tolerant reader, pull
first.

## 11. Trust

- **Our own plugins: automatic, audited.** Each commit to a listed plugin's
  protected main branch passes an automatic audit (every §3a, §7 and §8
  check, the rebuild of the release package from the tagged commit, the
  tests, one real run against a fixture host). A commit with no release
  package is not audited. A passing commit is written to the vetted list, which is signed;
  no person approves it.
- **The vetted list.** Each entry names the repository, commit, release
  tag, package digest (§3a), manifest hash, vendor and module hashes, the most grants it may
  have, its trust level and the evidence for it (below), and its `state`: `building`, `vetted`, `refused` or `revoked`. The
  list carries an increasing `serial` and an `expires` date; a host
  refuses a lower serial, and an expired or unsigned list turns
  auto-approval off. A host trusts the list only through its signature.
- **Trust levels.** Each plugin on the vetted list has a trust level,
  which a person sets: how much its releases are tested before the audit
  signs an entry. The level decides testing only. What a plugin may do
  stays with its grants (§5), and who may hold adapters or cycle plugins
  stays with the blessing (below), whatever the level.

  | Level | For example | What a release needs |
  | --- | --- | --- |
  | `critical` | The adapter plugin of the code host | The audit; a release candidate before a final; and, for each release, an end to end run on the exact commit, green, with the host and every other part the plugin works with |
  | `standard` | A cycle plugin, a gate before a cycle | The audit, and one real run of what the plugin is for: a cycle plugin in a real cycle, a gate on a real event it holds |
  | `light` | A widget, a view, a skill that is text only | The audit alone. No end to end run, release candidate or wait is asked |

  - **Set by a person, never by the plugin.** The owner, or whoever the
    owner names, sets the level in a gate file kept with the source of
    the vetted list. A manifest that states a level is refused.
  - **A minimum by what it can break.** An adapter plugin is `critical`.
    A cycle plugin, a plugin with a skill that holds `scripts/` (§3c) and
    a plugin that asks `hook:before:<event>`, `phase:<id>` or
    `answer:<kind>` are at least `standard`. A level may be set above the
    minimum for any reason, and never below it.
  - **`standard` until set.** A plugin with no level is `standard`, or its
    minimum where that is higher.
  - **A release past its level stops.** When a commit's manifest or
    package raises the minimum above the level set, the audit signs no
    entry for it until a person raises the level. The last vetted commit
    keeps running.
  - **The entry says it.** A vetted entry names the level it was signed
    at and the evidence the level asked for. The signing job signs
    nothing when a piece of it is missing or is for another commit.
  - **The host carries its half.** A `light` release rests on the host's
    guarantees (§2), so the tests of those guarantees run on every host
    release. Before a host release, the audit's fixture run SHOULD be
    repeated on it for each vetted plugin, and a plugin that fails is
    named in the release's notes.
  - **Where it does not apply.** An embedded annex plugin has no level: it
    is tested with its annex's release. A third-party plugin has none: it
    is the admin's approval and the admin's risk (below).
- **Blessed plugins.** The owner may bless some of our own plugins, and
  only those may hold adapters or cycle plugins. Blessed code is trusted like the host's
  own, the truth of its answers included. It changes only at a host
  release (its default entry) or by an admin's pin, never by a newer
  signed entry on its own. Every change to its repository reaches the
  protected default branch through a pull request (below). An embedded
  annex plugin is blessed with its annex instead (below), with no
  blessing named for it, and its trust rests on the vouch alone: the
  items below on where a blessing's trust rests, the reviewing account,
  what a blessing names, the default-entry file, the protected branch and
  the merged tree bind named blessings only.
- **Embedded annex plugins: annexes can have everything.** An annex MAY
  carry one or more embedded plugins in its top level `plugin/` folder,
  each in its own root `plugin/<name>/`, `<name>` the plugin's manifest
  name; nothing else sits directly under `plugin/`. In the annex's
  repository a root holds the plugin's own layout (§3), its skills
  included (§3c), its `dist/` never tracked; in the annex package a root holds what a release
  package holds at its root (§3a), its own package index included, built
  by the annex's release workflow
  and signed with the annex package under the annex's release key. A
  prototype and its oracle are never in a package, the annex package
  included: they live in the plugin's root in the repository only,
  `plugin/<name>/prototype/` (§9). An
  embedded annex plugin is first party: it is blessed, and it holds every
  grant its kind may ask, `hook:before`, `phase:` and `answer:` included,
  with no
  admin grant (§5). It MAY be an adapter plugin (§2a) or a cycle plugin
  (§2b) with no named blessing. It has no version of its own: it is the
  annex release's. Its manifest names that version in `requires.annex`
  (below), and a host refuses a version unequal to the annex release.
  An answer kind has at most one holder on a host. A host refuses to
  turn on an annex whose embedded plugin asks `answer:<kind>` for a kind
  another plugin, embedded or not, already holds: it names the kind and
  the holder, and runs nothing of that annex's plugins until the clash
  is gone. When two embedded plugins asking the same answer kind would
  turn on together, of one annex or of two, the host refuses each annex
  that carries one of them whole, the same as when the kind is held: it
  names the kind and runs nothing of those annexes' plugins, of any kind,
  until the clash is gone. A new release of
  an annex whose embedded plugin adds a kind another plugin holds is
  refused at its vouch the same way. The host never picks a winner
  itself.
- **Who vouches for an embedded annex plugin.** The trust rests on the
  vouching party, never on the annex's own claim. §11a says how an annex
  release is packed and signed, and what the vouching party checks. The
  vouching party (tehas: the industry) checks the annex package against
  the annex's release key and vouches to the host for the embedded
  plugins of the packages it delivers. A host blesses an embedded annex plugin only when it reaches
  the host on the vouching party's delivery path and is in the set the
  vouching party vouches for; it reads the plugin from its root
  `plugin/<name>/` in the vouched package and from nowhere else, its
  manifest byte for byte as it sits there. A plugin installed on its
  own, from a release (§3a), from the vetted list or sideloaded (§3b),
  never takes this standing: it is treated as any other plugin, and a
  host refuses its manifest at the read when it names `requires.annex`,
  `repo_id` or `commit` (§4).
- **The vouched set.** The vouching party serves one signed answer per
  host, covering every annex the host lists, under the same signature
  discipline as its other signed answers. The host reads it only from
  the vouching party, never from an annex. It is a map keyed by annex
  name. An annex name is 1 to 64 characters of lower-case ASCII letters,
  digits and single hyphens, starting with a letter and not ending with
  a hyphen; this standard defines no grammar for plugin names to reuse,
  so this one is the annex name grammar. The name `annex` is reserved
  (below):

  ```
  { "<annex>": Vouched, ... }

  Vouched {
    annex:      string   the annex name, by the annex name grammar;
                         equal to its map key, else the whole answer is refused
    tag:        string   the annex release tag the vouching party pinned
    annex_release: string   the annex release: the `<major>.<minor>` of
                         `tag`, `2.0` for `v2.0.0-rc.3`, what each plugin's
                         `requires.annex` claims (below)
    key_sha256: string   sha256 of the annex release public key the
                         release was verified with: of the key's decoded
                         bytes, for a minisign key the 42 bytes of its
                         base64 line, so its comment and line endings
                         never change it
    plugins: [ {
      name:        string   the plugin's name, its root `plugin/<name>/`
      repo_id:     string   immutable id of the plugin's repository
      commit:      string   the commit the plugin was built from (40 hex)
      package_sha256: string   the package digest of the plugin's whole root
                               `plugin/<name>/` in the annex package (below)
    } ]
  }
  ```

  A release tag is `vX.Y.Z`, with an optional `-alpha.N`, `-beta.N` or
  `-rc.N`, and `annex_release` is derived from it alone: the vouching
  party refuses a tag of another shape before it reads the release, and
  refuses an entry whose `annex_release` is not its tag's. A host takes
  the annex release from `annex_release`, never by reading `tag`.

  The `plugins` list holds one record per root `plugin/<name>/` in the
  annex package. `package_sha256` covers everything under the plugin's
  root in the annex package: the manifest, `dist/`, `skills/` and any
  other file. It is that root's package digest, defined as a release package's
  digest is (§3a): the sha256 of the root's own `tehas-package.sha256`
  index, which lists every other file under the root by its path
  relative to the root. The host recomputes it from the package it
  was delivered: it checks the index against the root's files as §3a
  checks a release package, refusing the plugin when a file is missing
  from the index or the index names one the root lacks, and takes the
  sha256 of that index itself, never a digest the package states.

  The vouching party vouches only for what the signed annex release
  states and looks nothing up on its own: `repo_id` and `commit` are read
  from the manifest fields of the same names (§4) of each plugin inside
  the signed package, covered by the release signature. An embedded plugin
  is built from its root in the annex
  repository's `plugin/` folder, so within one entry every plugin
  carries the annex repository's immutable id and the release commit. A
  package in which a plugin manifest names another repository, or two
  plugins name different commits, is refused whole: nothing of it is
  kept. The fields stay per plugin, so the host's entry form for a
  blessed plugin is unchanged.
- **How the host uses the vouched set.** A host gives the embedded
  standing only to a plugin delivered on the package path whose
  repository immutable id, commit and package digest all match one
  plugin record in the vouched entry of the annex whose package
  delivered the plugin, and never on a name or a digest alone. The
  standing ends when
  the vouching party stops vouching for the annex (below).
- **The annex claim in a manifest.** An embedded plugin names its annex
  and the annex release in its manifest as
  `requires.annex = { "<annex>": "<major>.<minor>" }`, with exactly one
  key, the value the vouched entry's `annex_release`: a three-part
  version, the tag itself, a bare major and a wildcard are each refused. It
  is a claim only: the host derives no standing from it. The vouching
  party refuses a manifest whose key is not the package's annex or whose
  version is not the release's `annex_release`; the host refuses a
  version unequal to the `annex_release` of the vouched entry. It stays
  apart from any part requirement the host's schema puts under
  `requires` (§4). The word `annex` is therefore reserved and is never
  an annex name.
- **The standing follows the annex.** An embedded annex plugin has no
  vetted list entry and no expiry of its own; an expired or unsigned
  vetted list changes nothing for it. Its standing ends when the annex is
  turned off or removed, when the annex has a new release, and when the
  annex's release key changes. A new release, or a release under a new
  key, is vouched again before its embedded plugins run; until then the
  host runs none of them.
- **Everything else holds.** An embedded annex plugin is checked as any
  plugin is (§4, §7, §8) and refused, with nothing of it run, when a
  check fails. Guarantee 1 holds for every embedded annex plugin, an
  adapter plugin included: with plugins off nothing embedded is fetched
  or run. Guarantee 5 holds, except that an embedded cycle plugin runs
  inside a cycle under §2b, and an embedded adapter plugin runs there
  only as the core's hands under §2a. Guarantee 2 holds through the
  annex pin (§1). Guarantees 3, 4 and 6 to 12 and the hardening of §14
  hold as far as its kind allows (§2a, §2b): a blessing gives grants,
  never a merge, an approval or a write outside the host.
- **Where a blessing's trust rests.** A host either names a reviewing
  account (below) or names none. With one, a blessed change needs that
  account's approving review. With none, a blessing rests on whoever can
  merge to the host's protected default branch and to the blessed
  repository's, and the host's spec says so.
- **The reviewing account, where a host names one.** A host MAY name one
  reviewing account: a person's own account of the repository owner's, to
  which no agent ever holds a credential, held with a hardware key and
  never signed in where agents run. The host keeps its account name and
  the code host's immutable account id in a gate file of its repository.
  An approving review counts for a blessing, for a release's default-entry
  file, and for the other gate files only when it comes from that account;
  an approval by any other account does not count, whatever its account
  type, because a person's agents may sign in as that person. The signing
  job then checks that the merge of the commit it signs had an approving
  review by exactly that account, on the head whose tree it signs, and
  signs nothing without one.
- **What a blessing names.** A blessing of a repository is the owner's
  own act, never delegated, and it is kept in a gate file of the host's
  repository. It names:
  - the repository by its code host's stable id, not only its name, so a
    renamed repository keeps its blessing and a new repository that takes
    an old name gets none;
  - the kind it may be (`adapter`, `cycle`), and the most it may ask. A
    blessed commit whose manifest asks beyond that, or names another kind,
    is refused, not held for an admin.
- **The default-entry file is a gate file.** A release ships its default
  entries for blessed plugins in a file of the host's repository. A
  default entry lets a blessed commit run on every host of that release,
  so it blesses a commit as the blessing itself does, and the file is a
  gate file, under the same rules as the blessing (the reviewing
  account's code-owner approval, where the host names one).
- **Only commits of the protected branch.** A blessed commit is reachable
  from the repository's protected default branch and is in the signed list
  as blessed. A host refuses a pin to any other commit of a blessed
  repository, one reached through a fork or a branch included, rather than
  trusting it.
- **The merged tree is the pull request's tree.** The signing job compares
  the tree of the commit it signs with the tree of the final head of the
  pull request that merged it (the head the reviewing account approved,
  where the host names one), and signs nothing when they differ: a squash,
  a rebase or a batch merge that brought in anything else. A commit pushed
  to the branch without a pull request is never signed as blessed. A batch
  merge is signed only when every pull request in it meets this on its
  final head.
- **An expired list skips blessed entries, except an adapter in use.** A host that holds an
  expired or unsigned list keeps no blessed entry running on its own: an
  adapter plugin's port fails as §2a says, a cycle plugin is skipped and
  the cycle records it. There is one exception, for an adapter plugin
  only. When the list the host holds has only expired, the adapter commit
  the host last approved keeps running and the host warns, so a list that
  cannot be refreshed does not stop the host. "Only expired" means that
  the list's signature verifies and its serial is not lower than one the
  host has accepted. An expired list approves nothing new: the exception
  covers no other commit, no commit the host knows is revoked, and no
  cycle plugin. It changes nothing for an unsigned or badly signed list, a
  lower serial or a revocation.
- **The audit and the signing are apart.** The audit jobs that run
  plugin code have no signing identity, no secrets and no network. The
  one job that signs runs no plugin code.
- **The host protects its own default branch.** All of the above rests on
  the host's own repository, so its protection is rules, not habit: the
  default branch has an active branch ruleset that requires a pull request
  before any merge, blocks deletion and force-push, and names no bypass
  actor; the gate files (the blessing, the trust levels, the default-entry file, the signing
  identities, the reviewing account, the audit pipeline, the release
  workflow and the checker of these very rules) each have a code owner,
  and need the reviewing account's code-owner approval where the host
  names one; and a check of these settings runs in the host's CI, on every
  pull request and on a schedule, and fails closed: protection found off,
  a bypass actor found, a setting it cannot read, or a gate file without
  its code owner fails the build rather than passes unnoticed.
- **Provenance.** The audit pipeline's signed list, the host's engine
  release and each of our own plugins' release packages (§3a) carry SLSA
  v1.1 Build Level 2 provenance or better. Before it signs an entry, the
  audit verifies that the package's provenance names the plugin's
  repository, the tagged commit and its release workflow.
- **Revocation.** A revoked commit is turned off at the next update, with
  its state kept and the admin alerted.
- **Third-party plugins** never get list trust. An admin approves the exact
  release package (by commit, package digest and their own account) after
  a review that shows the grants, all of the package's `dist/` or its
  diff since the last approval, the vendor and module results, the
  rebuild's result ("matches" or "binary only"), whether the package has
  provenance, and a link to `src/`. A sideloaded plugin (§3b) has no
  rebuild, provenance or `src/` to show, and its review says so. Adding
  one is the admin's act and the admin's risk.
- A coding standard rule binds our own plugins only: a plugin is listed
  `vetted` only at `[standard] version` `"v3"` or later, with its
  architecture test green at the vetted commit.

*Checked:* the audit pipeline's record for each entry, its SLSA provenance,
and the host's refusal of a lower serial, an expired list or an unsigned
one, shown by its tests. Its tests show that, with a list that has only
expired, the adapter commit it last approved keeps running with a warning,
no other commit is approved, a revoked commit does not run and a cycle
plugin is skipped. Its tests also show a blessed repository's commit
refused when it is not on the protected branch, when its manifest asks
beyond its blessing, and when the repository is not the blessed id; the
signing job's tests show a tree mismatch and a push without a pull
request left unsigned and, where a reviewing account is named, an approval
by any other account left unsigned. For trust levels, the signing job's
tests show an entry left unsigned when the level's evidence is missing or
is for another commit, when the level set is below the plugin's minimum,
and when a new commit raises the minimum above the level; a plugin with no
level held to `standard` or its minimum; and a manifest that states a
level refused. The settings check's own tests show it
failing on a disabled ruleset, on a bypass actor, on a setting it cannot
read, and on a gate file with no code owner.

For embedded annex plugins, the host's tests show: an embedded plugin in
an annex package the vouching party vouched for and delivered runs with
full access, the grants an admin otherwise gives by hand and
`kind` `adapter` or `cycle` included, with no admin grant; the same
plugin installed on its own from a release or sideloaded, its manifest
naming the annex, is refused at the read and gets none of it; a
plugin that did not come on the delivery path, or is not in the vouched
set, is not blessed; and the standing ends when the annex is turned off
or removed, when a new release of it has not been vouched yet, and when
its release key changes. They also show: a vouched set whose entry names
an annex unequal to its key is refused whole; a plugin whose repository
id, commit or package digest differs from its vouched entry, any one of
the three, gets no standing, a manifest changed beside unchanged `dist/`
bytes included; an embedded plugin, an adapter plugin included, runs
none of it with plugins off; a manifest whose `requires.annex` names
the annex and its release, with no matching vouched entry, gives
nothing; and an annex whose embedded plugin asks an answer kind another
plugin already holds is refused, naming the kind and the holder, with
nothing of its plugins run; two embedded plugins asking one answer kind
that would turn on together, of one annex or of two, refuse each annex
that carries one of them whole, naming the kind, with nothing of those
annexes' plugins run; and a new release that adds a kind another plugin
holds is refused at its vouch.

*Patterns* ([patterns.md](patterns.md) §8): vet the artifact you run, defence in depth.

## 11a. An annex package, from an empty repository to a vouched release

One route an annex's author follows, from an empty repository to a
release a vouching party installs. It gathers what §3a, §3c, §4, §9 and
§11 ask of an annex and its package, in the order a release meets them,
and adds the release's names and signatures. tehas-standard's
`tools/annex_package.py` packs and checks a package by this section for
any annex; it names no annex.

1. **The repository.** The annex core sits at the top level, as the
   annex's own layout has it. Each embedded plugin has its own root under
   the top level `plugin/` folder, `<name>` its manifest name (§11):

   ```
   plugin/<name>/tehas-plugin.json   its manifest, with no claim (item 4)
   plugin/<name>/src/                its source (§3)
   plugin/<name>/skills/<skill>/     its skills (§3c)
   plugin/<name>/prototype/          a UI plugin's prototype, and its oracle
                                     in prototype/oracle/ (§9)
   ```

   Nothing else sits directly under `plugin/`. `dist/` is never tracked
   (§3). The annex has no `skills/` of its own at its top level (§3c). The
   prototype and its oracle stay in the repository and are never packed.
   The repository is open source before the first release whose package
   carries a plugin is vouched for (§3a).
2. **The build.** The release workflow checks out the tagged commit,
   builds the program for each architecture it ships, and builds each
   plugin's `dist/` with the repository's one build command, from locked
   dependencies (§3a). A release tag is `vX.Y.Z`, with an optional
   `-alpha.N`, `-beta.N` or `-rc.N`; its annex release is its
   `<major>.<minor>` (§11, `annex_release`).
3. **The program tarball.** One for each architecture, named
   `<repository>-<tag>-linux-<arch>.tar.gz`, `<arch>` `x86_64` or `aarch64`,
   `<repository>` the repository's own name and `<program>` the
   program's own name, what a person runs from `bin/`, with its sha256
   in `<tarball>.sha256`, the line `sha256sum` writes. Everything in it
   is under one top folder `<repository>-<tag>/`. At its top it holds,
   and nothing else:

   ```
   VERSION                              the tag, the one line
   COMMIT                               the commit the release is built from, 40 lower-case hex
   LICENSE                              the licence
   bin/<program>                        the program, a regular file, mode 0755
   plugin/<name>/tehas-plugin.json      the manifest, the claim written in
   plugin/<name>/dist/                  the built plugin, whole
   plugin/<name>/skills/                when the manifest names skills
   plugin/<name>/tehas-package.sha256   the root's index (§3a)
   ```

   A plugin root holds what a release package holds at its root (§3a),
   and the archive meets §3a's rules. A plugin travels only inside the
   tarball, never as an asset of its own, so it is signed with the
   program and cannot be taken from another build. Each architecture's
   tarball SHOULD carry the same plugin roots, byte for byte. An annex
   with no plugin packs the program alone, under the same top folder.

   **Several programs.** An annex whose work is more than one task ships
   a program for each (architecture rule A8) in the one tarball, so that
   they are of one version and signed together. Such a package holds the
   further programs beside the main one, eight at the most with it, and
   one file more at its top:

   ```
   bin/<further>                        each further program, a regular file, mode 0755
   PROGRAMS                             every file under bin/, the lines sha256sum writes
   ```

   `PROGRAMS` names every file under `bin/` by its path from the top
   folder, the main program included, each once and sorted by path as
   bytes. It is there exactly when there is more than one program: a
   package with one MUST NOT hold it. It is what it was before and judged
   as before: the mode of its one program in the archive is not read, on
   purpose, as the vouching party sets the mode itself. Every
   program is named by the one grammar, lower-case ASCII letters, digits
   and single hyphens, a letter first and no hyphen last, 64 at the most,
   and never `plugin`.

   The several programs of a package are all built from the one `COMMIT`,
   and the release workflow asks each for its `--version` before it packs,
   on a machine that runs it. C10 of [contracts.md](contracts.md) demands
   the part's whole version: `<program> <version>`, the tag's without its
   `v`, prerelease part included; `+<commit>` MAY follow, all 40 digits of
   `COMMIT`. In an annex's alphas and betas, up to but not including its
   first release candidate, a program MAY leave the prerelease part out,
   but only with the commit:
   `<program> <major>.<minor>.<patch>+<commit>`. The workflow packs none
   that says anything else. So under a prerelease tag the three numbers
   alone are refused: they do not tell one prerelease's program from the
   next one's. The vouching party need not ask; it MAY ask each again as
   it installs, as the annex's own user, before the new set is in force.

   The main program is the one the vouching party's entry for the annex
   names. The vouching party puts all programs of a release together into
   a folder of that release's own, and writes nothing to it afterwards.
   It starts the main program from there, and none of the others itself.
   A new release is a new folder, whole before anything points to it:
   written over the old one, it would have a running main program start a
   further program of another release. A link to the main program is turned
   by a rename, and going back is turning it back. A folder stays as long as a
   program of it runs. The main program finds the others in the folder it
   was started from: it MAY be reached by a link, which it follows once,
   as it starts, and never again, as the link may by then lead to the
   next release.

   The folder is on no path where a program of the system is looked for,
   as one named like a program of the system would run in its place; only
   the link to the main one may lie there. The vouching party writes each
   program 0755 and root's own, and takes no owner and no mode from the
   archive.

   An annex ships several programs only to a vouching party that takes
   them, and its requires file (item 5) says so in the form that party's
   shape has for it. Until the shape has one, the annex ships one program.
4. **The claim.** The release workflow writes three fields into each
   packed manifest, from its own inputs and never from the source tree:
   `requires.annex` `{"<annex>": "<major>.<minor>"}` of the tag (`2.0`
   for `v2.0.0-rc.3`); `repo_id`, the repository's immutable id on its
   code host (on GitHub, its node id); and `commit`, the tagged commit in
   40 lower-case hex. A source manifest that names any of the three is
   refused at the pack, as a host refuses one outside an annex package
   (§4). The index is written after the claim, so the package digest
   covers it. The claim gives no standing (§11).
5. **The requires file.** Once for each release,
   `<repository>-<tag>-requires.json`: what the release needs of the vouching
   party's API and what it serves, the program's own answer. Its shape is
   the vouching party's (§12). The vouching party reads it before the
   tarball, and refuses a release that does not fit it, or carries none,
   before it downloads the tarball. It also refuses a requires file that
   names a key or an API it does not know, and never passes over one: so a
   release that needs something newer is refused by an older vouching
   party before the download.
6. **Signing.** Each tarball and the requires file is signed with the
   annex's release key, in the minisign format, each with the trusted
   comment `<repository> <tag> <file>`, `<file>` the asset's full name,
   and each signature is checked with the public half before anything is
   published. Each signature is prehashed, minisign's default; a legacy
   signature (`minisign -S -l`) is refused, and the check that matches the
   vouching party's is `minisign -V -H -p <key> -m <file>`. The key is the
   annex's own: never the vouching party's or another annex's. Its secret
   half is never in a repository, a command line or a log, and its
   password reaches the signer on standard input or is typed by the person
   who signs. The public half reaches the vouching party through its own
   settings, never from the annex.

   The release workflow always builds. An annex signs in one of two ways
   and says on its release page which. It changes over with a release whose
   page says so. One that goes over to signing at home takes the key and
   its password out of every secret before its first signature there, so
   that the key never lies in both places. An annex that signed before this
   stamp in another way follows from its first release after it.

   - **In the workflow.** The key and its password are secrets of a
     deployment environment that only a release tag may use and that waits
     for the approval of a named person; no other secret of the repository
     or its organization holds them. This way is allowed only where the
     code host enforces that approval for this repository, which not every
     host does on every plan: where the rule can't be set, or is shown and
     not enforced, the annex signs at home. The job that signs is not the
     job that builds, and runs nothing that was built.
   - **At home.** The key is on a machine of the person who signs, and in
     no secret of any repository or organization. The workflow builds,
     leaves the files as the run's artifact, and signs and publishes
     nothing. The person signs with one command, and the command refuses
     unless all of this holds, before it asks for the password:
     - the run is of the release workflow, known by its file and not by its
       name, started by the push of this tag, on the tag's commit as the
       code host has it now;
     - every job of every attempt of that run was on a runner of the code
       host's own, by the host's record of the run and not by what the job
       says of itself, and the jobs that build and test passed;
     - the files come from that run, their digest is the one that the host
       recorded for them, and they are the expected files and no other;
     - each tarball fits its `.sha256`, passes the check of item 8, and
       names the tag's commit in `COMMIT`.

     The command runs nothing that it fetched. It and the public key it
     checks with lie outside the checkout, on the person's own machine, as
     whoever may push can change what is in the repository. It shows the
     tag, the commit, each file's sha256 and what changed since the last
     release in the workflows and the release's scripts; at the first
     release it shows those whole. After the password
     it looks once more that the tag is where it was, and publishes as item
     7 has it.

   A vouching party can't tell the two apart and needn't: it checks the
   same signature either way.
7. **The release.** A release of the tag on the code host carries, for
   each architecture, the tarball, its `.sha256` and its `.minisig`, and
   once the requires file and its `.minisig`. It SHOULD be published only
   once every asset is on it, so no one fetches a release that lacks a
   signature.
8. **What a vouching party checks.** In this order, refusing the release
   whole at the first step that fails: nothing of it is vouched for or
   run. The files it downloaded may stay where it keeps them, and are
   never used:
   1. The tag is a release tag; the annex release is its `<major>.<minor>`.
   2. The requires file's signature holds with the annex's release key,
      and its trusted comment is
      `<repository> <tag> <repository>-<tag>-requires.json`;
      what it requires fits the vouching party.
   3. The tarball's `.sha256` is exactly the line `sha256sum` writes for
      it, and its hash holds; the tarball's signature holds with the same
      key, and its trusted comment is `<repository> <tag> <tarball>`.
   4. The archive meets §3a's rules: one gzip member (the tool below is
      stricter here than a host that reads every member) and nothing after
      the tar's end but zeros; every entry a regular file or a folder; paths
      in UTF-8, plain, and no two the same; the entry count and sizes
      under the vouching party's caps.
   5. Every entry sits under one top folder `<repository>-<tag>/`. Under
      it `VERSION` is there, the tag on its one line, and `COMMIT` and
      `LICENSE` are there, each a regular file; the program is there
      once, a regular file under `bin/`; every other entry sits under
      `plugin/`, and no file sits directly under it. Further programs are
      there only with `PROGRAMS`, a regular file, which ends with a
      newline, names every file under `bin/` once, sorted, and nothing
      that is not there, and whose every digest holds; with one program
      there is no `PROGRAMS`. Where there are several, each one's mode in
      the archive is 0755, with no setuid, setgid or sticky bit. With the
      main one they are eight at the most, and all together stay under
      the cap for one. A vouching party that takes one program alone refuses a package with
      more, whole.
   6. Each folder `plugin/<name>/` is named by the host's plugin name
      grammar and holds `tehas-plugin.json`, which holds each key once at
      every depth and names `<name>` as its `name`.
   7. The claim: `requires.annex` has exactly one key, the annex's name,
      whose value is the annex release; `repo_id` is there; `commit` is 40
      lower-case hex.
   8. The root holds only `tehas-plugin.json`, `tehas-package.sha256`,
      `dist/` and `skills/`, and `skills/` exactly when the manifest names
      skills.
   9. The index ends with a newline, each line the one `sha256sum` writes,
      sorted by path as bytes, each path once and plain, never naming the
      index itself; it names every other file of the root, and every
      digest holds. The package digest is the sha256 of the index.
   10. Every plugin of the package carries one `repo_id` and one `commit`.
   11. The vouching party then writes the annex's entry of the vouched set
       (§11): `annex`, `tag`, `annex_release`, `key_sha256` and one plugin
       record for each root, with its `package_sha256`. What a host does
       with it is §11's.

*Informative:* `python3 -I tools/annex_package.py pack` writes the
tarball named for the repository, with its top folder and the
files at its top, and its `.sha256`, from the repository, the built
program or programs and the claim's three inputs, the same bytes every time, and
checks them before it writes. `python3 -I tools/annex_package.py check` runs steps 1 and 3 to 11
on a tarball, the signatures aside, and prints the vouched entry it earns.
It reads the tar headers itself, as the vouching party's reader does, and
refuses each form the two could read apart, so what it takes the
vouching party takes, a package with several programs only one that takes
several. Both commands also refuse a program that is an
ELF file for another machine than the tarball's name says; the tool is
stricter here than the steps. It leaves the signatures to minisign:
`minisign -V -H -p <key> -m <file>`, with the trusted comment it prints
compared with the line above. Its tests pack a template annex of their
own, so nothing in this route is any one annex's.

*Checked:* the annex's release workflow packs with the tool, or with its
own packer whose tarballs the tool's check takes, and the check is run on
each tarball before it is signed. Which way an annex signs is asked in
review, with the environment's rules or the command of item 6 at hand; the
command's tests show a refusal for each of its points. What each of several programs says as its
version is the workflow's to look at: the tool runs no program, and
neither command asks. The vouching party's tests show a release
refused at each step of item 8, with nothing of it vouched for or run.

*Patterns* ([patterns.md](patterns.md) §3, §8): parse, don't validate;
fail closed; vet the artifact you run.

## 12. What a host keeps in its own spec

Not in this standard; each host specifies its own and names the
tehas-standard version it meets:

- the engine and its build (tehas: StarlingMonkey through componentize-js,
  on wasmtime), its caches, how the operator is run and sandboxed;
- the default limits (memory, time, sizes, quotas, failures before a
  pause, model tokens per day) and their settings;
- its settings and commands for plugins, their exit statuses;
- how it signs a person in, its gate and its view policy in detail;
- the code hosts it fetches release packages from, its caps on a
  package (entries, unpacked size), and its package cache;
- the vetted list's signing (tehas: Sigstore keyless, the allowed identity
  in `api/plugins-signers`), its audit pipeline, the fetch of private
  repositories;
- the agents it loads cycle plugins into, their roles for `cycle:<role>`,
  how it puts `dist/agent/` in a cycle's sandbox, and the settings whose
  host value wins over a product's for a cycle plugin (§2b);
- its own extra grants and kinds;
- for embedded annex plugins: which program is its vouching party, its
  name for each annex's program (§11a), the shape of the requires file
  and what fits, its caps on a package, how it takes the annex's release
  key and learns of a key change, the delivery path on which the host
  takes the vouched set, and how the host learns that an annex was
  turned off, removed or released again;
- for views: the context's field names and their grammar, the route
  of a page view, and which of the manifest's placement fields its dock
  and its bar read, and how (§9);
- for embedded UI plugins: the view port's `request`, `response`,
  `subscribe`, `event` and `end` messages, their schemas and limits, how
  the host relays them over the annex's bridge, the names of the session
  header that presents the signed in person to the annex, of the header
  that carries the framed version and of the one that carries `reload`,
  and the page's own header on a relayed call (§9; tehas:
  tehas-app/tehas-factory#4485).
- for skills (§3c): which agents it offers a plugin's skills to, how it
  presents them, how it tells apart two plugins' skills of one name, and
  the sandbox in which a blessed plugin's skill scripts run.

## 13. A conformant plugin

- [ ] `tehas-plugin.json` says `"plugin": 3` and passes the host's schema.
- [ ] Each view names its method and what it reads and does, and the package
      passes `tools/ui_plugin.py` in its CI ([std6/views.md](views.md) §14).
- [ ] `src/` holds the source of all its own code; `dist/` is built from it
      and never tracked.
- [ ] Each release carries one release package, built, packed and attested
      by its release workflow from the tagged commit (§3a); for our own,
      it rebuilds to the same digest. An embedded annex plugin ships in
      its annex's release package instead (§11).
- [ ] `dist/` passes the host's checks (`tehas plugin check`) in its CI.
- [ ] Every host function it calls is covered by its asks; it asks for no
      more than it uses.
- [ ] A view has its prototype and oracle (coding standard R15), kept
      with the plugin, and a sync check that runs the same scenarios on
      the prototype and the built plugin (§9): MUST for our own, SHOULD
      for a third-party plugin.
- [ ] Its views reuse existing code, use native features and review
      Modern Web Guidance 1.x, named in its `AGENTS.md` (coding
      standard R16).
- [ ] A `component` view is static HTML or one custom element on the kit;
      its vendor libraries are verified.
- [ ] Its WebAssembly modules keep their name sections (a vendored one: its
      upstream hash).
- [ ] Its tests run in the engine with fake host functions.
- [ ] Each skill is one folder `skills/<name>/` in the Agent Skills
      format, named in the manifest, holding only `SKILL.md`,
      `references/`, `assets/` and, in a blessed plugin only,
      `scripts/`: Python or Shell, type-checked, tested in
      `src/skills/<name>/`, installing nothing (§3c). An annex's
      skills: in an embedded plugin, at `plugin/<name>/skills/`.
- [ ] It reaches models only through `model.chat`.
- [ ] Our own: the pointer `.tehas/tehas.toml` (an embedded annex plugin:
      its annex's), at `"v3"` or later,
      architecture test green. A third-party plugin SHOULD keep the same
      file.
- [ ] An embedded annex plugin: every item in its own root
      `plugin/<name>/` under the annex's top level `plugin/` folder, in
      the repository and in the package, a §3a root in the package; no
      version of its own; a UI plugin keeps its prototype in
      `plugin/<name>/prototype/` and its scenarios in
      `plugin/<name>/prototype/oracle/` (§9, §11); its
      annex's repository open source before the first annex release
      whose package carries a plugin is vouched for (§3a); packed into
      each architecture's program tarball with its claim and index, and
      signed with the program, as §11a says.
- [ ] An adapter plugin: on the vetted list or embedded in an annex,
      `kind: "adapter"`, asks `http` and nothing a view, schedule, hook,
      tool or gate needs; built as JavaScript or as one component whose
      imports are exactly the adapter world.
- [ ] Our own: each release has the evidence its trust level asks for
      (§11), and its manifest states no level.
- [ ] A cycle plugin: on the vetted list and blessed for `kind: "cycle"`,
      or embedded in an annex; asks only `cycle:<role>` and never for a
      role that reviews;
      `dist/agent/` holds all the agent loads, every third-party package in
      it verified, and downloads nothing when it runs.

## 13a. A conformant host

*Informative.* A host author's route through this standard. Each row
names when it applies, the section that rules it and the evidence that
section names. The sections hold the requirements and their exceptions;
this list adds none. An adapter plugin keeps the guarantees except where
§2a says otherwise, a cycle plugin except where §2b says otherwise, and
an embedded annex plugin except where §11 says otherwise, so a host that
runs them reads those sections before §2's tests.

| Applies to | Section | Evidence named there |
| --- | --- | --- |
| Every host | §2, the guarantees | A test of each guarantee on a running host, each named in the host's spec |
| Every host | §3a, packages from a release | Tests refusing a package for each archive rule, an index that does not match, a digest other than the approved one, a manifest other than the tagged commit's and a pin whose commit has no release |
| Every host | §4, the manifest | The closed schema in the host's `api/`, refusing a manifest that does not fit and an unknown `"plugin"` number |
| Every host | §5, capabilities and grants | Tests refusing an unknown name, showing that turning a plugin on gives no grant an admin gives by hand, an embedded annex plugin excepted (§11), and that a commit asking for more keeps the last that fits running |
| Every host | §6, the host API and the request gate | The host side generated from the WIT in `api/`, a surface list that only grows, and request gate tests refusing a request outside a plugin's destinations |
| Every host | §7 and §8, `dist/` and WebAssembly modules | The host's check of `dist/` at vetting and before every deploy, and a module's binary read at every deploy |
| A host that shows views | [std6/views.md](views.md) §14 | The host's tests in that table, in each browser it supports |
| A host that serves views | §9, views | The kit export check of each compiled import, a frame policy the host writes from hashes, and its tests of a view file served with no session and with `Access-Control-Allow-Origin: *`, and of every other address of the plugin without them |
| A host that serves views | §9, the context and placement | Tests of the context sent on each ready before the output with exactly its fields and nothing of the person, a part out of its grammar loading no view, and a page view at its own route in one frame the size of the page, never framed in a bar or a dock |
| A host that relays an embedded UI plugin's calls | §9, the relay, the person and the framed version | Tests of a path refused off its rule, a call reaching the annex's bridge with the key and a session of the person and nothing else of the browser's headers, a call that is not the page's own refused, the framed version carried, and `reload` ending the call and drawing the host's note and press outside the frame |
| An annex whose embedded UI plugin's calls a host relays | §9, the person and the framed version | The annex's tests of a call through its bridge taken as the session's person, nothing a view sends read as the person, and a call at a framed version it does not serve answered `reload` before any read or write |
| Every host | §10, events | A test of the event list showing no event under `plugin-` or `annex-` |
| A host that runs our own or blessed plugins | §11, trust | The audit record and provenance of each entry, and the tests §11 lists for the vetted list, its expiry, blessing and the signing job |
| A vouching party | §11a, what a vouching party checks | Tests refusing a release whole at each step of §11a item 8, with nothing of it vouched for or run, and the vouched entry it writes, `annex_release` included |
| A host that runs embedded annex plugins | §11, embedded annex plugins | Tests showing an embedded plugin in a vouched annex package running with full access, the same plugin installed on its own or sideloaded refused at the read and getting none of it, a plugin whose repository id, commit or package digest differs from its vouched entry getting no standing, an annex refused whole, naming the kind and the holder, when its embedded plugin asks an answer kind another plugin holds, at turn on or at a new release's vouch, each annex carrying one refused whole, naming the kind, when two embedded plugins asking one kind would turn on together, and the standing ending with the annex |
| A host that runs adapter plugins | §2a, adapter plugins | Tests refusing `kind: "adapter"` from a plugin that is not blessed and a request outside the routes of the port call in flight |
| A host that loads cycle plugins | §2b, cycle plugins | Tests refusing `kind: "cycle"` from a plugin that is not blessed and `cycle:<role>` for a role that reviews, and the cycle and vetting tests §2b lists |
| A host that allows sideloading | §3b, sideloading | Tests refusing a sideload for each package rule, each §7 and §8 check, `kind` `adapter` or `cycle` and sideloading off, and showing the not-verified mark on the approval, the list and a view, outside the view's frame |
| A host that takes uploads over MCP | §3b, over MCP | Tests of an MCP upload that only checks, and of an MCP install refused while its setting is off and when it asks beyond the admin's grants |
| Every host | §12, its own spec | The host's spec, naming the tehas-standard version it meets and each item §12 lists |
| Every host | §14, hardening | A host test of each item, on the operator and in the supported browsers, and the spec's list of how each process is confined |

## 14. Hardening

A host treats every plugin as untrusted code, on the server and in the
browser: no static check proves a plugin harmless, so the host controls
every capability it hands out and checks it at run time.

**On the host (the operator):**

- **Plugin code runs apart from the core.** The trust boundary is plugin
  code against the core. The processes that run plugins (tehas: the
  operator, and the adapter host for adapters) each run as an operating
  system user of their own, never the core's user, and reach the core
  only through its sockets.
- **A cycle plugin is confined as the cycle is.** It runs in the cycle's
  sandbox and never in a process of the host's; the host's confinement of
  a cycle (its user, its network rules, its credential) is its boundary.
- **Confined by the operating system, too.** A process that runs plugins
  and needs no network gets none, by a kernel rule, not only by the
  engine's interface; the one that serves `http.request` may send only to
  the TLS port, and the host lists in its spec how it confines each.

- **A narrow repository view.** An input grant gives a prepared view, never
  the clone: tracked files at the commit only; `.env` and `.env.*`, private
  keys, credential and token files and `.git/` left out by default (a
  repository may add paths, never remove these); symlinks resolved while
  the view is prepared, one that leaves the view or reaches an excluded path
  left out; `fs.*` and `git.*` behind the same view.
- **A deadline on every host call.** Epoch and fuel interrupt WebAssembly,
  not a blocked host function, so each host function has its own deadline,
  enforced by the host.
- **Budgets per run** on host calls and bytes read, beside memory, time,
  fuel, output and model tokens. A spent budget fails the call.
- **Output is untrusted data.** Everything a run returns is bounded and
  escaped before anyone sees it: terminal control sequences stripped,
  Markdown and HTML escaped, links only as text or to the plugin's own view.
  The one output shown as HTML is the page of an `html` view, cleaned against
  the HTML list first ([std6/views.md](views.md) §4).
- **No precompiled code from a plugin.** The host compiles every module
  itself. `dist/` holding precompiled or native code is refused; the host's
  compiled cache is its own, and each entry's hash is checked before it is
  loaded.
- **A versioned interface.** The host API's WIT package carries a version
  (`tehas:plugin@2.0.0`). Its major is its own: manifest number 3 changes
  views, not what a run may call. The host's spec names which it offers. Its
  functions are on the host's surface list, so they only grow within a
  major.
- **No secrets out.** What a run returns is scanned for secret patterns and
  redacted before it is published.
- **`http.request` is fenced.** Only an adapter plugin's, or a driver's under
  `net:`, only to an origin granted to it (§6), only on a route of the port
  call in flight (a GraphQL request only as a persisted operation, by
  name and document hash), the credential only to an origin marked for
  it, within the destinations the host's configuration leaves (§6); the credential is the
  host's and never enters the engine; each call has the host-call deadline,
  and a run has a request budget, a page limit, and caps on body size and
  time; every request is recorded (origin, method, path, status, size,
  time), never its credential.
- **Names and keys are the host's.** A plugin never resolves a name or
  picks a certificate: it hands the host a request, and the host vets it
  and makes it. With an upstream set, all of it goes through the
  upstream: the host resolves no supplier name and connects only to the
  pinned upstream, whose public key (SPKI) is pinned. With no upstream, it
  goes direct, and how the host resolves is its own; it connects to
  the address it checked, and refuses loopback, private, link-local,
  multicast and cloud metadata addresses, first and on every redirect.
  TLS is verified against a root bundle the host pins, never the system
  trust store, which is what makes a spoofed name harmless.
- **The connection itself.** TLS 1.3, or 1.2 with AEAD suites only; no
  0-RTT early data, so a replayed write cannot repeat. The SNI and the
  certificate are checked against the approved name. Proxy settings from
  the environment are ignored. Every outbound request leaves through an
  egress process of the host, run as a user of its own, where the request
  gate runs; a host may keep one for the server side and one for views. A
  process that runs plugin code, or only relays a view's requests, never
  connects out itself.
- **The upstream.** The host and its upstream authenticate each other by
  mutual TLS alone: a client certificate per host, bound to its key, and
  the upstream trusted by its pinned key set and its name, with no public
  CA chain needed. No key in a header stands in for it.
  - **A call that acts as a person** goes through the upstream with the
    person's own short-lived credential, which the host attaches; the
    upstream forwards it untouched and never puts its own in its place.
    A sign-in's code exchange is a route of the upstream, which holds the
    client secret.
  - **The upstream is no open proxy.** It enforces, itself, the vetted
    entry's origins, or for an embedded adapter plugin the origins of
    its manifest in the vouched package (§11), for each credential
    class, and refuses anything else. The host hands the upstream an
    embedded adapter's origins from the vouched manifest whose digest
    it recomputed, never from the plugin at run time.
- **Bodies are capped as read.** An answer's size cap counts the bytes
  after decompression, and only `gzip` or `identity` encodings are
  accepted.

**In the browser (a `component` view):**

- **The frame is a sandbox.** The host's element frames the view in an
  `<iframe sandbox="allow-scripts">` without `allow-same-origin`: an opaque
  origin with no cookies, no storage and no session; no popups, forms, top
  navigation, downloads or modals; a CSP of `default-src 'none'` with
  scripts and styles by hash and `connect-src 'none'`, always. Its one
  channel is
  `postMessage` with the host element, which sends the granted data and
  checks every press and result against the plugin's grants before acting.
  Every message is typed and versioned and checked against the host's
  schema in its `api/`; one that fails is dropped. A press names one of
  the manifest's `actions`, carries a single-use nonce the host issued
  (with its last message to that load; a view never makes one) and
  arguments under that action's schema, and its answer goes only to the frame load that
  pressed, never into the output other viewers see.
  - **A frame is known by its port, never its origin** (a sandboxed frame's
    origin is `null`). The host element transfers a fresh `MessageChannel`
    port on each load and listens only on it; a new load revokes the old
    port and its nonces, and the view's kit takes messages only on its
    port. So no frame can speak for another.
  - **Caps** on a message's bytes and on messages per load, and one press
    in flight per load.
  - **A press that acts as the person** (it files under the person's name
    or uses the person's credential) needs a confirm drawn in the host
    element's own page, outside the frame, naming the action's manifest
    label. A nonce proves a message is fresh, not that a person clicked.
- **A view's network is only through the host, over its port.** The
  frame never connects anywhere. With `net:`, the kit carries the view's
  requests over the load's port to the host element, which is the host's
  own code in the host's page; it hands them to the request gate, which
  makes them. There is no proxy address in the frame's policy, no load
  token and no CORS answer. The kit maps a URL to an origin id (a
  relative one to `parent`) and an unmapped URL is refused. No `Cookie`
  or `Authorization` comes from the view, and no `Set-Cookie` goes back.
  A host gives a view `net:` only once its own spec says how a view's
  network runs and how it was checked in the browsers it supports; until
  then it gives no view `net:`.
  A view gets no credential, with one kind of exception, for our own
  signed plugins only: an origin the vetted entry marks for a view
  credential gets a read-only credential
  narrowed to the one target, for reads only. Unlike an adapter's
  persisted operations (§2a), a view's GraphQL read may be a query the
  view writes: one query operation per request, never a mutation, under a
  depth and a cost cap the host sets, and a budget per load;
  writes from a view go only through persisted `actions` with the
  person's confirm. An embedded annex plugin has no vetted entry, so in
  this version its views get no credential.
- **Devices take two keys, and a vetted plugin.** Every device and powerful feature is denied by
  `Permissions-Policy`, unless the manifest asks `device:<feature>` and an
  admin grants it (an embedded annex plugin holds it with its annex, §5);
  then the host element itself uses exactly that feature, the browser asks
  the person, and the element shows a lasting sign naming the plugin while
  the device is in use. The frame gets no device: what is recorded reaches
  the view as a `stream` ([std6/views.md](views.md) §9).
- **WebAssembly in the browser is boxed third-party code.** A view module MAY
  draw: its imports MAY bind web APIs through the plugin's own script, since
  the frame is the boundary, and vetting lists them
  ([std6/views.md](views.md) §6). It runs on the frame's main thread, or in a
  dedicated worker that the frame starts from a `blob:` URL (an
  opaque-origin frame can start no other), so the worker runs under the
  frame's own policy. Classic or module is the host's choice, by what
  the browsers start in a sandboxed frame (a `blob:` module worker fails
  there in at least one engine today). Either way it runs under that
  policy, `connect-src 'none'` included, with
  `'wasm-unsafe-eval'` only for a view that declares modules: no network,
  and in a worker no DOM. The host hands over the module's bytes on the port. A vendored codec is
  verified by its upstream hash and meets the same rules.
- **A result reaches the host only through the host element**, under a
  grant, checked for type and size. A plugin never uploads anything itself.

*Checked:* each item is a host test, on the operator and in the browsers
the host supports; the host's spec lists how it confines each process and
which test shows each item.

*Patterns* ([patterns.md](patterns.md) §4, §8, §9): defence in depth, sandboxing in WebAssembly,
timeouts and bulkheads, origin isolation.

## Open for the owner

- **The rest of the views' questions** are at the end of
  [std6/views.md](views.md).

- **Plugin events carried by the host.** A manifest field declaring a
  plugin's events and schemas, the host checking and carrying them,
  `hook:after:<event>` on another plugin's event, pages and limits. The
  subjects are reserved now (§10); the mechanism is a later minor. Its
  shape is set: a carry, not an originate. The plugin or the annex
  originates its events under its own subject; a host that carries them
  never raises one of its own under `plugin-` or `annex-`, and its own
  event list holds neither (contracts §2). Until the mechanism is
  specified, no host carries a plugin's or an annex's event.
- Whether `kind` is one shared list in this standard or each host's own,
  so whether one plugin can serve two hosts with one manifest name.
  `adapter` (§2a) and `cycle` (§2b) are the standard's; the other kinds
  are still open.
- Whether "signed in, always" (guarantee 7) stays a guarantee of the
  standard. It is drafted as one.
- **The WASI version.** The engine imports WASI 0.2 interfaces (random,
  clocks, poll), while wasi.dev lists WASI 0.3 as current and 0.2 as
  superseded (checked 2026-11-25). The standard names WASI only for a
  module's imports (§8: preview 1 for a driver's core module; random and
  the clocks for an adapter component). Which version the engine imports
  is the host's spec, and moving it is the host's change.
- Whether a second plugin host meets this standard in v3 or in a later
  version.
- **Advisory grants.** `issue:advisory`, an admin's grant to file one
  issue per package and advisory with public facts only (package, advisory
  id and link, installed and fixed versions; a daily cap), and the input
  grant `feed:advisories` it reads. Not in std6; a later minor adds them
  once the owner decides.
