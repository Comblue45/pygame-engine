import pytest

from core.application import Application
from core.entity import Entity
from core.event_system import EventSystem


def create_application():
    # Verhindert, dass beim Testen ein Pygame-Fenster geöffnet wird.
    app = Application.__new__(Application)
    app.event_system = EventSystem()
    return app


def test_application_has_event_system():
    app = create_application()

    assert isinstance(app.event_system, EventSystem)


def test_add_event():
    app = create_application()

    app.add_event("start")

    assert "start" in app.event_system._events


def test_add_event_with_entities():
    app = create_application()
    entities = [Entity()]

    app.add_event("start", entities)

    assert app.event_system._events["start"] is entities


def test_trigger_event():
    app = create_application()
    entity = Entity()
    received = []

    entity.add_callback("score", received.append)
    app.event_system.add_entity(entity)

    app.trigger_event("score", 42)

    assert received == [42]


def test_trigger_event_without_data():
    app = create_application()
    entity = Entity()
    received = []

    entity.add_callback(
        "start",
        lambda: received.append("called"),
    )
    app.event_system.add_entity(entity)

    app.trigger_event("start", None)

    assert received == ["called"]


def test_trigger_unknown_event_raises():
    app = create_application()

    with pytest.raises(ValueError, match="Event not found"):
        app.trigger_event("missing", None)


def test_remove_event():
    app = create_application()
    app.add_event("start")

    app.remove_event("start")

    assert "start" not in app.event_system._events


def test_remove_unknown_event_raises():
    app = create_application()

    with pytest.raises(ValueError, match="Event not found"):
        app.remove_event("missing")