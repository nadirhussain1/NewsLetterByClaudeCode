# tools/

Deterministic, testable Python scripts. Each script should do one job well (scrape a site, call an API, write to a Google Sheet, etc.) and be callable on its own — from the CLI or by the agent.

Conventions:
- One script per capability. Prefer composing small scripts over one monolithic one.
- Read secrets from `.env` (never hardcode).
- Fail loudly with clear error messages — the agent relies on stderr/exit codes to know what happened.
- Add a `--help` or top-of-file docstring explaining inputs/outputs.
