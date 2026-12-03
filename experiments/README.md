# Experiments

Each experiment must be disposable, reproducible, and reportable.

Experiment IDs describe repeatable setups and remain stable as component and workflow decisions change. Use the [technology radar](../docs/radar/index.html) to browse decisions by capability.

## Planned first experiment

`e001-local-agent-quality-loop`

Compare an implementation agent and an independent review layer on the same small repository and task set.

## Current full-stack experiment

`e002-mountaineering-catalog`

An end-to-end POC for route and climb CRUD, pagination, filtering, frontend forms, and backend API integration. Its source and task definition live with the experiment. Its preserved evidence lives under `artifacts/openhands-e002-mountaineering-20261123/`.

## Playwright browser verification

[`e003-playwright-crud`](./e003-playwright-crud/README.md) covers menu CRUD and a simulated 503 in Chromium. See the [research report](../docs/research/components/playwright/report.html) and [evidence index](./e003-playwright-crud/artifacts/evidence-index.json) for test intent, run results, recordings, screenshots, and traces.

## Required artifacts

- task definition
- baseline test output
- tool versions
- agent configuration without secrets
- patch or pull request diff
- test and review output
- scorecard
- cleanup log
