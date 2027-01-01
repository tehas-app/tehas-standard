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
  [v2.1/checks/rust.toml](https://github.com/tehas-app/tehas-standard/blob/2026-11-30/v2.1/checks/rust.toml) holds `github-rest`,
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
- v2 turns living at v2.1 (put 2026-12-03, ruled by the owner
  2026-12-05): `v2/` took this version's text and its check library,
  and the named tag `v2.1` on a later commit makes it the first stamp of
  the v2 line. A clean round adds its date tag and puts the head `v2` on
  it. The tags `2026-11-26` and `2026-11-30` stay as history, and
  `v2.1/` left main on 2026-12-05: the tag `2026-11-30` holds it; a pointer at `"v2"` without a stamp keeps the frozen v2. The
  four tools hold the living set as one constant each: `v2` from
  `v2.1`, and every major from `v3`.

## std6.1

Stamped as `2027-01-01.2` at 6b8cb0d, not verified: no released reference
declares std6 yet. The head `std6` sits there.

- std6 takes std5.12's text: the CI run on a pull request is its gate. An
  agent working by hand opens the pull request with its targeted runs
  quoted and does not run the changed-only check or the whole gate itself
  first (repository.md §8, the review question in §5).
- `std6/architecture-script.md` said that std6 adds three mechanical checks.
  It adds none: they are the three std5 added, and std6 keeps them. The
  script does not change. Its tests now cover a check under R18, a minor of
  std6, and a repository that goes from std6 back to std5.

## std6.0

Stamped as `2027-01-01` at 933af73, not verified: no released reference
declares std6 yet. The head `std6` sits there. A repository follows it
with `version = "std6"`, or freezes there with `stamp`.

- std6 opens as a draft: `std6/` is std5's text with one subject changed, how a
  view gets onto a page. The new `std6/views.md` holds the view rules, from
  `proposals/std6-plugin-views.md`. A7 is rewritten, the manifest is
  `"plugin": 3`, and R16 is a MUST; `std6/coding.md` §10 lists each std5 rule
  that changes. No repository can follow it before its first stamp, and std5
  is as it was.
- New in the draft: whose name counts, who sees what a press returned, how old
  a view says it is, a hash for each module of an annex's component, frames
  inside one, a page of at most 1 MiB and a style sheet of at most 256 KiB, and
  that a plugin with no view need not move to number 3.
- `tools/ui_plugin.py` holds the two sizes. The reasons for the HTML list move
  to `std6/html-list.md`.
- std6 adds three rules on who owns what a program holds while it runs,
  checked in review: R17, one authority for each changing fact; R18, an
  operation states what must hold before it, which kind of success it
  returns, what a failure leaves and what cancelling does; R19, fail fast
  on a broken invariant, with each fallback kept for a known defect listed.
  R5's width counts what crosses an interface, not only its public items.
  The review questions of R5, R7 and R10 ask about production lines apart
  from tests and generated files, test expectations rewritten to fit,
  moves left half done, and suspicious behaviour reported rather than
  changed. `std6/coding.md` §10 and §11; `std6/repository.md` §2.1, §5;
  `std6/patterns.md`, from the modularization skill of Chia Network's
  chia-gaming repository.
- The std6 script files a check under R1 to R19, with R17 to R19 asked in
  review and no check required for them (`std6/architecture-script.md`).
- The architecture script becomes std6's (`# tehas-standard std6`): it
  knows the line `std6` and its stamps and files a check under R1 to R19.
  std6 adds no mechanical check, so a repository at std6 is checked as one
  at std5; std7 is refused by name. The std6 texts no longer call
  themselves a draft, ahead of the line's first stamp.

## std5.13

- Test time is seen: the gate prints the slowest tests, and a test over 30
  seconds on the CI runner says why. A test waits for an event or a fake
  clock, not a sleep. A test that changes what the whole process shares
  runs in a process of its own or under a lock every reader takes
  (repository.md §8, two review questions in §5). std6 takes the same
  text.

## std5.12

- The CI run on a pull request is its gate: an agent working by hand
  opens the pull request with its targeted runs quoted and does not run
  the changed-only check or the whole gate itself first. A driver's rule
  holds where a driver runs the gate, and a repository with no CI keeps
  the changed-only check and one whole-gate run on the final state
  (repository.md §8, the review question in §5). std6 takes the same text.

## std5.11

- Tests while working are targeted: an agent runs only the tests of what it
  changes between edits, runs the repository's changed-only check once when
  the change is done and quotes it, and never runs the whole gate after each
  edit (repository.md §8, a review question in §5). std6's draft takes the
  same text.

## std5.10

- A fix names its cause and the module it was fixed in, carries a test
  that fails without it, and its review looks for the same defect in code
  built the same way, fixing or filing each one found (repository.md §8,
  a review question in §5). std6's draft takes the same text.

## std5.9

- The draft for std6 views settles what a manifest reader needs: the file names
  of an `html` view's page and style sheet, `modules` as names of `view_wasm`,
  one list of words for `asks`, `reads` and `acts`, `stream:<source>`, the view's
  id always in an element's name, names of up to 32 characters, addresses that
  no two plugins share, number 3 in an annex, and what an extra on a plugin
  that is not vetted refuses. `tools/ui_plugin.py` holds them. A draft still: it
  changes no rule.
- The draft HTML list for std6 is reviewed: `proposals/std6-html-list.md` gives
  the reason for each unusual entry, `main` is off the list, and the list
  gains `values`, the patterns an attribute's value must match. An address in
  an SVG `fill` or `stroke` is fetched by every browser and kept by both
  cleaners, so the draft now asks a host to check values after the cleaner.
- `tools/ui_plugin_hostile.json` and `.mjs`: 56 hostile documents, and the
  module that runs them through a host's cleaning in a browser.
- The draft `proposals/std6-plugin-views.md` takes in what the trials showed:
  the clip outside the element, the person's place and selection when a view
  is replaced, draft caps for a stream, and the host's element as the one that
  records sound. A draft still: it changes no rule.
- The feature jig's field `why` says when it is wanted: with a `retire-by`
  more than 90 days after `added` (`std5/jigs/feature/spec.schema.toml`).
  It said "with no retire-by", which contracts.md's rule for a building
  or an experimental feature never allowed: the record always says
  `retire-by`. The rule is unchanged.

## std5.8

- `scripts/check.py` refuses a named stamp of a line from std4 too
  (`std5.8`), where it knew only `vN.M`, and it names a stamp that
  VERSIONS.md's table writes and no tag holds: each date a row of a line
  from v3 writes as code is a date tag stamping a version of that line.
  A removed date tag passed before. The script has tests of its own,
  `scripts/check_test.py`. It changes no rule.
- The pages about this repository say what it holds now. README.md's
  table has a column for std5 and its layout names `std5/`,
  `proposals/`, `changelog.d/`, `scripts/collect_changelog.py`, every
  tool and the workflows. tools/README.md says the architecture script
  runs every line from v2 to std5. VERSIONS.md's row for std5 names C1
  to C16. AGENTS.md says a rule or a fix lands in the latest line, that
  a change to an earlier living line is a minor of that line carried
  into every later one, and that date tags are held by a ruleset. It
  changes no rule.
- Repository conventions §2.4, package names: a part is named without an
  article, its repository in brackets at the first mention, as Factory
  (tehas-factory), Industry (tehas-industry), Interface (tehas-interface),
  Infra (tehas-infra), Obeya Annex (tehas-annex-obeya) and GitHub Plugin
  (tehas-plugin-github). A README's first line is `# <Name> (<repository>)`.
- `tools/dot_tehas.py` writes and removes only plain paths inside the
  repository, and a run that is refused has changed nothing. `sync`
  refuses a symlink on any part of a path it would write, where it
  checked only the last part and wrote through a linked folder. It
  refuses a pinned path with an empty, `.` or `..` part, where it removed
  the tracked file such a path named. `sync` and `migrate` read every file
  and check every path before the first write or move: `migrate` refuses a
  `.tehas/tehas.toml` or `.tehas/architecture.toml` that is there and not
  tracked, and a file to rewrite that is not UTF-8, where each left the
  repository half moved. The tool's tests cover each case. It changes no
  rule.
- A part that attaches its proof receipt to a release names it
  `<repository>-<tag>-proof-receipt.json`, with its `.sha256` and, where
  the release's files are signed, its `.minisig` (repository conventions,
  one name and one shape for release files). The receipt's form stays the
  part's own.
- A release gate may take a Kani proof's result from a store of earlier
  results, keyed on the proof's compiled program, the Kani version, the
  solver options and the solver (repository conventions, proofs before a
  release candidate or a final tag). The first final of each minor runs
  every proof fresh; a release candidate and a later final re-run a random
  sample of the stored results, and a difference drops that Kani version's
  results. A result from a Kani version withdrawn for a soundness fault is
  never used. The gate keeps a receipt of where each result came from.
  A part names where its store is, who may write to it and where its
  receipts are kept; patterns.md §6 gains "Results reused by content".
- A draft proposal for std5, `proposals/std5-infrastructure.md`: fifteen
  rules, I1 to I15, for running the system on Incus and on Kubernetes
  behind one platform port, with the keys by which a program says what it
  needs from its platform. It changes no rule.
- A draft proposal for std6, `proposals/std6-plugin-views.md`:
  how a view gets onto a page. An annex's component runs in the page; a
  plugin's view is cleaned HTML by default, or data, a sandboxed component
  or a framed app; names carry their source; each view lists its access. It
  changes no rule.
- The README's paragraph on std5 says what VERSIONS.md and the tags show:
  the line is stamped, from std5.0 (`2026-12-14`) to std5.7
  (`2026-12-27`), no released reference declares it yet, and the released
  2.1 and 2.2 of the factory and the industry declare std4. It said the
  line was an unstamped draft that 2.2 would follow. It changes no rule.
- std5 takes the upstream protocol and the credential port from `std4/`,
  in the same words (tehas-app/tehas-standard#148 added them to `std4/`
  alone): the upstream protocol as a private seam of the catalogue at
  version 2, its transport HTTP (contracts.md, the catalogue and its
  rules), and an adapter plugin's credential port, with no host function
  that returns a signature and no key material in the plugin (plugins.md
  §2a, §6). `std4/` is unchanged; its entry is std4.5.
- Architecture rule A7 names the program that serves pages to people: the
  Interface's, `industry-interface` (tehas-app/tehas-interface), shipped
  inside the industry's release (owner, 2026-12-27). It said "Only the
  industry serves pages to people", and since the 2.3 line the industry's
  release serves them through that program, which asks the industry for
  all it shows and has no setting, secret or store of its own. The rule
  is the same: one place serves pages, and every other part offers APIs
  and declares its views as data. Where the standard says the industry
  serves a page, draws a view or keeps the shell, it means the industry's
  release with that program in it. Coding rule R11 and the review
  question for A7 (repository conventions §5) say the same. No
  check and no count changes.
- Wording in `std5/` that still spoke for an earlier line now says what
  std5 holds. It changes no rule.
  - coding.md opens by saying what std4 added to v3 and what std5 adds
    to std4; it said std5 was the first major named `stdN`. Its §8 is
    headed as std4's changes from v3, and its row on R13 points at §9,
    which ends the departure that row names. Its table names the jigs
    and the codemods of `std5/`.
  - repository.md §1's pointer table has a row for `"std4"`, which the
    script takes; the table read as if it were refused.
  - patterns.md names the rules as A1 to A11 and C1 to C16, and says
    std4 added property-based testing.
  - architecture-script.md shows the script's line as
    `# tehas-standard std5`, as the file has it.
  - contracts.md and plugins.md say "this line", "v3 or a later line"
    and "std5" where they said v3.
- A check for UI plugins against the view rules drafted for std6,
  `tools/ui_plugin.py`, with a first draft of the HTML list and a test that
  breaks every rule. A draft tool: it changes no rule and asks nothing of
  any repository.

## std5.7

- `tools/api_changes.py` compares every word of an `api/*.schema.json`
  (contracts C2, C3), as it does for `api/openapi.yaml`. A word that it
  does not judge, as `additionalProperties: false`, `not`, `if` or
  `default`, is held against the other side as it is written and told as a
  change, so a schema that is closed or opened no longer passes in
  silence. The values of a map (`additionalProperties` with a schema) and
  `definitions` are places of their own, `a.*` and `definitions.x`, in
  which growth is an addition. What is not compared is a short list in its
  head. A new branch of `allOf`, or a new `anyOf` or `oneOf` where there
  was none, is marked in a minor. A release may therefore get lines that it
  did not get before. A property whose name holds a dot is told in quotes,
  and a `$defs` further in with its place (#188).
- The scripts that a repository vendors no longer count under its
  `py-escape`, in a type or in prose. A test here holds it for all four, so
  a part's `max` for them can go back to 0 (#188).
- A follower's pinned files are compared with the stamp they were synced
  from, at each run of `tools/architecture.py`, so a vendored file that was
  changed together with its hash is named (repository standard 1.3).
  `dot_tehas.py sync` writes the stamp as `[checks] synced`. A pointer
  without it is told to sync. It is a warning in std5; from the stamp that
  follows once every part has synced it is an error (#190).
- Known gap: the comparison is made by `scripts/architecture.py`, so a changed
  one judges itself. Review reads a change to it.

## std5.6

- An annex package may carry several programs (std5/plugins.md §11a, items 3
  and 8): the further ones stand beside the main one under `bin/`, and
  `PROGRAMS` at the package's top lists every one with its sha256. A package
  with one program has no such file and stays as it is. At most eight, and
  all of them together under the cap for one. `tools/annex_package.py`
  packs them with `--with-program NAME=FILE`, once for each, and `check`
  refuses a program that is not listed, a listed one that is missing or
  differs, one whose mode is not 0755, and a list beside one program. The
  workflow asks each program its version before it packs; three numbers
  without the prerelease part need the commit beside them, and only until
  the annex's first release candidate. The
  vouching party keeps each release's programs in a folder of its own. One
  that takes one program refuses such a package whole, so ship several only
  to one that takes them (#167).
- A vouching party refuses a requires file that names a key or an API it
  does not know (std5/plugins.md §11a, item 5). tehas-industry has done so
  since it reads the file (#167).
- The published schema of an answer or an event should allow fields it does
  not name (std5/contracts.md C5), so that a reader who validates with an
  older copy takes an answer that has grown. Schemas of what a caller sends,
  of settings, and of a gate's answer stay closed, and the part's own tests
  keep checking its answers against the closed form. The next major will
  demand it.
- `tools/api_changes.py` reads `api/openapi.yaml` too (contracts C2, C3): each
  route's parameters, body, answers, headers, schemas and what lets a caller
  in. A word that it does not know is compared too and told as a change; what
  is not compared is a short list in its head. An addition that callers must
  send, as a required parameter, is marked in a minor. The script has a small
  YAML reader of its own, so nothing new is installed.
- It ends with 2, and says so on standard output too, when the changes could
  not be judged, as by a document that is no valid YAML. A caller lets no
  status but 0 pass. A released document that can't be read is said, first
  and last, and its routes are not compared (#182).
- An annex's release may be signed at home by its owner, as well as in the
  release workflow (std5/plugins.md §11a, item 6). The workflow builds
  either way. At home, one command holds the files to the run that built
  them before it asks for the key's password, and no secret of a repository
  holds the key. In the workflow, the key stands in a deployment
  environment that waits for a named person, and only where the code host
  enforces that for the repository.
  An annex that signed in another way follows from its first release after
  this stamp.
- The tests that a repository vendors pass there again. Since std5.5
  `tools/architecture_test.py` also held tests of std5's own check library,
  which a repository does not have; they are now in `tools/library_test.py`,
  which is not vendored. `tools/api_changes_test.py` runs by its path too. A
  test lays the vendored files alone into an empty folder and runs them.
  A repository that vendors the files waits for this stamp.
- Known gap: of an `api/*.schema.json`, `tools/api_changes.py` compares only
  type, enum, const, `$ref`, required and the bounds. It says nothing of any
  other word, as `additionalProperties`, `patternProperties`, `not`, `if` or
  `default`. So a schema that is closed or opened gives "No API changes". A
  person looks at those words until the cure is in (#188).

## std5.5

- `tools/annex_package.py`: `pack` and `check` refuse a program that is an
  ELF file for another machine than the one the tarball is named for, and
  name both. Of a program that is no ELF file, such as a script, the
  machine is not read, and it is taken as before. Both commands refuse an
  option given twice, where the last one won without a word (#176).
- `tools/architecture_test.py`, `tools/api_changes_test.py` and
  `tools/dot_tehas_test.py`: a run started by a git hook no longer commits
  into the hook's own repository. They drop every variable that begins with
  `GIT_` at their start, as `scripts/tag_test.py` does now. A repository that
  keeps copies of these files takes them with its next copy (#178).
- `std5/checks/rust.toml`: `github-rest` counts `--json` only as an argument
  of `gh`, with the fields after it, on the same line or the next, in Rust
  or in Python. The flag of the same name of another program no longer
  counts, and a flag and its fields on two lines count once, so a part's
  count may fall and its `max` with it. The change binds on 2027-01-04.
  Until then every difference between this check's count and its `max` is a
  warning, a rise included; the other checks bind as before. A part lowers
  its `max` once this stamp is made, not before: the stamp before it still
  counts the old way (#180).

## std5.4

- Only an unfinished feature has a flag (std5/contracts.md C11): off while it
  is built and while it is experimental, a new state a release honours. The
  change that ships a feature takes its flag out, so nothing that is on by
  default has one. The record's `state` alone says whether a feature is
  on: `default`, `seam` and `[ratchet]` are gone from it. Moving a feature
  between parts (C12) follows.
  It turns a MUST of std5 around, which by the rule of minors would open a
  new major; the owner allowed it in std5 once (2026-12-20), since no
  released reference declares std5 yet.

## std5.3

- A new name follows the API it joins (std5/contracts.md C14): the same
  word, shape and way for the same thing, by this standard first and by
  the API's own form where the standard is silent. One thing has one way.
- An API settles before its release (std5/contracts.md C15): the whole
  planned surface is written down from the first alpha, one alpha is the
  candidate, names are only added after it, and the first beta freezes
  it. `tools/api_changes.py` checks it, tag against tag.
- A major matches the release before it (std5/contracts.md C16): cleanup,
  announced removals, API changes and fixes, and no new feature.
- The stages of a release (std5/repository.md §7): pre-alpha, alpha, beta,
  release candidate and final, each with its tag, its purpose and what must
  hold before the next. A pre-alpha, `vX.Y.0-alpha.0.N`, is a git tag and no
  release.
- One name and one shape for release files (std5/repository.md §7): a
  release file is named for its repository, its tag and its platform;
  its digest and its signature stand beside it; the archive holds one
  top folder named for its repository and its tag, without the platform
  element, with the version, the commit and the
  licence at its top and what a person runs under `bin/`.
- An annex's program tarball carries that top folder and those files
  (std5/plugins.md §11a); the requires file is named for the repository
  too, and the trusted comment names the repository as its first word.
  The packer `tools/annex_package.py` takes the repository's name and
  the program's and holds the shape: entries outside the one top folder,
  extra files at
  its top, a second program, a wrong version or commit, duplicates of a
  top file, a missing licence and a name that is not a release name are
  each refused with a line that says what is wrong; the tool's tests
  cover all of them.
- The release notes of a part have one shape (std5/repository.md §7):
  the opening line names the program, the tag and its place in the
  line, carries the line sentence that stays the same across the line,
  the prerelease audience and the install line by the tag; the heading
  `### Changes since <previous tag>` holds one plain sentence per
  landed change, each ending with that change's own pull request cited
  as `owner/repo#N`, never a merge of several changes and never the
  version bump; the heading `### Known in this release` or its
  prerelease variant holds what does not work yet with the issue that
  cures it, red tests counted and never listed by name, or one line
  saying nothing is known; a full-changelog line carries the compare
  link from the previous tag to this one. `tools/release_notes.py`
  checks a notes file against the shape and names each fault; its
  tests cover the real notes of six releases and the seeded faults
  (tehas-app/tehas-standard#151).
- Three wordings of that shape from the read that approved it
  (tehas-app/tehas-standard#153): the rules text names the parenthesis
  form the checker holds, a Changes heading naming the wrong previous
  tag is faulted by that name rather than as missing, and the dash
  scan reads sentences, where a number range inside a sentence is its
  own numbering and only a range standing for the whole bullet reads
  as a merge title. The tests carry a case for each.
- Trust levels for our own plugins (std5/plugins.md §11): `critical`,
  `standard` or `light`, set by a person in a gate file, say how much
  testing a release needs before the audit signs its entry. `light` needs
  the automatic audit alone; `critical` needs an end to end run on the
  exact commit and a release candidate. A minimum follows from what the
  plugin can break: an adapter plugin is `critical`; a cycle plugin, a
  skill with scripts and a plugin that holds work are at least
  `standard`. The level gives no grant and changes no blessing. The audit
  itself is unchanged and runs at every level.

## std5.2

- `js-property-test` reads fast-check imported by a specifier that names
  a vendored copy or a wrapper of it (`./fast_check.mjs`), as well as by
  its package name; a comment that names it is no import.

## std5.1

- The architecture script counts `model-property-test` with a standard
  counter, `js-property-test`: a model or pure module that no test file
  (the check's `only`) names beside an import of fast-check. `model-imports`
  is counted by `js-inward` with the models and pure modules as its `only`
  (std5/architecture-script.md).

## std5.0

Stamped as `2026-12-14` at 24af353, not verified: no released reference
declares std5 yet. The head `std5` sits there. A repository follows it
with `version = "std5"`, or freezes at it with `version = "std5"`,
`stamp = "2026-12-14"`.

- The architecture script becomes std5's (`# tehas-standard std5`): it
  knows the line `std5` and its stamps, files a check under R1 to R16,
  and requires std5's three checks where they apply,
  `kit-dom-outside-render` (R11) and `model-imports` and
  `model-property-test` (R13), at any `max` with a `why` above 0, as v3's
  are. A repository at std4 is checked as before; `std6` is refused by
  name.
- Generated files and jigs (std5/repository.md §10): a repository MAY
  keep jigs, a template and its spec schema per shape it repeats, applied
  by tehas-jig. The standard's jigs (`std5/jigs/`: `binary` for C10,
  `contract` for C2, `feature` for C11, `record` for §2.3, `port` for a
  port's trait, its `Faulty` wrapper and its laws, and `jig` for a
  repository's own jigs) are served as the check libraries are: a
  follower reads them at the line's latest stamp through the same cache,
  a frozen repository vendors and pins them, and `tools/dot_tehas.py
  sync` writes and removes them. `std5/jigs/program.toml` names the
  tehas-jig the stamp's jigs need. Generated files carry a marker line
  and are never edited by hand; regions are blocks between `@jig:begin`
  and `@jig:end`; scaffolds are written once, and `update` merges a
  jig's next version into them. A new CI job `jigs` runs `check`, a
  review question asks after hand edits, and C11's record MAY be written
  from one spec per feature. The first codemod, `status-line` for §2.3,
  is in `std5/codemods/`.
- A rule for moving a feature between parts (std5/contracts.md C12) and
  the steps for doing it (std5/repository.md §9): the new part's record
  names the feature it replaces; a feature a person sees is offered by
  exactly one part in a release set, with no default-off twin; the old
  part's code is purged in the set where the new one ships on; names only
  the set calls may change with the move as departures, with no alias,
  redirect or stub; the move starts as a copy that keeps behaviour, is
  brought up to date from the old part's newest release tag first, and
  only then diverges. A release-set check enforces the pairs.
- The std5 line opens as a draft on main (owner, 2026-12-09), seeded
  from std4 and carrying the confinement rules the owner ruled the same
  day. It is the line the cleanup wave moves to: the 2.x lines, v2.5
  included, stay on std4 (tehas-docs `wiki/decisions/cycle-isolation.md`,
  the four rulings and the std5 timing).
- The architecture standard takes three rules, A9 to A11
  (std5/architecture.md): one runtime port with six step words for
  every confined one-shot; four classes as policy on the port,
  `plugin-app`, `cycle`, `worker-task`, `machine`; the swap gateway as
  the only egress for the confined classes, with per-run identity. The
  text was ruled point by point and first stood as a proposal
  ([proposals/std5-confinement.md](proposals/std5-confinement.md),
  tehas-app/tehas-standard#113). "These eight rules" becomes "these
  eleven rules".
- The coding standard begins as std4's text, R1 to R16, with four
  changes for front ends (std5/coding.md §9):
  - R13: a model reads no randomness either, and imports only models and
    pure modules (`*.pure.js`), held to the same rule, so it is pure
    through every import, not by its own text alone (`model-imports`).
    `model-pure` names more of the browser's globals.
  - R13: std4's departure for an older model without a property test
    goes. Every model and pure module has its property test before a
    repository writes `std5` (`model-property-test`).
  - R11: a plugin view is drawn only in render files, as a page is
    (`kit-dom-outside-render`); a view drawn by hand is not vetted.
  - A7: a declared view is data against the view schema the industry
    owns, drawn from the renderer's catalog, one kit island per
    component, each with an oracle scenario; a screen the catalog cannot
    express is a plugin view or a new catalog component, never code a
    part ships into the shell.
- R12: unsafe Rust is denied for the whole workspace
  (std5/coding.md §9). The root `Cargo.toml` sets `unsafe_code` to
  `deny` (or `forbid`) and every member crate inherits it; an allowance
  sits on the smallest item, each unsafe site says why it is sound in a
  `// SAFETY:` comment, and outside test code an allowance is a
  departure a person approves. `deny`, not `forbid`, is the floor, so
  test code that needs unsafe (a counting allocator, a C callback) can
  allow it where it stands. New check: `rs-unsafe-lint`.
- Counts that move in this version: the four new checks,
  `rs-unsafe-lint`, `model-imports`, `model-property-test` and
  `kit-dom-outside-render`, start where a repository stands, as
  ratchets with a `why`, and are at 0 when it writes `std5`. The architecture script learns std5 and the new
  checks before the line's first stamp; until then it refuses `std5` by
  name.
- The line is a draft: no stamp until the build gates of the proposal
  hold (the runner port built as the runtime port in 2.3, the gateway
  behind flags in 2.2, the `cycle` class in 2.4; the snapshot-pool gate
  ran 2026-12-09, tehas-app/tehas-standard#114).
- The timing moves (owner, 2026-12-13): the factory's and the
  industry's 2.1.0 freeze at a std4 stamp, and std5's first stamp is
  made when work on 2.2 starts, which then follows std5. This replaces
  "the 2.x lines stay on std4" above for 2.2 and later, and the wait for
  the build gates before the first stamp. How 2.2 meets A9 to A11 before
  the runtime port (2.3) and the `cycle` class (2.4) are built is open.
- The oracle setting of std4.4 (draft) holds here in the same words:
  `prototype/oracle/enforcement`, `enforced` or `disabled`, absent
  meaning `disabled` (coding R15, plugins §9, repository §2, §3, §5).
- A view is framed opaque on every placement, and its files are public
  bytes served with CORS (plugins principle 7 and §9;
  tehas-app/tehas-standard#119). §9 said a view is served "behind the
  sign-in", and principle 7 that every address of a plugin is, while §14's
  frame is opaque: an opaque frame's modules are CORS fetches with no
  cookie, so a view behind a sign-in could not load them. A view's files
  MUST NOT carry a secret or personal data. A host MUST serve them with
  `Access-Control-Allow-Origin: *` and no session, and MUST NOT send
  `Access-Control-Allow-Credentials`, under the paths that name a view's
  version, or on a site that serves view files alone; it MUST NOT send
  either header on any other route, API, relay and data routes included.
  A host MAY keep its own framing page behind the sign-in. A tightening,
  for the factory's 2.1.0-beta.1 (tehas-app/tehas-factory#4619) and the
  industry's annex view site.
- The view contract says what the hosts build (plugins §9, §12, §13a;
  tehas-app/tehas-standard#120). On each `ready` a host MUST send the
  context before any output, exactly the part, the view's id, the theme,
  the locale, the channel's version and the framed version besides the
  message's type and version, and MUST NOT send the person's identity, a
  session or a token; a view MUST NOT take its scope from its own
  address. A view that opens as a page MUST be shown on a route of the
  host's own, one address for each annex, or plugin, and view, in one
  frame the size of the page, and MUST NOT be drawn inline in a bar or
  framed in a dock; a host MAY place a view in a dock or a bar by its
  manifest's `area`, `group` and `order`. A relayed path is relative to
  the annex's API root, and a call or a stream ends with one of seven
  words. The host calls the annex's bridge with the call, the framed
  version, the annex key and its own session header for the person; a
  view MUST NOT hold a credential for a relayed call, and an annex MUST
  trust the bridge, never the view. A host that relays MUST carry the
  framed version; the annex MUST answer a version it does not serve with
  `reload` before it reads or writes, and the host MUST offer the reload
  outside the frame. A view MAY say so in words; the press is the
  host's. An addition, for the factory's view element
  (tehas-app/tehas-factory#4621), the industry's relay and page view
  (tehas-app/tehas-industry#2586, tehas-app/tehas-industry#2587) and the
  obeya annex's bridge (tehas-app/tehas-annex-obeya#644).
- One section for an annex package, from an empty repository to a
  vouched release (plugins §11a, with §11, §12, §13 and §13a, and
  minisign as a normative reference; tehas-app/tehas-standard#121). The
  rules were spread over §3a, §4 and §11, the industry's vouch and one
  annex's release notes. It names the repository's layout, the build,
  the program tarball `<program>-<tag>-linux-<arch>.tar.gz` with the
  program at the top and each plugin root under `plugin/<name>/`, the
  claim the release workflow writes from its own inputs, the requires
  file, the signatures, prehashed, with the trusted comment `<program>
  <tag> <file>`, the release's assets, and what a vouching party checks,
  step by step; a refused release has nothing of it vouched for or
  run. A host's spec keeps its name for each annex's program, the
  requires file's shape and its caps (§12).
- The vouched set takes `annex_release`, in the same words as std4.4
  (draft) (plugins §4, §11).
- A manifest writes a skill's folder as `skills/<name>`, the path the
  host schema's pattern takes (plugins §4, in std4.4 and std5; §3c's
  meaning is unchanged). The tool takes that form, and also
  `skills/<name>/<file>`, which the schema allows; each named folder
  holds `SKILL.md`.
- `tools/annex_package.py` packs an annex release's program tarball and
  checks one as a vouching party does, the signature aside, for any
  annex. It packs `dist/` whole, and reads the tar headers itself, so
  that what its check takes the vouching party takes too. Its tests
  pack a template annex, `tools/testdata/annex-template/`,
  so nothing in the route is one annex's.
- Transports, errors and callers between programs (std5/contracts.md
  C7, C8, C13, §2, §3 and Open; patterns §3; RFC 9110, RFC 9457 and
  server-sent events as normative references). C13 names the four
  transports and the seam each serves: the factory API's commands for
  control of a factory, run on its host, with no listener on a factory
  that changes its state; HTTP for calls between programs, described in
  OpenAPI and tested against the router both ways; server-sent events
  for a stream, described in AsyncAPI, saying whether it replays; MCP
  for agents. Any other transport waits for a minor that adds it. C7
  takes the one error shape the industry already answers: every refusal
  of an HTTP route is `application/problem+json`, its kind the last word
  of its `type`, read by status and kind, never by sentence. C8 adds
  identity for a calling program: one key in one named header per seam,
  declared in `securitySchemes`, beside the person's session. §2 gains a
  transport column and a row for the annex door, and says a factory's
  data reaches an annex only as the factory API prints it. Open records
  that one part has `api/openapi.yaml` and none `api/asyncapi.yaml`; a
  part moving to std5 writes both, each missing one a departure until
  then. C13 follows C12, moving a feature between parts
  (tehas-app/tehas-standard#130).

## std4.5

It records text that main's `std4/` has held since 2026-12-16
(tehas-app/tehas-standard#148) with no entry and no stamp. It changes no
line of `std4/`.

- The upstream protocol is a seam of the catalogue, private, at version 2
  (contracts, the catalogue and its rules): the industry's external API
  that the factory's adapter host speaks when the factory sends through an
  upstream. A request names the version it speaks. The upstream renders
  the request from the vetted route, attaches the credential and takes
  every secret out of the answer. The credential classes are held to the
  vetted routes.
- An adapter plugin MAY implement a credential port (plugins §2a): the
  credential calls of its outside system as exports that take no
  argument, asked in the manifest and granted in the vetted entry. No
  host function returns a signature, the plugin never holds key material,
  and the host, or the upstream it sends through, renders the request,
  attaches the credential and takes the secrets out of the answer
  (plugins §2a, §6).

## std4.4

Stamped as `2026-12-11` at 8a9bc5b, not verified: no released
reference declares std4 yet. The head `std4` sits there. With the
stamp, plugins §11 is out of draft.

- The plugin standard takes embedded annex plugins (plugins §1, §2, §2a,
  §2b, §3a, §4, §5, §6, §9, §11, §12, §13, §13a, §14;
  tehas-app/tehas-standard#109).
  An annex may carry one or more plugins in its top level `plugin/`
  folder, each in its own root `plugin/<name>/`, a release package root
  in the annex package, the same root in its repository and its package,
  installed, updated and removed only with the annex. Annexes can have
  everything: an embedded
  annex plugin is
  blessed and holds every grant, `hook:before`, `phase:` and `answer:`
  included, with no admin grant, and may be an adapter or a cycle plugin
  with no named blessing (owner, 2026-12-08).
- Its trust rests on a vouching party (tehas: the industry), which checks
  the annex package against the annex's release key and vouches for the
  embedded plugins it delivers; a host blesses one only from that set, on
  the delivery path. It has no expiry of its own: the standing ends when
  the annex is turned off or removed, has a new release, which is vouched
  again, or changes its release key. A plugin installed on its own or
  sideloaded never takes the standing (owner, 2026-12-08).
- The vouched set and the annex claim: one signed answer per host keyed
  by annex name, each plugin matched on repository id, commit and
  package digest together, and `requires.annex` in a manifest as a claim
  that gives no standing; `annex` is reserved as an annex name, under an
  annex name grammar of its own. The digest field is `package_sha256`,
  renamed from `dist_sha256` in this draft: the package digest (§3a) of
  the plugin's whole root in the annex package, its manifest, `dist/`
  and skill files included, recomputed by the host from the delivered
  package. The manifest schema (plugins §4) takes `requires.annex`, and
  `repo_id` and `commit` in an embedded plugin's manifest only.
- An embedded adapter plugin takes its origins and route table from its
  own manifest, which the vouched digest covers; an embedded cycle
  plugin is on with its annex, with no admin step, never for a role that
  reviews (plugins §2a, §2b, §6). Guarantee 1 holds for every embedded
  plugin, and guarantee 5 except for an embedded cycle plugin and an
  adapter called by the core.
- An answer kind has at most one holder on a host: an annex whose
  embedded plugin asks a kind another plugin holds is refused, naming
  the kind and the holder, until the clash is gone. The annex's
  repository is open source before the first annex release whose
  package carries a plugin is vouched for. An embedded UI plugin gets no
  view credential in this version.
- The clash rule also refuses two embedded plugins of one answer kind
  that would turn on together, and a new release that adds a kind
  another plugin holds, at its vouch. A manifest outside an annex
  package that names `requires.annex`, `repo_id` or `commit` is refused
  at the read. An embedded adapter plugin's origins bind the upstream
  too, handed to it by the host from the vouched manifest, and its
  GraphQL documents come from its root in the vouched package.
- "Our own plugins" includes embedded annex plugins with no vetted list
  entry of their own.
- A prototype belongs to the UI plugin, not to the annex. Our own UI
  plugins keep their prototype and oracle scenarios with the plugin
  (`plugin/<name>/prototype/` and `plugin/<name>/prototype/oracle/`
  for an embedded one) as the specification of their feature work, and a
  sync check runs
  the same scenarios on the prototype and on the built plugin, failing a
  gate on a difference: MUST for our own, SHOULD for a third-party plugin
  (owner, 2026-12-08). The version that makes it a MUST is stamped only
  once a first UI plugin's sync check runs green.
- Two embedded plugins asking one answer kind that would turn on
  together refuse each annex that carries one of them whole, as a held
  kind does: nothing of those annexes' plugins runs until the clash is
  gone (plugins §11, §13a).
- A prototype and its oracle are never in a package, an annex package
  included: they live in the plugin's root in the repository only
  (plugins §3a, §11).
- An embedded UI plugin reaches its own annex only through the host:
  calls and a stream on the view port, relayed over the annex's bridge
  with the annex key and the signed in person, the frame kept at
  `connect-src 'none'`; the wire contract is the host's
  (tehas-app/tehas-factory#4485) (plugins §9, §12).
- R15 says where the prototype lives: at a plugin's root, `prototype/`,
  and for an embedded UI plugin in its own root,
  `plugin/<name>/prototype/`, never at the annex root; the `prototype/`
  row and the `oracle` job follow it (coding R15, repository §2, §3).
- The plugin standard defines skill files (plugins §3c, with §3, §4,
  §11, §12, §13 and the Agent Skills specification as a normative
  reference). A skill is one folder `skills/<name>/` in the Agent
  Skills format, named in the manifest: `SKILL.md` with `name` equal to
  the folder and a `description`, and only `references/`, `assets/` and
  `scripts/` beside it, self-contained, with no binary. Scripts exist
  only in a blessed plugin, since grants cannot fence code an agent
  runs; they are Python 3.11 or later on its standard library, or Shell
  for scripts with no logic a test needs (coding R12), type-checked,
  tested in `src/skills/<name>/` and installing nothing. Heavier work,
  in Rust say, is a WebAssembly module behind one of the plugin's tools.
  A skill for a part SHOULD ship in a plugin of that part. Everything an
  annex adds to an agent, its skills included, sits in an embedded
  plugin, never at the annex's top level; the vouched digest already
  covers it. How a skill is written stays the builder's.
- Counts that move in this version: none; the architecture script does
  not change.
- The oracle becomes a setting for each prototype a repository keeps:
  the file `prototype/oracle/enforcement` (for an embedded UI plugin,
  `plugin/<name>/prototype/oracle/enforcement`), one line holding
  `enforced` or `disabled`, an absent file meaning `disabled`. With
  `disabled` the oracle and the sync check may still run in CI and
  report their numbers and never fail a gate; with `enforced` the
  oracle job fails on a difference, or on a scenario not run on both
  without its reason. The repository's own unit tests are not part of the
  setting: they gate in both values. The setting lives in the repository
  only, never in a release package or a manifest. A repository MAY turn
  `enforced` on in a later release, and says so in that release's notes
  (coding R15, plugins §9, repository §2, §3, §5).
- A view is framed opaque on every placement, and its files are public
  bytes served with CORS (plugins principle 7 and §9;
  tehas-app/tehas-standard#119). §9 said a view is served "behind the
  sign-in", and principle 7 that every address of a plugin is, while §14's
  frame is opaque: an opaque frame's modules are CORS fetches with no
  cookie, so a view behind a sign-in could not load them. A view's files
  MUST NOT carry a secret or personal data. A host MUST serve them with
  `Access-Control-Allow-Origin: *` and no session, and MUST NOT send
  `Access-Control-Allow-Credentials`, under the paths that name a view's
  version, or on a site that serves view files alone; it MUST NOT send
  either header on any other route, API, relay and data routes included.
  A host MAY keep its own framing page behind the sign-in. A tightening,
  for the factory's 2.1.0-beta.1 (tehas-app/tehas-factory#4619) and the
  industry's annex view site.
- The view contract says what the hosts build (plugins §9, §12, §13a;
  tehas-app/tehas-standard#120). On each `ready` a host MUST send the
  context before any output, exactly the part, the view's id, the theme,
  the locale, the channel's version and the framed version besides the
  message's type and version, and MUST NOT send the person's identity, a
  session or a token; a view MUST NOT take its scope from its own
  address. A view that opens as a page MUST be shown on a route of the
  host's own, one address for each annex, or plugin, and view, in one
  frame the size of the page, and MUST NOT be drawn inline in a bar or
  framed in a dock; a host MAY place a view in a dock or a bar by its
  manifest's `area`, `group` and `order`. A relayed path is relative to
  the annex's API root, and a call or a stream ends with one of seven
  words. The host calls the annex's bridge with the call, the framed
  version, the annex key and its own session header for the person; a
  view MUST NOT hold a credential for a relayed call, and an annex MUST
  trust the bridge, never the view. A host that relays MUST carry the
  framed version; the annex MUST answer a version it does not serve with
  `reload` before it reads or writes, and the host MUST offer the reload
  outside the frame. A view MAY say so in words; the press is the
  host's. An addition, for the factory's view element
  (tehas-app/tehas-factory#4621), the industry's relay and page view
  (tehas-app/tehas-industry#2586, tehas-app/tehas-industry#2587) and the
  obeya annex's bridge (tehas-app/tehas-annex-obeya#644).
- The vouched set takes `annex_release`, the field the industry already
  writes (plugins §4, §11; tehas-app/tehas-standard#121): the annex
  release, the `<major>.<minor>` of the pinned tag, `2.0` for
  `v2.0.0-rc.3`, between `tag` and `key_sha256`. An embedded plugin's
  `requires.annex` claims exactly that value, and a host compares the
  claim with `annex_release`, never by reading `tag`. A release tag is
  `vX.Y.Z` with an optional `-alpha.N`, `-beta.N` or `-rc.N`.
  `key_sha256` is the sha256 of the key's decoded bytes, for a minisign
  key the 42 bytes of its base64 line. §11's shape had no such field
  while the industry wrote one; the industry's API is frozen for its 2.x
  line, so the standard takes the field as the industry writes it, and
  the industry changes nothing. A refinement: it says what "the annex
  release" in §11 always meant.
- A manifest writes a skill's folder as `skills/<name>`, the path the
  host schema's pattern takes (plugins §4). §3c's meaning is unchanged:
  a manifest names each skill by its folder.
- Plugins §11 is out of draft with this stamp: its embedded annex
  plugins, the vouched set and the claim are the text the industry
  builds and the obeya annex releases against, and with
  `annex_release` the shape matches what the industry writes, so
  nothing in §11 waits on a decision. The route an annex author follows is std5's §11a;
  std4 takes none of its new rules, the release's names and signatures,
  since std4 leaves those to the host's spec (§12).

## std4.3

Stamped as `2026-12-08` at 18dc802, not verified: no released
reference declares std4 yet. The head `std4` sits there.

- R12 names the languages of the tehas system and the work of each:
  Rust for programs and their command lines, native or WebAssembly;
  TypeScript and JavaScript for a page's functions and for backend glue;
  Python for tools' command lines and scripts; Shell for scripts with no
  logic a test needs. The table's "Where" column says the same. It
  writes down what the table already allowed and how the repositories
  are built (owner, 2026-12-08); no rule is taken away.
- Counts that move in this version: none; the architecture script does
  not change.

## std4.2

Stamped as `2026-12-07` at fe6caa7, not verified: no released
reference declares std4 yet. The head `std4` sits there.

- Repository §2.2: a page under `docs/` names its kind in one line,
  `Kind: reference`, `how-to`, `explanation` or `tutorial`; decision
  records, plans and dated specs too. The rule had no *Checked:* line;
  it is now asked in review.
- Repository §2.3, dated records: a decision record, plan or dated spec
  is never renamed, moved or deleted once on the default branch; a
  replaced one stays and names its successor. A plan or spec carries
  `Status:` with `draft`, `accepted`, `building`, `built`,
  `superseded by <path>` or `withdrawn`; a decision record keeps MADR's
  status. Others cite these records by path and commit, so both must
  hold. Asked in review (§5).
- Counts that move in this version: none; the architecture script does
  not change.

## std4.1

Stamped as `2026-12-06.2` at d8c934e, not verified: no released
reference declares std4 yet. The head `std4` sits there.

- Repository §7 says plainly that the standard's version and a part's
  are not related: a part at `v2.2.0` may follow std4, and a part's
  number moves by its own external API (C4), never by the standard it
  follows. Wording only; no rule changes.
- coding §2 defines the terms these rest on: a part, structure,
  function, order, a version of the standard, a part's version, a line
  and a stamp. The standard defines structure only. Definitions only;
  no rule changes.

## std4.0

Stamped as `2026-12-06` at ff9c92a, not verified: no released
reference declares std4 yet. The head `std4` sits there. A repository
follows it with `version = "std4"`, or freezes at it with
`version = "std4"`, `stamp = "2026-12-06"`.

A new major, copied whole from `v3/` and changed in `std4/`. It takes
away v3's leave for a release candidate to skip the proofs, so it is a
major; a repository moves to it when it chooses (owner, 2026-12-06).

- Proofs before a release candidate or a final (repository §7): a part
  with Rust code runs every Kani proof, and every property test at its
  larger number, in the release gate of an `-rc.N` as well as a final.
  An alpha or a beta may skip them. Rust built into a WebAssembly
  module is Rust code under the rule. The gate may split the proofs
  across runners; the tag waits for all of them on that commit.
- Decisions with weight are made in proved Rust (repository §7): a
  permission, a record's state transition, money-like arithmetic or a
  limit SHOULD be decided in Rust with proofs, in the serving program or
  a plugin's WebAssembly module, not in a page's or a view's
  JavaScript. Review asks on every pull request (§5) and weighs the cost
  of the WebAssembly boundary against what the proof buys.
- Property tests (R13): each model and pure driver module has property
  tests with a pinned library, a small run on each pull request and a
  larger one in the release gate; where the inputs are few, a test may
  enumerate every input within a stated bound. An older module without
  one is a departure naming the modules covered first.
- Patterns §6 adds property-based testing.
- From std4 a major is named `stdN`, never `vN`, so a version of the
  standard is never read as a product's release (owner, 2026-12-06). The
  draft's `v4/` is `std4/`; `v1` to `v3` keep their names, and a pointer
  may write `std2` or `std3` for them. The architecture script, now
  tehas-standard std4, `dot_tehas.py`, `tag.py` and `check.py` know the
  line `std4` and its stamps, read `std2` and `std3` as `v2` and `v3`,
  and refuse `v4` and later naming the `stdN` to write.

## v3.5

Stamped as `2026-12-06.3` at 9b54cfb, not verified: no released
reference declares v3 yet. The head `v3` sits there. v3.5 is v3's last
version: the line is closed to additions, and std4 holds all of it from
std4.0 (owner, 2026-12-06).

- C11's items 2 and 3, the registry generated with `tehas-flags` and
  the flags read through its library, are SHOULD until `tehas-flags`
  publishes its packages in crates.io, npm and PyPI (owner,
  2026-12-05). v3.4 made them MUST while the library had no release, so
  no repository could meet them. A part MAY pin a tag of the
  `tehas-flags` repository meanwhile. A part that uses code of its own
  instead keeps every other item, passes the library's shared cases and
  lists the departure in `docs/architecture.md`. contracts § Open says
  a minor makes them MUST again once the packages are published.

## v3.4

Stamped as `2026-12-05.6` at 3659e5f, not verified: no released
reference declares v3 yet. The head `v3` sits there. A repository frozen
at it writes `version = "v3"`, `stamp = "2026-12-05.6"`.

- Every feature has a flag (contracts C11). A repository lists its
  features in `.tehas/features.toml`, each with its state, default, date
  added and description; a feature with no entry, or without
  `default = true`, is off. The repository generates a typed registry
  from the record for each of its languages (Rust, JavaScript, Python)
  with `tehas-flags`, checks it in with a drift test, and reads its
  flags with the `tehas-flags` library, whose shared cases hold the
  three languages alike. A person or a site sets `[flags]` in the
  program's settings; the shell reads them once at start and each is
  tested at one seam. A non-boolean value exits 78; an unknown or
  removed flag is warned about and ignored. A feature lives through
  `building` (off; on only in a test build; `retire-by` within 90 days
  unless a `why`), `shipped`, `retiring` (announced in a minor) and
  `retired` (fixed, its branch deleted, then removed from the record,
  refused while code still reads it). A shipped feature's flag retires
  only in the part's next major. Adoption is a minor: existing
  features are recorded as shipped and on, and a ratchet holds those
  not yet behind a seam. Patterns §5 adds feature toggles. Repository
  §2 adds the record to the files each repository keeps, and §5 a
  review question.

## v3.3

Stamped as `2026-12-05.5` at 878a2e4, not verified: no released
reference declares v3 yet. The head `v3` sits there. A repository frozen
at it writes `version = "v3"`, `stamp = "2026-12-05.5"`.

- One program, one task (architecture A8). Each program of the
  system does one task, said in one sentence in its README and
  contract. A program that needs another's task uses its released
  program through its external API, or a library its owner publishes,
  at the versions it states it fits; it never copies, vendors or
  path-depends on another repository, nor reads another program's
  files. A moved command stays as a pointer for the current major.
- One command line for every program (contracts C10): the same help
  (`-h`, `--help`, `help`), `--version` (never `-v`), wrong usage (exit 2, one line
  on stderr first), exit statuses (0, 1, 2, 78, 130; a command's own
  from 3 to 63), streams (results on stdout, `--json`, no colour off a
  terminal or with `NO_COLOR`), errors, prompts (none off a terminal;
  `--yes`; a destroying act asks its target's name; a no exits 1), upkeep commands
  (`doctor`, `update`, `uninstall`) and XDG files. Patterns §7 adds the
  Unix philosophy, the rule of composition and command line
  conventions.
- The pointer has one definition, in repository §1, and the
  architecture script's document refers to it: `version = "v3"` alone
  follows the line and each run resolves its latest stamp; with
  `stamp = "<date tag>"` the run is frozen at that stamp. Its tests list
  said the line needs its `stamp` key, which the script no longer
  required since v3.2. A test shows a follower and a frozen repository
  after the head moves: the follower takes the new stamp, the frozen one
  keeps its own, and each run names its stamp.
- Plugin terms cover both installations (plugins §1). A plugin is what
  the host vets, approves and runs, from a release by commit or
  sideloaded by digest; a grant is given for one approved installation.
  A table says what the host records for each and when it asks again.
  No rule changes.
- A host checklist (plugins §13a, informative): for each obligation,
  when it applies, the section that rules it and the evidence that
  section names. It adds no requirement. §3a's closing notes, its
  *Checked* paragraph among them, move back from the end of §3b to §3a.
- `scripts/tag.py` takes each reference with its role,
  `--repo factory=DIR`, `industry=DIR`, `obeya=DIR`, each role a
  repository of its own. A round is conformant only when all three are
  given and hold: before this, one passing reference given alone made a
  clean round. The note has one line for each role, by role name.
  `scripts/tag_test.py` holds its tests, run in CI.
- `scripts/check.py` reads each living stamp's note against the table of
  versions in VERSIONS.md: the row names the stamp and says "not
  verified" exactly when the note does.
- Front ends: existing code, native features, Modern Web Guidance
  (coding R16, SHOULD). Whoever writes a page or a plugin view first
  searches the repository and the kit for code that already does the
  task and uses it; always uses the browser's native feature, never an
  older pattern, a hand-written replacement or a library; reads the
  Modern Web Guidance 1.x guides for the features it touches before
  writing and in review; and names the guides in `AGENTS.md`. Where a guide and R11 to R15
  differ, the rule holds. A review question for R16, and patterns §9
  adds Baseline.

## v3.2

Stamped as `2026-12-05.3` at a56b38e, not verified: no released
reference declares v3 yet. A repository frozen
at it writes `version = "v3"`, `stamp = "2026-12-05.3"`.


- One source for a contract, in either direction (contracts C2,
  architecture A2). Inside the owner, a schema and the owner's types
  have one source; the other is generated from it and drift-tested. A
  schema may be generated from the types that own the knowledge. Where
  it is: it states every constraint the parser enforces, shown by
  rejection samples (`<name>.invalid-<case>.json`) that both the schema
  and the parser refuse, and a constraint the schema language cannot
  state is named in the schema's description, enforced by the parser
  and held by a rejection sample the parser refuses; the generator is pinned, the generated schema
  is checked in with a drift test, and a change to it is a contract
  change under C3. A WIT world stays the source of its bindings. Readers
  still take the schema from the owner and generate their types from it.
  Patterns §3 adds single source of truth.
- Tables that narrow access fail closed (contracts C5). Beside
  manifests and grants, an unknown field in a table that narrows access
  (an allow list, a deny rule, a limit on a scope) is refused, so an
  ignored field never widens what is allowed.
- `tools/api_changes.py` reads the keywords that bound a value
  (`format`, `pattern`, `minLength`, `maxLength`, `minimum`, `maximum`,
  the exclusive bounds, `multipleOf`, `minItems`, `maxItems`,
  `uniqueItems`, `minProperties`, `maxProperties`) and says whether each
  change narrowed or widened what the schema accepts, where that can be
  told. An `enum` put on a field that had none is a narrowing, not a list
  of added values. Before this, narrowing a string to a pattern read as
  "No API changes". Under C3 either is a contract change.
  Each branch of a `oneOf`, `anyOf` or `allOf` now has a path of its
  own (`oneOf[0].source`), so a change in one branch is no longer hidden
  by the branch after it. Branches identical at another index are paired
  first, so a reorder is no change; the branches left over are compared
  in order.
- A part follows the line by writing `version = "v3"` (repository §1,
  §1.3, §1.4; owner, 2026-12-05). Each run of the architecture test
  resolves the line's latest stamp, prints it, and reads that stamp's
  check libraries: a follower vendors no library and needs no pull
  request to take a minor. `stamp = "<date tag>"` freezes the part at
  one stamp, with vendored and pinned libraries and no network. Following
  a line is never a downgrade from one of its stamps; an earlier date
  stamp is. `dot_tehas.py sync --version v3` makes a follower and
  `--stamp` freezes; `dot_tehas.py check` says when a follower's scripts
  are not the latest stamp's.
- A library check may carry `binding = "YYYY-MM-DD"`, the day it starts
  to fail (repository §1.3). Until then its count shows as a warning, so
  a changed pattern reaches followers before it fails them.
- Stamps are date tags. `scripts/tag.py` makes the date tag whatever the
  round says, writes the verdict in its note and moves the head `v3`
  onto it; a later clean round adds a date tag on the same commit. No
  named stamp is made after `v3.1`, and on 2026-12-05 the named tags
  `v3.0` and `v3.1` were replaced by their date tags `2026-12-05` and
  `2026-12-05.2`.

## v3.1

Stamped as `2026-12-05.2` at 17a52e0, not verified: no released
reference declares v3 yet. It was first the named tag `v3.1` (made
2026-12-04, removed 2026-12-05). A repository frozen at it writes
`version = "v3"`, `stamp = "2026-12-05.2"` and links
`https://github.com/tehas-app/tehas-standard/tree/2026-12-05.2/v3`
from its `AGENTS.md`.

A fix to the tools, for the move from the v3 draft to the line. No rule
changes.

- The architecture script reads a `--base` in the form it was written
  in. A base that still writes the v3 draft's bare `version = "v3"`, with
  no `stamp`, is read as that draft and lends its libraries, so the pull
  request that moves a repository to the line passes `--base`. Before
  this, the base's library-defined checks could not be read and the run
  stopped (issue 77). At the head the bare form is still refused.
- `tools/dot_tehas.py` keeps the punctuation after AGENTS.md's standard
  link when it rewrites it: a comma, a full stop or a closing
  parenthesis after `tree/<stamp>/v3` stays (issue 77).

## v3.0

Stamped as `2026-12-05` at 512ddae, not verified: no released
reference declares v3 yet. It was first the named tag `v3.0` (made
2026-12-04, removed 2026-12-05). A repository frozen at it writes
`version = "v3"`, `stamp = "2026-12-05"` and links
`https://github.com/tehas-app/tehas-standard/tree/2026-12-05/v3` from
its `AGENTS.md`.

The first stamp of the v3 line. What v3.0 changes from v2.1, for a
repository that takes it. v3 holds every rule of v2 and v2.1; nothing
of theirs leaves.

### Versions: the living line

- From v3 a major is one living directory. `v3/` holds the v3 line,
  and a minor is a change to it plus a stamp, never a copied directory.
  A stamp is the named tag (`v3.0`, `v3.1`, ...); a clean round adds a
  date tag on its commit. `v1`, `v2` and `v2.1` stay
  frozen history ([VERSIONS.md](VERSIONS.md),
  [proposals/v4-living-line.md](proposals/v4-living-line.md)).
- Two pointer shapes: `version = "v3.1"` names a stamp and is frozen;
  `version = "v3"` names the line and follows its head, with the stamp
  it resolved to recorded beside it (`stamp = "v3.1"`). The head `v3`
  sits at the latest stamp with a date tag. Until a released reference
  declares v3 and passes, a part pins `version = "v3.0"`.
- Stamping (`scripts/tag.py`): the named tag is made whatever the
  references say, its note carrying the version's changelog entry and
  the round's verdict. Only a clean round makes the date tag, on the
  stamp's commit, and moves the head, so a date tag on a living line
  always means verified on that date. A later clean round on an
  existing stamp adds its date tag then. A failing round makes no date
  tag and moves nothing.
  The references are the latest stable release of each implementation
  that declares the version, by the app's own numbers.
- A minor adds and refines only. A removal or a breaking change opens
  a new major.

### Coding standard

- R11: the host's kit and verified vendor libraries.
- R12: one pinned strict checker per language, with a ratchet.
- R13: pure models and plugin drivers, tested.
- R14: a plugin uses the host's surfaces. Its release package is
  built in CI from the tagged commit, and a tracked `dist/` is refused.
- R15: the prototype is the oracle. SHOULD for a repository with pages
  and for a plugin with a view: recommended for UI work, and a
  repository may develop without the oracle. Where it is kept, the
  interface is designed first in `prototype/index.html` with sample
  data, its behaviour kept as named scenarios in `prototype/oracle/`,
  run on the prototype and on the built pages. Where they disagree the
  build is wrong, unless a decision changes the prototype first, in the
  same pull request. The architecture script checks R1 to R14; R15 is
  checked by the `oracle` CI job and in review.
- The script accepts a check's `rule` as any rule of the version
  (R1 to R14 at v3) and refuses one the version lacks.

### Architecture standard

- A7, one UI layer: only the industry serves pages to people. Every
  other part offers APIs, and its screens are views it declares (A2UI
  surfaces, plugin views) that the industry draws in one shell. A page
  a part served before v3 may stay until its next major, with no new
  features; the host bridge is frozen. A7 is a review question.

### External contracts

- Public and private external APIs: a private API, read only by our
  own private parts, may change in any release, with its readers'
  exact version pins and the manifest of versions that work together.
  C3's "only add", C4 and A4 bind the public ones. §2 marks each seam.
- The catalogue adds the plugin host API, the vetted list, plugin
  surface requests and the UI layer's view contract.
- MCP servers: the protocol revisions a server speaks, each tool's
  input and output schema in `api/`, tools on the surface list.
- Formats: JSON Schema 2020-12 for objects, OpenAPI 3.1 for routes,
  AsyncAPI 3.0 for events (C2).
- Event subjects are owned: `plugin-<name>` and `annex-<name>` belong
  to the plugin and the annex, and no host raises under them. Carrying
  such an event is a carry, not an originate, and no host carries one
  until the mechanism is specified.
- The API changes tool, `tools/api_changes.py` (C3): the delta between
  two commits' `api/`, for the CI job summary and the release notes; in
  a minor it marks removals and changes, in a patch everything.

### Plugin standard (new, manifest `"plugin": 2`)

- Plugins are `src/` and a release package. A plugin's release
  workflow builds `dist/` once from the tagged commit, on a hosted build
  platform, and attaches one gzipped tar, `<name>-<tag>.plugin.tgz`:
  the manifest, `dist/`, the skill files and an index of their sha256
  sums (§3a). The package digest is what the vetted list, an admin's
  approval and a default entry name; the host runs a package only at
  that digest. The audit rebuilds the whole package from source, and
  our own plugins must match. Our own packages carry SLSA v1.1 Build
  Level 2 provenance.
- Sideloading (§3b): an admin may upload a third-party plugin's release
  package where it has no repository the host can reach. The host checks
  it against §3a, §4, §7 and §8 and refuses one that fails. It is pinned
  by digest, never on the vetted list, never blessed, never an adapter
  or cycle plugin, off unless the admin turns it on, and marked "not
  verified" outside the view's frame. For testing, a host may take the
  upload over MCP under an admin's sign-in: it only checks by default,
  and installs only with a setting the admin turns on in the host's own
  interface.
- Our own plugins are open source when they ship (§3a): a plugin
  repository of ours is made public, under an open source licence,
  before its first package goes on the vetted list, and is tested by
  sideloading until then.
- Code runs in a WebAssembly sandbox with one host API written in WIT,
  as its own operating system user, apart from the core. WebAssembly
  modules are pure compute; ordinary plugins use core modules only.
- The manifest names its `actions`, lists the origins of any plugin
  that asks `http` or `net:`, the host spec revision it was built
  against and its skill files. The licence field waits until a host's
  schema has it.
- Trust: a signed vetted list for our own plugins and a person's
  approval for the rest; grants an admin gives by hand for anything on
  a person's path, `device:<feature>` and `viewer:login` among them.
  When the list has only expired, the adapter commit last approved keeps
  running, with a warning; nothing new is approved and cycle plugins
  are skipped.
- Blessed plugins (§11): blessing is the owner's act alone, kept in a
  gate file, naming the repository by its stable id, the kind and the
  most it may ask; only commits of the protected branch, signed only
  when the merged tree is the reviewed tree. A host may name a reviewing
  account or none; with none, the blessing rests on who can merge to
  the protected branches, and the host's spec says so. The signing job
  checks a blessed merge's approving review.
- Adapter plugins (§2a): `kind: "adapter"`, blessed and ours only,
  called by the core, outside the plugins switch, carrying out the
  core's writes. Their one way out is `http.request` to listed origins
  under a route table, with GraphQL as persisted operations; the host
  holds the credential. An adapter may be one WebAssembly component
  built from Rust, implementing the host's adapter world.
- Cycle plugins (§2b): a blessed plugin of `kind: "cycle"` the host
  loads into a cycle's agent. It runs in the cycle's sandbox, asks only
  `cycle:<role>`, is vetted whole and fetched before the cycle, and is
  never loaded into a role that reviews. Every cycle's record names the
  cycle plugins it loaded or skipped.
- Views: one custom element on the kit, in a sandboxed opaque-origin
  frame, known by a `MessageChannel` port the host transfers per load.
  The frame's `connect-src` is `'none'`: a view's network goes over its
  port to the host and the request gate. Messages are typed, versioned
  and checked; the host issues every press nonce, single use, and the
  answer goes only to the pressing frame; a press that acts as the
  person needs a confirm in the host's own page. A view's worker is a
  `blob:` worker under the frame's policy. A view's GraphQL reads are
  one query, never a mutation, under the host's caps.
- Network (§2, §5, §6, §14): `net:` for either side, always through the
  host. One destination list and one request gate; the manifest only
  asks; `methods` and a body policy per origin; the reserved origin
  `parent`, whose reach is not authority. Manifest origins are exact
  and signed; the host's configuration may narrow them, or widen with a
  leftmost `*.` label as a recorded choice, never adding a credential.
  With an upstream set, every call goes through it, a person's too, the
  upstream authenticated by mutual TLS alone and trusted by a pinned key
  set.
- Hardening (§14): processes confined by the operating system; TLS 1.3
  or 1.2 AEAD, no 0-RTT; body caps after decompression, `gzip` or
  `identity` only; egress through processes of their own user;
  host-call deadlines and budgets, output escaped, no precompiled code,
  secrets redacted; audit jobs without identity, secrets or network,
  apart from the one signing job.
- Not in v3: `issue:advisory` and `feed:advisories` wait for a later
  minor.

### Repository conventions (now a page of their own)

- The files, CI jobs (`architecture`, `types`, `plugin`, `oracle`),
  review questions for R11 to R15, A7 and C1 to C9, and grading.
- v2.1's machinery, whole: the `.tehas/` layout (pointer, checks,
  vendored libraries), the check library
  [v3/checks/rust.toml](v3/checks/rust.toml), the pin (`[checks]
  profiles` and `[sha256]`, §1.3) and taking a version with
  `tools/dot_tehas.py` (§1.4), with the upgrade rule: a changed library
  pattern is re-measured, each moved `max` with a `why` naming the
  version, and the base's checks are read with the base's own libraries
  under the base's own pin.
- Proofs before a final tag (§7): a part with Rust code keeps Kani
  proofs beside the code and runs all of them, last, in its release
  gate. A final (`vX.Y.Z`) is tagged only on a green gate run with every
  proof, on that exact commit. Alphas, betas and release candidates may
  be tagged without them. A part with no proofs yet writes a departure
  naming what it will prove first.
- Formats: MADR 4.0 for decision records, arc42 sections for
  `docs/architecture.md`, Diátaxis for `docs/`, SLSA v1.1 Build L2 for
  trusted release workflows.

### Patterns

- v2's plus the microkernel, capabilities and least authority,
  WebAssembly sandboxing, islands architecture and origin isolation,
  micro frontends in one application shell, test oracle and
  specification by example. Each rule names the patterns it rests on.

### Tools

- The v3 architecture script (`tools/architecture.py`): it knows `v1`,
  `v2`, `v3` and their minors, enforces from v2 on in order, and refuses
  a later major by name. From v3 it requires R11 to R14's checks where
  they apply, reads only `src/` for those rules in a plugin, checks that
  `AGENTS.md` names the version, and checks each toolchain pin against
  `[platform]`. A symlink is not followed, a UTF-16 file is read as
  UTF-16, a byte that is not UTF-8 hides nothing, and a check whose files
  match nothing fails from v3. At v2 it gives what the v2 script gave.
- `tools/dot_tehas.py` writes AGENTS.md's standard link at the stamp,
  `tehas-standard/tree/<stamp>/v3`, and vendors the oracle kit for a
  repository that keeps one.
- The oracle kit, `tools/oracle/`: runs a product's scenarios on its
  prototype and on its built pages. A repository copies `kit/` byte for
  byte and checks it against `tools/oracle.sha256`.
- BCP 14 key words and normative references in every file.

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
