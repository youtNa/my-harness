---
name: component-research
description: Research and trial an AI software component from public documentation through installation, core workflow execution, evidence capture, screenshots, and a concise Chinese HTML report.
---

# Component Research

Use this skill when evaluating an agent, coding tool, runtime, Harness, plugin, SDK, or other software component.

Read [evaluation-contract.md](references/evaluation-contract.md) before running a trial. It is the shared minimum contract for all Research work in this repository.

## Required outcome

Create one standalone Chinese HTML report that answers:

1. What the component is for in a real user's workflow.
2. What the component actually did in at least one concrete case.
3. Which documented capabilities were exercised, partially exercised, or not exercised.
4. What a user saw, entered, waited for, received, and had to recover from.
5. Whether the result was independently checked outside the component's own UI or self-report.
6. What the component contributes to the project and what remains unproven.

Do not make the user assemble separate installation, trial, and capability reports. Keep raw Markdown logs and evidence files as audit material, but link to them from the single HTML deliverable.

## Visual-first reporting and provenance

Present each important observation in this order:

1. A short video of the real interaction, when the visual surface and recording permissions make this possible.
2. Original screenshots captured during the real run at the task-input, first useful output, blocker or recovery, and final-result checkpoints.
3. A concept diagram or flow chart for architecture and state transitions.
4. Text, logs, and tables for detail and auditability.

The order is a reporting preference, not permission to manufacture evidence. A screenshot or video is valid only when its provenance records the capture time, source surface, capture command or tool, and relation to the run identifier. A screenshot of a task application is evidence of the task result. It is not evidence of the agent UI or the agent's internal process. A reconstructed SVG, annotated panel, slide, or montage must be labeled `重建证据` and cannot be used as a substitute for an original process screenshot.

Every case in the report must have a short case title, the user action, the observed result, and one of these evidence links. Use `原始视频`, `原始截图`, `可执行终端/API证据`, `概念图`, or `重建证据` as the evidence type. Put the result immediately beside or below the visual. Avoid making the reader infer the outcome from long logs.

When video is not captured, state the exact reason and keep the original screenshots or executable terminal/API capture. Do not turn a sequence of screenshots into a video and describe it as an operation recording. If the environment is headless, preserve the raw output and mark the missing visual checkpoint as `未采集`.

## Workflow

### 1. Official-source discovery

- Start with the official product page, installation guide, API or CLI reference, examples, and repository.
- Record the page URL, access date, version, runtime requirements, license, supported platforms, and known prerequisites.
- Summarize the architecture and core capability in a short evidence table.
- Do not use search snippets as the only evidence for a capability claim.

### 2. Trial design

- Choose a user-visible case that exercises the component's main value. Installation alone is never the case.
- If the project context is missing, create a disposable task that resembles a real user request.
- Define a baseline, a success condition, an independent check, and a cleanup action before running the component.
- Keep credentials and unrelated host directories outside the trial workspace.
- Define the observation points before execution. Record setup friction, first useful output, tool calls, changed files, tests, retries, and the first blocker.
- Treat blockers as evaluation evidence. For each blocker, diagnose the cause, try an authorized recovery without waiting for user input, record the recovery path, and score solvability, cost, safety impact, and whether the product explains the failure.

### 3. Installation and deployment

- Prefer Docker or a disposable worktree.
- Pin an image tag, package version, commit, or digest.
- Record the exact install and launch commands.
- Confirm the service, CLI, or API is ready before claiming installation success.

### 4. Core workflow execution

- Run the documented primary workflow end to end through the real UI, CLI, API, or SDK entry point. Prefer Computer Use when a visual surface exists.
- Capture the input task, relevant logs, changed files, command output, and final status.
- Run deterministic tests outside the agent's self-report.
- If the workflow stops, record the first reproducible blocker and do not call the trial successful.
- Repeat a failed setup once after changing only the smallest recoverable configuration. Record both attempts and the reason for the change.
- Continue through recoverable failures autonomously. Stop only when the next step requires missing authorization, an external state change, or would materially weaken security. Record the exact stopping condition.

### 5. Screenshot and video evidence

- Before execution, define the capture checkpoints and their expected source surface. At minimum capture task input, first useful output, first blocker or recovery, and final result when those states exist.
- Prefer recording the real UI or terminal from the start of the interaction through the final result. Store the original video and its checksum under `artifacts/<trial-id>/video/`. If the operating system denies screen recording, record the denial and continue with screenshots or executable capture.
- Capture screenshots of the real UI, terminal, report, or observable output. Use screenshots to show workflow state, task input, progress, result, or blocker, never decorative title cards.
- Preserve the original capture. For each image or video, store a small provenance entry with `run_id`, timestamp, source surface, capture method, and evidence type. Label reconstructed panels as `重建证据` and never present them as photographic screenshots.
- Store screenshots under `artifacts/<trial-id>/screenshots/` and reference them from the HTML report with relative paths. Keep screenshots of the component UI separate from screenshots of the task application.
- If the component has no visual surface, include an exact terminal or API evidence panel instead. A terminal capture must link to the raw log or event file used to produce it.

### 6. HTML report

Use a concise report with:

- status cards for 已验证、未验证、阻塞
- a workflow diagram
- official-source summary
- environment and version table
- primary workflow evidence
- a case narrative with timestamps or ordered observations
- user experience notes covering setup, feedback, waiting, recovery, and output quality
- a capability matrix mapping official claims to exercised evidence
- an end-to-end demo section with screenshots, video, or equivalent executable captures
- an evidence ledger that lets a reader trace every visual item to a real run
- a blocker-resolution table covering cause, attempted recovery, result, effort, safety boundary, and user-facing feedback
- screenshots or terminal evidence
- independent verification result
- core value and limitations
- cleanup and reproduction commands

### 7. Knowledge capture

Update the project research index, decision log, trial report, and local operations record. Extract reusable setup facts and failure fixes into this Skill or its references only when they generalize beyond one component.

## Acceptance criteria

- Official documentation was read before installation.
- A concrete user case ran or has a recorded first blocker after real interaction.
- The report distinguishes installation success from feature success.
- At least one result is independently checked.
- Screenshots or equivalent executable evidence are attached.
- The environment can be cleaned without touching unrelated host state.
- The report contains observed behavior, not a capability inventory copied from documentation.
- The user can read the complete conclusion without opening three separate reports.
- Every blocker has an explicit solvability judgment. “Blocked” alone is not an evaluation.

### Provider configuration freshness

- For model-backed components, verify the provider's current official model names, base URL, authentication format, and retirement notices immediately before the trial.
- Run one minimal direct provider call before blaming the agent runtime. Keep this as a separate configuration check.
- Record the exact model and endpoint used in the report. Do not reuse a model name from an older trial without rechecking the provider's official changelog.
