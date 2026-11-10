from pygame import Vector2

from ..core.entity import Entity

class GUIWidget(Entity):

    def __init__(
        self,
        aligment: tuple[int | None, int | None] = (None, None),
        aligment_surface_size: tuple[int, int] = (0, 0),
        *args,
        **kwargs
        ) -> None:
        self._aligment = aligment
        self._aligment_surface_size = aligment_surface_size
        super().__init__(*args, **kwargs, ignore_camera=True)

    @property
    def aligment_surface_size(self) -> tuple[int, int]:
        return self._aligment_surface_size
    @aligment_surface_size.setter
    def aligment_surface_size(self, aligment_surface_size) -> None:
        self._aligment_surface_size = aligment_surface_size
        self._update_position_by_aligment()

    @property
    def aligment(self) -> tuple[int | None, int | None]:
        return self._aligment
    @aligment.setter
    def aligment(self, aligment: tuple[int | None, int | None]) -> None:
        self._aligment = aligment
        self._update_position_by_aligment()

    def update_aligment(self) -> None:
        self._update_position_by_aligment()

    def _update_position_by_aligment(self) -> None:
        X = 0
        Y = 1
        aligment_dict_x = {
            0: 0,
            1: (self._aligment_surface_size[X] - self.surface.get_width()) // 2 if self.surface else self._aligment_surface_size[X] // 2,
            2: self._aligment_surface_size[X],
            None: self.position.x
        }
        aligment_dict_y = {
            0: 0,
            1: (self._aligment_surface_size[Y] - self.surface.get_height()) // 2 if self.surface else self._aligment_surface_size[Y] // 2,
            2: self._aligment_surface_size[Y],
            None: self.position.y
        }

        # adx + lp - adx if lp - adx else adx
        # ady + lp - ady if lp - ady else ady
        self.position = Vector2(aligment_dict_x[self.aligment[X]],
                        aligment_dict_y[self.aligment[Y]])