industry v2.2.0-alpha.2: the second alpha of the 2.2 line. The GitHub work leaves the industry core and moves into the GitHub plugin. For test hosts only: interfaces may still change between alphas. Upgrade by naming the tag (sudo industry upgrade --version v2.2.0-alpha.2), since latest never points at a pre-release.

### Changes since v2.2.0-alpha.1

- The workshop pages read through the seam, and their presses wait for a lent token (tehas-app/tehas-industry#2971)
- The watch no longer mints the workshop token and refuses to (tehas-app/tehas-industry#2977)
- The factory App facts, labels and token mint are cut (tehas-app/tehas-industry#2963)
- The host App setup wizard is cut (tehas-app/tehas-industry#2958)
- The settings clone of the workshop container is cut (tehas-app/tehas-industry#2944)
- The achievements panel reads closed work through the seam (tehas-app/tehas-industry#2975)
- The milestones keeper reaches the code host through the seam (tehas-app/tehas-industry#2973)
- The fields pass reads and writes through the seam (tehas-app/tehas-industry#2974)
- The workshop queues run through the seam (tehas-app/tehas-industry#2968)
- The sync side reads its mark words through the marks reader (tehas-app/tehas-industry#2959)
- The surface and the oracle read the vendored word tables (tehas-app/tehas-industry#2976)
- The millwright index migration is retired (tehas-app/tehas-industry#2960)
- The seam package holds the runner and caller names (tehas-app/tehas-industry#2964)
- The shared plumbing moves into the net and queue packages (tehas-app/tehas-industry#2940)
- The name gate records the branch counts it measures itself against (tehas-app/tehas-industry#2966)
- The light check selects the change after its cheap steps (tehas-app/tehas-industry#2981)
- The App key fixture comes into the testing package (tehas-app/tehas-industry#2939)

### Known in this alpha

- The pages no longer hold the person's login or press as the person: they fail closed with one plain refusal. A host that can take a lent token brings back the presses, their page bookkeeping, the provider's filing request and the person's own standing read. 78 tests of the obeya routes and the workshop pages stand red until the lent token returns (tehas-app/tehas-industry#2890).
- Four tests of the serve package stand red: one since the person's credential was cut (tehas-app/tehas-industry#2890), one because the workshop's own token is no longer minted, until it returns with the mint change of the adapter plugin (tehas-app/tehas-industry#2896), and two since the achievements panel reads closed work through the seam, until the change that makes the programs work (tehas-app/tehas-industry#2894).

**Full changelog**: https://github.com/tehas-app/tehas-industry/compare/v2.2.0-alpha.1...v2.2.0-alpha.2
