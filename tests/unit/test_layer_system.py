
import pytest

from core.layer_system import LayerSystem


class MockEntity:
    def __init__(self, layer: int = 0):
        self._layer = layer

    @property
    def layer(self):
        return self._layer


@pytest.fixture
def layer_system():
    return LayerSystem()


# --------------------------------------------------
# Initialization
# --------------------------------------------------

def test_init_creates_empty_layers(layer_system):
    assert layer_system._layers == {}


# --------------------------------------------------
# add_layer
# --------------------------------------------------

def test_add_layer(layer_system):
    layer_system.add_layer(1)

    assert layer_system._layers == {1: []}


def test_add_multiple_layers(layer_system):
    layer_system.add_layer(1)
    layer_system.add_layer(2)

    assert layer_system._layers == {1: [], 2: []}


def test_add_existing_layer_raises_error(layer_system):
    layer_system.add_layer(1)

    with pytest.raises(ValueError, match="Layer already exists"):
        layer_system.add_layer(1)


# --------------------------------------------------
# remove_layer
# --------------------------------------------------

def test_remove_layer(layer_system):
    layer_system.add_layer(1)
    layer_system.remove_layer(1)

    assert 1 not in layer_system._layers


def test_remove_nonexistent_layer_raises_error(layer_system):
    with pytest.raises(ValueError, match="Layer not found"):
        layer_system.remove_layer(1)


def test_remove_layer_with_entities(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_entity(entity, 1)

    layer_system.remove_layer(1)

    assert 1 not in layer_system._layers


# --------------------------------------------------
# add_entity
# --------------------------------------------------

def test_add_entity_creates_layer_automatically(layer_system):
    entity = MockEntity()

    layer_system.add_entity(entity, 1)

    assert entity in layer_system._layers[1]


def test_add_entity_to_existing_layer(layer_system):
    entity = MockEntity()
    layer_system.add_layer(1)

    layer_system.add_entity(entity, 1)

    assert layer_system._layers[1] == [entity]


def test_add_multiple_entities_to_layer(layer_system):
    entities = [MockEntity() for _ in range(3)]

    for entity in entities:
        layer_system.add_entity(entity, 1)

    assert layer_system._layers[1] == entities


def test_add_same_entity_twice_raises_error(layer_system):
    entity = MockEntity()
    layer_system.add_entity(entity, 1)

    with pytest.raises(ValueError, match="Entity already in layer"):
        layer_system.add_entity(entity, 1)


def test_same_entity_can_be_added_to_different_layers(layer_system):
    entity = MockEntity()

    layer_system.add_entity(entity, 1)
    layer_system.add_entity(entity, 2)

    assert entity in layer_system._layers[1]
    assert entity in layer_system._layers[2]


# --------------------------------------------------
# remove_entity
# --------------------------------------------------

def test_remove_entity(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_entity(entity, 1)

    layer_system.remove_entity(entity)

    assert entity not in layer_system._layers[1]


def test_remove_entity_from_nonexistent_layer_raises_error(layer_system):
    entity = MockEntity(layer=1)

    with pytest.raises(ValueError, match="Layer"):
        layer_system.remove_entity(entity)


def test_remove_entity_not_in_layer_raises_error(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_layer(1)

    with pytest.raises(ValueError, match="Entity not found in layer"):
        layer_system.remove_entity(entity)


# --------------------------------------------------
# set_entity_layer
# --------------------------------------------------

def test_set_entity_layer_moves_entity(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_entity(entity, 1)
    layer_system.add_layer(2)

    layer_system.set_entity_layer(2, entity)

    assert entity not in layer_system._layers[1]
    assert entity in layer_system._layers[2]


def test_set_entity_layer_updates_entity_layer_attribute(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_entity(entity, 1)
    layer_system.add_layer(2)

    layer_system.set_entity_layer(2, entity)

    assert entity.layer == 2
    assert entity._layer == 2


def test_set_entity_layer_to_same_layer_does_nothing(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_entity(entity, 1)

    layer_system.set_entity_layer(1, entity)

    assert layer_system._layers[1] == [entity]
    assert entity.layer == 1


def test_set_entity_layer_to_nonexistent_layer_raises_error(layer_system):
    entity = MockEntity(layer=1)
    layer_system.add_entity(entity, 1)

    with pytest.raises(ValueError, match="Layer"):
        layer_system.set_entity_layer(2, entity)

    # The entity should remain in its original layer.
    assert entity in layer_system._layers[1]
    assert entity.layer == 1


def test_set_entity_layer_entity_not_in_original_layer_raises_error(
    layer_system,
):
    entity = MockEntity(layer=1)
    layer_system.add_layer(1)
    layer_system.add_layer(2)

    with pytest.raises(ValueError, match="Entity not found in layer"):
        layer_system.set_entity_layer(2, entity)


def test_set_entity_layer_can_move_entity_multiple_times(layer_system):
    entity = MockEntity(layer=1)

    layer_system.add_entity(entity, 1)
    layer_system.add_layer(2)
    layer_system.add_layer(3)

    layer_system.set_entity_layer(2, entity)
    layer_system.set_entity_layer(3, entity)

    assert entity not in layer_system._layers[1]
    assert entity not in layer_system._layers[2]
    assert entity in layer_system._layers[3]
    assert entity.layer == 3


def test_remove_entity_after_changing_layer(layer_system):
    entity = MockEntity(layer=1)

    layer_system.add_entity(entity, 1)
    layer_system.add_layer(2)

    layer_system.set_entity_layer(2, entity)
    layer_system.remove_entity(entity)

    assert entity not in layer_system._layers[2]


# --------------------------------------------------
# rendering_iteratable
# --------------------------------------------------

def test_rendering_iteratable_empty(layer_system):
    assert layer_system.rendering_iteratable() == []


def test_rendering_iteratable_returns_all_entities(layer_system):
    entity1 = MockEntity()
    entity2 = MockEntity()
    entity3 = MockEntity()

    layer_system.add_entity(entity1, 0)
    layer_system.add_entity(entity2, 1)
    layer_system.add_entity(entity3, 2)

    assert layer_system.rendering_iteratable() == [
        entity1,
        entity2,
        entity3,
    ]


def test_rendering_iteratable_preserves_layer_insertion_order(layer_system):
    entity1 = MockEntity()
    entity2 = MockEntity()
    entity3 = MockEntity()

    layer_system.add_entity(entity1, 5)
    layer_system.add_entity(entity2, 2)
    layer_system.add_entity(entity3, 8)

    assert layer_system.rendering_iteratable() == [
        entity1,
        entity2,
        entity3,
    ]


def test_rendering_iteratable_preserves_entity_order(layer_system):
    entities = [MockEntity() for _ in range(3)]

    for entity in entities:
        layer_system.add_entity(entity, 1)

    assert layer_system.rendering_iteratable() == entities


def test_rendering_iteratable_after_moving_entity(layer_system):
    entity1 = MockEntity(layer=1)
    entity2 = MockEntity(layer=1)
    entity3 = MockEntity(layer=2)

    layer_system.add_entity(entity1, 1)
    layer_system.add_entity(entity2, 1)
    layer_system.add_entity(entity3, 2)

    layer_system.set_entity_layer(2, entity1)

    assert layer_system.rendering_iteratable() == [
        entity2,
        entity3,
        entity1,
    ]
