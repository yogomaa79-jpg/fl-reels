#!/usr/bin/env python3
"""GROWTH HURTS. STAYING HURTS MORE. - COMFORT stays on the couch; GROWTH leaves and goes through everything:
a wall of blocks (smash), a gap (leap, catch the ledge, hang, pull up), a tall wall (ladder), a swinging block (duck),
a falling rope bridge (leap off the end), a slope in the rain (slip, fall, get up, a boulder - jump it), exploding
platforms (jump, jump, jump), up through the clouds into a sunset (catch the last ledge, pull up, a blossom tree, a
house). Between the stages: COMFORT, comfortable. The end: a storm reaches the room, the water rises, a wave takes the
couch over the edge - COMFORT hangs from the edge under a waterfall. GROWTH HURTS. / STAYING HURTS MORE.

Our design: a 3D side view, solid neon characters (GROWTH ice-white, COMFORT warm beige), a cold neon-edged stone
world, a warm amber room, a storm, a sunset.

Real capture: run 09_01, jump 16_05, ladder 14_33 (pinned to the rungs), hang + pull-up 01_12, get up 140_01,
duck 77_09, banana-peel slip 90_17, stand up from a chair 111_09, walk 07_01, joy 79_69, idle 79_73, scared 79_73.

    python3 stick/growth.py --stills [t ...]   -> stick/growth/stills.png
    python3 stick/growth.py stick/growth.mp4 [--silent]
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import perfect_wave as PW  # noqa
import hq  # noqa
import brand  # noqa
import track as T  # noqa
from compare import ell, line, poly, figure, K, W, H  # noqa
from perfect_wave import clamp, env, font, lerp, mix_in, noise, prog, smooth, tone, write_wav  # noqa
from money_chars import face, S  # noqa
from money import put, track  # noqa
from orbit3d import pose3, blend3, PCam  # noqa
from football import glow_at  # noqa
from obstacle_bg import cuboid  # noqa

FPS, SR = 30, 44100
SPEED = 1.08
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "InterDisplay-Bold.otf"
SEMI = "Inter-SemiBold.otf"

RUN, JUMP, LADDER, HANG, GETUP = T.RUN, "016/16_05", "014/14_33", "001/01_12", "140/140_01"
DUCK, SLIP, CHAIR, WALK, JOY, IDLE = "077/77_09", "090/90_17", "111/111_09", "007/07_01", "079/79_69", "079/79_73"

GROW = (214, 244, 255)       # ice white
COMF = (244, 204, 150)       # warm beige
ZG, ZC = 0.0, 0.0

# ---------------------------------------------------------------- the world (x along the course, y up)
ROOM_L, ROOM_R = -1000.0, -120.0           # the room: a platform with a cliff on its left
COUCH_X = -600.0
WALL1_X = 700.0                            # the wall of blocks
GAP0, GAP1 = 1300.0, 1660.0                # the first gap; the far pillar is higher
P2_Y = 120.0
WALL2_X, W2_H = 2300.0, 360.0              # the tall wall (ladder)
Y3 = P2_Y + W2_H                           # the top level
PEND_X = 2850.0                            # the swinging block
BR0, BR1 = 3200.0, 3800.0                  # the rope bridge
P4_X = 3960.0                              # the pillar after the bridge
SL0, SL1 = 4150.0, 5350.0                  # the slope
SL_H = 480.0
TH = math.atan2(SL_H, SL1 - SL0)
Y4 = Y3 + SL_H
PLATS = [5520.0, 5790.0, 6060.0]           # exploding platforms (centres), 170 wide
CLIFF_X, CLIFF_Y = 6330.0, Y4 + 380.0      # the last ledge, above the clouds
TREE_X, HOUSE_X = 6760.0, 7080.0

# ---------------------------------------------------------------- the story (story seconds)
G_GO = 0.8
SMASH_T = 2.3
G_LEAP1 = 3.27
G_CATCH = G_LEAP1 + 1.0
G_PULL = G_CATCH + 1.2
G_UP = G_PULL + 1.0
G_CLIMB0 = G_UP + 1.55
CLIMB_RATE = 4.0
L_A, L_B = 2.1, 5.2
SLOPE, A_OFF = 0.4735, 48.7
RUNG = 38.5
LAD_W = 21.0
RISE = 77.04
LX0 = WALL2_X - 8 - SLOPE * W2_H            # (relative to the pillar top P2_Y)
CD = (W2_H + 100 - 145) / RISE * (L_B - L_A) / CLIMB_RATE
G_CLIMB1 = G_CLIMB0 + CD
G_DUCK = G_CLIMB1 + 1.0
G_BRIDGE0 = G_DUCK + 1.05
G_LEAP2 = G_BRIDGE0 + (BR1 - BR0) / 640.0
ROOM1 = G_LEAP2 + 1.1                      # cut: COMFORT
SLOPE_T0 = ROOM1 + 1.3
SLIP_T = SLOPE_T0 + 1.0
GETUP_T = SLIP_T + 1.2
BOULDER_JUMP = GETUP_T + 1.45
TOP_T = BOULDER_JUMP + 2.1
ROOM2 = TOP_T + 0.1                        # cut: COMFORT
PLAT_T0 = ROOM2 + 1.2
HOP = 0.85
CLIFF_LEAP = PLAT_T0 + 0.3 + 3 * HOP + 0.3
C_CATCH = CLIFF_LEAP + 1.0
C_PULL = C_CATCH + 0.9
C_UP = C_PULL + 1.0
C_WALK = C_UP + 1.0
C_JOY = C_WALK + 1.3
ROOM3 = C_JOY + 1.4                        # cut: the storm reaches COMFORT
WAVE = ROOM3 + 2.4
C_HANG = WAVE + 0.8
S_LINE1 = C_HANG + 1.4
S_LINE2 = S_LINE1 + 0.7
S_END = S_LINE2 + 2.4


# ---------------------------------------------------------------- pose helpers
def shift(p, dx=0.0, dy=0.0, dz=0.0):
    return {j: v + np.array([dx, dy, dz]) for j, v in p.items()}


def grounded(p, y):
    low = min(v[1] for v in p.values())
    return shift(p, dy=y + 2 - low)


def loop(name, a, L, u, pos, heading, xf=0.12):
    ph = u % L
    p = pose3(name, a + ph, pos, heading, S)
    if ph > L - xf:
        p = blend3(p, pose3(name, a + ph - L, pos, heading, S), smooth((ph - (L - xf)) / xf))
    return p


def rot(p, ang, about):
    """rotate a pose in the x-y plane about a point"""
    ca, sa = math.cos(ang), math.sin(ang)
    ox, oy = about[0], about[1]
    return {j: np.array([ox + (v[0] - ox) * ca - (v[1] - oy) * sa, oy + (v[0] - ox) * sa + (v[1] - oy) * ca, v[2]]) for j, v in p.items()}


def recline(p, ang):
    """lean the upper body back about the hip (lounging)"""
    out = dict(p)
    hp = p["hip"]
    ca, sa = math.cos(ang), math.sin(ang)
    for j in ("neck", "head", "el", "hl", "er", "hr"):
        v = p[j]
        dx, dy = v[0] - hp[0], v[1] - hp[1]
        out[j] = np.array([hp[0] + dx * ca - dy * sa, hp[1] + dx * sa + dy * ca, v[2]])
    return out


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


def ground_y(x):
    """the course's floor height under x (the platforms that exist)"""
    if x < GAP0:
        return 0.0
    if x < WALL2_X:
        return P2_Y
    if x < SL0:
        return Y3
    if x < SL1:
        return Y3 + (x - SL0) * math.tan(TH)
    if x < CLIFF_X:
        return Y4
    return CLIFF_Y


def on_slope(p):
    """the run on the slope: hip over the ground, each foot lifted onto the slope with a two-bone IK"""
    hx = p["hip"][0]
    gy = ground_y(hx)
    p = grounded(p, gy)
    q = dict(p)
    for f, k in (("fl", "kl"), ("fr", "kr")):
        dy = math.tan(TH) * (p[f][0] - hx)
        tgt = p[f] + np.array([0.0, dy, 0.0])
        q[k], q[f] = ik2(p["hip"], p[k], p[f], tgt)
    return q


RUN_STRIDE = 266.0       # measured: the planted foot moves 266 units per cycle at this scale - so feet never slide
WALK_STRIDE = 193.0      # per loop of 07_01 (0.3 -> 1.5)


def run_pose(x, y, dist, slope=False):
    p = loop(RUN, T.RUN_A, T.RUN_P, dist / RUN_STRIDE * T.RUN_P + 0.13, (x, ZG), 0.0, 0.08)
    return on_slope(p) if slope else grounded(p, y)


def jump_pose(u, dur, x0, x1, y0, y1, h):
    """crouch, a long airborne arc (the capture's air phase stretched), land"""
    low = min(v[1] for v in pose3(JUMP, 0.95, (0, 0), 0.0, S).values())
    TCR, TAIR = 0.18, dur - 0.42
    if u < TCR:
        ct, x, air = lerp(0.95, 1.12, u / TCR), x0, 0.0
    elif u < TCR + TAIR:
        air = (u - TCR) / TAIR
        ct, x = lerp(1.12, 1.62, air), lerp(x0, x1, air)
    else:
        ct, x, air = lerp(1.62, 1.85, clamp((u - TCR - TAIR) / 0.24)), x1, 1.0
    p = pose3(JUMP, ct, (x, ZG), 0.0, S)
    return shift(p, dy=lerp(y0, y1, smooth(air)) - low + h * math.sin(math.pi * air))


def hang_pose(v, lx, ly, heading=0.0):
    """01_12: dangling from the edge, the higher hand on it"""
    p = pose3(HANG, 22.3 + (v % 1.3) * 0.9, (lx, ZG), heading, S)
    hand = p["hl"] if p["hl"][1] > p["hr"][1] else p["hr"]
    return shift(p, lx - hand[0], ly - hand[1])


def pull_pose(k, lx, ly):
    p = pose3(HANG, lerp(4.6, 5.15, k), (lx, ZG), 0.0, S)
    hand = p["hl"] if p["hl"][1] > p["hr"][1] else p["hr"]
    return shift(p, lx - hand[0], ly - hand[1])


def knees_up(k, x, y):
    """140_01 from the knees to standing"""
    return grounded(pose3(GETUP, lerp(2.95, 4.6, k), (x, ZG), 0.0, S), y)


def _raw_climb(tt):
    L = L_B - L_A
    n, tau = int(tt // L), tt % L
    p = pose3(LADDER, L_A + tau, (0.0, 0.0), 0.0, S)
    if tau < 0.2 and n > 0:
        p = blend3(shift(pose3(LADDER, L_B - 0.2 + tau, (0.0, 0.0), 0.0, S), dy=-RISE), p, smooth(tau / 0.2))
    p = shift(p, dy=n * RISE + P2_Y)
    hx = LX0 - A_OFF + SLOPE * (p["hip"][1] - P2_Y)
    return shift(p, dx=hx, dz=ZG)


def climb_pose(u):
    tt = u * CLIMB_RATE
    p = _raw_climb(tt)
    q = dict(p)
    dt = 0.03
    pa, pb = _raw_climb(max(0.0, tt - dt * CLIMB_RATE)), _raw_climb(tt + dt * CLIMB_RATE)
    for end, mid, root, off in (("fl", "kl", "hip", 8.0), ("fr", "kr", "hip", 8.0), ("hl", "el", "neck", 0.0), ("hr", "er", "neck", 0.0)):
        vel = np.linalg.norm(pb[end] - pa[end]) / (2 * dt)
        w = smooth(clamp((60.0 - vel) / 30.0))
        y = p[end][1] - P2_Y - off
        ry = round(y / RUNG) * RUNG + off
        lz = float(np.clip(p[end][2], ZG - LAD_W + 6, ZG + LAD_W - 6))
        tgt = np.array([LX0 + SLOPE * (ry - off) - (6 if off else 4), ry + P2_Y, lz])
        tgt = p[end] + (tgt - p[end]) * w
        q[mid], q[end] = ik2(p[root], p[mid], p[end], tgt)
    return q


CLIMB_X = LX0 - A_OFF + SLOPE * 145


# ---------------------------------------------------------------- GROWTH's plan: (t0, t1, fn(u, dur) -> pose)
def _stand(x, y, nm=IDLE, h=0.0):
    return lambda u, d: grounded(pose3(nm, 0.6 + (u * 0.5) % 2.0, (x, ZG), h, S), y)


def _run(x0, x1, y, slope=False):
    return lambda u, d: run_pose(lerp(x0, x1, clamp(u / d)), y, abs(x1 - x0) * clamp(u / d), slope)


def _jump(x0, x1, y0, y1, h):
    return lambda u, d: jump_pose(u, d, x0, x1, y0, y1, h)


L1X, L1Y = GAP1 + 4, P2_Y + 4               # the first ledge (hands)
L2X, L2Y = CLIFF_X + 4, CLIFF_Y + 4         # the last ledge


def _hang(lx, ly):
    return lambda u, d: hang_pose(u, lx, ly)


def _pull(lx, ly):
    return lambda u, d: pull_pose(smooth(clamp(u / d)), lx, ly)


def _knees(x, y):
    return lambda u, d: knees_up(clamp(u / d), x, y)


def _climb():
    return lambda u, d: climb_pose(u)


def _over():
    def f(u, d):
        k = smooth(clamp(u / d))
        top = climb_pose(CD)
        st = grounded(pose3(IDLE, 0.6, (WALL2_X + 40, ZG), 0.0, S), Y3)
        return shift(blend3(top, st, k), dy=18 * math.sin(math.pi * k))
    return f


def _duck(x0, x1, y):
    return lambda u, d: grounded(pose3(DUCK, lerp(5.45, 6.25, clamp(u / d)), (lerp(x0, x1, clamp(u / d)), ZG), 0.0, S), y)


def _slip(x0):
    """the banana-peel capture on the slope: feet go, he lands on his back and slides a little"""
    def f(u, d):
        k = clamp(u / d)
        x = x0 - 70 * smooth(k)
        p = pose3(SLIP, lerp(2.7, 3.85, k), (x, ZG), 0.0, S)
        p = rot(p, TH * smooth(clamp((k - 0.3) / 0.5)), p["hip"])
        return grounded(p, ground_y(x) - 6)
    return f


def _getup(x):
    def f(u, d):
        k = clamp(u / d)
        p = pose3(GETUP, lerp(1.7, 4.6, k), (x, ZG), 0.0, S)
        p = rot(p, TH * (1 - smooth(k)), p["hip"])
        return grounded(p, ground_y(x))
    return f


def _walk(x0, x1, y):
    return lambda u, d: grounded(loop(WALK, 0.3, 1.2, abs(x1 - x0) * clamp(u / d) / WALK_STRIDE * 1.2, (lerp(x0, x1, clamp(u / d)), ZG), 0.0), y)


SLIP_X = SL0 + 380.0
BJ_X = SLIP_X - 70
PLAN_G = [
    (0.0, G_GO, _stand(-260, 0)),
    (G_GO, G_LEAP1, _run(-260, GAP0 - 40, 0)),
    (G_LEAP1, G_CATCH, _jump(GAP0 - 40, GAP1 - 60, 0, P2_Y - 140, 150)),
    (G_CATCH, G_PULL, _hang(L1X, L1Y)),
    (G_PULL, G_UP, _pull(L1X, L1Y)),
    (G_UP, G_UP + 1.0, _knees(GAP1 + 70, P2_Y)),
    (G_UP + 1.0, G_CLIMB0, _run(GAP1 + 70, CLIMB_X, P2_Y)),
    (G_CLIMB0, G_CLIMB1, _climb()),
    (G_CLIMB1, G_CLIMB1 + 0.3, _over()),
    (G_CLIMB1 + 0.3, G_DUCK, _run(WALL2_X + 40, PEND_X - 160, Y3)),
    (G_DUCK, G_DUCK + 0.6, _duck(PEND_X - 160, PEND_X + 120, Y3)),
    (G_DUCK + 0.6, G_LEAP2, _run(PEND_X + 120, BR1 - 30, Y3)),
    (G_LEAP2, G_LEAP2 + 1.0, _jump(BR1 - 30, P4_X + 60, Y3, Y3, 120)),
    (G_LEAP2 + 1.0, SLOPE_T0, _stand(P4_X + 60, Y3)),
    (SLOPE_T0, SLIP_T, _run(P4_X + 60, SLIP_X, Y3, True)),
    (SLIP_T, GETUP_T, _slip(SLIP_X)),
    (GETUP_T, BOULDER_JUMP, _getup(SLIP_X - 70)),
    (BOULDER_JUMP, BOULDER_JUMP + 1.0, _jump(BJ_X, BJ_X + 90, ground_y(BJ_X), ground_y(BJ_X + 90), 300)),
    (BOULDER_JUMP + 1.0, TOP_T, _run(BJ_X + 90, SL1 + 40, Y4, True)),
    (TOP_T, PLAT_T0, _stand(SL1 + 40, Y4)),
    (PLAT_T0, PLAT_T0 + 0.3, _run(SL1 + 40, SL1 + 100, Y4)),
    (PLAT_T0 + 0.3, PLAT_T0 + 0.3 + HOP, _jump(SL1 + 100, PLATS[0], Y4, Y4, 110)),
    (PLAT_T0 + 0.3 + HOP, PLAT_T0 + 0.3 + 2 * HOP, _jump(PLATS[0], PLATS[1], Y4, Y4, 110)),
    (PLAT_T0 + 0.3 + 2 * HOP, PLAT_T0 + 0.3 + 3 * HOP, _jump(PLATS[1], PLATS[2], Y4, Y4, 110)),
    (PLAT_T0 + 0.3 + 3 * HOP, CLIFF_LEAP, _run(PLATS[2], CLIFF_X - 190, Y4)),
    (CLIFF_LEAP, C_CATCH, _jump(CLIFF_X - 190, CLIFF_X - 60, Y4, CLIFF_Y - 140, 120)),
    (C_CATCH, C_PULL, _hang(L2X, L2Y)),
    (C_PULL, C_UP, _pull(L2X, L2Y)),
    (C_UP, C_WALK, _knees(CLIFF_X + 70, CLIFF_Y)),
    (C_WALK, C_JOY, _walk(CLIFF_X + 70, TREE_X - 110, CLIFF_Y)),
    (C_JOY, 999, lambda u, d: grounded(pose3(JOY, 0.9 + u % 1.6, (TREE_X - 110, ZG), -math.pi / 2, S), CLIFF_Y)),
]


def growth_pose(s):
    P = PLAN_G
    i = 0
    while i < len(P) - 1 and s >= P[i][1]:
        i += 1
    t0, t1, fn = P[i]
    p = fn(s - t0, t1 - t0)
    xf = 0.28
    if i > 0 and s - t0 < xf:
        q0, q1, qf = P[i - 1]
        p = blend3(qf(q1 - q0, q1 - q0), p, smooth((s - t0) / xf))
    return p


# ---------------------------------------------------------------- COMFORT
SEAT_X, SEAT_Y = COUCH_X, 0.0


def comfort_pose(s):
    def lounge(u, a=0.95):
        p = grounded(pose3(CHAIR, 0.6 + 0.05 * math.sin(u * 1.3), (SEAT_X, ZC), 0.0, S), SEAT_Y)
        return recline(p, a)
    if s < 1.0:
        return lounge(s)
    if s < 1.8:                                    # gets up to watch him go
        k = smooth((s - 1.0) / 0.8)
        p = grounded(pose3(CHAIR, lerp(2.6, 4.0, k), (SEAT_X, ZC), 0.0, S), SEAT_Y)
        return blend3(lounge(s), p, smooth(clamp((s - 1.0) / 0.3))) if s < 1.3 else p
    if s < 3.2:
        return grounded(pose3(IDLE, 0.6 + (s - 2.4) * 0.5, (SEAT_X, ZC), 0.0, S), SEAT_Y)
    if s < 4.2:                                    # ... and sits back down
        k = smooth((s - 3.2) / 1.0)
        p = grounded(pose3(CHAIR, lerp(4.0, 2.6, k), (SEAT_X, ZC), 0.0, S), SEAT_Y)
        return blend3(p, lounge(s), smooth(clamp((s - 3.9) / 0.3)))
    if s < ROOM3 + 1.0:
        return lounge(s)
    if s < WAVE:                                   # the water rises: he sits up, scared
        return lounge(s, lerp(0.95, 0.0, smooth(clamp((s - ROOM3 - 1.0) / 0.6))))
    if s < C_HANG:                                 # the wave takes him and the couch to the edge
        k = smooth((s - WAVE) / (C_HANG - WAVE))
        p = lounge(s, 0.0)
        p = shift(p, dx=lerp(0, ROOM_L + 80 - SEAT_X, k), dy=60 * math.sin(math.pi * k))
        return rot(p, -0.9 * k, p["hip"])
    v = s - C_HANG                                 # hanging from the edge under the waterfall
    p = hang_pose(v, ROOM_L + 4, 4.0, math.pi)
    if v < 0.2:
        q = rot(shift(lounge(s, 0.0), dx=ROOM_L + 80 - SEAT_X), -0.9, (ROOM_L + 80, 100))
        p = blend3(q, p, smooth(v / 0.2))
    return p


# ---------------------------------------------------------------- props that move
def blocks(s):
    """the wall of blocks: 3 columns x 5 rows of 72; they burst forward when he hits it"""
    out = []
    rng = np.random.default_rng(4)
    for c in range(3):
        for r in range(5):
            x, y = WALL1_X + c * 72, r * 72
            if s >= SMASH_T:
                u = s - SMASH_T
                vx, vy = rng.uniform(250, 700), rng.uniform(100, 600)
                spin = rng.uniform(-6, 6)
                x, y = x + vx * u, max(0.0, y + vy * u - 900 * u * u)
                out.append((x, y, spin * u))
            else:
                rng.uniform(250, 700), rng.uniform(100, 600), rng.uniform(-6, 6)
                out.append((x, y, 0.0))
    return out


def pend_angle(s):
    return 0.95 * math.sin(2 * math.pi * (s - (G_DUCK + 0.3)) / 1.7)


PEND_PIV = np.array([PEND_X, Y3 + 760.0])
PEND_L = 520.0


def planks(s):
    out = []
    t_on = lambda x: G_BRIDGE0 + (x - BR0) / 640.0
    for k, x in enumerate(np.arange(BR0 + 30, BR1, 60.0)):
        u = s - (t_on(x) + 0.18)
        if u > 0:
            out.append((x + 20 * u, Y3 - 6 - 900 * u * u, u * (3 + k % 3)))
        else:
            out.append((x, Y3 - 6, 0.0))
    return out


def boulder(s):
    t0 = GETUP_T + 0.5
    if s < t0:
        return None
    u = s - t0
    x = SL1 + 60 - 640 * u
    if x < SL0 - 400:
        return None
    r = 110.0
    gy = ground_y(max(SL0, min(SL1, x)))
    return np.array([x, gy + r]), x / r, r


def plat_alive(i, s):
    t_exp = PLAT_T0 + 0.3 + (i + 1) * HOP + 0.25
    return s < t_exp, s - t_exp


# ---------------------------------------------------------------- the camera: side view; 3/4 never
CAM_F = 4200.0


def gfocus(s, dx=150.0, dy=90.0):
    p = growth_pose(s)
    return np.array([p["hip"][0] + dx, p["hip"][1] + dy, 0.0])


ROOM_SHOT = lambda s: np.array([COUCH_X + 120, 230.0, 0.0])
SHOTS = [   # (from, target fn, zoom, cut)
    (0.0, ROOM_SHOT, 1.35, True),
    (1.9, lambda s: gfocus(s, 200), 1.15, True),
    (SMASH_T - 0.4, lambda s: np.array([WALL1_X + 60, 230.0, 0.0]), 1.05, False),
    (G_LEAP1 - 0.2, lambda s: np.array([(GAP0 + GAP1) / 2, 140.0, 0.0]), 0.9, False),
    (G_PULL - 0.3, lambda s: gfocus(s, 60, 60), 1.3, False),
    (G_CLIMB0 - 0.2, lambda s: gfocus(s, 60, 40), 1.15, False),
    (G_CLIMB1 + 0.2, lambda s: gfocus(s, 200, 60), 1.1, False),
    (G_DUCK - 0.5, lambda s: np.array([PEND_X, Y3 + 260, 0.0]), 1.0, False),
    (G_BRIDGE0 - 0.2, lambda s: gfocus(s, 120, 40), 1.0, False),
    (ROOM1, ROOM_SHOT, 1.35, True),
    (SLOPE_T0, lambda s: gfocus(s, 200, 80), 1.0, True),
    (SLIP_T + 1.0, lambda s: np.array([SLIP_X + 40, ground_y(SLIP_X) + 170, 0.0]), 0.95, False),
    (BOULDER_JUMP + 1.0, lambda s: gfocus(s, 200, 80), 1.0, False),
    (ROOM2, ROOM_SHOT, 1.45, True),
    (PLAT_T0, lambda s: gfocus(s, 220, 60), 0.95, True),
    (CLIFF_LEAP - 0.2, lambda s: np.array([CLIFF_X - 60, lerp(Y4 + 200, CLIFF_Y + 60, smooth(clamp((s - CLIFF_LEAP) / 1.6))), 0.0]), 1.05, False),
    (C_UP, lambda s: gfocus(s, 260, 120), 0.9, False),
    (ROOM3, lambda s: np.array([lerp(COUCH_X + 120, ROOM_L + 200, smooth(prog(s, WAVE, C_HANG))), 200.0, 0.0]), 1.2, True),
]


def camera(s):
    i = max(j for j in range(len(SHOTS)) if SHOTS[j][0] <= s)
    cut_t = max([SHOTS[j][0] for j in range(i + 1) if SHOTS[j][3]] + [0.0])
    acc, wsum = np.zeros(3), 0.0
    for k in range(8):
        sk = s - k * 0.045
        if sk < cut_t and k > 0:
            break
        w = math.exp(-k / 2.6)
        c = raw_camera(max(sk, cut_t))
        acc += np.array([c[0], c[1], c[2]]) * w
        wsum += w
    tx, ty, zoom = acc / wsum
    sh = shake(s)
    if sh > 0.3:
        rng = np.random.default_rng(int(s * 240))
        tx += rng.uniform(-sh, sh)
        ty += rng.uniform(-sh, sh)
    return PCam((tx, ty, 0.0), 0.0, 0.03, CAM_F / zoom, CAM_F, W, H, 0.58)


def raw_camera(s):
    i = max(j for j in range(len(SHOTS)) if SHOTS[j][0] <= s)
    t0, fn, zoom, cut = SHOTS[i]
    tgt = np.asarray(fn(s), float)
    zoom = zoom * (1 + 0.02 * (s - t0))
    if i > 0 and not cut:
        k = smooth(clamp((s - t0) / 0.5))
        if k < 1:
            t2, fn2, z2, _ = SHOTS[i - 1]
            tg2 = np.asarray(fn2(s), float)
            tgt, zoom = tg2 + (tgt - tg2) * k, lerp(z2 * (1 + 0.02 * (s - t2)), zoom, k)
    return (tgt[0], tgt[1], zoom)


def shake(s):
    a = 0.0
    for t0, amp in [(SMASH_T, 16.0), (G_CATCH, 8.0), (SLIP_T + 0.6, 10.0), (WAVE, 18.0)] + \
            [(PLAT_T0 + 0.3 + (i + 1) * HOP + 0.25, 10.0) for i in range(3)]:
        if s >= t0:
            a += amp * math.exp(-(s - t0) * 8.0)
    return a


def in_room(s):
    return s < 1.9 or ROOM1 <= s < SLOPE_T0 or ROOM2 <= s < PLAT_T0 or s >= ROOM3


# ---------------------------------------------------------------- drawing
STEEL = (44, 54, 84)
STEEL_D = (26, 32, 54)
EDGE = (120, 220, 255)
INK = (8, 10, 18)


def P(cam, x, y, z=0.0):
    return cam.pt(np.array([x, y, z]))


def block(d, cam, x0, x1, y0, y1, col=STEEL, edge=True, z0=-260.0, z1=260.0):
    """a lit block: shaded faces, the front face darkening downward (ambient occlusion), a bevel highlight
    under the top edge, dark outlines on the corners"""
    cuboid(d, cam, x0, x1, y0, y1, z0, z1, col)
    sc = cam.scale_at(np.array([x0, y1, z0]))
    mix = lambda a, b, k: tuple(int(lerp(u, v, k)) for u, v in zip(a, b)) + (255,)   # opaque: keeps the layer solid
    front = tuple(int(c * 0.8) for c in col)
    yb = max(y0, y1 - 520)
    for k in range(1, 9):                                        # the front face darkens toward the bottom
        ya = y1 - (y1 - yb) * k / 8
        poly(d, [P(cam, x0, ya, z0), P(cam, x1, ya, z0), P(cam, x1, y0, z0), P(cam, x0, y0, z0)], mix(front, (0, 0, 0), 0.07 * k))
    hi = tuple(min(255, int(c * 1.6 + 40)) for c in col)        # bevel: a light strip under the top edge
    poly(d, [P(cam, x0, y1, z0), P(cam, x1, y1, z0), P(cam, x1, y1 - 14, z0), P(cam, x0, y1 - 14, z0)], mix(front, hi, 0.45))
    for x in (x0, x1):                                           # corner outlines
        line(d, [P(cam, x, y1, z0), P(cam, x, yb, z0)], mix(front, INK, 0.6), max(1.5, 3 * sc))
    if edge:
        line(d, [P(cam, x0, y1, z0), P(cam, x1, y1, z0)], mix(front, EDGE, 0.35), max(4, 16 * sc))
        line(d, [P(cam, x0, y1, z0), P(cam, x1, y1, z0)], EDGE + (255,), max(2, 5 * sc))


def sky(st, cam, s, top, bot):
    a = np.zeros((H // 4, W // 4, 3), np.float32)
    k = np.linspace(0, 1, a.shape[0])[:, None, None]
    a[:] = np.array(top, np.float32) * (1 - k) + np.array(bot, np.float32) * k
    st.alpha_composite(Image.fromarray(a.astype(np.uint8)).convert("RGBA").resize(st.size, Image.BILINEAR))


def soften(st, r):
    """blur the whole layer (done at half size: cheap)"""
    sm = st.resize((st.size[0] // 4, st.size[1] // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r))
    st.paste(sm.resize(st.size, Image.BILINEAR))


def sunset_k(cam):
    return smooth(clamp((cam.target[1] if hasattr(cam, "target") else 0) / 1.0))


_R = np.random.default_rng(7)
TOWERS = [(_R.uniform(-2000, 8000), _R.uniform(60, 180), _R.uniform(500, 1600), _R.uniform(900, 2200)) for _ in range(70)]


def draw_world(st, cam, s, room):
    d = ImageDraw.Draw(st)
    cy = cam.C[1]
    sun = smooth(clamp((cy - (Y4 + 200)) / 500.0)) if not room else 0.0
    storm = (smooth(prog(s, ROOM3, ROOM3 + 1.0)) if room else 0.0) or (smooth(clamp((cam.C[0] - SL0 + 600) / 500)) * (1 - sun) * (0 if room else 1) * (1 if s < ROOM3 else 1))
    top = tuple(lerp(a, b, sun) for a, b in zip((6, 8, 18), (120, 70, 140)))
    bot = tuple(lerp(a, b, sun) for a, b in zip((22, 28, 50), (255, 170, 120)))
    if room and s < ROOM3:
        top, bot = (16, 10, 8), (40, 26, 18)
    sky(st, cam, s, top, bot)
    if sun > 0.02:                                             # the sun
        sx, sy = W * 0.62, H * 0.36
        glow_at(st, [(sx, sy)], 380, (255, 220, 150), int(200 * sun), blur=1.0)
        ell(d, sx, sy, 95, 95, (255, 236, 190, int(255 * sun)))
    # far towers (parallax), the city the course runs through
    if not room:
        for x, w, hgt, z in TOWERS:
            k = 1 - sun * 0.7
            col = tuple(int(c * k + (b * (1 - k))) for c, b in zip((18, 22, 40), (150, 100, 140)))
            q = [np.array([x - w, -800, z]), np.array([x + w, -800, z]), np.array([x + w, hgt, z]), np.array([x - w, hgt, z])]
            if min(cam.depth(v) for v in q) > 50:
                poly(d, [cam.pt(v) for v in q], col + (255,))
    soften(st, 2.2 if not room else 1.2)                       # depth of field: the far city is out of focus
    d = ImageDraw.Draw(st)
    if room:
        draw_room(st, d, cam, s)
        return
    # the course
    Y_LOW = -1200.0
    block(d, cam, -260, GAP0, Y_LOW, 0.0)
    block(d, cam, GAP1, WALL2_X, Y_LOW, P2_Y)
    block(d, cam, WALL2_X, BR0, Y_LOW, Y3)
    block(d, cam, P4_X, SL0, Y_LOW, Y3)
    # the slope (a ramp block)
    for k in range(24):
        xa, xb = SL0 + (SL1 - SL0) * k / 24, SL0 + (SL1 - SL0) * (k + 1) / 24
        quad = [(xa, Y_LOW, -260), (xb, Y_LOW, -260), (xb, ground_y(xb), -260), (xa, ground_y(xa), -260)]
        poly(d, [P(cam, *q) for q in quad], STEEL + (255,))
    line(d, [P(cam, SL0, Y3, -260), P(cam, SL1, Y4, -260)], EDGE + (255,), max(2, 5 * cam.scale_at(np.array([SL0, Y3, -260]))))
    block(d, cam, SL1, SL1 + 130, Y_LOW, Y4)
    for i, xc in enumerate(PLATS):                             # exploding platforms
        alive, u = plat_alive(i, s)
        if alive:
            block(d, cam, xc - 85, xc + 85, Y4 - 90, Y4, (70, 60, 90))
        elif u < 1.0:
            rng = np.random.default_rng(30 + i)
            glow_at(st, [P(cam, xc, Y4 - 40)], (120 + 400 * u) * cam.scale_at(np.array([xc, Y4, 0])), (255, 170, 90), int(230 * (1 - u)), blur=0.6)
            for k in range(14):
                vx, vy = rng.uniform(-300, 300), rng.uniform(-100, 500)
                qx, qy = xc + vx * u, Y4 - 40 + vy * u - 900 * u * u
                c = P(cam, qx, qy)
                r = rng.uniform(10, 24) * cam.scale_at(np.array([qx, qy, 0]))
                poly(d, [(c[0] - r, c[1] - r), (c[0] + r, c[1] - r * 0.6), (c[0] + r * 0.7, c[1] + r), (c[0] - r * 0.8, c[1] + r * 0.7)], (70, 60, 90, 255))
    block(d, cam, CLIFF_X, 8200, Y_LOW, CLIFF_Y, (60, 54, 70))
    # grass, the blossom tree and the little house on top
    quad_g = [(CLIFF_X, CLIFF_Y, -260), (8200, CLIFF_Y, -260), (8200, CLIFF_Y + 18, -260), (CLIFF_X, CLIFF_Y + 18, -260)]
    poly(d, [P(cam, *q) for q in quad_g], (96, 190, 90, 255))
    tx, ty = P(cam, TREE_X, CLIFF_Y)
    sc = cam.scale_at(np.array([TREE_X, CLIFF_Y, 0]))
    line(d, [(tx, ty), (tx, ty - 260 * sc)], (110, 70, 50, 255), max(3, 24 * sc))
    for k, (ox, oy, r) in enumerate([(0, 330, 110), (-90, 290, 80), (95, 285, 85), (-50, 400, 80), (60, 395, 85), (0, 450, 70)]):
        glow_at(st, [(tx + ox * sc, ty - oy * sc)], r * sc * 1.3, (255, 170, 210), 60, blur=0.8)
        ell(d, tx + ox * sc, ty - oy * sc, r * sc, r * sc, (255, 150 + 12 * k, 200, 255))
    hx, hy = P(cam, HOUSE_X, CLIFF_Y)
    hs = cam.scale_at(np.array([HOUSE_X, CLIFF_Y, 0]))
    d.rectangle(((hx - 110 * hs) * K, (hy - 150 * hs) * K, (hx + 110 * hs) * K, hy * K), fill=(244, 230, 210, 255))
    poly(d, [(hx - 135 * hs, hy - 150 * hs), (hx, hy - 260 * hs), (hx + 135 * hs, hy - 150 * hs)], (200, 70, 60, 255))
    d.rectangle(((hx - 20 * hs) * K, (hy - 80 * hs) * K, (hx + 20 * hs) * K, hy * K), fill=(130, 80, 50, 255))
    d.rectangle(((hx + 45 * hs) * K, (hy - 120 * hs) * K, (hx + 85 * hs) * K, (hy - 80 * hs) * K), fill=(255, 220, 140, 255))
    # the wall of blocks
    for x, y, a in blocks(s):
        c = P(cam, x + 36, y + 36)
        r = 36 * cam.scale_at(np.array([x, y, 0]))
        pts = [(c[0] + math.cos(a + t) * r * 1.41, c[1] + math.sin(a + t) * r * 1.41) for t in (0.785, 2.356, 3.927, 5.498)]
        poly(d, pts, (78, 92, 130, 255), INK + (255,), 2)
    # the ladder on the tall wall (side view, flat), the rungs it is pinned to
    sc_ = cam.scale_at(np.array([LX0, P2_Y + 150, 0.0]))
    top = W2_H + 40
    v = np.array([SLOPE, 1.0]) / math.hypot(SLOPE, 1.0)
    nv = np.array([v[1], -v[0]])
    foot, head = np.array([LX0, P2_Y]), np.array([LX0 + SLOPE * top, P2_Y + top])
    for sgn in (-1, 1):
        a_, b_ = P(cam, *(foot + nv * sgn * LAD_W)), P(cam, *(head + nv * sgn * LAD_W))
        line(d, [a_, b_], (30, 20, 12, 255), max(3, 12 * sc_))
        line(d, [a_, b_], (170, 120, 70, 255), max(2, 8 * sc_))
    for yy in np.arange(RUNG, top, RUNG):
        c_ = np.array([LX0 + SLOPE * yy, P2_Y + yy])
        a_, b_ = P(cam, *(c_ - nv * LAD_W)), P(cam, *(c_ + nv * LAD_W))
        line(d, [a_, b_], (30, 20, 12, 255), max(3, 9 * sc_))
        line(d, [a_, b_], (196, 140, 84, 255), max(2, 6 * sc_))
    # the swinging block
    a = pend_angle(s)
    bob = PEND_PIV + np.array([math.sin(a), -math.cos(a)]) * PEND_L
    line(d, [P(cam, *PEND_PIV), P(cam, *bob)], (90, 96, 120, 255), max(2, 6 * cam.scale_at(np.array([PEND_X, Y3 + 400, 0]))))
    cc = P(cam, *bob)
    r = 95 * cam.scale_at(np.array([bob[0], bob[1], 0]))
    pts = [(cc[0] + math.cos(-a + t) * r * 1.41, cc[1] + math.sin(-a + t) * r * 1.41) for t in (0.785, 2.356, 3.927, 5.498)]
    poly(d, pts, (96, 104, 140, 255), EDGE + (255,), 3)
    # the rope bridge and its planks
    for yy in (Y3 + 120, Y3 + 4):
        line(d, [P(cam, BR0, yy), P(cam, (BR0 + BR1) / 2, yy - 40), P(cam, BR1, yy)], (150, 120, 80, 255), max(2, 4 * cam.scale_at(np.array([BR0, yy, 0]))))
    for x, y, a in planks(s):
        c = P(cam, x, y)
        sc2 = cam.scale_at(np.array([x, y, 0]))
        w, h = 27 * sc2, 7 * sc2
        pts = [(c[0] + (dx * math.cos(a) - dy * math.sin(a)), c[1] + (dx * math.sin(a) + dy * math.cos(a))) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
        poly(d, pts, (150, 104, 60, 255), INK + (255,), 2)
    # the boulder on the slope
    b = boulder(s)
    if b is not None:
        c, ang, r = b
        cc = P(cam, c[0], c[1])
        rr = r * cam.scale_at(np.array([c[0], c[1], 0]))
        ell(d, cc[0], cc[1], rr + 3, rr + 3, INK + (255,))
        for k in range(5):
            g = 60 + 14 * k
            ell(d, cc[0] - rr * 0.04 * k, cc[1] - rr * 0.05 * k, rr * (1 - k / 6), rr * (1 - k / 6), (g, g + 6, g + 20, 255))
        for k in range(5):
            aa = -ang + k * 1.26
            line(d, [(cc[0] + math.cos(aa) * rr * 0.3, cc[1] + math.sin(aa) * rr * 0.3), (cc[0] + math.cos(aa) * rr * 0.85, cc[1] + math.sin(aa) * rr * 0.85)], (40, 46, 64, 255), max(2, 4 * rr / 100))
    # clouds: a bank you climb through to the sunset
    for k in range(9):
        x = CLIFF_X - 900 + k * 260 + 40 * math.sin(s * 0.3 + k)
        y = Y4 + 110 + 40 * math.sin(k * 1.7)
        c = P(cam, x, y, -120)
        r = (190 + 40 * (k % 3)) * cam.scale_at(np.array([x, y, -120]))
        col = tuple(int(lerp(a_, b_, sun)) for a_, b_ in zip((70, 78, 108), (236, 180, 210)))
        ell(d, c[0], c[1], r, r * 0.55, col + (int(170 + 70 * sun),))


def draw_room(st, d, cam, s):
    """the warm room: wallpaper, a lamp, a rug, a couch; a cliff on its left. The storm, the water, the wave."""
    storm = smooth(prog(s, ROOM3, ROOM3 + 1.0))
    wall = tuple(int(lerp(a, b, storm)) for a, b in zip((74, 46, 30), (24, 26, 40)))
    q = [np.array([ROOM_L, 0, 300]), np.array([ROOM_R, 0, 300]), np.array([ROOM_R, 700, 300]), np.array([ROOM_L, 700, 300])]
    poly(d, [cam.pt(v) for v in q], wall + (255,))
    for k in range(int((ROOM_R - ROOM_L) / 80)):                  # wallpaper stripes
        x = ROOM_L + 40 + k * 80
        line(d, [P(cam, x, 0, 299), P(cam, x, 700, 299)], tuple(int(c * 0.88) for c in wall) + (255,), 6)
    block(d, cam, ROOM_L, ROOM_R + 400, -1200, 0, (60, 44, 34) if storm < 0.5 else (40, 44, 60), edge=False)
    # the rug
    poly(d, [P(cam, COUCH_X - 200, 1, -120), P(cam, COUCH_X + 220, 1, -120), P(cam, COUCH_X + 220, 1, 200), P(cam, COUCH_X - 200, 1, 200)], (150, 50, 46, 255))
    # the lamp
    lx = COUCH_X - 230
    line(d, [P(cam, lx, 0, 60), P(cam, lx, 330, 60)], (40, 30, 24, 255), max(2, 8 * cam.scale_at(np.array([lx, 200, 60]))))
    a_, b_ = P(cam, lx - 50, 330, 60), P(cam, lx + 50, 330, 60)
    c_, d_ = P(cam, lx + 34, 400, 60), P(cam, lx - 34, 400, 60)
    poly(d, [a_, b_, c_, d_], (250, 226, 170, 255))
    if s < WAVE + 0.2:
        glow_at(st, [P(cam, lx, 340, 60)], 420 * cam.scale_at(np.array([lx, 340, 60])), (255, 196, 120), int(170 * (1 - 0.6 * storm)), blur=1.0)
    # the couch
    cx = COUCH_X
    if s >= WAVE:                                                  # carried off by the wave, over the edge
        k = clamp((s - WAVE) / 0.9)
        cx = lerp(COUCH_X, ROOM_L - 260, k)
        cy = -900 * max(0.0, k - 0.75) ** 2 * 16
    else:
        cy = 0.0
    if cy > -1500:
        block(d, cam, cx - 150, cx + 160, cy, cy + 100, (176, 96, 56), edge=False, z0=-60, z1=60)
        block(d, cam, cx - 150, cx - 100, cy, cy + 190, (160, 86, 50), edge=False, z0=-60, z1=60)
        block(d, cam, cx - 150, cx + 160, cy + 60, cy + 150, (166, 90, 52), edge=False, z0=40, z1=70)
    # the storm: rain, the water rising, the wave, the waterfall over the edge
    if storm > 0:
        rng = np.random.default_rng(int(s * 30))
        for _ in range(int(160 * storm)):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            line(d, [(x, y), (x - 8, y + 40)], (170, 190, 230, 120), 2)
        lvl = lerp(0, 120, smooth(prog(s, ROOM3 + 0.8, WAVE)))
        if s >= WAVE:
            lvl = lerp(120, 60, smooth(prog(s, WAVE, WAVE + 1.5)))
        quad = [np.array([ROOM_L, -2, -200]), np.array([ROOM_R + 400, -2, -200]), np.array([ROOM_R + 400, lvl, -200]), np.array([ROOM_L, lvl, -200])]
        poly(d, [cam.pt(v) for v in quad], (70, 120, 190, 170))
        if s >= WAVE - 0.4:                                      # the wave
            k = clamp((s - WAVE + 0.4) / 1.2)
            wx = lerp(ROOM_R + 300, ROOM_L - 100, k)
            pts = [P(cam, wx + 260 * math.cos(t), max(-2, 300 * math.sin(t) * (1 - k * 0.6)), -210) for t in np.linspace(0, math.pi, 20)]
            poly(d, pts, (90, 150, 220, 210))
            line(d, pts, (220, 240, 255, 230), max(2, 6 * cam.scale_at(np.array([wx, 100, 0]))))
        if s >= WAVE + 0.3:                                      # the waterfall over the edge, onto him
            for k in range(10):
                x0 = ROOM_L - 6 - k * 5
                pts = [P(cam, x0 - 120 * (t ** 1.5), -t * 900, -200 + k * 30) for t in np.linspace(0, 1, 12)]
                line(d, pts, (150, 200, 255, 160), max(2, 10 * cam.scale_at(np.array([ROOM_L, -200, 0]))))
        if s >= ROOM3 + 0.5 and int(s * 7) % 11 == 0:           # lightning
            st.alpha_composite(Image.new("RGBA", st.size, (220, 230, 255, 70)))


# ---------------------------------------------------------------- people
BONES = [("neck", "hip"), ("hip", "kl"), ("kl", "fl"), ("hip", "kr"), ("kr", "fr"), ("neck", "el"), ("el", "hl"), ("neck", "er"), ("er", "hr")]


def neon(st, sp, sc, col):
    d = ImageDraw.Draw(st)
    bright = tuple(min(255, int(c * 1.1 + 30)) for c in col)
    for a, b in BONES:
        line(d, [sp[a], sp[b]], bright + (255,), 30 * sc)
    hx, hy = sp["head"]
    ell(d, hx, hy, 35.5 * sc, 35.5 * sc, bright + (255,))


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


def g_expr(s):
    if G_CATCH <= s < G_UP or SLIP_T <= s < GETUP_T or C_CATCH <= s < C_UP:
        return "shocked"
    if s >= C_WALK:
        return "happy"
    return "determined"


def c_expr(s):
    if s >= WAVE:
        return "shocked"
    if s >= ROOM3 + 1.0:
        return "nervous"
    return "smug" if s < 1.2 or s > 4.0 else "neutral"


def draw_person(st, cam, p, col, expr, s, phone=False):
    sp = cam.pose(p)
    sc = S * cam.scale_at(p["hip"])
    g = sc / S
    glow_at(st, [sp[j] for j in ("head", "neck", "hip", "hl", "hr", "fl", "fr")], 20 * sc, col, 130, blur=0.6)
    neon(st, sp, sc * 1.1, col)
    figure(st, sp, sc * 1.1, light=(0.4, -0.9), body=col)
    f = 1 if sp["head"][0] >= sp["neck"][0] - 2 else -1
    big_face(st, sp, expr, f, s, g)
    if phone:                                                   # a phone glowing in his hand
        hx, hy = sp["hr"]
        glow_at(st, [(hx, hy - 10 * g)], 60 * g, (120, 170, 255), 160, blur=0.6)
        d = ImageDraw.Draw(st)
        d.rounded_rectangle(((hx - 9 * g) * K, (hy - 26 * g) * K, (hx + 9 * g) * K, (hy + 4 * g) * K), int(3 * g * K), fill=(170, 210, 255, 255))
    return sp, g


# ---------------------------------------------------------------- the polish: depth, contact, particles
LANDS = [(G_LEAP2 + 1.0 - 0.24, P4_X + 60, Y3), (BOULDER_JUMP + 0.76, BJ_X + 90, ground_y(BJ_X + 90)),
         (SLIP_T + 0.5, SLIP_X - 35, ground_y(SLIP_X - 35)), (G_UP + 0.05, GAP1 + 70, P2_Y), (C_UP + 0.05, CLIFF_X + 70, CLIFF_Y)] + \
        [(PLAT_T0 + 0.3 + (k + 1) * HOP - 0.24, PLATS[k], Y4) for k in range(3)]
GRIPS = [(G_CATCH, L1X, L1Y), (C_CATCH, L2X, L2Y)]


def floor_here(x, s):
    """is there a floor under x right now? (not over a gap, not where a platform blew up)"""
    if GAP0 < x < GAP1 or BR1 < x < P4_X or SL1 + 130 < x < CLIFF_X and not any(abs(x - c) < 85 and plat_alive(i, s)[0] for i, c in enumerate(PLATS)):
        return False
    return True


def contact_shadow(st, cam, p, s):
    """a soft dark pool on the floor under the feet; it shrinks and fades as he leaves the ground"""
    x = p["hip"][0]
    if not floor_here(x, s):
        return
    gy = ground_y(x)
    hgt = min(p["fl"][1], p["fr"][1]) - gy
    if not -25 < hgt < 260:
        return
    k = 1 - clamp(hgt / 260)
    sc = cam.scale_at(np.array([x, gy, 0]))
    w = 70 * sc * (0.6 + 0.4 * k)
    pts = [P(cam, x + dx, gy, -40) for dx in np.linspace(-w / sc, w / sc, 5)]
    glow_at(st, pts, 34 * sc, (0, 0, 0), int(235 * k), blur=0.45)


def sparks(st, cam, s):
    """sparks fly where a hand slams onto an edge"""
    d = ImageDraw.Draw(st)
    for t0, x, y in GRIPS:
        u = s - t0
        if not 0 <= u < 0.5:
            continue
        rng = np.random.default_rng(int(t0 * 100))
        sc = cam.scale_at(np.array([x, y, 0]))
        glow_at(st, [P(cam, x, y)], 70 * sc, (255, 210, 130), int(200 * (1 - u / 0.5)), blur=0.6)
        for _ in range(22):
            a = rng.uniform(0.2, math.pi - 0.2)
            v = rng.uniform(250, 650)
            vx, vy = math.cos(a) * v, math.sin(a) * v
            life = rng.uniform(0.25, 0.5)
            if u > life:
                continue
            qx, qy = x + vx * u, y + vy * u - 1400 * u * u
            px, py = x + vx * (u - 0.03), y + vy * (u - 0.03) - 1400 * (u - 0.03) ** 2
            al = int(255 * (1 - u / life))
            line(d, [P(cam, px, py), P(cam, qx, qy)], (255, 230, 160, al), max(1.5, 4 * sc))


def dust(st, cam, s):
    """puffs of dust roll out along the floor where feet or a body land"""
    d = ImageDraw.Draw(st)
    for t0, x, y in LANDS:
        u = s - t0
        if not 0 <= u < 0.7:
            continue
        rng = np.random.default_rng(int(t0 * 100) + 5)
        sc = cam.scale_at(np.array([x, y, 0]))
        for _ in range(14):
            dirn = rng.choice([-1, 1])
            v = rng.uniform(120, 340)
            qx = x + dirn * v * (1 - math.exp(-u * 4)) / 4 * 4
            qy = y + 10 + rng.uniform(10, 50) * u
            r = (rng.uniform(7, 15) + 34 * u) * sc
            c = P(cam, qx, qy, rng.uniform(-120, 40))
            ell(d, c[0], c[1], r, r * 0.7, (160, 170, 195, int(rng.uniform(70, 120) * (1 - u / 0.7))))


_FG = np.random.default_rng(11)
FG_STUBS = [(x, _FG.uniform(40, 90), _FG.uniform(0.05, 0.32)) for x in np.arange(-400, 8200, 1500.0) + _FG.uniform(-300, 300, 6)]
FG_MOTES = [(_FG.uniform(-800, 8400), _FG.uniform(-300, 1600), _FG.uniform(6, 16)) for _ in range(40)]


def foreground(st, cam, s):
    """things close to the lens, far out of focus: dark pillar stubs along the bottom and drifting motes -
    they slide past faster than the course (parallax) and make the shot feel deep"""
    lw, lh = st.size[0] // 4, st.size[1] // 4
    q = lw / W
    fg = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    zf = cam.C[2] + 1300.0
    for x, w, top in FG_STUBS:
        a = cam.pt(np.array([x - w, 0, zf]))
        b = cam.pt(np.array([x + w, 0, zf]))
        if b[0] < -200 or a[0] > W + 200:
            continue
        yt = H * (1 - top)
        d.rectangle((a[0] * q, yt * q, b[0] * q, lh), fill=(6, 8, 14, 235))
        d.rectangle((b[0] * q - 3, yt * q, b[0] * q, lh), fill=EDGE + (90,))
    for x, y, r in FG_MOTES:
        c = cam.pt(np.array([x + 30 * math.sin(s * 0.7 + x), y + 20 * math.cos(s * 0.5 + y), zf]))
        rr = r * 3 * q
        d.ellipse((c[0] * q - rr, c[1] * q - rr, c[0] * q + rr, c[1] * q + rr), fill=(200, 230, 255, 40))
    fg = fg.filter(ImageFilter.GaussianBlur(6)).resize(st.size, Image.BILINEAR)
    st.alpha_composite(fg)


def splash(st, cam, s):
    """spray off the top of the wave"""
    if not WAVE - 0.3 <= s < WAVE + 1.4:
        return
    d = ImageDraw.Draw(st)
    k = clamp((s - WAVE + 0.4) / 1.2)
    wx = lerp(ROOM_R + 300, ROOM_L - 100, k)
    rng = np.random.default_rng(int(s * 60))
    for _ in range(70):
        t = rng.uniform(0.2, 2.6)
        bx, by = wx + 260 * math.cos(t), 300 * math.sin(t) * (1 - k * 0.6)
        u = rng.uniform(0, 0.4)
        c = P(cam, bx - 300 * u, by + 260 * u - 900 * u * u, -230)
        r = rng.uniform(3, 9) * cam.scale_at(np.array([bx, by, 0]))
        ell(d, c[0], c[1], r, r, (230, 245, 255, int(rng.uniform(120, 220))))


# ---------------------------------------------------------------- time
def rate(s):
    r = 1.0
    if SMASH_T - 0.1 <= s < SMASH_T + 0.35 or G_CATCH - 0.15 <= s < G_CATCH + 0.25 or WAVE - 0.1 <= s < WAVE + 0.5:
        r = 0.5
    if BOULDER_JUMP + 0.15 <= s < BOULDER_JUMP + 0.75:
        r = 0.45
    return r * SPEED


_V, _S = [0.0], [0.0]
while _S[-1] < S_END:
    _S.append(_S[-1] + rate(_S[-1]) / 240)
    _V.append(_V[-1] + 1 / 240)
DUR = _V[-1]
NF = int(round(DUR * FPS))


def story(t):
    return float(np.interp(t, _V, _S))


def video_of(s):
    return float(np.interp(s, _S, _V))


# ---------------------------------------------------------------- frame
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (0.4 + 0.7 * np.exp(-(((_xx - W / 2) / (W * 0.7)) ** 2 + ((_yy - H * 0.58) / (H * 0.55)) ** 2)))[..., None]
TOPDARK = np.clip((_yy[..., None] - 150) / 900, 0, 1)


def frame_story(t):
    s = story(t)
    cam = camera(s)
    room = in_room(s)
    st = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 255))
    draw_world(st, cam, s, room)
    heads = {}
    if room:
        p = comfort_pose(s)
        if min(cam.depth(v) for v in p.values()) > 100:
            sp, g = draw_person(st, cam, p, COMF, c_expr(s), s, phone=(s < 1.2 or 4.2 <= s < ROOM3 + 1.0))
            heads["COMFORT"] = (sp["head"], g, COMF)
    if not room or s < 1.9:
        p = growth_pose(s)
        if min(cam.depth(v) for v in p.values()) > 100:
            if not room:
                contact_shadow(st, cam, p, s)
                ov = Image.new("RGBA", st.size, (0, 0, 0, 0))
                dust(ov, cam, s)
                st.alpha_composite(ov)
            sp, g = draw_person(st, cam, p, GROW, g_expr(s), s)
            heads["GROWTH"] = (sp["head"], g, GROW)
    d = ImageDraw.Draw(st)
    if not room and SLOPE_T0 - 0.2 <= s < TOP_T + 0.4:          # rain on the slope
        rng = np.random.default_rng(int(s * 30))
        for _ in range(140):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            line(d, [(x, y), (x - 8, y + 40)], (170, 190, 230, 110), 2)
    ov = Image.new("RGBA", st.size, (0, 0, 0, 0))
    if not room:
        sparks(ov, cam, s)
    else:
        splash(ov, cam, s)
    st.alpha_composite(ov)
    if not room:
        foreground(st, cam, s)
    if SMASH_T <= s < SMASH_T + 0.25 and not room:
        c = P(cam, WALL1_X, 180)
        glow_at(st, [c], 300 * cam.scale_at(np.array([WALL1_X, 180, 0])), (255, 255, 255), int(220 * (1 - (s - SMASH_T) / 0.25)), blur=0.5)
    im = st.resize((W, H), Image.LANCZOS)
    a = np.asarray(im.convert("RGB"), np.float32) * VIG
    if s >= S_LINE1 - 0.4:
        k = smooth(prog(s, S_LINE1 - 0.4, S_LINE1 + 0.2))
        a = a * (1 - k * 0.6 * (1 - TOPDARK))
    a = hq.bloom(np.clip(a, 0, 255).astype(np.uint8), 0.45, thr=175)
    im = Image.fromarray(a).convert("RGBA")
    dd = ImageDraw.Draw(im)
    if s < S_LINE1 - 0.5:
        for nm, ((hx, hy), g, col) in heads.items():
            if 0 < hx < W and 260 < hy < H:
                PW.spaced(dd, hx, hy - 40 - 42 * g, nm, font(BOLD, 30), col + (245,), 4)
    for j, (ln, col, t0) in enumerate((("GROWTH HURTS.", (240, 246, 255), S_LINE1), ("STAYING HURTS MORE.", (255, 200, 120), S_LINE2))):
        al = smooth(prog(s, t0, t0 + 0.35))
        if al > 0:
            PW.spaced(dd, W / 2, 300 + j * 100, ln, font(BOLD, 76), col + (int(255 * al),), 4)
    return im


def frame(t):
    a = np.asarray(frame_story(max(0.0, t - 1 / 120)).convert("RGB"), np.float32)
    b = np.asarray(frame_story(t + 1 / 120).convert("RGB"), np.float32)
    im = Image.fromarray(((a + b) / 2).astype(np.uint8)).convert("RGBA")
    return np.asarray(brand.tag(im).convert("RGB"))


def render(i):
    return frame(i / FPS).tobytes()


# ---------------------------------------------------------------- sound
MUSIC = "Undaunted.mp3"


def audio():
    n = int(DUR * SR)
    out = np.zeros((n, 2))
    put(out, track(MUSIC, 0.0, DUR), 0.0, 0.7, fin=0.3, fout=1.5)
    tt = np.arange(n) / SR

    def burst(at, dur, lo, hi, g, seed):
        mix_in(out, noise(dur, seed, lo=lo, hi=hi)[:int(dur * SR)] * env(int(dur * SR), 0.003, dur * 0.8), at, g, 0.0)
    burst(video_of(SMASH_T), 0.8, 40, 3000, 1.0, 1)
    mix_in(out, tone(50, 0.6, (1, 2), a=0.002, d=0.5), video_of(SMASH_T), 0.6, 0.0)
    for tj in (G_LEAP1, G_LEAP2, BOULDER_JUMP, CLIFF_LEAP):
        burst(video_of(tj + 0.15), 0.3, 400, 4000, 0.3, int(tj * 10))
    for tc in (G_CATCH, C_CATCH):
        burst(video_of(tc), 0.2, 200, 3000, 0.6, int(tc * 10) + 1)
    for i in range(3):
        te = PLAT_T0 + 0.3 + (i + 1) * HOP + 0.25
        burst(video_of(te), 0.6, 40, 3000, 0.8, 40 + i)
    burst(video_of(SLIP_T + 0.5), 0.4, 60, 1500, 0.7, 50)
    rain = noise(DUR, 60, lo=800, hi=7000)[:n]
    rain = np.pad(rain, (0, n - len(rain)))
    on = ((tt >= video_of(SLOPE_T0)) & (tt < video_of(TOP_T))) | (tt >= video_of(ROOM3))
    out += (rain * on * 0.06)[:, None]
    burst(video_of(WAVE), 1.4, 40, 2500, 1.0, 61)
    for t0, _, _ in LANDS:                                      # landing thuds
        mix_in(out, tone(62, 0.25, (1, 2), a=0.002, d=0.2), video_of(t0), 0.45, 0.0)
        burst(video_of(t0), 0.25, 60, 900, 0.35, int(t0 * 10) + 3)
    for t0, _, _ in GRIPS:                                      # sparks: a bright crackle
        burst(video_of(t0), 0.35, 2500, 9000, 0.25, int(t0 * 10) + 7)
    for n in range(3):                                          # the swinging block: whooshes as it passes
        at = G_DUCK + 0.3 + n * 0.85 - 0.15
        burst(video_of(at), 0.45, 150, 1800, 0.35, 80 + n)
    for k in range(4):
        at = video_of(ROOM3 + 0.5 + k * 0.7)
        burst(at, 0.8, 30, 900, 0.5, 70 + k)
    out *= np.clip((DUR - tt) / 1.2, 0.0, 1)[:, None]
    out /= max(1.0, np.abs(out).max() / 0.9)
    return out


def main():
    os.makedirs(os.path.join(HERE, "growth"), exist_ok=True)
    if "--stills" in sys.argv:
        ss = [0.5, 2.0, SMASH_T + 0.15, G_LEAP1 + 0.5, G_CATCH + 0.5, G_UP + 0.5, G_CLIMB0 + 1.5, G_DUCK + 0.3, G_BRIDGE0 + 0.5,
              ROOM1 + 0.5, SLOPE_T0 + 0.6, SLIP_T + 0.6, BOULDER_JUMP + 0.5, PLAT_T0 + 1.3, CLIFF_LEAP + 0.6, C_PULL + 0.5,
              C_JOY + 0.6, ROOM3 + 1.5, WAVE + 0.4, S_END - 0.3]
        ts = [float(a) for a in sys.argv[2:]] or [video_of(x) for x in ss]
        cols = 5
        rows = math.ceil(len(ts) / cols)
        tw, th = W // 4, H // 4
        sheet = Image.new("RGB", (tw * cols, th * rows))
        for j, t in enumerate(ts):
            sheet.paste(Image.fromarray(frame(t)).resize((tw, th), Image.LANCZOS), ((j % cols) * tw, (j // cols) * th))
        p = os.path.join(HERE, "growth", "stills.png")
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
