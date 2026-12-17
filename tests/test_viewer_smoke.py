from pitch_replay.renderer import RenderOptions
from pitch_replay.synthetic import synthetic_clip
from pitch_replay.viewer import _fit_window_size, run_viewer


def test_fit_window_size_scales_down_for_laptop_screens():
    # Default 1920x1080 on a 1536x864 (e.g. 125% DPI) laptop screen must fit inside usable bounds
    w, h = _fit_window_size(1920, 1080, (1536, 864))
    assert w <= int(1536 * 0.88)
    assert h <= int(864 * 0.85)
    assert w % 2 == 0 and h % 2 == 0
    assert abs((w / h) - (16 / 9)) < 0.02

    # Smaller requested sizes are preserved unchanged
    assert _fit_window_size(640, 360, (1536, 864)) == (640, 360)
    assert _fit_window_size(1920, 1080, None) == (1920, 1080)


def test_viewer_smoke(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    run_viewer(synthetic_clip(1.0), max_frames=5)


def test_keyboard_mouse_and_resize(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame

    opts = RenderOptions(width=640, height=360)
    events = [
        pygame.event.Event(pygame.KEYDOWN, key=k)
        for k in (
            pygame.K_SPACE,
            pygame.K_RIGHT,
            pygame.K_LEFT,
            pygame.K_UP,
            pygame.K_DOWN,
            pygame.K_1,
            pygame.K_2,
            pygame.K_3,
            pygame.K_4,
            pygame.K_r,
            pygame.K_l,
            pygame.K_c,
            pygame.K_d,
            pygame.K_t,
            pygame.K_h,
            pygame.K_s,
            pygame.K_i,
        )
    ]
    events += [
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0)),
        pygame.event.Event(pygame.VIDEORESIZE, w=800, h=450),
    ]
    monkeypatch.setattr(pygame.event, "get", lambda: events)
    run_viewer(synthetic_clip(1), opts, max_frames=1)
    assert (opts.width, opts.height) == (800, 450)
    assert (
        opts.labels == "speed"
        and opts.control
        and opts.lines
        and opts.trails
        and opts.shape
        and not opts.hud
    )
    assert opts.heatmap == "home" and opts.selected_track is None
    assert not pygame.display.get_init()
