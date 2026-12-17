# Testing Strategy — Pitch Replay V1

## 1. Baseline Environment Findings (Windows)

- **Headless SDL**: Set `$env:SDL_VIDEODRIVER = "dummy"` before running `pytest` so `pygame-ce` initializes without a display.
- **Temporary directory (`--basetemp`)**: Default Windows system temp directories trigger `PermissionError: [WinError 5]` in `tmp_path` fixture cleanup. Always pass `--basetemp=build/pytest_tmp`:
  ```powershell
  $env:SDL_VIDEODRIVER = "dummy"
  uv run --no-editable pytest -q --basetemp=build/pytest_tmp
  ```
- **Known Baseline Failures to Address Separately**:
  1. `tests/test_export.py` (`test_ffmpeg_failure_has_stderr_and_no_partial_file`, `test_ffmpeg_override_uses_x264_without_licence_probe`): Write POSIX `#!/bin/sh` fake executables, failing on Windows with `OSError: [WinError 193]`.
  2. `tests/test_renderer.py::test_frame_time_budget` (199–464 ms/frame vs 40 ms budget) and `tests/test_stats.py::test_summary_sixty_seconds_under_two_seconds` (3.73s vs 2.0s budget): CPU performance bottlenecks on this laptop.

## 2. Extraction Environment Strategy

- **Install**: `uv pip install -e ".[dev,extract]"` (keep `UV_CACHE_DIR` and `PITCH_REPLAY_CACHE` on `D:` because `C:` has ~13.3 GB free while `D:` has ~143.1 GB free).
- **Run with extra**: `uv run --no-editable --extra extract pytest -q --basetemp=build/pytest_tmp` (collects `tests/extract/test_*.py`).
- **GPU note**: The local RTX 3050 Laptop GPU has **4 GiB VRAM**; keep `RFDetrDetector` at `size="nano"`, `resolution=768`, `batch=4` (or smaller) for local smoke runs, and test CUDA vs CPU PyTorch wheel availability explicitly.
- **Opt-in markers**: `-m models` and `-m network` remain opt-in and excluded from default CI runs.

## 3. Verification Layers for V1 Phases

- **Unit & Contract Tests**: `Clip` validation, `frame_range` edge cases, `review.json` immutability & overlay application, quality report accuracy (direct vs. interpolated ball, unknown calibration).
- **Deterministic Synthetic Tests**: `synthetic_clip()` and `tests/extract/synthetic_broadcast.py` for cut boundaries, occlusion, missing ball, and `start_s`/`end_s` offsets.
- **API & Worker Integration Tests**: FastAPI `TestClient` + temporary SQLite DB for sequence CRUD, validation errors, and atomic export/job recovery.
- **Smoke Tests**: `demo --offline --no-view`, `stats`, `render` (MP4), and end-to-end 60s clip extraction when `[extract]` is installed.
