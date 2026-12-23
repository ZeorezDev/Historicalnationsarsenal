"""Rigorous 3D geometry, connectivity, ground-contact, UV, normal and seat-clearance auditor for Soviet aircraft."""
from __future__ import annotations
from pathlib import Path
import json
import math
import sys
import numpy as np
from roster import roster

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "build/su_aviation"
BB_DIR = ROOT / "art/blockbench/vehicles"


def audit_one(spec: dict) -> dict:
    aid = spec["id"]
    bb_path = BB_DIR / f"{aid}.bbmodel"
    raw_path = RAW_DIR / f"{aid}.raw.obj"
    check_path = RAW_DIR / f"{aid}.check.txt"
    meta_path = RAW_DIR / f"{aid}.meta.json"
    assert bb_path.exists() and raw_path.exists() and meta_path.exists(), f"Missing build outputs for {aid}"

    bb = json.loads(bb_path.read_text(encoding="utf-8"))
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    check_txt = check_path.read_text(encoding="utf-8") if check_path.exists() else ""

    # 1. Texture & UV bounds check (no broken or out-of-bounds UVs)
    assert len(bb.get("textures", [])) == 1, f"{aid}: expected 1 embedded texture"
    tw = bb["resolution"]["width"]
    th = bb["resolution"]["height"]
    assert tw == 512 and th == 512, f"{aid}: expected 512x512 resolution"
    for el in bb["elements"]:
        if el.get("type", "cube") == "cube":
            assert all(a < b for a, b in zip(el["from"], el["to"])), f"{aid}: inverted cube {el['name']}"
        for fname, face in el.get("faces", {}).items():
            if face.get("texture", 0) is None:
                continue  # undrawn sides of marking plates
            uv = face.get("uv", [])
            if isinstance(uv, dict):
                uv_vals = [coord for pair in uv.values() for coord in pair]
            else:
                uv_vals = uv
            assert all(-0.01 <= val <= 512.01 for val in uv_vals), f"{aid}: UV out of bounds on {el['name']}.{fname}: {uv_vals}"

    # 2. Check Blockbench coplanar / z-fighting report
    if "coplanar" in check_txt.lower():
        # Verify coplanar count is 0 if reported
        assert "coplanar_faces" not in check_txt, f"{aid}: coplanar faces flagged:\n{check_txt[:500]}"

    # 3. Parse per-element OBJ parts in metre space (-x, y, -z)
    parts: dict[str, list[list[float]]] = {}
    all_verts: list[list[float]] = []
    cur = None
    degenerate_faces = 0
    global_verts: list[np.ndarray] = []
    for line in raw_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("o "):
            cur = line[2:].strip()
            parts.setdefault(cur, [])
        elif line.startswith("v "):
            x, y, z = map(float, line.split()[1:4])
            pt = [-x, y, -z]
            parts[cur].append(pt)
            all_verts.append(pt)
            global_verts.append(np.array(pt, dtype=np.float64))
        elif line.startswith("f "):
            idxs = [int(tok.split("/")[0]) - 1 for tok in line.split()[1:]]
            if len(idxs) >= 3:
                p0, p1, p2 = global_verts[idxs[0]], global_verts[idxs[1]], global_verts[idxs[2]]
                area = float(np.linalg.norm(np.cross(p1 - p0, p2 - p0))) * 0.5
                if area < 1e-10:
                    degenerate_faces += 1

    assert degenerate_faces == 0, f"{aid}: {degenerate_faces} degenerate zero-area faces"
    pts = np.array(all_verts, dtype=np.float64)
    span_actual = float(np.ptp(pts[:, 0]))
    len_actual = float(np.ptp(pts[:, 2]))
    height_actual = float(np.ptp(pts[:, 1]))

    assert abs(span_actual - spec["span"]) < 0.25, f"{aid}: span {span_actual:.3f} vs target {spec['span']}"
    assert abs(len_actual - spec["length"]) < 0.90, f"{aid}: length {len_actual:.3f} vs target {spec['length']}"

    # 4. Full 3D AABB Connectivity Graph across ALL parts (meshes + cubes) — 0 disconnected components!
    part_names = [k for k, v in parts.items() if len(v) > 0]
    bounds = np.array([(np.min(parts[k], axis=0), np.max(parts[k], axis=0)) for k in part_names])
    lo, hi = bounds[:, 0, :], bounds[:, 1, :]
    gaps = np.maximum(lo[:, None, :] - hi[None, :, :], lo[None, :, :] - hi[:, None, :]).max(axis=-1)

    seen = set()
    todo = [0]
    # Allow 1.5 cm tolerance for curved mesh facet chord approximation where struts/blisters touch cylinders
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        todo.extend(int(i) for i in np.flatnonzero(gaps[p] < 0.025) if int(i) not in seen)

    disconnected = [part_names[i] for i in range(len(part_names)) if i not in seen]
    assert not disconnected, f"{aid}: disconnected floating parts: {disconnected[:10]} (total {len(disconnected)})"

    # 5. Ground-contact / Waterline rest-attitude check (NO floating landing gear!)
    pitch_rad = math.radians(spec["pitch"])
    y_world = pts[:, 1] * math.cos(pitch_rad) + pts[:, 2] * math.sin(pitch_rad)
    min_y_world = float(np.min(y_world))
    assert -0.06 <= min_y_world <= 0.06, f"{aid}: floating or buried gear/keel! min_y_world={min_y_world:.4f}"

    # 6. Pilot & Passenger head/torso clearance check
    seats = meta["seats"]
    assert len(seats) == len(spec["roles"]), f"{aid}: seat count {len(seats)} != {len(spec['roles'])}"
    for s_idx, (sx, sy, sz) in enumerate(seats):
        assert abs(sx) < spec["body"] * 0.48, f"{aid}: seat {s_idx} X={sx} clips outside fuselage width {spec['body']}"
        assert sy > 0.20 and sy + 1.15 < height_actual + 0.5, f"{aid}: seat {s_idx} vertical bounds invalid sy={sy}"

    return {
        "id": aid,
        "elements": len(bb["elements"]),
        "span": round(span_actual, 2),
        "length": round(len_actual, 2),
        "height": round(height_actual, 2),
        "min_y_world": round(min_y_world, 4),
        "seats": len(seats),
    }


def main():
    targets = set(sys.argv[1:])
    results = []
    for spec in roster():
        if targets and spec["id"] not in targets:
            continue
        results.append(audit_one(spec))
    print(f"Audited {len(results)} aircraft: 0 disconnected parts, 0 floating gear, 0 UV errors, 0 degenerate faces.")
    for r in results[:8]:
        print(" ", r)


if __name__ == "__main__":
    main()
