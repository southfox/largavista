#!/usr/bin/env python3
"""Reference implementation of the Largavista geo math, used to generate test expectations.

Both LargavistaGeo (Swift) and :geo (Kotlin) must reproduce shared/fixtures/expected.json.
Usage: python3 shared/tools/reference.py  (rewrites shared/fixtures/expected.json)

Conventions (see shared/GEO_SPEC.md):
- WGS84 ellipsoid; heights are treated as ellipsoidal (geoid ignored in the POC).
- ENU: x East, y North, z Up at the observer.
- azimuth: degrees clockwise from true north, [0, 360).
- elevation: degrees above the local horizontal; apparent = with refraction k=0.13.
- camera: yaw (clockwise from north), pitch (up +), roll (clockwise as the user sees the screen +).
"""
import json, math, os

A = 6378137.0
F = 1 / 298.257223563
E2 = F * (2 - F)
R_MEAN = 6371008.8
K_REFRACTION = 0.13


def ecef(lat, lon, h):
    la, lo = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(la) ** 2)
    return ((n + h) * math.cos(la) * math.cos(lo), (n + h) * math.cos(la) * math.sin(lo), (n * (1 - E2) + h) * math.sin(la))


def enu(o, t):
    ox, oy, oz = ecef(o["lat"], o["lon"], o["ele"] + o.get("eye", 0))
    tx, ty, tz = ecef(t["lat"], t["lon"], t["ele"])
    dx, dy, dz = tx - ox, ty - oy, tz - oz
    la, lo = math.radians(o["lat"]), math.radians(o["lon"])
    e = -math.sin(lo) * dx + math.cos(lo) * dy
    n = -math.sin(la) * math.cos(lo) * dx - math.sin(la) * math.sin(lo) * dy + math.cos(la) * dz
    u = math.cos(la) * math.cos(lo) * dx + math.cos(la) * math.sin(lo) * dy + math.sin(la) * dz
    return e, n, u


def observe(v):
    e, n, u = v
    horiz = math.hypot(e, n)
    u_app = u + K_REFRACTION * horiz * horiz / (2 * R_MEAN)
    return {
        "east": e, "north": n, "up": u,
        "azimuth": math.degrees(math.atan2(e, n)) % 360,
        "elevation": math.degrees(math.atan2(u, horiz)),
        "apparentElevation": math.degrees(math.atan2(u_app, horiz)),
        "horizontalDistance": horiz,
        "distance": math.sqrt(e * e + n * n + u * u),
    }


def camera_basis(yaw, pitch, roll):
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    f = (math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))
    r0 = (math.cos(y), -math.sin(y), 0.0)
    u0 = (r0[1] * f[2] - r0[2] * f[1], r0[2] * f[0] - r0[0] * f[2], r0[0] * f[1] - r0[1] * f[0])
    right = tuple(r0[i] * math.cos(r) - u0[i] * math.sin(r) for i in range(3))
    up = tuple(u0[i] * math.cos(r) + r0[i] * math.sin(r) for i in range(3))
    return right, up, f


def project(v_apparent, cam):
    right, up, fwd = camera_basis(cam["yaw"], cam["pitch"], cam["roll"])
    dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
    x, y, z = dot(v_apparent, right), dot(v_apparent, up), dot(v_apparent, fwd)
    if z <= 0:
        return None
    w, h = cam["width"], cam["height"]
    focal = (w / 2) / math.tan(math.radians(cam["hfov"]) / 2)
    return {"x": w / 2 + focal * x / z, "y": h / 2 - focal * y / z}


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    places = json.load(open(os.path.join(root, "fixtures", "places.json")))
    obs = {o["id"]: o for o in places["observers"]}
    observations, projections = [], []
    for o in places["observers"]:
        for t in places["targets"]:
            observations.append({"observer": o["id"], "target": t["id"], **observe(enu(o, t))})
    for cam in places["cameras"]:
        o = obs[cam["observer"]]
        for t in places["targets"]:
            ob = observe(enu(o, t))
            h = ob["horizontalDistance"]
            u_app = ob["up"] + K_REFRACTION * h * h / (2 * R_MEAN)
            p = project((ob["east"], ob["north"], u_app), cam)
            onscreen = p is not None and 0 <= p["x"] <= cam["width"] and 0 <= p["y"] <= cam["height"]
            projections.append({"camera": cam["id"], "target": t["id"], "inFront": p is not None,
                                "onScreen": onscreen, **(p or {})})
    out = {"tolerance": {"degrees": 1e-6, "meters": 1e-3, "pixels": 1e-3},
           "constants": {"a": A, "f": F, "meanRadius": R_MEAN, "refraction": K_REFRACTION},
           "observations": observations, "projections": projections}
    with open(os.path.join(root, "fixtures", "expected.json"), "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for p in projections:
        if p["onScreen"]:
            print(f'{p["camera"]:26} {p["target"]:22} x={p["x"]:7.1f} y={p["y"]:7.1f}')


if __name__ == "__main__":
    main()
