from __future__ import annotations

from typing import TYPE_CHECKING

from collections.abc import Callable

import pygame

from core.id_manager import IDManager

if TYPE_CHECKING:
	from core.application import Application

class Entity:

	def __init__(
			self,
			position: pygame.Vector2 | None = None,
			parent: Entity | None = None,
			children: list[Entity] | None = None,
			surface: pygame.Surface | None = None,
			tags: set[str] | None = None,
			layer: int = 0,
			box: tuple[int, int] = (0, 0),
			shape_offset: pygame.Vector2 | None = None
		) -> None:
		self.id = IDManager.get_next_id()

		self.position = position.copy() if position is not None else pygame.Vector2(0,0)

		self.surface = surface

		self.box = box
		self.shape_offset = shape_offset.copy() if shape_offset is not None else pygame.Vector2(0,0)

		self.parent = None
		self.children: list[Entity] = []

		self.set_parent(parent)
		if children:
			for child in children:
				self.add_child(child)

		self._tags = tags.copy() if tags is not None else set()
		self._layer: int = layer

		self._initialized = False
		self.app: Application

		self._on_ready: list[Callable] = []
		self._event_map: dict[str, Callable] = {}

	def set_parent(self, parent: Entity | None) -> None:
		if parent is self.parent:
			return

		if parent is self:
			raise ValueError("Entity can't be its own parent")

		if parent in self.children:
			raise ValueError(
				"Entity can't be child and parent of an entity at the same time"
			)

		if self.parent is not None:
			self.parent.children.remove(self)

		self.parent = parent

		if parent is not None:
			parent.children.append(self)

	def add_child(self, child: Entity) -> None:
		if child in self.children:
			return

		if child is self:
			raise ValueError("Entity can't be it's own child")
		if child is self.parent:
			raise ValueError("Entity can't be child and parent of an entity at the same time")

		child.set_parent(self)

	def remove_child(self, child: Entity) -> None:
		if not child in self.children:
			raise ValueError("Child not found in entity's children")

		child.set_parent(None)

	def clear_hirachy(self) -> None:
		self.set_parent(None)

		for child in self.children.copy():
			self.remove_child(child)

	@property
	def world_position(self) -> pygame.Vector2:
		if self.parent is not None:
			return self.position + self.parent.world_position
		else:
			return self.position.copy()
	@world_position.setter
	def world_position(self, world_position: pygame.Vector2) -> None:
		if self.parent is None:
			self.position = world_position.copy()
		else:
			self.position = world_position - self.parent.world_position

	@property
	def screen_position(self) -> pygame.Vector2:
		if self._initialized:
			return self.world_position - self.app.camera_offset
		else:
			print(f"Warning (Entity:{[self.id]}|[NAME ATTRIBUTE]): The screen position of an entity before intialization might be invalid")
			return self.world_position
	@screen_position.setter
	def screen_position(self, screen_position: pygame.Vector2) -> None:
		if self._initialized:
			self.world_position = screen_position + self.app.camera_offset
		else:
			print(f"Warning (Entity:{[self.id]}|[NAME ATTRIBUTE]): The screen position of an entity before intialization might be invalid")
			self.world_position = screen_position

	def setup(self, application: Application) -> None:
		if self._initialized:
			return

		self._initialized = True
		self.app = application

		self.app.layer_system.add_entity(self, self._layer)
		self._update_tags()

		self.app.event_system.add_entity(self)

	def internal_ready(self) -> None:
		for callable in self._on_ready:
			callable()

	def ready(self) -> None:
		pass

	def before_update(self) -> None:
		pass

	def update(self) -> None:
		pass

	def after_update(self) -> None:
		pass

	def destroy(self) -> None:
		self.app.remove_entity(self)

	@property
	def tags(self) -> set[str]:
		return self._tags.copy()
	@tags.setter
	def tags(self, tags: set[str]) -> None:
		self._tags = tags.copy()

		if self._initialized:
			self._update_tags()

	def add_tag(self, tag: str) -> None:
		if tag in self._tags:
			raise ValueError("Tag was already added")

		self._tags.add(tag)

		if self._initialized:
			self.app.tag_system.add_entity_to_tag(tag, self)

	def remove_tag(self, tag: str) -> None:
		if not tag in self.tags:
			raise ValueError("Tag not found")
		
		self._tags.remove(tag)

		if self._initialized:
			self.app.tag_system.remove_entity_from_tag(tag, self)

	def _update_tags(self) -> None:
		self.app.tag_system.remove_entity(self)
		for tag in self._tags:
			self.app.tag_system.add_entity_to_tag(tag, self)

	@property
	def layer(self) -> int:
		return self._layer
	@layer.setter
	def layer(self, layer: int) -> None:
		if layer == self._layer:
			return

		if self._initialized:
			self.app.layer_system.set_entity_layer(layer, self)
		
		self._layer = layer

	def add_callback(self, event: str, callback: Callable) -> None:
		if event in self._event_map:
			raise ValueError("Callback already added")
		
		self._event_map[event] = callback

		if self._initialized:
			self.app.event_system.update_entity(self, list(self._event_map.keys()))

	def overwrite_callback(self, event: str, callback: Callable) -> None:
		if not event in self._event_map:
			raise ValueError("Callback not found")
		
		self._event_map[event] = callback

		if self._initialized:
			self.app.event_system.update_entity(self, list(self._event_map.keys()))

	def remove_callback(self, event: str) -> None:
		if not event in self._event_map:
			raise ValueError("Callback not found")
		
		del self._event_map[event]

		if self._initialized:
			self.app.event_system.update_entity(self, list(self._event_map.keys()))

	def remove_all_callbacks(self) -> None:
		self._event_map.clear()

		if self._initialized:
			self.app.event_system.update_entity(self, [])

	def collide(self, other_entity: Entity) -> bool:
		return self._aabb_vs_aabb(self.collision_position, self.box, other_entity.collision_position, other_entity.box)

	def collide_point(self, point: pygame.Vector2) -> bool:
		return self._point_vs_aabb(point, self.collision_position, self.box)

	@property
	def collision_position(self) -> pygame.Vector2:
		return self.world_position + self.shape_offset

	def _aabb_vs_aabb(self, a_pos: pygame.Vector2, a_size: tuple[int, int], b_pos: pygame.Vector2, b_size: tuple[int, int]) -> bool:
		WIDTH = 0
		HEIGHT = 1
		return (
        	a_pos.x < b_pos.x + b_size[WIDTH] and
        	a_pos.x + a_size[WIDTH] > b_pos.x and
        	a_pos.y < b_pos.y + b_size[HEIGHT] and
        	a_pos.y + a_size[HEIGHT] > b_pos.y
    	)

	def _point_vs_aabb(self, point: pygame.Vector2, pos: pygame.Vector2, size: tuple[int, int]):
		WIDTH = 0
		HEIGHT = 1
		return (
        	pos.x <= point.x <= pos.x + size[WIDTH] and
        	pos.y <= point.y <= pos.y + size[HEIGHT]
    	)