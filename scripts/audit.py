"""Inspect a render directory at placed width. Findings are evidence, not certification."""

import argparse
import itertools
import json
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET


def palette(colors, background="#FFFFFF"):
    def luminance(rgb):
        if not re.fullmatch("#[0-9a-fA-F]{6}", rgb):
            raise ValueError("Expected #RRGGBB")
        c = [int(rgb[k : k + 2], 16) / 255 for k in (1, 3, 5)]
        return sum(
            w * (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
            for w, v in zip((0.2126, 0.7152, 0.0722), c)
        )

    def light(y):
        return 116 * y ** (1 / 3) - 16 if y > (6 / 29) ** 3 else (29 / 3) ** 3 * y

    bg = luminance(background)
    ys = [(c, luminance(c)) for c in colors]
    ratios = [(c, (max(bg, y) + 0.05) / (min(bg, y) + 0.05)) for c, y in ys]
    pairs = [
        (c, d, abs(light(y) - light(z)))
        for (c, y), (d, z) in itertools.combinations(ys, 2)
    ]
    return dict(
        background=background,
        contrast_under_3=[[c, round(r, 3)] for c, r in ratios if r < 3],
        gray_delta_L_under_10=[[c, d, round(r, 3)] for c, d, r in pairs if r < 10],
    )


def inspect_svg(path, width):
    root = ET.parse(path).getroot()
    if root.tag.split("}")[-1] != "svg":
        raise ValueError("Not SVG")
    box = [float(v) for v in root.get("viewBox", "").replace(",", " ").split()]
    if len(box) != 4 or not all(map(math.isfinite, box)) or min(box[2:]) <= 0:
        raise ValueError("Invalid or missing viewBox")
    texts = root.findall(".//{*}text")
    estimates = []
    # Estimate simple Illustrator exports only. CSS and nested transforms need a renderer.
    complex_svg = any(
        e.tag.split("}")[-1] in ("style", "tspan", "use")
        or (e not in texts and "transform" in e.attrib and len(e))
        for e in root.iter()
    )
    for elem in texts:
        style = dict(
            s.split(":", 1)
            for s in elem.get("style", "").replace(" ", "").split(";")
            if ":" in s
        )
        match = re.fullmatch(
            r"([0-9.]+)(?:px)?", style.get("font-size", elem.get("font-size", ""))
        )
        transform = elem.get("transform", "").strip()
        if transform and not re.fullmatch(
            r"(translate\([^)]+\)|matrix\(1[ ,]+0[ ,]+0[ ,]+1[ ,]+[-.\d]+[ ,]+[-.\d]+\))",
            transform,
        ):
            complex_svg = True
        if match:
            estimates.append(round(float(match[1]) * width * 72 / 25.4 / box[2], 3))
    return dict(
        viewBox=box,
        declared_width=root.get("width"),
        text=len(texts),
        image_elements=len(root.findall(".//{*}image")),
        estimated_pt=sorted(set(estimates))
        if not complex_svg and len(texts) == len(estimates)
        else None,
    )


def inspect_pdf(path, width):
    import pymupdf

    with pymupdf.open(path) as doc:
        page = doc[0]
        spans = [
            s
            for b in page.get_text(
                "dict", flags=pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES
            )["blocks"]
            for line in b.get("lines", [])
            for s in line["spans"]
            if s["text"].strip()
        ]
        factor = width * 72 / 25.4 / page.rect.width
        return dict(
            pages=len(doc),
            first_page_mm=[
                round(x * 25.4 / 72, 3) for x in (page.rect.width, page.rect.height)
            ],
            text_spans=len(spans),
            images=len(page.get_image_info()),
            fonts=sorted({s["font"] for s in spans}),
            placed_pt=sorted({round(s["size"] * factor, 3) for s in spans}),
        )


def inspect_png(path, width):
    from PIL import Image

    with Image.open(path) as im:
        im.load()
        if im.format != "PNG":
            raise ValueError("Wrong file type")
        return dict(
            pixels=list(im.size),
            dpi=im.info.get("dpi"),
            placed_ppi=round(im.width * 25.4 / width, 2),
        )


def audit(folder, width, stem="figure", dpi=600, min_pt=7):
    if not all(math.isfinite(x) and x > 0 for x in (width, dpi, min_pt)):
        raise ValueError("Invalid width, dpi or threshold")
    alerts, errors = [], []
    out = dict(
        placed_width_mm=width, min_pt_hint=min_pt, findings=alerts, incomplete=errors
    )
    for kind, fn in [("svg", inspect_svg), ("pdf", inspect_pdf), ("png", inspect_png)]:
        try:
            out[kind] = fn(folder / (stem + "." + kind), width)
        except Exception as exc:
            errors.append(f"{kind}: {exc}")
    plan = folder / "plan.json"
    size = None
    if plan.exists():
        spec = json.loads(plan.read_text("utf-8-sig"))
        if spec["create"]["unit"] != "mm":
            raise ValueError("Expected mm plan")
        size = [spec["create"][k] for k in ("width", "height")]
        out["artboard_mm"] = size
        out["planned_text"] = sum(op["op"] == "text" for op in spec["operations"])
    if "pdf" in out:
        pdf = out["pdf"]
        if pdf["pages"] != 1:
            alerts.append("Only first PDF page inspected")
        if pdf["images"]:
            alerts.append("Check PDF raster content and effective resolution")
        if not pdf["text_spans"]:
            alerts.append("No extractable PDF text")
        if size and any(abs(x - y) > 0.05 for x, y in zip(size, pdf["first_page_mm"])):
            alerts.append("PDF differs from artboard")
        size = size or pdf["first_page_mm"]
    if "svg" in out:
        svg = out["svg"]
        if not svg["text"] or svg["text"] != out.get("planned_text", svg["text"]):
            alerts.append("Check SVG live text count")
        if svg["image_elements"]:
            alerts.append("SVG includes image elements")
        if svg["estimated_pt"] is None:
            alerts.append("Complex SVG typography: measure in renderer")
        if (
            size
            and abs(svg["viewBox"][3] / svg["viewBox"][2] - size[1] / size[0]) > 0.001
        ):
            alerts.append("SVG proportions differ from artboard")
    if "png" in out:
        png = out["png"]
        if not png["dpi"] or any(abs(v - dpi) > 1 for v in png["dpi"]):
            alerts.append("PNG DPI metadata differs or missing")
        if size and any(
            abs(x * dpi / 25.4 - y) > 1.1 for x, y in zip(size, png["pixels"])
        ):
            alerts.append("PNG pixels differ from native export size")
        if png["placed_ppi"] < dpi - 1:
            alerts.append("Low effective PPI at placed width")
    for kind, key in [("pdf", "placed_pt"), ("svg", "estimated_pt")]:
        values = out.get(kind, {}).get(key)
        if values and min(values) < min_pt:
            alerts.append(kind + " type below size hint")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--width-mm", type=float, required=True)
    ap.add_argument("--stem", default="figure")
    ap.add_argument("--dpi", type=float, default=600)
    ap.add_argument("--min-pt", type=float, default=7)
    ap.add_argument("--colors", nargs="+", help="Foreground #RRGGBB list or bright")
    ap.add_argument("--background", default="#FFFFFF")
    args = ap.parse_args()
    result = audit(args.folder, args.width_mm, args.stem, args.dpi, args.min_pt)
    if args.colors:
        colors = args.colors
        if colors == ["bright"]:
            asset = Path(__file__).resolve().parents[1] / "assets" / "palette.json"
            colors = json.loads(asset.read_text("utf8"))["qualitative"]["hex"]
        result["palette_hints"] = palette(colors, args.background)
    with args.out.open("x", encoding="utf8") as fp:
        json.dump(result, fp, indent=2, ensure_ascii=False, allow_nan=False)
    print(result["findings"], result["incomplete"])
    if result["incomplete"]:
        raise SystemExit(2)
