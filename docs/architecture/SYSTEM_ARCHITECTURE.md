# System Architecture — Pitch Replay V1

## 1. Architectural Principle

Preserve `pitch_replay` as the **pure Python domain and processing engine**. Wrap it with a thin local application layer for V1 rather than rewriting the pipeline or porting analytics to JavaScript.

```mermaid
flowchart TB
    UI["Frontend: React + TypeScript\n(Projects, Timeline, Pitch Replay, Bookmarks)"]
    API["Local API: FastAPI\n(Validation, Sequence CRUD, Job Dispatch, Frame/Stats Serving)"]
    DB["SQLite (Local Metadata)\nProjects, SourceVideos, Sequences, Jobs, Bookmarks, Exports"]
    WRK["Local Worker Process\n(Extraction, Quality/Stats, FFmpeg Export)"]
    ENG["Existing Python Engine (pitch_replay)\ntracking, importers, extract, stats, renderer, export"]
    FS["Local Filesystem\nSourceVideos, Calibration JSON, Clip Bundles (Parquet), Review JSON, Exports"]

    UI <-->|HTTP / JSON / PNG| API
    API <--> DB
    API --> WRK
    WRK --> ENG
    ENG <--> FS
    API <--> FS
```

## 2. V1 Stack Decisions (Local-First)

- **Frontend**: React + TypeScript (project/sequence management, video trim, timeline replay, layer toggles, review & bookmarking).
- **API**: FastAPI serving project/sequence metadata, quality reports, frame/stats JSON, rendered pitch PNGs/buffers, and job status.
- **Worker**: Separate local Python process executing long-running extraction (`extract/pipeline.py`) and MP4 export (`export.py`) so the API/UI never blocks.
- **Metadata Store**: **SQLite** for projects, `SourceVideo` records, `Sequence` records, jobs, manual bookmarks, and export history.
- **Artifact Store**: **Local filesystem** for source videos, calibration JSONs, `FORMAT_VERSION=1` `Clip` bundles (`match.json`, `frames.parquet`, `view.parquet`, optional `boxes.parquet`), versioned review/correction JSONs, and `.mp4`/`.png`/report exports.
- **Explicitly Deferred (Not in V1)**: PostgreSQL, Redis, Celery, microservices, multi-user authentication, and S3/cloud object storage.

## 3. Existing CLI & Desktop Viewer Compatibility

- `pitch-replay` CLI (`demo`, `import`, `view`, `stats`, `render`, `calibrate`, `extract`) and `pygame-ce` viewer (`viewer.py`) remain intact and supported.
- Existing `stats.py`, `renderer.py`, and `export.py` remain the single source of truth for metrics, pitch rendering, and MP4 encoding.
