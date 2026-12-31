- std6 adds three rules on who owns what a program holds while it runs,
  checked in review: R17, one authority for each changing fact; R18, an
  operation states what must hold before it, which kind of success it
  returns, what a failure leaves and what cancelling does; R19, fail fast
  on a broken invariant, with each fallback kept for a known defect listed.
  R5's width counts what crosses an interface, not only its public items.
  The review questions of R5, R7 and R10 ask about production lines apart
  from tests and generated files, test expectations rewritten to fit,
  moves left half done, and suspicious behaviour reported rather than
  changed. `std6/coding.md` §10 and §11; `std6/repository.md` §2.1, §5;
  `std6/patterns.md`, from the modularization skill of Chia Network's
  chia-gaming repository.
