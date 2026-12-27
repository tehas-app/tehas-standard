# Proposal: infrastructure, two platforms behind one port

Status: draft proposal of 2026-12-24. Nothing here is a rule of any
line. The owner asked on 2026-12-23 whether the standard should be
extended to include something for infrastructure, and ruled on
2026-12-23 that the answer goes here as a proposal now, aiming at a
document of its own, `std5/infrastructure.md`, with rules numbered I1
and up. This page holds the proposed rules, the why and the gates.
The rules join the std5 line by a minor (a minor adds, and this adds)
when the gates of §2 hold. On 2026-12-27 the owner confirmed that line
and answered five of this page's open points (§6, §7).

What has run: the port, its fake and its conformance kit exist, and an
adapter for Incus and one for Kubernetes have each passed the kit, on
one host and on one cluster of a single node. Nothing has run on
several hosts, on OVN or on a managed cluster.

It builds on the confinement rules A9 to A11
([std5/architecture.md](../std5/architecture.md),
[std5-confinement.md](std5-confinement.md)). It does not repeat them.

## 1. Why

std5 says what a confined run is. It does not say:

- what a platform is, and which two the system runs on;
- what a host or a cluster must offer before the system runs on it;
- what must be the same on both platforms, and what may differ;
- how a program says what it needs from its platform
  ([std5/repository.md](../std5/repository.md) §1.1 says these keys
  join `[platform]` "by a later minor, with the infrastructure tooling
  as its reader");
- where an industry's own infrastructure details live.

Without those rules each part answers them alone, and the two
platforms drift apart.

Why a document of its own and not A12 and up. The architecture
standard is about how programs are cut and how they meet. These rules
are about where programs run and what that place owes them. They have
their own reader (whoever sets a host or a cluster up) and their own
profiles, one a platform.

## 2. The gates before the rules join the line

After the confinement proposal's own gates:

1. The platform port exists with a fake and the conformance kit of
   I14, and the fake passes. Holds since 2026-12-24.
2. One adapter passes the kit on a real host. Holds since 2026-12-24,
   for Incus.
3. The second adapter passes the same kit. Holds since 2026-12-26, for
   Kubernetes.
4. The new document has what A6 asks of a standard for adapters: its
   terms, guarantees, contracts and conformance checklist. [PLANNED]

Gate 4 is what is left, with the owner's yes to the rules. Until then
this page may change freely.

The kit's runs so far were started by hand. I14's jobs in CI, and the
end-to-end run on both platforms (A5), do not exist yet. They are what
the rules ask for, and not gates.

## 3. Terms

| Term | Means |
| --- | --- |
| a platform | Incus or Kubernetes: what an industry, its factories and their runs are run on |
| the platform port | the one interface through which a program asks a platform for a machine or a run: A9's runtime port, with the steps for a machine |
| an adapter | the one module that knows a platform |
| a machine | a program that lives, in a virtual machine of the platform's own (A10's `machine` class) |
| a run | a confined one-shot (A9) |
| a tenant boundary | the platform's own unit of isolation and quota that holds one factory and its runs |
| a capability | one thing a platform can do, by name, that not every platform can |
| the definition | the file in an industry's own repository that says what infrastructure that industry runs on |
| the profile | what the standard asks of one platform: its floor, its objects for each rule, and how it is set up |

"Platform" is already the word of `.tehas/tehas.toml`'s `[platform]`
table, which holds toolchains today. The two uses meet in I11.

## 4. The proposed rules

**I1. Two platforms, one port.** The tehas system runs on Incus and on
Kubernetes (owner, 2026-12-06). A program that needs a machine or a
run asks the platform port. An adapter answers for each platform, and
no module outside an adapter names a platform's objects, commands,
paths or settings.

*Checked:* two checks join the rust library, as `docker-argv` and
`systemd-calls` are there today: one for Incus's program and API
paths, one for Kubernetes's API groups and its programs. Each counts
only inside its adapter.

*Patterns* ([std5/patterns.md](../std5/patterns.md) §1, §2):
information hiding, ports and adapters.

**I2. A machine has steps of its own.** A9 gives a run six step words.
A machine is asked through the same port with these:

- `make(name, spec)` makes it from a signed release (I10);
- `confirm(name)` reads back what the platform applied and fails
  closed on a difference;
- `poll(name)` reports its state without assuming it;
- `stop(name)` and `start(name)`;
- `run(name, command)` runs one command in it as a named user, and
  `put(name, file)` writes one file in it;
- `remove(name)` removes it and its disk;
- `owned_by(owner)` lists the machines carrying an owner's label.

Draining a program before a stop, and upgrading it, are that program's
own API's, not the port's. The port offers no step that ends work in
progress without the caller asking for exactly that.

*Checked:* in the conformance kit (I14).

*Rests on:* the Cluster API machine contract (a provider id, one
"provisioned" answer); the Kubernetes version skew policy (drain
before stop).

**I3. Every step is named by its caller and safe to ask again.**

- The caller chooses a machine's or a run's name. A `make` or a
  `start` with a name in use and the same request answers that machine
  or run. With a different request it is refused as existing.
- `kill`, `wipe`, `stop` and `remove` of what is not there succeed.
- A `make` or a `start` that fails leaves nothing behind.
- A step whose answer was lost may be asked again with the same
  fields.

This differs on purpose from the OCI runtime specification, where a
kill of a stopped container is an error.

*Checked:* each is a law of the kit.

*Rests on:* CSI (`CreateVolume`, `DeleteVolume`); CRI (stop and
remove); CNI (`DEL`).

**I4. A capability is declared, and a missing one is refused.** An
adapter answers `fingerprint`: the platform's version, whether it
meets the floor (I5), and the capabilities it has, by name. A request
that needs a capability the platform lacks is refused with a reason
that names it. Nothing is downgraded and nothing is emulated silently.
The capability names are this standard's, a closed list.

*Checked:* the kit asks for each capability an adapter does not
declare and expects the refusal.

*Rests on:* A10 ("it does not downgrade"); Nomad's driver
`Fingerprint`; CSI's capability calls.

**I5. The floor.** A platform runs the tehas system only if:

- it has hardware virtualisation, and a machine and a run each get a
  kernel of their own (A10);
- it is a supported release of its kind: Incus's long-term release or
  later, a Kubernetes minor its project still supports;
- it enforces deny-by-default egress at the tenant boundary (I8).

A host or a cluster below the floor is refused by name of what is
missing, before anything is made.

*Checked:* by `fingerprint`, and by the setup tool's own check before
it changes anything.

*Patterns* ([std5/contracts.md](../std5/contracts.md) C7): fail
closed.

**I6. One setting names the platform, and nothing else changes.** An
industry names its platform once. Every other setting, command, API,
event and page is the same on both. A factory and a run never learn
which platform they are on.

*Checked:* the end-to-end run of A5 runs on both platforms with one
setting changed.

*Rests on:* the twelve-factor app, configuration.

**I7. One tenant boundary for each factory, and the least identity
that works.** A factory and its runs live in one tenant boundary with
a quota. The program that asks the port holds an identity that can act
only inside the boundaries it manages. It never runs with the
platform's administrator identity.

*Checked:* the kit runs under the least identity and fails if a step
needs more. Review reads the setup for an administrator socket or a
cluster-wide role.

*Rests on:* NIST SP 800-207; the Kubernetes multi-tenancy guidance;
Incus's restricted projects.

**I8. Deny by default, in the platform's own terms.** A11 says a
confined run reaches the network only through the swap gateway. This
rule says how a platform holds that:

- the tenant boundary denies all egress by a policy object of the
  platform's own, and the only allowed route for a run is the gateway;
- the rule is enforced by address or by the platform's selector, never
  by a host name a client supplies;
- direct DNS, DNS over HTTPS and Encrypted Client Hello are closed to
  a run: the gateway ends TLS and resolves names itself;
- a platform that cannot fence one instance from its neighbours on the
  same network says so in its capabilities, and a `start` whose class
  needs that fence is refused there. What counts as that fence on each
  platform is in its profile (§5).

*Checked:* the kit starts a run and tries each way out: an address off
the list, a name that resolves to a private address, a direct
resolver. Each must fail.

*Rests on:* A11; NIST SP 800-207; RFC 9110 §9.3.6; RFC 9849; RFC 8484;
the OWASP Kubernetes Top Ten (network segmentation).

**I9. Everything made carries its owner, and is found again by it.**
An adapter labels every machine, run, disk and network it makes with a
fixed set of names: the owner, the factory, the class, the run. After
a restart a program lists by owner and reaps what it no longer knows,
before it takes new work. A reap takes the set of valid names, removes
the rest, and never runs beside a `make` or a `start`.

*Checked:* the kit makes, forgets, lists and reaps.

*Rests on:* CRI's label filters; CNI `GC`; Nomad's `RecoverTask`; A9's
`owned_by`.

**I10. What runs is signed and named exactly.** A machine is made from
a release whose signature the port's caller has checked
([std5/repository.md](../std5/repository.md) §7). A run's image is
named by digest (A10). What a platform itself needs (its own packages,
charts and images) is pinned by version and checked by its publisher's
signature where one exists.

*Checked:* an adapter refuses an image named by a tag. Review reads
the setup for an unpinned source.

*Rests on:* the OCI image specification; SLSA v1.2.

**I11. A program says what it needs from its platform.** The
`[platform]` table of `.tehas/tehas.toml` gains what the repository
conventions already say will join it. The keys (owner, 2026-12-27):

```toml
[platform]
rust = "1.x"                  # the toolchains stay as they are

os = "linux"
init = "systemd"              # or "none"
arch = ["x86_64"]
virtualization = "required"   # the program starts runs or machines
class = "machine"             # the class of A10 it runs as

[platform.resources]
cpus = 2
memory_mib = 4096
disk_gib = 20
```

- Every key is optional. A key left out asks for nothing, so a file
  that is valid today stays valid.
- `arch` lists the architectures the program runs on; the host has one
  of them. The resources are the least it runs with.
- The reader of these keys is the infrastructure tooling, and the
  architecture script stays the reader of the toolchains. The keys of
  both are one closed list, and both refuse a key outside it.
- `[platform]` then has two readers, where §1.1 gives a table one
  owner. The script owns the table and its list of names. It checks
  the names of these keys and leaves their values to the tooling.
- The container runtimes that §1.1 also names are not a key. `class`
  and `virtualization` say what a program needs, and A10 and the
  adapter choose the runtime.

*Checked:* the setup tool reads the table of each program it installs
and refuses a host that does not meet it, by the name of the key.

*Rests on:* [std5/repository.md](../std5/repository.md) §1.1. Score
and devcontainer `hostRequirements` are the nearest published shapes;
no published standard has these fields, so they are ours.

**I12. The generic tool owns the schema, and an industry owns its
values.** What makes or configures a host or a cluster is generic and
holds no industry's details (owner, 2026-11-24). Each industry keeps a
definition in its own repository, written against a schema the generic
repository publishes in its `api/` (A2). The definition holds no
secret. The wanted state is the definition in git, and a change to it
is a pull request.

*Checked:* the schema validates a definition in the industry's own CI.
The generic repository's check refuses a host name, an address or an
account in its own files.

*Rests on:* A1, A2; JSON Schema 2020-12; Helm's `values.schema.json`;
OpenGitOps v1.0.0.

**I13. What differs is written down, and nothing else differs.** The
two platforms are not the same thing, and the port does not pretend
they are. The standard holds one closed table of differences. Outside
that table a difference in behaviour is a fault in an adapter.

| Subject | Differs how |
| --- | --- |
| Setting a host or a cluster up | a host with Incus; a cluster, with its own add-ons |
| More than one host | an Incus cluster; Kubernetes nodes |
| Storage and backups | pools and exports; storage classes and snapshots |
| Placement, and moving a running machine | the operator's on Incus; the cluster's own on Kubernetes |
| The operator's own tools | `incus`; `kubectl` |
| How a command reaches a machine | the guest agent; SSH |

The last row is a difference the port hides. It is listed because its
failure modes differ.

*Checked:* in review: a change that makes the platforms behave
differently adds a row or is refused.

*Rests on:* the law of leaky abstractions (Spolsky, 2002).

**I14. One conformance kit, and both adapters pass it.** The kit is a
library of laws an adapter runs from its own tests, and a runner
against a live platform. It has a required core, and parts gated on
the capabilities an adapter declares. Its results are in JUnit. Both
adapters pass it in CI, and the end-to-end run at a tag runs on both
(A5). A9's kit for runs is this kit's part for runs: one kit, not two
(owner, 2026-12-23).

*Checked:* the CI jobs exist and are required for a tag.

*Rests on:* A5, A6, A9; csi-sanity; critest; the OCI distribution
conformance suite.

**I15. The port promises no more than both platforms keep.** Through
the port, the settings, the log or any document, a platform never
offers: a checkpoint or a snapshot of a run, a resume, a restore, a
migration of a run, reuse of a run's state, or a retry of its own. A
platform may use such features inside an adapter where nothing of an
earlier run can reach a later one.

*Checked:* the port has no such step, and the kit holds that a second
run of a name starts from its image.

*Rests on:* A9's `wipe`.

## 5. The two profiles

A profile says how one platform meets the rules. The rows marked
(owner) were ruled on 2026-12-23 or 2026-12-27; the others are this
page's.

| Rule | Incus | Kubernetes |
| --- | --- | --- |
| I2, a machine | an Incus virtual machine | a KubeVirt `VirtualMachine` |
| A9, a run | an Incus virtual machine (owner) | a plain pod with a Kata runtime class, made and owned by the adapter (owner); no `Job` object, since the port never restarts a run unasked |
| I5, the floor | Incus 7.0, the long-term release, or later (owner); `/dev/kvm` | a minor its project still supports; `/dev/kvm` on labelled nodes; KubeVirt and Kata installed |
| I7, the boundary | a restricted project with `limits.*` | a namespace with a quota |
| I7, the identity | the REST API under a TLS client certificate restricted to its projects (owner), never the administrator socket | a service account with roles in its namespaces |
| I8, deny by default | on one host, a bridge with all of: an access list that drops by default, its DNS resolver off, port isolation on each instance, and no IPv6 (owner). On more than one host, OVN (owner), not tried yet | `NetworkPolicy`, egress to the gateway's pods only |
| I9, labels | `user.tehas.*` settings, listed by filter | labels, listed by selector |
| I2, `run` and `put` | the guest agent | SSH |
| Read back for `confirm` | the instance's expanded settings and state | the object as applied, and the pod's own runtime class |
| Setup | a preseed, then OpenTofu | k3s or a managed cluster, then a Helm chart |

Direct kernel boot on Incus needs a release later than the floor, so
it is a capability of I4 and never assumed.

A bridge's four settings are needed together. An access list alone
does not see traffic between two instances of one bridge, and leaves
the bridge's own resolver open. Not tried yet: a guest that fakes its
address.

## 6. What it asks of A9 and A10

Two sentences of the confinement rules change with the minor that adds
these rules (owner, 2026-12-27). This page does not change them.

1. **A9: the caller chooses a run's name.** `start(class, image, argv,
   env, mounts, limits)` "returns a run id" becomes
   `start(run_id, class, image, argv, env, mounts, limits)`, where the
   caller chose `run_id`. A name the caller chose is what makes a lost
   answer safe to ask again (I3): with an id from the platform, a
   second `start` makes a second run.
2. **A10: a virtual machine with a kernel of its own.** The `cycle`
   class asks for "an own-kernel microVM". Incus has no microVM; its
   own virtual machine gives a run its own kernel and starts slower.
   The words become "a virtual machine with a kernel of its own, a
   microVM or not", and the sentence on the one runtime family follows
   ("microVMs for the one-shots").

The second only widens what is allowed, so nobody who meets A10 today
stops meeting it. The first changes a signature that A9 states. An
adapter whose `start` makes up the id must take one, so the minor's
review has to say whether that is a sharpened rule or a breaking one,
which VERSIONS.md keeps for a major. If it is breaking, A9 can allow
both in std5, with the caller's name asked for by I3 only.

The steps for a machine are a second interface beside A9's (I2): the
two share `fingerprint` and `owned_by`, and one adapter answers both.
That is how it was built, and A9's port keeps its six words.

## 7. Open

1. The capability names of I4 and the label names of I9.
2. Whether I5 names releases (Incus 7.0, a Kubernetes minor) in the
   rule or only in the profile.
3. A10 gives a worker host with no hardware virtualisation a
   gVisor-class runtime. I5 does not touch it: it binds the two
   platforms, not a worker host.
4. Whether the profiles are normative, and whether each is a file of
   its own.
