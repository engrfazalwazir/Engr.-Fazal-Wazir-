"""Read quantities from an AutoCAD DXF drawing. Plain geometry, no AI. All results are in FEET."""
import io
import math

from ezdxf import path as ezpath
from ezdxf import recover

# Drawing units: label -> how many feet one drawing unit is
UNITS = {"mm": 1 / 304.8, "cm": 1 / 30.48, "m": 1 / 0.3048, "inch": 1 / 12, "feet": 1.0}
INSUNITS = {1: "inch", 2: "feet", 4: "mm", 5: "cm", 6: "m"}  # DXF header $INSUNITS
CURVES = {"LINE", "LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"}
MAX_ENTITIES = 200_000


def _merge_open_lines(shapes):
    """AutoCAD mein 4 alag lines se bane rectangles ko aapas mein jod kar closed polygon banata hai."""
    closed_shapes = []
    open_chains = []

    for pts, closed in shapes:
        if closed:
            closed_shapes.append((pts, True))
        elif len(pts) >= 2:
            open_chains.append(list(pts))

    tol = 1e-3  # Endpoint matching tolerance
    changed = True
    while changed and len(open_chains) > 1:
        changed = False
        for i in range(len(open_chains)):
            if open_chains[i] is None:
                continue
            for j in range(i + 1, len(open_chains)):
                if open_chains[j] is None:
                    continue
                c1, c2 = open_chains[i], open_chains[j]
                if math.dist(c1[-1], c2[0]) <= tol:
                    open_chains[i] = c1 + c2[1:]
                elif math.dist(c1[-1], c2[-1]) <= tol:
                    open_chains[i] = c1 + list(reversed(c2[:-1]))
                elif math.dist(c1[0], c2[-1]) <= tol:
                    open_chains[i] = c2 + c1[1:]
                elif math.dist(c1[0], c2[0]) <= tol:
                    open_chains[i] = list(reversed(c2[1:])) + c1
                else:
                    continue
                open_chains[j] = None
                changed = True
                break
            if changed:
                break

    for chain in open_chains:
        if chain is None:
            continue
        is_closed = len(chain) > 3 and math.dist(chain[0], chain[-1]) <= tol
        if is_closed:
            chain[-1] = chain[0]
        closed_shapes.append((chain, is_closed))

    return closed_shapes


def read_dxf(data):
    """data = file bytes. Returns (unit name or None, {layer: [(points, closed), ...]}) in drawing units."""
    doc, _ = recover.read(io.BytesIO(data))
    unit = INSUNITS.get(doc.header.get("$INSUNITS", 0))
    raw_layers, count = {}, 0

    def walk(entities, parent_layer=None, depth=0):
        nonlocal count
        for e in entities:
            count += 1
            if count > MAX_ENTITIES:
                raise ValueError("drawing too large")
            layer = e.dxf.get("layer", "0")
            if layer == "0" and parent_layer:  # block content on layer 0 takes the layer of the block
                layer = parent_layer
            kind = e.dxftype()
            if kind == "INSERT" and depth < 5:
                for ins in (e.multi_insert() if e.mcount > 1 else [e]):
                    walk(ins.virtual_entities(), layer, depth + 1)
            elif kind in CURVES:
                try:
                    p = ezpath.make_path(e)
                    if not len(p):
                        continue
                    pts = [(v.x, v.y) for v in p.flattening(distance=max(_span(p) / 500, 1e-9))]
                except Exception:
                    continue
                if len(pts) < 2:
                    continue
                size = max(_span(p), 1e-9)
                closed = len(pts) > 3 and math.dist(pts[0], pts[-1]) <= size * 1e-6
                if not closed and kind in ("LWPOLYLINE", "POLYLINE") and e.is_closed:
                    pts.append(pts[0])
                    closed = True
                raw_layers.setdefault(layer, []).append((pts, closed))

    walk(doc.modelspace())

    # Har layer ki open lines ko check karke closed shapes banayein
    layers = {k: _merge_open_lines(v) for k, v in raw_layers.items()}
    return unit, layers


def _span(p):
    v = list(p.control_vertices())
    return max(max(a.x for a in v) - min(a.x for a in v), max(a.y for a in v) - min(a.y for a in v))


def extents(layers, names, unit):
    """(width, height) in feet of everything on the chosen layers."""
    pts = [p for n in names for shape, _ in layers.get(n, []) for p in shape]
    if not pts:
        return 0.0, 0.0
    f = UNITS[unit]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (max(xs) - min(xs)) * f, (max(ys) - min(ys)) * f


def _unique(layers, names, unit):
    """Shapes of the chosen layers, converted to feet, with exact duplicates (drawn twice) removed."""
    f, seen, out = UNITS[unit], set(), []
    for n in names:
        for pts, closed in layers.get(n, []):
            p = [(x * f, y * f) for x, y in pts]
            key = frozenset((round(x, 2), round(y, 2)) for x, y in p)
            if key not in seen:
                seen.add(key)
                out.append((p, closed))
    return out


def area(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:]))) / 2


def box(pts):
    """(short side, long side) of the smallest rectangle around a shape, also when it is rotated."""
    best = None
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        a = math.atan2(y2 - y1, x2 - x1)
        c, s = math.cos(a), math.sin(a)
        u = [x * c + y * s for x, y in pts]
        v = [y * c - x * s for x, y in pts]
        w, h = max(u) - min(u), max(v) - min(v)
        if best is None or w * h < best[0]:
            best = (w * h, min(w, h), max(w, h))
    return (best[1], best[2]) if best else (0.0, 0.0)


def rectangles(layers, names, unit):
    """Count closed outlines by size. Returns ([(short_ft, long_ft, count)], ignored_open_shapes)."""
    groups, ignored = {}, 0
    for pts, closed in _unique(layers, names, unit):
        if not closed:
            ignored += 1
            continue
        a, b = box(pts)
        key = (round(a * 12, 1), round(b * 12, 1))  # nearest 0.1 inch
        if key[0] > 0:
            groups[key] = groups.get(key, 0) + 1
    return [(a / 12, b / 12, n) for (a, b), n in sorted(groups.items())], ignored


def areas(layers, names, unit):
    """Area (sq ft) of each closed outline, and the number of open shapes ignored."""
    shapes = _unique(layers, names, unit)
    return [area(p) for p, c in shapes if c and area(p) > 0.5], sum(1 for _, c in shapes if not c)


def length(layers, names, unit, two_faces):
    """Running length in feet. two_faces: the wall/beam is drawn with both edges, so take half."""
    total = sum(math.dist(a, b) for p, _ in _unique(layers, names, unit) for a, b in zip(p, p[1:]))
    return total / 2 if two_faces else total


def guess_layers(names):
    """Pre-select layers by common architectural & structural names."""
    out = {k: [] for k in ("foot", "cols", "beams", "slabs", "wall9", "wall45")}
    for n in names:
        s = n.lower().strip()
        if any(w in s for w in ("dim", "text", "txt", "hatch", "grid", "center", "centre", "defpoints", "door", "win", "furn")):
            continue
        if any(w in s for w in ("foot", "ftg", "fdn", "found", "exc", "pcc")):
            out["foot"].append(n)
        elif any(w in s for w in ("col", "pillar", "pier")):
            out["cols"].append(n)
        elif any(w in s for w in ("beam", "plinth", "lintel", "tie")):
            out["beams"].append(n)
        elif any(w in s for w in ("slab", "roof", "floor", "deck")):
            out["slabs"].append(n)
        elif any(w in s for w in ("wall", "brick", "mas", "parapet", "bdry", "ext", "int")):
            if any(x in s for x in ("4.5", "4-5", "4_5", "half", "int", "part")):
                out["wall45"].append(n)
            else:
                out["wall9"].append(n)
    return out
