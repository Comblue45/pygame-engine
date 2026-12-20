from __future__ import annotations

from typing import TYPE_CHECKING

from collections.abc import Callable

import math

import pygame

from .id_manager import IDManager

if TYPE_CHECKING:
	from engine.core.application import Application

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
			shape_offset: pygame.Vector2 | None = None,
			entity_type: str = "Entity",
			event_name: str | None = None,
			ignore_camera: bool = False,
			visible: bool = True,
			scale: float = 1.0
		) -> None:
		self.id = IDManager.get_next_id()

		self.position = position.copy() if position is not None else pygame.Vector2(0,0)

		self._original_surface = surface
		self._surface = None # Gets set by _resize_surface
		self._scale = scale
		self._resize_surface()
		self.visible = visible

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

		self.type = entity_type
		self.EVENT_NAME = event_name if event_name is not None else f"Entity_{self.id}"

		self._ignore_camera = ignore_camera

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
	def surface(self) -> pygame.Surface | None:
		return self._surface
	@surface.setter
	def surface(self, surface: pygame.Surface) -> None:
		self._original_surface = surface.copy() if surface is not None else surface
		self._resize_surface()

	@property
	def scale(self) -> float:
		return self._scale
	@scale.setter
	def scale(self, scale: float) -> None:
		self._scale = scale
		self._resize_surface()

	def _resize_surface(self) -> None:
		if self._original_surface is not None:
			self._surface = pygame.transform.scale_by(self._original_surface, self.scale)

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
		if self._initialized and (not self._ignore_camera):
			return self.world_position - self.app.camera_offset
		else:
			if not self._ignore_camera:
				print(f"Warning (Entity:{[self.id]}|[NAME ATTRIBUTE]): The screen position of an entity before intialization might be invalid")
			return self.world_position
	@screen_position.setter
	def screen_position(self, screen_position: pygame.Vector2) -> None:
		if self._initialized and (not self._ignore_camera):
			self.world_position = screen_position + self.app.camera_offset
		else:
			if not self._ignore_camera:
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

	def screen_collide_point(self, point: pygame.Vector2) -> bool:
		return self._point_vs_aabb(point, self.screen_collision_position, self.box)

	@property
	def collision_position(self) -> pygame.Vector2:
		return self.world_position + self.shape_offset
	@property
	def screen_collision_position(self) -> pygame.Vector2:
		return self.screen_position + self.shape_offset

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

	def resolve_collision_x(self, other_entity: Entity) -> None:
		if self.right > other_entity.left and self.left < other_entity.left:
			self.right = other_entity.left
		elif self.left < other_entity.right and self.right > other_entity.right:
			self.left = other_entity.right

	def resolve_collision_y(self, other_entity: Entity) -> None:
		if self.bottom > other_entity.top and self.top < other_entity.top:
			self.bottom = other_entity.top
		elif self.top < other_entity.bottom and self.bottom > other_entity.bottom:
			self.top = other_entity.bottom

	@property
	def width(self) -> int:
		return self.box[0]

	@width.setter
	def width(self, width: int) -> None:
		self.box = (width, self.box[1])

	@property
	def height(self) -> int:
		return self.box[1]

	@height.setter
	def height(self, height: int) -> None:
		self.box = (self.box[0], height)

	@property
	def size(self) -> pygame.Vector2:
		return pygame.Vector2(self.width, self.height)

	@size.setter
	def size(self, size: pygame.Vector2) -> None:
		self.box = (int(size.x), int(size.y))

	@property
	def left(self) -> float:
		return self.world_position.x + self.shape_offset.x

	@left.setter
	def left(self, left: float) -> None:
		world_position = self.world_position
		world_position.x = left - self.shape_offset.x
		self.world_position = world_position

	@property
	def right(self) -> float:
		return self.left + self.width

	@right.setter
	def right(self, right: float) -> None:
		self.left = right - self.width

	@property
	def top(self) -> float:
		return self.world_position.y + self.shape_offset.y

	@top.setter
	def top(self, top: float) -> None:
		world_position = self.world_position
		world_position.y = top - self.shape_offset.y
		self.world_position = world_position

	@property
	def bottom(self) -> float:
		return self.top + self.height

	@bottom.setter
	def bottom(self, bottom: float) -> None:
		self.top = bottom - self.height

	@property
	def centerx(self) -> float:
		return self.left + self.width / 2

	@centerx.setter
	def centerx(self, centerx: float) -> None:
		self.left = centerx - self.width / 2

	@property
	def centery(self) -> float:
		return self.top + self.height / 2

	@centery.setter
	def centery(self, centery: float) -> None:
		self.top = centery - self.height / 2

	@property
	def center(self) -> pygame.Vector2:
		return pygame.Vector2(self.centerx, self.centery)

	@center.setter
	def center(self, center: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = center.x - self.width / 2 - self.shape_offset.x
		world_position.y = center.y - self.height / 2 - self.shape_offset.y
		self.world_position = world_position

	@property
	def topleft(self) -> pygame.Vector2:
		return pygame.Vector2(self.left, self.top)

	@topleft.setter
	def topleft(self, topleft: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = topleft.x - self.shape_offset.x
		world_position.y = topleft.y - self.shape_offset.y
		self.world_position = world_position

	@property
	def topright(self) -> pygame.Vector2:
		return pygame.Vector2(self.right, self.top)

	@topright.setter
	def topright(self, topright: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = topright.x - self.width - self.shape_offset.x
		world_position.y = topright.y - self.shape_offset.y
		self.world_position = world_position

	@property
	def bottomleft(self) -> pygame.Vector2:
		return pygame.Vector2(self.left, self.bottom)

	@bottomleft.setter
	def bottomleft(self, bottomleft: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = bottomleft.x - self.shape_offset.x
		world_position.y = bottomleft.y - self.height - self.shape_offset.y
		self.world_position = world_position

	@property
	def bottomright(self) -> pygame.Vector2:
		return pygame.Vector2(self.right, self.bottom)

	@bottomright.setter
	def bottomright(self, bottomright: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = bottomright.x - self.width - self.shape_offset.x
		world_position.y = bottomright.y - self.height - self.shape_offset.y
		self.world_position = world_position

	@property
	def midtop(self) -> pygame.Vector2:
		return pygame.Vector2(self.centerx, self.top)

	@midtop.setter
	def midtop(self, midtop: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = midtop.x - self.width / 2 - self.shape_offset.x
		world_position.y = midtop.y - self.shape_offset.y
		self.world_position = world_position

	@property
	def midbottom(self) -> pygame.Vector2:
		return pygame.Vector2(self.centerx, self.bottom)

	@midbottom.setter
	def midbottom(self, midbottom: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = midbottom.x - self.width / 2 - self.shape_offset.x
		world_position.y = midbottom.y - self.height - self.shape_offset.y
		self.world_position = world_position

	@property
	def midleft(self) -> pygame.Vector2:
		return pygame.Vector2(self.left, self.centery)

	@midleft.setter
	def midleft(self, midleft: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = midleft.x - self.shape_offset.x
		world_position.y = midleft.y - self.height / 2 - self.shape_offset.y
		self.world_position = world_position

	@property
	def midright(self) -> pygame.Vector2:
		return pygame.Vector2(self.right, self.centery)

	@midright.setter
	def midright(self, midright: pygame.Vector2) -> None:
		world_position = self.world_position
		world_position.x = midright.x - self.width - self.shape_offset.x
		world_position.y = midright.y - self.height / 2 - self.shape_offset.y
		self.world_position = world_position

	def get_box_by_surface(self) -> tuple[int, int]:
		if self.surface:
			return (self.surface.get_width(), self.surface.get_height())
		else:
			return (0, 0)

	def update_box_by_surface(self) -> None:
		self.box = self.get_box_by_surface()

	def show(self) -> None:
		self.visible = True
		for child in self.children:
			child.show()

	def hide(self) -> None:
		self.visible = False
		for child in self.children:
			child.hide()

	def toogle_visibilty(self) -> None:
		self.visible = not self.visible
		for child in self.children:
			child._set_visbilty_with_hirachy(self.visible)

	def _set_visbilty_with_hirachy(self, visible: bool) -> None:
		self.visible = visible
		for child in self.children:
			child._set_visbilty_with_hirachy(visible)