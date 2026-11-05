
import pytest

from core.entity import Entity
from core.tag_system import TagSystem


@pytest.fixture
def tag_system():
    return TagSystem()


@pytest.fixture
def entity():
    return Entity()


# -------------------------------------------------------------------
# Initialization
# -------------------------------------------------------------------

def test_initial_tags_are_empty(tag_system):
    assert tag_system.tags == {}


# -------------------------------------------------------------------
# Adding and removing tags
# -------------------------------------------------------------------

def test_add_tag(tag_system):
    tag_system.add_tag("enemy")

    assert "enemy" in tag_system.tags
    assert tag_system.tags["enemy"] == []


def test_add_multiple_tags(tag_system):
    tag_system.add_tag("enemy")
    tag_system.add_tag("flying")
    tag_system.add_tag("boss")

    assert tag_system.get_all_tags() == ["enemy", "flying", "boss"]


def test_add_existing_tag_does_nothing(tag_system):
    tag_system.add_tag("enemy")
    tag_system.add_entity_to_tag("enemy", Entity())

    original_entities = tag_system.tags["enemy"].copy()

    tag_system.add_tag("enemy")

    assert tag_system.tags["enemy"] == original_entities


def test_remove_tag(tag_system):
    tag_system.add_tag("enemy")

    tag_system.remove_tag("enemy")

    assert "enemy" not in tag_system.tags


def test_remove_tag_with_entities(tag_system):
    entity = Entity()
    tag_system.add_entity_to_tag("enemy", entity)

    tag_system.remove_tag("enemy")

    assert "enemy" not in tag_system.tags


def test_remove_nonexistent_tag_raises(tag_system):
    with pytest.raises(ValueError, match="Tag not found"):
        tag_system.remove_tag("enemy")


def test_removed_tag_can_be_recreated(tag_system):
    tag_system.add_tag("enemy")
    tag_system.remove_tag("enemy")
    tag_system.add_tag("enemy")

    assert tag_system.tags["enemy"] == []


# -------------------------------------------------------------------
# Adding entities to tags
# -------------------------------------------------------------------

def test_add_entity_to_existing_tag(tag_system, entity):
    tag_system.add_tag("enemy")

    tag_system.add_entity_to_tag("enemy", entity)

    assert tag_system.tags["enemy"] == [entity]


def test_add_entity_creates_missing_tag(tag_system, entity):
    tag_system.add_entity_to_tag("enemy", entity)

    assert tag_system.tags["enemy"] == [entity]


def test_add_multiple_entities_to_same_tag(tag_system):
    first = Entity()
    second = Entity()

    tag_system.add_entity_to_tag("enemy", first)
    tag_system.add_entity_to_tag("enemy", second)

    assert tag_system.tags["enemy"] == [first, second]


def test_entity_cannot_be_added_twice_to_same_tag(tag_system, entity):
    tag_system.add_entity_to_tag("enemy", entity)
    tag_system.add_entity_to_tag("enemy", entity)

    assert tag_system.tags["enemy"] == [entity]


def test_entity_can_belong_to_multiple_tags(tag_system, entity):
    tag_system.add_entity_to_tag("enemy", entity)
    tag_system.add_entity_to_tag("flying", entity)

    assert tag_system.tags["enemy"] == [entity]
    assert tag_system.tags["flying"] == [entity]


def test_different_entities_can_have_same_tag_name(tag_system):
    first = Entity()
    second = Entity()

    tag_system.add_entity_to_tag("enemy", first)
    tag_system.add_entity_to_tag("enemy", second)

    assert tag_system.tags["enemy"] == [first, second]


# -------------------------------------------------------------------
# Removing entities from tags
# -------------------------------------------------------------------

def test_remove_entity_from_tag(tag_system, entity):
    tag_system.add_entity_to_tag("enemy", entity)

    tag_system.remove_entity_from_tag("enemy", entity)

    assert tag_system.tags["enemy"] == []


def test_remove_entity_keeps_tag(tag_system, entity):
    tag_system.add_entity_to_tag("enemy", entity)

    tag_system.remove_entity_from_tag("enemy", entity)

    assert "enemy" in tag_system.tags


def test_remove_entity_does_not_affect_other_entities(tag_system):
    first = Entity()
    second = Entity()

    tag_system.add_entity_to_tag("enemy", first)
    tag_system.add_entity_to_tag("enemy", second)

    tag_system.remove_entity_from_tag("enemy", first)

    assert tag_system.tags["enemy"] == [second]


def test_remove_entity_from_nonexistent_tag_raises(tag_system, entity):
    with pytest.raises(ValueError, match="Tag not found"):
        tag_system.remove_entity_from_tag("enemy", entity)


def test_remove_entity_not_assigned_to_tag_raises(tag_system):
    tag_system.add_tag("enemy")
    entity = Entity()

    with pytest.raises(ValueError, match="Entity doesn't has tag"):
        tag_system.remove_entity_from_tag("enemy", entity)


def test_remove_entity_from_one_tag_preserves_other_tags(
    tag_system, entity
):
    tag_system.add_entity_to_tag("enemy", entity)
    tag_system.add_entity_to_tag("flying", entity)

    tag_system.remove_entity_from_tag("enemy", entity)

    assert tag_system.tags["enemy"] == []
    assert tag_system.tags["flying"] == [entity]


# -------------------------------------------------------------------
# Getting entities by tag
# -------------------------------------------------------------------

def test_get_by_tag_returns_entities(tag_system):
    first = Entity()
    second = Entity()

    tag_system.add_entity_to_tag("enemy", first)
    tag_system.add_entity_to_tag("enemy", second)

    assert tag_system.get_by_tag("enemy") == [first, second]


def test_get_by_tag_returns_empty_list_for_empty_tag(tag_system):
    tag_system.add_tag("enemy")

    assert tag_system.get_by_tag("enemy") == []


def test_get_by_missing_tag_creates_tag(tag_system):
    result = tag_system.get_by_tag("enemy")

    assert result == []
    assert "enemy" in tag_system.tags


def test_get_by_tag_returns_internal_list(tag_system, entity):
    result = tag_system.get_by_tag("enemy")
    result.append(entity)

    assert tag_system.tags["enemy"] == [entity]


def test_get_by_tag_returns_same_list_each_time(tag_system):
    first = tag_system.get_by_tag("enemy")
    second = tag_system.get_by_tag("enemy")

    assert first is second


# -------------------------------------------------------------------
# Getting all tags
# -------------------------------------------------------------------

def test_get_all_tags_returns_empty_list_initially(tag_system):
    assert tag_system.get_all_tags() == []


def test_get_all_tags_returns_tag_names(tag_system):
    tag_system.add_tag("enemy")
    tag_system.add_tag("flying")

    assert tag_system.get_all_tags() == ["enemy", "flying"]


def test_get_all_tags_returns_a_new_list(tag_system):
    tag_system.add_tag("enemy")

    result = tag_system.get_all_tags()
    result.append("boss")

    assert tag_system.get_all_tags() == ["enemy"]


# -------------------------------------------------------------------
# Removing an entity from all its tags
# -------------------------------------------------------------------

def test_remove_entity_from_all_tags(tag_system):
    entity = Entity(tags={"enemy", "flying"})

    tag_system.add_entity_to_tag("enemy", entity)
    tag_system.add_entity_to_tag("flying", entity)

    tag_system.remove_entity(entity)

    assert entity not in tag_system.tags["enemy"]
    assert entity not in tag_system.tags["flying"]


def test_remove_entity_preserves_other_entities(tag_system):
    first = Entity(tags={"enemy"})
    second = Entity(tags={"enemy"})

    tag_system.add_entity_to_tag("enemy", first)
    tag_system.add_entity_to_tag("enemy", second)

    tag_system.remove_entity(first)

    assert tag_system.tags["enemy"] == [second]


def test_remove_entity_ignores_missing_tags(tag_system):
    entity = Entity(tags={"enemy", "flying"})
    tag_system.add_entity_to_tag("enemy", entity)

    # "flying" is not registered in the tag system.
    tag_system.remove_entity(entity)

    assert tag_system.tags["enemy"] == []


def test_remove_entity_ignores_tags_without_entity(tag_system):
    entity = Entity(tags={"enemy"})
    other = Entity(tags={"enemy"})

    tag_system.add_entity_to_tag("enemy", other)

    tag_system.remove_entity(entity)

    assert tag_system.tags["enemy"] == [other]


def test_remove_entity_does_not_delete_tag(tag_system):
    entity = Entity(tags={"enemy"})
    tag_system.add_entity_to_tag("enemy", entity)

    tag_system.remove_entity(entity)

    assert "enemy" in tag_system.tags
    assert tag_system.tags["enemy"] == []


def test_remove_entity_with_no_tags_does_nothing(tag_system):
    entity = Entity()

    tag_system.remove_entity(entity)

    assert tag_system.tags == {}


def test_remove_entity_with_empty_tag_set_does_nothing(tag_system):
    entity = Entity(tags=set())
    tag_system.add_tag("enemy")

    tag_system.remove_entity(entity)

    assert tag_system.tags["enemy"] == []
