"""Überarbeitete Regressionstests für die Engine-Kernkomponenten.

Die Tests verwenden isolierte Objekte und Mocking für Pygame-I/O; es wird
weder ein echtes Fenster geöffnet noch werden Assets vom Dateisystem benötigt.
"""
from unittest.mock import MagicMock, Mock, call, patch

import pygame
import pytest

from core.application import Application
from core.asset_manager import AssetManager
from core.entity import Entity
from core.event_system import EventSystem
from core.id_manager import IDManager
from core.layer_system import LayerSystem
from core.tag_system import TagSystem


@pytest.fixture
def entity():
    return Entity()


@pytest.fixture
def tags():
    return TagSystem()


@pytest.fixture
def layers():
    return LayerSystem()


@pytest.fixture
def events():
    return EventSystem()


@pytest.fixture
def assets():
    return AssetManager()


@pytest.fixture
def app(monkeypatch):
    """Application ohne Fenster, Audio-Gerät oder echte Eventloop."""
    screen, clock = MagicMock(spec=pygame.Surface), MagicMock()
    monkeypatch.setattr(pygame, "init", lambda: None)
    monkeypatch.setattr(pygame.font, "init", lambda: None)
    monkeypatch.setattr(pygame.display, "set_mode", lambda size: screen)
    monkeypatch.setattr(pygame.display, "set_caption", lambda title: None)
    monkeypatch.setattr(pygame.time, "Clock", lambda: clock)
    monkeypatch.setattr(pygame.key, "ScancodeWrapper", lambda: ())
    result = Application()
    result._screen, result._clock = screen, clock
    return result


# Entity: construction and hierarchy

def test_entity_defaults_are_independent():
    first, second = Entity(), Entity()
    assert first.position == pygame.Vector2(0, 0)
    assert first.tags == set()
    assert first.children == []
    assert first.id != second.id
    first.position.x = 10
    assert second.position.x == 0


def test_constructor_copies_mutable_inputs():
    position, shape_offset, tags = pygame.Vector2(2, 3), pygame.Vector2(4, 5), {"npc"}
    obj = Entity(position=position, shape_offset=shape_offset, tags=tags)
    position.x, shape_offset.y = 99, 99
    tags.add("boss")
    assert obj.position == pygame.Vector2(2, 3)
    assert obj.shape_offset == pygame.Vector2(4, 5)
    assert obj.tags == {"npc"}


def test_parent_child_relationship_is_bidirectional():
    parent, child = Entity(), Entity()
    child.set_parent(parent)
    assert child.parent is parent
    assert parent.children == [child]


def test_reparenting_detaches_previous_parent():
    first, second, child = Entity(), Entity(), Entity(parent=None)
    child.set_parent(first)
    child.set_parent(second)
    assert child not in first.children
    assert second.children == [child]


def test_readding_same_parent_is_idempotent():
    parent, child = Entity(), Entity(parent=None)
    child.set_parent(parent)
    child.set_parent(parent)
    assert parent.children == [child]


@pytest.mark.parametrize("operation", ["set_parent", "add_child"])
def test_entity_cannot_parent_itself(operation):
    obj = Entity()
    with pytest.raises(ValueError):
        getattr(obj, operation)(obj)


def test_parent_cannot_also_become_child():
    parent, child = Entity(), Entity()
    child.set_parent(parent)
    with pytest.raises(ValueError):
        child.add_child(parent)


def test_remove_child_detaches_relationship():
    parent, child = Entity(), Entity(parent=None)
    parent.add_child(child)
    parent.remove_child(child)
    assert child.parent is None
    assert child not in parent.children


def test_remove_unknown_child_raises():
    with pytest.raises(ValueError, match="Child not found"):
        Entity().remove_child(Entity())


def test_clear_hierarchy_detaches_parent_and_children():
    root, parent, child = Entity(), Entity(), Entity()
    parent.set_parent(root)
    child.set_parent(parent)
    parent.clear_hirachy()
    assert parent.parent is None
    assert child.parent is None
    assert root.children == []


def test_world_position_accumulates_parent_positions():
    root = Entity(position=pygame.Vector2(10, 20))
    child = Entity(position=pygame.Vector2(3, 4), parent=root)
    grandchild = Entity(position=pygame.Vector2(1, 2), parent=child)
    assert grandchild.world_position == pygame.Vector2(14, 26)


def test_world_position_setter_converts_to_local_position():
    parent = Entity(position=pygame.Vector2(10, 15))
    child = Entity(parent=parent)
    child.world_position = pygame.Vector2(30, 50)
    assert child.position == pygame.Vector2(20, 35)
    assert child.world_position == pygame.Vector2(30, 50)


def test_tags_property_returns_copy(entity):
    entity.add_tag("enemy")
    copy_of_tags = entity.tags
    copy_of_tags.add("changed")
    assert entity.tags == {"enemy"}


def test_layer_property_changes_uninitialized_entity_layer(entity):
    entity.layer = 4
    assert entity.layer == 4


# Entity: geometry

def test_collision_detects_overlapping_boxes():
    first = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
    second = Entity(position=pygame.Vector2(9, 9), box=(10, 10))
    assert first.collide(second)


def test_collision_rejects_edge_touching_boxes():
    first = Entity(position=pygame.Vector2(0, 0), box=(10, 10))
    second = Entity(position=pygame.Vector2(10, 0), box=(10, 10))
    assert not first.collide(second)


def test_collision_uses_shape_offset():
    first = Entity(position=pygame.Vector2(0, 0), box=(5, 5),
                   shape_offset=pygame.Vector2(10, 0))
    second = Entity(position=pygame.Vector2(10, 0), box=(5, 5))
    assert first.collide(second)


def test_point_collision_includes_boundary():
    obj = Entity(position=pygame.Vector2(2, 3), box=(10, 8))
    assert obj.collide_point(pygame.Vector2(12, 11))
    assert not obj.collide_point(pygame.Vector2(12.01, 11))


def test_box_dimensions_and_size_are_synchronized():
    obj = Entity(box=(10, 20))
    obj.width = 30
    assert obj.box == (30, 20)
    obj.size = pygame.Vector2(7.9, 8.9)
    assert obj.box == (7, 8)
    obj.height = 12
    assert obj.size == pygame.Vector2(7, 12)


def test_center_setter_accounts_for_shape_offset():
    obj = Entity(box=(20, 10), shape_offset=pygame.Vector2(2, 3))
    obj.center = pygame.Vector2(50, 40)
    assert obj.center == pygame.Vector2(50, 40)


def test_edge_setters_preserve_box_size():
    obj = Entity(position=pygame.Vector2(1, 2), box=(10, 20))
    obj.right = 30
    obj.bottom = 50
    assert obj.right == 30
    assert obj.bottom == 50
    assert obj.box == (10, 20)


# Tags

def test_tag_system_starts_empty(tags):
    assert tags.get_all_tags() == []


def test_add_tag_is_idempotent(tags):
    tags.add_tag("enemy")
    tags.add_tag("enemy")
    assert tags.tags == {"enemy": []}


def test_add_entity_creates_tag_and_prevents_duplicates(tags, entity):
    tags.add_entity_to_tag("enemy", entity)
    tags.add_entity_to_tag("enemy", entity)
    assert tags.get_by_tag("enemy") == [entity]


def test_entity_can_have_multiple_tags(tags):
    obj = Entity()
    tags.add_entity_to_tag("enemy", obj)
    tags.add_entity_to_tag("flying", obj)
    assert tags.get_by_tag("enemy") == [obj]
    assert tags.get_by_tag("flying") == [obj]


def test_remove_tag_deletes_tag_and_members(tags, entity):
    tags.add_entity_to_tag("enemy", entity)
    tags.remove_tag("enemy")
    assert "enemy" not in tags.tags


def test_remove_unknown_tag_raises(tags):
    with pytest.raises(ValueError, match="Tag not found"):
        tags.remove_tag("missing")


def test_remove_entity_from_tag_keeps_tag(tags, entity):
    tags.add_entity_to_tag("enemy", entity)
    tags.remove_entity_from_tag("enemy", entity)
    assert tags.get_by_tag("enemy") == []
    assert "enemy" in tags.tags


def test_remove_entity_from_missing_tag_raises(tags, entity):
    with pytest.raises(ValueError, match="Tag not found"):
        tags.remove_entity_from_tag("missing", entity)


def test_remove_entity_not_in_tag_raises(tags, entity):
    tags.add_tag("enemy")
    with pytest.raises(ValueError, match="Entity"):
        tags.remove_entity_from_tag("enemy", entity)


def test_remove_entity_cleans_all_declared_tags(tags):
    obj = Entity(tags={"enemy", "flying"})
    tags.add_entity_to_tag("enemy", obj)
    tags.add_entity_to_tag("flying", obj)
    tags.remove_entity(obj)
    assert tags.get_by_tag("enemy") == []
    assert tags.get_by_tag("flying") == []


# Layers

def test_layer_addition_and_duplicate_rejection(layers):
    layers.add_layer(2)
    with pytest.raises(ValueError, match="already exists"):
        layers.add_layer(2)


def test_add_entity_creates_layer_automatically(layers, entity):
    layers.add_entity(entity, 3)
    assert layers._layers[3] == [entity]


def test_entity_cannot_be_added_twice_to_layer(layers, entity):
    layers.add_entity(entity, 1)
    with pytest.raises(ValueError, match="already in layer"):
        layers.add_entity(entity, 1)


def test_remove_entity_from_layer(layers, entity):
    layers.add_entity(entity, 1)
    entity._layer = 1
    layers.remove_entity(entity)
    assert layers._layers[1] == []


def test_remove_unknown_layer_raises(layers):
    with pytest.raises(ValueError, match="Layer not found"):
        layers.remove_layer(99)


def test_render_order_follows_layer_insertion_order(layers):
    low, high = Entity(layer=0), Entity(layer=5)
    layers.add_entity(low, 0)
    layers.add_entity(high, 5)
    assert layers.rendering_iteratable() == [low, high]


def test_move_entity_between_layers_updates_internal_layer(layers, entity):
    layers.add_entity(entity, 1)
    layers.add_layer(2)
    entity._layer = 1
    layers.set_entity_layer(2, entity)
    assert layers._layers[1] == []
    assert layers._layers[2] == [entity]
    assert entity.layer == 2


def test_move_entity_to_unknown_layer_is_atomic(layers, entity):
    layers.add_entity(entity, 1)
    with pytest.raises(ValueError):
        layers.set_entity_layer(2, entity)
    assert layers._layers[1] == [entity]


# Events

def test_add_event_is_idempotent(events):
    events.add_event("hit")
    original = events._events["hit"]
    events.add_event("hit", [Entity()])
    assert events._events["hit"] is original


def test_remove_missing_event_raises(events):
    with pytest.raises(ValueError, match="Event not found"):
        events.remove_event("missing")


def test_trigger_event_calls_registered_callback_without_payload(events):
    obj = Entity(event_name="listener")
    callback = Mock()
    obj.add_callback("hit", callback)
    events.add_entity(obj)
    events.trigger_event("hit", None)
    callback.assert_called_once_with()


def test_trigger_event_passes_payload(events):
    obj, callback = Entity(), Mock()
    obj.add_callback("score", callback)
    events.add_entity(obj)
    payload = {"points": 10}
    events.trigger_event("score", payload)
    callback.assert_called_once_with(payload)


def test_trigger_unknown_event_raises(events):
    with pytest.raises(ValueError, match="Event not found"):
        events.trigger_event("missing", None)


def test_event_callback_can_remove_another_listener_safely(events):
    first, second = Entity(), Entity()
    first.add_callback("tick", lambda: events.remove_entity("tick", second))
    second.add_callback("tick", Mock())
    events.add_entity(first)
    events.add_entity(second)
    events.trigger_event("tick", None)
    assert second not in events._events["tick"]


# Asset manager

def test_asset_manager_starts_empty(assets):
    assert assets._images == {}
    assert assets._sounds == {}
    assert assets._fonts == {}
    assert assets.EXCEPTIONS == []


def test_image_load_and_retrieve(assets):
    surface = Mock(spec=pygame.Surface)
    with patch("core.asset_manager.pygame.image.load", return_value=surface) as load:
        assets.load_image("hero.png", "hero")
    assert assets.get_image("hero") is surface
    load.assert_called_once_with("hero.png")


def test_duplicate_image_name_is_rejected_before_io(assets):
    assets._images["hero"] = Mock(spec=pygame.Surface)
    with patch("core.asset_manager.pygame.image.load") as load:
        with pytest.raises(ValueError, match="Image with hero"):
            assets.load_image("other.png", "hero")
    load.assert_not_called()


def test_failed_image_load_does_not_register_asset(assets):
    with patch("core.asset_manager.pygame.image.load", side_effect=pygame.error("bad")):
        with pytest.raises(pygame.error):
            assets.load_image("bad.png", "bad")
    assert "bad" not in assets._images


def test_art_folder_loads_only_png_and_honors_exclusions(assets, tmp_path):
    (tmp_path / "hero.PNG").touch()
    (tmp_path / "debug_map.png").touch()
    (tmp_path / "music.wav").touch()
    assets.EXCEPTIONS = ["debug"]
    with patch.object(assets, "load_image") as load:
        assets.load_art_folder(str(tmp_path))
    load.assert_called_once_with(str(tmp_path / "hero.PNG"), "hero")


def test_font_registration_and_lookup(assets):
    assets.load_font("fonts/main.ttf", "main")
    assert assets.get_font("main") == "fonts/main.ttf"


@pytest.mark.parametrize("getter", ["get_image", "get_sound", "get_font"])
def test_missing_asset_raises_value_error(assets, getter):
    with pytest.raises(ValueError, match="Name not found"):
        getattr(assets, getter)("unknown")


# Application orchestration

def test_application_defaults(app):
    assert app._title == "Application"
    assert app._window_size == (800, 600)
    assert app._fps == 60
    assert app._running is False
    assert app._current_scene == []
    assert app.delta_time == 0.0


def test_custom_scene_is_kept_by_reference(app):
    scene = [Entity()]
    app._current_scene = scene
    assert app._current_scene is scene


def test_set_scene_is_deferred(app):
    scene = [Entity()]
    app.set_scene(scene)
    assert app._next_scene is scene
    assert app._current_scene == []


def test_scene_initialization_sets_up_before_ready(app):
    calls = []
    class RecordingEntity(Entity):
        def setup(self, application):
            calls.append(("setup", application))
        def ready(self):
            calls.append(("ready", self.id))
    obj = RecordingEntity()
    app._current_scene = [obj]
    app.init_scene()
    assert calls == [("setup", app), ("ready", obj.id)]


def test_entity_update_hooks_run_in_documented_order(app):
    calls = []
    class RecordingEntity(Entity):
        def before_update(self): calls.append("before")
        def update(self): calls.append("update")
        def after_update(self): calls.append("after")
    app._current_scene = [RecordingEntity()]
    app._handle_entities()
    assert calls == ["before", "update", "after"]


def test_entity_removal_is_deferred_and_idempotent(app):
    obj = Entity()
    app._current_scene = [obj]
    app.remove_entity(obj)
    app.remove_entity(obj)
    assert app._current_scene == [obj]
    assert app._entities_to_remove == [obj]


def test_removing_entity_not_in_scene_raises(app):
    with pytest.raises(ValueError, match="Entity not found in scene"):
        app.remove_entity(Entity())


def test_time_step_converts_milliseconds_to_seconds(app):
    app._clock.tick.return_value = 16
    app._handle_time()
    assert app.delta_time == pytest.approx(0.016)
    app._clock.tick.assert_called_once_with(app._fps)


def test_quit_application_stops_loop(app):
    app._running = True
    app.quit_application()
    assert app._running is False


def test_rendering_flips_display(app, monkeypatch):
    flip = Mock()
    monkeypatch.setattr(pygame.display, "flip", flip)
    app._handle_rendering()
    flip.assert_called_once_with()


def test_scene_switch_is_applied_on_next_frame(app):
    next_scene = [Entity()]
    app.set_scene(next_scene)
    app._prepare_next_frame()
    assert app._current_scene is next_scene
    assert app._next_scene is next_scene


def test_fps_delegates_to_clock(app):
    app._clock.get_fps.return_value = 59.5
    assert app.get_fps() == 59.5
