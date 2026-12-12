#!/usr/bin/env python3
"""Blender test: the first beat of GROWTH (smash the wall, run, leap the gap, catch the ledge), rendered in real 3D
(Cycles: soft light, real shadows, bevelled blocks, depth of field). The same mocap poses and camera as growth.py.
After the render, each frame gets bloom, the 2D face, the name label and the channel tag in PIL.

    python3 stick/blender_test.py --stills 2.5 3.6 4.0 4.6     -> stick/blender_test/stills.png
    python3 stick/blender_test.py stick/blender-test.mp4
"""
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import bmesh  # noqa
from mathutils import Matrix, Vector  # noqa
from PIL import Image, ImageDraw  # noqa
import growth as G  # noqa
import hq  # noqa
import brand  # noqa
import perfect_wave as PW  # noqa
from compare import K, W, H  # noqa
from money_chars import S  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "blender_test")
U = 0.01                       # our units -> metres
FPS = 30
S0, S1 = 2.2, 5.0              # story seconds covered
SAMPLES = 14
LIMB_R = 33 * S / 2 * 1.05
HEAD_R = 35.5 * 1.1 * S


def V(x, y, z=0.0):
    """our (x right, y up, z into the screen) -> blender (X right, Y into the screen, Z up)"""
    return Vector((x * U, z * U, y * U))


# ---------------------------------------------------------------- materials
def mat_principled(name, col, rough=0.5, emit=None, strength=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def mat_outline():
    """inverted hull: the far side of a slightly bigger, flipped shell is black, the near side is invisible"""
    m = bpy.data.materials.new("outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.004, 0.005, 0.012, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def lin(c):
    return tuple((v / 255.0) ** 2.2 for v in c)


# ---------------------------------------------------------------- the scene
def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"

    # the sky: a vertical gradient in screen space
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*lin((22, 28, 52)), 1)
    ramp.color_ramp.elements[1].color = (*lin((5, 7, 16)), 1)
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0

    steel = mat_principled("steel", lin((52, 64, 100)), rough=0.55)
    tower = mat_principled("tower", lin((20, 25, 46)), rough=0.8)
    edge = mat_principled("edge", lin((120, 220, 255)), emit=lin((120, 220, 255)), strength=9.0)
    debris = mat_principled("debris", lin((84, 100, 142)), rough=0.5)

    def box(name, x0, x1, y0, y1, z0, z1, mat, bevel=7.0):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        o.name = name
        o.scale = ((x1 - x0) * U, (z1 - z0) * U, (y1 - y0) * U)
        o.location = V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        bpy.ops.object.transform_apply(scale=True)
        if bevel:
            m = o.modifiers.new("bev", "BEVEL")
            m.width = bevel * U
            m.segments = 3
            m.harden_normals = True
        o.data.materials.append(mat)
        return o

    Y_LOW = -1200.0
    for i, (x0, x1, y1) in enumerate([(-260, G.GAP0, 0.0), (G.GAP1, G.WALL2_X, G.P2_Y), (G.WALL2_X, G.BR0, G.Y3)]):
        box(f"plat{i}", x0, x1, Y_LOW, y1, -260, 260, steel, 9.0)
        box(f"edge{i}", x0 + 4, x1 - 4, y1 - 7, y1 + 1.5, -266, -258, edge, 0)
    for i, (x, w_, hgt, z) in enumerate(G.TOWERS):
        if -1500 < x < 4200:
            box(f"tower{i}", x - w_, x + w_, -800, hgt, z - 60, z + 60, tower, 0)
    # the wall of blocks (moved per frame)
    cubes = [box(f"cube{i}", 0, 72, 0, 72, -36, 36, debris, 5.0) for i in range(15)]

    # the figure: one mesh rebuilt per frame, with an inverted-hull outline
    me = bpy.data.meshes.new("growth")
    fig = bpy.data.objects.new("growth", me)
    sc.collection.objects.link(fig)
    body = mat_principled("body", lin((214, 244, 255)), rough=0.35, emit=lin((214, 244, 255)), strength=1.1)
    me.materials.append(body)
    me.materials.append(mat_outline())
    sol = fig.modifiers.new("outline", "SOLIDIFY")
    sol.thickness = 5.0 * U
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.material_offset = 1
    sol.use_rim = False

    # light: a soft key from the upper left front, a cool rim from behind, a soft fill
    def light(kind, loc, rot, energy, col, size=None):
        ld = bpy.data.lights.new(kind + str(len(bpy.data.lights)), kind)
        ld.energy = energy
        ld.color = col
        if size is not None:
            if kind == "SUN":
                ld.angle = size
            else:
                ld.size = size
        lo = bpy.data.objects.new(ld.name, ld)
        lo.location = loc
        lo.rotation_euler = rot
        sc.collection.objects.link(lo)
        return lo
    light("SUN", (0, 0, 0), (math.radians(50), 0, math.radians(-35)), 2.2, (0.85, 0.9, 1.0), math.radians(12))
    light("SUN", (0, 0, 0), (math.radians(-60), 0, math.radians(160)), 1.4, (0.45, 0.75, 1.0), math.radians(6))
    light("SUN", (0, 0, 0), (math.radians(80), 0, 0), 0.25, (0.6, 0.65, 0.9), math.radians(40))

    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 36.0
    cd.lens = G.CAM_F / H * 36.0
    cd.shift_y = (0.58 - 0.5)
    cd.clip_start, cd.clip_end = 1.0, 400.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 0.35
    return fig, cubes, cam


def capsule(bm, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    if L < 1e-6:
        return
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    m = Matrix.Translation((a + b) / 2) @ rot
    bmesh.ops.create_cone(bm, cap_ends=False, segments=14, radius1=r, radius2=r, depth=L, matrix=m)
    for p in (a, b):
        bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r, matrix=Matrix.Translation(p))


def set_figure(fig, p):
    bm = bmesh.new()
    J = {k: V(*v) for k, v in p.items()}
    for a, b in G.BONES:
        capsule(bm, J[a], J[b], LIMB_R * U)
    capsule(bm, J["neck"], J["head"], LIMB_R * U)
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=HEAD_R * U, matrix=Matrix.Translation(J["head"]))
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(fig.data)
    bm.free()
    fig.data.update()


def set_camera(cam, pc):
    cam.location = V(*pc.C)
    fw, up = pc.fw, pc.u
    f = Vector((fw[0], fw[2], fw[1]))
    u = Vector((up[0], up[2], up[1]))
    r = f.cross(u)
    M = Matrix((r, u, -f)).transposed()          # camera looks down -Z, +Y is up
    cam.rotation_euler = M.to_euler()


def render_raw(objs, s, path):
    fig, cubes, cam = objs
    set_figure(fig, G.growth_pose(s))
    for i, (c, (x, y, a)) in enumerate(zip(cubes, G.blocks(s))):
        c.location = V(x + 36, y + 36, ((i * 7) % 5 - 2) * 80.0)
        c.rotation_euler = (0, -a, 0)
    pc = G.camera(s)
    set_camera(cam, pc)
    cam.data.dof.focus_distance = pc.depth(G.growth_pose(s)["hip"]) * U
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def finish(path, s):
    """bloom, the 2D face, the name label, the channel tag"""
    a = np.asarray(Image.open(path).convert("RGB"))
    a = hq.bloom(a, 0.5, thr=170)
    im = Image.fromarray(a).convert("RGBA")
    cam = G.camera(s)
    p = G.growth_pose(s)
    sp = cam.pose(p)
    g = cam.scale_at(p["hip"])
    lay = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    f = 1 if sp["head"][0] >= sp["neck"][0] - 2 else -1
    G.big_face(lay, sp, G.g_expr(s), f, s, g)
    im.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    d = ImageDraw.Draw(im)
    hx, hy = sp["head"]
    PW.spaced(d, hx, hy - 40 - 42 * g, "GROWTH", PW.font(G.BOLD, 30), G.GROW + (245,), 4)
    return brand.tag(im).convert("RGB")


def main():
    os.makedirs(OUT, exist_ok=True)
    objs = build_scene()
    if "--stills" in sys.argv:
        ss = [float(v) for v in sys.argv[2:]] or [2.5, 3.6, 4.0, 4.6]
        tw, th = W // 2, H // 2
        sheet = Image.new("RGB", (tw * len(ss), th))
        for j, s in enumerate(ss):
            raw = os.path.join(OUT, f"raw_{j}.png")
            render_raw(objs, s, raw)
            sheet.paste(finish(raw, s).resize((tw, th), Image.LANCZOS), (j * tw, 0))
        sheet.save(os.path.join(OUT, "stills.png"))
        print(os.path.join(OUT, "stills.png"))
        return
    out = sys.argv[1]
    n = int((S1 - S0) * FPS)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    raw = os.path.join(OUT, "raw.png")
    for i in range(n):
        s = S0 + i / FPS
        render_raw(objs, s, raw)
        pr.stdin.write(np.asarray(finish(raw, s)).tobytes())
        print(i + 1, "/", n, flush=True)
    pr.stdin.close()
    pr.wait()
    print(out)


if __name__ == "__main__":
    main()
