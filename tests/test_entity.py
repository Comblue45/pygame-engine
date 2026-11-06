
from __future__ import annotations

from unittest.mock import Mock

import pygame
import pytest

from core.entity import Entity


@pytest.fixture
def entity() -> Entity:
	return Entity()


@pytest.fixture
def mock_app() -> Mock:
	app = Mock()
	app.tag_system = Mock()
	return app


# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------

def test_initialization_defaults() -> None:
	entity = Entity()

	assert entity.position == pygame.Vector2(0, 0)
	assert entity.parent is None
	assert entity.children == []
	assert entity.surface is None
	assert entity.tags == set()
	assert entity._initialized is False


def test_initialization_with_values() -> None:
	position = pygame.Vector2(10, 20)
	surface = pygame.Surface((100, 100))
	tags = {"player", "enemy"}

	entity = Entity(position=position, surface=surface, tags=tags)

	assert entity.position == position
	assert entity.position is not position
	assert entity.surface is surface
	assert entity.tags == tags


def test_initialization_copies_position() -> None:
	position = pygame.Vector2(10, 20)
	entity = Entity(position=position)

	position.x = 50

	assert entity.position == pygame.Vector2(10, 20)


def test_initialization_with_parent() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	assert child.parent is parent
	assert child in parent.children


def test_initialization_with_children() -> None:
	child1 = Entity()
	child2 = Entity()

	parent = Entity(children=[child1, child2])

	assert parent.children == [child1, child2]
	assert child1.parent is parent
	assert child2.parent is parent


# ---------------------------------------------------------------------------
# IDs
# ---------------------------------------------------------------------------

def test_entities_have_unique_ids() -> None:
	entity1 = Entity()
	entity2 = Entity()

	assert entity1.id != entity2.id


# ---------------------------------------------------------------------------
# Parenting
# ---------------------------------------------------------------------------

def test_set_parent() -> None:
	parent = Entity()
	child = Entity()

	child.set_parent(parent)

	assert child.parent is parent
	assert child in parent.children


def test_set_parent_none() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	child.set_parent(None)

	assert child.parent is None
	assert child not in parent.children


def test_set_parent_same_parent_does_nothing() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	child.set_parent(parent)

	assert child.parent is parent
	assert parent.children.count(child) == 1


def test_set_parent_changes_parent() -> None:
	parent1 = Entity()
	parent2 = Entity()
	child = Entity(parent=parent1)

	child.set_parent(parent2)

	assert child.parent is parent2
	assert child not in parent1.children
	assert child in parent2.children


def test_set_parent_self_raises() -> None:
	entity = Entity()

	with pytest.raises(ValueError, match="own parent"):
		entity.set_parent(entity)


def test_set_parent_to_existing_child_raises() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	with pytest.raises(ValueError, match="child and parent"):
		parent.set_parent(child)


# ---------------------------------------------------------------------------
# Adding and removing children
# ---------------------------------------------------------------------------

def test_add_child() -> None:
	parent = Entity()
	child = Entity()

	parent.add_child(child)

	assert child.parent is parent
	assert child in parent.children


def test_add_existing_child_does_nothing() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	parent.add_child(child)

	assert parent.children.count(child) == 1


def test_add_self_as_child_raises() -> None:
	entity = Entity()

	with pytest.raises(ValueError, match="own child"):
		entity.add_child(entity)


def test_add_parent_as_child_raises() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	with pytest.raises(ValueError, match="child and parent"):
		child.add_child(parent)


def test_add_child_reparents_existing_child() -> None:
	parent1 = Entity()
	parent2 = Entity()
	child = Entity(parent=parent1)

	parent2.add_child(child)

	assert child.parent is parent2
	assert child not in parent1.children
	assert child in parent2.children


def test_remove_child() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	parent.remove_child(child)

	assert child.parent is None
	assert child not in parent.children


def test_remove_nonexistent_child_raises() -> None:
	parent = Entity()
	child = Entity()

	with pytest.raises(ValueError, match="Child not found"):
		parent.remove_child(child)


# ---------------------------------------------------------------------------
# World position
# ---------------------------------------------------------------------------

def test_world_position_without_parent() -> None:
	entity = Entity(position=pygame.Vector2(10, 20))

	assert entity.world_position == pygame.Vector2(10, 20)


def test_world_position_with_parent() -> None:
	parent = Entity(position=pygame.Vector2(10, 20))
	child = Entity(position=pygame.Vector2(5, 8), parent=parent)

	assert child.world_position == pygame.Vector2(15, 28)


def test_world_position_with_nested_parents() -> None:
	root = Entity(position=pygame.Vector2(10, 10))
	parent = Entity(position=pygame.Vector2(5, 5), parent=root)
	child = Entity(position=pygame.Vector2(2, 3), parent=parent)

	assert child.world_position == pygame.Vector2(17, 18)


def test_world_position_returns_copy() -> None:
	entity = Entity(position=pygame.Vector2(10, 20))

	position = entity.world_position
	position.x = 100

	assert entity.position == pygame.Vector2(10, 20)


def test_set_world_position_without_parent() -> None:
	entity = Entity()

	entity.world_position = pygame.Vector2(10, 20)

	assert entity.position == pygame.Vector2(10, 20)


def test_set_world_position_with_parent() -> None:
	parent = Entity(position=pygame.Vector2(10, 20))
	child = Entity(parent=parent)

	child.world_position = pygame.Vector2(30, 50)

	assert child.position == pygame.Vector2(20, 30)
	assert child.world_position == pygame.Vector2(30, 50)


# ---------------------------------------------------------------------------
# Screen position
# ---------------------------------------------------------------------------

def test_screen_position_equals_world_position() -> None:
	entity = Entity(position=pygame.Vector2(10, 20))

	assert entity.screen_position == entity.world_position


def test_set_screen_position() -> None:
	entity = Entity()

	entity.screen_position = pygame.Vector2(30, 40)

	assert entity.world_position == pygame.Vector2(30, 40)


def test_screen_position_with_parent() -> None:
	parent = Entity(position=pygame.Vector2(10, 20))
	child = Entity(parent=parent)

	child.screen_position = pygame.Vector2(30, 50)

	assert child.position == pygame.Vector2(20, 30)
	assert child.screen_position == pygame.Vector2(30, 50)


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

def test_setup(mock_app: Mock) -> None:
	entity = Entity(tags={"player"})

	entity.setup(mock_app)

	assert entity._initialized is True
	assert entity.app is mock_app
	mock_app.tag_system.remove_entity.assert_called_once_with(entity)
	mock_app.tag_system.add_entity_to_tag.assert_called_once_with(
		"player", entity
	)


def test_setup_only_initializes_once(mock_app: Mock) -> None:
	entity = Entity(tags={"player"})

	entity.setup(mock_app)
	entity.setup(Mock())

	assert entity.app is mock_app
	mock_app.tag_system.remove_entity.assert_called_once_with(entity)


def test_setup_without_tags(mock_app: Mock) -> None:
	entity = Entity()

	entity.setup(mock_app)

	assert entity._initialized is True
	mock_app.tag_system.remove_entity.assert_called_once_with(entity)
	mock_app.tag_system.add_entity_to_tag.assert_not_called()


def test_ready() -> None:
	entity = Entity()
	assert entity.ready() is None


def test_before_update() -> None:
	entity = Entity()
	assert entity.before_update() is None


def test_update() -> None:
	entity = Entity()
	assert entity.update() is None


def test_after_update() -> None:
	entity = Entity()
	assert entity.after_update() is None


def test_destroy(mock_app: Mock) -> None:
	entity = Entity()
	entity.app = mock_app

	entity.destroy()

	mock_app.remove_entity.assert_called_once_with(entity)


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------

def test_tags_returns_copy() -> None:
	entity = Entity(tags={"player"})

	tags = entity.tags
	tags.add("enemy")

	assert entity.tags == {"player"}


def test_set_tags_before_setup() -> None:
	entity = Entity()

	entity.tags = {"player", "enemy"}

	assert entity.tags == {"player", "enemy"}


def test_set_tags_after_setup(mock_app: Mock) -> None:
	entity = Entity(tags={"player"})
	entity.setup(mock_app)

	mock_app.tag_system.reset_mock()

	entity.tags = {"enemy", "npc"}

	mock_app.tag_system.remove_entity.assert_called_once_with(entity)
	assert mock_app.tag_system.add_entity_to_tag.call_count == 2

	added_tags = {
		call.args[0]
		for call in mock_app.tag_system.add_entity_to_tag.call_args_list
	}
	assert added_tags == {"enemy", "npc"}


def test_add_tag_before_setup() -> None:
	entity = Entity()

	entity.add_tag("player")

	assert "player" in entity.tags


def test_add_tag_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	entity.setup(mock_app)

	mock_app.tag_system.reset_mock()

	entity.add_tag("player")

	mock_app.tag_system.add_entity_to_tag.assert_called_once_with(
		"player", entity
	)


def test_add_existing_tag_raises() -> None:
	entity = Entity(tags={"player"})

	with pytest.raises(ValueError, match="already added"):
		entity.add_tag("player")


def test_remove_tag_before_setup() -> None:
	entity = Entity(tags={"player"})

	entity.remove_tag("player")

	assert "player" not in entity.tags


def test_remove_tag_after_setup(mock_app: Mock) -> None:
	entity = Entity(tags={"player"})
	entity.setup(mock_app)

	mock_app.tag_system.reset_mock()

	entity.remove_tag("player")

	assert "player" not in entity.tags
	mock_app.tag_system.remove_entity_from_tag.assert_called_once_with(
		"player", entity
	)


def test_remove_nonexistent_tag_raises() -> None:
	entity = Entity()

	with pytest.raises(ValueError, match="Tag not found"):
		entity.remove_tag("player")
