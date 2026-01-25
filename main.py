import buffer
from geom import Vec3, Vec2
from model import parse_obj, Model
from buffer import Buffer, Color


class Render_Engine:
    def __init__(self, buffer: Buffer):
        self.buffer = buffer

        self.w = self.buffer.screen_width / 2.0
        self.h = self.buffer.screen_height / 2.0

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
            self.buffer.set_color(x, y, z, (255, 0, 0))

        pass

    def wire_frame_render_ortho(self, model: Model, color: Color):
        for vert_indx in model.vert_indxs:
            p1, p2, p3 = (model.verts[i] for i in vert_indx)
            p1, p1_z = p1.ortho_project()
            p2, p2_z = p2.ortho_project()
            p3, p3_z = p3.ortho_project()

            self.render_line(p1, p1_z, p2, p2_z, color)
            self.render_line(p2, p2_z, p3, p3_z, color)
            self.render_line(p3, p3_z, p1, p1_z, color)

            pass
        pass

    def write_ppm(self, file_name: str):
        self.buffer.write_ppm(file_name)


def main():
    buffer = Buffer(screen_width=250, screen_height=250)

    engine = Render_Engine(buffer=buffer)

    # pnt_1 = Vec2(u=-20.0, v=-10.0)
    # z_1 = 1.0
    # pnt_2 = Vec2(u=10.0, v=-10.0)
    # z_2 = 1.0
    # pnt_3 = Vec2(u=10.0, v=10.0)
    # z_3 = 1.0
    # white = (255, 255, 255)
    #
    # engine.render_line(pnt_1, 1.0, pnt_2, 1.0, white)
    # engine.render_line(pnt_2, 1.0, pnt_3, 1.0, white)
    # engine.render_line(pnt_3, 1.0, pnt_1, 1.0, white)
    #

    model = Model(
        verts=[
            Vec3(x=-20.0, y=-10.0, z=1.0),
            Vec3(10.0, -10.0, 1.0),
            Vec3(10.0, 10.0, 1.0),
        ],
        vert_indxs=[(0, 1, 2)],
        vert_texs=[],
        norms=[],
        norm_indxs=[],
        tex_indxs=[],
    )
    file_name = "african_head.obj"
    model = parse_obj(file_name)

    print(
        f"Length of model indxs is {len(model.vert_indxs)} and vertices is {len(model.verts)}"
    )

    white = (255, 255, 255)
    model.verts = [vert.scale(100.0, 100.0, 100.0) for vert in model.verts]
    engine.wire_frame_render_ortho(model, white)
    engine.write_ppm("african_head")

    pass


if __name__ == "__main__":
    main()
    pass
