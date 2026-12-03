---
name: research-harness
description: Run reproducible research trials for AI software-engineering agents and turn observed behavior into concise Chinese HTML reports and reusable project knowledge.
---

# Research Harness

Use this skill when evaluating an AI coding agent, multi-agent workflow, verification product, or Harness methodology.

For the shared Research contract and the full documentation-to-installation-to-evidence workflow, read `../component-research/SKILL.md` and `../component-research/references/evaluation-contract.md`.

This skill adds the software-engineering profile below.

## Software-engineering trial profile

Use a disposable repository task that has:

- a failing baseline test
- a plain-language requirement
- one hidden or separately executed regression check
- a bounded iteration budget
- a hidden or separately executed regression check
- a diff or Pull Request that another reviewer can inspect

## Report shape

Use `references/report-template.html` as the starting point. Keep the report concise. Preserve the existing research structure of summary, test items, plan and results, problems and recovery, scoring, conclusion, and evidence index. Prefer a status card, a simple flow diagram, and a small evidence table over long prose. Include implementation-agent and independent-reviewer results separately.

## Visual evidence contract

The report must rank evidence by directness. Use a real operation video when the environment permits it, then original screenshots from the real run, then concept diagrams, then text. The diagram can explain a system or workflow but cannot stand in for an observed action. Every screenshot or video must have provenance pointing to a run identifier, timestamp, source surface, capture method, and raw event or log file. Screenshots of the task application, OpenHands UI, and terminal are different evidence classes and must be labeled accordingly.

Never fabricate screenshots from a report template, SVG mockup, or manually reconstructed event panel. Label such material `重建证据` and keep it out of claims about what the user saw. If video capture is unavailable, record the reason, attach real screenshots where possible, and link exact terminal/API evidence for the remaining checkpoints.

## Knowledge capture

After each trial, update:

- `docs/research/trials-overview.md`
- the tool-specific HTML report
- `docs/research/decision-log.md` when the product judgment changes
- `docs/ops/` for local commands, image digests, cleanup, and rollback

Do not convert an installation result into a quality claim. Do not treat an Agent's self-report as independent verification.
