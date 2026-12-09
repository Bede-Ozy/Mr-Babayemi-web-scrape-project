# Dealer Intelligence and Competitive Benchmarking Platform

This repository is the foundation for a public-source dealer/distributor
benchmarking project covering Bosch Professional, Hilti, Makita and Milwaukee
Tool in the 20 countries listed in `config/target_countries.json`.

## Current milestone

Phase 1 reconnaissance has been started. The initial official-source review and
country availability matrix are in `reports/`. The matrix records uncertainty
explicitly; an unverified directory is not evidence that a company has no
dealers. Full extraction and application development have not started.

## Project documentation

- `AGENTS.md` — permanent instructions for coding agents.
- `PROJECT_BRIEF.md` — requirements and project scope.
- `PROJECT_STATUS.md` — progress and outstanding work.
- `HANDOFF.md` — continuation notes for another agent.
- `reports/` — reconnaissance findings and recommended methods.

## Repository setup

The project uses Git. No application dependencies are needed for the current
documentation-only reconnaissance milestone. Do not start bulk data collection
or application development until Phase 1 is complete and its findings have been
reviewed.

## Important limitation

This is a login-free platform by requirement. Anyone who obtains its deployed
URL will be able to access it; an unlisted URL is not security or access
control.
