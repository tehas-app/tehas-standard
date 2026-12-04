# Changing tehas-standard

This repository holds the standards of the tehas system, in lines:
frozen copies for `v1`, `v2` and `v2.1`, one living directory per
major from `v3`. Read README.md and VERSIONS.md first.

- **Frozen history is never edited.** `v2/` and `v2.1/` are fixed as
  their tags hold them. Nothing new is written there: a correction
  lands in a living line.
- **A new major is a new directory.** Copy the latest line's directory
  whole to `vN/`, change it there, add its row to VERSIONS.md and its
  entry to CHANGELOG.md.
- **A living line is edited on purpose.** From `v3` a major is one
  directory that lives: a minor is a change to `vN/` plus a stamp,
  never a copied directory. The change lands through a pull request
  like anything else, and the stamp makes it a version. main's line
  is the standard's current text and technically always valid; the
  stamps are what the references check and what followers pin.
- **Tags: the name and the date.** In a living line the stamp is the
  named tag, `v3.1`, made even when the round fails, its note then
  saying NOT VERIFIED. The date tag, `2026-12-04` (`.2` and up the same
  day), is made only by a clean round, on the stamp's commit, so it
  always means verified on that date. Both are annotated, the subject
  names the version ("tehas-standard v3.1"), and the body carries that
  version's changelog notes. A stamp never moves. The line's head
  (`vN`) is the only moving tag; it sits at the latest stamp with a
  date tag. Frozen history keeps its date tags as they are.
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
- **Check before you push:** `python3 -I scripts/check.py` and
  `python3 -I -m unittest discover -s tools -p '*_test.py'`.
- **Tag through `scripts/tag.py`**, never `git tag`: it makes the
  named tag, carries the changelog entry in the note and records the
  round's verdict there. When the round is clean, the first time or on
  a later run for the same stamp, it adds the date tag and moves the
  line's head. The named tag is unconditional; conformant is a label
  the references (the factory, the industry, the obeya) grant in a
  clean round, shown by the date tag, never by the stamp alone.
- **Minors add, majors remove:** a minor adds rules or refines wording
  and never takes anything out; a removal or a breaking change opens a
  new major (v4), which need not resemble v3.
