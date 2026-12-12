#!/usr/bin/env python3
"""WHO ESCAPES THE TEMPLE? - FEAR, DISCIPLINE, OBSESSION, MOTIVATION run from a rolling boulder through a torch-lit 3D
temple: 1/4 the crushers, 2/4 the gap, 3/4 the wall, 4/4 the closing gate.

OBSESSION blasts through everything: 1ST. MOTIVATION ("EASY!") sits down at the wall: GAVE UP. FEAR freezes at every
trap; DISCIPLINE waits, times the crushers ("NOW!"), jumps first ("JUMP!"), climbs first ("CLIMB!" / "DON'T LOOK
DOWN!"). At the gate FEAR -> COURAGE dives under: 2ND. DISCIPLINE dives last, just in time: 3RD +1 SAVED.
WHICH ONE ARE YOU?

Real capture: run 09_01, jump 16_05, ladder 14_33, scared 79_73, scared walk 91_32, sit + face in hands 22_03,
duck 77_09, point 18_11, joy 79_69, idle 79_73.

    python3 stick/temple.py --stills [t ...]   -> stick/temple/stills.png
    python3 stick/temple.py stick/temple.mp4 [--silent]
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perfect_wave as PW  # noqa
import hq  # noqa
import brand  # noqa
import track as T  # noqa
from compare import ell, line, poly, figure, K, W, H  # noqa
from perfect_wave import clamp, env, font, lerp, mix_in, noise, prog, smooth, tone, write_wav  # noqa
from money_chars import face, S  # noqa
from money import put, track, text  # noqa
from orbit3d import pose3, blend3, PCam  # noqa
from football import glow_at  # noqa
from obstacle_bg import cuboid, shade  # noqa

FPS, SR = 30, 44100
SPEED = 1.0
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "InterDisplay-Bold.otf"
SEMI = "Inter-SemiBold.otf"

RUN, JUMP, LADDER, SCARED, SWALK = T.RUN, "016/16_05", "014/14_33", "079/79_73", "091/91_32"
SIT, DUCK, POINT, JOY, IDLE = "022/22_03", "077/77_09", "018/18_11", "079/79_69", "079/79_73"
BOOST = 1.9

COL = {"FEAR": (70, 226, 120), "DIS": (70, 160, 255), "OBS": (255, 64, 64), "MOT": (255, 206, 50)}
COURAGE = (255, 146, 40)
GREY = (130, 132, 142)
NAME = {"FEAR": "FEAR", "DIS": "DISCIPLINE", "OBS": "OBSESSION", "MOT": "MOTIVATION"}
ZL = {"FEAR": -70.0, "DIS": -20.0, "OBS": 30.0, "MOT": 80.0}       # side view: nearly one line, FEAR in front
ZW = 330.0                   # corridor half width
BACKZ = 360.0                # the back wall

# ---------------------------------------------------------------- the course
CR = [800.0, 1010.0, 1220.0]                 # crushers (x centres), 120 wide
CR_UP = 380.0                                # their bottom when raised
SLAMS = [[1.55, 2.9, 4.25, 5.6, 7.6], [1.78, 3.25, 4.6, 6.0, 7.25], [2.0, 3.5, 4.9, 6.2, 7.7]]
GAP0, GAP1 = 1600.0, 1920.0               # a wide gap: the jump has to be hard
WALL_X, WALL_H = 2250.0, 330.0
# the climb: 14_33 is a leaning ladder - its hands and planted feet lie on a plane x = A_OFF + SLOPE * y (hip frame).
# So a real ladder leans on the wall at that slope, the hip slides along it, and contacts are pinned to its rungs.
L_A, L_B = 2.1, 5.2
SLOPE, A_OFF = 0.4735, 48.7
RUNG = 38.5
LAD_W = 21.0
LX0 = WALL_X - 8 - SLOPE * WALL_H            # the ladder plane: x = LX0 + SLOPE * y
RISE = 77.04                                 # hip rise per loop of the capture
CLIMB_RATE = 3.4                             # faster than life
CD = (WALL_H + 100 - 145) / RISE * (L_B - L_A) / CLIMB_RATE   # a climb's duration
BAL = "049/49_18"

GATE_X = 2900.0
EXIT_X = 3150.0
RB = 170.0                                   # the boulder
BZ = 40.0                                    # its lane (behind them)
SMASH = 7.6                                  # crusher 1 comes down on it

# ---------------------------------------------------------------- the story (story seconds)
PRE = 0.0                                    # (no extra opening: it starts on the run, like the reference)
NOW = 6.25
F_EDGE, NO, JUMPS, D_JUMP, F_JUMP = 7.95, 8.0, 8.9, 9.1, 10.0
D_CLIMB0 = 10.9
D_CLIMB1 = D_CLIMB0 + CD
F_CLIMB0 = 13.4
F_CLIMB1 = F_CLIMB0 + CD
FIRST0, FIRST1 = 11.8, 12.8                  # cut away: OBSESSION is already out
GIVE_UP = 14.0
GATE0, GATE_MID, GATE1 = 17.9, 21.2, 21.8    # the gate comes down: 300 -> 140, then slams
COURAGE_T = 19.8
F_DIVE0, F_DIVE1 = 20.1, 20.7
D_DIVE0, D_DIVE1 = 20.85, 21.45
END_CARD = 23.6
S_END = END_CARD + 2.6


def jump_x(ct):
    return (T.clip(JUMP).pts(ct, x0=0, floor=0, scale=1)["hip"][0] + 1) * S * BOOST


def boulder(s):
    """centre (x, y), roll angle, and whether it is still whole"""
    x = -900.0 + 193.4 * min(s, SMASH)          # jams against crusher 1 just as it comes down
    return np.array([x, RB]), -x / RB, s < SMASH


def crusher_y(i, s):
    """bottom of crusher i"""
    y = CR_UP
    for ts in SLAMS[i]:
        if ts - 0.18 <= s < ts:
            y = min(y, CR_UP * (1 - ((s - (ts - 0.18)) / 0.18) ** 2))
        elif ts <= s < ts + 0.25:
            y = 0.0
        elif ts + 0.25 <= s < ts + 0.95:
            y = min(y, CR_UP * smooth((s - ts - 0.25) / 0.7))
    if i == 0 and SMASH - 0.18 <= s < SMASH + 0.2:
        y = max(min(y, CR_UP), 0.0)
    return y


def gate_gap(s):
    if s < GATE0:
        return 340.0
    if s < GATE_MID:
        return lerp(300.0, 140.0, (s - GATE0) / (GATE_MID - GATE0)) if s > GATE0 + 0.01 else 300.0
    if s < GATE1:
        return lerp(140.0, 0.0, ((s - GATE_MID) / (GATE1 - GATE_MID)) ** 2)
    return 0.0


def floor_y(x):
    return WALL_H if x >= WALL_X - 5 else 0.0


# ---------------------------------------------------------------- moves
def shift(p, dx=0.0, dy=0.0, dz=0.0):
    return {j: v + np.array([dx, dy, dz]) for j, v in p.items()}


def grounded(p, y):
    low = min(v[1] for v in p.values())
    return shift(p, dy=y + 2 - low)


def loop(name, a, L, u, pos, heading, xf=0.12, sc=S):
    ph = u % L
    p = pose3(name, a + ph, pos, heading, sc)
    if ph > L - xf:
        p = blend3(p, pose3(name, a + ph - L, pos, heading, sc), smooth((ph - (L - xf)) / xf))
    return p


def move(kind, u, dur, a, z):
    """one move of a plan at time u into it"""
    k = clamp(u / dur) if dur > 0 else 1.0
    if kind == "run":                 # a = (x0, x1, y)
        x = lerp(a[0], a[1], k)
        p = loop(RUN, T.RUN_A, T.RUN_P, (x - a[0]) / T.STRIDE * T.RUN_P + 0.13, (x, z), 0.0, 0.08)
        return grounded(p, a[2])
    if kind == "stand":               # a = (x, y, clip, heading)
        nm = a[2] if len(a) > 2 else IDLE
        h = a[3] if len(a) > 3 else 0.0
        if nm == SCARED:
            p = pose3(SCARED, 1.0 + (u * 0.9) % 2.5, (a[0], z), h, S)
            p = shift(p, dx=4 * math.sin(u * 40))                       # trembling
        elif nm == POINT:
            p = pose3(POINT, 2.5 + 0.06 * math.sin(u * 2), (a[0], z), h, S)
        elif nm == JOY:
            p = pose3(JOY, 0.9 + u % 1.6, (a[0], z), h, S)
        else:
            p = pose3(nm, 0.6 + (u * 0.5) % 2.0, (a[0], z), h, S)
        return grounded(p, a[1])
    if kind == "swalk":               # a = (x0, x1, y)
        x = lerp(a[0], a[1], k)
        return grounded(loop(SWALK, 2.0, 2.4, u * 1.2, (x, z), 0.0), a[2])
    if kind == "jump":                # a = (x0, x1, y, h): crouch, a long high leap (the capture's air phase stretched), land
        low = min(v[1] for v in pose3(JUMP, 0.95, (0, 0), 0.0, S).values())
        TCR, TAIR = 0.2, dur - 0.45
        if u < TCR:                                       # crouch and push off
            ct, x, air = lerp(0.95, 1.12, u / TCR), a[0], 0.0
        elif u < TCR + TAIR:                              # in the air
            air = (u - TCR) / TAIR
            ct, x = lerp(1.12, 1.62, air), lerp(a[0], a[1], air)
        else:                                             # land
            ct, x, air = lerp(1.62, 1.85, clamp((u - TCR - TAIR) / 0.25)), a[1], 1.0
        p = pose3(JUMP, ct, (x, z), 0.0, S)
        return shift(p, dy=a[2] - low + a[3] * math.sin(math.pi * air))
    if kind == "climb":               # a = (): up the leaning ladder, hands and feet on its rungs
        return climb_pose(u, z)
    if kind == "over":                # a = (): from the top of the ladder onto the ledge
        top = climb_pose(CD, z)
        st = grounded(pose3(IDLE, 0.6, (WALL_X + 40, z), 0.0, S), WALL_H)
        p = blend3(top, st, smooth(k))
        return shift(p, dy=18 * math.sin(math.pi * k))
    if kind == "wobble":              # a = (x, y): barely made it - arms windmilling at the edge
        p = pose3(BAL, 0.4 + (u * 2.2) % 2.0, (a[0], z), 0.0, S)
        return shift(grounded(p, a[1]), dx=-14 * math.sin(u * 9) * (1 - k))
    if kind == "sit":                 # a = (x, y): face in his hands
        p = pose3(SIT, 1.4 + (u * 0.4) % 3.5, (a[0], z), math.pi, S)      # side on: you see him sitting
        return grounded(p, a[1])
    if kind == "duck":                # a = (x0, x1, y): a low dive under the gate
        x = lerp(a[0], a[1], k)
        ct = lerp(5.45, 6.25, k)
        return grounded(pose3(DUCK, ct, (x, z), 0.0, S), a[2])
    raise ValueError(kind)


def _raw_climb(tt, z):
    L = L_B - L_A
    n, tau = int(tt // L), tt % L
    p = pose3(LADDER, L_A + tau, (0.0, 0.0), 0.0, S)
    if tau < 0.2 and n > 0:
        q = shift(pose3(LADDER, L_B - 0.2 + tau, (0.0, 0.0), 0.0, S), dy=-RISE)
        p = blend3(q, p, smooth(tau / 0.2))
    p = shift(p, dy=n * RISE)
    hx = LX0 - A_OFF + SLOPE * p["hip"][1]
    return shift(p, dx=hx, dz=z)


def ik2(root, mid, end, target):
    l1, l2 = np.linalg.norm(mid - root), np.linalg.norm(end - mid)
    v = target - root
    dd = float(np.clip(np.linalg.norm(v), abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3))
    dr = v / (np.linalg.norm(v) + 1e-9)
    pole = (mid - root) - dr * float(np.dot(mid - root, dr))
    pole = pole / (np.linalg.norm(pole) + 1e-9)
    a = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    return root + dr * a + pole * h, root + dr * dd


def climb_pose(u, z):
    """the real ladder capture: planted hands / feet pinned to the rungs with a small two-bone IK"""
    tt = u * CLIMB_RATE
    p = _raw_climb(tt, z)
    q = dict(p)
    dt = 0.03
    pa, pb = _raw_climb(max(0.0, tt - dt * CLIMB_RATE), z), _raw_climb(tt + dt * CLIMB_RATE, z)
    for end, mid, root, off in (("fl", "kl", "hip", 8.0), ("fr", "kr", "hip", 8.0), ("hl", "el", "neck", 0.0), ("hr", "er", "neck", 0.0)):
        vel = np.linalg.norm(pb[end] - pa[end]) / (2 * dt)
        w = smooth(clamp((60.0 - vel) / 30.0))
        y = p[end][1] - off
        ry = round(y / RUNG) * RUNG + off
        lz = float(np.clip(p[end][2], z - LAD_W + 6, z + LAD_W - 6))
        tgt = np.array([LX0 + SLOPE * (ry - off) - (6 if off else 4), ry, lz])
        tgt = p[end] + (tgt - p[end]) * w
        q[mid], q[end] = ik2(p[root], p[mid], p[end], tgt)
    return q


CLIMB_X = LX0 - A_OFF + SLOPE * 145        # where a climber's hip starts, at the ladder's foot


def S_(t0, t1, kind, *a):
    return (t0, t1, kind, a)


Y2 = WALL_H
G_TAKE, G_LAND = GAP0 - 30, GAP1 + 45
J_DUR = 1.1
OBS_C0 = 3.65
PLANS = {
    "OBS": [S_(0.0, 2.25, "run", 170, G_TAKE, 0), S_(2.25, 2.25 + J_DUR, "jump", G_TAKE, G_LAND, 0, 150),
            S_(2.25 + J_DUR, OBS_C0, "run", G_LAND, CLIMB_X, 0), S_(OBS_C0, OBS_C0 + CD, "climb"), S_(OBS_C0 + CD, OBS_C0 + CD + 0.3, "over"),
            S_(OBS_C0 + CD + 0.3, OBS_C0 + CD + 1.6, "run", WALL_X + 40, EXIT_X + 60, Y2),
            S_(OBS_C0 + CD + 1.6, FIRST1, "stand", EXIT_X + 60, Y2, JOY, -math.pi / 2), S_(FIRST1, 99, "run", EXIT_X + 60, EXIT_X + 6000, Y2)],
    "MOT": [S_(0.0, 2.46, "run", 95, G_TAKE, 0), S_(2.46, 2.46 + J_DUR, "jump", G_TAKE, G_LAND, 0, 150),
            S_(2.46 + J_DUR, 3.9, "run", G_LAND, 1975, 0), S_(3.9, 99, "sit", 1975, 0)],
    "DIS": [S_(0.0, 1.3, "run", 40, 720, 0), S_(1.3, NOW, "stand", 720, 0, IDLE, 0.0),
            S_(NOW, NOW + 0.28, "stand", 720, 0, POINT, 0.0),
            S_(NOW + 0.28, F_EDGE - 0.05, "run", 720, G_TAKE, 0), S_(F_EDGE - 0.05, D_JUMP, "stand", G_TAKE, 0, POINT, 0.0),
            S_(D_JUMP, D_JUMP + J_DUR, "jump", G_TAKE, G_LAND, 0, 150), S_(D_JUMP + J_DUR, 10.4, "stand", G_LAND, 0, IDLE, math.pi),
            S_(10.4, D_CLIMB0, "run", G_LAND, CLIMB_X, 0), S_(D_CLIMB0, D_CLIMB1, "climb"),
            S_(D_CLIMB1, D_CLIMB1 + 0.3, "over"), S_(D_CLIMB1 + 0.3, F_CLIMB1 + 0.4, "stand", WALL_X + 40, Y2, POINT, math.pi),
            S_(F_CLIMB1 + 0.4, 18.2, "run", WALL_X + 40, 2780, Y2), S_(18.2, D_DIVE0, "stand", 2780, Y2, POINT, 0.0),
            S_(D_DIVE0, D_DIVE1, "duck", 2780, 3020, Y2), S_(D_DIVE1, 99, "run", 3020, 3020 + 700 * 80, Y2)],
    "FEAR": [S_(0.0, 1.25, "run", 0, 640, 0), S_(1.25, NOW + 0.1, "stand", 640, 0, SCARED, 0.0),
             S_(NOW + 0.1, F_EDGE, "run", 640, G_TAKE - 20, 0), S_(F_EDGE, F_JUMP, "stand", G_TAKE - 20, 0, SCARED, 0.0),
             S_(F_JUMP, F_JUMP + J_DUR, "jump", G_TAKE - 20, GAP1 + 15, 0, 120), S_(F_JUMP + J_DUR, F_JUMP + J_DUR + 0.7, "wobble", GAP1 + 15, 0),
             S_(F_JUMP + J_DUR + 0.7, 12.3, "run", GAP1 + 15, CLIMB_X - 30, 0),
             S_(12.3, F_CLIMB0, "stand", CLIMB_X - 30, 0, SCARED, 0.0), S_(F_CLIMB0, F_CLIMB1, "climb"),
             S_(F_CLIMB1, F_CLIMB1 + 0.3, "over"), S_(F_CLIMB1 + 0.3, 18.2, "run", WALL_X + 40, 2760, Y2),
             S_(18.2, F_DIVE0, "stand", 2760, Y2, SCARED, 0.0), S_(F_DIVE0, F_DIVE1, "duck", 2760, 3000, Y2),
             S_(F_DIVE1, 99, "run", 3000, 3000 + 700 * 80, Y2)],
}


def pose_of(who, s):
    P = PLANS[who]
    i = 0
    while i < len(P) - 1 and s >= P[i][1]:
        i += 1
    t0, t1, kind, a = P[i]
    z = ZL[who]
    p = move(kind, s - t0, t1 - t0, a, z)
    if i > 0 and s - t0 < 0.14:            # crossfade from the end of the previous move
        q0, q1, qk, qa = P[i - 1]
        q = move(qk, q1 - q0, q1 - q0, qa, z)
        p = blend3(q, p, smooth((s - t0) / 0.14))
    return p, kind


# ---------------------------------------------------------------- cameras: smooth moves between planned shots
def focus(who, s, dx=80.0, dy=0.0):
    p, _ = pose_of(who, s)
    return np.array([p["hip"][0] + dx, p["hip"][1] + dy, p["hip"][2]])


SHOTS = [   # (from, target fn, zoom, cut?, yaw) - a side view that follows the action; turns 3/4 for the ladders
    (0.0, lambda s: (focus("DIS", s, 160) + focus("OBS", s, 160)) / 2 + np.array([0, 60, 0]), 1.2, False, 0.0),
    (1.0, lambda s: focus("OBS", s, 160, 60), 1.35, False, 0.0),
    (2.1, lambda s: np.array([420.0, 230.0, 0.0]), 0.95, False, 0.0),
    (4.1, lambda s: focus("FEAR", s, 60, 80), 1.7, False, 0.0),
    (5.3, lambda s: np.array([380.0, 230.0, 0.0]), 0.95, False, 0.0),
    (NOW - 0.1, lambda s: focus("FEAR", s, 170, 60), 1.3, False, 0.0),
    (SMASH - 0.3, lambda s: np.array([760.0, 260.0, 0.0]), 1.0, False, 0.0),
    (F_EDGE - 0.1, lambda s: np.array([(GAP0 + GAP1) / 2, 170.0, 0.0]), 0.95, False, 0.0),
    (F_JUMP + J_DUR + 0.9, lambda s: np.array([CLIMB_X + 40, 200.0, 0.0]), 1.0, False, 0.0),
    (D_CLIMB0 - 0.1, lambda s: focus("DIS", s, 60, 40), 1.25, False, 0.0),
    (FIRST0 + 0.3, lambda s: np.array([EXIT_X, Y2 + 190, 0.0]), 1.45, True, 0.0),
    (FIRST1, lambda s: focus("DIS", s, 60, 40), 1.25, True, 0.0),
    (D_CLIMB1 + 0.3, lambda s: np.array([CLIMB_X + 60, 250.0, 0.0]), 1.0, False, 0.0),
    (F_CLIMB0 - 0.1, lambda s: focus("FEAR", s, 60, 40), 1.25, False, 0.0),
    (F_CLIMB1 + 0.3, lambda s: np.array([2760.0, Y2 + 190, 0.0]), 1.1, False, 0.0),
    (18.6, lambda s: focus("FEAR", s, 40, 80), 1.6, False, 0.0),
    (F_DIVE0 - 0.05, lambda s: np.array([2900.0, Y2 + 170, 0.0]), 1.2, False, 0.0),
]
CAM_F = 4200.0


def shot_params(i, s):
    t0, fn, zoom, _, yaw = SHOTS[i]
    v = s - t0
    return np.asarray(fn(s), float), zoom * (1 + 0.025 * v), yaw


def camera(s):
    i = max(j for j in range(len(SHOTS)) if SHOTS[j][0] <= s)
    tgt, zoom, yaw = shot_params(i, s)
    if i > 0 and not SHOTS[i][3]:
        k = smooth(clamp((s - SHOTS[i][0]) / 0.5))
        if k < 1:
            t2, z2, y2 = shot_params(i - 1, s)
            tgt, zoom, yaw = t2 + (tgt - t2) * k, lerp(z2, zoom, k), lerp(y2, yaw, k)
    sh = shake(s)
    if sh > 0.3:
        rng = np.random.default_rng(int(s * 240))
        tgt = tgt + np.array([rng.uniform(-sh, sh), rng.uniform(-sh, sh), 0.0])
    tgt = np.array([tgt[0], tgt[1], tgt[2] if abs(yaw) > 0.01 else 0.0])
    dist = CAM_F / zoom if abs(yaw) < 0.01 else 1500.0 / zoom * 0.95
    f = CAM_F if abs(yaw) < 0.01 else 1500.0
    if 0.01 <= abs(yaw):                    # blend the lens too so the move stays smooth
        f = CAM_F
        dist = CAM_F / zoom
    return PCam(tuple(tgt), yaw, 0.03, dist, f, W, H, 0.58)


def shake(s):
    a = 0.0
    for t0, amp in [(ts, 5.0) for sl in SLAMS for ts in sl] + [(SMASH, 22.0), (GATE1, 16.0)]:
        if s >= t0:
            a += amp * math.exp(-(s - t0) * 8.0)
    return a


# ---------------------------------------------------------------- the temple
PALETTES = {      # the temple's look; the characters keep their own colours
    "brown": dict(stone=(92, 74, 56), stone_d=(60, 48, 38), floor=(66, 54, 42), mortar=(40, 30, 24), tile=(58, 46, 36), hold=(28, 20, 16),
                  pit0=(30, 22, 18), pit1=(46, 36, 28), bg=(8, 6, 6), glow=(255, 150, 60), flame=(255, 190, 80), core=(255, 244, 200),
                  dust=(255, 210, 150), crush=(100, 84, 64), crush_e=(150, 128, 96), dark=(50, 42, 34)),
    "jade": dict(stone=(44, 86, 88), stone_d=(26, 56, 62), floor=(30, 62, 66), mortar=(14, 34, 38), tile=(20, 46, 50), hold=(8, 22, 26),
                 pit0=(12, 28, 30), pit1=(20, 42, 44), bg=(3, 8, 10), glow=(60, 230, 210), flame=(110, 255, 225), core=(225, 255, 250),
                 dust=(150, 255, 235), crush=(58, 100, 100), crush_e=(110, 170, 165), dark=(20, 40, 42)),
    "violet": dict(stone=(70, 54, 104), stone_d=(44, 34, 72), floor=(50, 40, 80), mortar=(28, 20, 46), tile=(36, 28, 60), hold=(18, 12, 30),
                   pit0=(20, 14, 32), pit1=(32, 24, 52), bg=(6, 4, 12), glow=(186, 110, 255), flame=(210, 150, 255), core=(250, 236, 255),
                   dust=(220, 180, 255), crush=(84, 66, 120), crush_e=(150, 120, 200), dark=(34, 26, 54)),
}
PAL = PALETTES[os.environ.get("TEMPLE_PAL", "jade")]
STONE = PAL["stone"]
STONE_D = PAL["stone_d"]
FLOOR = PAL["floor"]
TORCHES = [(x, 260.0 + (WALL_H if x > WALL_X else 0), BACKZ - 4) for x in np.arange(-900, 3500, 380)]


def P3_(cam, x, y, z):
    return cam.pt(np.array([x, y, z]))


def quad(d, cam, pts, col):
    if min(cam.depth(np.array(p)) for p in pts) < 20:
        return
    poly(d, [cam.pt(np.array(p)) for p in pts], col + (255,) if len(col) == 3 else col)


def draw_temple(st, cam, s):
    d = ImageDraw.Draw(st)
    d.rectangle((0, 0, W * K, H * K), fill=PAL["bg"] + (255,))
    # back wall with stone blocks
    for (x0, x1, y0) in ((-1600, WALL_X, 0.0), (WALL_X, 4200, 0.0)):
        quad(d, cam, [(x0, y0, BACKZ), (x1, y0, BACKZ), (x1, 1100, BACKZ), (x0, 1100, BACKZ)], STONE_D)
        for yy in np.arange(y0, 1100, 70):
            a, b = P3_(cam, x0, yy, BACKZ - 1), P3_(cam, x1, yy, BACKZ - 1)
            line(d, [a, b], PAL["mortar"] + (255,), 2)
            off = 70 if int(yy / 70) % 2 else 0
            for xx in np.arange(x0 + off, x1, 140):
                line(d, [P3_(cam, xx, yy, BACKZ - 1), P3_(cam, xx, yy + 70, BACKZ - 1)], PAL["mortar"] + (255,), 2)
    # floor (lower level) with the gap, the upper level after the wall
    for x0, x1 in ((-1600, GAP0), (GAP1, WALL_X)):
        quad(d, cam, [(x0, 0, -ZW - 300), (x1, 0, -ZW - 300), (x1, 0, BACKZ), (x0, 0, BACKZ)], FLOOR)
        for xx in np.arange(x0, x1, 120):
            line(d, [P3_(cam, xx, 0, -ZW - 300), P3_(cam, xx, 0, BACKZ)], PAL["tile"] + (255,), 2)
        for zz in np.arange(-ZW - 300, BACKZ, 110):
            line(d, [P3_(cam, x0, 0, zz), P3_(cam, x1, 0, zz)], PAL["tile"] + (255,), 2)
    # the floor's front face (a side view sees it), broken by the gap
    FZ = -ZW - 300
    for x0, x1, y in ((-1600, GAP0, 0.0), (GAP1, WALL_X, 0.0)):
        quad(d, cam, [(x0, y, FZ), (x1, y, FZ), (x1, -900, FZ), (x0, -900, FZ)], STONE_D)
        for yy in np.arange(y - 70, -900, -70):
            line(d, [P3_(cam, x0, yy, FZ - 1), P3_(cam, x1, yy, FZ - 1)], PAL["mortar"] + (255,), 2)
            off = 70 if int(-yy / 70) % 2 else 0
            for xx in np.arange(x0 + off, x1, 140):
                line(d, [P3_(cam, xx, yy, FZ - 1), P3_(cam, xx, yy + 70, FZ - 1)], PAL["mortar"] + (255,), 2)
        line(d, [P3_(cam, x0, y, FZ - 2), P3_(cam, x1, y, FZ - 2)], PAL["crush_e"] + (255,), 4)
    # the gap: a deep dark pit
    PD = -360.0
    quad(d, cam, [(GAP0, 0, BACKZ), (GAP1, 0, BACKZ), (GAP1, PD, BACKZ), (GAP0, PD, BACKZ)], PAL["pit0"])
    quad(d, cam, [(GAP0, 0, -ZW - 300), (GAP0, PD, -ZW - 300), (GAP0, PD, BACKZ), (GAP0, 0, BACKZ)], PAL["pit0"])
    quad(d, cam, [(GAP1, 0, -ZW - 300), (GAP1, PD, -ZW - 300), (GAP1, PD, BACKZ), (GAP1, 0, BACKZ)], PAL["pit1"])
    quad(d, cam, [(GAP0, PD, -ZW - 300), (GAP1, PD, -ZW - 300), (GAP1, PD, BACKZ), (GAP0, PD, BACKZ)], (255, 96, 24))
    for k in range(7):                                   # bubbling lava
        xx = GAP0 + 20 + k * 24
        hgt = 26 + 18 * math.sin(s * 3 + k * 1.7)
        quad(d, cam, [(xx - 14, PD, -ZW - 299), (xx + 14, PD, -ZW - 299), (xx, PD + hgt, -ZW - 299)], (255, 180, 60))
    c = np.array([(GAP0 + GAP1) / 2, PD + 40, -ZW - 300])
    glow_at(st, [cam.pt(c)], 260 * cam.scale_at(c), (255, 110, 30), 170, blur=1.0)
    # the wall and the upper floor
    cuboid(d, cam, WALL_X, 4200, -400, WALL_H, -ZW - 300, BACKZ, tuple(int(c * 1.18) for c in STONE))
    quad(d, cam, [(WALL_X, WALL_H, -ZW - 300), (4200, WALL_H, -ZW - 300), (4200, WALL_H, BACKZ), (WALL_X, WALL_H, BACKZ)], tuple(int(c * 1.35) for c in STONE))
    line(d, [P3_(cam, WALL_X, WALL_H, -ZW - 300), P3_(cam, WALL_X, WALL_H, BACKZ)], PAL["crush_e"] + (255,), 5)
    line(d, [P3_(cam, WALL_X, WALL_H, -ZW - 300), P3_(cam, 4200, WALL_H, -ZW - 300)], PAL["crush_e"] + (255,), 5)
    FZ = -ZW - 300
    for yy in np.arange(WALL_H - 60, 0, -60):                              # bricks on the block's face
        line(d, [P3_(cam, WALL_X, yy, FZ - 1), P3_(cam, 4200, yy, FZ - 1)], PAL["mortar"] + (255,), 3)
        off = 60 if int(yy / 60) % 2 else 0
        for xx in np.arange(WALL_X + off, 4200, 120):
            line(d, [P3_(cam, xx, yy, FZ - 1), P3_(cam, xx, yy + 60, FZ - 1)], PAL["mortar"] + (255,), 3)
    line(d, [P3_(cam, WALL_X, 0, FZ - 2), P3_(cam, WALL_X, WALL_H, FZ - 2)], PAL["hold"] + (255,), 8)     # its left edge
    line(d, [P3_(cam, WALL_X, WALL_H, FZ - 2), P3_(cam, 4200, WALL_H, FZ - 2)], tuple(min(255, int(c * 1.6)) for c in PAL["crush_e"]) + (255,), 6)
    sc_ = cam.scale_at(np.array([LX0, 150.0, 0.0]))
    top = WALL_H + 40
    v = np.array([SLOPE, 1.0]) / math.hypot(SLOPE, 1.0)                     # up the ladder
    nv = np.array([v[1], -v[0]])                                           # across it (in the picture plane)
    for who in ("FEAR", "DIS", "OBS"):                                     # wooden ladders leaning on the block's left edge
        z = ZL[who]
        foot, head = np.array([LX0, 0.0]), np.array([LX0 + SLOPE * top, top])
        for sgn in (-1, 1):
            a_ = P3_(cam, *(foot + nv * sgn * LAD_W), z)
            b_ = P3_(cam, *(head + nv * sgn * LAD_W), z)
            line(d, [a_, b_], (40, 26, 16, 255), max(3, 12 * sc_))
            line(d, [a_, b_], (160, 112, 64, 255), max(2, 8 * sc_))
        for yy in np.arange(RUNG, top, RUNG):
            c_ = np.array([LX0 + SLOPE * yy, yy])
            a_, b_ = P3_(cam, *(c_ - nv * LAD_W), z), P3_(cam, *(c_ + nv * LAD_W), z)
            line(d, [a_, b_], (40, 26, 16, 255), max(3, 9 * sc_))
            line(d, [a_, b_], (186, 134, 80, 255), max(2, 6 * sc_))
    for xx in np.arange(WALL_X, 4200, 120):
        line(d, [P3_(cam, xx, WALL_H, -ZW - 300), P3_(cam, xx, WALL_H, BACKZ)], PAL["tile"] + (255,), 2)
    # the exit: golden daylight beyond the gate
    quad(d, cam, [(GATE_X + 20, WALL_H, -ZW - 300), (4200, WALL_H, -ZW - 300), (4200, WALL_H, BACKZ), (GATE_X + 20, WALL_H, BACKZ)], (210, 168, 96))
    quad(d, cam, [(GATE_X + 20, WALL_H, BACKZ - 2), (4200, WALL_H, BACKZ - 2), (4200, 1400, BACKZ - 2), (GATE_X + 20, 1400, BACKZ - 2)], (236, 196, 120))
    ex = np.array([3300.0, WALL_H + 260, 100.0])
    if cam.depth(ex) > 40:
        x, y = cam.pt(ex)
        glow_at(st, [(x, y)], 700 * cam.scale_at(ex) + 60, (255, 210, 130), 150, blur=1.0)
    # torches
    for i, tp in enumerate(TORCHES):
        p = np.array(tp)
        if cam.depth(p) < 40:
            continue
        x, y = cam.pt(p)
        sc = cam.scale_at(p)
        fl = 1 + 0.15 * math.sin(s * 13 + i * 2.1) + 0.1 * math.sin(s * 7.3 + i)
        glow_at(st, [(x, y)], 240 * sc * fl, PAL["glow"], 120, blur=1.0)
        line(d, [(x, y + 8 * sc), (x, y + 50 * sc)], PAL["dark"] + (255,), max(2, 10 * sc))
        poly(d, [(x - 12 * sc, y + 6 * sc), (x, y - 34 * sc * fl), (x + 12 * sc, y + 6 * sc)], PAL["flame"] + (255,))
        poly(d, [(x - 6 * sc, y + 6 * sc), (x, y - 16 * sc * fl), (x + 6 * sc, y + 6 * sc)], PAL["core"] + (255,))


def draw_crusher(d, cam, i):
    def fn(st, s):
        dd = ImageDraw.Draw(st)
        x = CR[i]
        yb = crusher_y(i, s)
        for zc in (-ZW + 40, ZW - 40):        # pistons
            line(dd, [P3_(cam, x, yb + 160, zc), P3_(cam, x, 1100, zc)], PAL["dark"] + (255,), max(2, 16 * cam.scale_at(np.array([x, yb + 400, zc]))))
        cuboid(dd, cam, x - 60, x + 60, yb + 26, yb + 170, -ZW, ZW, PAL["crush"], PAL["crush_e"] + (255,))
        for zz in np.arange(-ZW + 15, ZW, 40):            # spikes under it
            for xo in (-40, 0, 40):
                a = P3_(cam, x + xo - 14, yb + 26, zz)
                b = P3_(cam, x + xo + 14, yb + 26, zz)
                c = P3_(cam, x + xo, yb, zz)
                poly(dd, [a, c, b], (180, 176, 168, 255))
    return fn


def draw_boulder(st, cam, s):
    c, ang, whole = boulder(s)
    d = ImageDraw.Draw(st)
    if whole:
        p = np.array([c[0], c[1], BZ])
        if cam.depth(p) < 40:
            return
        x, y = cam.pt(p)
        r = RB * cam.scale_at(p)
        ell(d, x, y, r + 3, r + 3, PAL["hold"] + (255,))
        for k in range(6):
            f = 1 - k / 7
            g = 70 + 14 * k
            ell(d, x - r * 0.15 * (k / 5), y - r * 0.2 * (k / 5), r * f, r * f, tuple(int(c * (0.55 + 0.09 * k)) for c in PAL["crush_e"]) + (255,))
        for k in range(6):                           # rolling grooves
            a = ang + k * 1.05
            pts = [(x + math.cos(a + t) * r * 0.85, y + math.sin(a + t) * r * 0.85) for t in np.linspace(-0.4, 0.4, 6)]
            line(d, pts, PAL["hold"] + (255,), max(2, 5 * r / 100))
        ell(d, x - r * 0.45, y - r * 0.45, r * 0.18, r * 0.12, (200, 180, 150, 120))
        # dust it drags behind
        for k in range(5):
            q = np.array([c[0] - 110 - 60 * k, 20 + 10 * k, BZ + (k - 2) * 70.0])
            if cam.depth(q) > 40:
                qx, qy = cam.pt(q)
                rr = (40 + 12 * k) * cam.scale_at(q)
                ell(d, qx, qy, rr, rr * 0.6, PAL["crush_e"] + (60,))
    else:                                            # burst into rubble under the crusher
        u = s - SMASH
        rng = np.random.default_rng(3)
        q0 = np.array([c[0], 120.0, BZ])
        if u < 0.2 and cam.depth(q0) > 40:
            qx, qy = cam.pt(q0)
            glow_at(st, [(qx, qy)], 400 * cam.scale_at(q0), (255, 230, 190), int(230 * (1 - u / 0.2)), blur=0.6)
        for k in range(40):
            v = np.array([rng.uniform(-520, 520), rng.uniform(200, 800), rng.uniform(-520, 520)])
            uu = min(u, 1.4)
            q = q0 + v * uu + np.array([0, -1100 * uu * uu, 0])
            q[1] = max(q[1], 14.0)
            if cam.depth(q) > 40:
                qx, qy = cam.pt(q)
                rr = rng.uniform(16, 46) * cam.scale_at(q)
                a0 = rng.uniform(0, 6.28) + u * rng.uniform(-6, 6)
                pts = [(qx + math.cos(a0 + t) * rr * rng.uniform(0.7, 1.1), qy + math.sin(a0 + t) * rr * 0.8) for t in np.linspace(0, 6.28, 7)[:-1]]
                poly(d, pts, PAL["crush"] + (255,), PAL["hold"] + (255,), 2)
        if u < 1.5:
            q = np.array([c[0], 120.0, BZ])
            if cam.depth(q) > 40:
                qx, qy = cam.pt(q)
                ell(d, qx, qy, (200 + 500 * u) * cam.scale_at(q), (120 + 260 * u) * cam.scale_at(q), PAL["crush_e"] + (int(170 * (1 - u / 1.5)),))


def draw_gate(st, cam, s):
    """a heavy stone door with spikes along its bottom edge, coming down"""
    d = ImageDraw.Draw(st)
    gy = WALL_H + gate_gap(s)
    top = WALL_H + 1100
    cuboid(d, cam, GATE_X - 36, GATE_X + 36, gy + 24, top, -ZW - 300, BACKZ, PAL["crush"], PAL["crush_e"] + (255,))
    for yy in np.arange(gy + 90, top, 90):
        line(d, [P3_(cam, GATE_X - 36, yy, -ZW - 301), P3_(cam, GATE_X + 36, yy, -ZW - 301)], PAL["mortar"] + (255,), 3)
    for xo in (-24, 0, 24):
        a_, b_ = P3_(cam, GATE_X + xo - 10, gy + 24, -ZW - 301), P3_(cam, GATE_X + xo + 10, gy + 24, -ZW - 301)
        c_ = P3_(cam, GATE_X + xo, gy, -ZW - 301)
        poly(d, [a_, c_, b_], (210, 214, 220, 255))
    for zc in (-ZW + 40, ZW - 40):     # chains
        line(d, [P3_(cam, GATE_X, top, zc), P3_(cam, GATE_X, top + 600, zc)], PAL["dark"] + (255,), 6)


# ---------------------------------------------------------------- people
def colour_of(who, s):
    if who == "MOT" and s >= GIVE_UP:
        k = smooth(prog(s, GIVE_UP, GIVE_UP + 0.6))
        return tuple(int(lerp(a, b, k)) for a, b in zip(COL["MOT"], GREY))
    if who == "FEAR" and s >= COURAGE_T:
        k = smooth(prog(s, COURAGE_T, COURAGE_T + 0.4))
        return tuple(int(lerp(a, b, k)) for a, b in zip(COL["FEAR"], COURAGE))
    return COL[who]


def name_of(who, s):
    if who == "FEAR" and s >= COURAGE_T + 0.2:
        return "COURAGE"
    return NAME[who]


def big_face(st, sp, expr, f, s, g):
    if g < 1.15:
        face(ImageDraw.Draw(st), sp, expr, f, s)
        return
    Rr = 80
    pat = Image.new("RGBA", (2 * Rr * K, 2 * Rr * K), (0, 0, 0, 0))
    hx, hy = sp["head"]
    nx, ny = sp["neck"]
    face(ImageDraw.Draw(pat), {"head": (Rr, Rr), "neck": (Rr + (nx - hx) / g, Rr + (ny - hy) / g)}, expr, f, s)
    n = int(2 * Rr * K * g)
    pat = pat.resize((n, n), Image.LANCZOS)
    st.alpha_composite(pat, (int(hx * K - n / 2), int(hy * K - n / 2)))


def expr_of(who, kind, s):
    if who == "FEAR":
        if s >= COURAGE_T:
            return "determined"
        return "shocked" if kind in ("stand", "jump") else "nervous"
    if who == "MOT":
        return "cry" if kind == "sit" else "happy"
    if who == "OBS":
        return "smug" if kind == "stand" else "determined"
    return "determined"


BONES = [("neck", "hip"), ("hip", "kl"), ("kl", "fl"), ("hip", "kr"), ("kr", "fr"), ("neck", "el"), ("el", "hl"), ("neck", "er"), ("er", "hr")]


def neon(st, sp, sc, col):
    """a bright outline in the character's colour, just outside the body - the neon look"""
    d = ImageDraw.Draw(st)
    bright = tuple(min(255, int(c * 1.15 + 40)) for c in col)
    w = 21 * sc + 9 * sc
    for a, b in BONES:
        line(d, [sp[a], sp[b]], bright + (255,), w)
    hx, hy = sp["head"]
    ell(d, hx, hy, 31 * sc + 4.5 * sc, 31 * sc + 4.5 * sc, bright + (255,))


def draw_person(st, cam, who, p, kind, s):
    sp = cam.pose(p)
    sc = S * cam.scale_at(p["hip"])
    g = sc / S
    col = colour_of(who, s)
    hot = 1.0 + (1.2 * max(0.0, 1 - abs(s - COURAGE_T - 0.2) / 0.6) if who == "FEAR" else 0.0)
    glow_at(st, [sp[j] for j in ("head", "neck", "hip", "hl", "hr", "fl", "fr", "kl", "kr")], 20 * sc, col, int(min(255, 150 * hot)), blur=0.6)
    if who == "OBS" and kind == "run":                 # a red streak behind him
        a0 = np.array(cam.pt(p["hip"]))
        a1 = np.array(cam.pt(p["hip"] + np.array([100.0, 0.0, 0.0])))
        v = a1 - a0
        v = v / max(1e-3, np.linalg.norm(v))
        nv = np.array([-v[1], v[0]])
        for k in range(5):
            o = a0 + nv * (k - 2) * 14 * g - v * 30 * g
            line(ImageDraw.Draw(st), [tuple(o), tuple(o - v * (90 + 30 * k) * g)], (255, 80, 60, int(150 - 20 * k)), max(2, 5 * g))
    neon(st, sp, sc * 1.1, col)
    figure(st, sp, sc * 1.1, light=(0.4, -0.9), body=col)
    f = 1 if sp["head"][0] >= sp["neck"][0] - 2 else -1
    big_face(st, sp, expr_of(who, kind, s), f, s, g)
    return sp, g


# ---------------------------------------------------------------- time
def rate(s):
    r = 1.0
    if SMASH - 0.15 <= s < SMASH + 0.4 or 1.65 <= s < 1.95:
        r = 0.45
    if D_DIVE0 + 0.1 <= s < GATE1 + 0.2:
        r = 0.5
    if COURAGE_T - 0.05 <= s < COURAGE_T + 0.35:
        r = 0.55
    return r * SPEED


_V, _S = [0.0], [-PRE]
while _S[-1] < S_END:
    _S.append(_S[-1] + rate(_S[-1]) / 240)
    _V.append(_V[-1] + 1 / 240)
DUR = _V[-1]
NF = int(round(DUR * FPS))


def story(t):
    return float(np.interp(t, _V, _S))


def video_of(s):
    return float(np.interp(s, _S, _V))


# ---------------------------------------------------------------- HUD
def stage_of(s):
    if s < F_EDGE - 0.1:
        return 1, "THE CRUSHERS"
    if s < F_JUMP + J_DUR + 0.9:
        return 2, "THE GAP"
    if s < F_CLIMB1 + 0.3:
        return 3, "THE WALL"
    return 4, "THE GATE"


STAGE_T = [0.0, F_EDGE - 0.1, F_JUMP + J_DUR + 0.9, F_CLIMB1 + 0.3]


def bubble(dd, x, y, txt, col, size=42, pop=1.0):
    size = int(size * pop)
    f = font(BOLD, size)
    w = sum(f.getlength(c) for c in txt) + 3 * len(txt) + 40
    x = clamp(x, w / 2 + 24, W - w / 2 - 24)
    y = clamp(y, 400, H - 220)
    dd.polygon([(x - 12, y + size * 0.85 - 2), (x + 12, y + size * 0.85 - 2), (x, y + size * 0.85 + 16)], fill=col + (255,))
    dd.rounded_rectangle((x - w / 2, y - size * 0.78, x + w / 2, y + size * 0.88), 20, fill=(14, 12, 12, 235), outline=col + (255,), width=4)
    PW.spaced(dd, x, y - size * 0.56, txt, f, (250, 250, 252, 255), 3)


SAYS = [("MOT", 1.9, 2.7, "EASY!"), ("FEAR", 1.6, 2.6, "WAIT..."), ("FEAR", 4.3, 5.2, "I CAN'T!"), ("FEAR", 5.75, 6.25, "AAAH!"),
        ("DIS", NOW, NOW + 0.7, "NOW!"), ("FEAR", NO, NO + 0.9, "NO NO NO!"), ("DIS", JUMPS, JUMPS + 1.0, "JUMP!"),
        ("MOT", FIRST1 + 0.1, GIVE_UP - 0.1, "I CAN'T."), ("DIS", D_CLIMB1 + 0.4, D_CLIMB1 + 1.4, "CLIMB!"),
        ("DIS", F_CLIMB0 + 1.0, F_CLIMB0 + 2.1, "DON'T LOOK DOWN!"), ("DIS", 19.0, 19.8, "GO!")]


def hud(im, s, heads):
    dd = ImageDraw.Draw(im)
    if s < END_CARD:
        PW.spaced(dd, W / 2, 62, "WHO ESCAPES", font(BOLD, 64), (246, 246, 250, 255), 4)
        PW.spaced(dd, W / 2, 134, "THE TEMPLE?", font(BOLD, 64), (255, 186, 60, 255), 4)
        n, nm = stage_of(s)
        txt = f"STAGE {n}/4  ·  {nm}"
        f = font(BOLD, 32)
        w = sum(f.getlength(c) for c in txt) + 4 * len(txt) + 50
        dd.rounded_rectangle((W / 2 - w / 2, 214, W / 2 + w / 2, 266), 26, fill=(20, 14, 10, 220), outline=(255, 186, 60, 255), width=3)
        PW.spaced(dd, W / 2, 221, txt, f, (255, 230, 180, 255), 4)
        t0 = STAGE_T[n - 1]
        if n > 1 and t0 <= s < t0 + 1.2 and not (FIRST0 <= s < FIRST1 + 0.2):   # the stage name, big
            a = smooth(prog(s, t0, t0 + 0.2)) * (1 - smooth(prog(s, t0 + 0.9, t0 + 1.2)))
            PW.spaced(dd, W / 2, 330, nm, font(BOLD, 84), (255, 255, 255, int(255 * a)), 6)
    for who, t0, t1, txt in SAYS:
        if t0 <= s < t1 and who in heads:
            x, y, g = heads[who]
            if 0 <= x <= W and 0 <= y <= H:
                pop = 1 + 0.3 * max(0.0, 1 - (s - t0) / 0.12)
                bubble(dd, x, y - 60 - 70 * g, txt, colour_of(who, s), pop=pop)
    for t0, big, small, col in ((FIRST0 + 0.2, "1ST", "", COL["OBS"]), (F_DIVE1 + 0.05, "2ND", "", COURAGE), (D_DIVE1 + 0.3, "3RD", "+1 SAVED", COL["DIS"])):
        t1 = FIRST1 if big == "1ST" else (D_DIVE1 + 0.3 if big == "2ND" else t0 + 1.4)
        if t0 <= s < t1:
            a = smooth(prog(s, t0, t0 + 0.12)) * (1 - smooth(prog(s, t1 - 0.3, t1)))
            sz = int(170 * (1 + 0.25 * max(0.0, 1 - (s - t0) / 0.15)))
            PW.spaced(dd, W / 2, 430, big, font(BOLD, sz), (255, 255, 255, int(255 * a)), 6)
            if small:
                PW.spaced(dd, W / 2, 430 + sz * 1.05, small, font(BOLD, 56), col + (int(255 * a),), 4)
    if COURAGE_T <= s < F_DIVE1:                                 # FEAR -> COURAGE
        a = smooth(prog(s, COURAGE_T, COURAGE_T + 0.15))
        f = font(BOLD, 64)
        PW.spaced(dd, W / 2 - 170, 360, "FEAR", f, COL["FEAR"] + (int(255 * a),), 4)
        PW.spaced(dd, W / 2, 360, "→", f, (255, 255, 255, int(255 * a)), 4)
        PW.spaced(dd, W / 2 + 210, 360, "COURAGE", f, COURAGE + (int(255 * a),), 4)
    if GIVE_UP <= s < GIVE_UP + 1.6 and "MOT" in heads:            # GAVE UP, stamped
        x, y, g = heads["MOT"]
        a = smooth(prog(s, GIVE_UP, GIVE_UP + 0.15)) * (1 - smooth(prog(s, GIVE_UP + 1.3, GIVE_UP + 1.6)))
        PW.spaced(dd, clamp(x, 200, W - 200), clamp(y - 60 - 70 * g, 420, H - 200), "GAVE UP", font(BOLD, 60), (210, 210, 220, int(255 * a)), 6)
    if s >= END_CARD:                                            # the end card
        a = smooth(prog(s, END_CARD, END_CARD + 0.4))
        dd.rectangle((0, 0, W, H), fill=(6, 4, 4, int(190 * a)))
        PW.spaced(dd, W / 2, 520, "WHICH ONE", font(BOLD, 100), (250, 250, 252, int(255 * a)), 5)
        PW.spaced(dd, W / 2, 640, "ARE YOU?", font(BOLD, 100), (255, 186, 60, int(255 * a)), 5)
        rows = [("OBSESSION", COL["OBS"], "1ST"), ("COURAGE", COURAGE, "2ND"), ("DISCIPLINE", COL["DIS"], "3RD  +1 SAVED"), ("MOTIVATION", GREY, "GAVE UP")]
        for j, (nm, col, res) in enumerate(rows):
            b = a * smooth(prog(s, END_CARD + 0.3 + 0.25 * j, END_CARD + 0.5 + 0.25 * j))
            y = 860 + j * 100
            dd.rounded_rectangle((150, y - 10, W - 150, y + 70), 18, fill=(18, 14, 12, int(220 * b)), outline=col + (int(255 * b),), width=3)
            PW.spaced(dd, 380, y + 6, nm, font(BOLD, 44), col + (int(255 * b),), 4)
            PW.spaced(dd, 760, y + 6, res, font(BOLD, 44), (250, 250, 252, int(255 * b)), 3)


# ---------------------------------------------------------------- frame
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (0.38 + 0.72 * np.exp(-(((_xx - W / 2) / (W * 0.7)) ** 2 + ((_yy - H * 0.58) / (H * 0.55)) ** 2)))[..., None]
DUST = [(np.random.default_rng(9).uniform(-900, 3600), np.random.default_rng(10 + k).uniform(0, 700), np.random.default_rng(30 + k).uniform(-300, 340))
        for k in range(1)]
_R = np.random.default_rng(9)
MOTES = [(_R.uniform(-900, 3600), _R.uniform(0, 800), _R.uniform(-300, 340), _R.uniform(0, 6.28)) for _ in range(260)]


def frame_story(t):
    s = story(t)
    cam = camera(s)
    st = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255))
    draw_temple(st, cam, s)
    items = []
    for i in range(3):
        items.append((cam.depth(np.array([CR[i], 300.0, 0.0])), draw_crusher(None, cam, i)))
    c, _, _ = boulder(s)
    items.append((cam.depth(np.array([c[0], c[1], BZ])), lambda st_, s_: draw_boulder(st_, cam, s_)))
    items.append((cam.depth(np.array([GATE_X, WALL_H + 200, 0.0])), lambda st_, s_: draw_gate(st_, cam, s_)))
    people = {}
    for who in ("MOT", "OBS", "DIS", "FEAR"):
        p, kind = pose_of(who, s)
        if min(cam.depth(v) for v in p.values()) < 150:
            continue
        people[who] = (p, kind)
        dep = cam.depth(p["hip"])
        if p["hip"][0] > GATE_X and cam.C[0] < GATE_X:           # beyond the gate: behind its bars
            dep = max(dep, cam.depth(np.array([GATE_X, WALL_H + 200, 0.0])) + 1)
        items.append((dep, ("P", who)))
    if "MOT" in people and people["MOT"][1] == "sit":           # the block he sits on
        x = people["MOT"][0]["hip"][0]
        items.append((cam.depth(np.array([x, 30, ZL["MOT"]])) + 30, lambda st_, s_, x=x: cuboid(ImageDraw.Draw(st_), cam, x - 50, x + 40, 0, 62, ZL["MOT"] - 45, ZL["MOT"] + 45, STONE)))
    items.sort(key=lambda q: -q[0])
    heads = {}
    for dep, it in items:
        if isinstance(it, tuple):
            who = it[1]
            p, kind = people[who]
            sp, g = draw_person(st, cam, who, p, kind, s)
            heads[who] = (sp["head"][0], sp["head"][1], g)
        else:
            it(st, s)
    d = ImageDraw.Draw(st)
    for x, y, z, ph in MOTES:                                    # dust in the torch light
        q = np.array([x + 20 * math.sin(s * 0.5 + ph), y + 30 * math.sin(s * 0.3 + ph), z])
        if cam.depth(q) > 60:
            px, py = cam.pt(q)
            if 0 <= px < W and 0 <= py < H:
                r = 2.2 * cam.scale_at(q)
                ell(d, px, py, r, r, PAL["dust"] + (90,))
    for i in range(3):                                           # slam dust
        for ts in SLAMS[i]:
            u = s - ts
            if 0 <= u < 0.6:
                q = np.array([CR[i], 20.0, -ZW + 30])
                if cam.depth(q) > 40:
                    px, py = cam.pt(q)
                    ell(d, px, py, (90 + 300 * u) * cam.scale_at(q), (24 + 60 * u) * cam.scale_at(q), PAL["crush_e"] + (int(150 * (1 - u / 0.6)),))
    im = st.resize((W, H), Image.LANCZOS)
    a = np.asarray(im.convert("RGB"), np.float32) * VIG
    a = hq.bloom(np.clip(a, 0, 255).astype(np.uint8), 0.45, thr=175)
    im = Image.fromarray(a).convert("RGBA")
    dd = ImageDraw.Draw(im)
    if s < END_CARD:
        placed = []
        for who, (hx, hy, g) in sorted(heads.items(), key=lambda q: q[1][1]):
            if 0 < hx < W and 300 < hy < H:
                ty = hy - 36 - 40 * g
                for px_, py_ in placed:
                    if abs(px_ - hx) < 190 and abs(py_ - ty) < 40:
                        ty = py_ - 40
                placed.append((hx, ty))
                PW.spaced(dd, hx, ty, name_of(who, s), font(BOLD, 30), colour_of(who, s) + (245,), 3)
    hud(im, s, heads)
    return im


def frame(t):
    return np.asarray(brand.tag(frame_story(t)).convert("RGB"))


def render(i):
    return frame(i / FPS).tobytes()


# ---------------------------------------------------------------- sound
MUSIC = "Crossing the Chasm.mp3"


def audio():
    n = int(DUR * SR)
    out = np.zeros((n, 2))
    put(out, track(MUSIC, 0.0, DUR), 0.0, 0.75, fin=0.05, fout=1.2)
    tt = np.arange(n) / SR
    rum = noise(DUR, 4, lo=25, hi=160)[:n]
    rum = np.pad(rum, (0, n - len(rum))) * np.clip(1 - np.maximum(0, tt - video_of(SMASH)) * 3, 0, 1) * 0.35
    out += rum[:, None]

    def burst(at, dur, lo, hi, g, seed):
        mix_in(out, noise(dur, seed, lo=lo, hi=hi)[:int(dur * SR)] * env(int(dur * SR), 0.002, dur * 0.8), at, g, 0.0)
    for i, sl in enumerate(SLAMS):
        for ts in sl:
            burst(video_of(ts), 0.35, 40, 1800, 0.6, 10 + i * 5 + int(ts))
            mix_in(out, tone(60, 0.4, (1, 2), a=0.002, d=0.35), video_of(ts), 0.4, 0.0)
    burst(video_of(SMASH), 1.0, 30, 3000, 1.0, 40)
    mix_in(out, tone(40, 1.2, (1, 2), a=0.002, d=1.1), video_of(SMASH), 0.8, 0.0)
    for tj in (2.25, 2.46, D_JUMP, F_JUMP):
        burst(video_of(tj), 0.3, 400, 4000, 0.25, int(tj * 10))
    mix_in(out, tone(880, 0.6, (1, 1.5, 2), a=0.01, d=0.5), video_of(FIRST0 + 0.2), 0.3, 0.0)
    mix_in(out, tone(660, 0.9, (1, 1.5, 2), a=0.02, d=0.8), video_of(COURAGE_T), 0.35, 0.0)
    for t0 in (F_DIVE1 + 0.05, D_DIVE1 + 0.3):
        mix_in(out, tone(880, 0.6, (1, 1.5, 2), a=0.01, d=0.5), video_of(t0), 0.3, 0.0)
    burst(video_of(GATE0), GATE1 - GATE0, 200, 1200, 0.2, 50)                 # the gate's chains
    burst(video_of(GATE1), 0.8, 40, 2500, 1.0, 51)
    mix_in(out, tone(45, 0.9, (1, 2), a=0.002, d=0.8), video_of(GATE1), 0.7, 0.0)
    out *= np.clip((DUR - tt) / 1.0, 0.0, 1)[:, None]
    out /= max(1.0, np.abs(out).max() / 0.9)
    return out


def main():
    os.makedirs(os.path.join(HERE, "temple"), exist_ok=True)
    if "--stills" in sys.argv:
        ss = [0.3, 0.9, 1.3, 1.8, 3.4, 4.6, 5.9, NOW + 0.3, SMASH + 0.1, NO + 0.3, JUMPS + 0.5, F_JUMP + 0.4, 11.2, FIRST0 + 0.4,
              GIVE_UP + 0.3, 15.2, 16.3, 18.6, COURAGE_T + 0.2, F_DIVE0 + 0.3, D_DIVE0 + 0.35, END_CARD + 2.0]
        ts = [float(a) for a in sys.argv[2:]] or [video_of(x) for x in ss]
        cols = 6
        rows = math.ceil(len(ts) / cols)
        tw, th = W // 4, H // 4
        sheet = Image.new("RGB", (tw * cols, th * rows))
        for j, t in enumerate(ts):
            sheet.paste(Image.fromarray(frame(t)).resize((tw, th), Image.LANCZOS), ((j % cols) * tw, (j // cols) * th))
        p = os.path.join(HERE, "temple", "stills.png")
        sheet.save(p)
        print(p, "duration", round(DUR, 1))
        return
    out = sys.argv[1]
    silent = "--silent" in sys.argv
    wav = out + ".wav"
    if not silent:
        write_wav(wav, audio())
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    cmd += ([] if silent else ["-i", wav])
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p"]
    cmd += ([] if silent else ["-af", "loudnorm=I=-13:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest"])
    cmd += ["-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as pool:
        for b in pool.imap(render, range(NF), chunksize=2):
            p.stdin.write(b)
    p.stdin.close()
    p.wait()
    if not silent:
        os.remove(wav)
    print(out)
    print(f'Credit: Music: "{MUSIC[:-4]}" by Kevin MacLeod (incompetech.com), CC BY 4.0')


if __name__ == "__main__":
    main()
