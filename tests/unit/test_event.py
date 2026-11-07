import pytest

from core.entity import Entity
from core.event_system import EventSystem


def test_add_event():
    system = EventSystem()

    system.add_event("jump")

    assert "jump" in system._events
    assert system._events["jump"] == []


def test_add_event_with_entity_list():
    system = EventSystem()
    entities = [Entity()]

    system.add_event("jump", entities)

    assert system._events["jump"] is entities


def test_add_duplicate_event_does_not_overwrite():
    system = EventSystem()
    entities = [Entity()]

    system.add_event("jump", entities)
    system.add_event("jump", [])

    assert system._events["jump"] is entities


def test_remove_event():
    system = EventSystem()
    system.add_event("jump")

    system.remove_event("jump")

    assert "jump" not in system._events


def test_remove_unknown_event_raises():
    system = EventSystem()

    with pytest.raises(ValueError, match="Event not found"):
        system.remove_event("missing")


def test_add_entity_registers_all_callbacks():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("jump", lambda: None)
    entity.add_callback("damage", lambda: None)

    system.add_entity(entity)

    assert system._events["jump"] == [entity]
    assert system._events["damage"] == [entity]


def test_add_entity_creates_missing_events():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("jump", lambda: None)

    system.add_entity(entity)

    assert "jump" in system._events
    assert entity in system._events["jump"]


def test_add_entity_twice_raises():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("jump", lambda: None)
    system.add_entity(entity)

    with pytest.raises(ValueError, match="Entity already in event"):
        system.add_entity(entity)


def test_update_entity_moves_registration():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("old", lambda: None)
    system.add_entity(entity)
    system.add_event("new")

    system.update_entity(entity, ["new"])

    assert entity not in system._events["old"]
    assert entity in system._events["new"]


def test_update_entity_with_empty_list_unregisters_entity():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("event", lambda: None)
    system.add_entity(entity)

    system.update_entity(entity, [])

    assert entity not in system._events["event"]


def test_update_entity_unknown_event_raises_without_changing_registration():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("existing", lambda: None)
    system.add_entity(entity)

    with pytest.raises(ValueError, match="Event not found"):
        system.update_entity(entity, ["missing"])

    assert entity in system._events["existing"]


def test_remove_entity_from_event():
    system = EventSystem()
    entity = Entity()

    entity.add_callback("jump", lambda: None)
    system.add_entity(entity)

    system.remove_entity("jump", entity)

    assert entity not in system._events["jump"]


def test_remove_entity_from_unknown_event_raises():
    system = EventSystem()

    with pytest.raises(ValueError, match="Event not found"):
        system.remove_entity("missing", Entity())


def test_remove_unregistered_entity_raises():
    system = EventSystem()
    system.add_event("jump")

    with pytest.raises(ValueError, match="Entity not in event"):
        system.remove_entity("jump", Entity())


def test_trigger_event_passes_data_to_callback():
    system = EventSystem()
    entity = Entity()
    received = []

    entity.add_callback("damage", received.append)
    system.add_entity(entity)

    system.trigger_event("damage", 42)

    assert received == [42]


def test_trigger_event_without_data_calls_callback_without_arguments():
    system = EventSystem()
    entity = Entity()
    received = []

    entity.add_callback("tick", lambda: received.append("called"))
    system.add_entity(entity)

    system.trigger_event("tick", None)

    assert received == ["called"]


def test_trigger_unknown_event_raises():
    system = EventSystem()

    with pytest.raises(ValueError, match="Event not found"):
        system.trigger_event("missing", None)


def test_trigger_event_uses_copy_of_entity_list():
    system = EventSystem()
    first = Entity()
    second = Entity()
    calls = []

    def first_callback():
        calls.append("first")
        system.remove_entity("event", second)

    first.add_callback("event", first_callback)
    second.add_callback("event", lambda: calls.append("second"))

    system.add_entity(first)
    system.add_entity(second)

    system.trigger_event("event", None)

    assert calls == ["first", "second"]
    assert second not in system._events["event"]