# Phase 01 Documentation Review

**Review Date:** 2026-12-17  
**Scope:** Read-only audit of the eight Phase 01 documentation files (`docs/product/*`, `docs/architecture/*`, `docs/development/*`), git state, architecture feasibility, and hardware/extraction feasibility.

---

## Part 1 — Git Verification

- **Configured remote (`origin`)**:
  - `origin  https://github.com/Sujar-Henry/pitch-replay.git (fetch)`
  - `origin  https://github.com/Sujar-Henry/pitch-replay.git (push)`
- **Current branch & upstream**: `main` tracking `origin/main` (`[origin/main: ahead 2]`)
- **Last two commits**:
  - `c6efc61` — `docs: add clip-first development roadmap`
  - `49da30e` — `fix(viewer): fit default window to desktop bounds`
- **Remote verification (`https://github.com/Om-coder2005/replay-ball.git`)**:
  - `refs/heads/main` resolves to `c6efc61db9f9283bda0037243cc2d9fcac73e875`.
  - Both `c6efc61` and its parent `49da30e` exist on `Om-coder2005/replay-ball.git` (and are 2 commits ahead of `origin`).
- **Uncommitted / untracked files (`git status -s`)**:
  - `?? docs/architecture/`
  - `?? docs/development/`
  - `?? docs/product/`
  - *(No tracked files modified.)*

---

## Part 2 — Documentation Consistency Audit

All eight Phase 01 documents were cross-checked against `Pitch_Replay_Development_Roadmap.md` and the actual `src/pitch_replay/` source code.

### 1. Executive Verdict
**APPROVED WITH CORRECTIONS.**  
The eight documents cleanly preserve `FORMAT_VERSION = 1` (`Clip`), keep raw detector observations immutable, enforce the local-first stack (SQLite + local filesystem + FastAPI + React/TS + Python worker), and honour the accuracy/uncertainty rules. There are **no Critical blockers**, **3 High** architectural/workflow gaps that must be resolved before Phase 05, **4 Medium** corrections/clarifications, and **3 Low** minor improvements.

### 2. Critical Inconsistencies
- **None found.** No document contradicts `FORMAT_VERSION = 1`, `Clip` immutability, the exclusion list, or the local-first V1 stack.

### 3. Important Corrections (High / Medium)

- **[High] Calibration handoff between React+TS Studio and `calibrate_ui.py` is unspecified**  
  - *Where*: `USER_WORKFLOWS.md` (§1.4), `IMPLEMENTATION_PLAN.md` (Phase 05), `SYSTEM_ARCHITECTURE.md`.  
  - *Issue*: `src/pitch_replay/extract/calibrate_ui.py` is a desktop `pygame-ce` window (`_run_calibrate`). The docs say "assisted landmark calibration (`calibrate` workflow)" and "calibration handoff", without deciding whether the V1 web studio launches the existing `pygame-ce` window locally or implements browser-based landmark clicking over FastAPI-decoded frames.  
  - *Impact*: Phase 05 UI scope and FastAPI endpoints depend directly on this decision.

- **[High] Interactive pitch rendering strategy in React+TS vs. `Renderer` (`skia-python`) is undecided**  
  - *Where*: `SYSTEM_ARCHITECTURE.md` (§1), `FEATURE_MATRIX.md`, `TESTING_STRATEGY.md`.  
  - *Issue*: `SYSTEM_ARCHITECTURE.md` mentions FastAPI serving "frame/stats JSON, rendered pitch PNGs/buffers". Rendering every scrubbed/played frame at 25 fps as PNG over HTTP will be bottlenecked by `Renderer.frame_image()` (currently ~200–464 ms/frame on this laptop), whereas reimplementing the pitch/overlays in React Canvas/SVG risks duplicating `colours.py` and `renderer.py` geometry.  
  - *Impact*: Needs an explicit Phase 05 decision (e.g., React Canvas/SVG consumes `Clip` frame JSON + `stats.py` outputs from Python, while `Renderer` remains authoritative for MP4/PNG exports and desktop `viewer.py`).

- **[High] `review.json` `track_merges` collision & validation rules are underspecified**  
  - *Where*: `DATA_CONTRACT.md` (§2).  
  - *Issue*: `DATA_CONTRACT.md` allows `track_merges` ("within same segment"), but `tracking.validate_frames()` strictly rejects duplicate `(frame, track_id)` pairs. If a user merges two `track_id`s that overlap on any frame, building the derived `Clip` will raise `TrackingFormatError`.  
  - *Fix needed*: Reject overlapping track merges at validation time in V1 rather than silently resolving conflicting observations.

- **[Medium] Ball interpolation detection rule (`confidence == 0.5`) has a false-positive edge case**  
  - *Where*: `DATA_CONTRACT.md` (§3), `PROCESSING_PIPELINE.md` (§2 Stage 3).  
  - *Issue*: `extract/ball.py` writes interpolated ball rows with `observed=True, confidence=0.5`. However, a genuine detector prediction could coincidentally have `confidence == 0.5` (within float32 precision). When `boxes.parquet` exists (`track_id == 0` contains measured ball detections only), cross-referencing `boxes.parquet` is exact; `confidence == 0.5` should be documented as a fallback heuristic only when `boxes.parquet` is absent on an extracted clip.

- **[Medium] Unverified `Zone occupation` and `Sequence progression` definitions**  
  - *Where*: `PRODUCT_SCOPE.md` (§5), `FEATURE_MATRIX.md`.  
  - *Issue*: Both are committed for V1 (scheduled for Phase 04), but neither pitch zone geometry (e.g., 18-zone grid vs. thirds/half-spaces) nor progression metrics are defined yet.

- **[Medium] `calibrate` CLI window vs. `SourceVideo` brackets**  
  - *Where*: `USER_WORKFLOWS.md` (§1.4).  
  - *Issue*: `cli.py` `calibrate` accepts `--start` and `--end`, and `calibrate_ui.py` writes absolute source-frame numbers. `extract/pipeline.py` (`_map_assisted_window`) extends outward to bracketing keyframes outside `[start_s, end_s)`. Docs should note that calibration keyframes may intentionally lie just outside the sequence window to anchor propagation.

- **[Medium] `SourceVideo` duration clamping vs. rejection ambiguity**  
  - *Where*: `PRODUCT_SCOPE.md` (§3), `PROCESSING_PIPELINE.md` (§2 Stage 1).  
  - *Issue*: `PRODUCT_SCOPE.md` says "clamp cleanly or return an explicit validation error". `tracking.frame_range()` silently clamps `first` and `stop` to `n_frames`. Phase 02 must lock one consistent rule (e.g., reject `start_s >= duration_s` as empty/invalid, clamp `end_s > duration_s` with a warning, and reject `end_s - start_s > max_sequence_s`).

### 4. Minor Improvements (Low)
- **[Low]** `USER_WORKFLOWS.md` (§1.3) says "typically 60–120 seconds"; clarify what minimum duration is valid (e.g., `>= 1.0s` to match `shots.find_segments(min_len_s=1.0)`).
- **[Low]** `SYSTEM_ARCHITECTURE.md` (§2) should explicitly state that `boxes.parquet` is optional and extraction-only (not guaranteed for `importers` or `Clip` bundles), so side-by-side export can still run without boxes if a `SourceVideo` is supplied.
- **[Low]** `TESTING_STRATEGY.md` should note that `tests/test_export.py` POSIX shell-script failures (`WinError 193`) are test-harness portability bugs on Windows, not bugs in `export.py` itself.

---

## Part 3 — Architecture Feasibility

### Can React + TS + FastAPI + SQLite + Python Worker Integrate Without Duplicating Logic?
**Yes**, with clear boundaries:
- **No logic duplication needed for**: ingestion (`importers.py`, `extract/pipeline.py`), validation (`tracking.py`), statistics (`stats.py`), quality reporting, and video/image export (`export.py`, `renderer.py`). FastAPI and the worker invoke Python functions directly.
- **One duplication risk to manage**: Live interactive playback in the browser. `Renderer.frame_image()` is a CPU Skia rasterizer taking ~200–464 ms/frame at 1080p on this machine (too slow for 25 fps HTTP PNG streaming). The clean split is:
  - **Browser (React Canvas/SVG)**: Renders lightweight 2D dots/pitch/overlays from pre-fetched `Clip` frame coordinates + `stats.py` series JSON (keeping all math, hulls, space-control grids, and speeds computed in Python).
  - **Python (`Renderer` + `export.py`)**: Remains the single authoritative renderer for MP4, side-by-side MP4, and PNG exports.

### Smallest Vertical Slice to Validate the Architecture (Do Not Build Yet)
1. **FastAPI endpoint** loading `build/demo` via `tracking.load_clip()` and serving:
   - `GET /clip/meta` (`MatchMeta` + `stats.summary()`)
   - `GET /clip/frames?start_frame=...&end_frame=...` (time-windowed or paginated frame coordinates + `stats.position_series()`, rather than requiring all frames to be transferred at once)
   - `POST /clip/export` (invoking `export.render_video()` into `build/`)
2. **Minimal React + TS page** fetching `/clip/meta` and windowed `/clip/frames` slices, scrubbing a timeline slider, and rendering dots + possession/shape stats in a 2D `<canvas>`.
This validates Python↔FastAPI↔React data flow and export wiring in ~150–200 lines without touching `Clip` or `[extract]`.

---

## Part 4 — Hardware & Extraction Feasibility

Based on the inspected machine profile:
- **CPU**: 12th Gen Intel Core i5-12450H (8 cores / 12 threads)
- **RAM**: 15.71 GiB total (~3.09 GiB free at check time)
- **GPU**: NVIDIA GeForce RTX 3050 Laptop GPU (**4096 MiB VRAM**, driver `621.14`)
- **Disk**: `C:` **13.32 GB free**; `D:` **143.11 GB free**
- **Python**: `3.12.6` (`.venv`), `uv 0.13.0`

### Implications & Risks
1. **CPU vs. CUDA `torch`**:
   - `uv.lock` locks `torch==2.15.0` (121.1 MiB standard PyPI wheel, which is CPU-only on Windows).
   - CPU extraction duration for a 60–120s clip (1,500–3,000 frames at 25 fps) is an estimate only and **must be benchmarked** on this hardware; CUDA acceleration on the RTX 3050 requires either a CUDA-indexed PyTorch install or accepting potentially slow CPU extraction during early dev.
2. **4 GiB VRAM Constraint**:
   - `RFDetrDetector` defaults to `size="nano"`, `resolution=768`, `batch=4`. Batch size `4` is an **unverified starting suggestion**, not a guaranteed fit for 4 GiB VRAM; **measure batch sizes `1` and `2` first** before attempting `4` to avoid CUDA OOM.
3. **RAM Constraint (~3.09 GiB free at idle)**:
   - Loading `torch` + `rfdetr` + `transformers` + `cv2` + `skia` + `pyarrow` concurrently with an IDE/browser can pressure 16 GiB RAM; keep the worker as a single sequential job queue (1 active extraction/export job at a time).
4. **Disk Constraint (`C:` 13.32 GB free)**:
   - Installing `[extract]` (~250+ MiB wheels, ~600–800 MiB unpacked) plus `uv` cache, RF-DETR weights, and `~/.cache/pitch-replay` on `C:` risks exhausting `C:` space. **Always** set `UV_CACHE_DIR` and `PITCH_REPLAY_CACHE` to `D:\...`.
5. **Dependency Compatibility**:
   - `supervision==0.28.0` is tightly constrained between `>=0.19` (ByteTrack API) and `<0.31` (removed ByteTrack) and `rfdetr`'s `pyDeprecate<0.8`. Do not loosen `pyproject.toml` bounds.

### Safe, Reproducible Extraction Smoke-Test Strategy
1. Set `UV_CACHE_DIR` and `PITCH_REPLAY_CACHE` to `D:\Football_watcher\.cache\...`.
2. Install `[dev,extract]` via `uv pip install -e ".[dev,extract]"`.
3. In Windows PowerShell, set the headless SDL driver and run the suite:
   ```powershell
   $env:SDL_VIDEODRIVER = "dummy"
   uv run --no-editable --extra extract pytest -q --basetemp=build/pytest_tmp
   ```
   This verifies all `tests/extract/` unit tests pass on synthetic broadcast data without downloading weights.
4. Run a single 5-second (`--start 0 --end 5`) `extract` smoke test on a short local MP4 using `RFDetrDetector(size="nano", batch=1)` (then `batch=2`) and record stage timings from `.cache/report.json`.
5. **Establish a repeatable performance baseline** (recording hardware, resolution, FPS, cold/warm cache, CPU vs. CUDA, and per-stage timings for `extract`, `stats.summary()`, and `Renderer.frame_image()`) before broad feature development.

---

## Part 5 — Summary Recommendations & Approvals Needed

### 5. Architecture Risks Summary
| Risk | Severity | Mitigation |
| --- | --- | --- |
| Browser calibration UX undefined (`pygame` vs web) | **High** | Decide before Phase 05; keep `calibrate_ui.py` for CLI/V1-early if needed |
| `Renderer.frame_image` too slow for 25 fps HTTP PNGs | **High** | Render interactive timeline on `<canvas>` from JSON; use `Renderer` for exports |
| `review.json` `track_merges` overlapping-frame crash | **High** | Reject overlapping track merges at validation time in V1 |
| `C:` low disk space (13.32 GB) vs. `torch`/caches | **Medium** | Point `UV_CACHE_DIR` and `PITCH_REPLAY_CACHE` to `D:` |
| 16 GiB RAM / 4 GiB VRAM pressure during extraction | **Medium** | Single-worker sequential queue; benchmark `RFDetrDetector` `nano` at `batch=1` and `batch=2` first |

### 6. Recommended Phase 02 Scope
1. **Preflight & Validation**: Video metadata/codec/FPS/duration validation in `VideoReader` / sequence entry point; consistent `start_s`/`end_s` clamping vs. rejection rules; configurable `max_sequence_s = 120.0` product policy.
2. **Offset & Cut Determinism**: Automated tests for `_map_assisted_window`, `video_start_s` alignment, zero/short clips, and cut boundaries.
3. **Windows Test Hygiene**: Fix the two `tests/test_export.py` POSIX `#!/bin/sh` fake-ffmpeg tests to work cross-platform on Windows.

### 7. Decisions Requiring Your Approval
1. **PyTorch mode**: Keep CPU `torch` from `uv.lock` for now, or configure CUDA PyTorch for the RTX 3050 (4 GB VRAM)?
2. **Phase 01 docs**: Approve committing the 8 Phase 01 docs (and this review) to `main` and pushing to `Om-coder2005/replay-ball.git`?
3. **Phase 02 start**: Approve the recommended Phase 02 scope (including fixing the 2 Windows `test_export.py` shims)?
