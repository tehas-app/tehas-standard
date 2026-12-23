# Proposal: a TLA+ spec for a design where processes and crashes meet

Status: draft proposal of 2026-12-23. It is not standard text and changes
nothing. No repository has to write a TLA+ spec, and none is a departure
without one. It becomes rule text in std6 only if the trial in §5 holds.

## 1. The problem it solves

Some designs fail only in an order of events nobody thought of: a process
stops between two steps, a reply is lost, a person acts in between. A test
covers an order someone wrote down. A review covers the orders its reader
thinks of.

[TLA+](https://github.com/tlaplus) is a language for writing such a design
down as a small model. Its checker, TLC, tries every order of the model's
steps within set bounds, and prints the steps to the first one that breaks
a stated property.

It checks the design, not the code. Kani, which std5 asks for
([std5/repository.md](../std5/repository.md) §7), checks Rust code for
every input within a bound. Neither replaces the other.

## 2. What std5 already says

- R3 has the shell write what it will do before doing it, where losing
  work to a crash matters.
- R6 has an adapter retry what is safe to retry.

Neither asks how a design is shown to hold when the crash or the lost
reply comes at any step.

## 3. The rule as proposed

**When.** A design SHOULD have a TLA+ spec when both hold:

- two or more processes, or a process and a person, change the same state;
- a crash or a lost reply between two steps can lose work or repeat it.

A page, a plain feature, or state that one process owns needs none.

**Strength.** SHOULD for such a design. MUST only for a contract that
several adapters implement: one model is checked once, and every adapter
runs the same tests.

**Where.** In the repository that owns the design, beside its written
spec: `docs/specs/<name>.tla` and the checker's settings files. The
standard holds this rule and a template, never a repository's model.

**What it holds.**

- The actors, and the crashes, lost replies and delays it allows.
- The properties, each also in plain words that a person approves.
- The bounds it was checked within, and what it leaves out.
- At least one version broken on purpose, such as one with the lock taken
  away, that the checker must fail. A model that cannot fail shows nothing.

**When it runs.** When the spec or the model changes, with the checker
pinned by version and sha256. It is not part of a build or a release gate,
and nothing of it ships.

**How it reaches the code.** Each property names an ordinary test, or says
why it has none. The test puts the crash, the lost reply or the other
actor between the two steps. Without it the model and the code drift
apart, and nothing shows it.

*Checked:* a script can check that a `.tla` file has its settings, its
broken version and the tests it names, and CI can run the checker when the
model changes. Whether a design needs a spec is a review question.

## 4. What is known so far

Two small trials, both on designs of public repositories:

- **The industry's rollout**, at v2.2.0. The model showed three faults in
  the design: tehas-app/tehas-industry#3267, #3268 and #3269. Reading the
  code had already raised the first two; the model showed that the fix of
  one does not cure the other. Its largest check covered about 1.7 million
  states. Most checks took seconds, the
  longest about three minutes.
- **An adapter's writes to a code host.** The model showed a comment that
  can be posted twice (tehas-app/tehas-factory#5844) and an edit that can
  replace a person's (tehas-app/tehas-plugin-github#377). Its largest
  check covered 14,501 states, in about two seconds.

Against it: careful reading found faults of the same kind without a
model, such as tehas-app/tehas-industry#3294, and ordinary tests then
reproduced them (tehas-app/tehas-industry#3299). So the trials show that a
model finds real faults. They do not show that it finds what reading
misses.

## 5. The trial that decides

The adapter write journal, tehas-app/tehas-factory#4281, before it is
built. It waits until the factory's specs agree on how the journal works.

1. The written spec is settled, and reviewed by reading alone. What the
   review finds is written down first.
2. One small model is written and checked.
3. What only the model found is listed.

- **It changed the design in a way reading did not:** §3 becomes rule text
  when the std6 line opens.
- **It did not:** this proposal closes, and TLA+ stays a tool anyone may
  use and nobody has to.

## 6. Open

- Whether the checker, which needs Java 11 or later, runs in each
  repository's CI or in one shared workflow.
- Who reads a model in review. A model nobody else can read is not
  reviewed.
- Whether the smaller lesson, a test that puts a crash or another actor
  between two steps, belongs in std5 without waiting for this.
