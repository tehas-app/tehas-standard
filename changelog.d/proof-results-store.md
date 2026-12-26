- A release gate may take a Kani proof's result from a store of earlier
  results, keyed on the proof's compiled program, the Kani version, the
  solver options and the solver (repository conventions, proofs before a
  release candidate or a final tag). The first final of each minor runs
  every proof fresh; a release candidate and a later final re-run a random
  sample of the stored results, and a difference drops that Kani version's
  results. A result from a Kani version withdrawn for a soundness fault is
  never used. The gate keeps a receipt of where each result came from.
  A part names where its store is, who may write to it and where its
  receipts are kept; patterns.md §6 gains "Results reused by content".
