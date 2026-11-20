import importlib.util
from pathlib import Path
from typing import Any

class ContentManager:

    def __init__(self) -> None:
        self._content: dict[str, list[Any]] = {}

    def add_type(self, content_type: str) -> None:
        if content_type in self._content:
            raise ValueError("Content type already added")
        
        self._content[content_type] = []

    def register(self, content_type: str, content: Any) -> None:
        if not content_type in self._content:
            self.add_type(content_type)
        
        self._content[content_type].append(content)

    def get_by_type(self, content_type: str) -> list[Any]:
        if not content_type in self._content:
            raise ValueError("Content type not found")

        return self._content[content_type].copy()

    def load(self, folder: str | Path) -> None:
        folder = Path(folder)

        for file in folder.rglob("*.py"):
            if file.name == "__init__.py":
                continue

            self._load_file(file, self)

    def _load_file(self, file: Path, instance: object) -> None:
        module_name = f"_dynamic_{file.stem}_{abs(hash(file.resolve()))}"

        spec = importlib.util.spec_from_file_location(
            module_name, file
        )

        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load {file}")

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        register = getattr(module, "register", None)

        if callable(register):
            register(instance)