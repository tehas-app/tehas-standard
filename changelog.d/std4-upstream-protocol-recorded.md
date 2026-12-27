- std5 takes the upstream protocol and the credential port from `std4/`,
  in the same words (tehas-app/tehas-standard#148 added them to `std4/`
  alone): the upstream protocol as a private seam of the catalogue at
  version 2, its transport HTTP (contracts.md, the catalogue and its
  rules), and an adapter plugin's credential port, with no host function
  that returns a signature and no key material in the plugin (plugins.md
  §2a, §6). `std4/` is unchanged; its entry is std4.5.
