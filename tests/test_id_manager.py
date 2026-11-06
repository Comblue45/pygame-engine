
import pytest

from core.id_manager import IDManager


@pytest.fixture(autouse=True)
def reset_id_manager():
    """Reset the class counter before each test."""
    original_id = IDManager._last_id
    IDManager._last_id = -1

    yield

    IDManager._last_id = original_id


def test_initial_id_is_zero():
    assert IDManager.get_next_id() == 0


def test_get_next_id_increments():
    assert IDManager.get_next_id() == 0
    assert IDManager.get_next_id() == 1
    assert IDManager.get_next_id() == 2


def test_get_next_id_returns_integer():
    result = IDManager.get_next_id()

    assert isinstance(result, int)


def test_last_id_is_updated():
    IDManager.get_next_id()

    assert IDManager._last_id == 0


def test_multiple_calls_return_unique_ids():
    ids = [IDManager.get_next_id() for _ in range(100)]

    assert len(ids) == len(set(ids))


def test_ids_are_consecutive():
    ids = [IDManager.get_next_id() for _ in range(10)]

    assert ids == list(range(10))


def test_counter_is_shared_between_calls():
    first_id = IDManager.get_next_id()
    second_id = IDManager.get_next_id()

    assert second_id == first_id + 1
