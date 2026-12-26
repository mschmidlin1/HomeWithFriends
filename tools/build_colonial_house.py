"""Build a low-poly colonial house and export a Godot-ready GLB."""

from __future__ import annotations

import math
import os
import sys

import bpy
from mathutils import Vector


HOUSE_W = 12.0
HOUSE_D = 9.0
WALL_T = 0.18
FLOOR_T = 0.12
STORY_H = 2.80
EAVE_Z = STORY_H * 2.0
ROOF_RISE = 2.30
PORCH_D = 2.40
PORCH_SLAB = 0.16
HALL_HALF = 1.50
DOOR_W = 1.20
DOOR_H = 2.20
INT_DOOR_W = 1.10
INT_DOOR_H = 2.15
WIN_W = 1.10
WIN_H = 1.40
WIN_SILL = 0.90
FRONT_WIN_X = (-4.20, -2.20, 2.20, 4.20)
UPPER_FRONT_WIN_X = (-4.20, -2.20, 0.00, 2.20, 4.20)

EXPORT_PATH = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "assets", "models", "colonial_house.glb")
)


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def make_material(name: str, color: tuple[float, float, float, float]) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = 1.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.0
        elif "Specular" in bsdf.inputs:
            bsdf.inputs["Specular"].default_value = 0.0
    mat.diffuse_color = color
    return mat


def add_box(
    name: str,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
    zmin: float,
    zmax: float,
    mat: bpy.types.Material,
) -> bpy.types.Object | None:
    if xmax - xmin < 0.01 or ymax - ymin < 0.01 or zmax - zmin < 0.01:
        return None
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    hx = (xmax - xmin) * 0.5
    hy = (ymax - ymin) * 0.5
    hz = (zmax - zmin) * 0.5
    verts = [
        (-hx, -hy, -hz),
        (hx, -hy, -hz),
        (hx, hy, -hz),
        (-hx, hy, -hz),
        (-hx, -hy, hz),
        (hx, -hy, hz),
        (hx, hy, hz),
        (-hx, hy, hz),
    ]
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0),
    ]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj.location = ((xmin + xmax) * 0.5, (ymin + ymax) * 0.5, (zmin + zmax) * 0.5)
    obj.data.materials.append(mat)
    return obj


def add_mesh(name: str, verts: list[tuple[float, float, float]], faces: list[tuple[int, ...]], mat: bpy.types.Material) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj.data.materials.append(mat)
    return obj


def _inside_opening(h: float, v: float, openings: list[tuple[float, float, float, float]]) -> bool:
    for h0, h1, v0, v1 in openings:
        if h0 < h < h1 and v0 < v < v1:
            return True
    return False


def wall_along_x(
    prefix: str,
    x0: float,
    x1: float,
    y_center: float,
    z0: float,
    z1: float,
    openings: list[tuple[float, float, float, float]],
    mat: bpy.types.Material,
    thickness: float = WALL_T,
) -> None:
    xs = sorted({x0, x1, *[v for op in openings for v in (op[0], op[1])]})
    zs = sorted({z0, z1, *[v for op in openings for v in (op[2], op[3])]})
    y0 = y_center - thickness * 0.5
    y1 = y_center + thickness * 0.5
    n = 0
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            xa, xb = xs[i], xs[i + 1]
            za, zb = zs[j], zs[j + 1]
            if xb <= x0 or xa >= x1 or zb <= z0 or za >= z1:
                continue
            if _inside_opening((xa + xb) * 0.5, (za + zb) * 0.5, openings):
                continue
            add_box(f"{prefix}_{n}", xa, xb, y0, y1, za, zb, mat)
            n += 1


def wall_along_y(
    prefix: str,
    y0: float,
    y1: float,
    x_center: float,
    z0: float,
    z1: float,
    openings: list[tuple[float, float, float, float]],
    mat: bpy.types.Material,
    thickness: float = WALL_T,
) -> None:
    ys = sorted({y0, y1, *[v for op in openings for v in (op[0], op[1])]})
    zs = sorted({z0, z1, *[v for op in openings for v in (op[2], op[3])]})
    x0 = x_center - thickness * 0.5
    x1 = x_center + thickness * 0.5
    n = 0
    for i in range(len(ys) - 1):
        for j in range(len(zs) - 1):
            ya, yb = ys[i], ys[i + 1]
            za, zb = zs[j], zs[j + 1]
            if yb <= y0 or ya >= y1 or zb <= z0 or za >= z1:
                continue
            if _inside_opening((ya + yb) * 0.5, (za + zb) * 0.5, openings):
                continue
            add_box(f"{prefix}_{n}", x0, x1, ya, yb, za, zb, mat)
            n += 1


def slab_with_holes(
    prefix: str,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    holes: list[tuple[float, float, float, float]],
    mat: bpy.types.Material,
) -> None:
    xs = sorted({x0, x1, *[v for hole in holes for v in (hole[0], hole[1])]})
    ys = sorted({y0, y1, *[v for hole in holes for v in (hole[2], hole[3])]})
    n = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            xa, xb = xs[i], xs[i + 1]
            ya, yb = ys[j], ys[j + 1]
            cx = (xa + xb) * 0.5
            cy = (ya + yb) * 0.5
            if any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes):
                continue
            add_box(f"{prefix}_{n}", xa, xb, ya, yb, z0, z1, mat)
            n += 1


def add_window_frame(
    name: str,
    axis: str,
    center_h: float,
    wall_center: float,
    sill: float,
    mat: bpy.types.Material,
) -> None:
    t = 0.06
    d = WALL_T + 0.04
    hw = WIN_W * 0.5
    if axis == "x":
        y0, y1 = wall_center - d * 0.5, wall_center + d * 0.5
        add_box(f"{name}_l", center_h - hw - t, center_h - hw, y0, y1, sill, sill + WIN_H, mat)
        add_box(f"{name}_r", center_h + hw, center_h + hw + t, y0, y1, sill, sill + WIN_H, mat)
        add_box(f"{name}_b", center_h - hw - t, center_h + hw + t, y0, y1, sill - t, sill, mat)
        add_box(f"{name}_t", center_h - hw - t, center_h + hw + t, y0, y1, sill + WIN_H, sill + WIN_H + t, mat)
    else:
        x0, x1 = wall_center - d * 0.5, wall_center + d * 0.5
        add_box(f"{name}_l", x0, x1, center_h - hw - t, center_h - hw, sill, sill + WIN_H, mat)
        add_box(f"{name}_r", x0, x1, center_h + hw, center_h + hw + t, sill, sill + WIN_H, mat)
        add_box(f"{name}_b", x0, x1, center_h - hw - t, center_h + hw + t, sill - t, sill, mat)
        add_box(f"{name}_t", x0, x1, center_h - hw - t, center_h + hw + t, sill + WIN_H, sill + WIN_H + t, mat)


def add_column(name: str, x: float, y: float, z0: float, z1: float, mat: bpy.types.Material) -> None:
    add_box(name, x - 0.12, x + 0.12, y - 0.12, y + 0.12, z0, z1, mat)
    add_box(f"{name}_base", x - 0.16, x + 0.16, y - 0.16, y + 0.16, z0, z0 + 0.10, mat)
    add_box(f"{name}_cap", x - 0.16, x + 0.16, y - 0.16, y + 0.16, z1 - 0.10, z1, mat)


def add_stairs(
    prefix: str,
    x0: float,
    x1: float,
    y_start: float,
    z_start: float,
    rise_total: float,
    run_dir: float,
    mat: bpy.types.Material,
    ramp_mat: bpy.types.Material,
) -> tuple[float, float]:
    steps = 14
    rise = rise_total / steps
    run = 0.26
    y = y_start
    for i in range(steps):
        z0 = z_start + i * rise
        z1 = z0 + rise
        y_next = y + run_dir * run
        ya, yb = (y, y_next) if run_dir > 0 else (y_next, y)
        add_box(f"NoCol_{prefix}_step_{i}", x0, x1, ya, yb, z0, z1, mat)
        y = y_next
    y_end = y
    # Walkable ramp just under the step noses.
    ramp_thickness = 0.08
    y_a, y_b = (y_start, y_end) if run_dir > 0 else (y_end, y_start)
    z_a = z_start + 0.02
    z_b = z_start + rise_total + 0.02
    if run_dir < 0:
        z_a, z_b = z_b, z_a
    verts = [
        (x0, y_a, z_a),
        (x1, y_a, z_a),
        (x1, y_b, z_b),
        (x0, y_b, z_b),
        (x0, y_a, z_a - ramp_thickness),
        (x1, y_a, z_a - ramp_thickness),
        (x1, y_b, z_b - ramp_thickness),
        (x0, y_b, z_b - ramp_thickness),
    ]
    faces = [
        (0, 1, 2, 3),
        (4, 7, 6, 5),
        (0, 4, 5, 1),
        (1, 5, 6, 2),
        (2, 6, 7, 3),
        (3, 7, 4, 0),
    ]
    add_mesh(f"{prefix}_ramp", verts, faces, ramp_mat)
    return y_start, y_end


def build_house() -> None:
    clear_scene()
    white = make_material("WhiteExterior", (0.96, 0.96, 0.94, 1.0))
    interior = make_material("WhiteInterior", (0.93, 0.93, 0.91, 1.0))
    floor_mat = make_material("Floor", (0.86, 0.84, 0.80, 1.0))
    roof_mat = make_material("Roof", (0.55, 0.58, 0.62, 1.0))
    ramp_mat = make_material("Ramp", (0.86, 0.84, 0.80, 1.0))

    x0, x1 = -HOUSE_W * 0.5, HOUSE_W * 0.5
    y0, y1 = -HOUSE_D * 0.5, HOUSE_D * 0.5
    z_floor1 = 0.0
    z_floor2 = STORY_H
    z_attic = EAVE_Z

    # Floors
    add_box("Floor_1", x0, x1, y0, y1, z_floor1 - FLOOR_T, z_floor1, floor_mat)
    stair_x0, stair_x1 = 0.28, 1.32
    stair_y_start = 1.70
    stair_run = 14 * 0.26
    stair_y_end = stair_y_start - stair_run
    hole_f2 = (stair_x0 - 0.04, stair_x1 + 0.04, stair_y_end - 0.05, stair_y_start + 0.10)
    slab_with_holes("Floor_2", x0, x1, y0, y1, z_floor2 - FLOOR_T, z_floor2, [hole_f2], floor_mat)

    attic_stair_x0, attic_stair_x1 = -1.32, -0.28
    attic_stair_y_start = -1.70
    attic_stair_y_end = attic_stair_y_start + stair_run
    hole_attic = (
        attic_stair_x0 - 0.04,
        attic_stair_x1 + 0.04,
        attic_stair_y_start - 0.10,
        attic_stair_y_end + 0.05,
    )
    slab_with_holes("Floor_Attic", x0 + WALL_T, x1 - WALL_T, y0 + WALL_T, y1 - WALL_T, z_attic - FLOOR_T, z_attic, [hole_attic], floor_mat)

    # Exterior walls, story 1
    front_openings_1 = [(-DOOR_W * 0.5, DOOR_W * 0.5, 0.0, DOOR_H)]
    for cx in FRONT_WIN_X:
        front_openings_1.append((cx - WIN_W * 0.5, cx + WIN_W * 0.5, WIN_SILL, WIN_SILL + WIN_H))
    wall_along_x("ExtFront1", x0, x1, y1, 0.0, STORY_H, front_openings_1, white)

    back_openings_1 = []
    for cx in (-3.60, 0.00, 3.60):
        back_openings_1.append((cx - WIN_W * 0.5, cx + WIN_W * 0.5, WIN_SILL, WIN_SILL + WIN_H))
    wall_along_x("ExtBack1", x0, x1, y0, 0.0, STORY_H, back_openings_1, white)

    side_openings_1 = [
        (-2.40 - WIN_W * 0.5, -2.40 + WIN_W * 0.5, WIN_SILL, WIN_SILL + WIN_H),
        (2.40 - WIN_W * 0.5, 2.40 + WIN_W * 0.5, WIN_SILL, WIN_SILL + WIN_H),
    ]
    wall_along_y("ExtLeft1", y0, y1, x0, 0.0, STORY_H, side_openings_1, white)
    wall_along_y("ExtRight1", y0, y1, x1, 0.0, STORY_H, side_openings_1, white)

    # Exterior walls, story 2
    front_openings_2 = []
    for cx in UPPER_FRONT_WIN_X:
        front_openings_2.append((cx - WIN_W * 0.5, cx + WIN_W * 0.5, STORY_H + WIN_SILL, STORY_H + WIN_SILL + WIN_H))
    wall_along_x("ExtFront2", x0, x1, y1, STORY_H, EAVE_Z, front_openings_2, white)

    back_openings_2 = []
    for cx in (-3.60, 0.00, 3.60):
        back_openings_2.append((cx - WIN_W * 0.5, cx + WIN_W * 0.5, STORY_H + WIN_SILL, STORY_H + WIN_SILL + WIN_H))
    wall_along_x("ExtBack2", x0, x1, y0, STORY_H, EAVE_Z, back_openings_2, white)

    side_openings_2 = [
        (-2.40 - WIN_W * 0.5, -2.40 + WIN_W * 0.5, STORY_H + WIN_SILL, STORY_H + WIN_SILL + WIN_H),
        (2.40 - WIN_W * 0.5, 2.40 + WIN_W * 0.5, STORY_H + WIN_SILL, STORY_H + WIN_SILL + WIN_H),
    ]
    wall_along_y("ExtLeft2", y0, y1, x0, STORY_H, EAVE_Z, side_openings_2, white)
    wall_along_y("ExtRight2", y0, y1, x1, STORY_H, EAVE_Z, side_openings_2, white)

    # Interior partitions, both stories
    for story, z_base in ((1, 0.0), (2, STORY_H)):
        hall_doors_left = [
            (2.10, 2.10 + INT_DOOR_W, z_base, z_base + INT_DOOR_H),
            (-2.10 - INT_DOOR_W, -2.10, z_base, z_base + INT_DOOR_H),
        ]
        hall_doors_right = list(hall_doors_left)
        wall_along_y(f"HallLeft{story}", y0 + WALL_T, y1 - WALL_T, -HALL_HALF, z_base, z_base + STORY_H, hall_doors_left, interior)
        wall_along_y(f"HallRight{story}", y0 + WALL_T, y1 - WALL_T, HALL_HALF, z_base, z_base + STORY_H, hall_doors_right, interior)

        left_cross_door = (-4.21, -3.11, z_base, z_base + INT_DOOR_H)
        right_cross_door = (3.11, 4.21, z_base, z_base + INT_DOOR_H)
        wall_along_x(f"CrossLeft{story}", x0 + WALL_T, -HALL_HALF, 0.0, z_base, z_base + STORY_H, [left_cross_door], interior)
        wall_along_x(f"CrossRight{story}", HALL_HALF, x1 - WALL_T, 0.0, z_base, z_base + STORY_H, [right_cross_door], interior)

    # Stairs
    add_stairs("MainStair", stair_x0, stair_x1, stair_y_start, 0.0, STORY_H, -1.0, floor_mat, ramp_mat)
    add_stairs("AtticStair", attic_stair_x0, attic_stair_x1, attic_stair_y_start, STORY_H, STORY_H, 1.0, floor_mat, ramp_mat)

    # Simple stair rails
    add_box("RailMain", stair_x0 - 0.06, stair_x0, stair_y_end, stair_y_start, 0.90, 1.00, white)
    add_box("RailAttic", attic_stair_x1, attic_stair_x1 + 0.06, attic_stair_y_start, attic_stair_y_end, STORY_H + 0.90, STORY_H + 1.00, white)

    # Porch
    porch_y0 = y1
    porch_y1 = y1 + PORCH_D
    add_box("PorchFloor", x0, x1, porch_y0, porch_y1, -PORCH_SLAB, 0.0, floor_mat)
    add_box("PorchStep", -1.10, 1.10, porch_y1, porch_y1 + 0.40, -PORCH_SLAB, -PORCH_SLAB * 0.5, floor_mat)
    col_y = porch_y1 - 0.22
    for i, cx in enumerate((-5.40, -1.80, 1.80, 5.40)):
        add_column(f"Column{i}", cx, col_y, 0.0, 2.55, white)
    add_box("PorchBeam", x0, x1, porch_y1 - 0.34, porch_y1 - 0.10, 2.55, 2.72, white)
    add_box("PorchRoof", x0 - 0.15, x1 + 0.15, y1 - 0.05, porch_y1 + 0.15, 2.72, 2.86, roof_mat)

    # Window frames
    for i, cx in enumerate(FRONT_WIN_X):
        add_window_frame(f"WF1_{i}", "x", cx, y1, WIN_SILL, white)
    for i, cx in enumerate(UPPER_FRONT_WIN_X):
        add_window_frame(f"WF2_{i}", "x", cx, y1, STORY_H + WIN_SILL, white)
    for i, cx in enumerate((-3.60, 0.00, 3.60)):
        add_window_frame(f"WB1_{i}", "x", cx, y0, WIN_SILL, white)
        add_window_frame(f"WB2_{i}", "x", cx, y0, STORY_H + WIN_SILL, white)
    for i, cy in enumerate((-2.40, 2.40)):
        add_window_frame(f"WL1_{i}", "y", cy, x0, WIN_SILL, white)
        add_window_frame(f"WR1_{i}", "y", cy, x1, WIN_SILL, white)
        add_window_frame(f"WL2_{i}", "y", cy, x0, STORY_H + WIN_SILL, white)
        add_window_frame(f"WR2_{i}", "y", cy, x1, STORY_H + WIN_SILL, white)

    # Front door surround
    add_box("DoorSurroundL", -DOOR_W * 0.5 - 0.08, -DOOR_W * 0.5, y1 + 0.02, y1 + 0.08, 0.0, DOOR_H + 0.08, white)
    add_box("DoorSurroundR", DOOR_W * 0.5, DOOR_W * 0.5 + 0.08, y1 + 0.02, y1 + 0.08, 0.0, DOOR_H + 0.08, white)
    add_box("DoorSurroundT", -DOOR_W * 0.5 - 0.08, DOOR_W * 0.5 + 0.08, y1 + 0.02, y1 + 0.08, DOOR_H, DOOR_H + 0.10, white)

    # Roof: side-gabled, ridge along X
    overhang = 0.35
    peak_z = EAVE_Z + ROOF_RISE
    rx0, rx1 = x0 - overhang, x1 + overhang
    ry0, ry1 = y0 - overhang, y1 + overhang
    thickness = 0.10

    def roof_slab(name: str, y_eave: float, z_eave: float, y_peak: float, z_peak: float) -> None:
        verts = [
            (rx0, y_eave, z_eave),
            (rx1, y_eave, z_eave),
            (rx1, y_peak, z_peak),
            (rx0, y_peak, z_peak),
            (rx0, y_eave, z_eave - thickness),
            (rx1, y_eave, z_eave - thickness),
            (rx1, y_peak, z_peak - thickness),
            (rx0, y_peak, z_peak - thickness),
        ]
        faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        add_mesh(name, verts, faces, roof_mat)

    roof_slab("RoofFront", ry1, EAVE_Z, 0.0, peak_z)
    roof_slab("RoofBack", ry0, EAVE_Z, 0.0, peak_z)

    # Gable end walls
    gable_t = WALL_T
    left_verts = [
        (x0, y0, EAVE_Z),
        (x0, y1, EAVE_Z),
        (x0, 0.0, peak_z),
        (x0 + gable_t, y0, EAVE_Z),
        (x0 + gable_t, y1, EAVE_Z),
        (x0 + gable_t, 0.0, peak_z),
    ]
    right_verts = [
        (x1, y0, EAVE_Z),
        (x1, 0.0, peak_z),
        (x1, y1, EAVE_Z),
        (x1 - gable_t, y0, EAVE_Z),
        (x1 - gable_t, 0.0, peak_z),
        (x1 - gable_t, y1, EAVE_Z),
    ]
    gable_faces = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    add_mesh("GableLeft", left_verts, gable_faces, white)
    add_mesh("GableRight", right_verts, gable_faces, white)

    # Parent everything under one root for a clean Godot import
    root = bpy.data.objects.new("ColonialHouse", None)
    bpy.context.collection.objects.link(root)
    for obj in list(bpy.context.collection.objects):
        if obj != root:
            obj.parent = root

    os.makedirs(os.path.dirname(EXPORT_PATH), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=EXPORT_PATH,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_extras=False,
        export_cameras=False,
        export_lights=False,
    )
    print(f"Exported {EXPORT_PATH}")


if __name__ == "__main__":
    build_house()
