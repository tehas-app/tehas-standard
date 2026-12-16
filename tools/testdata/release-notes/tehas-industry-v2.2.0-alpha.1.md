industry v2.2.0-alpha.1: the first alpha of the 2.2 line. The GitHub work leaves the industry core and moves into the GitHub plugin. For test hosts only: interfaces may still change between alphas. Upgrade by naming the tag (sudo industry upgrade --version v2.2.0-alpha.1), since latest never points at a pre-release.

### Changes since v2.1.0

- Pull requests run a light check that stops at the first failure (tehas-app/tehas-industry#2938)
- A labeled run of the verify workflow never cancels the run in progress (tehas-app/tehas-industry#2950)
- An alpha's release runs the gate without the property tests at their larger numbers and without the upgrade hop (tehas-app/tehas-industry#2947)
- The repository takes tehas-jig's jigs as its own (tehas-app/tehas-industry#2790)
- The session tests wait up to a minute for a reply, not ten seconds (tehas-app/tehas-industry#2951)

### Known in this alpha

- Nothing is known to be broken in this alpha.

**Full changelog**: https://github.com/tehas-app/tehas-industry/compare/v2.1.0...v2.2.0-alpha.1
