"""Shapes: the names of flat shapes and solids, their sides, corners and
faces.

Knobs: ``forms`` (name_2d, sides, corners, name_3d, faces) and ``shapes``
(which shapes). Strategy taught: count the sides – the straight lines – and
the corners where two sides meet. A solid has faces (the flat sides), edges
and corners.
"""
from ovos_teacher_core.engine import BOTH, CHOICE, NUMBER, Engine, Param, Problem, Step

FLAT = {"triangle": 3, "square": 4, "rectangle": 4, "pentagon": 5, "hexagon": 6, "octagon": 8, "circle": 0}
SOLID = {"cube": (6, 12, 8), "cuboid": (6, 12, 8), "pyramid": (5, 8, 5), "prism": (5, 9, 6),
         "cylinder": (3, 2, 0), "cone": (2, 1, 1), "sphere": (1, 0, 0)}       # faces, edges, corners


class Shapes(Engine):
    id = "shapes"
    grade_from, grade_to = "k", "g5"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["name_2d"], choices=["name_2d", "sides", "corners", "name_3d", "faces"]),
        Param("shapes", "list", default=["triangle", "square", "rectangle", "circle"],
              choices=list(FLAT) + list(SOLID)),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        flat = [s for s in params["shapes"] if s in FLAT]
        solid = [s for s in params["shapes"] if s in SOLID]
        if form in ("name_3d", "faces") and solid:
            shape = rng.choice(solid if form == "name_3d" else [s for s in solid if s != "sphere"] or solid)
        else:
            if form in ("name_3d", "faces"):
                form = "name_2d"
            pool = [s for s in flat if s != "circle"] if form in ("sides", "corners") else flat
            shape = rng.choice(pool or ["triangle"])
        return self.build(form, shape, flat if form == "name_2d" else solid)

    def build(self, form, shape, choices):
        if form == "name_2d":
            n = FLAT[shape]
            data = {"shape": shape, "a_shape": shape, "n": n, "answer": shape}
            steps = [Step("sh_count_sides" if n else "sh_round", data), Step("sh_is", data)]
            p = Problem(question="shape_name", data=data, answer=shape, kind=CHOICE, choices=list(choices),
                        display="?", steps=steps, hints=[Step("hint_sh_sides", data)],
                        drawing={"kind": "shape", "shape": shape})
            if shape == "square":
                p.add_mistake("rectangle", "square_is_special")
            elif shape == "rectangle":
                p.add_mistake("square", "rectangle_not_square")
            return p
        if form in ("sides", "corners"):
            n = FLAT[shape]
            data = {"shape": shape, "a_shape": shape, "n": n, "answer": n}
            steps = [Step("sh_count_sides_ask" if form == "sides" else "sh_count_corners", data, ask=n, ask_key=f"sh_count_{form}")]
            p = Problem(question=f"shape_{form}", data=data, answer=n, kind=NUMBER, display="?", steps=steps,
                        hints=[Step("hint_sh_sides" if form == "sides" else "hint_sh_corners", data)], drawing={"kind": "shape", "shape": shape, "dots": form == "corners"})
            return p
        faces, edges, corners = SOLID[shape]
        data = {"shape": shape, "a_shape": shape, "faces": faces, "edges": edges, "corners": corners}
        if form == "name_3d":
            data["answer"] = shape
            steps = [Step("sh_solid_is", data)]
            return Problem(question="solid_name", data=data, answer=shape, kind=CHOICE, choices=list(choices),
                           display="?", steps=steps, hints=[Step("hint_sh_solid", data)],
                           drawing={"kind": "shape", "shape": shape})
        data["answer"] = faces
        steps = [Step("sh_faces", data, ask=faces, ask_key="sh_faces")]
        p = Problem(question="solid_faces", data=data, answer=faces, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_sh_faces", data)], drawing={"kind": "shape", "shape": shape})
        if corners and corners != faces:
            p.add_mistake(corners, "counted_corners")
        if edges and edges != faces:
            p.add_mistake(edges, "counted_edges")
        return p
