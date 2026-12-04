# Changelog

## v2.1

Tagged 2026-11-30 at 9d0d86f. A repository that follows it links
`https://github.com/tehas-app/tehas-standard/tree/v2.1/v2.1` from its
`AGENTS.md`.

- tehas's own metadata moves to `.tehas/` (v2.1/coding.md §4.1): the
  pointer `.tehas/tehas.toml` and the checks `.tehas/architecture.toml`.
  The script reads each there, else at the root, and refuses both copies
  at once. With `--base`, the move is compared with the base's root files.
- The check libraries (§4.2): tehas-standard defines the checks it
  shares, one library per language profile, and each repository keeps
  their scope and counts in a check of the same id. The script merges them
  by id, and refuses a repository check that redefines a library key.
  [v2.1/checks/rust.toml](v2.1/checks/rust.toml) holds `github-rest`,
  `gh-argv`, `raw-statuses`, `docker-argv` and `systemd-calls`. A
  repository at v2 that takes them keeps every count. Tests and the rules
  for tests stay in each repository.
- The pin (§4.3): `[checks] profiles` and `[sha256]` in the pointer. Each
  vendored library and script is tracked, the file itself, and has its
  sha256, or the run stops. A repository vendors only what it runs. CI
  fetches nothing.
- Taking a version (§4.4): `tools/dot_tehas.py sync --version <tag>`,
  and `tools/dot_tehas.py migrate` for the move. Both are deterministic. A
  version that changes a library pattern names the counts that move, and
  the repository re-measures. With `--base`, the base's checks are read
  with the base's libraries.
- Counts that move in this version: none.
- Later, not in v2.1: `untyped-signatures` and `untyped-fields` as the
  script's built-in standards, and `git-argv` as one definition, under the
  upgrade rule (tehas-app/tehas-standard#45).

## v3 (draft)

- Plugins ship as release packages (plugin standard §3a; owner,
  2026-12-04). A plugin's release workflow builds `dist/` once from the
  tagged commit, on a hosted build platform, and attaches one gzipped
  tar, `<name>-<tag>.plugin.tgz`, holding the manifest, `dist/`, the
  skill files and an index of their sha256 sums. The package digest (the
  index's sha256) is what the vetted list, an admin's approval and a
  default entry name; the host fetches the package for a pin and runs it
  only at that digest. `dist/` is no longer committed, and a tracked
  `dist/` is refused. The audit rebuilds the whole package from source,
  not only the WebAssembly modules, and our own plugins must match; our
  own packages carry SLSA v1.1 Build Level 2 provenance. The coding
  standard's R14 check, the `plugin` CI job, the vetted list's entry and
  the "vet the artifact you run" pattern say the same. Why: what a host
  runs is known to be compiled from the source at one commit by a build
  anyone can repeat, and built code leaves the repositories' history.
- Sideloading (plugin standard §3b; owner, 2026-12-04). An admin may
  upload a third-party plugin's release package where it has no
  repository the host can reach. The host (the factory, or the industry
  for its factories) checks it against §3a, §4, §7 and §8 and refuses one
  that fails; it is pinned by digest, never on the vetted list, never
  blessed, never an adapter or cycle plugin, off unless the admin turns it
  on, and marked "not verified" on its approval, in the plugin list and
  on each view, drawn by the host outside the view's frame. For testing,
  a host may take the upload over MCP under an admin's sign-in: it only
  checks by default, and installs only with a setting the admin turns on
  in the host's own interface, within grants the admin sets there.
- v3 carries v2.1's repository machinery forward: the `.tehas/` layout
  (pointer, checks, vendored libraries), the pin (`[checks] profiles`
  and `[sha256]`, repository conventions §1.3), and taking a version
  with `tools/dot_tehas.py` (§1.4). The v3 check library is
  [v3/checks/rust.toml](v3/checks/rust.toml). An earlier draft of v3 had
  slipped back to root files and dropped the pin while the script had
  always read `.tehas/` first and required the pin from v2.1 up; the
  text now says what the tooling checks.
- `tools/dot_tehas.py` writes AGENTS.md's standard link at the fetched
  tag, `tehas-standard/tree/<tag>/<version>`: earlier it named a branch
  the standard does not have (`tree/v2/v2`, `tree/v2.1/v2.1`), since a
  version's tag is its date. Existing repositories take the corrected
  link when they next migrate or sync with `--ref`.
- The v2.1 wording, whole in v3, so a repository pinning v3 has
  everything a v2.1 adopter has: the move is compared with the base's
  root files under `--base`; the no-two-copies refusal holds also when
  `--config` names either path; only a later version drops the root
  fallback; a library check that no repository check names counts
  nothing; a named library with no hash is refused; that each script a
  repository runs is pinned is checked in review; the library counts in
  the shell scripts a repository names in `files`; and taking a version
  carries the deterministic move and the upgrade rule: a changed
  library pattern is re-measured, each moved `max` with a `why` naming
  the version, and the base's checks are read with the base's own
  libraries, held to the base's own pin, where a base library that is
  missing, differs or cannot be read stops the run (repository
  conventions §1, §1.3, §1.4).
- Plugin and annex standards, checked against the platform tickets and
  the host spec: the conformance list names the pointer at
  `.tehas/tehas.toml`; the Open plugin-event item now names its shape,
  a carry and not an originate (the plugin or the annex originates
  under its own subject; a host that carries never raises under
  `plugin-` or `annex-`, and its own event list holds neither), and
  says plainly that no host carries such an event until the mechanism
  is specified. No rule left the draft.
- Tagging becomes stamping (`scripts/tag.py`, carried by #63): the date
  tag is a hard timestamped snapshot made whatever the references say,
  its note carries the version's changelog entry and the round's
  verdict, so a stamp says plainly whether it was stamped verified or
  unverified. Conformant is a label the references grant in a clean
  round, never by the stamp alone; the standing verdict lives in the
  version's row. Within a line nothing leaves on a minor: a minor adds
  and refines, a removal or a breaking change opens a new major. The
  reference example uses the app's own numbers (`v13.3.7` declaring
  `v2`, `v13.3.8` declaring `v3`): the numbers say nothing about the
  standard, and the reference for a version is the latest release that
  declares it.
- Versioning becomes two eras (`VERSIONS.md`, `AGENTS.md`, `README.md`,
  `proposals/v4-living-line.md`): `v1` to `v3` stay frozen copies,
  declared history that the new rules never reach back to. From `v4` a
  major is one living directory and a minor is a change to it plus a
  stamp: the named tag (`v4.1`) and the date tag on one commit, the
  first stamp of a line being `vN.0`. The bare `vN` is the line's
  head, fast-forwarding onto a stamp only when its round was clean.
  Reading the standard is reading main, always valid; following a line
  with a pointer pins verified stamps, `version = "v4"` for the head
  and `version = "v4.1"` frozen, and every run records the stamp a
  line resolved to. A follower's vendored files that lag the head fail
  naming the sync. The line between the eras: v3 stamps under the old
  scheme and the living line begins with `v4`, the owner's §8 ruling of
  2026-12-03.
- Proofs before a final tag (repository conventions §7): a part with
  Rust code keeps Kani proofs beside the code and runs all of them in its
  release gate. A final (`vX.Y.Z`, no prerelease part) is tagged only on a
  green gate run with every proof, on that exact commit, with no option to
  skip them. The proofs run last, once every other check of the gate has
  passed. Alphas, betas and release candidates may be tagged without
  them. A part with no proofs yet writes a departure naming what it will
  prove first.
- The prototype is the oracle (coding standard R15): a repository with
  pages, and a plugin of ours with a view, designs its interface first in
  `prototype/index.html` with sample data and keeps its behaviour as named
  scenarios in `prototype/oracle/`, run on the prototype and on the built
  pages. Where they disagree the build is wrong, unless a decision changes
  the prototype first, in the same pull request. Three steps: bring the
  prototype up to the build, design in it fast, build with every check.
  An `oracle` CI job, a review question, `prototype/` in the files a
  repository keeps and in the starter; SHOULD for other plugins. Patterns
  §9 adds test oracle and specification by example. The script does not
  check R15 yet: it accepts rules R1 to R14 at v3.

- One UI layer (architecture rule A7): only the industry serves pages to
  people; every other part offers APIs, and its screens are views it
  declares (A2UI surfaces, plugin views) that the industry draws in one
  shell. A page a part served before v3 may stay until its next major,
  with no new features; the host bridge is frozen. A review question for
  A7; R11 notes it; the plugin standard's host term and its open
  questions follow it; patterns §9 adds micro frontends in one application
  shell.
- Public and private external APIs (contracts): a private API, read only
  by our own private parts, may change in any release, with its readers'
  exact version pins and the manifest of versions that work together; C3's
  "only add", C4 and A4 bind the public ones. §2 marks each seam.
- An expired list and the adapter (plugin standard §11): when the list has
  only expired, the adapter commit the host last approved keeps running,
  with a warning. Nothing new is approved, and a cycle plugin is still
  skipped. Unsigned and badly signed lists, lower serials and revocations
  are handled as before.
- Blessing without a required review (plugin standard §11): a host may
  name a reviewing account or none. With none, a blessing rests on whoever
  can merge to the protected default branches, and the host's spec says
  so. Pull requests only, no bypass, the merged tree equal to the pull
  request's, and the settings check in CI stay required.
- Cycle plugins (plugin standard §2b): a blessed plugin of `kind:
  "cycle"` that the host loads into the agent of a cycle, so the agent
  gains a feature, under one term with every other plugin. It runs in the
  cycle's sandbox, never in the host's processes; it asks only
  `cycle:<role>`, given by an admin or a release's default entry; its
  `dist/agent/` package is vetted whole and fetched before the cycle,
  never during it. Guarantee 5 binds ordinary plugins, as for adapters.
- Blessing (plugin standard §11): the owner's act alone, kept in a gate
  file; it names the repository by its stable id, the kind and the most it
  may ask; only commits of the protected branch, signed only when the
  merged tree is the reviewed tree; an expired list skips blessed entries
  too. A cycle plugin is never loaded into a role that reviews, and every
  cycle's record names the cycle plugins it loaded or skipped.
- Plugin standard, ready to tag: each section says how it is checked
  and names its patterns; `issue:advisory` and `feed:advisories` leave
  v3 for a later minor, and guarantee 8 names the writes a plugin makes
  (its `/out`, its `/state`, an adapter's for the core);
  `device:<feature>` joins the grants, given by an admin; any plugin
  that asks `http` or `net:` lists its origins in the manifest; an
  endpoint plugin is exempt from the code rules; a view's GraphQL reads
  are one query, never a mutation, under the host's caps; a view gets
  `net:` once the host's spec says how it was checked; the `"v2"` bridge
  for our own plugins is gone, since §11 vets only at `"v3"` or later.
- The v3 architecture script (`tools/architecture.py`, `# tehas-standard
  v3`), after `v3/architecture-script.md`: it knows `v1`, `v2`, `v3` and
  every minor of v2 and v3 (`vN.M`, M from 1), enforces from v2 on in
  order, and refuses a later major by name. A check's rule is one of its
  version's (R1 to R14 at v3). From v3 it requires R11 to R14's checks
  where they apply, reads only `src/` for those rules in a plugin
  (`tehas-plugin.json`), checks that `AGENTS.md` names the version, and
  checks each toolchain pin (`rust-toolchain.toml`, a `versions.env`, the
  CI workflows, `package.json`) against `[platform]`. At v2 it gives what
  the v2 script gave.
- The script's reading of tracked files (issue 29): a symlink is not
  followed, a link loop is no file, a file with a UTF-16 byte order mark
  is read as UTF-16, and a check whose files match nothing warns at v2 and
  fails from v3. A base whose pointer cannot be read needs a head at least
  as high as any version that pointer spells out.
- The manifest list (plugin standard §4) names the host spec revision a
  plugin was built against and its skill files; the licence field waits
  until a host's schema has it.
- With an upstream set, every call goes through it, a person's call too,
  with the person's own credential forwarded untouched; the sign-in's code
  exchange is an upstream route; the upstream enforces the vetted origins
  per credential class; the signing job checks a blessed merge's approving
  review (plugin standard §11, §14).
- A view's worker is a `blob:` worker under the frame's policy (classic or
  module, as the browsers allow in a sandboxed frame), since an
  opaque-origin frame can start no other; the size of `bounded` is the
  host's (plugin standard §6, §9, §14).
- Plugin standard, from the host spec's revision 7: a view's network goes
  over its port to the host element and the request gate, the frame
  `connect-src 'none'` always (no proxy, no load token); blessed plugins,
  trusted like the host's code, changed only at a release or an admin's
  pin, the only home of adapters; the upstream authenticated by mutual
  TLS alone, trusted by a pinned key set; `parent` reach is not authority
  (each route names its grant, the lesser of person and plugin, no view
  writes by request); destination
  patterns optional before `net:`; audit jobs without identity, secrets
  or network, apart from the one signing job.
- Plugin network (plugin standard §2, §5, §6, §14): `net:` for either side,
  always through the host; a view's requests over its port to the host,
  no credential save a read-only one for reads;
  one destination list and one request gate for both sides; the manifest
  only asks; `methods` and a body policy per origin; the reserved origin
  `parent`; SNI and certificate on the approved name, no inherited proxy
  settings, every outbound request through an egress process of its own
  user (one for views allowed), view credentials for our own plugins
  only.
- Plugin hardening (§14): plugin processes confined by the operating system
  (no network by kernel rule where none is needed, the request server to
  the TLS port only); TLS 1.3 or 1.2 AEAD, no 0-RTT; mutual TLS to an
  upstream; body caps after decompression, `gzip` or `identity` only.
- Plugin standard: `viewer:login` joins the common grants (the pressing
  person's login from the press's session; a run holding it keeps, records,
  files and asks the model nothing); name resolution and TLS trust are the
  host's: going direct, how it resolves is its own; a pinned root bundle
  makes a spoofed name harmless; the upstream's key is pinned (§5, §14).
- Destinations (plugin standard §6): manifest origins are exact and signed;
  the host's configuration may use a leftmost `*.` label only, narrows an
  adapter, may widen other networked code as a recorded choice, and never
  adds a credential.
- The view frame (plugin standard §14): known by a `MessageChannel` port the
  host transfers per load, never by origin; the host issues every press
  nonce; caps on message size, rate and
  presses in flight; a press that acts as the person needs a confirm in
  the host's own page.
- Plugin standard: the manifest names its `actions` (press arguments under a
  schema); the view channel's messages are typed, versioned and checked,
  a press carries a single-use nonce and its answer goes only to the
  pressing frame; whether a driver may return a promise is the host's to
  say, and one that cannot settle it refuses it by name.
- The v3 script accepts a check's `rule` as any rule of the version found
  (`R1` to `R14` at `v3`), and refuses one the version lacks.
- Adapter routes cover GraphQL as persisted operations (name and document
  hash, mutations only in write methods, the target filled in by the
  host); plugin code runs as its own operating system user, apart from
  the core (plugin standard §2a, §14).
- Adapter plugins: the vetted entry carries a route table (methods, path
  templates and credential kind per port method), each origin says whether
  the credential may go to it, and a host release may ship a default
  vetted-list entry for our own adapter (plugin standard §2a, §14).
- An adapter plugin may be one WebAssembly component built from Rust,
  implementing the host's adapter world, its imports exactly that world's
  and its I/O only `http.request` (plugin standard §2a, §8). Ordinary
  plugins keep core modules only.
- The API changes tool, `tools/api_changes.py` (contracts C3): the delta
  between two commits' `api/`, for the CI job summary and the release
  notes; in a minor it marks removals and changes, in a patch everything.
- Adapter plugins (plugin standard §2a): `kind: "adapter"`, our own only,
  called by the core and never acting on their own, outside the plugins
  switch, carrying out the core's writes; their one way out is
  `http.request` to listed origins, the credential held by the host
  (§6, §14; coding standard R14). A plugin is on no host release. Views
  may be static HTML; a driver imports no `node:` module; the starter is
  `tehas plugin new`; our own plugin repositories keep `tehas.toml` at
  the root.
- Event subjects are owned: `plugin-<name>` and `annex-<name>` belong to
  the plugin and the annex, and no host raises under them (contracts §2,
  plugin standard §10). Carrying plugin events is open.
- Coding standard v3: R11 (the host's kit, verified vendor libraries), R12
  (one pinned strict checker per language, with a ratchet), R13 (pure
  models and plugin drivers, tested), R14 (a plugin uses the host's
  surfaces).
- The plugin standard, manifest `"plugin": 2`: plugins as `src/` and a
  built `dist/`, vetted by hash and run in a WebAssembly sandbox with one
  host API written in WIT; views on their own origin, one custom element on
  the kit; WebAssembly modules as pure compute; trust through a signed
  vetted list for our own plugins and a person's approval for the rest;
  grants an admin gives by hand for anything on a person's path.
  (`issue:advisory` and `feed:advisories` are not in v3; they wait for
  the owner's decision and a later minor.)
- External contracts: the plugin host API, the vetted list and plugin
  surface requests join the catalogue.
- Repository conventions move to their own page, with the `types` and
  `plugin` CI jobs and the review questions for R11 to R14 and C1 to C9.
- The architecture script learns `v3` and minors, enforces in order and
  refuses a version it does not know.
- Plugin hardening (plugin standard §14): a narrow repository view,
  host-call deadlines and budgets, output escaped, no precompiled code, a
  versioned WIT package, secrets redacted, the view in a sandboxed frame,
  devices by two keys, browser WebAssembly as boxed third-party code.
- MCP servers in the contracts: the protocol revisions a server speaks,
  each tool's input and output schema in `api/`, tools on the surface list.
- Formats: JSON Schema 2020-12 for objects, OpenAPI 3.1 for routes,
  AsyncAPI 3.0 for events (contracts C2); MADR 4.0 for decision records,
  arc42 sections for `docs/architecture.md`, Diátaxis for `docs/`, SLSA
  v1.1 Build L2 for trusted release workflows (repository conventions).
- BCP 14 key words and normative references in every file.
- Architecture patterns: v2's plus the microkernel, capabilities and least
  authority, WebAssembly sandboxing, islands architecture and origin
  isolation; each rule names the patterns it rests on.
- Each version is a directory of its own, complete, never edited once
  tagged; a minor is a full copy (`v3.1/`).
- `[standard] version` accepts minors (`"v3.1"`).
- The oracle kit, `tools/oracle/` (coding standard R15): runs a product's
  scenarios on its prototype and on its built pages, and with `--both`
  fails on any difference that is not designed, with its reason. A
  repository copies `kit/` byte for byte and checks it against
  `tools/oracle.sha256`. With a starter template and the kit's own tests,
  run in CI by `.github/workflows/oracle.yml`.
- `tools/dot_tehas.py` vendors the oracle kit for a repository with
  `prototype/oracle/oracle.config.js`, checked against the tag's
  `tools/oracle.sha256` and pinned in `[sha256]`; `sync` takes it whole.

## v2

Tagged 2026-11-26. `tools/architecture.py` at this tag has sha256
`485a7e639236c5236e542ff7fb2c9b9d815fcb7646745cbdb5c89f180cd0452b`. An
`AGENTS.md` that follows v2 links to
`https://github.com/tehas-app/tehas-standard/tree/v2/v2`.


- The architecture script counts in every tracked file: a byte that is not
  UTF-8 no longer hides the file's matches (it was read as no text). Rust
  is scanned in linear time.
- A tracked file under a directory the script cannot search stops the run
  too (exit 2), never counted as empty.
- A tracked file the script cannot read stops the run (exit 2) instead of
  counting as empty; a repair of an unreadable base pointer still keeps
  the base's [platform] toolchains when its file is TOML.
- The v2 architecture script, `tools/architecture.py`, with its tests and
  its sha256 in `tools/architecture.py.sha256`: one file every repository at
  v2 copies byte for byte to `scripts/architecture.py`. It reads each pointer
  once; a base with both pointer files counts the higher; a base whose
  pointer cannot be read lets the head repair it by naming `v2`; a run
  without `--base` compares with nothing.
- Event subjects are owned: `plugin-<name>` and `annex-<name>` belong to
  the plugin and the annex, and no factory or industry raises under them
  (contracts §2).
- Coding standard v2: R1 to R10, the knowledge map, the architecture test as
  ratchets, review questions and grading on four bands.
- The architecture standard: A1 to A6, rules across repositories.
- External contracts: C1 to C9 and the catalogue of the system's seams.
- No plugin standard.
- `[platform]`: Rust 1.x and TypeScript 7.x.
- `AGENTS.md` names the standard and its exact version first.
- The pointer is `tehas.toml` at the repository root, table `[standard]`,
  keys `url` (the standard's full URL) and `version`;
  each table of the file has one owner. Before v2 it was the one line of
  `.tehas/coding-standard`, read only for `v1`.
- JSON Schema 2020-12 for every schema; BCP 14 key words.
- Architecture patterns: the published patterns R1 to R10, A1 to A5 and C1
  to C9 rest on, each rule naming its own.

## v1

- The code as it was, with no formal definition.
