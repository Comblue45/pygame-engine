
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
	app.layer_system = Mock()
	app.event_system = Mock()
	app.camera_offset = pygame.Vector2(0, 0)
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
	assert entity.box == (0, 0)
	assert entity.shape_offset == pygame.Vector2(0, 0)
	assert entity.tags == set()
	assert entity.layer == 0
	assert entity._initialized is False
	assert entity._on_ready == []
	assert entity._event_map == {}


def test_initialization_with_values() -> None:
	position = pygame.Vector2(10, 20)
	surface = pygame.Surface((100, 100))
	tags = {"player", "enemy"}
	shape_offset = pygame.Vector2(5, 8)

	entity = Entity(
		position=position,
		surface=surface,
		tags=tags,
		layer=2,
		box=(32, 48),
		shape_offset=shape_offset
	)

	assert entity.position == position
	assert entity.position is not position
	assert entity.surface is surface
	assert entity.tags == tags
	assert entity.layer == 2
	assert entity.box == (32, 48)
	assert entity.shape_offset == shape_offset


def test_initialization_copies_position() -> None:
	position = pygame.Vector2(10, 20)
	entity = Entity(position=position)

	position.x = 50

	assert entity.position == pygame.Vector2(10, 20)


def test_initialization_copies_shape_offset() -> None:
	shape_offset = pygame.Vector2(5, 8)
	entity = Entity(shape_offset=shape_offset)

	shape_offset.x = 50

	assert entity.shape_offset == pygame.Vector2(5, 8)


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


def test_clear_hirachy() -> None:
	parent = Entity()
	child1 = Entity(parent=parent)
	child2 = Entity(parent=parent)

	parent.clear_hirachy()

	assert parent.parent is None
	assert parent.children == []
	assert child1.parent is None
	assert child2.parent is None


def test_clear_hirachy_removes_parent() -> None:
	parent = Entity()
	child = Entity(parent=parent)

	entity = Entity(parent=child)

	child.clear_hirachy()

	assert child.parent is None
	assert entity.parent is None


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


def test_screen_position_after_setup(mock_app: Mock) -> None:
	entity = Entity(position=pygame.Vector2(10, 20))
	mock_app.camera_offset = pygame.Vector2(5, 8)

	entity.setup(mock_app)

	assert entity.screen_position == pygame.Vector2(5, 12)


def test_set_screen_position_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	mock_app.camera_offset = pygame.Vector2(5, 8)

	entity.setup(mock_app)
	entity.screen_position = pygame.Vector2(30, 40)

	assert entity.world_position == pygame.Vector2(35, 48)


# ---------------------------------------------------------------------------
# Lifecycle
# ---------------------------------------------------------------------------

def test_setup(mock_app: Mock) -> None:
	entity = Entity(tags={"player"})

	entity.setup(mock_app)

	assert entity._initialized is True
	assert entity.app is mock_app
	mock_app.layer_system.add_entity.assert_called_once_with(entity, 0)
	mock_app.tag_system.remove_entity.assert_called_once_with(entity)
	mock_app.tag_system.add_entity_to_tag.assert_called_once_with(
		"player", entity
	)
	mock_app.event_system.add_entity.assert_called_once_with(entity)


def test_setup_only_initializes_once(mock_app: Mock) -> None:
	entity = Entity(tags={"player"})

	entity.setup(mock_app)
	entity.setup(Mock())

	assert entity.app is mock_app
	mock_app.layer_system.add_entity.assert_called_once_with(entity, 0)
	mock_app.tag_system.remove_entity.assert_called_once_with(entity)
	mock_app.event_system.add_entity.assert_called_once_with(entity)


def test_setup_without_tags(mock_app: Mock) -> None:
	entity = Entity()

	entity.setup(mock_app)

	assert entity._initialized is True
	mock_app.tag_system.remove_entity.assert_called_once_with(entity)
	mock_app.tag_system.add_entity_to_tag.assert_not_called()
	mock_app.event_system.add_entity.assert_called_once_with(entity)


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


def test_internal_ready() -> None:
	entity = Entity()
	callback = Mock()
	entity._on_ready.append(callback)

	entity.internal_ready()

	callback.assert_called_once_with()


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


# ---------------------------------------------------------------------------
# Layers
# ---------------------------------------------------------------------------

def test_layer_default() -> None:
	entity = Entity()

	assert entity.layer == 0


def test_layer_initial_value() -> None:
	entity = Entity(layer=3)

	assert entity.layer == 3


def test_set_layer_before_setup() -> None:
	entity = Entity()

	entity.layer = 5

	assert entity.layer == 5


def test_set_layer_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	entity.setup(mock_app)

	entity.layer = 5

	assert entity.layer == 5
	mock_app.layer_system.set_entity_layer.assert_called_once_with(5, entity)


def test_set_layer_to_same_value_does_nothing(mock_app: Mock) -> None:
	entity = Entity(layer=3)
	entity.setup(mock_app)

	mock_app.layer_system.reset_mock()

	entity.layer = 3

	mock_app.layer_system.set_entity_layer.assert_not_called()


# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------

def test_add_callback_before_setup() -> None:
	entity = Entity()
	callback = Mock()

	entity.add_callback("collision", callback)

	assert entity._event_map["collision"] is callback


def test_add_callback_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	entity.setup(mock_app)

	callback = Mock()
	entity.add_callback("collision", callback)

	assert entity._event_map["collision"] is callback
	mock_app.event_system.update_entity.assert_called_once_with(
		entity, ["collision"]
	)


def test_add_existing_callback_raises() -> None:
	entity = Entity()

	entity.add_callback("collision", Mock())

	with pytest.raises(ValueError, match="Callback already added"):
		entity.add_callback("collision", Mock())


def test_overwrite_callback() -> None:
	entity = Entity()
	callback1 = Mock()
	callback2 = Mock()

	entity.add_callback("collision", callback1)
	entity.overwrite_callback("collision", callback2)

	assert entity._event_map["collision"] is callback2


def test_overwrite_callback_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	entity.setup(mock_app)

	callback1 = Mock()
	callback2 = Mock()

	entity.add_callback("collision", callback1)
	mock_app.event_system.reset_mock()

	entity.overwrite_callback("collision", callback2)

	assert entity._event_map["collision"] is callback2
	mock_app.event_system.update_entity.assert_called_once_with(
		entity, ["collision"]
	)


def test_overwrite_nonexistent_callback_raises() -> None:
	entity = Entity()

	with pytest.raises(ValueError, match="Callback not found"):
		entity.overwrite_callback("collision", Mock())


def test_remove_callback() -> None:
	entity = Entity()
	entity.add_callback("collision", Mock())

	entity.remove_callback("collision")

	assert "collision" not in entity._event_map


def test_remove_callback_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	entity.setup(mock_app)

	entity.add_callback("collision", Mock())
	mock_app.event_system.reset_mock()

	entity.remove_callback("collision")

	assert "collision" not in entity._event_map
	mock_app.event_system.update_entity.assert_called_once_with(entity, [])


def test_remove_nonexistent_callback_raises() -> None:
	entity = Entity()

	with pytest.raises(ValueError, match="Callback not found"):
		entity.remove_callback("collision")


def test_remove_all_callbacks() -> None:
	entity = Entity()
	entity.add_callback("collision", Mock())
	entity.add_callback("damage", Mock())

	entity.remove_all_callbacks()

	assert entity._event_map == {}


def test_remove_all_callbacks_after_setup(mock_app: Mock) -> None:
	entity = Entity()
	entity.setup(mock_app)

	entity.add_callback("collision", Mock())
	entity.add_callback("damage", Mock())
	mock_app.event_system.reset_mock()

	entity.remove_all_callbacks()

	assert entity._event_map == {}
	mock_app.event_system.update_entity.assert_called_once_with(entity, [])


# ---------------------------------------------------------------------------
# Collision position and collision detection
# ---------------------------------------------------------------------------

def test_collision_position_without_offset() -> None:
	entity = Entity(position=pygame.Vector2(10, 20))

	assert entity.collision_position == pygame.Vector2(10, 20)


def test_collision_position_with_offset() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		shape_offset=pygame.Vector2(5, 8)
	)

	assert entity.collision_position == pygame.Vector2(15, 28)


def test_collision_position_with_parent() -> None:
	parent = Entity(position=pygame.Vector2(10, 20))
	child = Entity(
		position=pygame.Vector2(5, 8),
		parent=parent,
		shape_offset=pygame.Vector2(2, 3)
	)

	assert child.collision_position == pygame.Vector2(17, 31)


def test_collide_overlapping_entities() -> None:
	entity1 = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	entity2 = Entity(position=pygame.Vector2(5, 5), box=(10, 10))

	assert entity1.collide(entity2) is True


def test_collide_separated_entities() -> None:
	entity1 = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	entity2 = Entity(position=pygame.Vector2(20, 20), box=(10, 10))

	assert entity1.collide(entity2) is False


def test_collide_touching_edges() -> None:
	entity1 = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	entity2 = Entity(position=pygame.Vector2(10, 0), box=(10, 10))

	assert entity1.collide(entity2) is False


def test_collide_with_shape_offset() -> None:
	entity1 = Entity(
		position=pygame.Vector2(0, 0),
		box=(10, 10),
		shape_offset=pygame.Vector2(10, 0)
	)
	entity2 = Entity(position=pygame.Vector2(15, 0), box=(10, 10))

	assert entity1.collide(entity2) is True


def test_collide_point_inside() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(30, 40))

	assert entity.collide_point(pygame.Vector2(20, 30)) is True


def test_collide_point_outside() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(30, 40))

	assert entity.collide_point(pygame.Vector2(50, 70)) is False


def test_collide_point_on_boundary() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(30, 40))

	assert entity.collide_point(pygame.Vector2(40, 60)) is True


def test_collide_point_with_shape_offset() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		box=(10, 10),
		shape_offset=pygame.Vector2(5, 5)
	)

	assert entity.collide_point(pygame.Vector2(16, 26)) is True
	assert entity.collide_point(pygame.Vector2(11, 21)) is False


# ---------------------------------------------------------------------------
# Dimensions
# ---------------------------------------------------------------------------

def test_width() -> None:
	entity = Entity(box=(20, 30))

	assert entity.width == 20


def test_set_width() -> None:
	entity = Entity(box=(20, 30))

	entity.width = 50

	assert entity.box == (50, 30)


def test_height() -> None:
	entity = Entity(box=(20, 30))

	assert entity.height == 30


def test_set_height() -> None:
	entity = Entity(box=(20, 30))

	entity.height = 50

	assert entity.box == (20, 50)


def test_size() -> None:
	entity = Entity(box=(20, 30))

	assert entity.size == pygame.Vector2(20, 30)


def test_set_size() -> None:
	entity = Entity(box=(20, 30))

	entity.size = pygame.Vector2(50, 60)

	assert entity.box == (50, 60)


# ---------------------------------------------------------------------------
# Rectangle properties
# ---------------------------------------------------------------------------

def test_left() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		shape_offset=pygame.Vector2(5, 8)
	)

	assert entity.left == 15


def test_set_left() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		shape_offset=pygame.Vector2(5, 8)
	)

	entity.left = 30

	assert entity.left == 30


def test_right() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		box=(20, 30),
		shape_offset=pygame.Vector2(5, 8)
	)

	assert entity.right == 35


def test_set_right() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		box=(20, 30),
		shape_offset=pygame.Vector2(5, 8)
	)

	entity.right = 50

	assert entity.right == 50


def test_top() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		shape_offset=pygame.Vector2(5, 8)
	)

	assert entity.top == 28


def test_set_top() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		shape_offset=pygame.Vector2(5, 8)
	)

	entity.top = 40

	assert entity.top == 40


def test_bottom() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		box=(20, 30),
		shape_offset=pygame.Vector2(5, 8)
	)

	assert entity.bottom == 58


def test_set_bottom() -> None:
	entity = Entity(
		position=pygame.Vector2(10, 20),
		box=(20, 30),
		shape_offset=pygame.Vector2(5, 8)
	)

	entity.bottom = 70

	assert entity.bottom == 70


def test_centerx() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.centerx == 20


def test_set_centerx() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	entity.centerx = 50

	assert entity.centerx == 50


def test_centery() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.centery == 35


def test_set_centery() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	entity.centery = 60

	assert entity.centery == 60


def test_center() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.center == pygame.Vector2(20, 35)


def test_set_center() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	entity.center = pygame.Vector2(50, 60)

	assert entity.center == pygame.Vector2(50, 60)


def test_topleft() -> None:
	entity = Entity(position=pygame.Vector2(10, 20))

	assert entity.topleft == pygame.Vector2(10, 20)


def test_set_topleft() -> None:
	entity = Entity()

	entity.topleft = pygame.Vector2(30, 40)

	assert entity.topleft == pygame.Vector2(30, 40)


def test_topright() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.topright == pygame.Vector2(30, 20)


def test_set_topright() -> None:
	entity = Entity(box=(20, 30))

	entity.topright = pygame.Vector2(50, 40)

	assert entity.topright == pygame.Vector2(50, 40)


def test_bottomleft() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.bottomleft == pygame.Vector2(10, 50)


def test_set_bottomleft() -> None:
	entity = Entity(box=(20, 30))

	entity.bottomleft = pygame.Vector2(30, 60)

	assert entity.bottomleft == pygame.Vector2(30, 60)


def test_bottomright() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.bottomright == pygame.Vector2(30, 50)


def test_set_bottomright() -> None:
	entity = Entity(box=(20, 30))

	entity.bottomright = pygame.Vector2(50, 60)

	assert entity.bottomright == pygame.Vector2(50, 60)


def test_midtop() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.midtop == pygame.Vector2(20, 20)


def test_set_midtop() -> None:
	entity = Entity(box=(20, 30))

	entity.midtop = pygame.Vector2(50, 40)

	assert entity.midtop == pygame.Vector2(50, 40)


def test_midbottom() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.midbottom == pygame.Vector2(20, 50)


def test_set_midbottom() -> None:
	entity = Entity(box=(20, 30))

	entity.midbottom = pygame.Vector2(50, 60)

	assert entity.midbottom == pygame.Vector2(50, 60)


def test_midleft() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.midleft == pygame.Vector2(10, 35)


def test_set_midleft() -> None:
	entity = Entity(box=(20, 30))

	entity.midleft = pygame.Vector2(30, 50)

	assert entity.midleft == pygame.Vector2(30, 50)


def test_midright() -> None:
	entity = Entity(position=pygame.Vector2(10, 20), box=(20, 30))

	assert entity.midright == pygame.Vector2(30, 35)


def test_set_midright() -> None:
	entity = Entity(box=(20, 30))

	entity.midright = pygame.Vector2(50, 60)

	assert entity.midright == pygame.Vector2(50, 60)


# ---------------------------------------------------------------------------
# Collision resolution
# ---------------------------------------------------------------------------

def test_resolve_collision_x_from_left() -> None:
	entity = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	other = Entity(position=pygame.Vector2(8, 0), box=(10, 10))

	entity.resolve_collision_x(other)

	assert entity.right == other.left


def test_resolve_collision_x_from_right() -> None:
	entity = Entity(position=pygame.Vector2(10, 0), box=(10, 10))
	other = Entity(position=pygame.Vector2(0, 0), box=(10, 10))

	entity.resolve_collision_x(other)

	assert entity.left == other.right


def test_resolve_collision_x_without_overlap() -> None:
	entity = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	other = Entity(position=pygame.Vector2(20, 0), box=(10, 10))

	original_position = entity.position.copy()

	entity.resolve_collision_x(other)

	assert entity.position == original_position


def test_resolve_collision_y_from_above() -> None:
	entity = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	other = Entity(position=pygame.Vector2(0, 8), box=(10, 10))

	entity.resolve_collision_y(other)

	assert entity.bottom == other.top


def test_resolve_collision_y_from_below() -> None:
	entity = Entity(position=pygame.Vector2(0, 10), box=(10, 10))
	other = Entity(position=pygame.Vector2(0, 0), box=(10, 10))

	entity.resolve_collision_y(other)

	assert entity.top == other.bottom


def test_resolve_collision_y_without_overlap() -> None:
	entity = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
	other = Entity(position=pygame.Vector2(0, 20), box=(10, 10))

	original_position = entity.position.copy()

	entity.resolve_collision_y(other)

	assert entity.position == original_position
