import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from . import MM_PER_STUD, ROBLOX_MAX_TRIANGLES


@dataclass
class AssetTask:
    name: str
    description: str
    size_studs: tuple[float, float, float]
    parts: list[str] = field(default_factory=list)
    moving: list[str] = field(default_factory=list)
    materials: list[str] = field(default_factory=list)
    style: str = ""
    max_triangles: int = 5000

    def __post_init__(self):
        if not self.name.isidentifier():
            raise ValueError(f"name must be a snake_case identifier, got {self.name!r}")
        if len(self.size_studs) != 3 or any(s <= 0 for s in self.size_studs):
            raise ValueError("size_studs needs three positive numbers: width, depth, height")
        if not 0 < self.max_triangles <= ROBLOX_MAX_TRIANGLES:
            raise ValueError(f"max_triangles must be between 1 and {ROBLOX_MAX_TRIANGLES}")
        self.size_studs = tuple(self.size_studs)

    @property
    def size_mm(self) -> tuple[float, ...]:
        return tuple(round(s * MM_PER_STUD) for s in self.size_studs)

    @classmethod
    def load(cls, path: str | Path) -> "AssetTask":
        with open(path, "rb") as f:
            return cls(**tomllib.load(f))
