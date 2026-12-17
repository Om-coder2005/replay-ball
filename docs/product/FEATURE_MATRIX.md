# Feature Matrix — Pitch Replay V1

| Capability | Existing CLI / Engine Status | V1 Studio Target | Classification |
| --- | --- | --- | --- |
| **Metrica & SkillCorner import** | Implemented (`importers.py`) | Exposed as Sequence source | Measured (where `observed=True`) |
| **Offline synthetic demo** | Implemented (`synthetic.py`) | Sample sequence onboarding | Synthetic |
| **Video window extraction** | Implemented (`extract/pipeline.py`) | Wrapped as background job with validation | Pipeline |
| **Shot-cut & grass detection** | Implemented (`extract/shots.py`) | Surfaced in Sequence Quality Report | Heuristic |
| **RF-DETR player/ball detection** | Implemented (`extract/detect.py`, optional extra) | Default detector in extraction job | Detector |
| **ByteTrack per-shot tracking** | Implemented (`extract/track.py`, optional extra) | Track IDs per usable segment | Tracker |
| **Assisted keyframe calibration** | Implemented (`calibrate_ui.py`, `calibration.py`) | Integrated into calibration step | Geometric fit |
| **Camera view polygon (`view.parquet`)** | Implemented (`homography.py`) | Drives visibility masking & quality report | Geometric |
| **Kit colour clustering (`teams.py`)** | Implemented (`KMeans` in CIELAB) | Initial roles + user review/override | Heuristic |
| **Sequence Quality Report** | Partial (`report.json` in extract cache) | Formalized JSON report for all Sequence types | Diagnostic |
| **Review / Correction artifact** | Not implemented | Separate versioned JSON overlay on `Clip` | User-curated |
| **Player speed, distance, sprints** | Implemented (`stats.py`) | Per-track table & speed labels (excludes gaps/unusable) | Measured |
| **Team shape (width, length, hull area)** | Implemented (`stats.py`) | Timeline + per-frame overlay | Measured |
| **Defensive line height** | Implemented (`stats.py`) | Shown only when direction + rear visibility hold | Measured + Heuristic keeper/visibility |
| **Heatmaps & Zone occupation** | Heatmaps implemented; Zones new | Pitch zones masked by `visible_polygon` | Measured |
| **Possession & Pass counts** | Implemented (`stats.py`, 2.5 m nearest-player) | Explicitly labelled as **heuristic estimate** | Heuristic |
| **Space control** | Implemented (`stats.py`, 1 m nearest-player) | Explicitly labelled as **nearest-player model** | Heuristic |
| **Sequence progression** | Not implemented | Zone-to-zone ball/team progression when ball observed | Measured/Heuristic |
| **Manual key-moment bookmarks** | Not implemented | Timestamp + category/note stored in SQLite | User-authored |
| **Interactive replay UI** | Implemented (`viewer.py` pygame-ce) | React + TypeScript timeline studio (CLI kept) | UI |
| **MP4 & Side-by-side export** | Implemented (`export.py` via FFmpeg) | Exposed via export job + PNG/HTML/JSON reports | Export |
| **Jersey OCR / Named IDs / Auto-events / Offside** | Not implemented | **Explicitly excluded from V1** | Out of scope |
