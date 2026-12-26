- `tools/api_changes.py` reads `api/openapi.yaml` too (contracts C2, C3): each
  route's parameters, body, answers, headers, schemas and security. A change
  that many routes share is told once. An addition that callers must send, as
  a required parameter, is marked in a minor. The script has a small YAML
  reader of its own, so nothing new is installed; it refuses what it does not
  read, with line and column. A document that is no valid YAML stops the run at
  the head. At the base it is said, first and last, and the routes are not
  compared (#182).
