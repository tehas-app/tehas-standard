# Architecture patterns std6

Part of tehas-standard std6. The named, published patterns the rules of this
version rest on: what each pattern means in the tehas system, where it
comes from, and which rules apply it. A reader who knows a pattern by its
name finds here how this standard uses it; a reader who does not finds
where to read it.

## Conformance language

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and
"OPTIONAL" in this document are to be interpreted as described in BCP 14
[RFC 2119] [RFC 8174] when, and only when, they appear in all capitals, as
shown here.

This file adds no requirement of its own. Each pattern is required as far
as the rules that name it require it: a pattern behind a MUST rule is
required, one behind a SHOULD rule is the default. The sources are given
for the reader; the wording here is ours, not quoted.

## Normative references

- BCP 14: [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174), the key words.
- The rules that apply the patterns: [coding.md](coding.md) (R1 to R19), [architecture.md](architecture.md) (A1 to A11), [contracts.md](contracts.md) (C1 to C16), [plugins.md](plugins.md).

## 1. Modules and knowledge

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Information hiding** | David Parnas, "On the Criteria To Be Used in Decomposing Systems into Modules" (1972) | Each design decision that may change (a supplier's shapes, a file layout, a set of state words) is hidden in one module, its owner | R1, A1 |
| **Deep modules** | John Ousterhout, *A Philosophy of Software Design* | A module's interface is small against what it hides. Shallow modules and pass-through methods are folded into their neighbours | R5 |
| **Decomposition by knowledge, not by time order** | Ousterhout, as above | Modules are grouped by what they know, never by kind of code ("all the helpers") or by the order steps run | R5 |
| **Information leakage** | Ousterhout, as above | The same knowledge in two modules is the defect R1 counts and the architecture test holds at a ratchet; front-end work searches for the existing module before writing one | R1, R16 |
| **Somewhat general-purpose interfaces** | Ousterhout, as above, held back by **speculative generality** (Martin Fowler and Kent Beck, *Refactoring*) | A port is general enough for two suppliers and no further | R2 |
| **Width counts the protocol** | Chia Network, chia-gaming, the `modularization` skill (`.agents/skills/modularization/SKILL.md`, Apache-2.0, 2026), after Ousterhout | An interface is as wide as what a caller must know: operations, data shapes, callbacks, lifetime duties, call order. One generic operation or a large context object carries a wide protocol behind a small list | R5 |
| **Design it twice** | Ousterhout, as above | A port's first design is drafted twice and read by fresh reviewers before one is chosen | review |

## 2. Boundaries and dependencies

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Ports and adapters** (hexagonal architecture) | Alistair Cockburn (2005) | A program names what it needs from outside as a port in its own terms; one adapter per outside system answers it | R2, R6, R7 |
| **The dependency rule** | the rule of ports and adapters | The core depends on nothing of the shell or the adapters; adapters depend on the port types | R8 |
| **Anti-corruption layer** | Eric Evans, *Domain-Driven Design* (2003) | An adapter translates a supplier's model into ours, so a supplier's words never reach the core | R2, A3 |
| **Ubiquitous language** | Evans, as above | Ports, events and contracts use the system's own words (`ticket`, `change`, `cycle`), not a supplier's (`issue`, `pull_request`) | A3, R2 |
| **Functional core, imperative shell** | Gary Bernhardt, "Boundaries" (2012) | Decisions are pure functions with their own tests; the shell reads, asks the core, then writes | R3, R13 |
| **Single writer** | Martin Thompson, "Single Writer Principle", Mechanical Sympathy (2011) | One module decides each change to a fact; the others read it | R17 |
| **One authority for each changing fact** | Chia Network, chia-gaming, the `modularization` skill (`.agents/skills/modularization/SKILL.md`, Apache-2.0, 2026) | Derived views are refreshed from the authority and never decide its transitions; results report the state the authority reached; a shared resource's lifetime is not its current user's | R17 |
| **Design by contract** | Bertrand Meyer, *Object-Oriented Software Construction* (1988) | An operation states what must hold before it, what holds after, and what a failure leaves; the kind of success is named | R18 |
| **Tell, don't ask** | Andy Hunt and Dave Thomas, "The Art of Enbugging", *IEEE Software* (2003) | A caller hands over intent and inputs and the owner completes the operation, never a sequence of setters and a finish the caller must know | R18 |
| **Write-ahead journal** | common practice in databases and stores | Where a crash must lose nothing, the shell writes what it will do before doing it, so a restart picks up | R3 |

## 3. Data at the edges

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Parse, don't validate** | Alexis King (2019) | Outside data is parsed into our types where it enters; past the adapter nothing untyped travels | R4 |
| **Make illegal states unrepresentable** | Yaron Minsky | Types are shaped so a wrong state can't be built, where the language allows | R4 |
| **Fail closed** | security practice | Malformed input, settings or answers are refused, never guessed at; no answer from a gate is no | R4, C7, plugin guarantees 3 and 10 |
| **Problem details** | RFC 9457, Problem Details for HTTP APIs (2023) | Every refusal of an HTTP route is one `application/problem+json` object; a reader decides by its status and kind, never by its sentence | C7 |
| **Tolerant reader** | Martin Fowler (2011), after Postel's robustness principle | A reader ignores a field it does not know and treats an unknown value as unknown. Writers stay strict | C5 |
| **Schema first** | JSON Schema, OpenAPI, AsyncAPI, WIT practice | The contract is a schema in its owner's `api/`; readers' types are generated from it; a WIT world is the source of its bindings | C2, A2 |
| **Single source of truth** | data-modelling practice; schema-first and code-first generation | A contract's knowledge has one source inside its owner, the schema or the types; the other side is generated from it and drift-tested, never kept by hand | C2, A2 |

## 4. Failure

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Define errors out of existence** | Ousterhout, as above | An adapter answers a supplier's edge cases as normal results (a label already gone counts as removed) | R6 |
| **Pull complexity downward** | Ousterhout, as above | The adapter keeps time limits, retries and budgets so its callers don't | R6 |
| **Timeouts, bulkheads, circuit breakers** | Michael Nygard, *Release It!* | Every outside call has a time limit; one failing supplier or plugin can't starve the rest; repeated failures pause the caller | R6, plugin guarantee 11 |
| **Fail fast** | Jim Shore, "Fail Fast", *IEEE Software* (2004) | A broken invariant stops the work it affects and is reported once; no fallback hides it. Expected failures stay handled | R19 |
| **Named failure outcomes** | the ports' design | A failure an adapter can't absorb reaches its caller as one of a few named outcomes (`Unreachable`, `SignIn`, `Refused`), reported once | R6 |

## 5. Change over time

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Parallel change** (expand, then contract) | Danilo Sato, on martinfowler.com (2014) | A new term goes in beside the old, readers move, the old term goes in the next major | R9, A4, C4 |
| **Branch by abstraction** | Paul Hammant (2007) | Inside a repository, a new module goes in beside the old behind one interface, and the old is removed once nothing calls it | R9, C11 |
| **Strangler fig** | Martin Fowler (2004) | Features move out of the factory and the industry into plugins and annexes one at a time, each port removing its old code from core in the same release | A small cores |
| **Feature toggles** | Pete Hodgson, "Feature Toggles (aka Feature Flags)", on martinfowler.com (2017) | Only an unfinished feature has a flag, off until a person turns it on, listed in the repository's record and generated into each language; the flag is read once in the shell and tested at one seam, and the change that ships the feature strips it out | C11 |
| **Preparatory refactoring** | Kent Beck, in Fowler's *Refactoring*: "make the change easy, then make the easy change" | A move earns its place by making a named change easier, lands as an ordinary pull request and keeps behaviour | R10 |
| **Finish the move** | Chia Network, chia-gaming, the `modularization` skill (`.agents/skills/modularization/SKILL.md`, Apache-2.0, 2026) | A responsibility moves whole, with its state, checks, retries and lifetime; the forwarding and glue the move makes needless go, and glue kept has a named removal | R10, review |
| **Ratchet** | common CI practice | Each architecture check holds today's count and may only fall; a raised count needs a written reason | [repository.md](repository.md) §4 |

## 6. Tests

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Test at the interface, with fakes** | common practice; Fowler, *Refactoring* (tests before moves) | Modules are tested through their public interface and fakes of their ports | R7 |
| **Contract tests from recorded samples** | consumer-driven contracts, Ian Robinson (2006) | Only an adapter's own tests pin a supplier's call shapes, against recorded real answers; schemas are tested against the code that writes them | R7, C2 |
| **End-to-end fit check** | common release practice | The released versions of the parts run together before a tag, and the versions that fit are recorded | A5, C9 |
| **Proofs of the core by bounded model checking** | bounded model checking, Biere, Cimatti, Clarke and Zhu (1999); Kani, the Rust model checker | Proofs beside the code show a property for every input within a bound, where tests show it for some; they run before a release candidate and a final, not on each pull request; decisions with weight are made in Rust so they can be proved | repository §7 |
| **Results reused by content** | content-addressed build caches: Nix (Eelco Dolstra, 2006), Bazel's remote cache | A check's result is stored under a key made of every input it depends on, and reused only when the key matches exactly; a fresh run at set points and a sampled re-run on the rest find an input the key leaves out | repository §7 |
| **Property-based testing** | QuickCheck, Koen Claessen and John Hughes (2000); fast-check | A model states a property and a library checks it on generated inputs, shrinking a failure to the smallest input; a small run on each pull request, a larger one before a release candidate and a final; where the inputs are few, every input within a bound | R13, repository §7 |

## 7. Composition: cores, plugins, annexes, programs

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Microkernel (plugin architecture)** | Frank Buschmann and others, *Pattern-Oriented Software Architecture*, volume 1 (1996) | The factory and the industry are small cores; additions come as plugins and annexes through documented external APIs | A small cores, plugin standard |
| **Event notification and hooks** | Fowler, "What do you mean by Event-Driven?" (2017) | An event's `after` side notifies and nothing waits; its `before` side is a gate that holds without an answer | A3, plugin standard §10 |
| **Pull first** | the events' design | Every event is also a fact the factory API prints, so a reader that polls sees what a listener would | external contracts §2 |
| **The Unix philosophy** | Doug McIlroy, foreword to the UNIX Time-Sharing System issue of the *Bell System Technical Journal* (1978): "make each program do one thing well" | Each program does one task; a second task is a second program | A8, C10 |
| **Rule of composition** | Eric S. Raymond, *The Art of Unix Programming* (2003) | Programs are written to be used by other programs: results on stdout, `--json` with its schema, named exit statuses; one program uses another through its external API or its published library, never by embedding it | A8, C10 |
| **Command line conventions** | IEEE Std 1003.1 (POSIX), Utility Syntax Guidelines; the GNU Coding Standards, `--help` and `--version`; `sysexits.h` (78 for settings); the `NO_COLOR` convention; the XDG Base Directory Specification | Every program's command line reads the same: the help, the version, wrong usage, the exit statuses, the streams, the prompts and its files | C10 |

## 8. Plugins and sandboxing

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Capabilities and least authority** | Jack Dennis and Earl Van Horn (1966); Jerome Saltzer and Michael Schroeder (1975) | A plugin can reach only the host functions its grants open; nothing else exists inside the engine. Grants widen only by an admin's act | plugin guarantees 6 and 8, §5, §6 |
| **Sandboxing in WebAssembly** | the WebAssembly and Component Model designs | Each run is a fresh instance with no ambient access to files, network or environment | plugin standard §6, §8 |
| **Defence in depth** | security practice | The engine's sandbox, the operator's own sandbox and the host's limits each stand alone | plugin guarantee 11 |
| **Vet the artifact you run** | supply-chain practice; SLSA | The host runs exactly the approved release package, by digest, built by a release workflow from one commit and rebuilt from source at the audit; our own plugins pass an automatic audit and a signed list | plugin standard §3a, §7, §11 |

## 9. Front ends

| Pattern | Source | Here | Rules |
| --- | --- | --- | --- |
| **Islands architecture** | Katie Sylor-Miller and Jason Miller (2020) | A page is server HTML with interactive islands, each a kit island with a pure model and one render file; a model imports only models and pure modules | R11, R13 |
| **Origin isolation** | the web platform's same-origin policy | A plugin's view runs on its own origin, framed by the host; a shadow root is never treated as a boundary | coding standard §6, plugin standard §9 |
| **Test oracle** | William Howden, "Theoretical and empirical studies of program testing" (1978) | The prototype decides what the built pages must do; where they disagree, the build is wrong | R15 |
| **Specification by example** | Gojko Adzic, *Specification by Example* (2011) | The prototype's behaviour is named scenarios a person would act out, run on the prototype and on the build | R15 |
| **Baseline** | the W3C WebDX Community Group (2023); Modern Web Guidance 1.x, which carries browser support for each feature | A page uses the browser's native feature, available across browsers, never an older pattern, a hand-written replacement or a library, and its author reads the feature's guide first | R16 |
| **Micro frontends in one application shell** | Thoughtworks Technology Radar (2016); Cam Jackson, "Micro Frontends" (2019) | Each part owns its screens as views it brings: an annex's components, a plugin's HTML, data or framed component; one shell, the industry's, shows them all, so a part's screen changes without a release of the shell | A7 |

## Changes from v2

The patterns of §1 to §6 are v2's. v3 adds §7's microkernel as the frame
for plugins, §8 and §9, and the front-end side of functional core,
imperative shell (R13). §9's micro frontends in one application shell
rest A7; its test oracle and specification by example rest R15, and
Baseline rests R16.

## Changes from v3

std4 added property-based testing to §6 (R13) and extended the proofs of
the core by bounded model checking to release candidates and to the
decisions with weight that a page or a plugin needs. std5 keeps both.
std6 widens what a part may bring to the shell under A7: components, HTML
and framed apps beside data ([views.md](views.md)).

## Changes from std5

std6 adds R17 to R19 and widens R5's measure, from a review of the
modularization skill of Chia Network's chia-gaming repository: width
counts the protocol (§1), single writer, one authority for each changing
fact, design by contract and tell, don't ask (§2), fail fast (§4), and
finish the move (§5).
