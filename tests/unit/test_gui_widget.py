
import pygame
import pytest

from core.entity import Entity
from gui.widget import GUIWidget


@pytest.fixture
def mock_entity_init(monkeypatch):
    """Ersetzt Entity.__init__, damit GUIWidget isoliert getestet werden kann."""
    calls = {}

    def fake_init(self, *args, **kwargs):
        calls["args"] = args
        calls["kwargs"] = kwargs

        self.surface = None
        self.local_position = pygame.Vector2(0, 0)

    monkeypatch.setattr(Entity, "__init__", fake_init)
    return calls


@pytest.fixture
def widget(mock_entity_init):
    return GUIWidget(
        aligment=(0, 0),
        aligment_surface_size=(800, 600)
    )


# --------------------------------------------------
# Initialisierung
# --------------------------------------------------

def test_init_sets_alignment(mock_entity_init):
    widget = GUIWidget(
        aligment=(1, 2),
        aligment_surface_size=(800, 600)
    )

    assert widget.aligment == (1, 2)
    assert widget.aligment_surface_size == (800, 600)


def test_init_calls_entity_with_ignore_camera(mock_entity_init):
    GUIWidget()

    assert mock_entity_init["kwargs"]["ignore_camera"] is True


# --------------------------------------------------
# Alignment properties
# --------------------------------------------------

def test_aligment_getter(widget):
    assert widget.aligment == (0, 0)


def test_aligment_setter_updates_alignment(widget):
    widget.aligment = (2, 1)

    assert widget.aligment == (2, 1)


def test_aligment_surface_size_getter(widget):
    assert widget.aligment_surface_size == (800, 600)


def test_aligment_surface_size_setter_updates_size(widget):
    widget.aligment_surface_size = (1024, 768)

    assert widget.aligment_surface_size == (1024, 768)


# --------------------------------------------------
# Position calculation without a surface
# --------------------------------------------------

@pytest.mark.parametrize(
    ("alignment", "expected"),
    [
        ((0, 0), (0, 0)),
        ((1, 0), (400, 0)),
        ((2, 0), (800, 0)),
        ((0, 1), (0, 300)),
        ((0, 2), (0, 600)),
        ((1, 1), (400, 300)),
        ((2, 2), (800, 600)),
    ]
)
def test_alignment_without_surface(widget, alignment, expected):
    widget.aligment = alignment

    assert widget.local_position == pygame.Vector2(expected)


# --------------------------------------------------
# Position calculation with a surface
# --------------------------------------------------

@pytest.fixture
def widget_with_surface(widget):
    widget.surface = pygame.Surface((100, 50))
    return widget


@pytest.mark.parametrize(
    ("alignment", "expected"),
    [
        ((0, 0), (0, 0)),
        ((1, 0), (350, 0)),
        ((2, 0), (800, 0)),
        ((0, 1), (0, 275)),
        ((0, 2), (0, 600)),
        ((1, 1), (350, 275)),
        ((2, 2), (800, 600)),
    ]
)
def test_alignment_with_surface(
    widget_with_surface,
    alignment,
    expected
):
    widget_with_surface.aligment = alignment

    assert widget_with_surface.local_position == pygame.Vector2(expected)


# --------------------------------------------------
# Alignment None: preserve existing position
# --------------------------------------------------

def test_none_alignment_preserves_existing_x_position(widget):
    widget.local_position = pygame.Vector2(123, 0)

    widget.aligment = (None, 0)

    assert widget.local_position.x == 123


def test_none_alignment_preserves_existing_y_position(widget):
    widget.local_position = pygame.Vector2(0, 456)

    widget.aligment = (0, None)

    assert widget.local_position.y == 456


def test_none_alignment_preserves_both_positions(widget):
    widget.local_position = pygame.Vector2(123, 456)

    widget.aligment = (None, None)

    assert widget.local_position == pygame.Vector2(123, 456)


# --------------------------------------------------
# Error cases
# --------------------------------------------------

@pytest.mark.parametrize(
    "alignment",
    [
        (3, 0),
        (0, 3),
        (3, 3),
    ]
)
def test_invalid_alignment_raises_key_error(widget, alignment):
    with pytest.raises(KeyError):
        widget.aligment = alignment
