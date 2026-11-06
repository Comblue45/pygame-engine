
import pytest
from unittest.mock import Mock

from core.entity import Entity
from core.event_system import EventSystem


@pytest.fixture
def event_system():
    return EventSystem()


@pytest.fixture
def entity():
    return Entity()


# ==============================================
# EVENT REGISTRATION
# ==============================================

def test_add_event(event_system):
    event_system.add_event("collision")

    assert "collision" in event_system._events
    assert event_system._events["collision"] == []


def test_add_event_with_entities(event_system, entity):
    event_system.add_event("collision", [entity])

    assert event_system._events["collision"] == [entity]


def test_add_duplicate_event(event_system):
    event_system.add_event("collision")

    with pytest.raises(ValueError, match="Event already added"):
        event_system.add_event("collision")


def test_remove_event(event_system):
    event_system.add_event("collision")

    event_system.remove_event("collision")

    assert "collision" not in event_system._events


def test_remove_nonexistent_event(event_system):
    with pytest.raises(ValueError, match="Event not found"):
        event_system.remove_event("collision")


# ==============================================
# ENTITY REGISTRATION
# ==============================================

def test_add_entity(event_system, entity):
    event_system.add_event("collision")
    entity._event_map["collision"] = Mock()

    event_system.add_entity(entity)

    assert entity in event_system._events["collision"]


def test_add_entity_to_nonexistent_event(event_system, entity):
    entity._event_map["collision"] = Mock()

    with pytest.raises(ValueError, match="Event not found"):
        event_system.add_entity(entity)


def test_add_entity_twice(event_system, entity):
    event_system.add_event("collision")
    entity._event_map["collision"] = Mock()

    event_system.add_entity(entity)

    with pytest.raises(ValueError, match="Entity already in event"):
        event_system.add_entity(entity)


def test_add_entity_without_callbacks(event_system, entity):
    event_system.add_entity(entity)

    assert all(
        entity not in entities
        for entities in event_system._events.values()
    )


def test_add_entity_with_multiple_callbacks(event_system, entity):
    event_system.add_event("collision")
    event_system.add_event("damage")

    entity._event_map["collision"] = Mock()
    entity._event_map["damage"] = Mock()

    event_system.add_entity(entity)

    assert entity in event_system._events["collision"]
    assert entity in event_system._events["damage"]


# ==============================================
# ENTITY UPDATING
# ==============================================

def test_update_entity(event_system, entity):
    event_system.add_event("collision")
    event_system.add_event("damage")

    entity._event_map["collision"] = Mock()
    event_system.add_entity(entity)

    entity._event_map.clear()
    entity._event_map["damage"] = Mock()

    event_system.update_entity(entity, ["damage"])

    assert entity not in event_system._events["collision"]
    assert entity in event_system._events["damage"]


def test_update_entity_with_multiple_events(event_system, entity):
    for event in ("collision", "damage", "death"):
        event_system.add_event(event)

    entity._event_map["collision"] = Mock()
    event_system.add_entity(entity)

    entity._event_map.clear()
    entity._event_map["damage"] = Mock()
    entity._event_map["death"] = Mock()

    event_system.update_entity(
        entity,
        ["damage", "death"]
    )

    assert entity not in event_system._events["collision"]
    assert entity in event_system._events["damage"]
    assert entity in event_system._events["death"]


def test_update_entity_with_no_events(event_system, entity):
    event_system.add_event("collision")

    entity._event_map["collision"] = Mock()
    event_system.add_entity(entity)

    entity._event_map.clear()

    event_system.update_entity(entity, [])

    assert entity not in event_system._events["collision"]


def test_update_entity_to_nonexistent_event(event_system, entity):
    event_system.add_event("collision")

    entity._event_map["collision"] = Mock()
    event_system.add_entity(entity)

    with pytest.raises(ValueError, match="Event not found"):
        event_system.update_entity(entity, ["damage"])

    # Failed validation must not change existing registrations.
    assert entity in event_system._events["collision"]


def test_update_entity_can_register_previously_unregistered_entity(
    event_system, entity
):
    event_system.add_event("collision")

    entity._event_map["collision"] = Mock()

    event_system.update_entity(entity, ["collision"])

    assert entity in event_system._events["collision"]


# ==============================================
# ENTITY REMOVAL
# ==============================================

def test_remove_entity(event_system, entity):
    event_system.add_event("collision")
    entity._event_map["collision"] = Mock()

    event_system.add_entity(entity)
    event_system.remove_entity("collision", entity)

    assert entity not in event_system._events["collision"]


def test_remove_entity_from_one_event(event_system, entity):
    event_system.add_event("collision")
    event_system.add_event("damage")

    entity._event_map["collision"] = Mock()
    entity._event_map["damage"] = Mock()

    event_system.add_entity(entity)
    event_system.remove_entity("collision", entity)

    assert entity not in event_system._events["collision"]
    assert entity in event_system._events["damage"]


def test_remove_entity_from_nonexistent_event(event_system, entity):
    with pytest.raises(ValueError, match="Event not found"):
        event_system.remove_entity("collision", entity)


def test_remove_unregistered_entity(event_system, entity):
    event_system.add_event("collision")

    with pytest.raises(ValueError, match="Entity not in event"):
        event_system.remove_entity("collision", entity)


# ==============================================
# EVENT TRIGGERING
# ==============================================

def test_trigger_event(event_system, entity):
    callback = Mock()

    event_system.add_event("collision")
    entity._event_map["collision"] = callback
    event_system.add_entity(entity)

    event_data = {"damage": 10}

    event_system.trigger_event("collision", event_data)

    callback.assert_called_once_with(event_data)


def test_trigger_event_without_data(event_system, entity):
    callback = Mock()

    event_system.add_event("collision")
    entity._event_map["collision"] = callback
    event_system.add_entity(entity)

    event_system.trigger_event("collision", None)

    callback.assert_called_once_with()


def test_trigger_event_multiple_entities(event_system):
    callback_1 = Mock()
    callback_2 = Mock()

    entity_1 = Entity()
    entity_2 = Entity()

    event_system.add_event("collision")

    entity_1._event_map["collision"] = callback_1
    entity_2._event_map["collision"] = callback_2

    event_system.add_entity(entity_1)
    event_system.add_entity(entity_2)

    event_data = {"position": (100, 200)}

    event_system.trigger_event("collision", event_data)

    callback_1.assert_called_once_with(event_data)
    callback_2.assert_called_once_with(event_data)


def test_trigger_event_without_entities(event_system):
    event_system.add_event("collision")

    event_system.trigger_event("collision", {})


def test_trigger_nonexistent_event(event_system):
    with pytest.raises(ValueError, match="Event not found"):
        event_system.trigger_event("collision", {})


def test_trigger_event_multiple_times(event_system, entity):
    callback = Mock()

    event_system.add_event("collision")
    entity._event_map["collision"] = callback

    event_system.add_entity(entity)

    event_system.trigger_event("collision", {"id": 1})
    event_system.trigger_event("collision", {"id": 2})

    assert callback.call_count == 2
