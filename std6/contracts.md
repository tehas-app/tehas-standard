# External contracts std6

Part of tehas-standard std6. The rules every external API of the tehas system
follows, and the catalogue of those APIs: between the factory, the
industry, an annex and a plugin.

**External** means used by another program or by a person outside the
repository that owns it: a command and its exit statuses, a `--json`
object, a setting, an HTTP route, an event, a file another program reads,
a schema, a host function a plugin calls. **Internal** is everything else
(a crate's items, a unit's verbs, a store's tables, a private socket
between two programs of one repository). Internal APIs are not in this
standard and are never promised: the owner may change them in any release.

**Public and private.** An external API is **public** when a reader
outside the tehas system's own private parts may use it: a person or a
program running a factory alone, a plugin's builder, a third party. It is
**private** when only our own private parts read it: the industry, the
annex plants, the end-to-end tests. Every external API keeps its
document, its schemas and its end-to-end fit (C1, C2, C5, C7 to C11). C3's
"only add" and C4 bind the public ones. A private one MAY rename, remove
or change a name in any release of its owner, when:

- the release notes list the change under "Changed", with its readers;
- each reader states the exact versions of the owner it fits, and refuses
  to run with another (fail closed, C7);
- the manifest of versions that work together (architecture rule A5)
  holds the new set before any of them is deployed.

§2 marks each seam public or private.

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
- [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html), for the releases of a part's external API (not for tehas-standard's own versions).
- [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) (Core and Validation), for every object schema.
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110), HTTP Semantics, for every external HTTP route (C13).
- [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457), Problem Details for HTTP APIs, for every refusal an external HTTP route answers (C7).
- [OpenAPI 3.1](https://spec.openapis.org/oas/v3.1.1), for every external HTTP route.
- The [HTML Standard](https://html.spec.whatwg.org/multipage/server-sent-events.html), server-sent events, for every external stream (C13).
- [AsyncAPI 3.0](https://www.asyncapi.com/docs/reference/specification/v3.0.0), for every external event API.
- The [Model Context Protocol specification](https://modelcontextprotocol.io/specification), at the revisions a server names, for every external MCP server.
- The [Component Model](https://component-model.bytecodealliance.org/) and its WIT, for a plugin host API.
- [TOML 1.0](https://toml.io/en/v1.0.0), for `.tehas/features.toml` and a settings file's `[flags]`.
- `tehas-flags` ([tehas-app/tehas-flags](https://github.com/tehas-app/tehas-flags)), its record format, generator and libraries, for C11; see § Open.
- Informative: [CloudEvents 1.0.2](https://github.com/cloudevents/spec), see § Open.

## 1. The rules

**C1. One owner, one document.** Each external API has one owning
repository and one document of its own, written for its readers, apart
from the code and from any plan: `docs/contract.md` for what is public, and
for each API a reference page (`docs/api.md`, `docs/mcp.md`, a spec under
`docs/specs/`). A reader needs nothing but that document and the schemas
to use the API. The document says who its readers are.

**C2. Schemas in `api/`, in standard formats.** Every object that crosses an external seam has a
JSON Schema (or, for the plugin host API, a WIT world) in the owner's
`api/`, with at least one sample per shape (`<name>.sample.json`,
`<name>.bare.json`, `<name>.full.json`, an edge case as
`<name>.<case>.json`). The schema and samples are tested against the code
that writes them. A reader takes the schema from the owner at a pinned
release; it never re-declares the shape by hand (architecture rule A2).
A reader's types for a language are generated from the schema, never written
beside it.

Inside the owner, a schema and the owner's types have one source, and
the other is generated from it and drift-tested, in either direction:
types generated from the schema, or the schema generated from the types
that own the knowledge. A WIT world is always the source of its bindings
([std6/plugins.md](plugins.md)). Where the schema is generated:

- **It is as strict as the parser.** It states every constraint the
  owner's parser enforces that JSON Schema 2020-12 can state, dependent
  requirements included (`dependentRequired`, `if`/`then`). Rejection
  samples, `<name>.invalid-<case>.json`, show it: each is refused by the
  schema and by the parser, beside the samples both accept.
- **What the schema language cannot state is named.** A constraint it
  cannot state (an order between two fields, no two items with the same
  key, a value that must be valid when computed, such as an ed25519 key
  that is a curve point, a rule about the clock) is named in the
  schema's `description`, enforced by the parser, and held by a
  rejection sample wherever a document can carry the bad form. That
  sample is refused by the parser; the schema accepts it, and its
  description says why.
- **The generator is pinned** to an exact version, and the generated
  schema is checked in, with a test that fails when the code would
  generate a different one. A change to the generated schema is a
  change to the contract, under C3.

*Checked:* the samples and rejection samples run against the schema and
the code in the owner's tests; a drift test for each generated side; in
review, a pull request that changes a schema in `api/` is read as a
contract change.

The formats:

*Patterns* ([patterns.md](patterns.md) §3, §6): schema first; single source of truth; contract tests from recorded samples.

| What crosses | Described by |
| --- | --- |
| an object (a `--json` answer, a setting file, an event's payload, a manifest) | JSON Schema 2020-12; each file declares `"$schema": "https://json-schema.org/draft/2020-12/schema"` |
| an HTTP route (the industry API's routes, an annex plant's routes, the host bridge) | an OpenAPI 3.1 document, `api/openapi.yaml`, whose schemas reference the files of `api/`, never copy them |
| an event API (the factory's events, the events the industry raises) | an AsyncAPI 3.0 document, `api/asyncapi.yaml`, referencing the event schemas |
| an MCP server (its tools, resources and prompts) | the Model Context Protocol specification revisions it speaks, named in its document; each tool's input and output schema as JSON Schema 2020-12 in `api/`, the same schemas the server answers `tools/list` with, tested against the server |
| a plugin host API | a WIT world |
| a command line | the command list (`api/commands.txt`) and the contract's exit statuses |

**C3. One surface list for each minor release, kept.** The owner records
its public names for each minor release of the part in a generated file of
its own, `api/surface-<major>.<minor>.txt` (`api/surface-2.1.txt`): one
name per line, its kind first, sorted. Every kind of public name is in it:
commands, flags, exit statuses, settings and values, routes, fields, labels,
event names, host functions, MCP tools with their arguments and result
fields. A name not on the list is internal or
building, and may change in any release.

- **Kept, never edited.** The file of a released minor never changes. The
  next minor starts a new file from it; older files stay beside it, so the
  surface of every release can be read without git.
- **The part's own versions are semantic.** A part's external API follows
  Semantic Versioning 2.0.0, unlike tehas-standard's own numbers: a patch
  adds no public name, a minor only adds, only a major may remove. So the
  delta between two minors of one major is additions only, and the
  release notes' "Added in <minor>" list is that delta.
- **The delta is written by a tool, not by hand.** tehas-standard's
  `tools/api_changes.py` reads two commits' `api/` (the newest surface
  list, `commands.txt` and the other lists, every `*.schema.json`: each
  field's words, but for the texts; and
  `openapi.yaml`: each route's parameters, body, answers, headers, schemas
  and security) and writes what was added, removed and changed. A part SHOULD run it:
  - on every pull request, against the base, into the CI job summary;
  - in its release workflow, tag to tag, as the release notes' "API
    changes in vX.Y.Z", with `--from`, `--to` and `--strict`, so a removal
    or change in a minor, or any change in a patch, stops the tag.

  It ends with 1 when something is not allowed, and with 2 when the changes
  could not be judged, as by a file that can't be read. Both stop the tag:
  a caller lets no status but 0 pass, and keeps it where it hands the text
  on (`set -o pipefail` before `| tee`).

  A part copies the file at a tag of tehas-standard and does not edit it;
  a change is made here.
- **The gate** fails when:
  - the current minor's file is not what the generator writes from the
    code;
  - a name of the previous minor's file of the same major is missing from
    the current one;
  - a patch release changes the current minor's file;
  - a name left out of a new major's first file is not in the retired-names
    list and in "Changed in <major>";
  - a retired name comes back.

- **Tagging forces the update.** The part's release workflow runs a
  surface step before it tags, and refuses the tag when it fails:
  - a new minor or major (`vX.Y.0`): `api/surface-X.Y.txt` MUST exist,
    be what the generator writes at the tagged commit, and, for a minor,
    hold every name of the previous minor's file. The step writes the file
    and asks for its commit when it is missing, so a new version's surface
    is always recorded before its tag;
  - a patch (`vX.Y.Z`, Z above 0): the generator's output MUST equal
    `api/surface-X.Y.txt`. A patch fixes bugs and changes no surface, so
    this step normally passes with nothing to do; a difference means the
    release is a minor, not a patch.

Command lists (`api/commands.txt`) and event lists (`api/events.txt`), where
a part keeps them apart, follow the same rule. The OpenAPI and AsyncAPI
documents (C2) carry the part's version in `info.version`.

**C4. Within a major, only additions.** A part numbers its releases by
Semantic Versioning 2.0.0. Within a major release a public name is only
added, never renamed, removed or given a new meaning: a
command, flag, exit status, setting, value, route, field, label, event
name or host function. A change waits for the next major, by expand then
contract (R9). A major lists what it changed once, in the contract's
"Changed in <major>", each change with its readers and what they do.

*Patterns* ([patterns.md](patterns.md) §5): parallel change.

**C5. Readers are tolerant, writers are strict.** A reader ignores a field
it does not know, and treats an enum value, a state or an event name it
does not know as unknown, not as an error. A writer writes only what its
schema allows; an object that fails its schema is refused at the edge and
shown as unreadable (R4). Three exceptions fail closed: an unknown field in a manifest or a grant is
refused, so a newer file never runs half read; an unknown field in a
table that narrows access (an allow list, a deny rule, a limit on a
scope) is refused, so an ignored field never widens what is allowed;
and an unknown value or field in a gate's answer holds the act, never
allows it.

A published schema says the same to a reader that validates with it. The
schema of what a part answers, and of an event it raises, SHOULD allow
fields it does not name, at every level (no `additionalProperties: false`),
so that last month's copy still takes an answer that C4 let grow. A word
that an `enum` of an answer may gain is named in its description as one a
reader treats as unknown. The schemas of what a caller sends and of
settings stay closed, and so do those of the three exceptions, a gate's
answer among them. The part's own tests hold its answers and samples to
the closed form, so that openness hides no misspelt field. The next major
of the standard makes this a MUST.

*Patterns* ([patterns.md](patterns.md) §3): tolerant reader.

**C6. Building is outside the contract.** A feature still being built is
marked `building=<feature>` on its names. Its settings, commands, routes
and fields join the list only in the release that ships it.

**C7. Fail closed, with named statuses.** Malformed settings stop the
program with exit status 78; each public command's exit statuses are
listed in the contract. A program that answers for another (a gate, a
grant, a sign-in) treats no answer as no: it holds, never allows.

An external HTTP route answers every refusal, a status of 400 or more,
in one shape: `application/problem+json` (RFC 9457). Its `status` is the
answer's status; its `title` is the refusal's sentence, as the contract
lists it; its `type` is a URN whose last word, after the last colon,
names the refusal's kind (`not-a-reader`, `signed-out`). A refusal MAY
carry members of its own beside these. The contract lists each route's
refusals with their status, kind and sentence, and the owner's OpenAPI
document names the `Problem` schema on each. A reader decides by the
status and the kind, never by the sentence, and takes a kind it does not
know as unknown (C5). The one exception is an answer a supplier's
clients read in the supplier's shape (the model gateway under a pool's
`/v1`), which keeps that shape and names it in the contract.

*Patterns* ([patterns.md](patterns.md) §3): fail closed.

**C8. Identity is the caller's, said once.** A program acting for a person
says who in one named argument (`--by <login>`) or one signed-in session;
the owner checks it against its own allowed list. No API takes a token in
an argument, a URL or a log.

A program calling another's HTTP routes says who it is apart from the
person it acts for. It holds one key for that seam, sent in one header
the owner names: `Authorization: Bearer <key>` for a single caller
(a named sender, a pool's caller of the gateway, an MCP client), and a
named header of the owner's for a caller that also carries a person
(an annex plant: its key in `x-industry-annex-key`, the person's session
in `x-industry-session`). Each scheme is declared in the owner's OpenAPI
document under `securitySchemes`, and each route names the schemes it
takes. A key names its holder and the grants it carries; the owner
checks the key, then the person, then the grant, and refuses at the
first that fails (C7).

**C9. Fit is tested end to end.** The released versions of the parts that
meet at a seam are run together before a release is tagged, and the
manifest of versions that fit is kept (architecture rule A5).

*Patterns* ([patterns.md](patterns.md) §6): end-to-end fit check.

**C10. One command line for every program.** Every program of the
tehas system with a command line keeps the same conventions, so a
person who knows one knows the rest:

1. **Help.** `-h`, `--help` and `help` print the same text to stdout
   and exit 0. It starts with `usage: <program> ...` and lists each
   command with what it does, in plain words.
2. **Version.** `--version` prints one line, `<program> <version>`,
   to stdout and exits 0; a `version` command MAY print the same. The
   version is the part's semantic version (C3); [plugins.md](plugins.md)
   §11a has the one exception, for an annex with several programs until
   its first release candidate. `-v` and `-V` never print the version.
3. **Wrong usage.** An unknown command or flag, or a missing argument,
   prints `<program>: <what was wrong>` as the first line on stderr,
   then the usage line, and exits 2. It never starts anything.
4. **Exit statuses.** 0 done; 1 failed; 2 wrong usage; 78 malformed
   settings (C7); 130 stopped by an interrupt (128 and the signal's
   number, as a shell reports it). A command's own further
   statuses lie between 3 and 63 and are listed in the contract. A
   public command whose statuses differ today keeps them until the
   part's next major, and its contract lists the difference (C4).
5. **Streams.** A command's result goes to stdout; progress, prompts,
   warnings and errors go to stderr. A command that prints a result a
   program may read SHOULD offer `--json`, with its schema in `api/`
   (C2). No colour, cursor movement or animation is written to a
   stream that is not a terminal, or when `NO_COLOR` is set and not
   empty.
6. **Errors.** A failure prints `<program>: <what failed>` on stderr
   and, where the program knows it, the next step for the person. No
   stack trace is printed unless the person asks for it.
7. **Prompts.** A program prompts only when stdin and stderr are
   terminals. Otherwise a question it would ask fails the command with
   status 2 and names the flag that answers it. `--yes` takes every
   default. An act that destroys (machines, data, a release) asks for
   its target's name typed, and `--yes` alone never passes that
   question. A person's no ends the command with status 1 and
   `<program>: not done: <what was declined>` on stderr; it has no
   status of its own, since a program that is not on a terminal never
   asks.
8. **Its own upkeep.** A program that installs itself offers `doctor`
   (each check with its result and, for a failure, its fix; status 1
   when one fails), `update [<tag>]` (the newest stable release, or the
   release named) and `uninstall` (itself and its cache, after a yes).
9. **Files.** Its settings, cache and state go under the XDG base
   directories, in a directory named after the program, unless the
   person names a path.

*Checked:* the program's own tests run the built program: the three
help forms print the same text with status 0, `--version` prints one
line and `-v` does not, an unknown command exits 2 with one line on stderr before the
usage, and with `NO_COLOR` set or a pipe for stdout no escape sequence
is written. The rest in review ([std6/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §7): the Unix philosophy;
command line conventions.

**C11. Only an unfinished feature has a flag.** Every program of the
tehas system holds a feature back the same way, whatever its language:
while it is built, and while it is experimental and a person may choose
to try it. A feature that is on by default MUST NOT have a flag: the
change that turns it on takes the flag and the code for "off" out:

1. **The record.** A repository lists every feature it ships or builds
   in `.tehas/features.toml`, one table each, `[features.<name>]`, the
   name in kebab-case. Each says its `state`, the date it was `added` and
   in a `description` what it does. A feature with no table is off. The
   state alone says whether a feature is on (item 7): the record has no
   key for a default. The record is the one source of what features the repository has; nothing else lists them
   by hand. A repository MAY write the record's `[features.<name>]`
   tables from one spec per feature with the `feature` jig
   ([repository.md](repository.md) §10); the specs are then the one
   source, and the tables between the region's anchors are not edited
   by hand.
2. **The registry.** The repository generates its registry from the
   record for each language it is written in (Rust, JavaScript,
   Python), with the generator of `tehas-flags`, and checks the
   generated files in. A drift test fails when they differ from what
   the record makes. The registry names each feature that has a
   flag as a typed name (an enum in Rust, a constant in JavaScript and Python), so code
   never spells a flag's name by hand.
3. **The library.** A program reads its flags with the `tehas-flags`
   library for its language, at a release it pins, never with a reader
   of its own (A8). The library holds the behaviour of this rule; one
   set of cases is run by every language's tests, so the three behave
   alike.

   Until `tehas-flags` publishes its packages in crates.io, npm and
   PyPI, items 2 and 3 are SHOULD, not MUST. A part MAY pin a tag of
   the `tehas-flags` repository instead. A part that generates its
   registry or reads its flags with code of its own meanwhile keeps
   every other item of this rule, passes the shared cases of
   `tehas-flags` with that code, and lists it as a departure in its
   `docs/architecture.md` until it takes the packages.
4. **The setting.** A person or a site sets a flag in the program's
   settings (C10 item 9): in a TOML settings file, the table `[flags]`,
   `<name> = true` or `false`. A program whose settings have another
   form names each feature's setting in its record, and its parser hands
   the values to the library by feature name. A flag is read from
   nothing else: not from the network, an environment variable or
   another program's files.
5. **Read once, at one seam.** The shell reads the flags with the rest
   of the settings when the program starts and passes each, as a value,
   to the one place that chooses whether the feature is there. A decision never reads the settings itself
   (R3), and a flag is never tested at each place a feature shows (R1).
   A change to a flag takes effect at the next start.
6. **Fail closed, forgive the gone.** A flag whose value is not true or
   false is malformed settings: exit 78 (C7). A flag the release does
   not know is named in one warning on stderr and ignored, so settings
   written for an older or newer release still run; for a removed flag
   the warning names the release that removed it.
7. **A feature's life.** Each feature is in one state:

   | State | The feature | A flag set for it | Next |
   | --- | --- | --- | --- |
   | `building` | off | turns it on only in a test build (debug or lab); a release refuses it with 78 | `experimental`, `shipped`, or removed if dropped |
   | `experimental` | off | is honoured, in a release too | `shipped`, or removed if dropped |
   | `shipped` | on, with no flag | is ignored, with one warning | `retiring`, if the feature itself is to go |
   | `retiring` | on, and announced to go in the major its `removal` names (C16) | is ignored, with one warning | removed in that major |

   A building or an experimental feature's names are marked
   `building=<feature>` (C6) and are not public: turning the flag on is
   asking for a thing that may change or go. Its record says
   `retire-by`, a date at most 90 days after `added`, unless a `why`
   says otherwise; the record's check fails once that date has passed, so
   a feature is shipped, dropped or given a new date with its reason.
   Its flag is named in the part's documents as experimental and is not
   on the surface list (C3).
8. **Shipping strips the lever.** The change that makes a feature
   `shipped` deletes its flag, the seam's branch for "off" and the tests
   of that branch, and leaves the entry in the record with no flag. It is
   refused while any line still reads the flag, which the generator's
   `uses` lists. The generated registry then no longer has a name for
   the flag, so code that still reads it does not compile or load; it
   keeps the feature in its list only to give a left over setting its one
   warning. Before it, the feature has been run with the flag on, in
   the whole program and not only in its tests. A person cannot turn a
   shipped feature off: the way back is a patch, and a choice a site
   really needs is a setting of its own (item 11). Dropping a feature
   strips it the same way, and its name joins `[removed]` with the
   release.
9. **Adoption is a minor.** A part that adopts this rule records each
   feature it has as `shipped`, with no flag, so nothing changes for
   anyone.
10. **Both sides tested.** The part's tests run each seam with its flag
    off and on, for as long as it has one.
11. **Not a flag.** A choice among more than two values (a backend, a
    design) stays a setting; a value of it that is still being built is
    held back by a building feature. A grant, a choice made per person
    and an experiment on a share of people are not flags either. A
    build option (a Cargo feature) chooses what is compiled, not what a
    release does, and is not a flag.
    A flag is never the choice between an old implementation and a new one
    that does the same: the old one is replaced.
12. **Visible.** A program that offers `doctor` (C10 item 8) lists the
    flags set, with each one's state and value.

*Checked:* the record's check and the registry's drift test run in CI
(`python3 -m tehas_flags check` and `generate --check`); the program's
own tests run it with a non-boolean flag (status 78), an unknown flag
(one warning, status 0), a building feature turned on in a release build
(status 78), an experimental one turned on in a release build (it is on) and
each seam with its flag off and on. The rest in review
([std6/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §5): feature toggles; branch by
abstraction.

**C12. A feature that moves between parts.** A feature often moves
from one part to another: out of a core into a plugin, an annex or
another core. The part that offers it today is the old part, the one
that takes it over the new part. The move follows these rules, so it is
done in steps a tool can check and a person never meets the feature
twice:

1. **The pair is recorded.** The new part's record entry for the
   feature (C11 item 1) names what it replaces:
   `replaces = "<repository>:<feature>"`, the old part's feature name in
   its record. A feature the old part never recorded is first recorded
   there as `shipped` (C11 item 9). A feature
   replaces at most one feature, and a feature is replaced by at most
   one.
2. **Once for a person.** In a release set, a feature a person sees or
   uses is offered by exactly one part. The new part's feature stays
   `building`, and so off in every release, until the set in which it
   is `shipped`. In that same set the old part's feature is gone.
   A new feature MUST NOT be `experimental` beside the old one still on,
   as a twin a person could choose. A backend function no
   person sees MAY exist in both parts while the new one is building.
3. **The purge.** When the new part's feature is `shipped`, the old part deletes what it replaces in the same
   release set: the code at the seam's branch, its templates and files,
   its tests and its names on the surface list. Tooling SHOULD write the
   purge as a pull request on the old part, not only report it.
4. **Names only the set calls.** A public name the move changes (a
   route, a setting, a field) whose only callers are parts released in
   the same set MAY change with the move, in a minor of the old part, as
   an exception to C4: the old part lists each in its departures file
   beside the surface list, `api/surface-<major>.<minor>-departures.txt`,
   with the reason, and the callers move in the same set. No alias,
   redirect or stub is kept only to hold such a name. A name an outside
   caller uses (a plugin, a model client, a person at the command line,
   a host's settings) keeps C4.
5. **Copy first, then change.** The first step of a move is a copy that
   keeps behaviour: the new part takes the old part's code as it is,
   behind a `building` feature. The copy is brought up to date from the
   old part's newest release tag as the first task of the release that
   ships it, and only then do the two diverge. A check SHOULD report the
   files of the copy that differ from the old part at each of the old
   part's tags, so the update stays mechanical.

*Checked:* a release-set check, run at each tag attempt of the set (C9),
reads every part's record at the tags the set pins and fails when a
feature with `replaces` is `shipped` while its pair is still present
in the old part, when neither is offered, or when a feature a person
sees is `experimental` while its pair is on. Each part's surface
step (C3) accepts a removed name only when its departures file names it.
The rest in review ([std6/repository.md](repository.md) §9).

*Patterns* ([patterns.md](patterns.md) §5): strangler fig; feature
toggles; branch by abstraction; parallel change.

**C13. Each seam uses the transport its direction of power calls for.**
The tehas system uses four transports, each for one kind of seam, so a
reader knows how a seam is reached before reading its document:

1. **Commands, for control of a factory.** What changes a factory (a
   start, an answer, a limit, a drain, an order, its settings, a host
   message) goes only through the factory API's commands, run as the
   factory's user on its host, over a channel the host already trusts:
   the platform's exec, or SSH. Their result is the `--json` object of
   C10 item 5, their failures the exit statuses of C10 item 4. A factory
   opens no network listener that changes its state; what it serves over
   HTTP (its MCP server, the host bridge) is read only. Who may reach the
   host is who may change the factory.
2. **HTTP, for calls between programs over the network.** A route takes
   and answers JSON (RFC 9110 semantics), refuses in the one shape of
   C7, authenticates by C8, and is described in the owner's
   `api/openapi.yaml`, tested against the router in both directions: a
   route the router serves and the document lacks, or the other way,
   fails the owner's tests.
3. **Server-sent events, for a stream.** A program that pushes what
   happens to a reader serves `text/event-stream` on a `GET` route of
   its OpenAPI document. Each message's `event` is an event name of
   A3 or a name the contract lists for the stream; its `data` is one
   JSON object with its schema in `api/` (for a factory's events, the
   event envelope). The stream is described in the owner's
   `api/asyncapi.yaml` with its HTTP binding. Its contract says whether
   it replays: by `id` and `Last-Event-ID`, or not at all, in which case a
   reader reads the current state from the routes after each connect.
   A stream that ends for a reason says so in a last event the contract
   names (`signed_out`) before it closes.
4. **MCP, for agents.** A tool an agent calls is served over MCP
   (Streamable HTTP, C2's row), read only unless its contract says
   otherwise, with the keys of C8.

Two more carry a seam without a call between programs: the plugin host
API's WIT world, inside the engine ([std6/plugins.md](plugins.md)), and
a file one program writes and another reads, only where §2 lists it
(the settings a factory reads, the vetted list, the kit's files). A
seam uses no other transport (WebSockets, gRPC, a message broker, a
shared database, a file §2 does not list) until a minor of this
standard adds it here with its description format.

*Checked:* the OpenAPI and AsyncAPI documents' tests against the router
in the owner's CI; in review, a new listener, a stream outside the
OpenAPI document, or a transport this rule does not name
([std6/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §3, §7): fail closed; problem
details; pull first; rule of composition.

**C14. A new name follows the API it joins.** A person who knows one part
of an API can guess the rest of it. Before a public name is added, its
owner looks for the names of the same API that do the same kind of thing,
and the new one takes their form: the same word for the same thing, the
same order of words, the same shape of object, the same way to list, to
page, to refuse and to give a time or an identity.

- This standard's form comes first. Where it is silent, the form the API
  already has is the rule. Where neither says, the owner picks one form
  and uses it for the whole API.
- One thing has one way. A second way to do what the API already does MUST
  NOT be added, except as the new half of an expand then contract (C4).
- Where the API has two forms for one thing already, a new name takes the
  one nearest this standard, and the other is listed for the next major.
- A form that several parts need and this standard lacks is added here
  first, in a minor.

*Checked:* in review, each added public name is read beside its nearest
neighbours on the surface list ([std6/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §3): single source of truth.

**C15. An API settles before its release.** A minor's or a major's new
public names are settled during its alphas, not at their end, so its
first beta freezes an API that readers have already used.

1. **Written down from the first alpha.** The document (C1), the
   schemas (C2) and the surface list (C3) of `X.Y` hold every public name
   the release plans, from `vX.Y.0-alpha.1` on. A name not built yet is
   marked `building=<feature>` (C6).
2. **One alpha is the candidate.** The owner names the alpha from which
   every public name has the form it will keep, in that alpha's release
   notes. The whole surface is read against this standard and C14 before
   it is tagged. At least one more alpha SHOULD follow it, so a reader has
   built on it.
3. **After the candidate, names are only added.** Until the first beta a
   public name MAY still be removed or changed only for a fault a reader
   found, and the alpha's release notes list it with its readers.
4. **The first beta freezes it.** `vX.Y.0-beta.1` removes and changes no
   public name of the alpha before it, and from there C4 holds as if
   `X.Y` were released.

A release with no alpha keeps items 1 and 4 at its first pre-release. An
experiment with an API's form is done before the first alpha.

*Checked:* `tools/api_changes.py --base <the tag before> --head <the
commit> --kind minor --strict` in the release workflow, from the
candidate to the last release candidate, for a major too: it names every
name removed or changed since the tag before.

*Patterns* ([patterns.md](patterns.md) §3, §5): schema first; parallel
change.

**C16. A major matches the release before it.** A new major (`v2.0.0`
after `v1.39.5`) does what the newest release of the major before it does,
so a person who upgrades loses nothing unannounced and has only the
changes to learn. A part's first major has none before it.

1. **What it holds.** Cleanup, the removal of what was deprecated, the
   API changes C4 held back, and fixes.
2. **No new feature.** A new feature MUST NOT ship first in a major. It
   goes into a minor, of the old major or of the new one.
3. **Nothing lost unannounced.** A feature is missing from the major only
   when a release of the major before it named it as going (`retiring`,
   C11 item 7, or deprecated in the contract) and said what replaces it.
   A feature another part offers in the same release set (C12) is not
   missing.
4. **Matched to the newest.** The match is made against the newest release
   of the major before it at the time of the tag, so the fixes made there
   while the major was built are in it.
5. **Listed once.** "Changed in <major>" (C4) lists every removal and
   change, with what a reader does about it.

*Checked:* the shipped features of the two records (C11) are compared at
the two tags before the first beta and before the final: none is added,
and each one missing was `retiring`. A part without the record compares the
features its contract lists. In review, a pull request to a major that adds
a feature is refused ([std6/repository.md](repository.md) §5).

*Patterns* ([patterns.md](patterns.md) §5): parallel change; preparatory
refactoring.

## 2. The seams

Each row is an external API. Its document and schemas are the owner's; this
table says what crosses, which way, and where the reader looks.

Public: the factory API, factory settings, factory events, the factory's
MCP server, the host bridge, the plugin host API, the vetted list, the kit,
the UI layer's view contract and a plugin surface request. Private: the
industry API, the annex door, the model gateway, the upstream
protocol and an annex's wire.

The transport column names C13's: commands, HTTP, SSE, MCP, WIT or a
listed file; a plugin surface request is an issue form, not a
transport.

| Seam | Owner | Readers | Transport | What crosses | Document | Schemas |
| --- | --- | --- | --- | --- | --- | --- |
| **The factory API** | the factory (tehas) | the industry, annexes, people, scripts | commands | commands, flags and exit statuses; `--json` objects (`status`, `history`, `question`, `start`, `answer`, `limit`, `drain`, `order`, ...); `tehas api --json`, the index of the rest | tehas `host/docs/contract.md`, `host/docs/api.md` | tehas `api/*.schema.json`, `api/commands.txt`, `api/surface-<v>.txt` |
| **Factory settings** | the factory | the industry (which writes them), people | files, written by commands | the settings and their values, by the knob rule | tehas `host/docs/contract.md` | tehas `api/settings-rules.json` |
| **Factory events** | the factory | the industry, plugins, annexes | commands (pull) | the event names and each event's object, pull first (each is also a fact the factory API prints) | tehas `docs/specs/<date>-events.md` | tehas `api/event.schema.json`, `api/event-<name>.schema.json`, `api/events.txt` |
| **The factory's MCP server** | the factory | agents, the work cycle | MCP | tools, their arguments and answers | tehas `host/docs/mcp-server.md` (protocol revisions `2026-07-28` and `2025-11-25`) | each tool's input and output schema in tehas's `api/` (not yet written; the schemas live in the code today) |
| **The host bridge** | the factory (its side) | the industry, which answers it | HTTP | `/host/bridge.json` on the factory's origin: data the dashboard draws natively. Frozen under A7: it gains nothing, and goes with the factory's dashboard at the factory's next major | tehas `host/docs/api.md`, the host bridge | tehas `api/host-bridge.schema.json` |
| **The industry API** | the industry | its operator, annexes, the factories' pages, end-to-end tests | commands; HTTP; SSE; MCP | its commands and `--json` objects, its routes, its settings, the events it raises from its polls | the industry's `docs/contract.md`, `docs/mcp.md` | the industry's `api/*.schema.json`, `api/surface-<v>.txt` |
| **The annex door** | the industry | annex plants | HTTP; SSE | the industry's routes an annex plant calls, under `/annex/<name>/`: reads of a factory's queue, tickets and releases, a person's presses, the stream, each by the grant the annex's key carries; the plant's key and the person's session (C8) | the industry's `docs/contract.md` | the industry's `api/openapi.yaml`, `api/asyncapi.yaml` (not yet written), `api/*.schema.json` |
| **The model gateway** | the industry | factories, annex plants | HTTP | a model call in a supported shape (`openai-completions`, `anthropic-messages`) with the caller's budget; an endpoint's address from the industry's settings | the industry's gateway document | the shapes are the suppliers' published APIs; budgets in the industry's settings schema |
| **The upstream protocol** | the industry (its gateway today) | the factory's adapter host | HTTP | adapter requests by credential class, a mint, a sign-in exchange, the outside system's account facts; each request names the protocol version, which is 2 | the upstream's document, and this standard's [std6/plugins.md](plugins.md) §2a and §14 | the routes' object schemas in the upstream's `api/` (not yet written) |
| **An annex's wire** | the annex | its plugin, the industry that runs its plant | HTTP; SSE | the types between the plant and its plugin, and the plant's routes the industry fronts | the annex's `docs/contract.md` | the annex's `api/` |
| **The plugin host API** | the plugin host (the factory today) | plugins | WIT | the manifest, the grants, the host functions, `ctx`, a run's outputs, a gate's answer, the view's frame contract | [std6/plugins.md](plugins.md); the host's plugin spec | the host's `api/` WIT world `tehas:plugin`, `plugin-manifest`, `plugin-context`, `gate-answer`, `plugin-review` schemas. Specified, not built (2026-11-25) |
| **The vetted list** | the plugins' list | hosts | files | entries (repo, commit, release tag, package digest, grants, state), its serial, expiry and signature | [std6/plugins.md](plugins.md) §11 | the list's own schema (not yet written) |
| **The kit** | the factory | pages of every part, plugin views | files, served over HTTP | the kit's files and exports at `kit <n>`, its `.d.ts` | tehas `host/docs/frontend.md` | `solid.d.ts` (and `kit.d.ts` once the kit ships it), the kit's `MANIFEST` |
| **The UI layer's view contract** | the industry (A7) | parts, annex plants and plugins that declare views; plugin builders | HTTP | the views a part brings (components, HTML, data, frames), its list of views, and how the industry's shell shows them | this standard's [std6/views.md](views.md), and [std6/plugins.md](plugins.md) §9 for a framed view; the rest not yet written (see Open) | the A2UI schemas at the version the industry names; the view list's schema (not yet written) |
| **A plugin surface request** | the host | plugin builders | an issue form | an issue form asking the host for a surface a plugin lacks | the host's `plugin-surface` issue template (not yet added) | none |

Rules for each seam:

- **The factory knows no industry.** The factory's APIs never name the
  industry. The industry reaches a factory only through the factory API,
  its settings, its events and the host bridge.
- **Event subjects are owned.** An event name is
  `<subject>.<what-happened>`. The factory's subjects are its own
  (`cycle`, `question`, `ticket`, `change`, `factory`). The subject
  `plugin-<name>` belongs to the plugin `<name>`, and `annex-<name>` to
  the annex `<name>`. A factory or an industry MUST NOT raise an event
  whose subject starts `plugin-` or `annex-`, and its event list MUST NOT
  hold one. A plugin or annex MUST raise its own events only under its own
  subject, never under a factory's or another's. Checked by a test of the
  factory's event list.
- **An annex reaches factories only through the industry** and the
  factory API. It shows in a factory or the industry only as a plugin,
  under the plugin standard. Its plant calls the industry only through
  the annex door, under its own name, and never through another
  annex's routes.
- **A factory's data reaches an annex only as the factory API prints
  it.** The industry fetches it with the factory's command (an
  analytics copy, a status) and carries it to the plant; the plant reads
  it against the factory's schema at a pinned release (A2) and states
  the schema versions it takes, refusing the rest (C7).
- **A plugin reaches its host only through the plugin host API.** Nothing
  else exists inside the engine.
- **The upstream protocol carries version 2.** The upstream protocol is
  the industry's external API that the factory's adapter host speaks when
  the factory sends through an upstream ([std6/plugins.md](plugins.md)
  §14). The protocol is at version 2; a request names the version it
  speaks, and the upstream serves an earlier version only while a
  followed release of a speaker still needs it. The upstream is the last
  trusted program of the tehas system to hold a credential-bearing
  request before it leaves: it renders the request from the vetted route
  of the call in flight, attaches the credential, and takes every secret
  out of the answer before it answers. The host is then shown only the
  members that route names, and the plugin nothing of a secret (the
  credential port and its rules: [std6/plugins.md](plugins.md) §2a). The
  credential classes are held to the vetted routes: a class is reached
  only by routes whose credential the vetted entry marks for it, and the
  class reserved for a host's own credential calls is reached only by the
  host that opened the call, and only while that call is in flight. A
  factory's certificate gives no way to send a free request to an outside
  system from the system's address.
  *Checked:* the upstream's tests show a request of each class refused
  off the routes marked for it, the reserved class refused to every other
  certificate, and no secret of the outside system's answer in anything
  the upstream returns; a factory mints over it end to end (C9).
- **A third party writes against these documents alone.** A plugin or a
  program outside the tehas system needs nothing internal to use an
  external API.

## 3. A new external API

Before a new external API ships, its owner has:

1. the document (C1), its readers named, and its transport (C13);
2. the schemas and samples, tested against the writer, and its route or
   event entries in `api/openapi.yaml` or `api/asyncapi.yaml` (C2);
3. the names on the current minor's surface list, or marked building
   (C3, C6);
4. the exit statuses or failure answers, failing closed (C7);
5. its row in the table above, through a minor version of this standard;
6. an end-to-end check with one reader (C9);
7. its names read beside the ones the API has (C14), and settled before
   the first beta (C15).

## 4. Checklist for an extension standard

An extension standard (the plugin standard, an adapter API, the events)
is tagged into tehas-standard only when it has:

- its terms, apart from any one host's;
- its guarantees, as a numbered list a reader can rely on;
- its contracts as rows of §2, each meeting C1 to C11;
- what a host keeps in its own spec, named;
- a conformance checklist for the thing that extends (a plugin, an
  adapter);
- the decisions it rests on, cited.

## Open

*Informative.*

- **tehas-flags has no packages yet** (2026-12-05). The Rust crate, the
  npm package and the Python package that C11 names are not in crates.io,
  npm or PyPI, so C11's items 2 and 3 are SHOULD until they are. A minor
  makes them MUST again once the packages are published.
- **The UI layer's view contract** (A7). It is public, since plugin
  builders write against it, and the industry that keeps it is private.
  Its document therefore belongs in this standard, as the plugin host
  API's does, at a minor of this line once the industry's renderer is specified.
  The same holds for the kit, which today ships with the factory, once the
  factory has no pages of its own.

- **Earlier surface lists.** Parts that renamed their list at a major
  (`surface-1.0.txt` became `surface-2.0.txt`) recover the earlier files
  from their release tags when they move to v3 or a later line, as far as the tags allow.
- **MCP tool schemas.** tehas's MCP server keeps its tools' schemas in its
  code, and its surface list has no tool lines (2026-11-25). It writes them
  into `api/` and its surface list when it moves to v3 or a later line. An industry or
  annex plant that serves MCP does the same; a part that is only an MCP
  client has nothing to record.
- **The two description documents.** On 2026-12-13 one part, the
  industry, has `api/openapi.yaml`, tested against its router both ways,
  with the one error shape of C7; no part has `api/asyncapi.yaml`,
  though the industry serves streams. A part that moves to std6 writes
  both from the schemas it already has, for every route and stream it
  serves; until then each missing one is a departure in its
  `docs/architecture.md`. The host bridge, frozen under A7, takes an
  OpenAPI entry and nothing more.
- **CloudEvents.** The tehas events envelope is the host's own, frozen for
  2.x. A mapping to the CloudEvents 1.0.2 attributes (`id`, `source`,
  `type`, `specversion`, `time`, `data`) MAY be added in a minor as an
  optional binding. Making CloudEvents the envelope is a major, a question
  for a later major.
