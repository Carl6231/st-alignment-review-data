# Figure 7: Claim-to-method-to-check decision flowchart across all 130 uniformly audited approaches (Groups A–G).
# Native 170 mm print standard (Tier B: W = 1080 px -> 1 CSS px = 0.4462 pt exact, H <= 1425 px).
# 100% data-driven from data/selection_20261207/unified_coding_130.csv, evidence_en.csv, and stats_summary_130.json.
from common import *

M = load()
S = load_stats()
V = list(M.values())
N = len(V)
C1 = [m for m in V if m["is_c1"]]
C2 = [m for m in V if m["is_c2"]]
C2A = [m for m in V if m["is_c2a"]]
C2B = [m for m in V if m["is_c2b"]]
assert N == S["n_total"] and len(C1) == S["c1_130"] and len(C2) == S["c2_130"]

ATLAS_NAMES = {
    "DeepSlice", "ABBA", "DMC-BrainMap", "Eggplant",
    "ANTsX MERFISH-to-CCFv3 workflow", "Zhang MERFISH-to-Nissl-to-CCF workflow",
    "SCALPEL", "Yamazaki functional-imaging-to-EASI-FISH workflow",
    "SMINT", "SMIntegration", "SMOx", "Mask2SC", "IV-LDDMM / xIV-LDDMM",
}

grp = {k: [] for k in ("A", "B", "C", "D", "E", "F", "G")}
for nm, m in M.items():
    if m["Self_Aligning"] == "No":
        grp["G"].append(nm)
    elif m["Primary_Task"] == "Temporal coupling":
        grp["F"].append(nm)
    elif m["cohort"] == "I-W" or nm in ATLAS_NAMES:
        grp["E"].append(nm)
    else:
        is_partial = m["Overlap"] in ("Partial (auto)", "Partial (user-set)")
        is_nr = m["Transform"] == "Non-rigid"
        if is_partial and is_nr:
            grp["A"].append(nm)
        elif is_partial and not is_nr:
            grp["B"].append(nm)
        elif not is_partial and is_nr:
            grp["C"].append(nm)
        else:
            grp["D"].append(nm)

assert sum(len(v) for v in grp.values()) == N
assert {k: len(v) for k, v in grp.items()} == {"A": 13, "B": 19, "C": 25, "D": 21, "E": 13, "F": 7, "G": 32}

USER_OVERLAP = {"PASTE2", "SLAT"}
ORD = {"pip/conda": 0, "Source": 1, "Scripts": 2, "None found": 3, "Empty repo": 3}

# High-contrast input-fill palette (ΔE > 25 between Image/atlas amber-cream & Manual pink!)
# Precedence: Manual > Image/atlas > Labels > None
FILL_STYLE = {
    "man":  ("#F9C8CE", "#CF6B77"),
    "img":  ("#FCE8BA", "#D4A23E"),
    "lab":  ("#E2D6F8", "#9C84D6"),
    "none": ("#FFFFFF", "#CBD3DF"),
}

def chip_colors(m):
    if m["man_mode"] == "Required":
        return FILL_STYLE["man"]
    if m["img_mode"] == "Required":
        return FILL_STYLE["img"]
    if m["Uses_Labels"] == "Yes":
        return FILL_STYLE["lab"]
    return FILL_STYLE["none"]

GOLD = "#B57F00"
RED = "#C8382D"
TEAL = "#167F86"
BLUE = "#2F6DB5"

# Dynamic summary statistics (zero hardcoded counts!)
n_pre = sum(1 for m in C1 if m["prealign"])
unc_methods = sorted([m["short"] for m in C1 if m["pose_unaudited"]], key=str.lower)
n_unc = len(unc_methods)
n_corr = sum(1 for m in V if m["Transform"] == "Correspondence")
n_c1b = sum(1 for m in V if m["is_c1b"])
n_c1w = sum(1 for m in V if m["is_c1w"])
n_des = sum(1 for m in V if m["cred"])
n_bm = sum(1 for m in V if m["is_benchmarked"])
n_bm_iia = sum(1 for m in C2A if m["is_benchmarked"])
n_pip = S["install_130"]["pip/conda"]
n_src = S["install_130"]["Source"]
n_scr = S["install_130"]["Scripts"]
n_noc = S["install_130"]["None found"] + S["install_130"]["Empty repo"]
n_hom = S["structure_130"]["Required (stated)"] + S["structure_130"]["Required (implicit)"]

# Dynamic Footer Q3 cross-platform expression-using batch counts (9/34 C-I; 13/42 all 130)
cp_c1_expr = [m for m in C1 if m["Cross_Platform"] == "Yes" and m["Batch_Handling"] != "No expr."]
cp_c1_nb = [m for m in cp_c1_expr if m["Batch_Handling"] == "Not handled"]
cp_all_expr = [m for m in V if m["Cross_Platform"] == "Yes" and m["Batch_Handling"] != "No expr."]
cp_all_nb = [m for m in cp_all_expr if m["Batch_Handling"] == "Not handled"]

# ---------- Tier B Geometry (W = 1080 px -> 1 CSS px = 0.4462 pt; H <= 1425 px) ----------
W = 1080
MX = 14
INNER_W = W - 2 * MX  # 1052 px
CG = 12
CW = (INNER_W - 3 * CG) // 4  # 254 px (4*254 + 3*12 = 1052 exact!)
XS = [MX + i * (CW + CG) for i in range(4)]   # [14, 280, 546, 812]
CX = [x + CW / 2 for x in XS]                 # [141, 407, 673, 939]

PILL_SZ = 13.3       # 5.93 pt at 170 mm (>= 5.90 pt body floor!)
TAG_SZ = 12.4        # 5.53 pt at 170 mm (>= 5.50 pt micro-tag floor!)
CHIP_H = 22.0
CHIP_GY = 3.0
CHIP_STEP = CHIP_H + CHIP_GY  # 25.0 px
CHIP_GX = 4.0
INNER_PAD = 7.0
HEAD_H = 60.0

def est_pill_w(n, sz=PILL_SZ):
    m = M[n]
    w = 9.0 + 3.0 + tw(m["short"], sz, bold=m["cred"]) + 10.0
    if m["is_benchmarked"]:
        w += 10.0
    if m["cred"]:
        w += 11.5
    if m["prealign"]:
        w += 8.5
    elif m["pose_unaudited"] and m["is_c1"]:
        w += 8.5
    if n in USER_OVERLAP:
        w += 8.5
    if m["Transform"] == "Correspondence":
        w += 10.0
    if m["is_c1b"]:
        w += 8.5
    if m["is_c1w"]:
        w += 11.5
    return w

def layout_chips(ms, card_w, ncols=2, inner_pad=INNER_PAD, gx=CHIP_GX):
    chip_w = (card_w - 2 * inner_pad - (ncols - 1) * gx) / ncols
    mem = sorted(ms, key=lambda n: (not M[n]["cred"], ORD[M[n]["install"]], M[n]["short"].lower()))
    rows, cur = [], []
    for n in mem:
        ew = est_pill_w(n)
        # Force Yamazaki EASI-FISH & any overflowing pill to full-width __SPAN__
        if ew > chip_w - 2.0 or M[n]["short"] in ("Yamazaki EASI-FISH", "ANTsX MERFISH-CCFv3", "Zhang MERFISH-Nissl-CCF"):
            if cur:
                rows.append(cur)
                cur = []
            rows.append([n, "__SPAN__"])
        else:
            cur.append(n)
            if len(cur) == ncols:
                rows.append(cur)
                cur = []
    if cur:
        rows.append(cur)
    return rows, chip_w

def calc_card_h(ms, card_w, ncols=2, head_h=HEAD_H):
    rows, _ = layout_chips(ms, card_w, ncols=ncols)
    has_gap = not any(M[n]["cred"] for n in ms)
    return head_h + len(rows) * CHIP_STEP + (31 if has_gap else 8)

# Pre-compute Row 1 heights (with compact Group F stacked beneath Group A in Column 1!)
ROOT_TOP, ROOT_H, ROOT_W = 68, 28, 496
RAIL_Y = 104
TASK_TOP, TASK_H = 114, 42

D1_TOP, D1_W, D1_H = 172, 290, 50
D2_TOP, D2_W, D2_H = 234, 240, 48
LEAF1_TOP = 294

h_A = calc_card_h(grp["A"], CW)
h_B = calc_card_h(grp["B"], CW)
h_C = calc_card_h(grp["C"], CW)
h_D = calc_card_h(grp["D"], CW)
h_F = calc_card_h(grp["F"], CW)

# Stack Group F cleanly under Group A in Column 1 (eliminates Group A's 45% empty void!)
F_HDR_GAP = 14
F_TOP = LEAF1_TOP + h_A + F_HDR_GAP
COL1_BOT = F_TOP + h_F
ROW1_BOT = max(COL1_BOT, LEAF1_TOP + h_B, LEAF1_TOP + h_C, LEAF1_TOP + h_D)
# Harmonize Column 1 (A+F) and Group C bottom cleanly; keep B & D snug with zero wasted box voids
h_C_draw = ROW1_BOT - LEAF1_TOP
h_F_draw = ROW1_BOT - F_TOP

# Row 2: crisp gap below Row 1 AND mandatory >= 24 px gap between Row-2 section headers and card tops!
ROW2_HDR_TOP = ROW1_BOT + 18
ROW2_HDR_H = 28
ROW2_ARROW_GAP = 24  # Mandatory >= 24 px clearance between Row-2 section headers and card tops!
LEAF2_TOP = ROW2_HDR_TOP + ROW2_HDR_H + ROW2_ARROW_GAP

# Row 2 Column widths: Col 1 Group E (288), Col 2 Group G (464), Col 3 Key & Symbols (276) -> 288+12+464+12+276 = 1052 px!
E_X, E_W = MX, 288
G_X, G_W = E_X + E_W + CG, 464
K_X, K_W = G_X + G_W + CG, W - MX - (G_X + G_W + CG)  # 276 px

# Compute Group G height (split cleanly into II-A [23] and II-B [9] in 3 columns!)
g_iia_ids = [n for n in grp["G"] if M[n]["is_c2a"]]
g_iib_ids = [n for n in grp["G"] if M[n]["is_c2b"]]
rows_iia, cw_g = layout_chips(g_iia_ids, G_W, ncols=3, inner_pad=8, gx=5)
rows_iib, _ = layout_chips(g_iib_ids, G_W, ncols=3, inner_pad=8, gx=5)
G_STEP = 24.5
G_HEAD_H = 56
G_SUB_H = 19
h_G = G_HEAD_H + G_SUB_H + len(rows_iia) * G_STEP + 6 + G_SUB_H + len(rows_iib) * G_STEP + 32
h_E = calc_card_h(grp["E"], E_W, ncols=2, head_h=60)
ROW2_CARD_H = max(h_E, h_G)
ROW2_BOT = LEAF2_TOP + ROW2_CARD_H

# Footer (2x2 grid at >= 13.3 px)
FOOT_TOP = ROW2_BOT + 12
FOOT_H = 170
H = round(FOOT_TOP + FOOT_H + 12)
assert H <= 1425, f"Figure 7 height {H} exceeds 1425 px NAR 224 mm cap!"

B = Board(W, H, "Figure 7: Choosing an approach and an independent check across all 130 approaches")

# =========================================================================
# HEADER (color-coded ★ / † / ? / ◆)
# =========================================================================
B.text(MX, 10, INNER_W, "Choosing an approach and an independent check", 19.5, 700, INK, "left", 23)
sub_html = (
    f"All {N} approaches partitioned into Groups A–G by task, partial-overlap handling and transform class. "
    f"Gold bar = {n_des} <span style=\"color:{GOLD};font-weight:700\">★</span> designed reliability; "
    f"<span style=\"color:{RED};font-weight:700\">†</span> pre-alignment flag ({n_pre}/{len(C1)} C-I); "
    f"<span style=\"color:{BLUE};font-weight:700\">?</span> unclear pose ({n_unc}: {', '.join(unc_methods)}); "
    f"{bench_diamond_svg(9)} empirically benchmarked ({n_bm}/{N})."
)
B.text(MX, 35, INNER_W, sub_html, 13.3, 400, SUB, "left", 16.5)

# =========================================================================
# TOP ROOT + 4 BRANCH SELECTOR CARDS
# =========================================================================
rc = W / 2
B.polyline([(rc, ROOT_TOP + ROOT_H), (rc, RAIL_Y)], head=False)
B.polyline([(CX[0], RAIL_Y), (CX[3], RAIL_Y)], head=False)
for k in range(4):
    B.polyline([(CX[k], RAIL_Y), (CX[k], TASK_TOP - 2)], head=True)

B.box(
    rc - ROOT_W / 2, ROOT_TOP, ROOT_W, ROOT_H,
    '<span><b>What spatial operation does your biological claim require?</b></span>',
    f"display:flex;align-items:center;justify-content:center;text-align:center;font-size:14.2px;color:#ffffff;background:{INK};border-radius:9px",
)

n_branch1 = sum(len(grp[k]) for k in ("A", "B", "C", "D"))
branches = [
    ("1", "Serial or cross-sample slices", f"Diamonds below → A–D ({n_branch1})", True),
    ("2", "Atlas / CCF or workflow", f"Group E (Row 2 ↓, {len(grp['E'])})", False),
    ("3", "Developmental time points", f"Group F (Col 1 ↓, {len(grp['F'])})", False),
    ("4", "Cohort II: pre-aligned 3D", f"Group G (Row 2 ↓, {len(grp['G'])})", False),
]
for k, (num, t1, t2, active) in enumerate(branches):
    bg = "#E5ECF6" if active else "#EEF1F6"
    bdr = f"1.8px solid {BLUE}" if active else "1px solid #CFD6E2"
    B.box(
        XS[k], TASK_TOP, CW, TASK_H,
        f'<div style="display:flex;align-items:center;gap:8px;width:100%">'
        f'<div style="flex:0 0 22px;height:22px;border-radius:11px;background:{INK};color:#fff;font-size:13.3px;font-weight:700;display:flex;align-items:center;justify-content:center">{num}</div>'
        f'<div style="text-align:left"><div style="font-size:13.4px;font-weight:700;line-height:16px;color:{INK}">{t1}</div>'
        f'<div style="font-size:13.3px;line-height:15.5px;color:{SUB}">{t2}</div></div></div>',
        f"display:flex;align-items:center;padding:4px 8px;background:{bg};border:{bdr};border-radius:9px",
    )

# =========================================================================
# DECISION DIAMONDS (centered orthogonal polyline from Node 1 -> Top Diamond vertex!)
# =========================================================================
d1cx = W / 2
d1cy = D1_TOP + D1_H / 2
d2x = [(CX[0] + CX[1]) / 2, (CX[2] + CX[3]) / 2]
d2cy = D2_TOP + D2_H / 2

# Subtle rounded panel framing ONLY the decision diamond zone
B.box(MX, D1_TOP - 6, INNER_W, (D2_TOP + D2_H) - (D1_TOP - 6) + 6, "",
      "background:#FAFBFC;border:1px dashed #CBD4E1;border-radius:10px")
B.text(
    MX + 10, D1_TOP - 1, 340,
    '<span style="display:inline-block;padding:1px 7px;border-radius:9px;background:#1d2433;color:#fff;font-size:13.3px;font-weight:700;margin-right:5px">1</span>'
    '<b>Cohort I-A &amp; WSI I-B alignment</b>',
    13.3, 400, INK, "left", 17,
)

# Orthogonal polyline from Node 1 bottom center directly into Top Diamond top vertex!
B.polyline([(CX[0], TASK_TOP + TASK_H), (CX[0], D1_TOP - 9), (d1cx, D1_TOP - 9), (d1cx, D1_TOP - 2)], head=True)

# D1 -> D2 orthogonal polylines
B.polyline([(d1cx - D1_W / 2, d1cy), (d2x[0], d1cy), (d2x[0], D2_TOP - 2)], head=True)
B.polyline([(d1cx + D1_W / 2, d1cy), (d2x[1], d1cy), (d2x[1], D2_TOP - 2)], head=True)

# D2 -> Groups A, B, C, D orthogonal polylines
for j, (lx, rx_) in enumerate([(CX[0], CX[1]), (CX[2], CX[3])]):
    B.polyline([(d2x[j] - D2_W / 2, d2cy), (lx, d2cy), (lx, LEAF1_TOP - 2)], head=True)
    B.polyline([(d2x[j] + D2_W / 2, d2cy), (rx_, d2cy), (rx_, LEAF1_TOP - 2)], head=True)

def diamond(cx, top, dw, dh, txt):
    B.box(
        cx - dw / 2, top, dw, dh, f'<span>{txt}</span>',
        "display:flex;align-items:center;justify-content:center;text-align:center;padding:4px 28px;"
        f"font-size:13.3px;line-height:15px;color:{INK};background:#D7DEEA;"
        "clip-path:polygon(50% 0, 100% 50%, 50% 100%, 0 50%)",
    )

diamond(d1cx, D1_TOP, D1_W, D1_H, "<b>Partial-overlap<br>handling reported?</b>")
diamond(d2x[0], D2_TOP, D2_W, D2_H, "<b>Local non-rigid<br>warp needed?</b>")
diamond(d2x[1], D2_TOP, D2_W, D2_H, "<b>Local non-rigid<br>warp needed?</b>")

def yn(x, y, s, w=34):
    B.text(x - w / 2, y, w, s, 13.3, 700, SUB, "center", 15.5)

yn(d1cx - D1_W / 2 - 22, d1cy - 18, "Yes")
yn(d1cx + D1_W / 2 + 22, d1cy - 18, "No")
for j in range(2):
    yn(d2x[j] - D2_W / 2 - 18, d2cy - 18, "Yes")
    yn(d2x[j] + D2_W / 2 + 18, d2cy - 18, "No")

# =========================================================================
# PILL & CARD RENDERERS
# =========================================================================
def render_pill(cx_, y, cw_, ch, n):
    m = M[n]
    bg, bdr_c = chip_colors(m)
    glyph = code_glyph_svg(m["install"], size=9, color=SUB)
    bm_svg = f'<span style="margin-left:3px;display:inline-flex;align-items:center">{bench_diamond_svg(8)}</span>' if m["is_benchmarked"] else ""
    # Compact flag spacing so multi-flag pills have crisp right breathing room
    mk = ""
    if m["cred"]:
        mk += f'<span style="color:{GOLD};font-weight:700;margin-left:2px">★</span>'
    if m["prealign"]:
        mk += f'<span style="color:{RED};font-weight:700;margin-left:2px">†</span>'
    elif m["pose_unaudited"] and m["is_c1"]:
        mk += f'<span style="color:{BLUE};font-weight:700;margin-left:2px">?</span>'
    if n in USER_OVERLAP:
        mk += f'<span style="color:{SUB};font-weight:700;margin-left:2px">‡</span>'
    if m["Transform"] == "Correspondence":
        mk += f'<span style="color:{TEAL};font-weight:700;margin-left:2px">◇</span>'
    if m["is_c1b"]:
        mk += f'<span style="color:{SUB};font-size:{f(TAG_SZ)}px;font-weight:600;margin-left:2px">§</span>'
    if m["is_c1w"]:
        mk += f'<span style="color:{SUB};font-size:{f(TAG_SZ)}px;font-weight:600;margin-left:2px">W</span>'
    nm = esc(m["short"])
    if m["cred"]:
        nm = f"<b>{nm}</b>"
    if m["cred"]:
        bdr_css = f"border:1px solid rgba(181,127,0,0.45);border-left:3.5px solid {GOLD};"
    else:
        bdr_css = f"border:1px solid {bdr_c};"
    inner = (
        f'<span style="display:inline-flex;align-items:center;gap:3px;white-space:nowrap">'
        f'{glyph}<span>{nm}{mk}</span>{bm_svg}</span>'
    )
    B.box(
        cx_, y, cw_, ch, inner,
        f"display:flex;align-items:center;padding:0 4px;font-size:{f(PILL_SZ)}px;line-height:15px;"
        f"color:{INK};background:{bg};border-radius:5px;{bdr_css}",
    )

def draw_gap_bar(x, y, card_w):
    # Solid red circle #C8382D with white bold '!' (matched verbatim in Key!)
    B.box(
        x + 8, y, 18, 18, '<span>!</span>',
        f"display:flex;align-items:center;justify-content:center;font-size:13.3px;font-weight:700;"
        f"color:#ffffff;background:{RED};border-radius:9px",
    )
    B.text(x + 31, y + 1, card_w - 38, "0 designed checks; cross-check", 13.3, 600, RED, "left", 16)

def draw_group_card(x, top, card_w, card_h, g, t1, t2, req_chk, ms, ncols=2, branch_num=None):
    B.box(x, top, card_w, card_h, "", "background:#F6F7F9;border:1px solid #D9DEE7;border-radius:10px")
    n_cred = sum(M[n]["cred"] for n in ms)
    if branch_num:
        B.box(
            x + 8, top + 8, 19, 19, f'<span>{branch_num}</span>',
            f"display:flex;align-items:center;justify-content:center;background:{INK};color:#fff;"
            f"border-radius:10px;font-size:13.3px;font-weight:700",
        )
        B.text(x + 31, top + 5, 22, g, 20, 700, INK, "left", 23)
        t_x = x + 52
        t_w = card_w - 134
    else:
        B.text(x + 9, top + 5, 24, g, 20, 700, INK, "left", 23)
        t_x = x + 32
        t_w = card_w - 114
    B.text(t_x, top + 5, t_w, f"{t1}<br>{t2}", 13.3, 700, INK, "left", 15.0)

    badge_bg = "#FBF0CF" if n_cred else "#F9E2E0"
    badge_fg = "#8A6000" if n_cred else RED
    badge_txt = f"n={len(ms)} · {n_cred}★"
    B.box(
        x + card_w - 79, top + 7, 71, 20, f'<span>{badge_txt}</span>',
        f"display:flex;align-items:center;justify-content:center;background:{badge_bg};color:{badge_fg};"
        f"border-radius:10px;font-size:{f(TAG_SZ)}px;font-weight:700",
    )
    B.text(x + 9, top + 39, card_w - 18, f'<span style="color:{BLUE};font-weight:700">Check:</span> {esc(req_chk)}',
           13.3, 400, SUB, "left", 15.5)

    rows, chip_w = layout_chips(ms, card_w, ncols=ncols)
    for ri, row in enumerate(rows):
        y = top + HEAD_H + ri * CHIP_STEP
        is_span = len(row) == 2 and row[1] == "__SPAN__"
        items = [row[0]] if is_span else row
        for ci, n in enumerate(items):
            cx_ = x + INNER_PAD + (0 if is_span else ci * (chip_w + CHIP_GX))
            cw_ = (card_w - 2 * INNER_PAD) if is_span else chip_w
            render_pill(cx_, y, cw_, CHIP_H, n)

    if n_cred == 0:
        draw_gap_bar(x, top + card_h - 25, card_w)

# =========================================================================
# ROW 1: Groups A (+ stacked F in Col 1), B, C, D
# =========================================================================
draw_group_card(XS[0], LEAF1_TOP, CW, h_A, "A", "Partial overlap,", "local non-rigid warp",
                "Inspect folds & margin masks", grp["A"])
# Subtle Branch 3 divider cue between Group A and stacked Group F
B.box(XS[0] + 6, LEAF1_TOP + h_A + 6, CW - 12, 1, "", "background:#CBD4E1")
draw_group_card(XS[0], F_TOP, CW, h_F_draw, "F", "Developmental", "time coupling",
                "Independent fate maps/reps", grp["F"], branch_num="3")

draw_group_card(XS[1], LEAF1_TOP, CW, h_B, "B", "Partial overlap,", "no local warp",
                "Sweep overlap cutoffs (s)", grp["B"])
draw_group_card(XS[2], LEAF1_TOP, CW, h_C_draw, "C", "Full/unstated overlap,", "local non-rigid warp",
                "Reserve landmarks & folds", grp["C"])
draw_group_card(XS[3], LEAF1_TOP, CW, h_D, "D", "Full/unstated overlap,", "no local warp",
                "Test rotations & reflections", grp["D"])

# =========================================================================
# ROW 2: Group E (13) | Group G (32: II-A 23 + II-B 9) | Key & Symbols
# =========================================================================
def draw_row2_hdr(x, w, num, title):
    B.box(
        x, ROW2_HDR_TOP, w, ROW2_HDR_H,
        f'<div style="display:flex;align-items:center;gap:8px;width:100%">'
        f'<div style="flex:0 0 21px;height:21px;border-radius:10.5px;background:{INK};color:#fff;font-size:13.3px;font-weight:700;display:flex;align-items:center;justify-content:center">{num}</div>'
        f'<div style="font-size:13.4px;font-weight:700;color:{INK}">{title}</div></div>',
        "display:flex;align-items:center;padding:4px 10px;background:#E9EDF3;border-radius:8px",
    )
    # Full >= 24 px vertical arrow into card top
    B.polyline([(x + w / 2, ROW2_HDR_TOP + ROW2_HDR_H), (x + w / 2, LEAF2_TOP - 2)], head=True)

# Col 1: Group E
draw_row2_hdr(E_X, E_W, "2", f"Atlas / CCF & workflows ({len(grp['E'])})")
draw_group_card(E_X, LEAF2_TOP, E_W, ROW2_CARD_H, "E", "Atlas / CCF & workflows,", "multimodal registration",
                "Reserve landmarks & edit log", grp["E"])

# Col 2: Group G (explicitly divided into II-A [23] and II-B [9]!)
draw_row2_hdr(G_X, G_W, "4", f"Cohort II: pre-aligned 3D models ({len(grp['G'])})")
B.box(G_X, LEAF2_TOP, G_W, ROW2_CARD_H, "", "background:#F6F7F9;border:1px solid #D9DEE7;border-radius:10px")
B.text(G_X + 10, LEAF2_TOP + 5, 24, "G", 20, 700, INK, "left", 23)
B.text(G_X + 34, LEAF2_TOP + 6, G_W - 125,
       f"Cohort II: pre-aligned 3D ({len(C2A)} II-A + {len(C2B)} II-B)", 13.4, 700, INK, "left", 16)
B.box(
    G_X + G_W - 81, LEAF2_TOP + 6, 72, 20, f'<span>n={len(grp["G"])} · 0★</span>',
    f"display:flex;align-items:center;justify-content:center;background:#F9E2E0;color:{RED};"
    f"border-radius:10px;font-size:{f(TAG_SZ)}px;font-weight:700",
)
B.text(G_X + 10, LEAF2_TOP + 33, G_W - 20,
       f'<span style="color:{BLUE};font-weight:700">Check:</span> Perturb input pose &amp; beat nearest-slice RNA baseline',
       13.3, 400, SUB, "left", 16)

# Sub-block II-A
gy_a = LEAF2_TOP + G_HEAD_H
B.text(G_X + 10, gy_a, G_W - 20, f"<b>II-A: Tissue / RNA prediction ({len(C2A)})</b>", 13.3, 700, INK, "left", 16)
for ri, row in enumerate(rows_iia):
    y_p = gy_a + G_SUB_H + ri * G_STEP
    for ci, n in enumerate(row):
        render_pill(G_X + 8 + ci * (cw_g + 5), y_p, cw_g, CHIP_H - 0.5, n)

# Sub-block II-B
gy_b = gy_a + G_SUB_H + len(rows_iia) * G_STEP + 6
B.box(G_X + 10, gy_b - 3, G_W - 20, 1, "", "background:#D9DEE7")
B.text(G_X + 10, gy_b + 1, G_W - 20, f"<b>II-B: Domains / deconvolution ({len(C2B)})</b>", 13.3, 700, INK, "left", 16)
for ri, row in enumerate(rows_iib):
    y_p = gy_b + G_SUB_H + 1 + ri * G_STEP
    for ci, n in enumerate(row):
        render_pill(G_X + 8 + ci * (cw_g + 5), y_p, cw_g, CHIP_H - 0.5, n)

draw_gap_bar(G_X, LEAF2_TOP + ROW2_CARD_H - 25, G_W)

# Col 3: Key & Symbols (spans ROW2_HDR_TOP .. ROW2_BOT)
K_H = ROW2_BOT - ROW2_HDR_TOP
B.box(K_X, ROW2_HDR_TOP, K_W, K_H, "", "background:#FAFAF8;border:1px solid #D9DEE7;border-radius:10px")
px = K_X + 11
pw = K_W - 22
cy = ROW2_HDR_TOP + 10

B.text(px, cy, pw, f"Key &amp; symbols (all {N})", 14.5, 700, INK, "left", 18)
cy += 22
B.text(px, cy, pw, "Fill = required input", 13.3, 700, SUB, "left", 15.5)
cy += 16
B.text(px, cy, pw, "Precedence: manual &gt; image &gt; labels", 13.3, 400, SUB, "left", 15.5)
cy += 21

for key_f, desc_f in [
    ("none", "No extra input required"),
    ("lab",  "Labels consumed in fitting"),
    ("img",  "Image or 3D atlas required"),
    ("man",  "Manual landmarks required"),
]:
    bg_f, bdr_f = FILL_STYLE[key_f]
    B.box(px, cy + 1, 18, 13, "", f"background:{bg_f};border:1.2px solid {bdr_f};border-radius:3px")
    B.text(px + 24, cy, pw - 24, desc_f, 13.3, 400, INK, "left", 15.5)
    cy += 19.0

cy += 4
B.text(px, cy, pw, f"Prefix = software route ({N})", 13.3, 700, SUB, "left", 15.5)
cy += 17
inst_items = [
    ("pip/conda", f"pip/conda ({n_pip})"),
    ("Source",    f"Source ({n_src})"),
    ("Scripts",   f"Scripts ({n_scr})"),
    ("None found", f"None/empty ({n_noc})"),
]
half_k = pw / 2
for idx_i, (inst_k, inst_lbl) in enumerate(inst_items):
    r_i, c_i = divmod(idx_i, 2)
    ix_ = px + c_i * half_k
    iy_ = cy + r_i * 18.5
    B.text(
        ix_, iy_, half_k,
        f'<span style="display:inline-flex;align-items:center;gap:4px">{code_glyph_svg(inst_k, 10, SUB)}<span>{inst_lbl}</span></span>',
        13.3, 400, INK, "left", 16,
    )
cy += 40

B.text(px, cy, pw, "Border &amp; suffix flags", 13.3, 700, SUB, "left", 15.5)
cy += 18
# Gold bar item
B.box(px, cy + 1, 18, 14, "", f"background:#FFFFFF;border:1px solid rgba(181,127,0,0.45);border-left:3.5px solid {GOLD};border-radius:3px")
B.text(px + 24, cy, pw - 24, f'<span style="color:{GOLD};font-weight:700">★</span> <b>Designed rel. ({n_des}/{N})</b>', 13.3, 400, INK, "left", 15.5)
cy += 19.5

# Empirically benchmarked teal diamond item (explicitly noting 0/23 II-A!)
B.text(
    px, cy, pw,
    f'<span style="display:inline-flex;align-items:center;width:24px">{bench_diamond_svg(10)}</span>'
    f'Benchmarked ({n_bm}/{N}; {n_bm_iia}/{len(C2A)} II-A)',
    13.3, 400, INK, "left", 16,
)
cy += 20

flag_rows = [
    (f'<span style="color:{RED};font-weight:700">†</span>', f"Pre-align flag ({n_pre}/{len(C1)} C-I)", 19.5),
    (f'<span style="color:{BLUE};font-weight:700">?</span>', f"Unclear pose ({n_unc}: {', '.join(unc_methods)})", 19.5),
    (f'<span style="color:{SUB};font-weight:700">‡</span>', "User overlap (PASTE2, SLAT)", 19.5),
    (f'<span style="color:{TEAL};font-weight:700">◇</span>', f"Match-only; no warp ({n_corr})", 19.5),
    (f'<span style="color:{SUB};font-weight:700">§/W</span>', f"I-B ({n_c1b}) · I-W workflow ({n_c1w})", 20),
]
for sym_h, desc_h, dy_f in flag_rows:
    B.text(px, cy, pw, f'<span style="display:inline-block;width:30px">{sym_h}</span>{desc_h}', 13.3, 400, INK, "left", 16)
    cy += dy_f

# Key '!' inside the EXACT SAME solid red circle #C8382D used in Groups C, E, F, G!
B.box(
    px, cy + 1, 17, 17, '<span>!</span>',
    f"display:flex;align-items:center;justify-content:center;font-size:13.3px;font-weight:700;"
    f"color:#ffffff;background:{RED};border-radius:8.5px",
)
B.text(px + 24, cy + 1, pw - 24, "0 designed checks (C, E, F, G)", 13.3, 600, RED, "left", 16)

# =========================================================================
# FOOTER: Four questions before interpreting spatial RNA maps (2×2 grid)
# =========================================================================
B.box(MX, FOOT_TOP, INNER_W, FOOT_H, "", "background:#F2F5FA;border:1px solid #CFD6E2;border-radius:10px")
B.text(MX + 14, FOOT_TOP + 8, INNER_W - 28, "Four questions before interpreting spatial RNA maps", 14.5, 700, INK, "left", 18)

gates = [
    ("1. Disrupted or necrotic FFPE anatomy?",
     f"{n_hom}/{N} ({pct_int(n_hom, N)}%) rely on similar anatomy; only <b>3d-OT</b>, <b>SLAT</b> and <b>AlignDG</b> waive it "
     f"(plus containers <b>SpatialData</b> and <b>SpatialVista</b>)."),
    ("2. Sharp 10–50 µm interface or single cells?",
     "Check independent landmarks near the boundary; report residual error in µm, cryosection thickness and cell size."),
    ("3. Sparse cross-modal chromatin/protein/MALDI?",
     f"{len(cp_c1_nb)}/{len(cp_c1_expr)} expression-using Cohort I cross-platform tools ({len(cp_all_nb)}/{len(cp_all_expr)} across all {N}) "
     f"lack batch adjustment; verify shared features or histology."),
    (f"4. Using Cohort II 3D models (Group G, {len(grp['G'])})?",
     "All treat supplied coordinates as fixed; perturb upstream pose 1–2× and beat nearest-section and linear RNA baselines."),
]

FGX = 12
FGY = 8
FCW = (INNER_W - 28 - FGX) / 2   # 506 px
FCH = 61
for gi, (gh, gd) in enumerate(gates):
    r_g, c_g = divmod(gi, 2)
    fx = MX + 14 + c_g * (FCW + FGX)
    fy = FOOT_TOP + 31 + r_g * (FCH + FGY)
    B.box(fx, fy, FCW, FCH, "", "background:#ffffff;border:1px solid #DCE3EE;border-radius:7px")
    B.text(
        fx + 10, fy + 5, FCW - 20,
        f'<b style="color:{INK}">{gh}</b><br><span style="color:{SUB}">{gd}</span>',
        13.3, 400, INK, "left", 16.0,
    )

print("Fig 7 saved:", B.save("Figure7_decision_guide.html"), "bytes", W, H)
