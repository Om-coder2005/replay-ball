# Data Contract — Pitch Replay V1

## 1. Core Domain Entities & Relationships

```mermaid
erDiagram
    Project ||--o{ SourceVideo : contains
    Project ||--o{ Sequence : contains
    SourceVideo ||--o{ Sequence : "optional source (0..1)"
    Sequence ||--|| Clip : produces_or_references
    Clip ||--o| ReviewArtifact : "overlay (immutable Clip)"
    Sequence ||--o{ Bookmark : has
    Sequence ||--o{ ExportRecord : produces
```

### 1.1 `SourceVideo` (Optional)
Represents an immutable user-owned video file on disk:
- `id`, `project_id`, `path` (resolved local path), `file_size`, `mtime_ns` / content hash
- `fps`, `n_frames`, `width`, `height`, `duration_s`
- Optional for a `Sequence`: `null` when the sequence originates from `importers` (Metrica/SkillCorner) or an existing `Clip` without `source_video`.

### 1.2 `Sequence`
The V1 product unit representing a **60–120 second** tactical passage:
- Originates from one of three sources:
  1. `SourceVideo` + `[start_s, end_s)` window (+ calibration/model).
  2. Open tracking dataset (`provider`: `metrica` | `skillcorner`, `match_id`, `[start_s, end_s)`).
  3. Existing `FORMAT_VERSION = 1` `Clip` bundle path.
- Metadata: `id`, `project_id`, `title`, `category` (`Attacking Build-up` | `Goal Sequence` | `Transition` | `Defensive Shape`), `source_type`, `source_video_id` (nullable), `start_s`, `end_s`, `clip_dir`, `review_path` (nullable), `created_at`.

### 1.3 Existing `Clip` (`FORMAT_VERSION = 1` — Preserved Unchanged)
- **`match.json`** (`MatchMeta`): `format_version=1`, `fps`, `home`/`away` (`TeamMeta`), `source`, `n_frames`, `segments` (`Segment` list with `reason: null | "shot" | "mapping"`), `pitch_length`, `pitch_width`, `source_video`, `video_start_s`, `home_attacks`.
- **`frames.parquet`** (`FRAME_COLUMNS`): `frame` (`int32`), `t` (`float64`), `track_id` (`int32`), `role` (`string`), `x` (`float32`), `y` (`float32`), `observed` (`bool`), `confidence` (`float32`).
- **`view.parquet`** (optional): `frame` (`int32`), `polygon` (`float32` flat convex polygon).
- **`boxes.parquet`** (optional, extract-only): `frame`, `track_id`, `x1`, `y1`, `x2`, `y2`.
- **Immutability**: Detector/tracker observations in `frames.parquet` are never mutated by user edits.

## 2. Versioned Review & Correction Artifact (`review.json`)

User corrections live in a separate JSON artifact referencing its source `Clip` (preserving `FORMAT_VERSION = 1` and raw observations):

- `review_version`: `1`
- `clip_ref`: `{ "clip_dir": str, "format_version": 1, "frames_sha256": str, "match_sha256": str }`
- `team_overrides`: `{ "home": { "name"?, "colour"? }, "away": { "name"?, "colour"? }, "home_attacks"?: "left" | "right" | null }`
- `role_overrides`: `{ "<track_id>": "home" | "away" | "referee" | "unknown" }`
- `ignored_tracks`: `list[int]` (false-positive detections excluded from analysis/display)
- `track_merges`: `list[{ "target_track_id": int, "source_track_ids": list[int] }]` (within same segment). Track merges that produce duplicate `(frame, track_id)` entries within the same segment must be rejected during validation. V1 must not silently discard or resolve conflicting observations.
- `updated_at`: ISO-8601 timestamp

Applying a review produces an in-memory derived `Clip` view for `stats.py` / `Renderer` without overwriting `frames.parquet`.

## 3. Ball Interpolation & Quality Reporting Caveat

In `extract/ball.py` (`select_ball()`), gaps `<= 0.4s` between two trusted ball detections in the same usable span are linearly interpolated and written with **`observed=True` and `confidence=0.5`** (whereas direct ball detections carry detector confidence, and player carry-forward rows always have `observed=False, confidence=0.0`).

- **Requirement**: Preserve `FORMAT_VERSION = 1` now (do not alter `frames.parquet` schema).
- **Quality Reporting Rule**: Sequence quality reporting must **not** treat `role == "ball"` rows with `confidence == 0.5` (from extraction) as direct detector observations when computing direct ball-detection coverage; instead, report **direct ball frames** vs. **interpolated ball frames** separately (or cross-reference `boxes.parquet` where `track_id == 0` contains measured ball detections only).
