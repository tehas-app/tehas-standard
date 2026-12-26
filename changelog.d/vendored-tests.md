- The tests that a repository vendors pass there again. Since std5.5
  `tools/architecture_test.py` also held tests of std5's own check library,
  which a repository does not have; they are now in `tools/library_test.py`,
  which is not vendored. `tools/api_changes_test.py` runs by its path too. A
  test lays the vendored files alone into an empty folder and runs them.
  A repository that vendors the files waits for this stamp.
