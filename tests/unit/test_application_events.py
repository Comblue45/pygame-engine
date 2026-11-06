
import pytest
import pygame

from unittest.mock import Mock

import core.application as application_module

from core.application import Application
from core.entity import Entity


@pytest.fixture
def app(monkeypatch):
    # Prevent Pygame from opening an actual window.
    monkeypatch.setattr(pygame, "init", Mock())
    monkeypatch.setattr(
        pygame.display,
        "set_mode",
        Mock(return_value=Mock())
    )
    monkeypatch.setattr(
        pygame.display,
        "set_caption",
        Mock()
    )

    clock = Mock()
    clock.tick.return_value = 16
    clock.get_fps.return_value = 60.0

    monkeypatch.setattr(
        pygame.time,
        "Clock",
        Mock(return_value=clock)
    )

    return Application()


@pytest.fixture
def scene_entity():
    return Entity()


# ==============================================
# APPLICATION EVENT API
# ==============================================

def test_application_add_event(app):
    app.add_event("collision")

    assert "collision" in app.event_system._events


def test_application_remove_event(app):
    app.add_event("collision")

    app.remove_event("collision")

    assert "collision" not in app.event_system._events


def test_application_remove_nonexistent_event(app):
    with pytest.raises(ValueError, match="Event not found"):
        app.remove_event("collision")


def test_application_trigger_nonexistent_event(app):
    with pytest.raises(ValueError, match="Event not found"):
        app.trigger_event("collision", {})


# ==============================================
# SCENE INITIALIZATION
# ==============================================

def test_scene_entity_registers_callbacks(app):
    app.add_event("collision")

    callback = Mock()
    entity = Entity()

    entity.add_callback("collision", callback)

    app._current_scene = [entity]
    app.init_scene()

    assert entity in app.event_system._events["collision"]


def test_scene_entity_receives_events(app):
    app.add_event("collision")

    callback = Mock()
    entity = Entity()

    entity.add_callback("collision", callback)

    app._current_scene = [entity]
    app.init_scene()

    event_data = {"damage": 10}

    app.trigger_event("collision", event_data)

    callback.assert_called_once_with(event_data)


def test_multiple_scene_entities_receive_events(app):
    app.add_event("collision")

    callback_1 = Mock()
    callback_2 = Mock()

    entity_1 = Entity()
    entity_2 = Entity()

    entity_1.add_callback("collision", callback_1)
    entity_2.add_callback("collision", callback_2)

    app._current_scene = [entity_1, entity_2]
    app.init_scene()

    app.trigger_event("collision", {"damage": 10})

    callback_1.assert_called_once_with({"damage": 10})
    callback_2.assert_called_once_with({"damage": 10})


# ==============================================
# RUNTIME CALLBACK MODIFICATION
# ==============================================

def test_add_callback_to_initialized_scene_entity(app):
    app.add_event("collision")

    entity = Entity()

    app._current_scene = [entity]
    app.init_scene()

    callback = Mock()
    entity.add_callback("collision", callback)

    app.trigger_event("collision", {})

    callback.assert_called_once()


def test_remove_callback_from_initialized_scene_entity(app):
    app.add_event("collision")

    callback = Mock()
    entity = Entity()

    entity.add_callback("collision", callback)

    app._current_scene = [entity]
    app.init_scene()

    entity.remove_callback("collision")

    app.trigger_event("collision", {})

    callback.assert_not_called()


def test_overwrite_callback_in_initialized_scene(app):
    app.add_event("collision")

    old_callback = Mock()
    new_callback = Mock()

    entity = Entity()
    entity.add_callback("collision", old_callback)

    app._current_scene = [entity]
    app.init_scene()

    entity.overwrite_callback("collision", new_callback)

    app.trigger_event("collision", {})

    old_callback.assert_not_called()
    new_callback.assert_called_once()


# ==============================================
# MULTIPLE EVENTS
# ==============================================

def test_entity_receives_only_registered_events(app):
    app.add_event("collision")
    app.add_event("damage")

    collision_callback = Mock()
    damage_callback = Mock()

    entity = Entity()

    entity.add_callback("collision", collision_callback)
    entity.add_callback("damage", damage_callback)

    app._current_scene = [entity]
    app.init_scene()

    app.trigger_event("collision", {"id": 1})

    collision_callback.assert_called_once_with({"id": 1})
    damage_callback.assert_not_called()


def test_remove_one_callback_preserves_other_events(app):
    app.add_event("collision")
    app.add_event("damage")

    collision_callback = Mock()
    damage_callback = Mock()

    entity = Entity()

    entity.add_callback("collision", collision_callback)
    entity.add_callback("damage", damage_callback)

    app._current_scene = [entity]
    app.init_scene()

    entity.remove_callback("collision")

    app.trigger_event("collision", {})
    app.trigger_event("damage", {})

    collision_callback.assert_not_called()
    damage_callback.assert_called_once()


def test_remove_all_callbacks_preserves_other_entities(app):
    app.add_event("collision")

    callback_1 = Mock()
    callback_2 = Mock()

    entity_1 = Entity()
    entity_2 = Entity()

    entity_1.add_callback("collision", callback_1)
    entity_2.add_callback("collision", callback_2)

    app._current_scene = [entity_1, entity_2]
    app.init_scene()

    entity_1.remove_all_callbacks()

    app.trigger_event("collision", {})

    callback_1.assert_not_called()
    callback_2.assert_called_once()


# ==============================================
# EVENT REMOVAL
# ==============================================

def test_removing_event_prevents_future_triggering(app):
    app.add_event("collision")

    callback = Mock()
    entity = Entity()

    entity.add_callback("collision", callback)

    app._current_scene = [entity]
    app.init_scene()

    app.remove_event("collision")

    with pytest.raises(ValueError, match="Event not found"):
        app.trigger_event("collision", {})

    callback.assert_not_called()
