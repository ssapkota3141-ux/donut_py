from dataclasses import dataclass
from typing import Callable
import buffer
from geom import (
    Barycentric_Cords,
    Mat4,
    Vec3,
    Vec2,
    area_triangle,
    mat4_mult_vec4,
    model_veiw,
    perspective,
    vec4_from_vec3,
    view_port,
)
from model import parse_obj, Model
from buffer import Buffer, Color
import math

Red = (255, 0, 0)
Blue = (0, 255, 0)
Green = (0, 0, 255)
White = (255, 255, 255)
Orange = (255, 69, 0)
Purple = (128, 0, 128)
Indigo = (70, 0, 130)


def clip(x_min: float, x_max: float, x: float) -> float:
    if x < x_min:
        return x_min
    elif x > x_max:
        return x_max
    else:
        return x


def calc_color(n: Vec3, l: Vec3, color: Color) -> Color:
    ambient = 0.55
    diffuse = max(0, n.dot(l))
    r = (n * (n.dot(l)) ** 2 - 1 * l).normalized()
    spec = max(r.z, 0.0) ** 35.0
    intensity = ambient + 0.4 * diffuse + 0.9 * spec

    r, g, b = (min(255, int(intensity * i)) for i in color)
    return (r, g, b)


class Render_Engine:
    def __init__(self, buffer: Buffer, m_vp: Mat4):
        self.buffer = buffer

        self.w = self.buffer.screen_width / 2.0
        self.h = self.buffer.screen_height / 2.0
        self.m_vp = m_vp
        self.camera_param = 3.0
        self.vp = view_port(self.buffer.screen_width, self.buffer.screen_height)
        self.l = Vec3(0.5, 0.5, 0.2).normalized()

    def render_shape(
        self, A: Vec3, B: Vec3, C: Vec3, nA: Vec3, nB: Vec3, nC: Vec3, color: Color
    ):
        As, a_z = A.ortho_project(self.buffer.screen_width, self.buffer.screen_height)
        Bs, b_z = B.ortho_project(self.buffer.screen_width, self.buffer.screen_height)
        Cs, c_z = C.ortho_project(self.buffer.screen_width, self.buffer.screen_height)

        x_min = min(As.u, Bs.u, Cs.u)
        y_min = min(As.v, Bs.v, Cs.v)

        x_max = max(As.u, Bs.u, Cs.u)
        y_max = max(As.v, Bs.v, Cs.v)

        for y in range(math.floor(y_min), math.ceil(y_max)):
            for x in range(math.floor(x_min), math.ceil(x_max)):
                P = Barycentric_Cords(Vec2(x, y), As, Bs, Cs)  # type: ignore

                if 0 <= P.x <= 1 and 0 <= P.y <= 1 and 0 <= P.z <= 1:
                    z = P.x * a_z + P.y * b_z + P.z * c_z
                    n = (P.x * nA + P.y * nB + P.z * nC).normalized()

                    if z < 0:
                        continue
                    curr_color = calc_color(n, self.l, color)
                    self.buffer.set_color(x, y, z, curr_color)

        return

    def render_model(self, model: Model, R: Mat4, color: Color):
        # colors = [Red, Green, Blue, Orange, Purple, Indigo]
        # color_indx = 0
        th = math.radians(60)
        # Rf = self.m_vp @ Mat4.rot_y(th)
        Rf = self.m_vp @ R
        for i, indxs in enumerate(model.vert_indxs):
            A, B, C = (model.verts[i] for i in indxs)

            triangle = (A, B, C)
            clip_cord4 = (mat4_mult_vec4(Rf, vec4_from_vec3(i)) for i in triangle)
            clip_cord = (i.to_vec3() for i in clip_cord4)
            norm_indx = model.norm_indxs[i]
            norm_vec = (model.norms[i] for i in norm_indx)

            A, B, C = clip_cord
            nA, nB, nC = norm_vec
            self.render_shape(A, B, C, nA, nB, nC, color)

    def render_line(self, p1: Vec2, p1_z: float, p2: Vec2, p2_z: float, color: Color):
        """Renders a 2d line with x,y coord in screen space and z buffer for culling"""
        ax, ay, az = p1.u, p1.v, p1_z
        bx, by, bz = p2.u, p2.v, p2_z

        steep = abs(ax - bx) < abs(ay - by)
        if steep:
            ax, ay = (ay, ax)
            bx, by = (by, bx)
        if ax > bx:
            ax, bx = (bx, ax)
            ay, by = (by, ay)
            az, bz = (bz, az)

        dx = bx - ax

        if dx == 0:
            return
        dx_inv = 1 / dx

        for x in range(int(ax), int(bx)):
            t = (x - ax) * dx_inv
            y = ay + t * (by - ay)
            z = az + t * (bz - az)

            x, y = (y, x) if steep else (x, y)
            self.buffer.set_color(x, y, z, color)

        pass

    def wire_frame_render_ortho(self, model: Model, color: Color):
        for vert_indx in model.vert_indxs:
            p1, p2, p3 = (model.verts[i] for i in vert_indx)
            p1, p1_z = p1.ortho_project(
                self.buffer.screen_width, self.buffer.screen_height
            )
            p2, p2_z = p2.ortho_project(
                self.buffer.screen_width, self.buffer.screen_height
            )
            p3, p3_z = p3.ortho_project(
                self.buffer.screen_width, self.buffer.screen_height
            )

            self.render_line(p1, p1_z, p2, p2_z, color)
            self.render_line(p2, p2_z, p3, p3_z, color)
            self.render_line(p3, p3_z, p1, p1_z, color)

            pass
        pass

    def wire_frame_perspective(self, model: Model, color: Color):
        for vert_index in model.vert_indxs:
            p1, p2, p3 = (model.verts[i] for i in vert_index)
            p1, p1_z = p1.perspective_project(self.camera_param).to_Vec2()
            p2, p2_z = p2.perspective_project(self.camera_param).to_Vec2()
            p3, p3_z = p3.perspective_project(self.camera_param).to_Vec2()

            self.render_line(p1, p1_z, p2, p2_z, color)
            self.render_line(p2, p2_z, p3, p3_z, color)
            self.render_line(p3, p3_z, p1, p1_z, color)

    def write_ppm(self, file_name: str):
        self.buffer.write_ppm(file_name)


def main():
    # buffer = Buffer(screen_width=250, screen_height=250)
    # engine = Render_Engine(buffer=buffer)
    #
    # pnt_1 = Vec2(u=20.0, v=10.0)
    # z_1 = 1.0
    # pnt_2 = Vec2(u=10.0, v=10.0)
    # z_2 = 1.0
    # pnt_3 = Vec2(u=10.0, v=20.0)
    # z_3 = 1.0
    # white = (255, 255, 255)
    #
    # engine.render_line(pnt_1, 1.0, pnt_2, 1.0, white)
    # engine.render_line(pnt_2, 1.0, pnt_3, 1.0, white)
    # engine.render_line(pnt_3, 1.0, pnt_1, 1.0, white)
    #
    model = Model(
        verts=[
            Vec3(x=0.2, y=0.1, z=0.1),
            Vec3(0.2, -0.1, 0.2),
            Vec3(-0.2, -0.1, 0.1),
            Vec3(x=0.5, y=0.2, z=0.35),
            Vec3(0.2, -0.1, 0.2),
            Vec3(-0.2, -0.1, 0.2),
        ],
        vert_indxs=[(0, 1, 2)],
        vert_texs=[],
        norms=[],
        norm_indxs=[],
        tex_indxs=[],
    )

    width = 800
    height = 600

    eye = Vec3(-1, 0, 2)
    center = Vec3(0, 0, 0)
    up = Vec3(0, 1, 0)
    camera_param = 3.0

    P = perspective(camera_param)
    M = model_veiw(eye, center, up)
    Vp = view_port(width, height)

    MVp = P @ M
    buffer = Buffer(width, height)
    engine = Render_Engine(buffer, MVp)
    white = (255, 255, 255)

    # file_name = "diablo3_pose.obj"
    file_name = "african_head.obj"
    model = parse_obj(file_name)

    print(
        f"Length of model indxs is {len(model.vert_indxs)} and vertices is {len(model.verts)}"
    )

    # white = (255, 255, 255)
    # engine.wire_frame_perspective(model, white)
    R = Mat4.rot_y(math.radians(0))
    engine.render_model(model, R, white)

    # engine.write_ppm("diablo")
    engine.write_ppm("african_head")

    pass


if __name__ == "__main__":
    main()
    pass
