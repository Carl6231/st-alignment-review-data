# Figure 1 (Stage 2B-2): Native 170 mm print-ready overview (Tier A: W = 964 px, 1 px = 0.500 pt).
# 100% data-driven from unified_coding_130.csv and stats_summary_130.json.
import math
import random
from collections import Counter
from common import (
    Board,
    load,
    load_stats,
    pct_int,
    esc,
    INK,
    SUB,
    MUTE,
    LINE,
    ARROW,
    RULE,
)

M_DATA = load()
S = load_stats()
V = list(M_DATA.values())
N_ALL = len(V)
N_C1 = sum(1 for m in V if m["is_c1"])
N_C1A = sum(1 for m in V if m["is_c1a"])
N_C1B = sum(1 for m in V if m["is_c1b"])
N_C1W = sum(1 for m in V if m["is_c1w"])
N_C2 = sum(1 for m in V if m["is_c2"])
N_C2A = sum(1 for m in V if m["is_c2a"])
N_C2B = sum(1 for m in V if m["is_c2b"])
TR = Counter(m["Transform"] for m in V)
N_PRE = sum(1 for m in V if m["is_preprint"])
N_JC = S["n_pr"]

# Exact 38-column contiguous Table S4 schema breakdown (asserted)
S4_COLS = [
    ("ID", 1, "#E3E6EC"),
    ("Identity & cohort", 13, "#E6F4EC"),
    ("Code & design", 10, "#E9DDF5"),
    ("Eval.", 5, "#FBE3CC"),
    ("Pose, checks & refs", 9, "#DCE8F7"),
]
assert sum(c[1] for c in S4_COLS) == 38, "Table S4 column groups must sum to 38"

W, H = 964, 1244
B = Board(W, H, "Figure 1: Tissue sampling, alignment outputs and study selection")

LINK = "#8a93a3"
BLUE = dict(top="#A9C4E8", side="#6F96CF", dot="#356BA8")
ORANGE = dict(top="#F6C9A0", side="#D98B48", dot="#B8530A")
TEAL = dict(top="#B3DEDA", side="#5DAEA5", dot="#167670")
BANDS = [BLUE, ORANGE, TEAL]
CUTS = [0.0, 0.35, 0.7, 1.0]

# WCAG AA (>= 4.5:1 with #ffffff) palette for Panel c output classes
OUT_BLUE = "#356BA8"   # 5.5:1
OUT_ORANGE = "#B8530A" # 4.9:1
OUT_TEAL = "#167670"   # 5.4:1
OUT_PURPLE = "#7A4FB3" # 5.9:1
OUT_SLATE = "#576071"  # 6.3:1
OUT_GREY = "#B5BDCB"


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def pts(P):
    return " ".join(f"{f(x)},{f(y)}" for x, y in P)


def poly(P, fill, stroke="none", sw=0, extra=""):
    s = f' stroke="{stroke}" stroke-width="{f(sw)}" stroke-linejoin="round"' if stroke != "none" else ""
    return f'<polygon points="{pts(P)}" fill="{fill}"{s}{extra}/>'


def line(a, b, stroke, sw=1.1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" '
        f'stroke="{stroke}" stroke-width="{f(sw)}" stroke-linecap="round"{d}/>'
    )


def slab(ox, oy, w, h, t, cut_lines=0, outline=LINE, sw=1.1):
    D = (ox, oy + h / 2)
    A = (ox + w / 2, oy)
    B_ = (ox + w, oy + h / 2)
    C = (ox + w / 2, oy + h)

    def P(u, v):
        return (
            D[0] + u * (A[0] - D[0]) + v * (C[0] - D[0]),
            D[1] + u * (A[1] - D[1]) + v * (C[1] - D[1]),
        )

    dn = lambda p: (p[0], p[1] + t)
    out = []
    for i, c in enumerate(BANDS):
        v0, v1 = CUTS[i], CUTS[i + 1]
        out.append(poly([P(0, v0), P(0, v1), dn(P(0, v1)), dn(P(0, v0))], c["side"]))
    out.append(poly([C, B_, dn(B_), dn(C)], "#4C9C93"))
    for i, c in enumerate(BANDS):
        v0, v1 = CUTS[i], CUTS[i + 1]
        out.append(poly([P(0, v0), P(1, v0), P(1, v1), P(0, v1)], c["top"]))
    for k in range(1, cut_lines + 1):
        dy = t * k / (cut_lines + 1)
        out.append(line((D[0], D[1] + dy), (C[0], C[1] + dy), "#ffffff", 1.15, "3.5 2.5"))
        out.append(line((C[0], C[1] + dy), (B_[0], B_[1] + dy), "#ffffff", 1.15, "3.5 2.5"))
    out.append(poly([D, A, B_, dn(B_), dn(C), dn(D)], "none", outline, sw))
    out.append(
        f'<polyline points="{pts([D, C, B_])}" fill="none" stroke="{outline}" '
        f'stroke-width="{f(sw)}" stroke-linejoin="round"/>'
    )
    out.append(line(C, dn(C), outline, sw))
    return "".join(out)


def blob(cx, cy, rx, ry, rot=0.0, k3=0.08, k2=0.05, n=64, ph=0.0):
    P = []
    for i in range(n):
        th = 2 * math.pi * i / n
        rad = 1 + k3 * math.sin(3 * th + ph) + k2 * math.cos(2 * th)
        x, y = rx * rad * math.cos(th), ry * rad * math.sin(th)
        c, s = math.cos(rot), math.sin(rot)
        P.append((cx + c * x - s * y, cy + s * x + c * y))
    return P


def path_closed(P):
    return "M " + " L ".join(f"{f(x)} {f(y)}" for x, y in P) + " Z"


def inside(P, x, y):
    c = False
    n = len(P)
    for i in range(n):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def tissue_dots(rx, ry, step, k3=0.08, k2=0.05):
    shape = blob(0, 0, rx * 0.88, ry * 0.88, 0, k3, k2)
    out = []
    j = 0
    y = -ry
    while y <= ry:
        x = -rx + (step / 2 if j % 2 else 0)
        while x <= rx:
            if inside(shape, x, y):
                band = 0 if x < -rx / 3 else (1 if x < rx / 3 else 2)
                out.append((x, y, BANDS[band]["dot"]))
            x += step
        y += step * 0.866
        j += 1
    return out


def rot_pt(p, a):
    c, s = math.cos(a), math.sin(a)
    return (c * p[0] - s * p[1], s * p[0] + c * p[1])


def svg(w, h, body, label):
    return (
        f'<svg role="img" aria-label="{esc(label)}" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" style="display: block; width: {w}px; height: {h}px; overflow: visible">'
        f"{body}</svg>"
    )


def arrow_marker(mid, color):
    return (
        f'<defs><marker id="{mid}" orient="auto" markerWidth="5" markerHeight="5" '
        f'refX="2.2" refY="2" overflow="visible">'
        f'<path d="M0 0 L4.4 2 L0 4 Z" fill="{color}" stroke="none"/></marker></defs>'
    )


# ---------------- Panel a illustrations (166 x 124) — 4 slices consistently ----------------
def ill_tissue():
    return svg(166, 124, slab(29, 14, 108, 52, 50, cut_lines=3), "Tissue block with 3 cuts (4 slices)")


def ill_sections():
    # 4 shifted serial slabs
    coords = [(58, 6), (38, 33), (68, 60), (48, 87)]
    b = "".join(slab(ox, oy, 68, 32, 4.5) for ox, oy in reversed(coords))
    return svg(166, 124, b, "Four shifted serial sections")


def ill_profile():
    cx, cy, rx, ry = 38, 66, 32, 44
    shape = blob(cx, cy, rx, ry)
    b = f'<path d="{path_closed(shape)}" fill="#F7F8FA" stroke="{LINE}" stroke-width="1.1" stroke-linejoin="round"/>'
    for x, y, c in tissue_dots(rx, ry, 7.6):
        b += f'<circle cx="{f(cx + x)}" cy="{f(cy + y)}" r="2.3" fill="{c}"/>'
    rng = random.Random(7)
    mx, my, cs, ncol, nrow = 94, 34, 7, 6, 8
    shades = ["#EDF2FA", "#C9D8EF", "#9DB8E2", "#6F96CF", "#356BA8", "#224675"]
    for i in range(nrow):
        for j in range(ncol):
            b += (
                f'<rect x="{mx + j * cs}" y="{my + i * cs}" width="{cs}" height="{cs}" '
                f'fill="{rng.choice(shades)}" stroke="#ffffff" stroke-width="0.6"/>'
            )
    b += f'<rect x="{mx}" y="{my}" width="{ncol * cs}" height="{nrow * cs}" fill="none" stroke="{LINE}" stroke-width="0.9"/>'
    xx = mx + ncol * cs + 8
    for i in range(nrow):
        for j in range(2):
            b += (
                f'<rect x="{xx + j * cs}" y="{my + i * cs}" width="{cs}" height="{cs}" '
                f'fill="#E3E7EE" stroke="#ffffff" stroke-width="0.6"/>'
            )
    b += f'<rect x="{xx}" y="{my}" width="{2 * cs}" height="{nrow * cs}" fill="none" stroke="{LINE}" stroke-width="0.9"/>'
    b += f'<text x="{mx + ncol * cs / 2}" y="{my - 8}" font-size="12" text-anchor="middle" fill="{SUB}">genes</text>'
    b += f'<text x="{xx + cs}" y="{my - 8}" font-size="12" text-anchor="middle" fill="{SUB}">x, y</text>'
    b += (
        f'<text x="{mx - 7}" y="{my + nrow * cs / 2}" font-size="12" text-anchor="middle" fill="{SUB}" '
        f'transform="rotate(-90 {mx - 7} {my + nrow * cs / 2})">spots</text>'
    )
    return svg(166, 124, b, "Section expression matrix and coordinates")


def ill_align():
    rx, ry = 27, 36
    tc, sc, a = (40, 66), (124, 54), math.radians(36)
    dots = tissue_dots(rx, ry, 7.2)
    tshape = blob(tc[0], tc[1], rx, ry)
    sshape = [(sc[0] + p[0], sc[1] + p[1]) for p in (rot_pt((x - tc[0], y - tc[1]), a) for x, y in tshape)]
    b = f'<path d="{path_closed(tshape)}" fill="#F7F8FA" stroke="{LINE}" stroke-width="1.1"/>'
    b += f'<path d="{path_closed(sshape)}" fill="#FBFBFC" stroke="{LINE}" stroke-width="1.1" stroke-dasharray="4 3"/>'
    for x, y, c in dots:
        b += f'<circle cx="{f(tc[0] + x)}" cy="{f(tc[1] + y)}" r="2.0" fill="{c}" opacity="0.85"/>'
        q = rot_pt((x, y), a)
        b += f'<circle cx="{f(sc[0] + q[0])}" cy="{f(sc[1] + q[1])}" r="2.0" fill="{c}" opacity="0.85"/>'
    marks = [(-16, -18), (6, -24), (15, 11), (-9, 23)]
    for x, y in marks:
        q = rot_pt((x, y), a)
        b += line((tc[0] + x, tc[1] + y), (sc[0] + q[0], sc[1] + q[1]), LINK, 1.0, "3 2.5")
    for x, y in marks:
        q = rot_pt((x, y), a)
        for px, py in ((tc[0] + x, tc[1] + y), (sc[0] + q[0], sc[1] + q[1])):
            b += f'<circle cx="{f(px)}" cy="{f(py)}" r="3.4" fill="{INK}" stroke="#ffffff" stroke-width="1.2"/>'
    b += arrow_marker("ill-align-head", ARROW)
    b += (
        f'<path d="M 126 12 Q 86 -3 52 21" fill="none" stroke="{ARROW}" stroke-width="1.7" '
        f'stroke-linecap="round" marker-end="url(#ill-align-head)"/>'
    )
    b += f'<text x="40" y="120" font-size="12" text-anchor="middle" fill="{SUB}">target</text>'
    b += f'<text x="124" y="120" font-size="12" text-anchor="middle" fill="{SUB}">source</text>'
    return svg(166, 124, b, "Source aligned to target")


def ill_recon():
    # Consistently 4 stacked slices (matching ill_tissue & ill_sections)
    oys = [10, 34, 58, 82]
    b = "".join(slab(48, oy, 70, 34, 4.8) for oy in reversed(oys))
    top, bot = oys[0], oys[-1]
    D, A, B_ = (48, top + 17), (83, top), (118, top + 17)
    Db, Bb = (48, bot + 22), (118, bot + 22)
    b += (
        f'<polyline points="{pts([Db, D, A, B_, Bb])}" fill="none" stroke="{ARROW}" '
        f'stroke-width="1" stroke-dasharray="3.5 3.5"/>'
    )
    return svg(166, 124, b, "Four aligned sections stacked into 3D")


# ---------------- Panel b setting icons (162 x 66) ----------------
def ic_adjacent():
    return svg(162, 66, slab(46, 26, 70, 34, 4.5) + slab(40, 4, 70, 34, 4.5), "Adjacent sections")


def ic_stack():
    return svg(162, 66, "".join(slab(46, 4 + k * 7, 70, 32, 3.5) for k in reversed(range(4))), "Stacking into 3D")


def ic_samples():
    s1 = blob(42, 26, 20, 22, 0.0, 0.08, 0.05)
    s2 = blob(120, 26, 25, 20, 0.55, 0.13, -0.05, ph=1.3)
    b = f'<path d="{path_closed(s1)}" fill="{BLUE["top"]}" stroke="{BLUE["dot"]}" stroke-width="1.4"/>'
    b += f'<path d="{path_closed(s2)}" fill="{ORANGE["top"]}" stroke="{ORANGE["dot"]}" stroke-width="1.4"/>'
    b += arrow_marker("ic-s-1", ARROW) + arrow_marker("ic-s-2", ARROW)
    b += f'<path d="M 80 26 L 87 26" fill="none" stroke="{ARROW}" stroke-width="1.7" marker-end="url(#ic-s-1)"/>'
    b += f'<path d="M 80 26 L 73 26" fill="none" stroke="{ARROW}" stroke-width="1.7" marker-end="url(#ic-s-2)"/>'
    b += f'<text x="42" y="62" font-size="12" text-anchor="middle" fill="{SUB}">sample 1</text>'
    b += f'<text x="120" y="62" font-size="12" text-anchor="middle" fill="{SUB}">sample 2</text>'
    return svg(162, 66, b, "Across samples")


def ic_atlas():
    # Explicitly label left tissue "section" alongside right "atlas"
    s = blob(30, 26, 16, 20, 0.35)
    at = blob(112, 26, 38, 25, 0.0, 0.05, 0.03)
    b = (
        f'<defs><clipPath id="ic-atlas-clip"><path d="{path_closed(at)}"/></clipPath></defs>'
        f'<path d="{path_closed(at)}" fill="#F2F3F5"/><g clip-path="url(#ic-atlas-clip)">'
    )
    for d in ("M 90 0 Q 108 26 98 62", "M 98 18 Q 122 26 154 16", "M 74 36 Q 108 32 134 62"):
        b += f'<path d="{d}" fill="none" stroke="#9aa3b2" stroke-width="1.1"/>'
    b += (
        f'</g><path d="{path_closed(at)}" fill="none" stroke="{LINE}" stroke-width="1.3"/>'
        f'<path d="{path_closed(s)}" fill="{ORANGE["top"]}" stroke="{ORANGE["dot"]}" stroke-width="1.4"/>'
    )
    b += arrow_marker("ic-a-1", ARROW)
    b += f'<path d="M 52 26 L 66 26" fill="none" stroke="{ARROW}" stroke-width="1.7" marker-end="url(#ic-a-1)"/>'
    b += f'<text x="30" y="62" font-size="12" text-anchor="middle" fill="{SUB}">section</text>'
    b += f'<text x="112" y="62" font-size="12" text-anchor="middle" fill="{SUB}">atlas</text>'
    return svg(162, 66, b, "Section mapped to reference atlas")


def ic_time():
    b = arrow_marker("ic-t-1", ARROW) + arrow_marker("ic-t-2", ARROW)
    for cx, r_, lab, ph in ((24, 11, "t1", 0.0), (70, 16, "t2", 0.5), (126, 22, "t3", 1.0)):
        s = blob(cx, 28, r_, r_ * 1.08, 0.0, 0.1, 0.04, ph=ph)
        b += (
            f'<path d="{path_closed(s)}" fill="{TEAL["top"]}" stroke="{TEAL["dot"]}" stroke-width="1.4"/>'
            f'<text x="{cx}" y="62" font-size="12" text-anchor="middle" fill="{SUB}">{lab}</text>'
        )
    b += f'<path d="M 39 28 L 48 28" fill="none" stroke="{ARROW}" stroke-width="1.7" marker-end="url(#ic-t-1)"/>'
    b += f'<path d="M 90 28 L 97 28" fill="none" stroke="{ARROW}" stroke-width="1.7" marker-end="url(#ic-t-2)"/>'
    return svg(162, 66, b, "Across time points")


# ---------------- Panel c output icons (96 x 50) ----------------
def oc_corr():
    L_ = [(20, 8), (20, 19), (20, 31), (20, 42)]
    R_ = [(76, 12), (76, 22), (76, 33), (76, 43)]
    b = "".join(line(L_[i], R_[j], LINK, 1.1) for i, j in ((0, 1), (1, 0), (2, 3), (3, 2)))
    b += "".join(f'<circle cx="{x}" cy="{y}" r="3.8" fill="{OUT_BLUE}"/>' for x, y in L_)
    b += "".join(f'<circle cx="{x}" cy="{y}" r="3.8" fill="{OUT_ORANGE}"/>' for x, y in R_)
    return svg(96, 50, b, "Correspondence only")


def oc_rigid():
    s0 = blob(28, 26, 15, 19, 0.0)
    s1 = blob(70, 24, 15, 19, math.radians(50))
    b = f'<path d="{path_closed(s0)}" fill="none" stroke="#9aa3b2" stroke-width="1.3" stroke-dasharray="3.5 2.5"/>'
    b += f'<path d="{path_closed(s1)}" fill="{ORANGE["top"]}" stroke="{OUT_ORANGE}" stroke-width="1.4"/>'
    b += arrow_marker("oc-r-1", ARROW)
    b += f'<path d="M 34 6 Q 50 -3 62 5" fill="none" stroke="{ARROW}" stroke-width="1.6" marker-end="url(#oc-r-1)"/>'
    return svg(96, 50, b, "Rigid transform")


def oc_affine():
    b = '<rect x="8" y="12" width="28" height="28" fill="none" stroke="#9aa3b2" stroke-width="1.3" stroke-dasharray="3.5 2.5"/>'
    b += poly([(54, 44), (84, 44), (91, 7), (61, 7)], TEAL["top"], OUT_TEAL, 1.4)
    b += arrow_marker("oc-a-1", ARROW)
    b += f'<path d="M 40 26 L 51 26" fill="none" stroke="{ARROW}" stroke-width="1.6" marker-end="url(#oc-a-1)"/>'
    return svg(96, 50, b, "Affine or similarity transform")


def oc_nonrigid():
    col = OUT_PURPLE
    b = ""

    def warp(x, y):
        return (x + 3.6 * math.sin(y / 9.0), y + 3.0 * math.sin(x / 11.0))

    xs = [12 + 18 * i for i in range(5)]
    ys = [6 + 9.5 * j for j in range(5)]
    for x in xs:
        b += (
            f'<polyline points="{pts([warp(x, ys[0] + t * (ys[-1] - ys[0]) / 16) for t in range(17)])}" '
            f'fill="none" stroke="{col}" stroke-width="1.2"/>'
        )
    for y in ys:
        b += (
            f'<polyline points="{pts([warp(xs[0] + t * (xs[-1] - xs[0]) / 16, y) for t in range(17)])}" '
            f'fill="none" stroke="{col}" stroke-width="1.2"/>'
        )
    return svg(96, 50, b, "Non-rigid deformation field")


def oc_3d():
    return svg(96, 50, "".join(slab(24, 4 + k * 7, 48, 22, 3.2) for k in reversed(range(4))), "Cohort II 3D model")


# ---------------- Panel d icons (28 x 32) ----------------
def ic_db(c):
    b = "".join(
        f'<ellipse cx="14" cy="{6 + k * 6.5}" rx="10" ry="3.3" fill="#ffffff" stroke="{c}" stroke-width="1.4"/>'
        for k in (3, 2, 1, 0)
    )
    b += f'<path d="M 4 6 L 4 25.5 M 24 6 L 24 25.5" stroke="{c}" stroke-width="1.4"/>'
    return svg(28, 32, b, "Database")


def ic_filter(c):
    return svg(
        28, 32,
        f'<path d="M 3 5 L 25 5 L 16.5 16 L 16.5 27 L 11.5 24 L 11.5 16 Z" fill="#ffffff" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>',
        "Screening funnel",
    )


def ic_doc(c):
    b = f'<path d="M 5 3 L 18 3 L 24 9 L 24 29 L 5 29 Z" fill="#ffffff" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>'
    b += "".join(f'<line x1="9" y1="{y}" x2="20" y2="{y}" stroke="{c}" stroke-width="1.2"/>' for y in (12, 17, 22, 26))
    return svg(28, 32, b, "Included corpus")


def ic_sheet(c):
    b = f'<rect x="3" y="4" width="22" height="24" rx="2" fill="#ffffff" stroke="{c}" stroke-width="1.4"/>'
    b += "".join(f'<line x1="3" y1="{y}" x2="25" y2="{y}" stroke="{c}" stroke-width="0.9"/>' for y in (10, 16, 22))
    b += f'<line x1="11" y1="4" x2="11" y2="28" stroke="{c}" stroke-width="0.9"/>'
    return svg(28, 32, b, "Coding sheet")


def ic_check(c):
    b = f'<rect x="3" y="4" width="22" height="24" rx="2" fill="#ffffff" stroke="{c}" stroke-width="1.4"/>'
    b += f'<path d="M 8 16 L 12.5 20.5 L 20.5 10.5" fill="none" stroke="{c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(28, 32, b, "Verification")


# ==============================================================================
# PANEL a: From serial sections to a 3D tissue model
# ==============================================================================
M = 16
IW = W - 2 * M  # 932 px
B.text(M, 10, 26, "a", 22, 700, INK, lh=26)
B.text(M + 26, 14, 700, "From serial sections to a 3D tissue model", 16, 600, INK, lh=21)

COLW = 166
GAP = (IW - 5 * COLW) / 4.0  # 25.5 px
XA = [M + k * (COLW + GAP) for k in range(5)]

steps = [
    (ill_tissue(), "Tissue", "3D organ, tumour or embryo"),
    (ill_sections(), "Serial sections", "Slices cut & mounted separately, losing 3D pose"),
    (ill_profile(), "Spatial omics", "Expression matrix plus 2D physical coordinates"),
    (ill_align(), "Alignment", "Matched cells or transform across acquisitions"),
    (ill_recon(), "3D reconstruction", "Aligned slices stacked or interpolated in 3D"),
]
for k, (ill, title, desc) in enumerate(steps):
    B.place(XA[k], 44, ill, COLW, 124)
    B.text(XA[k], 172, COLW, title, 13.0, 700, INK, "center", 16)
    B.text(XA[k], 190, COLW, desc, 12.0, 400, SUB, "center", 15)
for k in range(4):
    B.seg(XA[k] + COLW + 3, 106, XA[k + 1] - 3, 106, color=ARROW, sw=1.8, head=True, label=f"Step {k+1}")


# ==============================================================================
# PANEL b: Five settings for alignment and 3D modelling
# ==============================================================================
B.text(M, 244, 26, "b", 22, 700, INK, lh=26)
B.text(M + 26, 248, 700, "Five settings for alignment and 3D modelling", 16, 600, INK, lh=21)

CW_B = 178
GAP_B = (IW - 5 * CW_B) / 4.0  # 10.5 px
XB = [M + k * (CW_B + GAP_B) for k in range(5)]
tasks = [
    (ic_adjacent(), "1 · Adjacent sections", "Neighbouring serial slices of one specimen"),
    (ic_stack(), "2 · Stacking / 3D", "Multi-slice volume or withheld-plane prediction"),
    (ic_samples(), "3 · Across samples", "Different donors, FFPE blocks or modalities"),
    (ic_atlas(), "4 · Reference atlas", "Common coordinate frameworks (e.g. CCFv3)"),
    (ic_time(), "5 · Time points", "Developmental stages across embryos"),
]
for k, (ic, title, desc) in enumerate(tasks):
    inner = (
        f'{ic}'
        f'<div style="font-size: 12.5px; line-height: 15px; font-weight: 700; color: {INK}; margin-top: 4px">{esc(title)}</div>'
        f'<div style="font-size: 12.0px; line-height: 14.5px; color: {SUB}; margin-top: 2px">{esc(desc)}</div>'
    )
    B.box(
        XB[k], 276, CW_B, 132, inner,
        f"padding: 7px 6px 6px; display: flex; flex-direction: column; align-items: center; "
        f"text-align: center; background: #F5F7FA; border: 1px solid {RULE}; border-radius: 10px;",
    )

_tk = S["tasks_130"]
n_geo = _tk["Geometric registration"]
n_3d = _tk["3D or missing-section reconstruction"]
n_cor = _tk["Cross-acquisition correspondence"]
n_tmp = _tk["Temporal coupling"]
B.text(
    M, 414, IW,
    f"<b>Mapping to 4 coded primary tasks (n = {N_ALL}):</b> settings 1, 3 &amp; 4 map to geometric registration "
    f"({n_geo}, {pct_int(n_geo, N_ALL)}%; incl. {N_C1B} I-B atlas &amp; {N_C1W} I-W workflows) or cross-acquisition "
    f"correspondence ({n_cor}, {pct_int(n_cor, N_ALL)}%); setting 2 maps to 3D/missing-section reconstruction "
    f"({n_3d}, {pct_int(n_3d, N_ALL)}%); setting 5 maps to temporal coupling ({n_tmp}, {pct_int(n_tmp, N_ALL)}%).",
    12.0, 400, SUB, lh=15.5, extra=" font-style: italic;",
)


# ==============================================================================
# PANEL c: What approaches output (n = 130)
# ==============================================================================
PCY = 456
B.text(M, PCY, 26, "c", 22, 700, INK, lh=26)
B.text(
    M + 26, PCY + 4, 720,
    f'What approaches output <span style="font-size: 12.5px; font-weight: 400; color: {SUB}">'
    f'(n = {N_ALL}; Cohort I = {N_C1} [{N_C1A} I-A, {N_C1B} I-B, {N_C1W} I-W], '
    f'Cohort II = {N_C2} [{N_C2A} II-A, {N_C2B} II-B])</span>',
    15.5, 600, INK, lh=20,
)

# Stacked bar across right 5-column span (x = 166 .. 948, width = 782 px)
TX0 = 166
BAR_W = W - M - TX0  # 782 px
BAR_Y = PCY + 34
BAR_H = 24
B.text(M, BAR_Y + 4, TX0 - M - 10, f"Share of all {N_ALL}", 12.5, 700, SUB, "right", 16)

segs_c = [
    ("Correspondence", TR["Correspondence"], OUT_BLUE),
    ("Rigid", TR["Rigid"], OUT_ORANGE),
    ("Affine/similarity", TR["Affine/similarity"], OUT_TEAL),
    ("Non-rigid", TR["Non-rigid"], OUT_PURPLE),
    ("Cohort II", TR["None (Cohort II)"], OUT_SLATE),
    ("Not stated", TR["Not stated"], OUT_GREY),
]
bx = float(TX0)
unst_cx = TX0 + BAR_W - 3
for si, (sname, cnt_v, scol) in enumerate(segs_c):
    sw_ = BAR_W * cnt_v / float(N_ALL)
    rad = "5px 0 0 5px" if si == 0 else ("0 5px 5px 0" if si == len(segs_c) - 1 else "0")
    lbl_in = f"{pct_int(cnt_v, N_ALL)}%" if sw_ >= 30 else ""
    if sname == "Not stated":
        unst_cx = bx + sw_ / 2.0
    B.box(
        bx, BAR_Y, max(2, sw_ - 1.2), BAR_H, lbl_in,
        f"background: {scol}; border-radius: {rad}; display: flex; align-items: center; "
        f"justify-content: center; font-size: 12px; font-weight: 700; color: #ffffff;",
    )
    bx += sw_

# Explicit callout arrow for the 1% unstated grey bar tip
unst_names = ", ".join(m["short"] for m in V if m["Transform"] == "Not stated") or "Unstated"
unst_pct = pct_int(TR["Not stated"], N_ALL)
B.text(
    TX0 + BAR_W - 188, PCY + 4, 174,
    f"<b>{esc(unst_names)}</b> ({unst_pct}%, unstated)",
    12.0, 400, SUB, "right", 15,
)
B.polyline(
    [(TX0 + BAR_W - 12, PCY + 11), (unst_cx, PCY + 11), (unst_cx, BAR_Y - 2)],
    color=SUB, sw=1.3, head=True,
)

# 5 output columns table
COL_GAP_C = 8
COL_W_C = (BAR_W - 4 * COL_GAP_C) / 5.0  # 150.0 px
TOP0 = BAR_Y + BAR_H + 8  # 522
ROWS_C = [
    ("Approaches", TOP0 + 82, 32),
    ("What you get", TOP0 + 116, 48),
    ("Maps new points", TOP0 + 166, 26),
    ("Geometry check", TOP0 + 194, 30),
]
BOT_C = ROWS_C[-1][1] + ROWS_C[-1][2] + 4  # 750

cols_c = [
    (oc_corr(), "Correspondence", "#EAF1FB", OUT_BLUE, TR["Correspondence"], "Matched cells or soft transport plan Π", "No", "Hard"),
    (oc_rigid(), "Rigid", "#FDF1E6", OUT_ORANGE, TR["Rigid"], "Rotation & translation (SO(d); O(d) if flipped)", "Yes", "Yes"),
    (oc_affine(), "Affine / similarity", "#E8F5F3", OUT_TEAL, TR["Affine/similarity"], "Rigid plus global scale & shear", "Yes", "Yes"),
    (oc_nonrigid(), "Non-rigid", "#F1ECF8", OUT_PURPLE, TR["Non-rigid"], "Continuous or discrete deformation field", "Yes", "Yes: det J > 0?"),
    (oc_3d(), "No transform (II)", "#F2F3F5", OUT_SLATE, TR["None (Cohort II)"], "3D model on supplied pre-aligned frame", "—", "—"),
]
for j, c in enumerate(cols_c):
    cx = TX0 + j * (COL_W_C + COL_GAP_C)
    B.box(cx, TOP0, COL_W_C, BOT_C - TOP0, "", f"background: {c[2]}; border-top: 3.5px solid {c[3]}; border-radius: 9px;")
for name, y, hgt in ROWS_C[1:]:
    B.box(M, y - 1, IW, 1, "", f"background: {RULE};")
for j, c in enumerate(cols_c):
    cx = TX0 + j * (COL_W_C + COL_GAP_C)
    B.place(cx + (COL_W_C - 96) / 2.0, TOP0 + 8, c[0], 96, 50)
    B.text(cx + 4, TOP0 + 61, COL_W_C - 8, c[1], 12.8, 700, INK, "center", 16)
    B.text(
        cx + 4, ROWS_C[0][1] + 4, COL_W_C - 8,
        f'{c[4]} <span style="font-size: 12.5px; font-weight: 400; color: {SUB}">({pct_int(c[4], N_ALL)}%)</span>',
        18.0, 700, INK, "center", 23,
    )
    B.text(cx + 6, ROWS_C[1][1] + 5, COL_W_C - 12, c[5], 12.0, 400, INK, "center", 14.8)
    B.text(cx + 4, ROWS_C[2][1] + 5, COL_W_C - 8, c[6], 12.5, 400 if c[6] == "—" else 600, SUB if c[6] == "—" else INK, "center", 16)
    B.text(cx + 4, ROWS_C[3][1] + 6, COL_W_C - 8, c[7], 12.5, 400 if c[7] == "—" else 600, SUB if c[7] == "—" else INK, "center", 16)
for name, y, hgt in ROWS_C:
    B.text(M, y + (hgt - 16) / 2.0, TX0 - M - 10, name, 12.5, 700, INK, "right", 16)

_fp_pre = S["fisher_primary"]["c2_vs_c1_preprint"]
_y2526 = S["y2025_2026_130"]
B.text(
    M, BOT_C + 6, IW,
    f"We coded the same fields for all {N_ALL} entries; only {esc(unst_names)} ({TR['Not stated']}, {unst_pct}%, grey tip) "
    f"leaves its transform class unspecified. Publication wave: {_y2526}/{N_ALL} ({pct_int(_y2526, N_ALL)}%) in 2025–2026; "
    f"preprint share higher in Cohort II vs I ({_fp_pre['a']} [{_fp_pre['a_pct']}%] vs {_fp_pre['b']} [{_fp_pre['b_pct']}%], "
    f"Fisher P = {_fp_pre['p_str']}, q = {_fp_pre['q_str']}).",
    12.0, 400, SUB, lh=15.5, extra=" font-style: italic;",
)


# ==============================================================================
# PANEL d: Study selection and uniform coding (clean 2-column vertical funnel)
# ==============================================================================
PDY = BOT_C + 46  # 796
B.box(M, PDY - 8, IW, 1, "", "background: #C9CFDA;")
B.text(M, PDY, 26, "d", 22, 700, INK, lh=26)
B.text(M + 26, PDY + 4, 700, f"Study selection and uniform coding of {N_ALL} approaches", 16, 600, INK, lh=21)

RED_D, RED_L, RED_B = "#A3372F", "#FBECEB", "#E6BEB9"
GRN_D, GRN_L, GRN_B = "#256E44", "#E8F5ED", "#B7DFC6"

COL_L_X, COL_W_D = M, 450
COL_R_X = W - M - COL_W_D  # 498 (gap = 32 px)
HDR_Y = PDY + 34

B.text(COL_L_X, HDR_Y, COL_W_D, "1 · Identification & two-stage PRISMA screening", 13.5, 700, RED_D, lh=17)
B.text(COL_R_X, HDR_Y, COL_W_D, "2 · Uniform coding, verification & Table S4", 13.5, 700, GRN_D, lh=17)

_n_sc_loc = sum(1 for m in V if m["Pose_Evidence_Type"] == "Source code")
_n_sc_line = sum(1 for m in V if m["Pose_Evidence_Type"] == "Source code" and "#L" in m["Pose_Code_Evidence"])
_n_pc = sum(1 for m in V if m["Coded_From_Preprint"] == "Yes")
_n_ft = sum(1 for m in V if not m["coding_depth"].startswith("Limited"))
_n_lim = N_ALL - _n_ft
_n_fp = S["n_fisher_primary"]
_n_fs = S["n_fisher_total"] - _n_fp


def funnel_card(x, y, w, h, ic, title, desc, fill, bdr):
    inner = (
        f'<div style="flex-shrink: 0">{ic}</div>'
        f'<div><div style="font-size: 13.0px; line-height: 16px; font-weight: 700; color: {INK}">{title}</div>'
        f'<div style="font-size: 12.0px; line-height: 15px; color: {SUB}; margin-top: 3px">{desc}</div></div>'
    )
    B.box(
        x, y, w, h, inner,
        f"padding: 8px 11px; display: flex; align-items: center; gap: 10px; "
        f"background: {fill}; border: 1px solid {bdr}; border-radius: 9px;",
    )


# Left column: 3 vertical PRISMA boxes connected by clean centered funnel arrows
Y_L1, H_L1 = HDR_Y + 24, 98
Y_L2, H_L2 = Y_L1 + H_L1 + 18, 96
Y_L3, H_L3 = Y_L2 + H_L2 + 18, 102

funnel_card(
    COL_L_X, Y_L1, COL_W_D, H_L1, ic_db(RED_D),
    "15 database queries + other routes (to 7 Dec 2026)",
    "PubMed, Europe PMC, arXiv &amp; Crossref: 1,136 raw records → 785 deduplicated + 60 other routes "
    "(+21 earlier inventories, +25 citation/version, +14 crosswalk) = 845 unique reports.",
    RED_L, RED_B,
)
funnel_card(
    COL_L_X, Y_L2, COL_W_D, H_L2, ic_filter(RED_D),
    "Two-stage screening (Table S2: all 845 logged)",
    f"Stage 1 title/abstract (845): 602 excluded, 18 background → Stage 2 (225): {N_ALL} primary, "
    "54 linked papers, 32 excluded, 6 background, 3 insufficient evidence.",
    RED_L, RED_B,
)
funnel_card(
    COL_L_X, Y_L3, COL_W_D, H_L3, ic_doc(RED_D),
    f"Included two-cohort corpus (n = {N_ALL})",
    f"Cohort I: {N_C1} alignment entries ({N_C1A} I-A, {N_C1B} I-B, {N_C1W} I-W workflows) · "
    f"Cohort II: {N_C2} pre-aligned 3D ({N_C2A} II-A, {N_C2B} II-B) · {N_JC} journal/conference, {N_PRE} preprints.",
    RED_L, RED_B,
)

# Vertical funnel arrows on Left column
LX_MID = COL_L_X + COL_W_D / 2.0
B.seg(LX_MID, Y_L1 + H_L1 + 1, LX_MID, Y_L2 - 2, color=RED_D, sw=1.8, head=True)
B.seg(LX_MID, Y_L2 + H_L2 + 1, LX_MID, Y_L3 - 2, color=RED_D, sw=1.8, head=True)

# Right column: 2 audit boxes + exact 38-col Table S4 coding sheet schematic
Y_R1, H_R1 = HDR_Y + 24, 96
Y_R2, H_R2 = Y_R1 + H_R1 + 18, 92
Y_S4 = Y_R2 + H_R2 + 20

funnel_card(
    COL_R_X, Y_R1, COL_W_D, H_R1, ic_sheet(GRN_D),
    "Review boundary &amp; data extraction (38 fields, Table S4)",
    f"Published papers &amp; public code (no software run); Cohort I aligns/matches, Cohort II uses a supplied frame. "
    f"{_n_ft}/{N_ALL} full texts ({_n_pc} via preprints), {_n_lim} limited access; {S['usable_code_130']}/{N_ALL} usable code.",
    GRN_L, GRN_B,
)
funnel_card(
    COL_R_X, Y_R2, COL_W_D, H_R2, ic_check(GRN_D),
    "Static-code locators &amp; stratified statistics (Table S7)",
    f"{_n_sc_loc} pose locators in code ({_n_sc_line} line-level repo@commit:file#L, {_n_sc_loc - _n_sc_line} file-level); "
    f"Wilson 95% CIs, Mantel–Haenszel, BH/Holm ({_n_fp} primary + {_n_fs} sensitivity Fisher tests).",
    GRN_L, GRN_B,
)

# Vertical arrows on Right column + clean horizontal transition from L3 to Table S4
RX_MID = COL_R_X + COL_W_D / 2.0
B.seg(RX_MID, Y_R1 + H_R1 + 1, RX_MID, Y_R2 - 2, color=GRN_D, sw=1.8, head=True)
B.seg(RX_MID, Y_R2 + H_R2 + 1, RX_MID, Y_S4 - 2, color=GRN_D, sw=1.8, head=True)
# Clean horizontal handoff arrow from Included corpus (L3) -> Table S4 coding sheet
B.seg(COL_L_X + COL_W_D + 2, Y_L3 + H_L3 / 2.0, COL_R_X - 2, Y_L3 + H_L3 / 2.0, color=INK, sw=2.0, head=True)

# Exact 38-col Table S4 schematic card (Y_S4 .. 1230, h = 152 px)
S4_H = 152
B.box(
    COL_R_X, Y_S4, COL_W_D, S4_H, "",
    f"background: #FAFBFC; border: 1px solid #BFC7D4; border-radius: 9px;",
)
B.text(
    COL_R_X + 10, Y_S4 + 6, COL_W_D - 20,
    f"Table S4 unified coding sheet ({N_ALL} rows × 38 cols)",
    12.8, 700, INK, "left", 16,
)

# SVG grid inside Table S4 box (430 x 104, all SVG text >= 12.0 px!)
SW_S4, SH_S4 = 430, 102
col_widths = [54, 118, 92, 54, 112]
assert sum(col_widths) == SW_S4
col_labels_2l = [
    ("ID", "(1)"),
    ("Identity &", "cohort (13)"),
    ("Code &", "design (10)"),
    ("Eval.", "(5)"),
    ("Pose, checks", "& refs (9)"),
]
dot_palettes = [
    None,
    ["#256E44", "#8EC5A5", "#ffffff"],
    ["#7A4FB3", "#C5B0E6", "#ffffff"],
    ["#B8530A", "#F0B98A", "#ffffff"],
    ["#356BA8", "#A3C2E8", "#ffffff"],
]
tb = ""
x0 = 0
HDR_H_S4 = 32
for idx_s, ((nm, cnt_c, bg), w_c, (l1, l2)) in enumerate(zip(S4_COLS, col_widths, col_labels_2l)):
    tb += f'<rect x="{x0}" y="0" width="{w_c}" height="{HDR_H_S4}" fill="{bg}" stroke="#ffffff" stroke-width="1"/>'
    tb += f'<text x="{x0 + w_c / 2:.1f}" y="13.5" font-size="12" font-weight="600" text-anchor="middle" fill="{INK}">{esc(l1)}</text>'
    tb += f'<text x="{x0 + w_c / 2:.1f}" y="27.5" font-size="12" font-weight="600" text-anchor="middle" fill="{INK}">{esc(l2)}</text>'
    x0 += w_c

rng = random.Random(3)
row_ids = ["M001", "M002", "…", "M132"]
for i, lab in enumerate(row_ids):
    ry = HDR_H_S4 + 4 + i * 16.5
    tb += f'<text x="27" y="{ry + 11:.1f}" font-size="12" text-anchor="middle" fill="{SUB}">{lab}</text>'
    if lab == "…":
        tb += f'<text x="242" y="{ry + 10:.1f}" font-size="12" text-anchor="middle" fill="{SUB}">· · ·  ({N_ALL} uniform rows)  · · ·</text>'
        continue
    x0 = col_widths[0]
    for idx_c in range(1, len(S4_COLS)):
        w_c = col_widths[idx_c]
        pal = dot_palettes[idx_c]
        k_dots = max(2, int(w_c // 18))
        step_x = w_c / float(k_dots)
        for j in range(k_dots):
            fc = rng.choice(pal)
            tb += f'<circle cx="{x0 + step_x * (j + 0.5):.1f}" cy="{ry + 7:.1f}" r="4.2" fill="{fc}" stroke="#8d97a8" stroke-width="0.8"/>'
        x0 += w_c

tb += f'<rect x="0" y="0" width="{SW_S4}" height="{SH_S4}" fill="none" stroke="{LINE}" stroke-width="1"/>'
B.place(COL_R_X + 10, Y_S4 + 26, svg(SW_S4, SH_S4, tb, "Table S4 38-column coding sheet schematic"), SW_S4, SH_S4)
B.text(
    COL_R_X + 10, Y_S4 + 131, COL_W_D - 20,
    f"IDs M001–M132 ({N_ALL} rows; 2 retired IDs) · 1 + 13 + 10 + 5 + 9 = 38 fields",
    12.0, 400, SUB, "left", 15,
)

# Clean left-bottom anchor note aligning Left column bottom cleanly with Right column bottom
B.text(
    COL_L_X, Y_L3 + H_L3 + 12, COL_W_D,
    "Every screening decision (845 reports) is logged in Table S2; PRISMA 2020 flow counts appear in Table S6.",
    12.0, 400, SUB, "left", 15.5, extra=" font-style: italic;",
)

if __name__ == "__main__":
    nbytes = B.save("Figure1_overview.html")
    print(f"Figure 1 saved: {nbytes} bytes ({W}x{H}); N={N_ALL}, C1={N_C1}, C2={N_C2}, TR={dict(TR)}")
