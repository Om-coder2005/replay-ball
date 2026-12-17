# Product Scope — Pitch Replay V1

## 1. Product Vision

**Pitch Replay** is a local-first football tactical sequence analysis studio focused on **60–120 second passages of play**. It turns a short match passage—from user-owned video, open tracking feeds, or an existing tracking bundle—into a reviewable tracking dataset, an interactive top-down tactical replay, qualified tactical measurements, and shareable exports.

## 2. Core V1 Tactical Categories

Analysis categories are **user-selected labels** on a sequence, not automatically classified by AI:

| Category | Tactical Focus |
| --- | --- |
| **Attacking Build-up** | Progression from the back, spacing, and passing options under pressure. |
| **Goal Sequence** | Attacking development leading to the final action. |
| **Transition** | Immediate shape and movement response after possession changes. |
| **Defensive Shape** | Compactness, width/length, defensive line height, and spatial coverage while defending. |

## 3. Clip Duration & Validation Policy

- **Normal V1 workflow**: **60–120 seconds** (`max_sequence_s = 120.0` default policy).
- **Boundary enforcement**: Duration limits are enforced at the **product/API/UI boundary** as a configurable policy. The lower-level `pitch_replay` library (`tracking.frame_range`, `importers`, `extract`, `stats`, `renderer`, `export`) remains duration-agnostic.
- **Window validation**:
  - `start_s >= 0`, `end_s > start_s`, both finite.
  - Bounds beyond source duration clamp cleanly or return an explicit validation error before processing.
  - Unreadable video containers, non-positive FPS, or zero-frame windows are rejected with clear diagnostics.

## 4. Supported Inputs

1. **User-owned video + time window** (`SourceVideo` + `[start_s, end_s)`): Decodable by OpenCV `VideoCapture` (e.g., MP4/H.264), paired with assisted calibration or an opt-in keypoint model.
2. **Open tracking data**: Metrica and SkillCorner feeds via `kloppy` (`import_open_data`).
3. **Existing tracking bundle**: Any valid `FORMAT_VERSION = 1` `Clip` folder (`match.json` + `frames.parquet` + optional `view.parquet`).
4. **Offline synthetic demo**: Deterministic `synthetic_clip()` for testing and onboarding.

## 5. V1 Included vs. Explicitly Excluded

### Included in V1
- Local-first project and sequence management (SQLite metadata + local filesystem artifacts).
- Sequence ingestion from video (`[start_s, end_s)`), open tracking data, or existing `Clip` bundles.
- Assisted pitch calibration and sequence quality/uncertainty reporting.
- Non-destructive user review and correction layer (team/role overrides, track merge/ignore, attacking direction).
- Interactive timeline-based tactical replay (play/pause, scrub, speed `0.25x`–`8x`, track selection, layer toggles).
- Tactical overlays and metrics: movement trails, team shape (width, length, convex hull area), defensive lines, heatmaps, zone occupation, and clearly labelled heuristic possession/space control.
- Manual key-moment bookmarks and text annotations.
- Exports: MP4 replay, side-by-side source + tactical MP4, PNG frame snapshots, and JSON/HTML sequence report.

### Explicitly Excluded from V1
- **Full 90-minute match analysis** (and multi-half automatic end-change splitting).
- **Automatic jersey-number recognition** (OCR).
- **Guaranteed player identity recognition** (named players or cross-cut persistent IDs).
- **Automatic pass, shot, tackle, or foul event classification**.
- **Automatic offside decisions**.
- **Real-time / live match analysis**.
- **Multi-user authentication, cloud storage, PostgreSQL, Redis, or Celery**.

## 6. Accuracy & Honesty Principle

Every metric, overlay, and export must distinguish **measured**, **estimated/heuristic**, **unavailable**, and **unknown** values:
- Never convert `unknown` / `NaN` / `None` to `0`.
- Never treat `observed=False` carry-forward positions as measured observations.
- Never treat `view=None` with `source_video != None` as full-pitch visibility.
- Never treat interpolated ball positions (`observed=True, confidence=0.5` in `extract/ball.py`) as direct detector observations in quality reporting.
