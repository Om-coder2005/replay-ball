# User Workflows — Pitch Replay V1

## 1. Workflow A: Video-First Sequence Analysis (Primary)

1. **Create / Open Project**: User creates a local project in the studio UI.
2. **Add Source Video**: User selects a local MP4/video file (`SourceVideo`). System validates readability, FPS, resolution, and duration without modifying the file.
3. **Define Sequence**:
   - User picks a `[start_s, end_s)` window (typically 60–120 seconds, validated against the configurable V1 duration policy).
   - User assigns a title and selects a **Tactical Category** (`Attacking Build-up`, `Goal Sequence`, `Transition`, or `Defensive Shape`).
4. **Calibrate Pitch**:
   - User runs assisted landmark calibration (`calibrate` workflow) on keyframes across/bracketing the selected window.
   - System displays leave-one-out residual error (or `unknown` for 4-point fits / one-sided propagation) and rejects degenerate/reflected fits.
5. **Extract Tracking**:
   - Background worker runs `extract/pipeline.py` on `[start_s, end_s)`, producing an immutable `FORMAT_VERSION = 1` `Clip` (`match.json`, `frames.parquet`, `view.parquet`) plus `boxes.parquet`.
6. **Review Quality & Apply Corrections**:
   - User inspects the **Sequence Quality Report** (usable frames, shot-cut/mapping gaps, calibration error, track counts, direct vs. interpolated ball coverage).
   - User optionally creates/updates a **Review Correction** artifact (fix team/role assignments, set `home_attacks`, merge/ignore track fragments) without altering raw `frames.parquet`.
7. **Analyze & Bookmark**:
   - User scrubs the interactive timeline, toggles layers (trails, team shape, defensive lines, heatmaps, zones, heuristic space control), inspects player/team metrics, and adds manual key-moment bookmarks.
8. **Export**:
   - User exports MP4 (tactical or side-by-side), PNG snapshots, or a compact JSON/HTML report containing quality warnings.

## 2. Workflow B: Open Tracking Data Import

1. **Select Provider & Window**: User chooses `metrica` or `skillcorner`, `match_id`, and `[start_s, end_s)` (60–120s recommended).
2. **Import**: `importers.import_open_data()` fetches/caches the feed, preserves `is_detected` / `ball_is_detected` provenance, and saves a `Clip`. `SourceVideo` is `null` (optional).
3. **Review, Analyze & Export**: User inspects quality/visibility coverage, adds bookmarks/corrections, and exports tactical MP4/PNG/reports (side-by-side video export is unavailable without a `SourceVideo`).

## 3. Workflow C: Existing Clip Bundle Import

1. **Select Folder**: User points to an existing `FORMAT_VERSION = 1` folder (`match.json` + `frames.parquet` + optional `view.parquet`).
2. **Validate & Register**: `tracking.load_clip()` validates schema and bounds. If `source_video` is present without `view.parquet`, camera coverage is marked `unknown` (control and defensive lines remain hidden).
3. **Analyze & Export**: User reviews, bookmarks, and exports.

## 4. Error & Recovery States

- **Invalid time window / exceeds policy**: Clear validation message before job start.
- **Unreadable codec / FPS mismatch**: Rejected at `VideoReader` / calibration validation stage with actionable error.
- **Calibration failure**: Refused per keyframe with specific geometric/error reason.
- **Camera-away / mapping gaps**: Marked as unusable segments in `Clip`; excluded from statistics; shown clearly in timeline and quality report.
- **Job failure**: Atomic staging guarantees no partial `Clip` or partial `.mp4` overwrites valid outputs; failed jobs can be retried safely.
