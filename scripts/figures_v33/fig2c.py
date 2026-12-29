# Figure 2 (Stage 2B-2): Native 170 mm print-ready layout (Tier A: W = 964 px, 1 px = 0.500 pt).
# Clean 2-row composition: Row 1 (Panel a left | Panel b + c stacked right); Row 2 (full-width Panel d).
# 100% data-driven from unified_coding_130.csv and stats_summary_130.json.
import math
import random
from collections import Counter
from common import (
    Board,
    CLASS,
    COHORT_C1_GREY,
    COHORT_C2_GREY,
    load,
    load_stats,
    pct_int,
    tw,
    esc,
    INK,
    SUB,
    LINE,
    ARROW,
    RULE,
)

M_DATA = load()
S = load_stats()
V = list(M_DATA.values())
N = len(V)
C1 = [m for m in V if m["is_c1"]]
C2 = [m for m in V if m["is_c2"]]
assert len(C1) + len(C2) == N

NAVY = "#3E4C5E"
DOT = "#4B5567"
OUT = "#475569"
CARD_BDR = "#CFD6E2"
CARD_BG = "#FAFBFC"
SAL = ["#F8DCD5", "#F2BFB3", "#EAA091", "#E0806F", "#D2624F", "#C24A38"]
BLU_F, BLU_L = "#CFE2F4", "#86AED8"
LAV = ["#ECE6F5", "#D9CCEC", "#C4B0E0", "#AD93D2", "#9478C2"]
DASH = "#2F6DB5"
CL = ["#2E8B57", "#C8382D", "#C48A14", "#2F6DB5"]
BOXF, BOXB = "#F3F5F9", "#CFD6E2"

# High-contrast semantic colors (>= 4.8:1 against white)
ORANGE_AA = "#A65E00"  # 5.05:1 against white
RED_DARK = "#C8382D"
RED_MED = "#E27A72"
RED_PALE = "#F5C4C0"

W, H = 964, 938
B = Board(W, H, "Figure 2: Spatial inputs, default assumptions and spatial-scale validation")


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def svg_el(w, h, body, label):
    return (
        f'<svg role="img" aria-label="{esc(label)}" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" style="display: block; width: {w}px; height: {h}px; overflow: visible">'
        f"{body}</svg>"
    )


def grid(x, y, nc, nr, cs, pal, seed, stroke="#ffffff"):
    rng = random.Random(seed)
    b = ""
    for i in range(nr):
        for j in range(nc):
            b += (
                f'<rect x="{f(x + j * cs)}" y="{f(y + i * cs)}" width="{cs}" height="{cs}" '
                f'fill="{rng.choice(pal)}" stroke="{stroke}" stroke-width="0.7"/>'
            )
    return b


def dots_in_rect(x, y, w, h, n, seed, r_=2.2, col=DOT, pad=4.5):
    rng = random.Random(seed)
    b = ""
    P = []
    tries = 0
    while len(P) < n and tries < 2000:
        tries += 1
        px = x + pad + rng.random() * max(1, w - 2 * pad)
        py = y + pad + rng.random() * max(1, h - 2 * pad)
        if all((px - a) ** 2 + (py - c) ** 2 > (2.5 * r_) ** 2 for a, c in P):
            P.append((px, py))
    for px, py in P:
        b += f'<circle cx="{f(px)}" cy="{f(py)}" r="{r_}" fill="{col}"/>'
    return b, P


def rot_pts(P, cx, cy, a):
    c, s = math.cos(a), math.sin(a)
    return [(cx + c * (x - cx) - s * (y - cy), cy + s * (x - cx) + c * (y - cy)) for x, y in P]


def rect_rot(x, y, w, h, a, stroke=OUT, fill="#ffffff", sw=1.2, dash=None):
    cx, cy = x + w / 2.0, y + h / 2.0
    P = rot_pts([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], cx, cy, a)
    d = " ".join(f"{f(px)},{f(py)}" for px, py in P)
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds}/>'


def marker(mid, color):
    return (
        f'<defs><marker id="{mid}" orient="auto" markerWidth="5" markerHeight="5" '
        f'refX="2.5" refY="2" overflow="visible">'
        f'<path d="M0 0 L4.5 2 L0 4 Z" fill="{color}" stroke="none"/></marker></defs>'
    )


def slab_mini(ox, oy, w, h, sk, seed, cols):
    P = [(ox + sk, oy), (ox + w + sk, oy), (ox + w, oy + h), (ox, oy + h)]
    b = f'<polygon points="{" ".join(f"{f(x)},{f(y)}" for x, y in P)}" fill="#ffffff" stroke="{OUT}" stroke-width="1.0"/>'
    rng = random.Random(seed)
    for i in range(3):
        for j in range(7):
            u, v = (j + 0.6) / 7.4, (i + 0.6) / 3.4
            x = ox + sk * (1 - v) + u * w
            y = oy + v * h
            c = cols[min(len(cols) - 1, int(u * len(cols) + (rng.random() - 0.5) * 0.5))]
            b += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.8" fill="{c}"/>'
    return b


M = 16
IW = W - 2 * M  # 932 px
PA_X, PA_W = M, 486
PR_X, PR_W = PA_X + PA_W + 16, IW - PA_W - 16  # x=518, w=430

# ==============================================================================
# PANEL a (Left column: x=16..502, y=12..616)
# ==============================================================================
B.text(PA_X, 10, 26, "a", 22, 700, INK, lh=26)
B.text(PA_X + 26, 14, PA_W - 26, f"Where spatial coordinates enter computation (n = {N})", 15.5, 600, INK, lh=20)

# Unified top input card centered exactly on PA_X + PA_W/2 = 259.0
IN_Y, IN_H = 44, 118
B.box(PA_X, IN_Y, PA_W, IN_H, "", f"background: {CARD_BG}; border: 1px solid {CARD_BDR}; border-radius: 10px;")

# Serial sections mini-icon inside left end of input box
ss_b = rect_rot(6, 10, 52, 40, 0.0)
d1, _ = dots_in_rect(6, 10, 52, 40, 14, 3, r_=1.8, pad=4)
ss_b += d1 + rect_rot(34, 24, 52, 40, math.radians(26))
_, P2 = dots_in_rect(34, 24, 52, 40, 14, 5, r_=1.8, pad=4)
for px, py in rot_pts(P2, 60, 44, math.radians(26)):
    ss_b += f'<circle cx="{f(px)}" cy="{f(py)}" r="1.8" fill="{DOT}"/>'
B.text(PA_X + 6, IN_Y + 8, 104, "Serial sections", 12.0, 600, INK, "center", 14.5)
B.place(PA_X + 10, IN_Y + 34, svg_el(96, 72, ss_b, "Serial sections"), 96, 72)

# Clean arrow separating Serial sections -> 3 measured inputs
B.seg(PA_X + 110, IN_Y + 70, PA_X + 136, IN_Y + 70, color=NAVY, sw=2.0, head=True)

# 3 measured inputs cleanly spaced across PA_X+142 .. PA_X+480 (338 px)
B.text(PA_X + 144, IN_Y + 8, 112, "Molecular<br>expression", 12.0, 600, INK, "center", 14.5)
B.place(PA_X + 158, IN_Y + 42, svg_el(84, 66, grid(0, 0, 7, 6, 11, SAL, 11), "Expression"), 84, 66)

B.text(PA_X + 262, IN_Y + 8, 92, "Coordinates<br>(x, y)", 12.0, 600, INK, "center", 14.5)
cb = "".join(
    f'<rect x="{j * 12}" y="{i * 11}" width="12" height="11" fill="{BLU_F}" stroke="{BLU_L}" stroke-width="0.8"/>'
    for i in range(6) for j in range(2)
)
B.place(PA_X + 296, IN_Y + 42, svg_el(24, 66, cb, "Coordinates"), 24, 66)

B.text(PA_X + 362, IN_Y + 8, 116, "Tissue<br>image / atlas", 12.0, 600, INK, "center", 14.5)
rng = random.Random(8)
tb_img = '<rect x="0" y="0" width="84" height="66" rx="3" fill="#F6DCE6"/>'
for _ in range(36):
    tb_img += (
        f'<circle cx="{f(4 + rng.random() * 76)}" cy="{f(4 + rng.random() * 58)}" '
        f'r="{f(1.3 + rng.random() * 1.6)}" fill="#9B6BA8" opacity="{f(0.45 + rng.random() * 0.45)}"/>'
    )
B.place(PA_X + 378, IN_Y + 42, svg_el(84, 66, tb_img, "Tissue image"), 84, 66)

# Centered orthogonal polyline manifold (EXACTLY aligned with input box center XM = 259.0!)
CX = [76, 198, 320, 442]
XM = PA_X + PA_W / 2.0  # 259.0 == (CX[0] + CX[3]) / 2 == (CX[1] + CX[2]) / 2!
assert abs(XM - (CX[0] + CX[3]) / 2.0) < 0.01

B.box(XM - 16, IN_Y + IN_H, 32, 3.5, "", f"background: {NAVY}; border-radius: 2px;")
B.polyline([(XM, IN_Y + IN_H + 3), (XM, 178)], color=NAVY, sw=2.2, head=False)

lab_ge = "Geometry enters at"
B.text(XM - 82, 180, 164, lab_ge, 13.5, 700, INK, "center", 17)

# Continuous orthogonal manifold cleanly BELOW "Geometry enters at" (zero floating stems or nubs!)
YB = 208
B.polyline([(XM, 198), (XM, YB)], color=NAVY, sw=2.2, head=False)
B.polyline([(CX[0], YB), (CX[3], YB)], color=NAVY, sw=2.2, head=False)
for k in range(4):
    B.polyline([(CX[k], YB), (CX[k], 224)], color=NAVY, sw=2.2, head=True)

# Dynamic counts for the 4 geometry-entry columns
cls_n = Counter(m["principle"] for m in V)
n_emb = cls_n["Embedding matching"]
n_ot = cls_n["Optimal transport"]
n_ot_c2 = sum(1 for m in C2 if m["principle"] == "Optimal transport")
n_def = sum(1 for m in C1 if m["principle"] in ("Image registration", "Point-set registration", "Gaussian processes"))
n_def_1b = sum(1 for m in C1 if m["principle"] in ("Image registration", "Point-set registration", "Gaussian processes") and m["is_c1b"])
n_def_1w = sum(1 for m in C1 if m["principle"] in ("Image registration", "Point-set registration", "Gaussian processes") and m["is_c1w"])
n_3d = N - n_emb - n_ot - n_def
n_3d_c2 = sum(1 for m in C2 if m["principle"] != "Optimal transport")
n_3d_c1 = n_3d - n_3d_c2
assert n_emb + n_ot + n_def + n_3d == N

COLS_A = [
    ("Feature level", "Embedding<br>matching", f"{n_emb} approaches", CLASS["Embedding matching"]["dark"], CLASS["Embedding matching"]["light"]),
    ("Objective", "Optimal<br>transport", f"{n_ot} ({n_ot_c2} II)", CLASS["Optimal transport"]["dark"], CLASS["Optimal transport"]["light"]),
    ("Deformation", "Image, point-set<br>&amp; GP reg.", f"{n_def} ({n_def_1b} I-B, {n_def_1w} I-W)", CLASS["Image registration"]["dark"], CLASS["Image registration"]["light"]),
    ("3D model", "Neural fields,<br>3D graph &amp; GP", f"{n_3d} ({n_3d_c2} II, {n_3d_c1} I-A)", CLASS["Neural fields & generative models"]["dark"], CLASS["Neural fields & generative models"]["light"]),
]


def ill_feature():
    b = ""
    rng_f = random.Random(4)
    P = [(24 + 19 * math.cos(k * 1.26) * (0.76 + 0.32 * rng_f.random()), 40 + 19 * math.sin(k * 1.26) * (0.76 + 0.32 * rng_f.random())) for k in range(5)] + [(24, 40)]
    for i, j in ((0, 5), (1, 5), (2, 5), (3, 5), (4, 5), (0, 1), (2, 3), (3, 4), (1, 2)):
        b += f'<line x1="{f(P[i][0])}" y1="{f(P[i][1])}" x2="{f(P[j][0])}" y2="{f(P[j][1])}" stroke="#9AA6B8" stroke-width="1.3"/>'
    for x, y in P:
        b += f'<circle cx="{f(x)}" cy="{f(y)}" r="3.2" fill="{CLASS["Embedding matching"]["dark"]}"/>'
    b += marker("f2-feat", NAVY)
    b += f'<path d="M 48 40 L 60 40" stroke="{NAVY}" stroke-width="1.8" marker-end="url(#f2-feat)"/>'
    b += grid(65, 11, 4, 7, 8, LAV, 12)
    return b


def ill_objective():
    b = grid(6, 4, 4, 4, 8, SAL, 21) + f'<text x="50" y="25" font-size="14" font-weight="700" text-anchor="middle" fill="{INK}">+</text>'
    b += grid(62, 4, 4, 4, 8, [BLU_F, "#B4D2EE", "#9CC2E8", "#E3EEF9"], 22, "#ffffff")
    b += marker("f2-obj", NAVY)
    b += f'<path d="M 50 38 L 50 47" stroke="{NAVY}" stroke-width="1.8" marker-end="url(#f2-obj)"/>'
    for i in range(4):
        for j in range(4):
            v = 1 - min(1, abs(i - j) * 0.65)
            col = CLASS["Optimal transport"]["dark"] if v > 0.7 else ("#9DBBE0" if v > 0.2 else "#EEF2F7")
            b += f'<rect x="{34 + j * 8}" y="{51 + i * 8}" width="8" height="8" fill="{col}" stroke="#ffffff" stroke-width="0.6"/>'
    return b


def ill_deform():
    b = ""

    def warp(x, y):
        return (x + 4.5 * math.sin(y / 11.0), y + 4.0 * math.sin(x / 13.0))

    xs = [12 + 15 * i for i in range(6)]
    ys = [6 + 14 * j for j in range(6)]
    for x in xs:
        b += f'<polyline points="{" ".join(f"{f(a)},{f(c)}" for a, c in [warp(x, ys[0] + t * (ys[-1] - ys[0]) / 18) for t in range(19)])}" fill="none" stroke="{CLASS["Image registration"]["dark"]}" stroke-width="1.2"/>'
    for y in ys:
        b += f'<polyline points="{" ".join(f"{f(a)},{f(c)}" for a, c in [warp(xs[0] + t * (xs[-1] - xs[0]) / 18, y) for t in range(19)])}" fill="none" stroke="{CLASS["Image registration"]["dark"]}" stroke-width="1.2"/>'
    return b


def ill_3d():
    return "".join(slab_mini(8 + k * 5, 58 - k * 17, 66, 21, 16, 40 + k, CL) for k in range(4))


ills_a = [ill_feature, ill_objective, ill_deform, ill_3d]
for k, (pill_t, labs_h, n_str, acc_d, acc_l) in enumerate(COLS_A):
    cx = CX[k]
    pw_ = max(84, tw(pill_t, 12.0, True) + 18)
    B.box(
        cx - pw_ / 2.0, 230, pw_, 24, esc(pill_t),
        f"display: flex; align-items: center; justify-content: center; background: {acc_l}; "
        f"border: 1px solid {acc_d}55; border-radius: 12px; font-size: 12.0px; font-weight: 700; color: {acc_d};",
    )
    B.place(cx - 50, 260, svg_el(100, 84, ills_a[k](), pill_t), 100, 84)
    B.text(cx - 58, 349, 116, labs_h, 12.2, 600, INK, "center", 15)
    B.text(cx - 58, 382, 116, n_str, 12.0, 400, SUB, "center", 15)

# Clean bottom collector polyline -> Outputs frame
YC = 420
B.polyline([(CX[0], 404), (CX[0], YC), (CX[3], YC), (CX[3], 404)], color=NAVY, sw=2.2, head=False)
B.polyline([(CX[1], 404), (CX[1], YC)], color=NAVY, sw=2.2, head=False)
B.polyline([(CX[2], 404), (CX[2], YC)], color=NAVY, sw=2.2, head=False)
B.polyline([(XM, YC), (XM, 444)], color=NAVY, sw=2.2, head=True)

# Bottom outputs frame (y = 448..614, h = 166 px)
GY0, GH = 448, 166
B.box(PA_X, GY0, PA_W, GH, "", f"background: {BOXF}; border: 1px solid {BOXB}; border-radius: 10px;")

tr_c = Counter(m["Transform"] for m in V)
n_matched = tr_c["Correspondence"]
n_frame = tr_c["Rigid"] + tr_c["Affine/similarity"] + tr_c["Non-rigid"]
n_c2_out = tr_c["None (Cohort II)"]
n_unst = tr_c["Not stated"]
assert n_matched + n_frame + n_c2_out + n_unst == N

B.text(
    PA_X, GY0 + 10, PA_W,
    f"Aligned sections &amp; 3D outputs (+{n_unst} unstated transform)",
    13.2, 600, INK, "center", 17,
)

RCX = [PA_X + 86, PA_X + 243, PA_X + 400]
# Output 1: Matched cells
d1_o, Pa_o = dots_in_rect(4, 6, 48, 72, 12, 21, r_=2.0, pad=4)
d2_o, Pb_o = dots_in_rect(76, 6, 48, 72, 12, 22, r_=2.0, pad=4)
rb0 = (
    f'<rect x="4" y="6" width="48" height="72" rx="3" fill="#ffffff" stroke="{OUT}" stroke-width="1.1"/>' + d1_o
    + f'<rect x="76" y="6" width="48" height="72" rx="3" fill="#ffffff" stroke="{OUT}" stroke-width="1.1"/>' + d2_o
)
for (ax, ay), (bx_, by_) in list(zip(sorted(Pa_o, key=lambda p: p[1]), sorted(Pb_o, key=lambda p: p[1])))[::3]:
    rb0 += f'<line x1="{f(ax)}" y1="{f(ay)}" x2="{f(bx_)}" y2="{f(by_)}" stroke="{DASH}" stroke-width="1.2" stroke-dasharray="3.5 2.5"/>'
B.place(RCX[0] - 64, GY0 + 34, svg_el(128, 86, rb0, "Matched cells"), 128, 86)

# Output 2: One coordinate frame
rb1 = (
    f'<rect x="24" y="6" width="76" height="72" rx="3" fill="#ffffff" stroke="{OUT}" stroke-width="1.1"/>'
    f'<rect x="29" y="11" width="76" height="72" rx="3" fill="none" stroke="{DASH}" stroke-width="1.3" stroke-dasharray="4 2.5"/>'
)
rb1 += dots_in_rect(24, 6, 76, 72, 16, 31, 2.0, DOT, pad=4)[0]
rb1 += dots_in_rect(29, 11, 76, 72, 16, 32, 2.0, DASH, pad=4)[0]
B.place(RCX[1] - 64, GY0 + 34, svg_el(128, 86, rb1, "One coordinate frame"), 128, 86)

# Output 3: Upstream-based 3D
rb2 = "".join(slab_mini(14 + k * 6, 54 - k * 19, 76, 24, 18, 60 + k, CL) for k in range(3))
B.place(RCX[2] - 64, GY0 + 34, svg_el(128, 86, rb2, "Upstream-based 3D"), 128, 86)

out_labels = [
    f"Matched cells ({n_matched})",
    f"One frame ({n_frame})",
    f"Upstream 3D ({n_c2_out})",
]
for k, lab_o in enumerate(out_labels):
    B.text(RCX[k] - 74, GY0 + 126, 148, lab_o, 12.2, 600, INK, "center", 16)


# ==============================================================================
# PANEL b (Top-right: x=518..948, y=12..294) — Clean non-redundant inputs (n=130)
# ==============================================================================
B.text(PR_X, 10, 26, "b", 22, 700, INK, lh=26)
B.text(PR_X + 26, 14, PR_W - 26, f"Evidence &amp; inputs (all {N} approaches)", 15.5, 600, INK, lh=20)

PB_Y, PB_H = 44, 248
B.box(PR_X, PB_Y, PR_W, PB_H, "", f"background: {CARD_BG}; border: 1px solid {CARD_BDR}; border-radius: 10px;")

# Exact dynamic input counts (100% synced to unified_coding_130.csv)
n_expr = sum(m["Batch_Handling"] != "No expr." for m in V)
n_expr_c1 = sum(m["Batch_Handling"] != "No expr." for m in C1)
n_expr_c2 = sum(m["Batch_Handling"] != "No expr." for m in C2)
assert n_expr_c1 + n_expr_c2 == n_expr

n_img_req = sum(m["img_mode"] == "Required" for m in V)
n_img_req_c1 = sum(m["img_mode"] == "Required" for m in C1)
n_img_req_c2 = sum(m["img_mode"] == "Required" for m in C2)
n_img_opt = sum(m["img_mode"] == "Optional" for m in V)
n_img_opt_c1 = sum(m["img_mode"] == "Optional" for m in C1)
n_img_opt_c2 = sum(m["img_mode"] == "Optional" for m in C2)

n_lab_all = sum(m["Uses_Labels"] == "Yes" for m in V)
n_lab_c1 = sum(m["Uses_Labels"] == "Yes" for m in C1)
n_lab_c2 = sum(m["Uses_Labels"] == "Yes" for m in C2)
n_lab_c1_ann = sum(m["Uses_Labels"] == "Yes" and m["Annot_Agreement"] == "Yes" for m in C1)
assert n_lab_c1 + n_lab_c2 == n_lab_all

n_man_req = sum(m["man_mode"] == "Required" for m in V)
n_man_opt = sum(m["man_mode"] == "Optional" for m in V)
n_man_c2 = sum(m["man_mode"] != "No" for m in C2)


def ic_ev_expr():
    return svg_el(40, 28, grid(2, 2, 5, 3, 7, SAL, 31), "Expression")


def ic_ev_img():
    rng_i = random.Random(9)
    b = '<rect x="2" y="2" width="36" height="24" rx="3" fill="#F6DCE6" stroke="#C69AC8" stroke-width="0.8"/>'
    for _ in range(16):
        b += f'<circle cx="{f(5 + rng_i.random() * 30)}" cy="{f(5 + rng_i.random() * 18)}" r="1.4" fill="#9B6BA8" opacity="0.8"/>'
    return svg_el(40, 28, b, "Image or atlas")


def ic_ev_lab():
    b = "".join(
        f'<circle cx="{7 + j * 6.5}" cy="{7 + i * 7}" r="2.3" fill="{CL[(i + j) % 4]}"/>'
        for i in range(3) for j in range(5)
    )
    return svg_el(40, 28, b, "Cell labels")


def ic_ev_man():
    b = f'<rect x="3" y="2" width="34" height="24" rx="3" fill="#ffffff" stroke="{OUT}" stroke-width="1.0"/>'
    for x, y in ((12, 9), (27, 11), (18, 20), (30, 20)):
        b += f'<path d="M {x - 3.5} {y} L {x + 3.5} {y} M {x} {y - 3.5} L {x} {y + 3.5}" stroke="{RED_DARK}" stroke-width="1.6" stroke-linecap="round"/>'
    return svg_el(40, 28, b, "Manual landmarks")


INP_ROWS = [
    (
        ic_ev_expr(),
        "Molecular expression",
        f"{n_expr}/{N} ({pct_int(n_expr, N)}%)",
        [(n_expr_c1, "#C24A38"), (n_expr_c2, "#EDA99B")],
        f"{n_expr_c1} Cohort I + {n_expr_c2} Cohort II",
    ),
    (
        ic_ev_img(),
        "Tissue image or atlas",
        f"{n_img_req + n_img_opt}/{N} ({pct_int(n_img_req + n_img_opt, N)}%)",
        [(n_img_req, "#7A4FB3"), (n_img_opt, "#C9B3E8")],
        f"{n_img_req} req. ({n_img_req_c1} I, {n_img_req_c2} II) · {n_img_opt} opt. ({n_img_opt_c1} I, {n_img_opt_c2} II)",
    ),
    (
        ic_ev_lab(),
        "Cell labels or clusters",
        f"{n_lab_all}/{N} ({pct_int(n_lab_all, N)}%)",
        [(n_lab_c1, "#2F6DB5"), (n_lab_c2, "#9CC2EC")],
        f"{n_lab_c1} C-I + {n_lab_c2} C-II ({n_lab_c1_ann}/{n_lab_c1} C-I also annot.-scored)",
    ),
    (
        ic_ev_man(),
        "Manual landmarks",
        f"{n_man_req + n_man_opt}/{N} ({pct_int(n_man_req + n_man_opt, N)}%)",
        [(n_man_req, "#2E8B57"), (n_man_opt, "#9BD4B4")],
        f"{n_man_req} req. · {n_man_opt} opt. (all Cohort I; {n_man_c2} C-II)",
    ),
]

BAR_MAX_B = 342.0
ROW_H_B = 59
for idx_b, (ic_b, ttl_b, tot_b, segs_b, sub_b) in enumerate(INP_ROWS):
    ry = PB_Y + 8 + idx_b * ROW_H_B
    if idx_b > 0:
        B.box(PR_X + 12, ry - 4, PR_W - 24, 1, "", f"background: {RULE};")
    B.place(PR_X + 12, ry + 10, ic_b, 40, 28)
    tx = PR_X + 60
    B.text(tx, ry + 1, 224, ttl_b, 12.5, 700, INK, "left", 15.5)
    B.text(tx + 226, ry + 1, 130, tot_b, 12.5, 700, INK, "right", 15.5)
    # Full 130 background track
    B.box(tx, ry + 20, BAR_MAX_B, 11, "", "background: #EAEFF5; border-radius: 4px;")
    bx_ = float(tx)
    for si, (val_s, col_s) in enumerate(segs_b):
        if val_s <= 0:
            continue
        w_s = BAR_MAX_B * val_s / float(N)
        rad = "4px 0 0 4px" if si == 0 else "0 4px 4px 0"
        if si == 0 and sum(v for v, _ in segs_b[1:]) == 0:
            rad = "4px"
        B.box(bx_, ry + 20, max(2, w_s - (0.8 if si == 0 else 0)), 11, "", f"background: {col_s}; border-radius: {rad};")
        bx_ += w_s
    B.text(tx, ry + 34, 356, sub_b, 12.0, 400, SUB, "left", 15)


# ==============================================================================
# PANEL c (Bottom-right: x=518..948, y=306..614) — Cohort I default assumptions
# ==============================================================================
PC_Y = 306
B.text(PR_X, PC_Y, 26, "c", 22, 700, INK, lh=26)
B.text(PR_X + 26, PC_Y + 4, PR_W - 26, f"Default assumptions (Cohort I, n = {len(C1)})", 15.5, 600, INK, lh=20)

FC_Y, FC_H = PC_Y + 32, 276  # 338..614 (aligns flush with Panel a bottom = 614!)
B.box(PR_X, FC_Y, PR_W, FC_H, "", f"background: {CARD_BG}; border: 1px solid {CARD_BDR}; border-radius: 10px;")

ov = Counter(m["Overlap"] for m in C1)
ip = Counter(m["Starting_Pose"] for m in C1)
n_c1 = len(C1)
n_na_temp = sum(1 for m in C1 if m["Overlap"] == "NA" and m["Primary_Task"] == "Temporal coupling")
n_na_oth = ov["NA"] - n_na_temp

# Sub-block 1: Overlap handling
B.text(PR_X + 14, FC_Y + 8, PR_W - 28, f"Overlap handling (Cohort I, n = {n_c1})", 12.8, 700, INK, "left", 16)

OV_BX, OV_BW, OV_BY = PR_X + 14, PR_W - 28, FC_Y + 28
ov_segs = [
    (ov["Partial (auto)"], "#2E8B57", "Partial (auto)"),
    (ov["Partial (user-set)"], ORANGE_AA, "User cutoff"),
    (ov["Full (assumed)"], "#104281", "Full assumed"),
    (ov["Not stated"], "#98A2B3", "Not stated"),
    (ov["NA"], "#DCE1EA", "NA"),
]
cx_b = float(OV_BX)
for si, (val, col, _) in enumerate(ov_segs):
    w_s = OV_BW * val / float(n_c1)
    rad = "4px 0 0 4px" if si == 0 else ("0 4px 4px 0" if si == len(ov_segs) - 1 else "0")
    B.box(cx_b, OV_BY, max(2, w_s - 1), 13, "", f"background: {col}; border-radius: {rad};")
    cx_b += w_s

# 2x2 legend + NA line for Overlap
ov_items = [
    ("#2E8B57", f"Partial (auto): <b>{ov['Partial (auto)']}</b> ({pct_int(ov['Partial (auto)'], n_c1)}%)", INK),
    (ORANGE_AA, f"User cutoff: <b>{ov['Partial (user-set)']}</b> ({pct_int(ov['Partial (user-set)'], n_c1)}%)", ORANGE_AA),
    ("#104281", f"Full assumed: <b>{ov['Full (assumed)']}</b> ({pct_int(ov['Full (assumed)'], n_c1)}%)", "#104281"),
    ("#98A2B3", f"Not stated: <b>{ov['Not stated']}</b> ({pct_int(ov['Not stated'], n_c1)}%)", SUB),
]
for idx_o, (col_o, lbl_o, txt_c) in enumerate(ov_items):
    ox = PR_X + 14 + (idx_o % 2) * 204
    oy = OV_BY + 18 + (idx_o // 2) * 18
    B.box(ox, oy + 3, 9, 9, "", f"background: {col_o}; border-radius: 2px;")
    B.text(ox + 13, oy, 188, lbl_o, 12.0, 400, txt_c, "left", 15)
B.text(
    PR_X + 14, OV_BY + 55, PR_W - 28,
    f"Not applicable: {ov['NA']} ({n_na_temp} temporal, {n_na_oth} atlas/landmark)",
    12.0, 400, SUB, "left", 15,
)

# Divider between Overlap and Starting pose
POS_DIV_Y = OV_BY + 76  # 442
B.box(PR_X + 12, POS_DIV_Y, PR_W - 24, 1, "", f"background: {RULE};")

# Sub-block 2: Starting pose & evidence (PROPORTIONAL bars + 3-segment Needs pre-align!)
POS_Y0 = POS_DIV_Y + 8  # 450
B.text(PR_X + 14, POS_Y0, PR_W - 28, f"Starting pose &amp; evidence (Cohort I, n = {n_c1}; bar width ∝ n)", 12.8, 700, INK, "left", 16)

n_ins = ip["Insensitive"]
n_ins_test = sum(m["Starting_Pose"] == "Insensitive" and m["Pose_Evidence_Type"] == "Author test" for m in C1)
n_ins_oth = n_ins - n_ins_test

n_pre = ip["Needs pre-align"]
n_pre_doc = sum(m["Starting_Pose"] == "Needs pre-align" and m["Pose_Evidence_Type"] == "Author documentation" for m in C1)
n_pre_code = sum(m["Starting_Pose"] == "Needs pre-align" and m["Pose_Evidence_Type"] == "Source code" for m in C1)
n_pre_inf = n_pre - n_pre_doc - n_pre_code
assert n_pre_doc + n_pre_code + n_pre_inf == n_pre

n_unc = ip["Unclear"]
unc_names = ", ".join(m["short"] for m in C1 if m["Starting_Pose"] == "Unclear")

BAR_X_P = PR_X + 14
MAX_BW_P = 286.0  # Proportional scale: 100% of n_c1 = 286 px

# Row 1: Pose-insensitive (54/98)
R1_Y = POS_Y0 + 21
B.text(BAR_X_P, R1_Y, 210, "Pose-insensitive", 12.2, 600, INK, "left", 15)
B.text(BAR_X_P + 214, R1_Y, 188, f"<b>{n_ins}</b> ({pct_int(n_ins, n_c1)}%)", 12.2, 400, "#2F6DB5", "right", 15)
bw_ins = MAX_BW_P * n_ins / float(n_c1)
bw_ins_t = MAX_BW_P * n_ins_test / float(n_c1)
bw_ins_o = bw_ins - bw_ins_t
B.box(BAR_X_P, R1_Y + 17, bw_ins_t, 11, "", "background: #2F6DB5; border-radius: 3px 0 0 3px;")
B.box(BAR_X_P + bw_ins_t + 0.8, R1_Y + 17, max(2, bw_ins_o - 0.8), 11, "", "background: #9EC2EA; border-radius: 0 3px 3px 0;")
B.text(
    BAR_X_P + bw_ins + 8, R1_Y + 15, PR_W - 28 - bw_ins - 8,
    f"{n_ins_test} tests · {n_ins_oth} other",
    12.0, 400, SUB, "left", 15,
)

# Row 2: Needs pre-alignment (42/98) — 3 DISTINCT PROPORTIONAL SEGMENTS + inline 3-chip key!
R2_Y = R1_Y + 38
B.text(BAR_X_P, R2_Y, 230, "Needs pre-alignment", 12.2, 600, INK, "left", 15)
B.text(BAR_X_P + 234, R2_Y, 168, f"<b>{n_pre}</b> ({pct_int(n_pre, n_c1)}%)", 12.2, 400, RED_DARK, "right", 15)
bw_pre_d = MAX_BW_P * n_pre_doc / float(n_c1)
bw_pre_c = MAX_BW_P * n_pre_code / float(n_c1)
bw_pre_i = MAX_BW_P * n_pre_inf / float(n_c1)
B.box(BAR_X_P, R2_Y + 17, bw_pre_d, 11, "", f"background: {RED_DARK}; border-radius: 3px 0 0 3px;")
B.box(BAR_X_P + bw_pre_d + 0.8, R2_Y + 17, max(2, bw_pre_c - 0.8), 11, "", f"background: {RED_MED};")
B.box(
    BAR_X_P + bw_pre_d + bw_pre_c + 0.8, R2_Y + 17, max(4, bw_pre_i - 0.8), 11, "",
    f"background: {RED_PALE}; border: 1px solid {RED_DARK}; border-radius: 0 3px 3px 0;",
)
# Compact inline 3-chip key directly below the 3-segment bar
chip_y = R2_Y + 32
chips_pre = [
    (RED_DARK, "", f"{n_pre_doc} docs"),
    (RED_MED, "", f"{n_pre_code} code"),
    (RED_PALE, f"border: 1px solid {RED_DARK};", f"{n_pre_inf} inferred"),
]
cx_ch = BAR_X_P
for col_c, bdr_c, lbl_c in chips_pre:
    B.box(cx_ch, chip_y + 3, 9, 9, "", f"background: {col_c}; {bdr_c} border-radius: 2px;")
    lw_c = tw(lbl_c, 12.0) + 6
    B.text(cx_ch + 13, chip_y, lw_c, lbl_c, 12.0, 400, SUB, "left", 15)
    cx_ch += 13 + lw_c + 10

# Row 3: Unclear (2/98: THiRST, ST-DAI)
R3_Y = R2_Y + 56
bw_unc = max(5.0, MAX_BW_P * n_unc / float(n_c1))
B.text(BAR_X_P, R3_Y, 160, "Unclear", 12.2, 600, INK, "left", 15)
B.text(BAR_X_P + 164, R3_Y, 238, f"<b>{n_unc}</b> ({pct_int(n_unc, n_c1)}%)", 12.2, 400, SUB, "right", 15)
B.box(BAR_X_P, R3_Y + 18, bw_unc, 11, "", "background: #6E7787; border-radius: 3px;")
B.text(BAR_X_P + bw_unc + 8, R3_Y + 16, 360, esc(unc_names), 12.0, 400, SUB, "left", 15)


# ==============================================================================
# PANEL d (Full-width Row 2: y=632..948, 3 equal side-by-side cards)
# ==============================================================================
PDY = 632
B.box(M, PDY - 8, IW, 1, "", "background: #C9CFDA;")
B.text(M, PDY, 26, "d", 22, 700, INK, lh=26)
B.text(M + 26, PDY + 4, 860, "What a reference can establish at different spatial scales", 16, 600, INK, lh=21)

CARD_GAP_D = 16
CARD_W_D = (IW - 2 * CARD_GAP_D) / 3.0  # 300.0 px
CARD_Y_D = PDY + 34  # 666
CARD_H_D = 258       # ends at 924

# Card 1 SVG (276 x 122) — Broad cortical layer (human DLPFC Visium)
svg_d1 = (
    '<rect x="4" y="6" width="268" height="22" rx="4" fill="#DCE8F7"/>'
    '<rect x="4" y="32" width="268" height="58" rx="4" fill="#A9C6EC"/>'
    '<rect x="4" y="94" width="268" height="22" rx="4" fill="#DCE8F7"/>'
    '<text x="12" y="70" font-size="12" font-weight="700" fill="#104281">Layer 3</text>'
    + marker("d1-shift", RED_DARK)
    + '<circle cx="88" cy="67" r="5" fill="#1d2433"/>'
    + f'<path d="M 96 67 L 194 67" stroke="{RED_DARK}" stroke-width="2.4" marker-end="url(#d1-shift)"/>'
    + f'<circle cx="208" cy="67" r="5" fill="{RED_DARK}"/>'
    + '<text x="150" y="50" font-size="12" font-weight="700" text-anchor="middle" fill="#8A1F17">Δx = 100–150 µm: same label</text>'
)

# Card 2 SVG (276 x 122) — Illustrative tumour boundary
# Red dashed boundary terminates cleanly at y2=88, well ABOVE bottom caption at y=112!
# Explicit black -> red shift vector arrow across boundary!
svg_d2 = (
    '<rect x="6" y="8" width="126" height="78" rx="4" fill="#F9DAD7"/>'
    '<rect x="144" y="8" width="126" height="78" rx="4" fill="#E6F4EC"/>'
    + f'<line x1="138" y1="6" x2="138" y2="88" stroke="{RED_DARK}" stroke-width="2.2" stroke-dasharray="4 3"/>'
    + '<text x="69" y="27" font-size="12" font-weight="700" text-anchor="middle" fill="#8A1F17">Tumour</text>'
    + '<text x="207" y="27" font-size="12" font-weight="700" text-anchor="middle" fill="#1F6B40">Stroma</text>'
    + marker("d2-shift", RED_DARK)
    + '<circle cx="104" cy="58" r="5.2" fill="#1d2433"/>'
    + f'<path d="M 112 58 L 160 58" stroke="{RED_DARK}" stroke-width="2.4" marker-end="url(#d2-shift)"/>'
    + f'<circle cx="174" cy="58" r="5.2" fill="{RED_DARK}"/>'
    + '<text x="138" y="110" font-size="12" font-weight="700" text-anchor="middle" fill="#8A1F17">40 µm shift on every spot → mixing</text>'
)

# Card 3 SVG (276 x 122) — Withheld intermediate slice z (Cohort II 3D)
# Dynamic "(1/32 reports a pose test)" moved cleanly under Check 1 (Placement)!
n_c2_pose = S["c2_upstream_pose_pert"]
svg_d3 = (
    '<polygon points="8,24 64,12 80,26 24,38" fill="#E8EEF6" stroke="#475569" stroke-width="1.2"/>'
    '<polygon points="8,58 64,46 80,60 24,72" fill="#F7DDEA" stroke="#B03C76" stroke-width="1.7" stroke-dasharray="4 2"/>'
    '<polygon points="8,92 64,80 80,94 24,106" fill="#E8EEF6" stroke="#475569" stroke-width="1.2"/>'
    '<text x="90" y="22" font-size="12" font-weight="700" fill="#1d2433">Check 1: Placement</text>'
    '<text x="90" y="39" font-size="12" fill="#B03C76">withhold target (x, y)</text>'
    + f'<text x="90" y="56" font-size="12" font-weight="600" fill="#8A2458">({n_c2_pose}/{len(C2)} reports a pose test)</text>'
    + '<line x1="90" y1="68" x2="270" y2="68" stroke="#E5CFE0" stroke-width="1"/>'
    + '<text x="90" y="88" font-size="12" font-weight="700" fill="#1d2433">Check 2: Held-out RNA</text>'
    + '<text x="90" y="106" font-size="12" fill="#4a5466">scored at supplied coords</text>'
)

cards_d = [
    (
        "Broad cortical layer (human DLPFC)",
        "#2F6DB5", "#F4F8FD", svg_d1,
        "A shift along a broad cortical layer can leave the layer label unchanged while altering local cellular neighbours. Independent landmarks are needed to reveal tangential shifts.",
    ),
    (
        "Illustrative tumour boundary",
        RED_DARK, "#FDF5F4", svg_d2,
        "A 40 µm shift across a sharp boundary can change compartment assignments and mix tumour and stromal transcripts near the invasive margin.",
    ),
    (
        "Withheld slice z (Cohort II 3D)",
        "#B03C76", "#FBF5F8", svg_d3,
        "Supplying target coordinates allows a test of RNA prediction (Check 2). Testing placement (Check 1) requires comparing the estimated map with independent target locations.",
    ),
]

for idx_d, (ttl_d, acc_d, bg_d, sv_d, txt_d) in enumerate(cards_d):
    dx = M + idx_d * (CARD_W_D + CARD_GAP_D)
    B.box(
        dx, CARD_Y_D, CARD_W_D, CARD_H_D, "",
        f"background: {bg_d}; border: 1px solid {CARD_BDR}; border-top: 4px solid {acc_d}; border-radius: 10px;",
    )
    B.text(dx + 12, CARD_Y_D + 11, CARD_W_D - 24, ttl_d, 13.5, 700, INK, "left", 17)
    B.place(dx + 12, CARD_Y_D + 36, svg_el(276, 122, sv_d, ttl_d), 276, 122)
    B.text(dx + 12, CARD_Y_D + 168, CARD_W_D - 24, txt_d, 12.2, 400, SUB, "left", 16.5)

if __name__ == "__main__":
    nbytes = B.save("Figure2_information_use.html")
    print(f"Figure 2 saved: {nbytes} bytes ({W}x{H}); N={N}, C1={len(C1)}, C2={len(C2)}")
