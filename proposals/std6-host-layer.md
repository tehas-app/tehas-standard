# Proposal: the host of extensions is a layer above the core

Status: a draft proposal of 2027-01-01. It is not standard text, changes
no rule, and asks nothing of any repository yet. The direction is the
owner's of the same day; the rule text below is a draft for review.

## 1. What changes, in short

R8 says that dependencies point inward: the core depends on nothing of
the shell or the adapters. It says nothing of the code that hosts
extensions, the code that reads, vets, starts and serves plugins or
annexes. That code needs much of the core, so it grows inside the core
unless a rule keeps it out. The architecture standard names the goal,
"small cores", under "What follows from them", but no rule asks for it and
no check holds it.

This proposal adds one rule beside R8: the host of extensions is a layer
of its own, above the core, and the core never names it.

## 2. Why

- **It happened.** In the factory the plugin host grew inside the core
  crate until it was about 48,000 lines of it. Moving it out is now an
  epic of seven steps over several releases (the core split,
  tehas-app/tehas-factory#3776). A rule at the start would have cost a
  crate and a line of a crate graph.
- **It keeps the core small.** "Small cores" is the first thing the
  architecture standard says follows from its rules. A host is the one
  part that every extension pulls on, so it is where a core grows first.
- **It is cheap to check.** A repository that has a crate graph check for
  R8 holds this rule with one more layer in that check.
- **It fits the parts we have.** The factory hosts plugins; the industry
  hosts annexes. Any later part that takes extensions meets the same
  pull.

## 3. The rule, as a draft

For std6's coding standard, after R8:

> **R8a. The host of extensions is a layer above the core.** MUST. Code
> that reads, vets, starts or serves plugins or annexes lives in a crate
> or module tree of its own. It may depend on the core; the core never
> names it, not in a use line, a path or a re-export. Code that only one
> extension uses lives with that extension, as "Small cores" says.
> *Checked:* the crate graph, with the host in a layer above the core. A
> repository that is moving such code out of its core counts, in
> `.tehas/architecture.toml`, the lines of host code left in the core and
> the places outside it that name that code, each with a `max` that only
> falls, until both are 0 and the crate graph holds the rule.
>
> *Patterns* ([patterns.md](../std6/patterns.md) §2 and §7): the
> dependency rule; microkernel.

Whether it is a rule of its own or a second paragraph of R8 is open
(section 6).

## 4. What it asks of each repository

| Repository | Today | What it would do |
| --- | --- | --- |
| tehas-factory | The plugin host is moving out of `tehas-core` into `tehas-plugin-host` (tehas-app/tehas-factory#3776). Three counts in `.tehas/architecture.toml` already fall as it moves. | Nothing new: the split is its migration, and the three counts are the ratchet the rule names. Conformant when the split's last step is in. |
| tehas-industry | Its annex code sits in several crates, among them `service-containers`, `workshop` and `industry-host`. | To be mapped: whether any of it is in a crate the core layer holds, and a layer for it in its crate graph check if it has one. |
| Plugins and annexes | They host nothing. | Nothing. |

## 5. How it would come in

A minor of std6, since it only adds a rule: a repository that follows
std6 and has no host code in its core is conformant on the day it is
stamped. A repository with host code in its core declares the counts of
section 3 and lowers them release by release; the check does not fail
while each count is at or under its `max`.

## 6. Open questions

1. A rule of its own (R8a, or the next free number) or a paragraph of R8?
2. Is "module tree of its own" enough for a repository that is one crate,
   or must the host be a crate?
3. Does the architecture standard's "Small cores" move from "What follows
   from them" into a rule of its own at the same time?
