from dataclasses import dataclass
from typing import List, Self, Tuple
import math

Indx = Tuple[int, int, int]


@dataclass
class Vec2:
    u: float
    v: float

    @property
    def x(self) -> float:
        return self.u

    @property
    def y(self) -> float:
        return self.v


@dataclass
class Vec3:
    x: float
    y: float
    z: float

    @staticmethod
    def zero() -> "Vec3":
        return Vec3(0.0, 0.0, 0.0)

    def normalized(self) -> "Vec3":
        norm = math.sqrt(self.x**2 + self.y**2 + self.z**2)
        return (1.0 / norm) * self

    def dot(self, v: "Vec3") -> float:
        return (self.x * v.x) + (self.y * v.y) + (self.z * v.z)

    def ortho_project(self, width: float, height: float) -> Tuple[Vec2, float]:
        p = Vec2((self.x + 1) * width / 2, (1 - self.y) * height / 2)
        z = (self.z + 1) * 255 / 2.0
        return (p, z)

    def perspective_project(
        self, c: float, width: float = 255, height: float = 255
    ) -> Self:
        den = 1 / (1 - self.z / c)
        Pn = Vec3(x=self.x * den, y=self.y * den, z=self.z)

        return Vec3(
            (Pn.x + 1) * width / 2, (1 - Pn.y) * height / 2, (Pn.z + 1) * 255 / 2.0
        )  # type: ignore

    def perspective_scale(self, c: float = 3.0):
        den = 1 / (1 - self.z / c)
        return Vec3(self.x * den, self.y * den, self.z)

    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.x, self.y, self.z)

    def __getitem__(self, indx: int) -> float:
        return self.to_tuple()[indx]

    def scale(self, x: float, y: float, z: float) -> "Vec3":
        return Vec3(self.x * x, self.y * y, self.z * z)  # type: ignore

    def translate(self, px: float = 0.0, py: float = 0.0, pz: float = 0.0) -> "Vec3":
        return Vec3(self.x + px, self.y + py, self.z + pz)  # type: ignore

    def __add__(self, p: "Vec3") -> "Vec3":
        return Vec3(self.x + p.x, self.y + p.y, self.z + p.z)  # type: ignore

    def __sub__(self, p: "Vec3") -> "Vec3":
        return Vec3(self.x - p.x, self.y - p.y, self.z - p.z)  # type: ignore

    def __mul__(self, x: float) -> "Vec3":
        return Vec3(self.x * x, self.y * x, self.z * x)

    def __rmul__(self, x: float) -> "Vec3":
        return Vec3(self.x * x, self.y * x, self.z * x)

    def to_Vec2(self) -> Tuple[Vec2, float]:
        return Vec2(self.x, self.y), self.z


def vec3_from_list(bfr: List[float]) -> Vec3:
    return Vec3(x=bfr[0], y=bfr[1], z=bfr[2])


def add_vec(A: Vec3, B: Vec3) -> Vec3:
    return Vec3(A.x + B.x, A.y + B.y, A.z + B.z)


def cross(p1: Vec3, p2: Vec3) -> Vec3:
    return Vec3(
        x=p1.y * p2.z - p1.z * p2.y,
        y=p1.z * p2.x - p1.x * p2.z,
        z=(p1.x * p2.y - p1.y * p2.x),
    )


def mult_scalar(a: float, v: Vec3) -> Vec3:
    return Vec3(x=a * v.x, y=a * v.y, z=a * v.z)


def normalized(v1: Vec3) -> Vec3:
    v_norm = math.sqrt(v1.x**2 + v1.y**2 + v1.z**2)

    return Vec3(x=v1.x / v_norm, y=v1.y / v_norm, z=v1.z / v_norm)


def area_triangle(A: Vec2, B: Vec2, C: Vec2) -> float:
    x1 = B.x - A.x
    y1 = B.y - A.y

    x2 = C.x - A.x
    y2 = C.y - A.y

    area = 1 / 2 * (x1 * y2 - y1 * x2)
    return area


def Barycentric_Cords(P: Vec2, A: Vec2, B: Vec2, C: Vec2) -> Vec3:
    area = area_triangle(A, B, C)
    if area == 0:
        return Vec3(-1, -1, -1)

    area_inv = 1 / area
    u = area_triangle(P, B, C) * area_inv
    v = area_triangle(P, C, A) * area_inv

    w = 1 - (u + v)

    return Vec3(u, v, w)


import unittest


class TestBaryCentric(unittest.TestCase):
    def test_area(self):
        A = Vec2(-1.0, 0.0)
        B = Vec2(1.0, 0.0)
        C = Vec2(1.0, 1.0)

        assert area_triangle(A, B, C) == 1.0

    def test_bary(self):
        A = Vec2(-1.0, 0.0)
        B = Vec2(1.0, 0.0)
        C = Vec2(1.0, 1.0)

        bary_1 = Barycentric_Cords(Vec2(0.5, 0.5), A, B, C)
        assert (0 <= bary_1.x <= 1) and (0 <= bary_1.y <= 1) and (0 <= bary_1.z <= 1)

        bary_2 = Barycentric_Cords(Vec2(1.1, 0.0), A, B, C)
        assert not (0 <= bary_2.x <= 1 and 0 <= bary_2.y <= 1 and 0 <= bary_2.z <= 1)


@dataclass
class Vec4:
    x: float
    y: float
    z: float
    w: float

    @staticmethod
    def zeros() -> "Vec4":
        return Vec4(0.0, 0.0, 0.0, 0.0)

    def __getitem__(self, i: int) -> float:
        if i == 0:
            return self.x
        elif i == 1:
            return self.y
        elif i == 2:
            return self.z
        elif i == 3:
            return self.w
        else:
            raise (Exception("Out of bounds!!"))

    def __setitem__(self, i: int, val: float):
        if i == 0:
            self.x = val
        elif i == 1:
            self.y = val
        elif i == 2:
            self.z = val
        elif i == 3:
            self.w = val
        else:
            raise (Exception("Out of bounds!!"))

    def to_vec3(self):
        return Vec3(self.x / self.w, self.y / self.w, self.z / self.w)


def vec4_from_vec3(v: Vec3) -> Vec4:
    return Vec4(v.x, v.y, v.z, 1.0)


class Mat4:
    def __init__(self, lst: List[float]):
        assert len(lst) == 16
        self.buffer = lst

    @staticmethod
    def zeros() -> "Mat4":
        bfr = [0.0 for i in range(16)]
        return Mat4(bfr)

    def __getitem__(self, indx: Tuple[int, int]) -> float:
        i, j = indx
        return self.buffer[j * 4 + i]

    def __setitem__(self, indx: Tuple[int, int], val: float):
        i, j = indx
        self.buffer[j * 4 + i] = val

    def set_at(self, i: int, j: int, val: float):
        self.buffer[j * 4 + i] = val

    def __matmul__(self, M2: "Mat4") -> "Mat4":
        res = Mat4.zeros()
        v1 = self
        v2 = M2

        for j in range(4):
            for i in range(4):
                val = (
                    v1[i, 0] * v2[0, j]
                    + v1[i, 1] * v2[1, j]
                    + v1[i, 2] * v2[2, j]
                    + v1[i, 3] * v2[3, j]
                )
                res[i, j] = val

        return res

    @staticmethod
    def rot_y(th: float) -> "Mat4":
        sn = math.sin(th)
        cs = math.cos(th)
        return Mat4([cs, 0, sn, 0, 0, 1, 0, 0, -sn, 0, cs, 0, 0, 0, 0, 1])


def mat4_mult_vec4(m1: Mat4, v1: Vec4) -> Vec4:
    res = Vec4.zeros()
    # i = 0

    def mult_line(i: int) -> float:
        return m1[i, 0] * v1.x + m1[i, 1] * v1.y + m1[i, 2] * v1.z + m1[i, 3] * v1.w

    res.x = mult_line(0)
    res.y = mult_line(1)
    res.z = mult_line(2)
    res.w = mult_line(3)

    return res


def model_veiw(eye: Vec3, center: Vec3, up: Vec3) -> Mat4:
    n = normalized(eye - center)
    l = normalized(cross(up, n))
    m = normalized(cross(n, l))

    M_bfr = [
        l.x,
        l.y,
        l.z,
        0.0,
        m.x,
        m.y,
        m.z,
        0.0,
        n.x,
        n.y,
        n.z,
        0.0,
        0.0,
        0.0,
        0.0,
        1.0,
    ]
    M = Mat4(M_bfr)
    vw = [
        1,
        0,
        0,
        -center.x,
        0.0,
        1.0,
        0.0,
        -center.y,
        0.0,
        0.0,
        1.0,
        -center.z,
        0.0,
        0.0,
        0.0,
        1.0,
    ]
    V = Mat4(vw)
    return M @ V


def perspective(f: float):
    return Mat4(
        [
            1.0,
            0.0,
            0.0,
            0.0,
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
            0.0,
            1.0,
            0.0,
            0.0,
            0.0,
            -1.0 / f,
            1.0,
        ]
    )


def view_port(w: float, h: float):
    w_h = w / 2.0
    h_h = h / 2.0
    return Mat4(
        [w_h, 0.0, 0.0, w_h, 0.0, h_h, 0.0, h_h, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
    )


if __name__ == "__main__":
    unittest.main()
