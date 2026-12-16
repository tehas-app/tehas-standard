factory v2.2.0-alpha.1: the first alpha of the 2.2 line. The GitHub code moves out of the factory into the GitHub plugin, and the parts that now go through the plugin refuse until the plugin serves them. For test hosts only: interfaces may still change between alphas. Upgrade by naming the tag (sudo factory upgrade --version v2.2.0-alpha.1), since latest never points at a pre-release.

### Changes since v2.1.0

- The read of an issue for its images leaves the direct path and goes through the site handle (tehas-app/tehas-factory#5262)
- The adapter host keeps its credentials and fences in a drop in file of its own, apart from the image's (tehas-app/tehas-factory#5268)
- The upgraded adapter host names its upstream again, and the host pages describe the drop in file (tehas-app/tehas-factory#5279)
- The caller half of the adapter interface stands on its own (tehas-app/tehas-factory#5295)
- The operator readers and the project pin move into an operator module (tehas-app/tehas-factory#5258)
- The console writes its notices through the writes port (tehas-app/tehas-factory#5261)
- Pi's tree takes semver 7.8.6, the release that fixes the range parsing advisory (tehas-app/tehas-factory#5260)
- The gate runs its cheap checks first, stops early on a change, and runs the Rust tests side by side (tehas-app/tehas-factory#5186)
- The gate's test jobs end with the gate, and a finished job is no longer walked (tehas-app/tehas-factory#5287)
- An alpha or a beta may be tagged on the 2.2 branch, and the tag tool tags the head of a named branch (tehas-app/tehas-factory#5257)
- The release's tag tool asks the code host with plain gh calls (tehas-app/tehas-factory#5267)
- The stream trait that the gate's ask checks no longer read through is dropped (tehas-app/tehas-factory#5274)
- The repository takes tehas-jig's jigs as its own and adopts the fuzz targets (tehas-app/tehas-factory#5027)
- The record of the test moves lands as a spec (tehas-app/tehas-factory#5256)
- A red list names the test targets that may fail during the alpha stage (tehas-app/tehas-factory#5269)
- The bootstrap plugins test braces the root of the process records it removes (tehas-app/tehas-factory#5303)

### Known in this alpha

- Where no site handle answers, the read of an issue for its images refuses, so tehas work, tehas plan and tehas dev start nothing on such a host (tehas-app/tehas-factory#5262). 43 tests of the console and cycle packages stand red until they read the issue through a fake site handle (tehas-app/tehas-factory#5298).

**Full changelog**: https://github.com/tehas-app/tehas-factory/compare/v2.1.0...v2.2.0-alpha.1
