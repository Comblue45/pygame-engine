from __future__ import annotations

from typing import TYPE_CHECKING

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
			surface: pygame.Surface | None = None
		) -> None:
		self.id = IDManager.get_next_id()

		self.position = position.copy() if position is not None else pygame.Vector2(0,0)

		self.surface = surface

		self.parent = None
		self.children: list[Entity] = []

		self.set_parent(parent)
		if children:
			for child in children:
				self.add_child(child)

		self._initialized = False
		self.app: Application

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

	# Currently screen_position == world_position (there is no camera system yet)
	@property
	def screen_position(self) -> pygame.Vector2:
		return self.world_position
	@screen_position.setter
	def screen_position(self, screen_position: pygame.Vector2) -> None:
		self.world_position = screen_position

	def setup(self, application: Application) -> None:
		if self._initialized:
			return

		self._initialized = True
		self.app = application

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
