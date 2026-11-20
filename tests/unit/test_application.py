from unittest.mock import MagicMock

import pygame
import pytest

from engine.core.application import Application
from engine.core.entity import Entity


@pytest.fixture
def app(monkeypatch):
    """Create an application without opening a real window."""
    screen = MagicMock(spec=pygame.Surface)
    clock = MagicMock()

    monkeypatch.setattr(pygame, "init", lambda: None)
    monkeypatch.setattr(pygame.font, "init", lambda: None)
    monkeypatch.setattr(pygame.display, "set_mode", lambda size: screen)
    monkeypatch.setattr(pygame.display, "set_caption", lambda title: None)
    monkeypatch.setattr(pygame.time, "Clock", lambda: clock)
    monkeypatch.setattr(pygame.key, "ScancodeWrapper", lambda: ())

    application = Application()
    application._screen = screen
    application._clock = clock

    return application


# Initialization

def test_initialization(app):
    assert app._title == "Application"
    assert app._window_size == (800, 600)
    assert app._fps == 60
    assert app._running is False
    assert app.delta_time == 0.0
    assert app._current_scene == []
    assert app._next_scene is None
    assert app._entities_to_remove == []
    assert app.events == []
    assert app.mouse_position == pygame.Vector2(0, 0)
    assert app.LMB == 0
    assert app.MMB == 1
    assert app.RMB == 2
    assert app.camera_offset == pygame.Vector2(0, 0)


def test_custom_initialization(monkeypatch):
    monkeypatch.setattr(pygame, "init", lambda: None)
    monkeypatch.setattr(pygame.font, "init", lambda: None)
    monkeypatch.setattr(pygame.display, "set_mode", lambda size: MagicMock())
    monkeypatch.setattr(pygame.display, "set_caption", lambda title: None)
    monkeypatch.setattr(pygame.time, "Clock", lambda: MagicMock())
    monkeypatch.setattr(pygame.key, "ScancodeWrapper", lambda: ())

    scene = [Entity()]

    application = Application(
        title="Test",
        window_size=(640, 480),
        fps=30,
        starting_scene=scene,
    )

    assert application._title == "Test"
    assert application._window_size == (640, 480)
    assert application._fps == 30
    assert application._current_scene is scene


def test_empty_starting_scene_is_preserved(monkeypatch):
    monkeypatch.setattr(pygame, "init", lambda: None)
    monkeypatch.setattr(pygame.font, "init", lambda: None)
    monkeypatch.setattr(pygame.display, "set_mode", lambda size: MagicMock())
    monkeypatch.setattr(pygame.display, "set_caption", lambda title: None)
    monkeypatch.setattr(pygame.time, "Clock", lambda: MagicMock())
    monkeypatch.setattr(pygame.key, "ScancodeWrapper", lambda: ())

    scene = []
    application = Application(starting_scene=scene)

    assert application._current_scene is scene


def test_default_starting_scene_is_empty(app):
    assert app._current_scene == []
    assert app._current_scene is not None


# Scene management

def test_set_scene_schedules_scene(app):
    scene = [Entity()]

    app.set_scene(scene)

    assert app._next_scene is scene
    assert app._current_scene == []


def test_prepare_next_frame_applies_scene(app):
    scene = [Entity()]
    app._next_scene = scene

    app._prepare_next_frame()

    assert app._current_scene is scene


def test_prepare_next_frame_initializes_new_scene(app):
    entity = MagicMock(spec=Entity)
    scene = [entity]
    app._next_scene = scene

    app._prepare_next_frame()

    entity.setup.assert_called_once_with(app)


def test_init_scene_calls_setup_before_ready(app):
    calls = []

    class TestEntity(Entity):
        def setup(self, application):
            calls.append(("setup", self.id, application))

        def ready(self):
            calls.append(("ready", self.id))

    first = TestEntity()
    second = TestEntity()
    app._current_scene = [first, second]

    app.init_scene()

    assert calls == [
        ("setup", first.id, app),
        ("setup", second.id, app),
        ("ready", first.id),
        ("ready", second.id),
    ]


def test_init_scene_uses_copy_for_ready_phase(app):
    calls = []

    class TestEntity(Entity):
        def setup(self, application):
            calls.append(("setup", self.id, application))

        def ready(self):
            calls.append(("ready", self.id))

    first = TestEntity()
    second = TestEntity()

    class RemovingEntity(TestEntity):
        def internal_ready(self):
            app._current_scene.remove(second)

    first = RemovingEntity()
    app._current_scene = [first, second]

    app.init_scene()

    assert ("setup", first.id, app) in calls
    assert ("setup", second.id, app) in calls
    assert ("ready", first.id) in calls
    assert ("ready", second.id) in calls


# Entity updates

def test_handle_entities_calls_hooks_in_order(app):
    calls = []

    class TestEntity(Entity):
        def before_update(self):
            calls.append(("before", self.id))

        def update(self):
            calls.append(("update", self.id))

        def after_update(self):
            calls.append(("after", self.id))

    first = TestEntity()
    second = TestEntity()
    app._current_scene = [first, second]

    app._handle_entities()

    assert calls == [
        ("before", first.id),
        ("update", first.id),
        ("after", first.id),
        ("before", second.id),
        ("update", second.id),
        ("after", second.id),
    ]


def test_handle_entities_iterates_over_copy(app):
    calls = []

    class RemovingEntity(Entity):
        def update(self):
            app._current_scene.remove(second)
            calls.append(self.id)

    first = RemovingEntity()
    second = Entity()
    app._current_scene = [first, second]

    app._handle_entities()

    assert calls == [first.id]


# Rendering

def test_blit_draws_entity_surface(app):
    surface = pygame.Surface((20, 30))
    entity = MagicMock()
    entity.surface = surface
    entity.screen_position = pygame.Vector2(10, 15)

    app.layer_system.rendering_iteratable = MagicMock(
        return_value=[entity]
    )

    app._handle_bliting()

    app._screen.blit.assert_called_once_with(
        surface,
        pygame.Vector2(10, 15),
    )


def test_blit_skips_entities_without_surface(app):
    entity = MagicMock()
    entity.surface = None

    app.layer_system.rendering_iteratable = MagicMock(
        return_value=[entity]
    )

    app._handle_bliting()

    app._screen.blit.assert_not_called()


def test_blit_draws_multiple_entities(app):
    first_surface = pygame.Surface((10, 10))
    second_surface = pygame.Surface((20, 20))

    first = MagicMock()
    first.surface = first_surface
    first.screen_position = pygame.Vector2(1, 2)

    second = MagicMock()
    second.surface = second_surface
    second.screen_position = pygame.Vector2(3, 4)

    app.layer_system.rendering_iteratable = MagicMock(
        return_value=[first, second]
    )

    app._handle_bliting()

    assert app._screen.blit.call_count == 2
    app._screen.blit.assert_any_call(
        first_surface,
        pygame.Vector2(1, 2),
    )
    app._screen.blit.assert_any_call(
        second_surface,
        pygame.Vector2(3, 4),
    )


def test_blit_returns_if_current_scene_is_none(app, monkeypatch):
    app._current_scene = None

    rendering_iteratable = MagicMock()
    monkeypatch.setattr(
        app.layer_system,
        "rendering_iteratable",
        rendering_iteratable,
    )

    app._handle_bliting()

    rendering_iteratable.assert_not_called()
    app._screen.blit.assert_not_called()


def test_rendering_flips_display(app, monkeypatch):
    flip = MagicMock()
    monkeypatch.setattr(pygame.display, "flip", flip)

    app._handle_rendering()

    flip.assert_called_once_with()


# Time

def test_handle_time_uses_configured_fps(app):
    app._clock.tick.return_value = 16

    app._handle_time()

    app._clock.tick.assert_called_once_with(60)
    assert app.delta_time == pytest.approx(0.016)


def test_get_fps_returns_clock_value(app):
    app._clock.get_fps.return_value = 59.5

    assert app.get_fps() == 59.5


# Entity removal

def test_remove_entity_schedules_removal(app):
    entity = Entity()
    app._current_scene = [entity]

    app.remove_entity(entity)

    assert entity in app._current_scene
    assert app._entities_to_remove == [entity]


def test_remove_entity_does_not_queue_duplicates(app):
    entity = Entity()
    app._current_scene = [entity]

    app.remove_entity(entity)
    app.remove_entity(entity)

    assert app._entities_to_remove == [entity]


def test_remove_entity_raises_if_not_in_scene(app):
    entity = Entity()

    with pytest.raises(ValueError, match="Entity not found in scene"):
        app.remove_entity(entity)


def test_prepare_next_frame_removes_queued_entity(app, monkeypatch):
    entity = Entity()
    app._current_scene = [entity]
    app._entities_to_remove = [entity]

    clear_hierarchy = MagicMock()
    remove_callbacks = MagicMock()
    tag_remove = MagicMock()
    layer_remove = MagicMock()

    monkeypatch.setattr(entity, "clear_hirachy", clear_hierarchy)
    monkeypatch.setattr(entity, "remove_all_callbacks", remove_callbacks)
    monkeypatch.setattr(app.tag_system, "remove_entity", tag_remove)
    monkeypatch.setattr(app.layer_system, "remove_entity", layer_remove)

    app._prepare_next_frame()

    assert entity not in app._current_scene
    assert app._entities_to_remove == []

    clear_hierarchy.assert_called_once_with()
    tag_remove.assert_called_once_with(entity)
    layer_remove.assert_called_once_with(entity)
    remove_callbacks.assert_called_once_with()


def test_prepare_next_frame_ignores_already_absent_entity(app):
    entity = Entity()
    app._current_scene = []
    app._entities_to_remove = [entity]

    app._prepare_next_frame()

    assert app._entities_to_remove == []


def test_prepare_next_frame_clears_removal_queue(app, monkeypatch):
    first = Entity()
    second = Entity()

    app._current_scene = [first, second]
    app._entities_to_remove = [first, second]

    monkeypatch.setattr(app.tag_system, "remove_entity", MagicMock())
    monkeypatch.setattr(app.layer_system, "remove_entity", MagicMock())

    app._prepare_next_frame()

    assert app._current_scene == []
    assert app._entities_to_remove == []


# Application control

def test_quit_application_stops_running(app):
    app._running = True

    app.quit_application()

    assert app._running is False


# Input handling

def test_handle_input_stores_states(app, monkeypatch):
    events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)]

    monkeypatch.setattr(pygame.event, "get", lambda: events)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: "pressed")
    monkeypatch.setattr(pygame.key, "get_just_pressed", lambda: "just_pressed")
    monkeypatch.setattr(pygame.key, "get_just_released", lambda: "just_released")
    monkeypatch.setattr(pygame.mouse, "get_pressed", lambda: (True, False, False))
    monkeypatch.setattr(
        pygame.mouse,
        "get_just_pressed",
        lambda: (True, False, False, False, False),
    )
    monkeypatch.setattr(
        pygame.mouse,
        "get_just_released",
        lambda: (False, True, False, False, False),
    )
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (100, 200))

    app._handle_input()

    assert app.events == events
    assert app.pressed_keys == "pressed"
    assert app.just_pressed_keys == "just_pressed"
    assert app.just_released_keys == "just_released"
    assert app.pressed_mouse_buttons == (True, False, False)
    assert app.just_pressed_mouse_buttons == (True, False, False, False, False)
    assert app.just_released_mouse_buttons == (False, True, False, False, False)
    assert app.mouse_position == pygame.Vector2(100, 200)


def test_handle_input_quits_on_window_close(app, monkeypatch):
    events = [pygame.event.Event(pygame.QUIT)]

    monkeypatch.setattr(pygame.event, "get", lambda: events)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: ())
    monkeypatch.setattr(pygame.key, "get_just_pressed", lambda: ())
    monkeypatch.setattr(pygame.key, "get_just_released", lambda: ())
    monkeypatch.setattr(pygame.mouse, "get_pressed", lambda: (False, False, False))
    monkeypatch.setattr(
        pygame.mouse,
        "get_just_pressed",
        lambda: (False, False, False, False, False),
    )
    monkeypatch.setattr(
        pygame.mouse,
        "get_just_released",
        lambda: (False, False, False, False, False),
    )
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (0, 0))

    app._running = True
    app._handle_input()

    assert app._running is False


# Event system delegation

def test_add_event_delegates_to_event_system(app):
    app.event_system.add_event = MagicMock()

    app.add_event("test:event")

    app.event_system.add_event.assert_called_once_with(
        "test:event",
        None,
    )


def test_add_event_passes_entities_to_event_system(app):
    entities = [Entity()]
    app.event_system.add_event = MagicMock()

    app.add_event("test:event", entities)

    app.event_system.add_event.assert_called_once_with(
        "test:event",
        entities,
    )


def test_trigger_event_delegates_to_event_system(app):
    app.event_system.trigger_event = MagicMock()

    app.trigger_event("test:event", {"value": 42})

    app.event_system.trigger_event.assert_called_once_with(
        "test:event",
        {"value": 42},
    )


def test_remove_event_delegates_to_event_system(app):
    app.event_system.remove_event = MagicMock()

    app.remove_event("test:event")

    app.event_system.remove_event.assert_called_once_with("test:event")


# Main loop

def test_start_initializes_scene_and_quits(app, monkeypatch):
    initialized = []

    monkeypatch.setattr(
        app,
        "init_scene",
        lambda: initialized.append(True),
    )
    monkeypatch.setattr(app, "_handle_time", lambda: None)
    monkeypatch.setattr(app, "_handle_input", app.quit_application)

    quit_pygame = MagicMock()
    monkeypatch.setattr(pygame, "quit", quit_pygame)

    app.start()

    assert initialized == [True]
    assert app._running is False
    quit_pygame.assert_called_once_with()


def test_start_does_not_process_frame_after_quit(app, monkeypatch):
    monkeypatch.setattr(app, "_handle_time", lambda: None)
    monkeypatch.setattr(app, "_handle_input", app.quit_application)

    prepare_frame = MagicMock()
    monkeypatch.setattr(app, "_prepare_next_frame", prepare_frame)

    monkeypatch.setattr(pygame, "quit", MagicMock())

    app.start()

    prepare_frame.assert_not_called()