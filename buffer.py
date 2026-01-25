from geom import Vec3

from typing import Tuple

Color = Tuple[int, int, int]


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
            if z_buff <= self.buffer_z[indx]:
                self.buffer_z[indx] = z_buff
                self.buffer_r[indx] = r
                self.buffer_g[indx] = g
                self.buffer_b[indx] = b

        return

    def write_ppm(self, file_name: str):
        name = file_name + ".ppm"

        with open(name, "w") as fl:
            fl.write("P3 \n")
            fl.write(f"{self.screen_width} {self.screen_height} \n")
            fl.write(f"{255} \n")

            for ys in range(self.screen_width):
                for xs in range(self.screen_height):
                    r, g, b = self.get_color(xs, ys)
                    fl.write(f"{r} {g} {b} ")
                fl.write(f"\n")
        return
