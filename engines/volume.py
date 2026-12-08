"""Volume: how much space a box takes – cubes counted, length × width × height,
the missing side, and litres.

Knobs: ``forms`` (count, volume, missing, litres) and ``max`` (the longest
side). Strategy taught: one layer first – length times width cubes on the
bottom – then as many layers as the box is high. A box of 10 × 10 × 10 cm
holds one litre.
"""
from ovos_teacher_core.engine import BOTH, NUMBER, Engine, Param, Problem, Step


class Volume(Engine):
    id = "volume"
    grade_from, grade_to = "g4", "g8"
    voice_fit = BOTH
    params = [
        Param("forms", "list", default=["count"], choices=["count", "volume", "missing", "litres", "surface"]),
        Param("max", "int", default=5, min=3, max=30),
    ]

    def make(self, params, rng):
        form = rng.choice(params["forms"])
        top = params["max"]
        if form == "litres":
            l, w, h = (rng.choice([10, 20, 30, 40, 50]) for _ in range(3))
            return self.build("litres", l, w, h)
        l, w, h = rng.randint(2, top), rng.randint(2, top), rng.randint(2, top)
        return self.build(form, l, w, h)

    def for_values(self, form, l, w, h):
        """Homework help: the volume of a box l × w × h (or the missing side, h unknown,
        when ``l`` is the volume)."""
        if form == "missing":
            vol = l
            l, w = w, h
            if not l or not w or vol % (l * w):
                return None
            return self.build("missing", l, w, vol // (l * w))
        return self.build(form, l, w, h)

    def build(self, form, l, w, h):
        layer, vol = l * w, l * w * h
        data = {"l": l, "w": w, "h": h, "layer": layer, "vol": vol, "unit": "cm"}
        drawing = {"kind": "box", "l": l, "w": w, "h": h, "cubes": form == "count", "unknown": None}
        if form == "surface":
            lw, lh, wh = l * w, l * h, w * h
            ans = 2 * (lw + lh + wh)
            data.update(lw=lw, lh=lh, wh=wh, sum=lw + lh + wh, answer=ans, sq_unit="cm")
            steps = [Step("vo_faces", data), Step("vo_surface", data, ask=ans, ask_key="vo_surface")]
            question = "volume_surface"
        elif form == "missing":
            ans = h
            data["answer"] = ans
            steps = [Step("vo_layer", data, ask=layer, ask_key="vo_layer"),
                     Step("vo_layers_needed", data, ask=ans, ask_key="vo_layers_needed")]
            drawing["unknown"] = "h"
            question = "volume_missing"
        elif form == "litres":
            ans = vol // 1000
            data.update(answer=ans, ml=vol)
            steps = [Step("vo_layer", data, ask=layer, ask_key="vo_layer"),
                     Step("vo_layers", data, ask=vol, ask_key="vo_layers"),
                     Step("vo_litres", data, ask=ans, ask_key="vo_litres")]
            question = "volume_litres"
        else:
            ans = vol
            data["answer"] = ans
            steps = [Step("vo_layer", data, ask=layer, ask_key="vo_layer"),
                     Step("vo_layers", data, ask=vol, ask_key="vo_layers")]
            question = "volume_count" if form == "count" else "volume_box"
        drawing["states"] = [{"reveal": False}] * (len(steps) - 1) + [{"reveal": True}]
        drawing["answer"] = ans
        p = Problem(question=question, data=data, answer=ans, kind=NUMBER, display="?", steps=steps,
                    hints=[Step("hint_vo", data)], drawing=drawing)
        if form == "surface":
            if vol != ans:
                p.add_mistake(vol, "vo_gave_volume")
            p.add_mistake(ans // 2, "vo_half_faces", nearly=True)
        if form in ("count", "volume") and layer != ans:
            p.add_mistake(layer, "one_layer_only")
        if form in ("count", "volume") and l + w + h != ans:
            p.add_mistake(l + w + h, "added_the_sides")
        return p
