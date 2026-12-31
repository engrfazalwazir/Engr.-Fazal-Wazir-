"""Read a DXF drawing and measure chosen layers. Everything is converted to feet ONCE, in `_f(unit)`.

* The unit comes from the file ($INSUNITS). A unitless file returns None and the app makes the user choose.
* read_dxf returns plain lists, so Streamlit can cache it.
"""
import math
import os
import tempfile
from collections import defaultdict

import ezdxf
from ezdxf import recover

UNITS = {"mm": 1 / 304.8, "cm": 1 / 30.48, "m": 1 / 0.3048, "inch": 1 / 12, "feet": 1.0}  # feet per drawing unit
INSUNITS = {1: "inch", 2: "feet", 4: "mm", 5: "cm", 6: "m"}

GROUP_WORDS = {
    "foot": ("footing", "foundation", "found", "ftg"),
    "cols": ("column", "col", "clm", "pillar"),
    "beams": ("beam", "lintel"),
    "slabs": ("slab", "roof"),
    "wall45": ("partition", "internal", "inner", "4.5", "4_5", "half", "115"),
    "wall9": ("wall", "brick"),
}


def _f(unit):
    return UNITS[unit]


def _open(data):
    fd, path = tempfile.mkstemp(suffix=".dxf")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        try:
            return ezdxf.readfile(path)
        except Exception:
            doc, _ = recover.readfile(path)
            return doc
    finally:
        try:
            os.remove(path)
        except OSError:
            pass


def read_dxf(data):
    """-> (unit name written in the file or None, {layer: [shape, ...]}).
    shape = ("line", [(x1, y1), (x2, y2)]) or ("poly", [(x, y), ...], closed)."""
    if data[:2] == b"AC":  # DWG file
        raise ValueError("dwg")
    doc = _open(data)
    try:
        unit = INSUNITS.get(int(doc.header.get("$INSUNITS", 0)))
    except Exception:
        unit = None
    layers = defaultdict(list)
    for e in doc.modelspace():
        t = e.dxftype()
        if t == "LINE":
            s, en = e.dxf.start, e.dxf.end
            layers[e.dxf.layer].append(("line", [(s.x, s.y), (en.x, en.y)]))
        elif t == "LWPOLYLINE":
            pts = [(p[0], p[1]) for p in e.get_points("xy")]
            if len(pts) >= 2:
                layers[e.dxf.layer].append(("poly", pts, bool(e.closed)))
        elif t == "POLYLINE" and not (e.is_3d_polyline or e.is_polygon_mesh or e.is_poly_face_mesh):
            pts = [(v.dxf.location.x, v.dxf.location.y) for v in e.vertices]
            if len(pts) >= 2:
                layers[e.dxf.layer].append(("poly", pts, bool(e.is_closed)))
    return unit, dict(layers)


def guess_layers(names):
    """Suggest layers for each group by name. A layer is never suggested for two groups."""
    out = {k: [] for k in GROUP_WORDS}
    for n in names:
        low = n.lower()
        for k, words in GROUP_WORDS.items():  # wall45 is tested before wall9
            if any(w in low for w in words):
                out[k].append(n)
                break
    return out


def _closed_pts(shape):
    if shape[0] != "poly":
        return None
    pts, closed = shape[1], shape[2]
    if not closed and len(pts) >= 4 and math.dist(pts[0], pts[-1]) < 1e-6:
        pts, closed = pts[:-1], True
    return pts if closed and len(pts) >= 3 else None


def _area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


def _rect(pts):
    """(side1, side2) in drawing units if pts is a rectangle (any rotation), else None."""
    if len(pts) == 5 and math.dist(pts[0], pts[-1]) < 1e-6:
        pts = pts[:-1]
    if len(pts) != 4:
        return None
    s = [math.dist(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    if min(s) < 1e-9 or abs(s[0] - s[2]) > 0.01 * max(s) or abs(s[1] - s[3]) > 0.01 * max(s):
        return None
    for i in range(4):
        ax, ay = pts[i - 1][0] - pts[i][0], pts[i - 1][1] - pts[i][1]
        bx, by = pts[(i + 1) % 4][0] - pts[i][0], pts[(i + 1) % 4][1] - pts[i][1]
        if abs((ax * bx + ay * by) / (math.hypot(ax, ay) * math.hypot(bx, by))) > 0.02:
            return None
    return s[0], s[1]


def rectangles(layers, names, unit):
    """Closed rectangles on the layers -> ([(short_ft, long_ft, count), ...], not_counted)."""
    f, groups, skipped = _f(unit), defaultdict(int), 0
    for n in names:
        for sh in layers.get(n, []):
            pts = _closed_pts(sh)
            r = _rect(pts) if pts else None
            if r is None:
                skipped += 1
                continue
            a, b = sorted((r[0] * f, r[1] * f))
            groups[(round(a, 2), round(b, 2))] += 1
    return [(a, b, c) for (a, b), c in sorted(groups.items())], skipped


def areas(layers, names, unit):
    """Closed shapes -> ([area sq ft each], not_counted)."""
    f, out, skipped = _f(unit), [], 0
    for n in names:
        for sh in layers.get(n, []):
            pts = _closed_pts(sh)
            if pts is None:
                skipped += 1
            else:
                out.append(_area(pts) * f * f)
    return out, skipped


def length(layers, names, unit, two_faces=False):
    """Total length in feet of all lines and polylines. Walls drawn with both faces are halved."""
    total = 0.0
    for n in names:
        for sh in layers.get(n, []):
            if sh[0] == "line":
                total += math.dist(*sh[1])
            else:
                pts, closed = sh[1], sh[2]
                m = len(pts)
                total += sum(math.dist(pts[i], pts[(i + 1) % m]) for i in range(m if closed else m - 1))
    total *= _f(unit)
    return total / 2 if two_faces else total


def extents(layers, names, unit):
    """(width, height) in feet of the chosen layers together."""
    xs, ys = [], []
    for n in names:
        for sh in layers.get(n, []):
            pts = sh[1]
            xs += [p[0] for p in pts]
            ys += [p[1] for p in pts]
    if not xs:
        return 0.0, 0.0
    return (max(xs) - min(xs)) * _f(unit), (max(ys) - min(ys)) * _f(unit)
