# Implementation Plan — Pitch Replay V1

This plan translates `Pitch_Replay_Development_Roadmap.md` into incremental, verifiable phases starting after Phase 01 review.

## Phase Sequence

| Phase | Goal | Key Deliverables |
| --- | --- | --- |
| **Phase 01 (Current)** | Lock clip-first product specification | `docs/product/*`, `docs/architecture/*`, `docs/development/*` |
| **Phase 02** | Dependable short-sequence ingestion | Video metadata/FPS/codec preflight, consistent `start_s`/`end_s` validation & clamping, configurable product duration policy (60–120s default), deterministic boundary/cut/offset tests |
| **Phase 03** | Tracking quality & human review | Sequence quality report (JSON, separating direct vs. interpolated ball detections and unknown calibration), versioned `review.json` artifact + in-memory overlay applier, review tests |
| **Phase 04** | Tactical analysis modules | Independent, tested `stats.py` extensions: zone occupation (masked by `visible_polygon`), sequence progression, team shape timeline, explicit heuristic labelling, manual bookmark schema |
| **Phase 05** | Tactical replay studio UI | Thin FastAPI local API + React/TypeScript studio (project/sequence landing, trim/range, calibration handoff, timeline replay, layer toggles, review/bookmarks, side-by-side view) |
| **Phase 06** | Local persistence & background jobs | SQLite schema (projects, sequences, jobs, bookmarks, exports), local worker process with atomic staging and retry/cancel states |
| **Phase 07** | Exports & analysis reports | MP4, side-by-side MP4, PNG snapshot, and HTML/JSON report exports with quality/uncertainty warnings |
| **Phase 08** | Performance & release hardening | Profile 60s and 120s clips (addressing `Renderer.frame_image` surface allocation and `position_series` grid overhead), structured logs, disk/memory checks, packaging |

## Non-Negotiable Engineering Rules

1. Preserve `FORMAT_VERSION = 1` (`Clip`) and existing CLI functionality.
2. Keep raw detector/tracker rows in `frames.parquet` immutable.
3. Never convert unknown values to `0` or treat `observed=False` / `view=None` (with `source_video`) as measured/full-pitch.
4. No PostgreSQL, Redis, Celery, or cloud storage in V1.
5. No GPL/AGPL Python imports.
