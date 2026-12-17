# Pitch Replay — Development Roadmap

## Product direction

**Pitch Replay is a football tactical sequence analysis studio.** It takes a short football passage—normally 60–120 seconds—and turns it into a reviewable tracking dataset, an interactive top-down replay, focused tactical measurements, and shareable exports.

The initial use cases are:
- Attacking build-up: how a team progresses from the back and creates options.
- Goal sequence: how the attack develops before the final action.
- Transition: what happens immediately after possession changes.
- Defensive shape: how a team organises itself while defending.

The first release is not intended to analyse a full 90-minute match, identify every player by name, automatically understand every football event, make offside decisions, or provide coaching recommendations as facts.

## Important repository facts to preserve

The existing repository already has a Python CLI and processing pipeline. Its documented flow is:

`Import / Extract → Clip → Statistics → Renderer → Viewer / MP4 Export`

Important existing capabilities include:
- Metrica and SkillCorner tracking-data import.
- Synthetic/offline demo data.
- A versioned tracking bundle containing `match.json` and `frames.parquet`.
- Optional source-video extraction with assisted pitch calibration, RF-DETR detection, ByteTrack tracking, team-colour handling and ball paths.
- Selected time-window import and extraction options (`--start` / `--end`).
- A shared renderer used by the interactive viewer and video exporter.
- Existing tests, documentation and extension examples.

The tracking contract already records frame rate, frame count, pitch dimensions, roles, coordinates, observation flags, confidence, usable segments and source-video offset metadata. Coordinates are in pitch metres. Unobserved/carry-forward player positions must not be treated as measured observations. Extracted camera visibility is represented separately; unknown camera coverage must not be treated as full-pitch visibility.

**Do not replace this pipeline or invent a new tracking format before auditing the actual source code.** First verify the local checkout and its current tests. Preserve existing contracts wherever possible.

## Product boundaries for V1

### Included
- Short clips, with 60–120 seconds as the normal product workflow.
- A configurable clip-length policy in the user-facing workflow. Do not hard-code a restrictive limit into the lower-level processing library unless the existing code and product requirements prove that necessary.
- Video input and existing tracking-data input.
- Manual choice of analysis category.
- Assisted pitch calibration and user review of tracking quality.
- Player movement trails, team shape, zone occupation, heatmaps and clearly labelled possession estimates.
- A timeline-based tactical replay.
- Manual event bookmarks and annotations.
- Tactical video and image exports.

### Explicitly not promised in V1
- Reliable named-player identity or jersey-number recognition.
- Reliable automatic pass/shot/tackle/foul/event classification.
- Automatic offside decisions.
- Guaranteed full-pitch visibility in broadcast footage.
- Guaranteed accurate possession from nearest-player heuristics.
- Live match analysis, cloud collaboration or professional-club integrations.

### Accuracy rule
Every statistic and overlay must distinguish measured, estimated, unavailable and unknown values. Never convert unknown values to zero. Do not describe a heuristic as a confirmed football event.

## Recommended architecture evolution

Keep the existing Python package as the domain and processing engine.

For an eventual product interface, add a thin application layer around it:

- **Frontend:** React + TypeScript for project management, upload, timeline and tactical replay UI.
- **API:** FastAPI for upload coordination, project/sequence metadata, analysis requests and export status.
- **Processing:** Existing `pitch_replay` Python modules, invoked through clear service functions or a separate worker process.
- **Metadata store, local-first V1:** SQLite for projects, sequences, jobs, annotations and export records.
- **Large files:** Local filesystem in V1; preserve Parquet for tracking observations and store source videos/exports as files.
- **Later hosted version:** PostgreSQL for metadata and S3-compatible object storage for videos, tracking bundles and exports. Do not move every player coordinate into relational tables.

Do not introduce Redis, Celery, microservices, login/authentication, PostgreSQL or cloud storage in the first implementation phases. Add them only when there is a concrete deployment or concurrency requirement.

## Phase 0 — Local repository audit and baseline

**Goal:** Understand the cloned repository before changing code.

Tasks:
1. Check `git status`, current branch, recent commits and ignored build/output paths.
2. Read `README.md`, `ROADMAP.md`, `pyproject.toml`, `docs/`, and the complete `src/pitch_replay/` tree.
3. Map the real modules for import, Clip/tracking contract, calibration, extraction, detection, tracking, statistics, renderer, viewer and export.
4. Identify optional dependencies and commands; do not assume the README is a complete implementation map.
5. Install the documented development and extraction extras.
6. Run the existing test suite and offline demo.
7. Record failures as pre-existing baseline failures; do not fix unrelated issues in this phase.
8. Inspect test coverage and identify one short, legally usable sample clip for later end-to-end validation.

Suggested commands (run from the repository root; adapt only if local docs require it):

```bash
uv venv --python 3.12
uv pip install -e "[dev,extract]"
uv run --no-editable --extra extract pytest -q
uv run --no-editable pitch-replay demo --offline --no-view -o build/demo
uv run --no-editable pitch-replay stats build/demo
```

For a headless test run on PowerShell:

```powershell
$env:SDL_VIDEODRIVER = "dummy"
uv run --no-editable --extra extract pytest -q
Remove-Item Env:SDL_VIDEODRIVER
```

### Phase 0 deliverables
- `docs/PROJECT_CONTEXT.md`
- `docs/CURRENT_ARCHITECTURE.md`
- `docs/BASELINE_AUDIT.md`
- `docs/KNOWN_LIMITATIONS.md`

### Exit gate
- Existing tests and offline demo have been attempted and their exact outcomes recorded.
- Actual source modules and data flow are mapped.
- No unexplained changes to production code.

## Phase 1 — Lock the clip-first product specification

**Goal:** Translate the product vision into precise behaviour and acceptance criteria.

Tasks:
1. Define a “sequence” separately from a source video and separately from a tracking Clip bundle.
2. Define clip start/end semantics, frame numbering, frame rate handling and source-video offset handling.
3. Define the normal 60–120 second user workflow and the configurable duration policy.
4. Define supported inputs: an existing tracking bundle, supported open tracking data, or user-owned video.
5. Define analysis categories as user-selected labels in V1: build-up, goal sequence, transition and defensive shape.
6. Define which metrics are measured, estimated, or unavailable.
7. Define error states for unsupported codec, too-long input, invalid time range, calibration failure, camera cut, missing detection and incomplete tracking.
8. Define acceptance criteria for the first end-to-end scenario.

### Phase 1 deliverables
- `docs/PRODUCT_SCOPE.md`
- `docs/SEQUENCE_WORKFLOW.md`
- `docs/ACCEPTANCE_CRITERIA.md`
- A short architecture decision record explaining what remains unchanged.

### Exit gate
A developer can describe the full V1 workflow without guessing at clip semantics, storage, or the meaning of any metric.

## Phase 2 — Make short-sequence ingestion dependable

**Goal:** Make selecting, validating and processing a short sequence predictable.

Tasks:
1. Verify how current `--start` / `--end` options work for import, extraction and rendering. Reuse them where possible.
2. Verify that the extraction window retains required calibration anchors around the selected window and does not carry player identity across camera cuts.
3. Validate video metadata before processing: duration, FPS, dimensions, codec/container readability and frame count where available.
4. Validate requested start/end values and clamp/reject them consistently with a clear user message.
5. Maintain a precise mapping between sequence-relative time/frame and source-video time/frame.
6. Ensure extracted frames use sequence-local indices while preserving source offset metadata.
7. Define a configurable V1 maximum duration at the product entry point; keep the lower-level library reusable.
8. Add deterministic tests for start/end boundaries, zero/short clips, FPS mismatch, cut boundaries, missing frames and source offset.

### Phase 2 deliverables
- Reliable sequence selection and validation.
- `docs/SEQUENCE_TIMING_AND_OFFSETS.md`
- Automated tests for selected-window behaviour.

### Exit gate
A user can select a 60–120 second segment and receive a valid tracking bundle whose timestamps align with the original video. No frames or IDs are silently misaligned across cuts.

## Phase 3 — Tracking quality and human review

**Goal:** Make the application show what it knows and what it does not know.

Tasks:
1. Produce a quality summary for each sequence: usable duration, detected/observed sample coverage, track counts, missing intervals, camera-away segments, mapping gaps and calibration uncertainty where available.
2. Show team assignment and track IDs for user review.
3. Provide a correction layer for team/role/track metadata without silently modifying original detector observations.
4. Mark uncertain or missing observations distinctly in the viewer.
5. Prevent statistics from using unobserved carry-forward positions or unusable frames.
6. Treat missing camera-view polygons as unknown coverage, not as full-pitch visibility.
7. Add tests for occlusion, camera cuts, low-confidence detections, ID switches, missing ball observations and unknown mapping.
8. Save user corrections as a separate versioned review artifact unless a tracking-format change is proven necessary.

### Phase 3 deliverables
- Sequence quality report (JSON initially, UI later).
- Track/team review data model.
- Tracking-quality tests and documentation.

### Exit gate
The user can see whether a sequence is suitable for analysis and can identify obvious tracking mistakes before trusting the statistics.

## Phase 4 — Tactical analysis modules

**Goal:** Turn tracking observations into useful, carefully qualified tactical views.

Implement each module independently, with tests and a documented definition:

1. **Team shape timeline:** width, length, centroid and hull area using visible, observed players only.
2. **Average positions and heatmaps:** exclude unobserved rows and mask areas outside known camera visibility.
3. **Zone occupation:** define pitch zones and calculate occupancy only where the camera provides sufficient visibility.
4. **Player movement:** observed distance/speed and movement paths; clearly identify gaps and unmeasured intervals.
5. **Possession estimate:** keep it explicitly heuristic and show unknown periods. Do not label every ownership change as a pass.
6. **Sequence progression:** visualise the ball/team progression through pitch zones, only when ball observations are adequate.
7. **Manual key moments:** user bookmarks a timestamp and labels it (e.g. ball recovery, line break, shot, goal). V1 stores user-provided labels, not AI-detected events.

### Phase 4 deliverables
- Independent analysis modules with exact-value tests.
- Definitions and limitations for each displayed metric.
- A sample analysis report for the same validation clip.

### Exit gate
The same input bundle produces reproducible results, and every metric has documented requirements and limitations.

## Phase 5 — Tactical replay studio

**Goal:** Make the core analysis usable without relying on CLI commands.

Build the UI in small steps:
1. Project/sequence landing screen and local sample sequence.
2. Video upload and trim/select range screen.
3. Processing state and error display.
4. Video preview and calibration/review handoff.
5. Top-down pitch replay with play/pause, frame/time scrubbing and playback speed.
6. Layer toggles: players, ball, trails, team shape, heatmap and zones.
7. Player/track selection and team filtering.
8. Bookmark and annotation timeline.
9. Side-by-side source video and tactical pitch view.
10. Responsive layout and keyboard accessibility.

The UI should make the selected moment and current time obvious. Do not add decorative charts that are not tied to a defined metric.

### Suggested implementation approach
Use React + TypeScript for the UI and FastAPI as a thin local API if the product needs a browser interface. Keep analysis and extraction in Python. Do not port the processing engine into JavaScript. Keep the existing renderer/exporter available until the new UI is verified against it.

### Phase 5 exit gate
A user can complete the core workflow from a UI using a sample clip without needing terminal commands, and the replay aligns with the source video.

## Phase 6 — Projects, persistence and processing jobs

**Goal:** Make work resumable and prevent long processing tasks from freezing the interface.

V1 local-first approach:
- SQLite for project, sequence, job, annotation, correction and export metadata.
- Filesystem for source videos, calibration files, tracking bundles and exports.
- Parquet remains the storage format for frame-level observations.
- A separate worker process handles extraction, heavy analysis and export.
- Job states: queued, validating, calibrating, extracting, analysing, exporting, completed, failed and cancelled (only expose states that are truly implemented).
- Store failure reasons and support safe retry of failed jobs.
- Use temporary output paths and publish final artifacts only when complete.

Do not add authentication or multi-user permissions until there is a real multi-user deployment requirement. Do not add Redis/Celery until the local worker/job design demonstrates a need.

### Phase 6 exit gate
A user can close/reopen the application, see saved sequences and job outcomes, and recover from a failed processing attempt without corrupting the source or final output.

## Phase 7 — Export and analysis reports

**Goal:** Make tactical work easy to communicate.

Tasks:
1. Export selected sequence replay as MP4.
2. Export source-video + tactical-pitch side-by-side replay.
3. Export selected frames as PNG.
4. Export a compact HTML/PDF or JSON report with sequence metadata, metric definitions, quality warnings and selected snapshots.
5. Add user-configurable overlays and export resolution.
6. Ensure export failures never leave a partial file that appears complete or overwrite a previous valid export.
7. Verify timestamp alignment, frame rate and audio policy for exports.

### Phase 7 exit gate
The exported replay and report match the on-screen sequence and include the required quality/uncertainty warnings.

## Phase 8 — Performance, packaging and release hardening

**Goal:** Make the first release predictable on ordinary developer machines.

Tasks:
- Profile one representative 60-second clip and one 120-second clip; measure ingestion, calibration, detection, tracking, statistics, render and export separately.
- Record baseline hardware, resolution, FPS, model size, device (CPU/CUDA/MPS) and cold/warm cache state.
- Optimise only measured bottlenecks.
- Cache derived results using content/version-aware keys.
- Avoid loading or recomputing data outside the selected sequence/time window where possible.
- Add memory and disk-space checks, useful progress reporting and cancellation boundaries.
- Add structured logs with stage, elapsed time and failure context.
- Verify dependency licences, model-weight licences and user footage rights.
- Package setup instructions and sample/synthetic data.

### Phase 8 exit gate
The application has repeatable performance measurements, recoverable failure behaviour, clean installation instructions and a release checklist.

## Phase 9 — Hosted multi-user product (later, not V1)

Only after the local product is stable:
- PostgreSQL for users, teams, projects, sequences, jobs and permissions.
- S3-compatible storage for original videos, tracking bundles and exports.
- Redis/Celery or another durable queue if job volume/concurrency requires it.
- Authentication, access control, quotas and cleanup/retention policies.
- Deployment, monitoring, backups and operational alerts.

Keep frame-level tracking rows in Parquet/object storage unless measured query needs prove a different store is warranted.

## Definition of done for every engineering task

A task is complete only when:
1. The agent inspected the relevant code before editing.
2. The change is limited to the requested scope.
3. No unrelated refactor or dependency was introduced.
4. Tests were added or updated for the changed behaviour.
5. Relevant tests and a manual smoke test were run.
6. The actual command output and failures are reported honestly.
7. `git diff` was reviewed for accidental changes.
8. Documentation was updated where behaviour or contracts changed.
9. The work is committed in a small, descriptive commit after review.

## Working with Gemini Hydrogen LOW/MEDIUM in Antigravity

Use LOW for narrowly scoped inspection, file mapping, summarising test output, formatting documentation and extracting structured information.

Use MEDIUM for ordinary implementation, test writing, debugging a bounded failure and changes that touch a small number of related modules.

Because MEDIUM is the recommended Hydrogen level for general coding/tool use and LOW is recommended for classification/routing/summarisation/structured extraction, do not ask LOW to perform broad architectural reasoning. If HIGH is unavailable, split architecture/refactoring into explicit design decisions and small implementation tasks.

Recommended task size:
- One behaviour or bug per prompt.
- Prefer one module plus its tests; avoid asking for a broad multi-folder refactor.
- Ask for an inspection plan before edits.
- Ask the agent to stop and explain if the current architecture conflicts with the requested change.
- Do not accept guessed test results, hidden fallbacks, fabricated data, or unsupported claims.

## Reusable Antigravity task prompt

```text
You are working in the existing Pitch Replay repository. This is an incremental engineering task, not a rewrite.

PRODUCT DIRECTION
Pitch Replay is a football tactical sequence analysis studio focused initially on 60–120 second clips. It should help users review build-up, goal sequences, transitions and defensive shape using tracking data and an interactive tactical replay.

NON-NEGOTIABLE CONSTRAINTS
- Preserve the existing Python processing pipeline and tracking contract unless a specific incompatibility is demonstrated.
- Inspect the current implementation before proposing or editing files.
- Do not invent modules, APIs, schemas, commands, tests or current capabilities.
- Do not change unrelated files or perform broad refactors.
- Do not add dependencies without explaining why and identifying the licence/maintenance impact.
- Never treat unobserved/carry-forward positions as measured data.
- Never treat unknown camera visibility as full-pitch visibility.
- Never convert unknown values to zero.
- Label heuristic possession/event results honestly; do not claim automatic event recognition unless it is implemented and validated.

TASK
[Describe exactly one behaviour or small feature.]

PROCESS
1. Inspect the relevant source files and tests. Do not edit yet.
2. Summarise the current behaviour and identify the smallest safe implementation.
3. List the files you expect to change and why.
4. Identify edge cases and the tests needed.
5. Implement only this task.
6. Run the relevant tests and a suitable smoke test.
7. Review your diff for unrelated or risky changes.
8. Update documentation if a contract or user-visible behaviour changed.

ACCEPTANCE CRITERIA
[Write observable conditions that must be true.]

FINAL RESPONSE
- What changed.
- Files changed.
- Tests/commands actually run and their actual results.
- Known limitations or tests not run.
- Any decision that needs human approval.

If you discover that the task needs a larger architecture change, stop before implementing it and explain the evidence and options.
```

## First Antigravity task — Phase 0 only

Set Gemini Hydrogen to **MEDIUM** for this repository audit. Paste this prompt into Antigravity while the cloned repository is open:

```text
Perform Phase 0 (repository audit and baseline) from the Pitch Replay Development Roadmap.

READ-ONLY RULE: Do not modify, create, delete, rename or format any repository files. Do not install new dependencies unless I explicitly approve. Do not fix issues yet.

Inspect the actual local checkout, not just the README. Read the project configuration, README, roadmap, docs, source tree and tests. Map the real data flow from each input type through Clip/tracking data, statistics, renderer, viewer and export. Map the optional video extraction path including calibration, detection, tracking, coordinate mapping, visibility and output publication.

Then report:
1. Actual repository tree (relevant files only).
2. Module-by-module architecture with exact file paths and responsibilities.
3. Existing CLI commands and their real options, especially selected start/end time handling for import, extraction and rendering.
4. The exact tracking bundle schema and source-video time-offset behaviour.
5. Existing tests grouped by subsystem, plus coverage gaps you can identify from inspection.
6. Exact setup, test and offline-demo commands for this checkout.
7. Run the existing tests and offline demo if the environment permits. Include exact commands, pass/fail counts and errors. Do not claim a command passed unless you ran it.
8. Risks or unknowns that must be resolved before implementation.
9. A proposed sequence of small engineering tasks for Phase 1 and Phase 2.

Do not start Phase 1 or implement features. End with a concise baseline status: READY, READY WITH BLOCKERS, or BLOCKED, and justify it with evidence.
```

## Decision rule

Do not proceed to the next phase merely because code has been generated. Proceed only when the current phase's exit gate is met, the actual tests pass (or known baseline failures are documented), and the diff has been reviewed.
