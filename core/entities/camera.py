from pygame import Vector2

from ..entity import Entity

class Camera(Entity):

    def center_to_parent_and_window(self) -> None:
        X = 0
        Y = 1

        WIDTH = 0
        HEIGHT = 1

        if self._initialized:
            parent_surface_offset = (0,0)

            if self.parent is not None:
                if self.parent.surface is not None:
                    parent_surface_offset = (self.parent.surface.size[WIDTH] / 2, self.parent.surface.size[HEIGHT] / 2)

            self.position = Vector2(-self.app._window_size[X] / 2 + parent_surface_offset[X], -self.app._window_size[Y] / 2 + parent_surface_offset[Y])
        else:
            if not self.center_to_parent_and_window in self._on_ready:
                self._on_ready.append(self.center_to_parent_and_window)

    def before_update(self) -> None:
        super().before_update()
        self.app.camera_offset = self.world_position