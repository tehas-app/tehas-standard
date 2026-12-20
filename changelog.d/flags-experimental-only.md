- Only an unfinished feature has a flag (std5/contracts.md C11): off while it
  is built and while it is experimental, a new state a release honours. The
  change that ships a feature takes its flag out, so nothing that is on by
  default has one. The record's `state` alone says whether a feature is
  on: `default`, `seam` and `[ratchet]` are gone from it. Moving a feature
  between parts (C12) follows.
  It turns a MUST of std5 around, which by the rule of minors would open a
  new major; the owner allowed it in std5 once (2026-12-20), since no
  released reference declares std5 yet.
