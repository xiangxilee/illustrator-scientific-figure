"""Compile a directed port graph into an Illustrator batch. Coordinates in mm."""

import argparse
import json
import math
import re
from pathlib import Path

SIDES = {"W": (-1, 0), "E": (1, 0), "N": (0, -1), "S": (0, 1)}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(x):
    return type(x) in (float, int) and math.isfinite(x)


def unique_items(pairs):
    obj = {}
    for key, value in pairs:
        check(key not in obj, f"Duplicate JSON key: {key}")
        obj[key] = value
    return obj


def build(spec):
    check(
        type(spec["example"]) is bool and spec["source"].strip(),
        "Specify example and source",
    )
    width, height = spec["canvas_mm"]
    style = spec["style"]
    fs, sw, head = (style[k] for k in ["font_pt", "line_pt", "head_pt"])
    check(
        all(number(x) and x > 0 for x in (width, height, fs, sw, head)), "Invalid size"
    )
    colors = style["colors"]
    check(
        all(re.fullmatch("#[a-fA-F0-9]{6}", v) for v in colors.values()),
        "Invalid color",
    )
    ink = colors["ink"]
    ops, ports, boxes = [], {}, {}
    used, occupied, names = set(), set(), set()
    check(set(spec["layout"]) == set(spec["nodes"]), "Node/layout mismatch")
    check(
        set(spec.get("routes", {})) <= {e["id"] for e in spec["edges"]}, "Unknown route"
    )

    def point(x, y):
        check(
            number(x) and number(y) and 0 <= x <= width and 0 <= y <= height,
            f"Point off artboard or invalid: {x}, {y}",
        )
        return [x, y]

    def add(kind, name, layer, **values):
        check(
            name not in names and re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", name),
            f"Invalid or duplicate ID: {name}",
        )
        names.add(name)
        ops.append(dict(op=kind, name=name, layer=layer, **values))

    def label(name, text, x, y, color=ink, italic=False):
        check(text.strip(), "Empty label")
        x, y = point(x, y + fs * 0.116)
        font = style["italic_font"] if italic else style["font"]
        add(
            "text",
            name,
            "03 Labels",
            text=text,
            x=x,
            y=y,
            fontName=font,
            fontSize=fs,
            fill=color,
            align="center",
            anchor="baseline",
        )

    for name, node in spec["nodes"].items():
        shape = node.get("shape", "rect")
        x, y, w, h = spec["layout"][name]
        check(
            all(number(v) for v in (x, y, w, h)) and w > 0 and h > 0,
            f"Invalid box: {name}",
        )
        check(shape in ("rect", "ellipse", "dot", "terminal"), "Unsupported symbol")
        left, top = point(x - w / 2, y - h / 2)
        right, bottom = point(x + w / 2, y + h / 2)
        for other, (left_edge, t, r, b) in boxes.items():
            check(
                right <= left_edge or left >= r or bottom <= t or top >= b,
                f"Overlap: {other}, {name}",
            )
        boxes[name] = left, top, right, bottom
        if shape != "terminal":
            dot = shape == "dot"
            add(
                "ellipse" if dot else shape,
                name,
                "01 Blocks",
                x=left,
                y=top,
                width=w,
                height=h,
                fill=colors[node["color"]],
                stroke=None if dot else ink,
                strokeWidth=sw,
            )
        if node.get("label"):
            label("text-" + name, node["label"], x, y)
        check(node["ports"], f"No ports on {name}")
        for side, direction in node["ports"].items():
            check(side in SIDES and direction in ("in", "out"), "Invalid port")
            a, b = SIDES[side]
            ports[name + "." + side] = ([x + w * a / 2, y + h * b / 2], direction, a, b)

    for edge in spec["edges"]:
        name, src, dst = edge["id"], edge["from"], edge["to"]
        check(src in ports and dst in ports, f"Unknown port on {name}")
        p, d1, a, b = ports[src]
        q, d2, c, d = ports[dst]
        check(
            d1 == "out" and d2 == "in" and dst not in occupied,
            f"Wrong direction or repeated input: {name}",
        )
        occupied.add(dst)
        used.update([src, dst])
        route = spec.get("routes", {}).get(name, {})
        pts = [p, *(point(*xy) for xy in route.get("via", [])), q]
        check(
            (pts[1][0] - p[0]) * a + (pts[1][1] - p[1]) * b > 0
            and (pts[-2][0] - q[0]) * c + (pts[-2][1] - q[1]) * d > 0,
            f"Wrong side of port: {name}",
        )
        for (x, y), (u, v) in zip(pts, pts[1:]):
            check((x == u) != (y == v), f"Use distinct orthogonal waypoints: {name}")
            for obj, (left_edge, t, r, bot) in boxes.items():
                crosses = (
                    min(x, u) < r
                    and max(x, u) > left_edge
                    and min(y, v) < bot
                    and max(y, v) > t
                )
                check(not crosses, f"{name} cuts through {obj}")
        color = colors[edge.get("color", "ink")]
        arrow = edge.get("arrow", True)
        check(type(arrow) is bool, "Use a boolean for arrow")
        if arrow:
            check(math.dist(pts[-2], q) > head * 25.4 / 72, f"Arrow too short: {name}")
        add(
            "arrow" if arrow else "path",
            name,
            "02 Signals",
            points=pts,
            stroke=color,
            strokeWidth=sw,
            **({"headSize": head} if arrow else {"fill": None}),
        )
        if edge.get("label"):
            label(
                "text-" + name,
                edge["label"],
                *route["at"],
                color,
                edge.get("italic", False),
            )
    check(
        used and set(ports) == used, f"Unconnected ports: {sorted(set(ports) - used)}"
    )
    for item in spec.get("annotations", []):
        label(item["id"], item["text"], *item["at"], colors[item.get("color", "ink")])
    return {
        "create": dict(unit="mm", width=width, height=height, title=spec["title"]),
        "operations": ops,
        "parameters": spec,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    plan = build(
        json.loads(args.spec.read_text("utf-8-sig"), object_pairs_hook=unique_items)
    )
    with args.plan.open("x", encoding="utf8") as out:
        json.dump(plan, out, indent=2, ensure_ascii=False, allow_nan=False)
    print(len(plan["operations"]), "operations", plan["create"])
