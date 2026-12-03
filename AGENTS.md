# Changing tehas-standard

This repository holds the standards of the tehas system, each version in a
directory of its own. Read README.md and VERSIONS.md first.

- **Never edit a tagged version directory.** Once `vN/` or `vN.M/` is
  tagged, it is fixed. A correction, an addition, a removal or an undo is a
  new version: copy the latest directory whole to the new one, change it
  there, add its row to VERSIONS.md and its entry to CHANGELOG.md.
- **Tags are dates.** A version's tag is the day it is tagged,
  `2026-12-03`; a second version tagged the same day takes `.2`, a third
  `.3`. The tag is annotated, its message names the version it freezes
  ("tehas-standard v3.1") and its body carries that version's changelog
  notes, and it points at the commit whose tree holds the complete
  version directory.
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
- **Tag through `scripts/tag.py`**, never `git tag`: it stamps the
  annotated date tag, carries the changelog entry in the note, and
  records the round's verdict there and in VERSIONS.md. The stamp is
  hard and unconditional; conformant is a label the references (the
  factory, the industry, the obeya) grant in a clean round, never by the
  stamp alone.
- **Minors add, majors remove:** a minor adds rules or refines wording
  and never takes anything out; a removal or a breaking change opens a
  new major (v4), which need not resemble v3.
