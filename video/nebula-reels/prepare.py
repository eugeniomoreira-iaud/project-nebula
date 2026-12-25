"""Pack the real Almofala church for the film, from Nebula's own registration and octree.

Run in this folder with docs/design/video/.venv, after engine/ (see PLAN.md). Then run pair.py.
Outside: photogrammetry (drone), already in the SLAM frame. Inside and around: SLAM.
Film axes: front at y = 0 facing -y, axis at x = 0, floor at z = 0, tower 21 units high.
"""
import json, re, struct, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

here = Path(__file__).parent; repo = here / "../.."; data = here / "data"; rng = np.random.default_rng(7)
SLAM = repo / "../project-cirrus-data/.shots/data/almofala/slam_s20.las"
ROOT = np.array([-76, -65, -2.9]); EDGE = 128.0  # the root cube of the octree: the church then lies inside one node of level 2
centre = np.array(json.loads((data / "start.json").read_text())["centre"])

def slam():
    head = open(SLAM, "rb").read(400); off, = struct.unpack("<I", head[96:100]); s = np.array(struct.unpack("<6d", head[131:179]))
    m = np.fromfile(SLAM, np.dtype([("p", "<i4", 3), ("i", "V8"), ("c", "<u2", 3)]), offset=off)
    return m["p"] * s[:3] + s[3:] - centre, (m["c"] >> 8).astype(np.uint8)

def keys(p, size):
    q = np.floor(p / size).astype(np.int64) + 4096
    return (q[:, 0] << 26) | (q[:, 1] << 13) | q[:, 2]

turn = lambda a: np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
m = np.fromfile(data / "photo.bin", np.dtype([("p", "<f4", 3), ("c", "u1", 4)]))
p, pc = m["p"].astype(float), m["c"][:, :3]
q, qc = slam()
# turn the front to -y: the angle with the smallest box around the walls
walls = p[(p[:, 2] > 1) & (p[:, 2] < 3) & (np.hypot(p[:, 0], p[:, 1] - 10) < 22)][::20]
box = lambda a, v=walls: np.percentile(v @ turn(a).T, [1, 99], axis=0)
near = walls @ turn(np.radians(20)).T; walls = walls[(abs(near[:, 0]) < 9) & (near[:, 1] > -4) & (near[:, 1] < 26)]
angle = min(np.radians(np.arange(17, 23, 0.05)), key=lambda a: np.prod(np.ptp(box(a, walls), axis=0)[:2]))
b = box(angle, walls); p, q = p @ turn(angle).T, q @ turn(angle).T
move = np.array([-(b[0, 0] + b[1, 0]) / 2, -b[0, 1] + 0.05, 0]); p += move; q += move
church = (abs(p[:, 0]) < 9) & (p[:, 1] > -1) & (p[:, 1] < 6); FILM = 21 / np.sort(p[church, 2])[-20]
p *= FILM; q *= FILM
print("angle", np.degrees(angle).round(2), "film units per metre", FILM.round(4), "walls", (b * FILM).round(2).tolist())

inside = lambda v: ((abs(v[:, 0]) < 9.95) & (v[:, 1] > -0.6) & (v[:, 1] < 19.2)) | ((v[:, 0] > -4.1) & (v[:, 0] < 9.95) & (v[:, 1] >= 19.2) & (v[:, 1] < 30.3))
wall = (abs(p[:, 0]) < 9.36) & (p[:, 1] > -0.15) & (p[:, 1] < 29.8)
pb = inside(p) & (p[:, 2] > np.where(wall, 0.07, 0.6))
warm = pc[:, 0].astype(int) - pc[:, 2]; roof = (warm > 40) & (p[:, 2] > 4.2)
ok = np.all((q > ROOT) & (q < ROOT + [EDGE, EDGE, 26]), axis=1); q, qc = q[ok], qc[ok]
qb = inside(q) & (q[:, 2] < 21.1); raw = qc.copy()
# photographs leave holes in plain white walls: SLAM points there take the colour of the nearest photographed point
s = np.flatnonzero(pb)[::6]; i = np.flatnonzero(qb); d, j = cKDTree(p[s]).query(q[i], distance_upper_bound=0.37, workers=-1)
skin = np.isfinite(d); skin[skin] = ~roof[s[j[skin]]]; hole = i[skin & (d > 0.037)]; qc[hole] = pc[s[j[skin & (d > 0.037)]]]
rest = np.zeros(len(q), bool); rest[i[~skin]] = True; rest &= ~np.isin(keys(q, 0.147), np.unique(keys(p[pb], 0.147)))
fill = np.zeros(len(q), bool); fill[hole] = True

# around the church: height over the lowest point of each square
g = (np.floor(q[:, :2] / 1.3).astype(int) + 100) @ [256, 1]; low = np.full(65536, 99.0); np.minimum.at(low, g, q[:, 2]); h = q[:, 2] - low[g]
col = (np.floor(q[:, :2] / 0.65).astype(int) + 200) @ [1024, 1]; top = np.zeros(1 << 20); np.maximum.at(top, col, np.where(qb, 0, h))
people = ~qb & (h > 0.25) & (top[col] < 3.3)  # low loose things: people, motorbikes, benches
flat = lambda v: keys(np.c_[v[:, :2], np.zeros(len(v))], 0.65)
covered = (h <= 0.25) & np.isin(flat(q), np.unique(flat(p[~pb])))
r, gr, bl = qc.astype(float).T; cell = (np.floor(q / 1.1).astype(int) + 100) @ [65536, 256, 1]; many = np.bincount(cell, minlength=1 << 24)
green = (np.bincount(cell, (gr > r) & (gr > bl * 0.95), 1 << 24) / np.maximum(many, 1))[cell] > 0.45
under = np.full(1 << 20, 99.0); np.minimum.at(under, col, np.where(h > 0.8, h, 99)); square = np.hypot(q[:, 0], q[:, 1] - 15) < 43
around = ~qb & ~people & ~covered & ~((under[col] > 3.8) & (h > 3.8) & ~green & square) & ((h <= 0.25) | (many[cell] > 25))  # no wires, no specks

# class k: 0 ground, 1 wall, 2 vegetation, 3 wood, 4 roof, 5 other buildings, 6 poles
def part(v, c, k, b, src, n):
    i = rng.permutation(len(v))[:n]; print(len(v), "->", len(i)); f = lambda a: np.broadcast_to(a, len(v))[i]
    return v[i], c[i], f(k), f(b), f(src)
out = ~pb & np.all((p > ROOT) & (p < ROOT + [EDGE, EDGE, 26]), axis=1) & (p[:, 2] > -1.3)
wood = (q[:, 2] > 5.1) & (qc[:, 0].astype(int) - qc[:, 2] > 15)
main = [part(p[pb], pc[pb], np.where(roof, 4, 1)[pb], True, 0, 8_000_000), part(q[rest], qc[rest], np.where(wood, 3, 1)[rest], True, 1, 3_000_000),
        part(q[fill], qc[fill], 1, True, 1, 2_000_000), part(p[out], pc[out], np.where(p[out][:, 2] > 0.75, 6, 0), False, 0, 3_000_000),
        part(q[around], qc[around], np.where(h > 0.25, np.where(green, 2, np.where(square, 6, 5)), 0)[around], False, 1, 3_000_000)]
P, C, K, B, S = (np.concatenate(x) for x in zip(*main))
extra = part(q[qb], raw[qb], 1, True, 1, 2_500_000)  # the SLAM survey of the church as it is, for the registration scene

# Nebula's converter builds the octree of the film's cloud; the header carries the root cube
las, tree = data / "film.las", data / "film.octree"
rec = np.zeros(len(P), np.dtype([("p", "<i4", 3), ("i", "<u2"), ("f", "u1"), ("k", "u1"), ("x", "V4"), ("c", "<u2", 3)]))
rec["p"] = np.round((P - ROOT) * 1000); rec["i"] = K + 8 * B + 16 * S; rec["f"] = 9; rec["c"] = C.astype(np.uint16) * 257
hi = ROOT + EDGE
head = struct.pack("<4sHHIHH8sBB32s32sHHHIIBHI5I12d", b"LASF", 0, 0, 0, 0, 0, b"", 1, 2, b"", b"nebula-reels", 1, 2026, 227, 227, 0, 2, 26, len(P), len(P), 0, 0, 0, 0,
                   0.001, 0.001, 0.001, *ROOT, hi[0], ROOT[0], hi[1], ROOT[1], hi[2], ROOT[2])
with open(las, "wb") as f: f.write(head); rec.tofile(f)
subprocess.run([repo / "target/release/nebula-convert.exe", "--force", "-o", tree, las], check=True); las.unlink()

meta = json.loads((tree / "metadata.json").read_text()); assert meta["encoding"] == "DEFAULT"
assert np.allclose(meta["boundingBox"]["min"], ROOT, atol=0.01) and np.allclose(np.subtract(meta["boundingBox"]["max"], ROOT), EDGE, atol=0.01)
kind = {"int32": "<i4", "uint16": "<u2", "uint8": "u1", "float": "<f4"}
attr = np.dtype([(a["name"], kind[a["type"]], a["numElements"]) if a["numElements"] > 1 else (a["name"], kind[a["type"]]) for a in meta["attributes"]])
H = (tree / "hierarchy.bin").read_bytes(); nodes = []
def walk(at, size, name):  # one chunk, breadth first
    names = [name]
    for i in range(size // 22):
        t, mask, n, o, z = struct.unpack("<BBIqq", H[at + i * 22:at + i * 22 + 22])
        if t == 2 and i: walk(o, z, names[i]); continue
        nodes.append((names[i], n, o)); names += [names[i] + str(c) for c in range(8) if mask >> c & 1]
walk(0, meta["hierarchy"]["firstChunkSize"], "r")
pts = np.memmap(tree / "octree.bin", attr, "r"); level = np.zeros(len(pts), np.uint8)
for name, n, o in nodes: level[o // attr.itemsize:o // attr.itemsize + n] = len(name) - 1
assert sum(n for _, n, _ in nodes) == len(pts) == len(P), (len(nodes), len(pts), len(P))
P = pts["position"] * np.array(meta["scale"]) + meta["offset"]; C = (pts["rgb"] >> 8).astype(np.uint8); kb = pts["intensity"].astype(int)
o = rng.permutation(len(P)); n = len(P)
P, C, kb, L = P[o], C[o], kb[o], np.minimum(level[o], 7)
P, C, kb, L = (np.concatenate([a, e]) for a, e in zip((P, C, kb, L), (extra[0], extra[1], extra[2] + 8 + 16, np.zeros(len(extra[0]), int))))

lo, hi = P.min(0), P.max(0)
rec = np.zeros(len(P), np.dtype([("p", "<u2", 3), ("c", "u1", 3), ("k", "u1")]))
rec["p"] = np.round((P - lo) / (hi - lo) * 65535); rec["c"] = C
rec["k"] = kb + 32 * L  # class, church, SLAM, level of the octree
rec.tofile(here / "public/cloud.bin")
# nodes of the octree down to level 4: level, place, points, points of the church
at = np.floor((P[:n] - ROOT) / 8).astype(int).clip(0, 15); b = (kb[:n] & 8) > 0; table = []
have = {tuple(int("0" + "".join(str(int(c) >> s & 1) for c in name[1:]), 2) for s in (2, 1, 0)) + (len(name) - 1,) for name, _, _ in nodes if len(name) < 6}
for l in range(5):
    w = at >> (4 - l); k = (w[:, 0] << 2 * l) | (w[:, 1] << l) | w[:, 2]; all_, own = np.bincount(k, minlength=8 ** l), np.bincount(k, b, 8 ** l)
    for x, y, z, _ in sorted(v for v in have if v[3] == l): v = (x << 2 * l) | (y << l) | z; assert all_[v]; table.append([l, x, y, z, int(all_[v]), int(own[v])])
print("nodes", len(nodes), "per level", [sum(t[0] == l for t in table) for l in range(5)], "with the church", [sum(t[0] == l and t[5] > 0 for t in table) for l in range(5)])
svg = (repo / "docs/design/video/assets/nebula-512.svg").read_text(encoding="utf-8")
dots = [[float(v) for v in m] for m in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"[^>]*fill-opacity="([\d.]+)"', svg)]
fit = json.loads((data / "registration.json").read_text())
info = {"n": len(P), "main": n, "lo": lo.tolist(), "hi": hi.tolist(), "dots": dots, "root": ROOT.tolist(), "edge": EDGE, "nodes": table, "metre": FILM,
        "scale": fit["transform"]["scale"], "rmse": [x for x in fit["passes"] if x["kept"]][-1]["rmse"]}
(here / "public/data.json").write_text(json.dumps(info))
print(len(P), n, lo.round(1), hi.round(1), "classes", np.bincount(kb[:n] & 7), "levels", np.bincount(L[:n]))
w = b & (abs(P[:n, 0] - 0.2) < 0.3) & (abs(P[:n, 1] - 14) < 0.5); z = np.sort(P[:n, 2][w]); print("nave at the ruler: floor", np.percentile(z, 5).round(2), "top", z[-1].round(2), "gaps", [(z[k].round(2), z[k + 1].round(2)) for k in np.flatnonzero(np.diff(z) > 0.5)])
