factory v2.2.0-alpha.2: the second alpha of the 2.2 line. The GitHub code moves out of the factory into the GitHub plugin, and the parts that now go through the plugin refuse until the plugin serves them. For test hosts only: interfaces may still change between alphas. Upgrade by naming the tag (sudo factory upgrade --version v2.2.0-alpha.2), since latest never points at a pre-release.

### Changes since v2.2.0-alpha.1

- The attach read served by the plugin takes its links and names from the site (tehas-app/tehas-factory#5310)
- The named pull address comes from the site handle (tehas-app/tehas-factory#5277)
- The ports carry the reach, the vetted entry and the manifest gain new fields, and one adapter is the default (tehas-app/tehas-factory#5296)
- The release carries and installs the route table and the documents beside the component (tehas-app/tehas-factory#5272)
- The plugin gate runs on the plugin's answers alone (tehas-app/tehas-factory#5301)
- The tag tool names the project from its remote line before it asks the code host (tehas-app/tehas-factory#5302)
- The release gains a live run script and a ledger of the port methods it has served (tehas-app/tehas-factory#5306)
- The gate's notes say what did not run and why, and its docs follow its order (tehas-app/tehas-factory#5312)
- The gate records an allowlist of what may still name GitHub and a count baseline that later merges may only lower (tehas-app/tehas-factory#5276)
- A ledger of the test moves lands with the check that reads it (tehas-app/tehas-factory#5294)
- The mcp serve and events tests run on the fake provider (tehas-app/tehas-factory#5300)

### Known in this alpha

- Where no site handle answers, the read of an issue for its images refuses, so tehas work, tehas plan and tehas dev start nothing on such a host (tehas-app/tehas-factory#5262). 43 tests of the console and cycle packages stand red until they read the issue through a fake site handle, expected in alpha.3 (tehas-app/tehas-factory#5298).

**Full changelog**: https://github.com/tehas-app/tehas-factory/compare/v2.2.0-alpha.1...v2.2.0-alpha.2
