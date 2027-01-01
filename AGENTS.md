# Changing tehas-standard

This repository holds the standards of the tehas system, in lines:
frozen history for `v1`, and for `v2` and `v2.1` in their date tags,
and one living directory per line: `v2` from its stamp `v2.1`, and
every major from `v3`. Read README.md and VERSIONS.md first.

- **Frozen history is never edited.** The frozen `v2` is the tree of
  the tag `2026-11-26`, the frozen `v2.1` the `v2.1/` directory in the
  tree of `2026-11-30`; `v2.1/` is no longer on main. A correction
  lands in a living line.
- **A new major is a new directory.** Copy the latest line's directory
  whole to `stdN/` (from std4 a major is named `stdN`, never `vN`),
  change it there, add its row to VERSIONS.md and its entry to
  CHANGELOG.md.
- **v3 is closed at v3.5.** `v3/` takes no addition and no fix: it
  stays as at its last stamp, `2026-12-06.3`, and `scripts/check.py`
  fails if it changes. What came after it went to `std4/`, which holds
  all of v3.5, and now goes to the latest line.
- **A rule or a fix lands in the latest line**, `std6/` today
  (VERSIONS.md names the lines). A change to an earlier living line
  (`std4/`, `std5/`) is a minor of that line too: it gets its own section in
  CHANGELOG.md and its own stamp, and every later line takes the same
  text in the same pull request.
- **A living line is edited on purpose.** `v2/` from v2.1 and, from
  `v3`, each major is one directory that lives: a minor is a change to
  `vN/` plus a stamp, never a copied directory. The change lands
  through a pull request like anything else, and the stamp makes it a
  version. main's line is the standard's current text and technically
  always valid; the stamps are what the references check, what
  followers resolve at each run and what a frozen repository pins.
- **Stamps are dates.** In a living line a stamp is a date tag,
  `2026-12-05` (`.2` and up the same day), made whatever the round
  says. It is annotated, its subject names the version
  ("tehas-standard v3.2"), and its body carries that version's
  changelog notes and the round's verdict: conformant, or NOT
  VERIFIED. A stamp never moves. The line's head (`vN`) is the only
  moving tag; it sits at the line's latest stamp, and a repository
  that writes `version = "vN"` resolves through it at each run. Every
  stamp is a date tag: v3.0 is `2026-12-05`, v3.1 `2026-12-05.2`,
  v3.2 `2026-12-05.3`. The named tags `v3.0` and `v3.1` were removed
  on 2026-12-05 and no named stamp is made. Frozen history keeps its
  date tags as they are.
- **Each version directory is complete.** `coding.md` is its root and names
  the other files valid with it.
- **Rules use BCP 14 key words** (MUST, SHOULD, MAY) in capitals. Each rule
  says how it is checked and names the patterns it rests on.
- **External APIs only.** Internal APIs of any repository never go into a
  standard.
- **This repository is public.** Never write private repositories' details,
  client names, host names, tokens or session names here.
- **Style:** plain, short sentences, no em dashes. Name things by what they
  are, not how good they are.
- **Commits** say what changed and why, with no tool-generated trailers or
  footers. Every change lands through a pull request.
- **Check before you push:** `python3 -I scripts/check.py`,
  `python3 -I -m unittest discover -s tools -p '*_test.py'` and
  `python3 -I -m unittest discover -s scripts -p '*_test.py'`. A change
  under `tools/oracle/` also runs the steps of
  `.github/workflows/oracle.yml`. The three jobs `check`, `oracle` and
  `zizmor` are required on main.
- **A date tag never moves and is never removed.** A ruleset on GitHub
  refuses both for every tag that starts with `20`; the heads (`v2`,
  `v3`, `std4`, `std5`) move.
- **A change adds its changelog entry as a file**, not in `CHANGELOG.md`,
  where two open pull requests conflict: `changelog.d/<issue>.md`, or with no
  issue the branch's name with each `/` a `-`, written as the entry will
  read. The pull request that readies a version makes its section and runs
  `python3 -I scripts/collect_changelog.py --section std5.4` (the version's
  own name), which moves the entries there and removes their files.
  `scripts/tag.py` refuses a stamp while an entry waits.
- **Tag through `scripts/tag.py`**, never `git tag`: it makes the
  date tag, carries the changelog entry in the note, records the
  round's verdict there and moves the line's head. A later clean round
  for a stamp that was not verified adds a date tag on the same commit
  saying conformant. Conformant is a label the references (the
  factory, the industry, the obeya) grant in a clean round, read from
  the note, never from the stamp alone.
- **Minors add, majors remove:** a minor adds rules or refines wording
  and never takes anything out; a removal or a breaking change opens a
  new major (std5; from std4 a major is named `stdN`, never `vN`),
  which need not resemble the one before.
