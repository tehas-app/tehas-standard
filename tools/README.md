# Tools

- `annex_package.py`: packs an annex release's program tarball and
  checks one as a vouching party does, the signature aside, with its
  tests in `annex_package_test.py` ([std5/plugins.md](../std5/plugins.md)
  §11a). Its tests pack the template annex in `testdata/annex-template/`.
- `api_changes.py`: the API changes between two commits of a part
  (contracts C3), its lists, its JSON Schemas and its `openapi.yaml`.
- `architecture.py`: the architecture script. It runs every line from v2
  to std5
  ([std5/architecture-script.md](../std5/architecture-script.md)), with its
  tests in `architecture_test.py`. It knows no repository: what it checks
  is the repository's own `.tehas/architecture.toml` (or `architecture.toml`
  at the root, before the move), merged with the check libraries the
  repository vendors or follows
  ([std5/repository.md](../std5/repository.md) §1.3).
- `dot_tehas.py`: moves a repository to `.tehas/` (`migrate`) and takes a
  version (`sync`), with its tests in `dot_tehas_test.py`
  ([std5/repository.md](../std5/repository.md) §1.4).
- `library_test.py`: tests of std5's own check library (`std5/checks/`).
  It stays here, as a repository vendors the script's tests alone;
  `vendored_test.py` runs those beside nothing but the vendored files.
- `release_notes.py`: checks a part's release notes file against the
  one shape of the standard (the opening line, the Changes and Known
  headings, each change's own pull request cited, the counted red
  tests, the compare link), with its tests in `release_notes_test.py`
  ([std5/repository.md](../std5/repository.md) §7). Its good cases are
  the real notes in `testdata/release-notes/`.
- `ui_plugin.py`: checks a UI plugin's built package against the view
  rules drafted for std6
  ([proposals/std6-plugin-views.md](../proposals/std6-plugin-views.md)):
  names, the HTML list, addresses, style sheets, declared access, and what
  a view's code may reach. It reads files alone, ends with 1 on any break,
  and treats what it cannot read as a break. The HTML list is
  `ui_plugin_html_list.json`, a draft in the Sanitizer API's form. Its
  tests in `ui_plugin_test.py` hold a case that keeps each rule and cases
  that break it. No repository has to run it before std6.
- `ui_plugin_hostile.json` and `ui_plugin_hostile.mjs`: hostile documents,
  each with its reason and the text that may be left of it, and the module
  that runs them in a page through a host's own cleaning. A host's browser
  tests load both. `ui_plugin_test.py` holds that the package check refuses
  every one of them.
- `oracle/`: the oracle kit, which runs a product's scenarios on its
  prototype and on its built pages, with a starter template and the kit's
  own tests. Its hashes are in `oracle.sha256`.

## Taking the architecture script

A repository copies the scripts it runs byte for byte from the tag of the
version it follows, into `scripts/`, and never edits its copies.

**From v2.1** the copy is made by `dot_tehas.py`, and the pointer pins it:

```
python3 -I dot_tehas.py migrate --version v2.1 --ref refs/tags/2026-11-30 --root <repository>  # the move, once
python3 -I dot_tehas.py sync --version <version> --ref refs/tags/<tag> --root <repository>     # each later version
```

Each fetches tehas-standard at `--ref` (a shallow `git fetch` of the
public repository, no token): a version's tag is its tag date, so `--ref`
names the tag and `--version` the directory and pointer value. The default
ref is `refs/tags/VERSION`, for the versions tagged before tags became
dates. They copy the libraries and scripts the
repository uses, writes their sha256 in `.tehas/tehas.toml`, and runs the
architecture script. `migrate` also writes AGENTS.md's link to the
standard as `tehas-standard/tree/<tag>/<version>`: the tag it fetched and
the version directory, so the link lands on the frozen tree - the
version's name is the directory and the pointer value, the tag is the
date. The script then refuses any vendored file that
differs from its hash, so CI needs no network. A repository vendors only
the scripts it runs (in CI or in its own verify script).

**At v2** the copy was made by hand from the tag `2026-11-26` (sha256
`485a7e639236c5236e542ff7fb2c9b9d815fcb7646745cbdb5c89f180cd0452b`), and
checked against that tag's `architecture.py.sha256`:

```
git -C tehas-standard show 2026-11-26:tools/architecture.py > <repository>/scripts/architecture.py
cd <repository>/scripts && sha256sum architecture.py
```

`tools/architecture.py.sha256` here is the hash of the script on this
branch. The tests may be copied the same way to
`scripts/architecture_test.py`. A change to the script is a pull request
here, with a new hash; repositories take it with the next version.

The script's own run is its CI job: `python3 -I scripts/architecture.py`,
with `--base <the pull request's base>` on a pull request. A run without
`--base` compares with nothing, so a workflow that wants the downgrade
guard on a push passes the push's previous commit as `--base`.

## Taking the oracle kit

The oracle kit serves R15 of the coding standard: a product's prototype is
the reference, and the same scenarios run on the prototype and on the built
pages, so a difference between them fails. The kit is the generic part:
the runner, the two drivers, the waits, the jsdom stand-ins, the fixture
starter and the browser run. The product keeps its scenarios, its sample
data and its settings.

```
tools/oracle/kit/        the kit, copied byte for byte
tools/oracle/template/   a starter: prototype/index.html, prototype/oracle/
                         (settings, scenarios, package.json and its lock)
                         and built/, a tiny fixture serving a built copy
tools/oracle/test/       the kit's own tests (node --test, Node 22)
tools/oracle.sha256      the sha256 of each kit file, as sha256sum writes it
```

**Take it.** A repository copies `tools/oracle/kit/` from the tag it
follows into `prototype/oracle/kit/`, byte for byte, and never edits the
copy. From `.tehas/`, `dot_tehas.py` makes the copy: `migrate` and `sync`
vendor the kit for a repository that has `prototype/oracle/oracle.config.js`,
check each file against the tag's `tools/oracle.sha256`, and pin each in
`.tehas/tehas.toml` `[sha256]`, so the architecture script refuses a changed
copy. `sync` takes the kit whole: a file the new tag no longer lists is
removed. They also copy the tag's `tools/oracle.sha256` as
`prototype/oracle/kit.sha256`, pinned like the kit, and refuse a file in
`kit/` that the tag's kit does not list, naming it. The kit checks itself:
against `ORACLE_KIT_HASHES` when it names a list, else against
`kit.sha256` beside the kit, `kit/run.js` and `kit/browser.js` refuse to
run if any kit file differs from its hash, or if the folder holds a file
the list does not name. CI needs no network for the check. A limit: a kit
file that is a hard link to a file elsewhere is written through, since
nothing in the folder shows it; git stores the file, not the link. A change to the kit is a pull request here, with new hashes;
`scripts/check.py` checks that `tools/oracle.sha256` matches the kit.

**Write.** The product writes three files, as the template has them:

- `prototype/index.html`: the prototype, one file served without a build,
  its addresses hash routes;
- `prototype/oracle/scenarios.js`: the scenarios. Each is
  `scenario(name, fn)`, or `designed(name, reason, fn)` for a design shown
  in the prototype only, which the built run lists with its reason. A
  designed scenario with no reason fails. They import from
  `./kit/scenario.js`, and read and press only through the page the driver
  gives (`kit/types.js`);
- `prototype/oracle/oracle.config.js`: the settings. The prototype file
  and the scenarios; the built pages' base path; the fixture's command,
  arguments, environment and the pattern of its ready line, whose first
  group is the address it serves at; the page module, its export and how
  to start it; which built requests are a live stream that stays open
  (`built.live`, required for the built run); how the prototype's address
  names a sample world (`sample`, needed only by a scenario that asks for
  one); the browser run's routes and its `shown(page)` test; and the
  product's own stand-ins, page members, loading selector and fixture
  reset. A missing or malformed key stops the run with its name. The kit
  has no product's defaults for these.

**Run.** `prototype/oracle/package.json` pins `jsdom` 24.1.3 and
`playwright-core` 1.49.1 exactly, and has four scripts:

```
npm test               the scenarios on the prototype, in jsdom
npm run test:built     the same scenarios on the built pages
npm run test:both      each scenario on both; a difference fails
npm run test:browser   the built pages in Chromium, at 390 and 1280 px
```

`test:both` is the CI job: `npm ci && npm run test:both` in
`prototype/oracle`, with `ORACLE_KIT_HASHES` set. `test:browser` says
SKIPPED and exits 0 where no browser is found or playwright-core is not
installed, unless `ORACLE_BROWSER` names a browser: then each of those
fails, and the browser must start. `ORACLE_BASE_URL` runs against a fixture
already serving; `ORACLE_SHOTS` names a folder for screenshots.

Here, `.github/workflows/oracle.yml` runs the kit's tests and the
template's `test:both` on a scratch copy with the kit vendored in:

```
(cd tools/oracle/template/prototype/oracle && npm ci)
node --test tools/oracle/test/*.test.mjs
node tools/oracle/test/scratch.mjs test:both
```

## Packing an annex release

An annex's release workflow packs each architecture's program tarball
with `annex_package.py`, copied from the tag it follows, then checks it
before it signs (plugins std5 §11a):

```
python3 -I annex_package.py pack --root <repository> --program <built program> \
  --repository <repository name> --program-name <program> --annex <annex> --tag <tag> \
  --arch <x86_64|aarch64> --repo-id <the repository's immutable id> \
  --commit <the tagged commit> --out <dist>
python3 -I annex_package.py check <dist>/<repository>-<tag>-linux-<arch>.tar.gz \
  --repository <repository name> --program-name <program> --annex <annex> --tag <tag> \
  [--key <release key .pub>]
```

Both subcommands take the repository's own name, which names the release
file and its one top folder: the file is the repository's name with the
tag and the platform, and the archive holds one top folder named for the
repository and the tag, with the version, the commit and the licence at
its top and the program under its `bin/`. A further program is one more
`--with-program <name>=<built program>` for `pack`, once for each: they
stand beside the first under `bin/`, and `PROGRAMS` at the top lists them
all. `check` needs no option for them. `pack` takes the plugin roots
from `<repository>/plugin/`, built first by the repository's build
command, writes the claim (`requires.annex`, `repo_id`, `commit`) into
each packed manifest from its arguments, and writes the tarball and its
`.sha256` the same way every time. `check` prints the vouched entry the
tarball earns. Neither touches a signature: the workflow, or the annex's
owner at home, signs each tarball and the requires file with `minisign -S
-t "<repository> <tag> <file>"`, prehashed (never `-l`), and checks each
with `minisign -V -H`.
