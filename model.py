from dataclasses import dataclass
from typing import List
from geom import Vec3, Indx, Vec2


@dataclass
class Model:
    verts: List[Vec3]
    vert_indxs: List[Indx]
    norms: List[Vec3]
    norm_indxs: List[Indx]
    vert_texs: List[Vec3]
    tex_indxs: List[Indx]


def fix_index(i, length):
    return i - 1 if i > 0 else i


def fix_missing(p: str):
    return "0.0" if p == " " or p == "" else p


def parse_obj(file: str) -> Model:
    verts = []
    vert_indxs = []
    v_norms = []
    norm_indxs = []
    v_ts = []
    tex_indxs = []

    with open(file) as model_fl:
        for line in model_fl:
            line = line.strip()
            if not line or line.startswith("#") or line == "":
                continue
            wrds = line.split()

            if (len(wrds) >= 4) and wrds[0] == "v":
                postn = [float(p) for p in wrds[1:4]]
                vert = Vec3(x=postn[0], y=postn[1], z=postn[2])
                verts.append(vert)
                pass
            elif (len(wrds) >= 4) and wrds[0] == "vn":
                vn = [float(p) for p in wrds[1:4]]
                vec = Vec3(x=vn[0], y=vn[1], z=vn[2])
                v_norms.append(vec)
            elif wrds[0] == "f":
                vis = []
                tis = []
                nis = []
                for v in wrds[1:]:
                    idx = v.split("/")

                    vi = fix_index(int(idx[0]), len(verts))

                    ti = (
                        fix_index(int(idx[1]), len(v_ts))
                        if len(idx) > 1 and idx[1]
                        else None
                    )

                    ni = (
                        fix_index(int(idx[2]), len(v_norms))
                        if len(idx) > 2 and idx[2]
                        else None
                    )
                    vis.append(vi)
                    tis.append(ti)
                    nis.append(ni)
                vert_indxs.append(tuple(vis))
                norm_indxs.append(tuple(nis))
                tex_indxs.append(tuple(tex_indxs))
    return Model(
        verts=verts,
        vert_indxs=vert_indxs,
        norms=v_norms,
        norm_indxs=norm_indxs,
        tex_indxs=tex_indxs,
        vert_texs=v_ts,
    )


if __name__ == "__main__":
    file_name = "african_head.obj"

    model = parse_obj(file_name)
