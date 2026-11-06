
import pytest
from unittest.mock import Mock, MagicMock

from core.entity import Entity
from core.event_system import EventSystem


@pytest.fixture
def app():
    application = MagicMock()

    application.event_system = EventSystem()

    return application


@pytest.fixture
def entity():
    return Entity()


@pytest.fixture
def initialized_entity(entity, app):
    entity.setup(app)
    return entity


@pytest.fixture
def registered_entity(app, entity):
    app.event_system.add_event("collision")
    entity.add_callback("collision", Mock())
    entity.setup(app)

    app.event_system.update_entity(
        entity,
        list(entity._event_map.keys())
    )

    return entity


# ==============================================
# CALLBACK REGISTRATION
# ==============================================

def test_add_callback(entity):
    callback = Mock()

    entity.add_callback("collision", callback)

    assert entity._event_map["collision"] is callback


def test_add_duplicate_callback(entity):
    entity.add_callback("collision", Mock())

    with pytest.raises(ValueError, match="Callback already added"):
        entity.add_callback("collision", Mock())


def test_add_callback_after_initialization(app, entity):
    app.event_system.add_event("collision")

    entity.setup(app)

    callback = Mock()
    entity.add_callback("collision", callback)

    assert entity in app.event_system._events["collision"]


def test_add_callback_before_initialization(app, entity):
    app.event_system.add_event("collision")

    callback = Mock()
    entity.add_callback("collision", callback)

    entity.setup(app)

    assert entity in app.event_system._events["collision"]


# ==============================================
# CALLBACK OVERWRITING
# ==============================================

def test_overwrite_callback(entity):
    old_callback = Mock()
    new_callback = Mock()

    entity.add_callback("collision", old_callback)
    entity.overwrite_callback("collision", new_callback)

    assert entity._event_map["collision"] is new_callback


def test_overwrite_nonexistent_callback(entity):
    with pytest.raises(ValueError, match="Callback not found"):
        entity.overwrite_callback("collision", Mock())


def test_overwrite_callback_after_initialization(app, entity):
    app.event_system.add_event("collision")

    entity.add_callback("collision", Mock())
    entity.setup(app)

    new_callback = Mock()

    entity.overwrite_callback("collision", new_callback)

    app.event_system.trigger_event("collision", {})

    new_callback.assert_called_once()


# ==============================================
# CALLBACK REMOVAL
# ==============================================

def test_remove_callback(entity):
    entity.add_callback("collision", Mock())

    entity.remove_callback("collision")

    assert "collision" not in entity._event_map


def test_remove_nonexistent_callback(entity):
    with pytest.raises(ValueError, match="Callback not found"):
        entity.remove_callback("collision")


def test_remove_callback_after_initialization(app, entity):
    app.event_system.add_event("collision")

    entity.add_callback("collision", Mock())
    entity.setup(app)

    entity.remove_callback("collision")

    assert entity not in app.event_system._events["collision"]


def test_remove_all_callbacks(entity):
    entity.add_callback("collision", Mock())
    entity.add_callback("damage", Mock())

    entity.remove_all_callbacks()

    assert entity._event_map == {}


def test_remove_all_callbacks_after_initialization(app, entity):
    app.event_system.add_event("collision")
    app.event_system.add_event("damage")

    entity.add_callback("collision", Mock())
    entity.add_callback("damage", Mock())

    entity.setup(app)

    entity.remove_all_callbacks()

    assert entity._event_map == {}
    assert entity not in app.event_system._events["collision"]
    assert entity not in app.event_system._events["damage"]


# ==============================================
# CALLBACK EXECUTION
# ==============================================

def test_entity_callback_receives_event_data(app, entity):
    app.event_system.add_event("collision")

    callback = Mock()
    entity.add_callback("collision", callback)

    entity.setup(app)

    app.event_system.trigger_event(
        "collision",
        {"damage": 20}
    )

    callback.assert_called_once_with({"damage": 20})


def test_entity_callback_not_called_after_removal(app, entity):
    app.event_system.add_event("collision")

    callback = Mock()
    entity.add_callback("collision", callback)

    entity.setup(app)
    entity.remove_callback("collision")

    app.event_system.trigger_event("collision", {})

    callback.assert_not_called()


def test_overwritten_callback_replaces_old_callback(app, entity):
    app.event_system.add_event("collision")

    old_callback = Mock()
    new_callback = Mock()

    entity.add_callback("collision", old_callback)
    entity.setup(app)

    entity.overwrite_callback("collision", new_callback)

    app.event_system.trigger_event("collision", {})

    old_callback.assert_not_called()
    new_callback.assert_called_once()


# ==============================================
# INITIALIZATION
# ==============================================

def test_setup_initializes_entity(app, entity):
    entity.setup(app)

    assert entity._initialized is True
    assert entity.app is app


def test_setup_twice_does_not_duplicate_registration(app, entity):
    app.event_system.add_event("collision")

    entity.add_callback("collision", Mock())

    entity.setup(app)
    entity.setup(app)

    assert app.event_system._events["collision"].count(entity) == 1
