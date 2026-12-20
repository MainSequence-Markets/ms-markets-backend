# AGENTS.md

- This repository is the Markets API and the only project that migrates the Markets
  tables. ms-markets, the library, is installed from PyPI at the version
  `requirements.txt` pins; its source, ADRs and skills are in
  `MainSequence-Markets/MainSequenceMarkets`.
- Change the library there, release it, then bump the lock here
  (`docs/deployment.md`, "Adopting an ms-markets release").
- Work on `development`. `main` changes only through a merge-commit pull request from
  `development`. Never push to `main`.
- Relock with uv 0.13.4 and export `requirements.txt` after every relock; the image
  installs only that file.
- Route work under `apps/v1` follows `.agents/skills/markets_api/public_api/SKILL.md`.
- Run the tests for what you changed. CI runs them all on every pull request and push.
