import pygame
import os

class AssetManager:

    def __init__(self) -> None:
        self._images: dict[str, pygame.Surface] = {}
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._fonts: dict[str, str] = {}

        self.EXCEPTIONS = []

    def load_image(self, file_path: str, name: str) -> None:
        if name in self._images:
            # Error message more detailed to make deebuging easier
            raise ValueError(f"Image with {name} ({file_path}) already exits")

        self._images[name] = pygame.image.load(file_path)

    def load_art_folder(self, folder_path: str) -> None:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(".png") and not any(
                    file.startswith(exception) for exception in self.EXCEPTIONS
                ):
                    file_path = os.path.join(root, file)
                    file_name = os.path.splitext(file)[0]
                    self.load_image(file_path, file_name)

    def get_image(self, name: str) -> pygame.Surface:
        if not name in self._images:
            raise ValueError("Name not found")

        return self._images[name]


    def load_sound(self, file_path: str, name: str) -> None:
        if name in self._sounds:
            # Error message more detailed to make deebuging easier
            raise ValueError(f"Sound with {name} ({file_path}) already exits")
        
        self._sounds[name] = pygame.mixer.Sound(file_path)

    def load_sound_folder(self, folder_path: str) -> None:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(".wav") and not any(
                    file.startswith(exception) for exception in self.EXCEPTIONS
                ):
                    file_path = os.path.join(root, file)
                    file_name = os.path.splitext(file)[0]
                    self.load_sound(file_path, file_name)

    def get_sound(self, name: str) -> pygame.mixer.Sound:
        if not name in self._sounds:
            raise ValueError("Name not found")

        return self._sounds[name]


    def load_font(self, file_path: str, name: str) -> None:
        if name in self._fonts:
            # Error message more detailed to make deebuging easier
            raise ValueError(f"Font with {name} ({file_path}) already exits")
        
        self._fonts[name] = file_path

    def load_font_folder(self, folder_path: str, size: int = 30) -> None:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                if file.lower().endswith(".ttf") and not any(
                    file.startswith(exception) for exception in self.EXCEPTIONS
                ):
                    file_path = os.path.join(root, file)
                    file_name = os.path.splitext(file)[0]
                    self.load_font(file_path, file_name)

    def get_font(self, name: str) -> str:
        if not name in self._fonts:
            raise ValueError("Name not found")

        return self._fonts[name]