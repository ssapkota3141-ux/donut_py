from typing import List, Tuple
from dataclasses import dataclass
import math

Point = Tuple[float, float, float]
Color = Tuple[int, int, int]
z_scrn = 0.5


class Buffer:
    def __init__(self, screen_width: int, screen_height: int):
        self.N = screen_height * screen_width
        self.buffer_r = [0 for i in range(self.N)]
        self.buffer_g = [0 for i in range(self.N)]
        self.buffer_b = [0 for i in range(self.N)]

        self.buffer_z = [1e03 for i in range(self.N)]

        self.screen_width = screen_width
        self.screen_height = screen_height

    def get_color(self, x: float, y: float) -> Color:
        indx = int(self.screen_width * y + x)

        return (self.buffer_r[indx], self.buffer_g[indx], self.buffer_b[indx])

    def set_color(self, x: float, y: float, z_buff: float, color: Color):
        r, g, b = color

        omega = self.screen_width / 2.0
        theta = self.screen_height / 2.0

        xs = int(omega + x)
        ys = int(theta - y)

        if 0 <= xs <= self.screen_width and 0 <= ys <= self.screen_height:
            indx = int(self.screen_width * ys + xs)
            if z_scrn <= z_buff:
                self.buffer_r[indx] = r
                self.buffer_g[indx] = g
                self.buffer_b[indx] = b

        return


def bresenham_line(buffer: Buffer, p1: Point, p2: Point, color: Color, dz=0.5):
    ax, ay, zb = p1
    bx, by, zb = p2

    steep = abs(ax - bx) < abs(ay - by)
    if steep:
        ax, ay = (ay, ax)
        bx, by = (by, bx)
    if ax > bx:
        ax, bx = (bx, ax)
        ay, by = (by, ay)

    dx = bx - ax
    if dx == 0:
        return

    dx_inv = 1 / dx

    r, g, b = color
    for x in range(int(ax), int(bx)):
        t = (x - ax) * dx_inv
        y = ay + t * (by - ay)

        x, y = (y, x) if steep else (x, y)
        if zb > dz:
            buffer.set_color(x, y, zb, color)
    return


def render_point(buffer: Buffer, point: Point, rad=2):
    xc, yc, zb = point
    r_2 = rad**2
    for x in range(int(xc - rad), int(xc + rad)):
        for y in range(int(yc - rad), int(yc + rad)):
            if (xc - x) ** 2 + (yc - y) ** 2 <= r_2:
                buffer.set_color(x, y, zb, color=(255, 255, 255))
    return


def map_to_screen(p: Point, dz: float = 0.5) -> Point:
    xw, yw, zw = p

    z_inv = z_scrn / zw
    xs = xw * z_inv
    ys = yw * z_inv

    return (xs, ys, zw)


def write_buffer(buffer: Buffer, file_name: str = "buf.ppm"):
    with open(file_name, "w") as fl:
        fl.write("P3 \n")
        fl.write(f"{buffer.screen_width} {buffer.screen_height} \n")
        fl.write(f"{255} \n")

        for ys in range(buffer.screen_width):
            for xs in range(buffer.screen_height):
                r, g, b = buffer.get_color(xs, ys)
                fl.write(f"{r} {g} {b} ")
            fl.write(f"\n")
        return


Indexes = Tuple[int, int, int]
Index_Buffer = List[Indexes]
Vertex_Buffer = List[Point]


White = (255, 255, 255)


def render_triangles(buffer: Buffer, points: Vertex_Buffer, indices: Index_Buffer):
    for triang in indices:
        i1, i2, i3 = triang
        Pnts = (points[i1], points[i2], points[i3])
        # Map point to screen space
        for pnt in Pnts:
            render_point(buffer, pnt)
        p1, p2, p3 = Pnts
        bresenham_line(buffer, p1, p2, White)
        bresenham_line(buffer, p2, p3, White)
        bresenham_line(buffer, p3, p1, White)
    return


quad_points = [
    (-40.0, -20.0, 1.0),
    (40.0, -20.0, 1.0),
    (40.0, 20.0, 1.0),
    (-40.0, 20.0, 1.0),
]
index_points = [(0, 1, 2), (0, 2, 3)]


def test_render():
    z = 1.0

    pw1 = (-40, -20, 1.0)
    pw2 = (40, -20, 1.0)
    pw3 = (40, 20, 1.0)
    pw4 = (-40, 20, 1.0)

    red = (255, 0, 0)
    green = (0, 255, 0)
    blue = (0, 0, 255)

    buffer = Buffer(screen_width=250, screen_height=250)
    p1 = map_to_screen(pw1)
    p2 = map_to_screen(pw2)
    p3 = map_to_screen(pw3)
    p4 = map_to_screen(pw4)

    render_point(buffer, p1)
    render_point(buffer, p2)
    render_point(buffer, p3)
    render_point(buffer, p4)
    #
    bresenham_line(buffer, p1, p2, red)
    bresenham_line(buffer, p2, p3, green)
    bresenham_line(buffer, p3, p4, blue)
    bresenham_line(buffer, p4, p1, green)

    write_buffer(buffer, "buff.ppm")

    return


def clip(x: int, x_min: int, x_max: int) -> int:
    if x < x_min:
        return x_min
    elif x >= x_max:
        return x_max - 1
    else:
        return x


def generate_grid(
    pnt: Point, dx: float, dy: float, nX: int, nY: int
) -> Tuple[Vertex_Buffer, Index_Buffer]:
    pnts = [(0.0, 0.0, 0.0) for i in range(nX * nY)]
    indxs = [(0, 0, 0) for i in range(2 * (nX - 1) * (nY - 1))]

    for yg in range(nY):
        for xg in range(nX):
            indx = int(yg * nX + xg)
            px = pnt[0] + xg * dx
            py = pnt[1] + yg * dy
            pz = pnt[2]
            pnts[indx] = (px, py, pz)

    i = 0
    for yg in range(nY - 1):
        for xg in range(nX - 1):
            indx = int(yg * nX + xg)

            j = indx
            j1 = j + 1
            j2 = nX + j1

            tr1 = (j, j1, j2)

            indxs[i] = tr1
            i += 1

            tr2 = (j, j2 - 1, j2)
            indxs[i] = tr2
            i += 1

    # for j in range(nX - 1):
    #     j1 = j + 1
    #     j2 = nX + j1
    #     indx = (j, j1, j2)
    #     indxs[j] = indx

    return (pnts, indxs)


def compute_donut(pnt: Point, cent: Point, r: float, R: float) -> Point:
    theta, phi, _ = pnt
    xc, yc, zc = cent

    x = xc + (R + r * math.cos(theta)) * math.cos(phi)
    y = yc + (R + r * math.sin(theta)) * math.sin(phi)
    z = zc + r * math.cos(theta)

    return (x, y, z)


def test_grid_generator():
    buffer = Buffer(screen_width=250, screen_height=250)
    Nx, Ny = (10, 10)
    dx, dy = (2 * math.pi / Nx, 2 * math.pi / Ny)
    verts3d, indexs = generate_grid((0.0, 0.0, 1.0), dx, dy, Nx, Ny)
    donut_cent = (0.0, 0.0, 2.0)
    verts3d = [compute_donut(pnt, donut_cent, 2.0, 50.0) for pnt in verts3d]
    # verts2d = [map_to_screen(pnt, 0.5) for pnt in verts3d]

    render_triangles(buffer, verts3d, indexs)
    write_buffer(buffer, "buff.ppm")
    return


Point2D = Tuple[float, float]
Bary_Cords = Tuple[float, float, float]


def Point2D_minus(p2: Point2D, p1: Point2D) -> Point2D:
    """Subtract 2 triangle points"""
    return (p2[0] - p1[0], p2[1] - p1[1])


def Point2D_cross(p1: Point2D, p2: Point2D) -> float:
    """Calculates cross product between vectors in 2d"""
    ax, ay = p1
    bx, by = p2

    return ax * by - ay * bx


def area_triangle(p1: Point2D, p2: Point2D, p3: Point2D) -> float:
    a1 = Point2D_minus(p2, p1)
    a2 = Point2D_minus(p3, p1)

    return 1 / 2 * Point2D_cross(a1, a2)


def bary_centric_coords(P: Point2D, A: Point2D, B: Point2D, C: Point2D) -> Bary_Cords:
    A_triangle_inv = 1 / area_triangle(A, B, C)

    u = area_triangle(B, C, P) * A_triangle_inv
    v = area_triangle(C, A, P) * A_triangle_inv
    w = 1 - (u + v)
    return (u, v, w)


PointScrn = Tuple[int, int]
Vec3 = Tuple[float, float, float]
Triangle = Tuple[Point, Point, Point]
Normals = Tuple[Vec3, Vec3, Vec3]


def triange_shader(buffer: Buffer, triangle: Triangle, normal: Normals, color: Color):
    A, B, C = Triangle
    w = buffer.screen_width / 2.0
    h = buffer.screen_height / 2.0

    def map_to_screen(x: float, y: float) -> PointScrn:
        xs = int(w + x)
        ys = int(h - y)
        return (clip(xs, 0, buffer.screen_width), clip(ys, 0, buffer.screen_height))

    a = map_to_screen(A[0], A[1])
    b = map_to_screen(B[0], B[1])
    c = map_to_screen(C[0], C[1])

    x_min = min(a[0], b[0], c[0])
    x_max = max(a[0], b[0], c[0])

    y_min = min(a[1], b[1], c[1])
    y_max = max(a[1], b[1], c[1])

    for y in range(y_min, y_max):
        for x in range(x_min, x_max):
            p = (x, y)
            u, v, w = bary_centric_coords(p, a, b, c)  # type: ignore

            in_triangle = (0 <= u <= 1) and (0 <= v <= 1) and (0 <= w <= 1)

            if in_triangle:
                indx = y * buffer.screen_width + x

                nx, ny, nz = normal
                rc, gc, bc = color
                buffer.buffer_r[indx] = rc
                buffer.buffer_g[indx] = gc
                buffer.buffer_b[indx] = bc

    return


def render_triangles(
    buffer: Buffer,
    vertexes: List[Point],
    index_buffers: Index_Buffer,
    normal_buffers: List[Normals],
    cam_params: float = 0.5,
):
    z_scrn = 0.5

    for indx in index_buffers:
        A, B, C = (vertexes[i] for i in indx)

        pass

    pass


def test_triangle_shader():
    buffer = Buffer(screen_width=250, screen_height=250)

    a = (-20.0, 30.0, 4.0)
    b = (20.0, 30.0, 2.0)
    c = (20.0, -30.0, 1.0)

    tri_buffer = ((-20.0, 30.0, 4.0), (20.0, 30.0, 2.0), (20.0, -30.0, 1.0))
    norm_buffer = ((0, 0, 1), (0, 0, 1), (0, 0, 1))

    triange_shader(
        buffer=buffer, triangle=tri_buffer, normal=norm_buffer, color=(255, 255, 255)
    )

    write_buffer(buffer, "buff.ppm")


# test_render()
# tester_render()
test_grid_generator()
# test_triangle_shader()
