
import pytest
from unittest.mock import MagicMock

from core.event_system import EventSystem
from core.entity import Entity


@pytest.fixture
def event_system():
    return EventSystem()


@pytest.fixture
def entity():
    return Entity(event_name="TestEntity")


# Initialization

def test_init_creates_empty_events_dictionary(event_system):
    assert event_system._events == {}


# Add event

def test_add_event_creates_event(event_system):
    event_system.add_event("test_event")

    assert "test_event" in event_system._events
    assert event_system._events["test_event"] == []


def test_add_event_with_entities(event_system, entity):
    event_system.add_event("test_event", [entity])

    assert event_system._events["test_event"] == [entity]


def test_add_existing_event_does_nothing(event_system, entity):
    event_system.add_event("test_event", [entity])
    event_system.add_event("test_event")

    assert event_system._events["test_event"] == [entity]


# Remove event

def test_remove_event(event_system):
    event_system.add_event("test_event")
    event_system.remove_event("test_event")

    assert "test_event" not in event_system._events


def test_remove_unknown_event_raises_value_error(event_system):
    with pytest.raises(ValueError, match="Event not found"):
        event_system.remove_event("unknown")


# Add entity

def test_add_entity_registers_entity_for_callback_event(event_system, entity):
    entity._event_map["test_event"] = MagicMock()

    event_system.add_entity(entity)

    assert entity in event_system._events["test_event"]


def test_add_entity_registers_multiple_events(event_system, entity):
    entity._event_map["event_a"] = MagicMock()
    entity._event_map["event_b"] = MagicMock()

    event_system.add_entity(entity)

    assert entity in event_system._events["event_a"]
    assert entity in event_system._events["event_b"]


def test_add_entity_creates_missing_events(event_system, entity):
    entity._event_map["new_event"] = MagicMock()

    event_system.add_entity(entity)

    assert "new_event" in event_system._events


def test_add_entity_already_registered_raises_value_error(event_system, entity):
    entity._event_map["test_event"] = MagicMock()

    event_system.add_entity(entity)

    with pytest.raises(ValueError, match="Entity already in event"):
        event_system.add_entity(entity)


def test_add_entity_without_callbacks_does_nothing(event_system, entity):
    event_system.add_entity(entity)

    assert event_system._events == {}


# Update entity

def test_update_entity_registers_new_event(event_system, entity):
    event_system.add_event("event_a")
    event_system.add_event("event_b")

    event_system.update_entity(entity, ["event_a"])

    assert entity in event_system._events["event_a"]


def test_update_entity_removes_old_registration(event_system, entity):
    event_system.add_event("event_a", [entity])
    event_system.add_event("event_b")

    event_system.update_entity(entity, ["event_b"])

    assert entity not in event_system._events["event_a"]
    assert entity in event_system._events["event_b"]


def test_update_entity_removes_old_events_before_registering_new_ones(
    event_system,
    entity,
):
    event_system.add_event("event_a", [entity])
    event_system.add_event("event_b")
    event_system.add_event("event_c")

    event_system.update_entity(entity, ["event_b", "event_c"])

    assert entity not in event_system._events["event_a"]
    assert entity in event_system._events["event_b"]
    assert entity in event_system._events["event_c"]


def test_update_entity_with_empty_events_removes_all_registrations(
    event_system,
    entity,
):
    event_system.add_event("event_a", [entity])
    event_system.add_event("event_b", [entity])

    event_system.update_entity(entity, [])

    assert entity not in event_system._events["event_a"]
    assert entity not in event_system._events["event_b"]


def test_update_entity_unknown_event_is_ignored_without_changing_registration(
    event_system,
    entity,
):
    event_system.add_event("event_a", [entity])

    event_system.update_entity(entity, ["unknown"])

    assert entity in event_system._events["event_a"]
    assert "unknown" not in event_system._events


def test_update_entity_already_registered_is_idempotent(
    event_system,
    entity,
):
    event_system.add_event("event_a", [entity])

    event_system.update_entity(entity, ["event_a"])

    assert event_system._events["event_a"].count(entity) == 1


# Remove entity

def test_remove_entity_removes_registration(event_system, entity):
    event_system.add_event("test_event", [entity])

    event_system.remove_entity("test_event", entity)

    assert entity not in event_system._events["test_event"]


def test_remove_entity_unknown_event_raises_value_error(event_system, entity):
    with pytest.raises(ValueError, match="Event not found"):
        event_system.remove_entity("unknown", entity)


def test_remove_entity_not_registered_raises_value_error(event_system, entity):
    event_system.add_event("test_event")

    with pytest.raises(ValueError, match="Entity not in event"):
        event_system.remove_entity("test_event", entity)


# Trigger event

def test_trigger_event_calls_callback_without_event_data(event_system, entity):
    callback = MagicMock()
    entity._event_map["test_event"] = callback

    event_system.add_event("test_event", [entity])
    event_system.trigger_event("test_event", None)

    callback.assert_called_once_with()


def test_trigger_event_calls_callback_with_event_data(event_system, entity):
    callback = MagicMock()
    entity._event_map["test_event"] = callback

    event_system.add_event("test_event", [entity])
    event_system.trigger_event("test_event", "hello")

    callback.assert_called_once_with("hello")


def test_trigger_event_calls_all_registered_entities(event_system):
    entity_a = Entity()
    entity_b = Entity()

    callback_a = MagicMock()
    callback_b = MagicMock()

    entity_a._event_map["test_event"] = callback_a
    entity_b._event_map["test_event"] = callback_b

    event_system.add_event("test_event", [entity_a, entity_b])
    event_system.trigger_event("test_event", None)

    callback_a.assert_called_once_with()
    callback_b.assert_called_once_with()


def test_trigger_event_unknown_event_raises_value_error(
    event_system,
):
    with pytest.raises(ValueError, match="Event not found"):
        event_system.trigger_event("unknown", None)


def test_trigger_event_with_empty_event_does_nothing(event_system):
    event_system.add_event("test_event")

    event_system.trigger_event("test_event", None)


def test_trigger_event_uses_copy_of_entity_list(event_system):
    entity_a = Entity()
    entity_b = Entity()

    def callback_a():
        event_system.remove_entity("test_event", entity_b)

    callback_b = MagicMock()

    entity_a._event_map["test_event"] = callback_a
    entity_b._event_map["test_event"] = callback_b

    event_system.add_event("test_event", [entity_a, entity_b])

    event_system.trigger_event("test_event", None)

    # entity_b wird trotz Entfernung während des Durchlaufs
    # noch aufgerufen, da trigger_event eine Kopie verwendet.
    callback_b.assert_called_once_with()
