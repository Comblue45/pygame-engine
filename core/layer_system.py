from core.entity import Entity

class LayerSystem:

    def __init__(self) -> None:
        self._layers: dict[int, list[Entity]] = {}

    def add_layer(self, layer: int) -> None:
        if layer in self._layers:
            raise ValueError("Layer already exists")

        self._layers[layer] = []

    def remove_layer(self, layer: int) -> None:
        if not layer in self._layers:
            raise ValueError("Layer not found")
        
        del self._layers[layer]

    def add_entity(self, entity: Entity, layer: int) -> None:
        if not layer in self._layers:
            self.add_layer(layer)
        if entity in self._layers[layer]:
            raise ValueError("Entity already in layer")
        
        self._layers[layer].append(entity)

    def set_entity_layer(self, layer: int, entity: Entity) -> None:
        if layer == entity.layer:
            return
        if not layer in self._layers:
            raise ValueError("Layer nout found")
        if not entity in self._layers[entity._layer]:
            raise ValueError("Entity not found in layer")

        self.remove_entity(entity)
        self.add_entity(entity, layer)

        entity._layer = layer

    def remove_entity(self, entity: Entity) -> None:
        layer = entity._layer

        if not layer in self._layers:
            raise ValueError("Layer not found")
        if not entity in self._layers[layer]:
            raise ValueError("Entity not found in layer")

        self._layers[layer].remove(entity)

    def rendering_iteratable(self) -> list[Entity]:
        rendering_iterable = []

        for key in sorted(self._layers.keys()):
            rendering_iterable.extend(self._layers[key])

        return rendering_iterable