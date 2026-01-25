from dataclasses import dataclass
from typing import Self, Tuple


Indx = Tuple[int, int, int]


@dataclass
class Vec2:
    u: float
    v: float


@dataclass
class Vec3:
    x: float
    y: float
    z: float

    def ortho_project(self) -> Tuple[Vec2, float]:
        return Vec2(u=self.x, v=self.y), self.z

    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def __getitem__(self, indx: int) -> float:
        return self.to_tuple()[indx]

    def scale(self, x: float, y: float, z: float) -> Self:
        return Vec3(self.x * x, self.y * y, self.z * z)  # type: ignore
