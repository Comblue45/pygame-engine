import pytest
import pygame

from core.entity import Entity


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


class FakeEventSystem:
    def add_entity(self, entity):
        pass

    def update_entity(self, entity, events):
        pass


class FakeApplication:
    def __init__(self):
        self.tag_system = FakeTagSystem()
        self.layer_system = FakeLayerSystem()
        self.event_system = FakeEventSystem()
        self.camera_offset = pygame.Vector2(0, 0)


def test_default_values():
    entity = Entity()

    assert entity.position == pygame.Vector2(0, 0)
    assert entity.surface is None
    assert entity.box == (0, 0)
    assert entity.tags == set()
    assert entity.layer == 0
    assert entity.type == "Entity"
    assert entity._initialized is False


def test_constructor_copies_position_and_tags():
    position = pygame.Vector2(10, 20)
    tags = {"player"}

    entity = Entity(position=position, tags=tags)

    position.x = 99
    tags.add("enemy")

    assert entity.position == pygame.Vector2(10, 20)
    assert entity.tags == {"player"}


def test_custom_constructor_values():
    entity = Entity(
        position=pygame.Vector2(2, 3),
        tags={"player"},
        layer=4,
        box=(20, 30),
        entity_type="Player",
        event_name="player_event",
        ignore_camera=True,
    )

    assert entity.position == pygame.Vector2(2, 3)
    assert entity.tags == {"player"}
    assert entity.layer == 4
    assert entity.box == (20, 30)
    assert entity.type == "Player"
    assert entity.EVENT_NAME == "player_event"
    assert entity._ignore_camera is True


def test_default_event_name():
    entity = Entity()
    assert entity.EVENT_NAME == f"Entity_{entity.id}"


def test_set_parent():
    parent = Entity()
    child = Entity()

    child.set_parent(parent)

    assert child.parent is parent
    assert child in parent.children


def test_set_parent_changes_parent():
    first = Entity()
    second = Entity()
    child = Entity(parent=first)

    child.set_parent(second)

    assert child.parent is second
    assert child not in first.children
    assert child in second.children


def test_set_parent_same_parent_does_nothing():
    parent = Entity()
    child = Entity(parent=parent)

    child.set_parent(parent)

    assert parent.children.count(child) == 1


def test_set_parent_rejects_self():
    entity = Entity()

    with pytest.raises(ValueError):
        entity.set_parent(entity)


def test_set_parent_rejects_cycle():
    parent = Entity()
    child = Entity(parent=parent)

    with pytest.raises(ValueError):
        parent.set_parent(child)


def test_add_child():
    parent = Entity()
    child = Entity()

    parent.add_child(child)

    assert child.parent is parent
    assert child in parent.children


def test_add_existing_child_does_nothing():
    parent = Entity()
    child = Entity(parent=parent)

    parent.add_child(child)

    assert parent.children.count(child) == 1


def test_add_child_rejects_self():
    entity = Entity()

    with pytest.raises(ValueError):
        entity.add_child(entity)


def test_remove_child():
    parent = Entity()
    child = Entity(parent=parent)

    parent.remove_child(child)

    assert child.parent is None
    assert child not in parent.children


def test_remove_unknown_child_raises():
    with pytest.raises(ValueError):
        Entity().remove_child(Entity())


def test_clear_hierarchy():
    parent = Entity()
    entity = Entity(parent=parent)
    child = Entity(parent=entity)

    entity.clear_hirachy()

    assert entity.parent is None
    assert child.parent is None
    assert entity.children == []
    assert entity not in parent.children


def test_world_position_without_parent():
    entity = Entity(position=pygame.Vector2(5, 10))

    assert entity.world_position == pygame.Vector2(5, 10)


def test_world_position_with_parent():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(position=pygame.Vector2(3, 4), parent=parent)

    assert child.world_position == pygame.Vector2(13, 24)


def test_world_position_setter():
    parent = Entity(position=pygame.Vector2(10, 20))
    child = Entity(parent=parent)

    child.world_position = pygame.Vector2(30, 50)

    assert child.position == pygame.Vector2(20, 30)
    assert child.world_position == pygame.Vector2(30, 50)


def test_world_position_returns_copy():
    entity = Entity(position=pygame.Vector2(5, 6))

    position = entity.world_position
    position.x = 100

    assert entity.position == pygame.Vector2(5, 6)


def test_screen_position_before_setup(capsys):
    entity = Entity(position=pygame.Vector2(5, 6))

    assert entity.screen_position == pygame.Vector2(5, 6)
    assert capsys.readouterr().out != ""


def test_screen_position_ignores_camera():
    entity = Entity(
        position=pygame.Vector2(5, 6),
        ignore_camera=True,
    )

    assert entity.screen_position == pygame.Vector2(5, 6)


def test_screen_position_after_setup():
    entity = Entity(position=pygame.Vector2(10, 20))
    app = FakeApplication()
    app.camera_offset = pygame.Vector2(2, 3)

    entity.setup(app) # type: ignore

    assert entity.screen_position == pygame.Vector2(8, 17)


def test_screen_position_setter_after_setup():
    entity = Entity()
    app = FakeApplication()
    app.camera_offset = pygame.Vector2(2, 3)

    entity.setup(app) # type: ignore
    entity.screen_position = pygame.Vector2(1, 2)

    assert entity.world_position == pygame.Vector2(3, 5)


def test_tags_returns_copy():
    entity = Entity(tags={"player"})

    tags = entity.tags
    tags.add("enemy")

    assert entity.tags == {"player"}


def test_tags_setter_copies_input():
    entity = Entity()
    tags = {"player"}

    entity.tags = tags
    tags.add("enemy")

    assert entity.tags == {"player"}


def test_add_tag():
    entity = Entity()

    entity.add_tag("player")

    assert entity.tags == {"player"}


def test_add_duplicate_tag_raises():
    entity = Entity(tags={"player"})

    with pytest.raises(ValueError):
        entity.add_tag("player")


def test_remove_tag():
    entity = Entity(tags={"player"})

    entity.remove_tag("player")

    assert entity.tags == set()


def test_remove_unknown_tag_raises():
    entity = Entity()

    with pytest.raises(ValueError):
        entity.remove_tag("missing")


def test_layer_setter():
    entity = Entity(layer=1)

    entity.layer = 3

    assert entity.layer == 3


def test_layer_setter_same_value():
    entity = Entity(layer=3)

    entity.layer = 3

    assert entity.layer == 3


def test_setup_initializes_entity():
    entity = Entity()
    app = FakeApplication()

    entity.setup(app) # type: ignore

    assert entity._initialized is True
    assert entity.app is app


def test_setup_is_idempotent():
    entity = Entity()
    app = FakeApplication()

    entity.setup(app) # type: ignore
    entity.setup(app) # type: ignore

    assert entity._initialized is True


def test_callbacks_add_overwrite_remove():
    entity = Entity()

    first = lambda: None
    second = lambda: None

    entity.add_callback("event", first)

    assert entity._event_map["event"] is first

    with pytest.raises(ValueError):
        entity.add_callback("event", second)

    entity.overwrite_callback("event", second)

    assert entity._event_map["event"] is second

    entity.remove_callback("event")

    assert "event" not in entity._event_map


def test_overwrite_unknown_callback_raises():
    entity = Entity()

    with pytest.raises(ValueError):
        entity.overwrite_callback("missing", lambda: None)


def test_remove_unknown_callback_raises():
    entity = Entity()

    with pytest.raises(ValueError):
        entity.remove_callback("missing")


def test_remove_all_callbacks():
    entity = Entity()

    entity.add_callback("first", lambda: None)
    entity.add_callback("second", lambda: None)

    entity.remove_all_callbacks()

    assert entity._event_map == {}


def test_collision_position():
    entity = Entity(
        position=pygame.Vector2(10, 20),
        shape_offset=pygame.Vector2(2, 3),
    )

    assert entity.collision_position == pygame.Vector2(12, 23)


def test_collision():
    first = Entity(
        position=pygame.Vector2(0, 0),
        box=(10, 10),
    )
    second = Entity(
        position=pygame.Vector2(5, 5),
        box=(10, 10),
    )

    assert first.collide(second) is True


def test_no_collision():
    first = Entity(
        position=pygame.Vector2(0, 0),
        box=(10, 10),
    )
    second = Entity(
        position=pygame.Vector2(20, 20),
        box=(10, 10),
    )

    assert first.collide(second) is False


def test_touching_edges_are_not_collision():
    first = Entity(box=(10, 10))
    second = Entity(
        position=pygame.Vector2(10, 0),
        box=(10, 10),
    )

    assert first.collide(second) is False


def test_collide_point_inside():
    entity = Entity(box=(10, 10))

    assert entity.collide_point(pygame.Vector2(5, 5)) is True


def test_collide_point_outside():
    entity = Entity(box=(10, 10))

    assert entity.collide_point(pygame.Vector2(20, 20)) is False


def test_width_and_height():
    entity = Entity(box=(10, 20))

    entity.width = 30
    entity.height = 40

    assert entity.width == 30
    assert entity.height == 40
    assert entity.box == (30, 40)


def test_size_property():
    entity = Entity(box=(10, 20))

    assert entity.size == pygame.Vector2(10, 20)

    entity.size = pygame.Vector2(30, 40)

    assert entity.box == (30, 40)


def test_left_and_top_setters():
    entity = Entity(box=(10, 10))

    entity.left = 20
    entity.top = 30

    assert entity.left == 20
    assert entity.top == 30


def test_right_and_bottom_setters():
    entity = Entity(box=(10, 10))

    entity.right = 20
    entity.bottom = 30

    assert entity.right == 20
    assert entity.bottom == 30


def test_center_setter():
    entity = Entity(box=(10, 20))

    entity.center = pygame.Vector2(50, 60)

    assert entity.center == pygame.Vector2(50, 60)


def test_corner_properties():
    entity = Entity(box=(10, 20))

    entity.topleft = pygame.Vector2(1, 2)
    assert entity.topleft == pygame.Vector2(1, 2)

    entity.topright = pygame.Vector2(30, 2)
    assert entity.topright == pygame.Vector2(30, 2)

    entity.bottomleft = pygame.Vector2(1, 40)
    assert entity.bottomleft == pygame.Vector2(1, 40)

    entity.bottomright = pygame.Vector2(30, 40)
    assert entity.bottomright == pygame.Vector2(30, 40)


def test_midpoint_properties():
    entity = Entity(box=(10, 20))

    entity.midtop = pygame.Vector2(5, 2)
    assert entity.midtop == pygame.Vector2(5, 2)

    entity.midbottom = pygame.Vector2(5, 30)
    assert entity.midbottom == pygame.Vector2(5, 30)

    entity.midleft = pygame.Vector2(1, 10)
    assert entity.midleft == pygame.Vector2(1, 10)

    entity.midright = pygame.Vector2(20, 10)
    assert entity.midright == pygame.Vector2(20, 10)