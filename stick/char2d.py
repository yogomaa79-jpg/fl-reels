#!/usr/bin/env python3
"""TWO PATHS - the 2D stick character, measured off the reference frame.

Every number in char2d_geom.json was fitted to the reference silhouette (720x1280, figure 273 px
tall) by minimising the two-way distance between outlines: mean gap 0.85 px all the way round at
his own resolution. Nothing here is eyeballed.

The character is drawn as tapered capsules with round knobs at the joints, one continuous piece per
limb chain, then a dark seam where two chains meet (his figure is separate pieces that touch, and
the seams are what make the joints read), then the bloom, measured off his frame: a tight 1.5 px
blur at 0.40 and a wide 4 px blur at 0.22, added as light.

    python3 stick/char2d.py --geom                    # the measured geometry
    python3 stick/char2d.py --still out.png           # his pose at his resolution, 720x1280
    python3 stick/char2d.py --still out.png --w 1080 --h 1920 --scale 1.5
    python3 stick/char2d.py --cmp his.png out.png     # score a still against his frame
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "char2d_geom.json")))

H0 = float(G["figure_height_px"])          # his figure's height in px at scale 1
HIP0 = tuple(G["points"]["hip"])
HEAD_R = float(G["head_r"])
RAD = {k: tuple(v) for k, v in G["radii"].items()}
BONES = [tuple(k.split("-")) for k in RAD]
SHADE = G["shade"]
GLOW = G["glow"]

# pose in px at scale 1, relative to the hip, y up - the same convention as perfect_wave.STAND
STANCE = {n: (v[0] - HIP0[0], HIP0[1] - v[1]) for n, v in G["points"].items()}

# back to front
ORDER = ["arm_far", "leg_far", "leg_far_foot", "torso", "neck", "head", "leg_near", "arm_near"]
PART_BONES = {
    "arm_far": [("neck", "er"), ("er", "hr")],
    "leg_far": [("hip", "kr"), ("kr", "fr")],
    "leg_far_foot": [("fr", "tr")],
    "torso": [("neck", "hip")],
    "neck": [("head", "neck")],
    "head": [],
    "leg_near": [("hip", "kl"), ("kl", "fl"), ("fl", "tl")],
    "arm_near": [("neck", "el"), ("el", "hl")],
}
# A crevice is dark on both sides, so every part is shaded by whichever parts its surface runs close
# to - in front or behind. Parts are grouped the way his figure is grouped: one piece per limb chain,
# so there is no seam at the near elbow, knee or ankle, and a seam at the far ankle where his far leg
# is two pieces. Each entry below is a seam measured in his frame, not a guess.
FAR = {"arm_far", "leg_far", "leg_far_foot"}
NECK_T0 = 0.60


def rot(p, a):
    if not a:
        return p
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def place(pose, hip, facing=1, scale=1.0, ang=0.0):
    """pose (y up, relative to the hip) -> screen points, exactly like ai_job.place"""
    out = {"hip": (hip[0], hip[1])}
    for j, (x, y) in pose.items():
        dx, dy = rot((x * facing * scale, y * scale), ang)
        out[j] = (hip[0] + dx, hip[1] - dy)
    return out


def stance(hip, scale=1.0, facing=1, ang=0.0):
    return place(STANCE, hip, facing, scale, ang)


def _capsule(d, ax, ay, bx, by, r0, r1, ss):
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    if L < 1e-9:
        d.ellipse([(ax - r0) * ss, (ay - r0) * ss, (ax + r0) * ss, (ay + r0) * ss], fill=255)
        return
    nx, ny = -dy / L, dx / L
    d.polygon([((ax + nx * r0) * ss, (ay + ny * r0) * ss), ((bx + nx * r1) * ss, (by + ny * r1) * ss),
               ((bx - nx * r1) * ss, (by - ny * r1) * ss), ((ax - nx * r0) * ss, (ay - ny * r0) * ss)], fill=255)
    for (cx, cy), r in (((ax, ay), r0), ((bx, by), r1)):
        d.ellipse([(cx - r) * ss, (cy - r) * ss, (cx + r) * ss, (cy + r) * ss], fill=255)


def _masks(pts, s, box, ss):
    x0, y0, x1, y1 = box
    w, h = int(round((x1 - x0) * ss)), int(round((y1 - y0) * ss))
    out = {}
    for part in ORDER:
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        for a, b in PART_BONES[part]:
            ra, rb = RAD[a + "-" + b]
            ax, ay = (pts[a][0] - x0), (pts[a][1] - y0)
            bx, by = (pts[b][0] - x0), (pts[b][1] - y0)
            if part == "neck":                       # start under the head's surface, not at its centre
                t0 = NECK_T0
                ax, ay = ax + (bx - ax) * t0, ay + (by - ay) * t0
            _capsule(d, ax, ay, bx, by, ra * s, rb * s, ss)
        if part == "head":
            cx, cy = pts["head"][0] - x0, pts["head"][1] - y0
            r = HEAD_R * s
            d.ellipse([(cx - r) * ss, (cy - r) * ss, (cx + r) * ss, (cy + r) * ss], fill=255)
        out[part] = np.asarray(m, np.float32) / 255.0
    return out


def render(pts, s=1.0, size=(720, 1280), ss=4, glow=True):
    """the character as light (float RGB, 0..1) on a frame of `size`; returns (light, box)"""
    xs = [p[0] for p in pts.values()]
    ys = [p[1] for p in pts.values()]
    pad = (HEAD_R + max(max(r) for r in RAD.values())) * s + 40 * s
    x0 = max(0, int(math.floor(min(xs) - pad)))
    y0 = max(0, int(math.floor(min(ys) - pad)))
    x1 = min(size[0], int(math.ceil(max(xs) + pad)))
    y1 = min(size[1], int(math.ceil(max(ys) + pad)))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None, None
    box = (x0, y0, x1, y1)
    mk = _masks(pts, s, box, ss)
    seam_sig = SHADE["seam_sigma_px"] * s * ss       # occlusion falls off over ~2 sigma from the join

    from scipy import ndimage as ndi
    rgb = np.zeros(mk["torso"].shape + (3,), np.float32)
    alpha = np.zeros(mk["torso"].shape, np.float32)
    # only the part of a surface you can actually see casts a crevice: a limb hidden behind another
    # one must not darken the limb in front of it
    vis = {}
    behind = np.zeros_like(mk["torso"])
    for q in reversed(ORDER):
        vis[q] = np.clip(mk[q] - behind, 0, 1)
        behind = np.maximum(behind, mk[q])
    DT = {q: ndi.distance_transform_edt(vis[q] < 0.5) for q in ORDER}
    for part in ORDER:
        m = mk[part]
        ao = np.zeros_like(m)
        for q in ORDER:
            if q == part:
                continue
            ao = np.maximum(ao, np.exp(-(DT[q] / max(0.5, seam_sig)) ** 2))
        body = {"arm_far": SHADE["far"], "leg_far": SHADE.get("far_leg", SHADE["far"]),
                "leg_far_foot": SHADE.get("far_foot", SHADE["far"])}.get(part, 1.0)
        col = body * (1.0 - SHADE["seam"] * ao)
        a = m[..., None]
        rgb = np.clip(col[..., None], 0, 1) * a + rgb * (1 - a)
        alpha = m + alpha * (1 - m)

    # the seams: a thin dark line across the limb at each joint, as deep and as wide as his frame measures
    for sm in G.get("seams", []):
        a, b = sm["bone"]
        pa, pb = np.array(pts[a], float), np.array(pts[b], float)
        at = pa + (pb - pa) * sm["t"]
        d = pb - pa
        L = math.hypot(*d)
        if L < 1e-6:
            continue
        d = d / L
        per = np.array([-d[1], d[0]])
        r = RAD[a + "-" + b][0] if sm["t"] < 0.5 else RAD[a + "-" + b][1]
        half = max(2.0, sm["half_r"] * r * s)
        m = Image.new("L", (int(round((box[2] - box[0]) * ss)), int(round((box[3] - box[1]) * ss))), 0)
        md = ImageDraw.Draw(m)
        p1 = (at - per * half - np.array(box[:2])) * ss
        p2 = (at + per * half - np.array(box[:2])) * ss
        md.line([tuple(p1), tuple(p2)], fill=255, width=max(1, int(round(1.2 * s * ss))))
        band = np.asarray(m.filter(ImageFilter.GaussianBlur(sm["sigma"] * s * ss)), np.float32) / 255.0
        if band.max() > 0:
            band /= band.max()
            rgb *= (1.0 - sm["depth"] * band * alpha)[..., None]

    # down to 1x
    h, w = alpha.shape[0] // ss, alpha.shape[1] // ss
    rgb = rgb.reshape(h, ss, w, ss, 3).mean((1, 3))
    alpha = alpha.reshape(h, ss, w, ss).mean((1, 3))

    render.last_alpha = alpha
    if glow:
        lum = rgb.mean(2)                                  # what the figure actually emits: the bloom comes from this
        A = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8))
        t = np.asarray(A.filter(ImageFilter.GaussianBlur(GLOW["tight_sigma"] * s)), np.float32) / 255.0
        wd = np.asarray(A.filter(ImageFilter.GaussianBlur(GLOW["wide_sigma"] * s)), np.float32) / 255.0
        rgb = rgb + (GLOW["tight_amp"] * t + GLOW["wide_amp"] * wd)[..., None]
        cb = GLOW.get("final_blur", 0.0) * s
        if cb > 0:                                         # his whole frame is soft: the edge ramps over ~3 px
            rgb = np.asarray(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(cb)), np.float32) / 255.0
    return np.clip(rgb, 0, 1), box


def figure(frame, pts, s=1.0, gain=1.0):
    """add the character to a float RGB frame (0..1), as light - the figure is self-lit"""
    light, box = render(pts, s, size=(frame.shape[1], frame.shape[0]))
    if light is None:
        return frame
    x0, y0, x1, y1 = box
    frame[y0:y1, x0:x1] = np.clip(frame[y0:y1, x0:x1] + light * gain, 0, 1)
    return frame


# ---------------------------------------------------------------- checks
def sil(gray, th=140):
    from scipy import ndimage as ndi
    S = gray > th
    d = ndi.binary_dilation(S, np.ones((7, 7)))
    lab, n = ndi.label(d)
    sizes = ndi.sum(d, lab, range(1, n + 1))
    S = S & (lab == int(np.argmax(sizes)) + 1)
    ys, xs = np.nonzero(S)
    return S, int(ys.min()), int(ys.max())


def score(his_png, ours_png, th=140):
    from scipy import ndimage as ndi
    A = np.asarray(Image.open(his_png).convert("L")).astype(np.float32)
    B = np.asarray(Image.open(ours_png).convert("L")).astype(np.float32)
    Sa, ta, ba = sil(A, th)
    Sb, tb, bb = sil(B, th)
    CA = Sa & ~ndi.binary_erosion(Sa, np.ones((3, 3)))
    CB = Sb & ~ndi.binary_erosion(Sb, np.ones((3, 3)))
    dA = ndi.distance_transform_edt(~CA)
    dB = ndi.distance_transform_edt(~CB)
    gap = 0.5 * (dB[CA].mean() + dA[CB].mean())
    inter = np.logical_and(Sa, Sb).sum()
    uni = np.logical_or(Sa, Sb).sum()
    print("his  H %d  top %d  bot %d   ours H %d  top %d  bot %d" % (ba - ta, ta, ba, bb - tb, tb, bb))
    print("outline gap  %.2f px mean (both ways)   IoU %.3f" % (gap, inter / uni))
    for nm, a0, b0 in [("head", 0.0, 0.16), ("torso+arm", 0.16, 0.50), ("legs", 0.50, 0.92), ("feet", 0.92, 1.0)]:
        lg, rg = [], []
        for y in range(ta + int(a0 * (ba - ta)), ta + int(b0 * (ba - ta)) + 1):
            ia, ib = np.nonzero(Sa[y])[0], np.nonzero(Sb[y])[0]
            if not len(ia) or not len(ib):
                continue
            lg.append(abs(ia.min() - ib.min()))
            rg.append(abs(ia.max() - ib.max()))
        if lg:
            print("  %-9s left %4.1f / %4.1f   right %4.1f / %4.1f" % (nm, np.mean(lg), np.max(lg), np.mean(rg), np.max(rg)))


def main(argv):
    if "--geom" in argv or len(argv) < 2:
        print("figure height at scale 1: %.1f px   head r %.2f  (1/%.1f of height)" % (H0, HEAD_R, H0 / (2 * HEAD_R)))
        print("%-5s %8s %8s   %8s %8s   (fractions of body height, x from the hip, y up)" % ("", "x px", "y px", "x/H", "y/H"))
        for n in STANCE:
            x, y = STANCE[n]
            print("  %-5s %7.2f %8.2f   %8.4f %8.4f" % (n, x, y, x / H0, y / H0))
        print("bones (radius at each end, px at scale 1):")
        for a, b in BONES:
            print("  %-12s %5.2f %5.2f   %.4f %.4f of height" % (a + "-" + b, RAD[a + "-" + b][0],
                                                                 RAD[a + "-" + b][1],
                                                                 RAD[a + "-" + b][0] / H0, RAD[a + "-" + b][1] / H0))
        return

    if "--still" in argv:
        out = argv[argv.index("--still") + 1]
        w = int(argv[argv.index("--w") + 1]) if "--w" in argv else 720
        h = int(argv[argv.index("--h") + 1]) if "--h" in argv else 1280
        s = float(argv[argv.index("--scale") + 1]) if "--scale" in argv else 1.0
        bg = argv[argv.index("--bg") + 1] if "--bg" in argv else None
        hip = (HIP0[0] * (w / 720.0), HIP0[1] * (h / 1280.0))
        if bg:
            frame = np.asarray(Image.open(bg).convert("RGB").resize((w, h))).astype(np.float32) / 255.0
        else:
            frame = np.zeros((h, w, 3), np.float32)
            yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            frame += (0.075 - 0.055 * yy) * np.array([0.9, 0.92, 1.15], np.float32)[None, None, :]
        pts = stance((hip[0], hip[1]), s * (w / 720.0))
        figure(frame, pts, s * (w / 720.0))
        Image.fromarray((np.clip(frame, 0, 1) * 255).astype(np.uint8)).save(out)
        print("wrote %s  (%dx%d, scale %.2f)" % (out, w, h, s * (w / 720.0)))
        return

    if "--cmp" in argv:
        i = argv.index("--cmp")
        score(argv[i + 1], argv[i + 2])
        return


if __name__ == "__main__":
    main(sys.argv[1:])
