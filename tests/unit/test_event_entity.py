import pygame
import pytest

from core.entity import Entity
from core.event_system import EventSystem


class FakeTagSystem:
    def remove_entity(self, entity):
        pass

    def add_entity_to_tag(self, tag, entity):
        pass

    def remove_entity_from_tag(self, tag, entity):
        pass


class FakeLayerSystem:
    def add_entity(self, entity, layer):
        pass

    def set_entity_layer(self, layer, entity):
        pass


class FakeApplication:
    def __init__(self):
        self.event_system = EventSystem()
        self.tag_system = FakeTagSystem()
        self.layer_system = FakeLayerSystem()
        self.camera_offset = pygame.Vector2()


def test_setup_registers_entity_callbacks():
    app = FakeApplication()
    entity = Entity()

    entity.add_callback("spawn", lambda: None)
    entity.add_callback("damage", lambda: None)

    entity.setup(app) # type: ignore

    assert entity in app.event_system._events["spawn"]
    assert entity in app.event_system._events["damage"]


def test_setup_without_callbacks_registers_no_events():
    app = FakeApplication()
    entity = Entity()

    entity.setup(app) # type: ignore

    assert app.event_system._events == {}


def test_callback_added_after_setup_to_existing_event():
    app = FakeApplication()
    entity = Entity()

    app.event_system.add_event("jump")
    entity.setup(app) # type: ignore

    entity.add_callback("jump", lambda: None)

    assert app.event_system._events["jump"] == [entity]


def test_callback_added_after_setup_to_unknown_event_is_kept_on_entity():
    app = FakeApplication()
    entity = Entity()
    entity.setup(app) # type: ignore

    callback = lambda: None
    entity.add_callback("unknown", callback)

    assert entity._event_map["unknown"] is callback
    assert "unknown" not in app.event_system._events


def test_overwrite_callback_after_setup():
    app = FakeApplication()
    entity = Entity()
    calls = []

    entity.add_callback("event", lambda: calls.append("old"))
    entity.setup(app) # type: ignore

    entity.overwrite_callback(
        "event",
        lambda: calls.append("new"),
    )

    app.event_system.trigger_event("event", None)

    assert calls == ["new"]
    assert app.event_system._events["event"] == [entity]


def test_remove_callback_after_setup():
    app = FakeApplication()
    entity = Entity()

    entity.add_callback("first", lambda: None)
    entity.add_callback("second", lambda: None)
    entity.setup(app) # type: ignore

    entity.remove_callback("first")

    assert entity not in app.event_system._events["first"]
    assert entity in app.event_system._events["second"]


def test_remove_all_callbacks_after_setup():
    app = FakeApplication()
    entity = Entity()

    entity.add_callback("first", lambda: None)
    entity.add_callback("second", lambda: None)
    entity.setup(app) # type: ignore

    entity.remove_all_callbacks()

    assert entity._event_map == {}
    assert entity not in app.event_system._events["first"]
    assert entity not in app.event_system._events["second"]


def test_callback_receives_event_data():
    app = FakeApplication()
    entity = Entity()
    received = []

    entity.add_callback("collect", received.append)
    entity.setup(app) # type: ignore

    app.event_system.trigger_event("collect", "payload")

    assert received == ["payload"]


def test_callback_can_be_triggered_after_update():
    app = FakeApplication()
    entity = Entity()
    calls = []

    entity.add_callback("event", lambda: calls.append("old"))
    entity.setup(app) # type: ignore

    entity.overwrite_callback(
        "event",
        lambda: calls.append("new"),
    )

    app.event_system.trigger_event("event", None)

    assert calls == ["new"]


def test_remove_and_readd_callback():
    app = FakeApplication()
    entity = Entity()

    entity.add_callback("event", lambda: None)
    entity.setup(app) # type: ignore

    entity.remove_callback("event")
    entity.add_callback("event", lambda: None)

    assert app.event_system._events["event"] == [entity]


def test_adding_duplicate_callback_raises():
    app = FakeApplication()
    entity = Entity()

    entity.add_callback("event", lambda: None)
    entity.setup(app) # type: ignore

    with pytest.raises(ValueError, match="Callback already added"):
        entity.add_callback("event", lambda: None)


def test_overwriting_unknown_callback_raises():
    app = FakeApplication()
    entity = Entity()
    entity.setup(app) # type: ignore

    with pytest.raises(ValueError, match="Callback not found"):
        entity.overwrite_callback("missing", lambda: None)


def test_removing_unknown_callback_raises():
    app = FakeApplication()
    entity = Entity()
    entity.setup(app) # type: ignore

    with pytest.raises(ValueError, match="Callback not found"):
        entity.remove_callback("missing")