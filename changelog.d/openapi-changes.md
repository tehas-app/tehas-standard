- `tools/api_changes.py` reads `api/openapi.yaml` too (contracts C2, C3): each
  route's parameters, body, answers, headers, schemas and what lets a caller
  in. A word that it does not know is compared too and told as a change; what
  is not compared is a short list in its head. An addition that callers must
  send, as a required parameter, is marked in a minor. The script has a small
  YAML reader of its own, so nothing new is installed.
- It ends with 2, and says so on standard output too, when the changes could
  not be judged, as by a document that is no valid YAML. A caller lets no
  status but 0 pass. A released document that can't be read is said, first
  and last, and its routes are not compared (#182).
