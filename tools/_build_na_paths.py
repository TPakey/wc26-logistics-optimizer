"""Erzeugt data/geo/na_paths.json: projizierte, vereinfachte SVG-Pfade der
Landflächen USA/Kanada/Mexiko fürs Dashboard-Kartenfeld (viewBox 0 0 620 360).

- Fenster (lon/lat) passend zur Dashboard-Projektion.
- Ringe aufs Fenster clippen (Sutherland-Hodgman), projizieren, Douglas-Peucker.
- USA: nur Festland-Ringe (Alaska/Hawaii raus). CA/MX: südliche Teile im Fenster.
"""
import json
from pathlib import Path

GEO = Path(__file__).resolve().parent.parent / "data" / "geo"
LON0, LON1, LAT0, LAT1 = -127.0, -66.0, 15.0, 51.0


def project(lon, lat):
    return (30 + (lon + 128) / 62 * 560, 340 - (lat - 17) / 34 * 320)


def clip_rect(poly, xmin, ymin, xmax, ymax):
    """Sutherland-Hodgman gegen ein Achsen-Rechteck (lon=x, lat=y)."""
    def clip_edge(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            ina, inb = inside(a), inside(b)
            if ina:
                out.append(a)
                if not inb:
                    out.append(inter(a, b))
            elif inb:
                out.append(inter(a, b))
        return out
    if not poly:
        return poly
    p = poly
    p = clip_edge(p, lambda q: q[0] >= xmin, lambda a, b: (xmin, a[1] + (b[1]-a[1])*(xmin-a[0])/(b[0]-a[0])))
    if not p: return p
    p = clip_edge(p, lambda q: q[0] <= xmax, lambda a, b: (xmax, a[1] + (b[1]-a[1])*(xmax-a[0])/(b[0]-a[0])))
    if not p: return p
    p = clip_edge(p, lambda q: q[1] >= ymin, lambda a, b: (a[0] + (b[0]-a[0])*(ymin-a[1])/(b[1]-a[1]), ymin))
    if not p: return p
    p = clip_edge(p, lambda q: q[1] <= ymax, lambda a, b: (a[0] + (b[0]-a[0])*(ymax-a[1])/(b[1]-a[1]), ymax))
    return p


def dp(points, tol):
    """Douglas-Peucker auf projizierten Punkten."""
    if len(points) < 3:
        return points
    def perp(p, a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        if dx == 0 and dy == 0:
            return ((p[0]-a[0])**2 + (p[1]-a[1])**2) ** .5
        t = ((p[0]-a[0])*dx + (p[1]-a[1])*dy) / (dx*dx+dy*dy)
        t = max(0, min(1, t))
        px, py = a[0]+t*dx, a[1]+t*dy
        return ((p[0]-px)**2 + (p[1]-py)**2) ** .5
    dmax, idx = 0, 0
    for i in range(1, len(points)-1):
        d = perp(points[i], points[0], points[-1])
        if d > dmax:
            dmax, idx = d, i
    if dmax > tol:
        left = dp(points[:idx+1], tol)
        right = dp(points[idx+1:], tol)
        return left[:-1] + right
    return [points[0], points[-1]]


def rings_of(geom):
    t = geom["type"]
    if t == "Polygon":
        return [geom["coordinates"][0]]
    if t == "MultiPolygon":
        return [poly[0] for poly in geom["coordinates"]]
    return []


def bbox(ring):
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    return min(xs), min(ys), max(xs), max(ys)


def build_country(fname, us_only=False):
    gj = json.loads((GEO / fname).read_text())
    paths = []
    for feat in gj["features"]:
        for ring in rings_of(feat["geometry"]):
            mnx, mny, mxx, mxy = bbox(ring)
            if us_only:
                if not (mnx >= -127 and mxx <= -66 and mny >= 24 and mxy <= 50):
                    continue
            else:
                if mxx < LON0 or mnx > LON1 or mxy < LAT0 or mny > LAT1:
                    continue
            clipped = clip_rect([(p[0], p[1]) for p in ring], LON0, LAT0, LON1, LAT1)
            if len(clipped) < 3:
                continue
            proj = [project(lon, lat) for lon, lat in clipped]
            simp = dp(proj, 0.8)
            if len(simp) < 3:
                continue
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in simp) + " Z"
            paths.append(d)
    return paths


def main():
    out = {
        "us": build_country("USA.geojson", us_only=True),
        "ca": build_country("CAN.geojson"),
        "mx": build_country("MEX.geojson"),
    }
    (GEO / "na_paths.json").write_text(json.dumps(out))
    print("geschrieben:", GEO / "na_paths.json",
          "| us", len(out["us"]), "ca", len(out["ca"]), "mx", len(out["mx"]),
          "| chars", len(json.dumps(out)))


if __name__ == "__main__":
    main()
