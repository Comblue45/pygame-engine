import pygame
import pytest
from unittest.mock import MagicMock

from core.entity import Entity


@pytest.fixture
def surface():
    return pygame.Surface((100, 100))


# --- Initialization ---


def test_default_initialization():
    entity = Entity()

    assert entity.position == pygame.Vector2(0, 0)
    assert entity.parent is None
    assert entity.children == []
    assert entity.surface is None
    assert entity._initialized is False


def test_initialization_copies_position():
    position = pygame.Vector2(10, 20)

    entity = Entity(position=position)
    position.x = 99

    assert entity.position == pygame.Vector2(10, 20)


def test_initialization_with_surface(surface):
    entity = Entity(surface=surface)

    assert entity.surface is surface


def test_initialization_with_parent():
    parent = Entity()
    child = Entity(parent=parent)

    assert child.parent is parent
    assert child in parent.children


def test_initialization_with_children():
    first = Entity()
    second = Entity()
    parent = Entity(children=[first, second])

    assert parent.children == [first, second]
    assert first.parent is parent
    assert second.parent is parent


def test_initialization_with_position_parent_and_surface(surface):
    parent = Entity(position=pygame.Vector2(5, 5))
    position = pygame.Vector2(2, 3)

    child = Entity(position, parent, surface=surface)

    assert child.position == pygame.Vector2(2, 3)
    assert child.parent is parent
    assert child.surface is surface
    assert child.world_position == pygame.Vector2(7, 8)


def test_each_entity_gets_unique_id():
    first = Entity()
    second = Entity()

    assert first.id != second.id


# --- Surface ---


def test_surface_can_be_replaced(surface):
    entity = Entity(surface=surface)
    new_surface = pygame.Surface((20, 30))

    entity.surface = new_surface

    assert entity.surface is new_surface


def test_surface_can_be_removed(surface):
    entity = Entity(surface=surface)

    entity.surface = None

    assert entity.surface is None


# --- Parent-child relationships ---


def test_set_parent():
    parent = Entity()
    child = Entity()

    child.set_parent(parent)

    assert child.parent is parent
    assert child in parent.children


def test_set_parent_to_none():
    parent = Entity()
    child = Entity(parent=parent)

    child.set_parent(None)

    assert child.parent is None
    assert child not in parent.children


def test_reparenting_removes_child_from_old_parent():
    old_parent = Entity()
    new_parent = Entity()
    child = Entity(parent=old_parent)

    child.set_parent(new_parent)

    assert child.parent is new_parent
    assert child not in old_parent.children
    assert child in new_parent.children


def test_setting_same_parent_does_not_duplicate_child():
    parent = Entity()
    child = Entity(parent=parent)

    child.set_parent(parent)

    assert parent.children.count(child) == 1


def test_cannot_set_entity_as_its_own_parent():
    entity = Entity()

    with pytest.raises(ValueError, match="Entity can't be its own parent"):
        entity.set_parent(entity)


def test_add_child():
    parent = Entity()
    child = Entity()

    parent.add_child(child)

    assert child.parent is parent
    assert child in parent.children


def test_add_existing_child_does_not_duplicate_it():
    parent = Entity()
    child = Entity(parent=parent)

    parent.add_child(child)

    assert parent.children.count(child) == 1


def test_add_child_reparents_child():
    old_parent = Entity()
    new_parent = Entity()
    child = Entity(parent=old_parent)

    new_parent.add_child(child)

    assert child.parent is new_parent
    assert child not in old_parent.children
    assert child in new_parent.children


def test_cannot_add_entity_as_its_own_child():
    entity = Entity()

    with pytest.raises(ValueError, match="Entity can't be it's own child"):
        entity.add_child(entity)


def test_cannot_add_parent_as_child():
    parent = Entity()
    child = Entity(parent=parent)

    with pytest.raises(ValueError):
        child.add_child(parent)


def test_remove_child():
    parent = Entity()
    child = Entity(parent=parent)

    parent.remove_child(child)

    assert child.parent is None
    assert child not in parent.children


def test_remove_nonexistent_child_raises():
    parent = Entity()
    child = Entity()

    with pytest.raises(
        ValueError,
        match="Child not found in entity's children",
    ):
        parent.remove_child(child)


# --- World and screen positions ---


def test_root_world_position():
    entity = Entity(position=pygame.Vector2(10, 20))

    assert entity.world_position == pygame.Vector2(10, 20)


def test_child_world_position():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(position=pygame.Vector2(3, 4), parent=parent)

    assert child.world_position == pygame.Vector2(13, 24)


def test_nested_world_position():
    root = Entity(position=pygame.Vector2(10, 10))
    parent = Entity(position=pygame.Vector2(5, 5), parent=root)
    child = Entity(position=pygame.Vector2(2, 3), parent=parent)

    assert child.world_position == pygame.Vector2(17, 18)


def test_world_position_returns_copy_for_root():
    entity = Entity(position=pygame.Vector2(10, 20))

    world_position = entity.world_position
    world_position.x = 99

    assert entity.position == pygame.Vector2(10, 20)


def test_set_world_position_for_root():
    entity = Entity()
    world_position = pygame.Vector2(10, 20)

    entity.world_position = world_position
    world_position.x = 99

    assert entity.position == pygame.Vector2(10, 20)


def test_set_world_position_for_child():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(parent=parent)

    child.world_position = pygame.Vector2(15, 30)

    assert child.position == pygame.Vector2(5, 10)
    assert child.world_position == pygame.Vector2(15, 30)


def test_screen_position_matches_world_position():
    entity = Entity(position=pygame.Vector2(10, 20))

    assert entity.screen_position == entity.world_position


def test_setting_screen_position_updates_world_position():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(parent=parent)

    child.screen_position = pygame.Vector2(30, 50)

    assert child.world_position == pygame.Vector2(30, 50)
    assert child.position == pygame.Vector2(20, 30)


# --- Lifecycle ---


def test_setup_assigns_application():
    entity = Entity()
    application = MagicMock()

    entity.setup(application)

    assert entity.app is application
    assert entity._initialized is True


def test_setup_only_initializes_once():
    entity = Entity()
    first_app = MagicMock()
    second_app = MagicMock()

    entity.setup(first_app)
    entity.setup(second_app)

    assert entity.app is first_app
    assert entity._initialized is True


def test_ready_can_be_overridden():
    entity = Entity()
    entity.ready = MagicMock()

    entity.ready()

    entity.ready.assert_called_once_with()


def test_update_hooks_can_be_overridden():
    entity = Entity()
    entity.before_update = MagicMock()
    entity.update = MagicMock()
    entity.after_update = MagicMock()

    entity.before_update()
    entity.update()
    entity.after_update()

    entity.before_update.assert_called_once_with()
    entity.update.assert_called_once_with()
    entity.after_update.assert_called_once_with()


def test_destroy_requests_removal_from_application():
    entity = Entity()
    application = MagicMock()
    entity.setup(application)

    entity.destroy()

    application.remove_entity.assert_called_once_with(entity)


def test_destroy_before_setup_raises_attribute_error():
    entity = Entity()

    with pytest.raises(AttributeError):
        entity.destroy()
