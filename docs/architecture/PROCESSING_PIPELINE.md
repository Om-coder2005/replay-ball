# Processing Pipeline — Pitch Replay V1

## 1. End-to-End Flow

```mermaid
flowchart LR
    S["Sequence Request\n(Video+Window | Open Data | Existing Clip)"] --> V["1. Boundary Validation\n(Duration policy, codec/FPS, bounds)"]
    V --> P["2. Clip Production\n(extract / import_open_data / load_clip)"]
    P --> Q["3. Quality & Uncertainty Report\n(Usable frames, gaps, calibration, ball provenance)"]
    Q --> R["4. Optional Review Overlay\n(review.json -> derived Clip)"]
    R --> A["5. Tactical Analysis & Replay\n(stats.py + Renderer)"]
    A --> E["6. Atomic Exports\n(MP4, Side-by-Side, PNG, Report)"]
```

## 2. Stage Details

### Stage 1: Sequence Selection & Validation
- Enforces V1 duration policy (default 60–120s max at the API/UI boundary; `frame_range()` remains general).
- For `SourceVideo`: opens `VideoReader(path, start_s, end_s)` to validate container readability, positive finite FPS, frame count, and `n_frames > 0`.
- Preserves exact offset mapping: clip frame `f` (`0..n_frames-1`) corresponds to source frame `first + f` and source time `video_start_s + f / fps`.

### Stage 2: Clip Production
- **Video extraction (`extract/pipeline.py`)**:
  - `segments` (`shots.find_segments`) → `detections` (`RFDetrDetector`) → `people tracks` (per-segment `ByteTrack`) → `pitch mapping` (`KeyframeFlowMapper` via `_map_assisted_window`, or `KeypointModelMapper`) → `visible area` (`view.parquet`) → `projection` (split IDs at mapping gaps) → `torso colours` → `roles` → `stitching` → `clean-up` → `ball` → `assemble` (atomic `_publish_artifacts`).
  - Camera cuts reset `ByteTrack` and optical-flow chains; IDs never bridge across `segment_id` boundaries.
- **Open data (`importers.py`)**:
  - `import_open_data()` caches raw feeds and atomically publishes converted `Clip`s, restoring SkillCorner `is_detected`/`ball_is_detected` flags.
- **Existing bundle (`tracking.py`)**:
  - `load_clip()` validates `match.json`, `frames.parquet`, and optional `view.parquet`.

### Stage 3: Quality & Uncertainty Reporting
- Computes per-sequence diagnostics without converting unknowns to `0`:
  - `usable_frames / n_frames`, `shot` vs `mapping` unusable intervals.
  - Calibration uncertainty: mean finite `error_m`, count of `unknown_error_frames` (`NaN` from 4-point fits or one-sided propagation), or `"unknown"` when no finite error exists.
  - Camera visibility: `known` (from `view.parquet`), `full_pitch` (only when `view is None` and `source_video is None`), or `unknown` (`view is None` and `source_video is not None`).
  - Player observed vs. carried (`observed=False`) counts; ball direct detections (`boxes.parquet` / non-interpolated) vs. interpolated (`confidence == 0.5`) counts.

### Stage 4–6: Review, Analysis, and Atomic Export
- Review overlay (`review.json`) applies non-destructively in memory before `stats.py` and `Renderer`.
- `export.py` writes to `.partial.mp4` and atomically replaces the target only on FFmpeg exit 0.
