
from unittest.mock import Mock, call

import pygame
import pytest

from core.entity import Entity


@pytest.fixture
def entity():
    return Entity()


@pytest.fixture
def app():
    application = Mock()
    application.tag_system = Mock()
    return application


@pytest.fixture
def initialized_entity(entity, app):
    entity.setup(app)
    return entity


# -------------------------------------------------------------------
# Initialization
# -------------------------------------------------------------------

def test_default_values(entity):
    assert entity.position == pygame.Vector2(0, 0)
    assert entity.parent is None
    assert entity.children == []
    assert entity.surface is None
    assert entity.tags == set()
    assert entity._initialized is False


def test_position_is_copied():
    position = pygame.Vector2(10, 20)
    entity = Entity(position=position)

    entity.position.x = 99

    assert position == pygame.Vector2(10, 20)


def test_position_defaults_to_zero():
    entity = Entity()

    assert entity.position == pygame.Vector2(0, 0)


def test_surface_is_stored():
    surface = pygame.Surface((10, 20))
    entity = Entity(surface=surface)

    assert entity.surface is surface


def test_tags_are_initialized_from_input():
    tags = {"enemy", "flying"}
    entity = Entity(tags=tags)

    assert entity._tags is tags
    assert entity.tags == {"enemy", "flying"}


def test_empty_tags_are_initialized():
    entity = Entity(tags=set())

    assert entity._tags == set()
    assert entity.tags == set()


def test_none_tags_create_empty_set():
    entity = Entity(tags=None)

    assert entity._tags == set()


def test_each_entity_gets_a_unique_id():
    first = Entity()
    second = Entity()

    assert first.id != second.id


# -------------------------------------------------------------------
# Parent-child relationships
# -------------------------------------------------------------------

def test_parent_is_assigned():
    parent = Entity()
    child = Entity(parent=parent)

    assert child.parent is parent
    assert child in parent.children


def test_children_constructor_argument():
    first = Entity()
    second = Entity()
    parent = Entity(children=[first, second])

    assert parent.children == [first, second]
    assert first.parent is parent
    assert second.parent is parent


def test_empty_children_argument():
    parent = Entity(children=[])

    assert parent.children == []


def test_set_parent_to_none():
    parent = Entity()
    child = Entity(parent=parent)

    child.set_parent(None)

    assert child.parent is None
    assert child not in parent.children


def test_reparent_entity():
    first_parent = Entity()
    second_parent = Entity()
    child = Entity(parent=first_parent)

    child.set_parent(second_parent)

    assert child.parent is second_parent
    assert child not in first_parent.children
    assert child in second_parent.children


def test_setting_same_parent_does_nothing():
    parent = Entity()
    child = Entity(parent=parent)

    child.set_parent(parent)

    assert parent.children == [child]


def test_entity_cannot_parent_itself():
    entity = Entity()

    with pytest.raises(ValueError, match="own parent"):
        entity.set_parent(entity)


def test_entity_cannot_add_itself_as_child():
    entity = Entity()

    with pytest.raises(ValueError, match="own child"):
        entity.add_child(entity)


def test_parent_cannot_be_added_as_its_own_child():
    parent = Entity()
    child = Entity(parent=parent)

    with pytest.raises(ValueError, match="child and parent"):
        child.add_child(parent)


def test_add_existing_child_does_nothing():
    parent = Entity()
    child = Entity()

    parent.add_child(child)
    parent.add_child(child)

    assert parent.children == [child]


def test_remove_child():
    parent = Entity()
    child = Entity(parent=parent)

    parent.remove_child(child)

    assert child.parent is None
    assert child not in parent.children


def test_remove_nonexistent_child_raises():
    parent = Entity()
    child = Entity()

    with pytest.raises(ValueError, match="Child not found"):
        parent.remove_child(child)


def test_reparenting_preserves_other_children():
    first_parent = Entity()
    second_parent = Entity()
    child_a = Entity(parent=first_parent)
    child_b = Entity(parent=first_parent)

    child_a.set_parent(second_parent)

    assert first_parent.children == [child_b]
    assert second_parent.children == [child_a]


# -------------------------------------------------------------------
# World and screen positions
# -------------------------------------------------------------------

def test_world_position_without_parent():
    entity = Entity(position=pygame.Vector2(10, 20))

    assert entity.world_position == pygame.Vector2(10, 20)


def test_world_position_with_parent():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(
        position=pygame.Vector2(3, 4),
        parent=parent,
    )

    assert child.world_position == pygame.Vector2(13, 24)


def test_world_position_with_nested_parents():
    root = Entity(position=pygame.Vector2(10, 10))
    parent = Entity(position=pygame.Vector2(5, 5), parent=root)
    child = Entity(position=pygame.Vector2(2, 3), parent=parent)

    assert child.world_position == pygame.Vector2(17, 18)


def test_world_position_getter_returns_independent_vector():
    entity = Entity(position=pygame.Vector2(10, 20))

    world_position = entity.world_position
    world_position.x = 999

    assert entity.world_position == pygame.Vector2(10, 20)


def test_world_position_setter_without_parent():
    entity = Entity()
    position = pygame.Vector2(10, 20)

    entity.world_position = position
    position.x = 99

    assert entity.position == pygame.Vector2(10, 20)


def test_world_position_setter_with_parent():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(parent=parent)

    child.world_position = pygame.Vector2(15, 27)

    assert child.position == pygame.Vector2(5, 7)
    assert child.world_position == pygame.Vector2(15, 27)


def test_world_position_changes_when_parent_moves():
    parent = Entity(position=pygame.Vector2(10, 10))
    child = Entity(
        position=pygame.Vector2(2, 3),
        parent=parent,
    )

    parent.position = pygame.Vector2(20, 20)

    assert child.world_position == pygame.Vector2(22, 23)


def test_screen_position_matches_world_position():
    entity = Entity(position=pygame.Vector2(4, 8))

    assert entity.screen_position == entity.world_position


def test_screen_position_setter():
    entity = Entity()
    entity.screen_position = pygame.Vector2(12, 15)

    assert entity.world_position == pygame.Vector2(12, 15)


# -------------------------------------------------------------------
# Lifecycle
# -------------------------------------------------------------------

def test_setup_initializes_entity(entity, app):
    entity.setup(app)

    assert entity._initialized is True
    assert entity.app is app


def test_setup_only_initializes_once(entity):
    first_app = Mock()
    second_app = Mock()

    entity.setup(first_app)
    entity.setup(second_app)

    assert entity.app is first_app


def test_setup_does_not_reinitialize(entity):
    app = Mock()

    entity.setup(app)
    entity._initialized = True
    entity.setup(app)

    assert entity.app is app


def test_lifecycle_hooks_can_be_overridden(initialized_entity):
    calls = []

    initialized_entity.ready = lambda: calls.append("ready")
    initialized_entity.before_update = lambda: calls.append("before")
    initialized_entity.update = lambda: calls.append("update")
    initialized_entity.after_update = lambda: calls.append("after")

    initialized_entity.ready()
    initialized_entity.before_update()
    initialized_entity.update()
    initialized_entity.after_update()

    assert calls == ["ready", "before", "update", "after"]


def test_default_lifecycle_hooks_do_not_raise(entity):
    entity.ready()
    entity.before_update()
    entity.update()
    entity.after_update()


def test_destroy_requests_entity_removal(initialized_entity, app):
    initialized_entity.destroy()

    app.remove_entity.assert_called_once_with(initialized_entity)


def test_destroy_before_setup_raises():
    entity = Entity()

    with pytest.raises(AttributeError):
        entity.destroy()


# -------------------------------------------------------------------
# Tags: getter and setter
# -------------------------------------------------------------------

def test_tags_getter_returns_stored_tags(entity):
    entity._tags = {"enemy", "flying"}

    assert entity.tags == {"enemy", "flying"}


def test_tags_getter_returns_a_copy(entity):
    entity._tags = {"enemy", "flying"}

    tags = entity.tags
    tags.add("boss")

    assert entity.tags == {"enemy", "flying"}
    assert "boss" not in entity._tags


def test_modifying_returned_tags_does_not_change_internal_tags(entity):
    entity._tags = {"enemy"}

    entity.tags.remove("enemy")

    assert entity._tags == {"enemy"}


def test_tags_setter_stores_tags(initialized_entity):
    tags = {"enemy", "boss"}

    initialized_entity.tags = tags

    assert initialized_entity._tags is tags
    assert initialized_entity.tags == tags


def test_tags_setter_replaces_existing_tags(initialized_entity):
    initialized_entity._tags = {"old"}

    initialized_entity.tags = {"new"}

    assert initialized_entity._tags == {"new"}


def test_tags_setter_updates_tag_system(initialized_entity, app):
    initialized_entity._tags = {"old"}

    initialized_entity.tags = {"enemy", "boss"}

    app.tag_system.remove_entity.assert_called_once_with(initialized_entity)
    app.tag_system.add_entity_to_tag.assert_has_calls(
        [
            call("enemy", initialized_entity),
            call("boss", initialized_entity),
        ],
        any_order=True,
    )


def test_tags_setter_with_empty_set(initialized_entity, app):
    initialized_entity._tags = {"old"}

    initialized_entity.tags = set()

    assert initialized_entity._tags == set()
    app.tag_system.remove_entity.assert_called_once_with(initialized_entity)
    app.tag_system.add_entity_to_tag.assert_not_called()


def test_tags_setter_with_same_tags_refreshes_tag_system(
    initialized_entity, app
):
    initialized_entity._tags = {"enemy"}

    initialized_entity.tags = {"enemy"}

    app.tag_system.remove_entity.assert_called_once_with(initialized_entity)
    app.tag_system.add_entity_to_tag.assert_called_once_with(
        "enemy", initialized_entity
    )


# -------------------------------------------------------------------
# Tags: adding
# -------------------------------------------------------------------

def test_add_tag_updates_internal_set(initialized_entity, app):
    initialized_entity.add_tag("enemy")

    assert initialized_entity._tags == {"enemy"}
    app.tag_system.add_entity_to_tag.assert_called_once_with(
        "enemy", initialized_entity
    )


def test_add_multiple_tags(initialized_entity, app):
    initialized_entity.add_tag("enemy")
    initialized_entity.add_tag("flying")

    assert initialized_entity._tags == {"enemy", "flying"}
    assert app.tag_system.add_entity_to_tag.call_args_list == [
        call("enemy", initialized_entity),
        call("flying", initialized_entity),
    ]


def test_add_existing_tag_raises(initialized_entity, app):
    initialized_entity.add_tag("enemy")

    with pytest.raises(ValueError, match="already added"):
        initialized_entity.add_tag("enemy")

    assert initialized_entity._tags == {"enemy"}
    assert app.tag_system.add_entity_to_tag.call_count == 1


def test_add_existing_tag_does_not_update_tag_system_again(
    initialized_entity, app
):
    initialized_entity.add_tag("enemy")

    with pytest.raises(ValueError):
        initialized_entity.add_tag("enemy")

    app.tag_system.add_entity_to_tag.assert_called_once_with(
        "enemy", initialized_entity
    )


# -------------------------------------------------------------------
# Tags: removing
# -------------------------------------------------------------------

def test_remove_tag_updates_internal_set(initialized_entity, app):
    initialized_entity._tags = {"enemy"}

    initialized_entity.remove_tag("enemy")

    assert initialized_entity._tags == set()
    app.tag_system.remove_entity_from_tag.assert_called_once_with(
        "enemy", initialized_entity
    )


def test_remove_one_tag_preserves_other_tags(initialized_entity, app):
    initialized_entity._tags = {"enemy", "flying"}

    initialized_entity.remove_tag("enemy")

    assert initialized_entity._tags == {"flying"}
    app.tag_system.remove_entity_from_tag.assert_called_once_with(
        "enemy", initialized_entity
    )


def test_remove_missing_tag_raises(initialized_entity, app):
    with pytest.raises(ValueError, match="Tag not found"):
        initialized_entity.remove_tag("enemy")

    app.tag_system.remove_entity_from_tag.assert_not_called()


def test_remove_tag_is_case_sensitive(initialized_entity, app):
    initialized_entity._tags = {"Enemy"}

    with pytest.raises(ValueError, match="Tag not found"):
        initialized_entity.remove_tag("enemy")


def test_remove_tag_does_not_call_tag_system_if_missing(
    initialized_entity, app
):
    initialized_entity._tags = {"Enemy"}

    with pytest.raises(ValueError):
        initialized_entity.remove_tag("enemy")

    app.tag_system.remove_entity_from_tag.assert_not_called()


# -------------------------------------------------------------------
# Tags: synchronization
# -------------------------------------------------------------------

def test_update_tags_removes_entity_then_adds_current_tags(
    initialized_entity, app
):
    initialized_entity._tags = {"enemy", "flying"}

    initialized_entity._update_tags()

    app.tag_system.remove_entity.assert_called_once_with(initialized_entity)
    app.tag_system.add_entity_to_tag.assert_has_calls(
        [
            call("enemy", initialized_entity),
            call("flying", initialized_entity),
        ],
        any_order=True,
    )


def test_update_tags_with_empty_set(initialized_entity, app):
    initialized_entity._tags = set()

    initialized_entity._update_tags()

    app.tag_system.remove_entity.assert_called_once_with(initialized_entity)
    app.tag_system.add_entity_to_tag.assert_not_called()


def test_update_tags_does_not_modify_internal_tags(
    initialized_entity, app
):
    initialized_entity._tags = {"enemy", "flying"}

    initialized_entity._update_tags()

    assert initialized_entity._tags == {"enemy", "flying"}


# -------------------------------------------------------------------
# Tags: application setup requirements
# -------------------------------------------------------------------

def test_add_tag_before_setup_raises():
    entity = Entity()

    with pytest.raises(AttributeError):
        entity.add_tag("enemy")


def test_remove_tag_before_setup_raises():
    entity = Entity(tags={"enemy"})

    with pytest.raises(AttributeError):
        entity.remove_tag("enemy")


def test_setting_tags_before_setup_raises():
    entity = Entity()

    with pytest.raises(AttributeError):
        entity.tags = {"enemy"}
