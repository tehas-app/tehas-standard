# Proposal: confinement, the runtime port and the swap gateway

Status: draft proposal of 2026-12-09. The owner opened the std5 line
as a draft the same day: the rule text now stands in
[std5/architecture.md](../std5/architecture.md) as A9 to A11, and the
line carries it with the CHANGELOG. This page keeps the why and the
gates. The rules were ruled by the owner on 2026-12-09 (the four
rulings asked one by one, recorded in tehas-docs
`wiki/decisions/cycle-isolation.md`). The line is a draft: no part
declares it and no stamp is made until the gates of §2 hold.

## 1. Why std5 and not std4.4

The three 2.1 lines declare std4 today. A rule in a line binds every
repository that names it, and these rules ask those repositories for a
port, adapters and a gateway that will not exist before the 2.3 and
2.4 work. In std4.4 they would open as three permanent departures. The
release plan fits the line instead (owner, 2026-12-09): the 2.x lines,
v2.5 included, live on std4; the v3 cleanup release jumps to std5,
and std5 opens with this line. [PLANNED]

## 2. The gates before the line's first stamp

- **Run, 2026-12-09**: the snapshot-pool spike ran on a development
  host (bare metal, KVM): Firecracker v1.18.0 restored a seven-stage
  floorplan-style bench from a full snapshot in p50 4.4 ms load and
  about 5 ms to a guest wake, so a pooled call costs about 10 ms of
  runtime mechanism; 20/20 restored outputs were byte-identical to the
  cold ones; cold boot to work-ready is about 0.4 s (a cold VMM process
  to bench done about 2.3 s), kill 32 to 64 ms, wipe immediate, about
  56 MB RSS a microVM. Density at many VMs on one host stays with the
  2.4 conformance work.
- The runner port of tehas-factory#4210 built as this runtime port,
  with the conformance kit, behind flags in 2.3. [PLANNED]
- The swap gateway behind flags in 2.2, and the bodyshop's attempt
  mint and revoke, which today is `todo!()`, built as part of the
  per-run identity. [PLANNED]
- The `cycle` class on both platforms in 2.4. [PLANNED]

The line stands open on main as a draft with these rules as its
architecture standard's A9 to A11; the gates below are what its first
stamp waits for, with the standard boss's word.

## 3. The rules as ruled

**A9. One runtime port runs every confined one-shot.** A program that
starts a confined run it does not live in, a plugin's app, a cycle, a
worker's task, a factory's container, starts it through one port, never
by composing its own command line. The port has six step words:

- `start(class, image, argv, env, mounts, limits)` returns a run id;
- `confirm(run_id)` reads the started run back from the runtime and
  fails closed when reality differs from the request
  ([std4/contracts.md](../std4/contracts.md) C7);
- `poll(run_id)` reports state without assuming it;
- `kill(run_id)` stops it;
- `wipe(run_id)` removes its root, its network and its record;
- `owned_by(run_id)` answers who may act on it, and no one else.

A runtime answers the port as an adapter, and one conformance kit
checks every adapter against the same words. The factory's runner
commands and the bodyshop's task runtime are adapters of it, not
siblings of it; composing container arguments ad hoc beside the sandbox
code is what this retires.

*Patterns* ([std4/patterns.md](../std4/patterns.md) §1, §8):
information hiding, ports and adapters; sandboxing.

**A10. The classes are policy on the port, not mechanisms beside it.**
Every run belongs to one class, and the class fixes its policy: which
runtime may answer, what network it may reach, what it may mount, what
identity it holds. Four classes; adding one, or changing one's policy,
is a change to this standard.

- `plugin-app`: an image of ours, pinned by digest; read-only root,
  unprivileged uid, no capabilities, only the plugin's own mounts; no
  network, no model socket, no identity in the guest.
- `cycle`: repo code with its agent, `tehas dev`, a person's sandbox,
  test runners; an own-kernel microVM; network only through the swap
  gateway (A11); placeholders in the guest, never a real credential.
- `worker-task`: the bodyshop's tasks, on worker hosts untrusted in
  principle; confined on that host, a microVM where it has KVM and a
  gVisor-class runtime where it has none; network only through the
  swap gateway; placeholders only.
- `machine`: a program that lives, a factory, the industry, a plant,
  the swap gateway; one VM of the platform's own, its services to
  itself, its own identity.

A host that cannot meet a class's policy refuses the `start` with a
reason; it does not downgrade. One runtime family carries the design:
microVMs for the one-shots, the platform's own VM for machines; a
gVisor-class runtime only where a worker host has no KVM.

*Patterns* ([std4/patterns.md](../std4/patterns.md) §4, §8): fail
closed; sandboxing.

**A11. A confined run reaches the network only through the swap
gateway.** A run of a class whose network is "only the swap gateway"
MUST get no route anywhere else: a deny-by-default allow-list,
refusals resolved on the address actually connected and never on a
client-supplied name, and no DNS rebinding around the list. The
gateway holds the real credentials and the guest holds placeholders.

- Substitution is into HTTPS request headers only, per allow-listed
  host. Bodies, URLs and query strings are never rewritten.
- A response containing a value the gateway injected MUST be rewritten
  back to its placeholder before the guest sees it.
- The gateway authenticates the run, not its host: a per-run identity
  minted at `start` through the port (A9) and retired at `kill` or
  `wipe`, carrying its budgets and its spend. A long-lived secret
  never sits in a guest, and a stolen placeholder buys nothing outside
  its run.
- Every decision the gateway makes is a log line naming the run, the
  host, the header and the outcome.

Flows that sign request bodies, or speak protocols the gateway cannot
terminate, stay outside the confined classes until an answer for them
exists; a `start` of such a flow under a confined class is refused.

*Patterns* ([std4/patterns.md](../std4/patterns.md) §3, §8): data at
the edges; sandboxing.

## 4. Where the build lands

- tehas-plugin-floorplan#32's `container.run` is the `plugin-app`
  adapter of the port (the owner's security yes of 2026-12-09, on the
  condition that it is the port's adapter and not a private runner;
  gVisor was the spike's first implementation, and under A10 the
  worker-host fallback is the only place it remains a named runtime).
- tehas-factory#4210's runner commands become the `cycle` and
  `worker-task` adapters.
- The industry's egress gateway is A11; its per-run identity retires
  the factory-wide gateway caller key. It runs as its own machine-class
  VM, not inside the industry's VM: the boundary shares no kernel with
  what it routes.
- The platform API of tehas-industry decides where each class's runtime
  runs, Incus or Kubernetes, not what the classes are.
- GPU hosts (viiwork, the pickup) stay outside all of it.
