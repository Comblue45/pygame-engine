
import os
import pytest
import pygame

from unittest.mock import Mock, patch

from core.asset_manager import AssetManager


# =========================
# Fixtures
# =========================

@pytest.fixture
def manager():
    return AssetManager()


# =========================
# Initialization
# =========================

def test_init(manager):
    assert manager._images == {}
    assert manager._sounds == {}
    assert manager.EXCEPTIONS == []


# =========================
# Image loading
# =========================

@patch("core.asset_manager.pygame.image.load")
def test_load_image(mock_load, manager):
    mock_image = Mock(spec=pygame.Surface)
    mock_load.return_value = mock_image

    manager.load_image("assets/player.png", "player")

    assert manager._images["player"] is mock_image
    mock_load.assert_called_once_with("assets/player.png")


@patch("core.asset_manager.pygame.image.load")
def test_load_image_duplicate(mock_load, manager):
    manager._images["player"] = Mock(spec=pygame.Surface)

    with pytest.raises(ValueError, match="Image with player"):
        manager.load_image("assets/player.png", "player")

    mock_load.assert_not_called()


@patch("core.asset_manager.pygame.image.load")
def test_load_image_pygame_error(mock_load, manager):
    mock_load.side_effect = pygame.error("Invalid image")

    with pytest.raises(pygame.error, match="Invalid image"):
        manager.load_image("invalid.png", "invalid")

    assert "invalid" not in manager._images


@patch("core.asset_manager.pygame.image.load")
def test_load_multiple_images(mock_load, manager):
    image1 = Mock(spec=pygame.Surface)
    image2 = Mock(spec=pygame.Surface)

    mock_load.side_effect = [image1, image2]

    manager.load_image("player.png", "player")
    manager.load_image("enemy.png", "enemy")

    assert manager._images == {
        "player": image1,
        "enemy": image2
    }

    assert mock_load.call_count == 2


# =========================
# Image retrieval
# =========================

def test_get_image(manager):
    mock_image = Mock(spec=pygame.Surface)
    manager._images["player"] = mock_image

    assert manager.get_image("player") is mock_image


def test_get_image_not_found(manager):
    with pytest.raises(ValueError, match="Name not found"):
        manager.get_image("unknown")


def test_get_image_does_not_modify_dictionary(manager):
    with pytest.raises(ValueError):
        manager.get_image("unknown")

    assert manager._images == {}


# =========================
# Image folder loading
# =========================

@patch.object(AssetManager, "load_image")
def test_load_art_folder(mock_load, manager, tmp_path):
    (tmp_path / "player.png").touch()
    (tmp_path / "enemy.png").touch()
    (tmp_path / "background.jpg").touch()
    (tmp_path / "music.wav").touch()

    manager.load_art_folder(str(tmp_path))

    assert mock_load.call_count == 2


@patch.object(AssetManager, "load_image")
def test_load_art_folder_case_insensitive(mock_load, manager, tmp_path):
    (tmp_path / "player.PNG").touch()
    (tmp_path / "enemy.Png").touch()
    (tmp_path / "background.PnG").touch()

    manager.load_art_folder(str(tmp_path))

    assert mock_load.call_count == 3


@patch.object(AssetManager, "load_image")
def test_load_art_folder_exceptions(mock_load, manager, tmp_path):
    (tmp_path / "debug_player.png").touch()
    (tmp_path / "test_enemy.png").touch()
    (tmp_path / "player.png").touch()

    manager.EXCEPTIONS = ["debug", "test"]

    manager.load_art_folder(str(tmp_path))

    mock_load.assert_called_once_with(
        os.path.join(str(tmp_path), "player.png"),
        "player"
    )


@patch.object(AssetManager, "load_image")
def test_load_art_folder_nested(mock_load, manager, tmp_path):
    nested = tmp_path / "characters"
    nested.mkdir()

    (nested / "enemy.png").touch()

    manager.load_art_folder(str(tmp_path))

    mock_load.assert_called_once_with(
        os.path.join(str(nested), "enemy.png"),
        "enemy"
    )


@patch.object(AssetManager, "load_image")
def test_load_art_folder_empty(mock_load, manager, tmp_path):
    manager.load_art_folder(str(tmp_path))

    mock_load.assert_not_called()


@patch.object(AssetManager, "load_image")
def test_load_art_folder_multiple_nested(mock_load, manager, tmp_path):
    folder1 = tmp_path / "characters"
    folder2 = tmp_path / "backgrounds"

    folder1.mkdir()
    folder2.mkdir()

    (folder1 / "player.png").touch()
    (folder2 / "forest.png").touch()

    manager.load_art_folder(str(tmp_path))

    assert mock_load.call_count == 2


# =========================
# Sound loading
# =========================

@patch("core.asset_manager.pygame.mixer.Sound")
def test_load_sound(mock_sound, manager):
    mock_sound_instance = Mock()
    mock_sound.return_value = mock_sound_instance

    manager.load_sound("assets/jump.wav", "jump")

    assert manager._sounds["jump"] is mock_sound_instance
    mock_sound.assert_called_once_with("assets/jump.wav")


@patch("core.asset_manager.pygame.mixer.Sound")
def test_load_sound_duplicate(mock_sound, manager):
    manager._sounds["jump"] = Mock()

    with pytest.raises(ValueError, match="Sound with jump"):
        manager.load_sound("assets/jump.wav", "jump")

    mock_sound.assert_not_called()


@patch("core.asset_manager.pygame.mixer.Sound")
def test_load_sound_pygame_error(mock_sound, manager):
    mock_sound.side_effect = pygame.error("Invalid sound")

    with pytest.raises(pygame.error, match="Invalid sound"):
        manager.load_sound("invalid.wav", "invalid")

    assert "invalid" not in manager._sounds


@patch("core.asset_manager.pygame.mixer.Sound")
def test_load_multiple_sounds(mock_sound, manager):
    sound1 = Mock()
    sound2 = Mock()

    mock_sound.side_effect = [sound1, sound2]

    manager.load_sound("jump.wav", "jump")
    manager.load_sound("explosion.wav", "explosion")

    assert manager._sounds == {
        "jump": sound1,
        "explosion": sound2
    }

    assert mock_sound.call_count == 2


# =========================
# Sound retrieval
# =========================

def test_get_sound(manager):
    mock_sound = Mock()
    manager._sounds["jump"] = mock_sound

    assert manager.get_sound("jump") is mock_sound


def test_get_sound_not_found(manager):
    with pytest.raises(ValueError, match="Name not found"):
        manager.get_sound("unknown")


def test_get_sound_does_not_modify_dictionary(manager):
    with pytest.raises(ValueError):
        manager.get_sound("unknown")

    assert manager._sounds == {}


# =========================
# Sound folder loading
# =========================

@patch.object(AssetManager, "load_sound")
def test_load_sound_folder(mock_load, manager, tmp_path):
    (tmp_path / "jump.wav").touch()
    (tmp_path / "explosion.wav").touch()
    (tmp_path / "music.mp3").touch()

    manager.load_sound_folder(str(tmp_path))

    assert mock_load.call_count == 2


@patch.object(AssetManager, "load_sound")
def test_load_sound_folder_case_insensitive(mock_load, manager, tmp_path):
    (tmp_path / "jump.WAV").touch()
    (tmp_path / "explosion.Wav").touch()

    manager.load_sound_folder(str(tmp_path))

    assert mock_load.call_count == 2


@patch.object(AssetManager, "load_sound")
def test_load_sound_folder_exceptions(mock_load, manager, tmp_path):
    (tmp_path / "debug.wav").touch()
    (tmp_path / "test.wav").touch()
    (tmp_path / "jump.wav").touch()

    manager.EXCEPTIONS = ["debug", "test"]

    manager.load_sound_folder(str(tmp_path))

    mock_load.assert_called_once_with(
        os.path.join(str(tmp_path), "jump.wav"),
        "jump"
    )


@patch.object(AssetManager, "load_sound")
def test_load_sound_folder_nested(mock_load, manager, tmp_path):
    nested = tmp_path / "sounds"
    nested.mkdir()

    (nested / "jump.wav").touch()

    manager.load_sound_folder(str(tmp_path))

    mock_load.assert_called_once_with(
        os.path.join(str(nested), "jump.wav"),
        "jump"
    )


@patch.object(AssetManager, "load_sound")
def test_load_sound_folder_empty(mock_load, manager, tmp_path):
    manager.load_sound_folder(str(tmp_path))

    mock_load.assert_not_called()


@patch.object(AssetManager, "load_sound")
def test_load_sound_folder_multiple_nested(mock_load, manager, tmp_path):
    folder1 = tmp_path / "effects"
    folder2 = tmp_path / "music"

    folder1.mkdir()
    folder2.mkdir()

    (folder1 / "jump.wav").touch()
    (folder2 / "theme.wav").touch()

    manager.load_sound_folder(str(tmp_path))

    assert mock_load.call_count == 2


# =========================
# Independence tests
# =========================

def test_image_and_sound_names_are_independent(manager):
    image = Mock(spec=pygame.Surface)
    sound = Mock()

    manager._images["asset"] = image
    manager._sounds["asset"] = sound

    assert manager.get_image("asset") is image
    assert manager.get_sound("asset") is sound


def test_exceptions_are_shared_between_folder_loaders(manager, tmp_path):
    (tmp_path / "debug.png").touch()
    (tmp_path / "debug.wav").touch()

    manager.EXCEPTIONS = ["debug"]

    with patch.object(manager, "load_image") as mock_image, \
         patch.object(manager, "load_sound") as mock_sound:

        manager.load_art_folder(str(tmp_path))
        manager.load_sound_folder(str(tmp_path))

        mock_image.assert_not_called()
        mock_sound.assert_not_called()
