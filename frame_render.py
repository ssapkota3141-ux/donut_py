from typing import List, Tuple
from dataclasses import dataclass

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


def bresenham_line(buffer: Buffer, p1: Point, p2: Point, color: Color):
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
        if zb >= z_scrn:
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
        Pnts = [map_to_screen(i) for i in Pnts]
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


def test_grid_generator():
    buffer = Buffer(screen_width=250, screen_height=250)
    verts, indexs = generate_grid((-50.0, 0.0, 1.0), 50.0, 50.0, 5, 3)
    render_triangles(buffer, verts, indexs)
    write_buffer(buffer, "buff.ppm")
    return


# test_render()
# tester_render()
test_grid_generator()
