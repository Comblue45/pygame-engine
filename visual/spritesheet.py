import pygame

class Spritesheet:

    def __init__(
        self,
        image: pygame.Surface,
        dimensions: tuple[int, int]
    ) -> None:
        if dimensions[0] <= 0 or dimensions[1] <= 0:
            raise ValueError("Sprite dimensions must be positive")

        self._image = image
        self._dimensions = dimensions

    def get_sprite(self, position: tuple[int, int]) -> pygame.Surface:
        rect = pygame.Rect(
            *position,
            *self._dimensions
        )

        if not self._image.get_rect().contains(rect):
            raise ValueError(f"Sprite rectangle {rect} is outside the spritesheet")

        return self._image.subsurface(rect).copy().convert_alpha()