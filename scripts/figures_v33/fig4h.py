# Figure 4 (Stage 2B-2): Native 170 mm 3-column assumptions & evaluation matrix (Tier B: W = 1080 px, 1 px = 0.4462 pt).
# 100% data-driven from unified_coding_130.csv and stats_summary_130.json.
# Fixes F4-1..F4-5: dedicated 4-swatch Transform palette (matching cells & Cohort-I spark-bar),
# deduplicated top Global Share summary strip, explicit Cohort II-A / II-B split,
# crisp N/A (#F3F4F6 + centered en-dash), row-guide hairlines, SVG dot-in-cell legend swatches.
import math
from collections import Counter
from common import (
    Board,
    CLASS,
    load,
    load_stats,
    pct_int,
    tw,
    esc,
    INK,
    SUB,
    RULE,
)

M_DATA = load()
S = load_stats()
V = list(M_DATA.values())
N = len(V)
C1 = [m for m in V if m["is_c1"]]
C2 = [m for m in V if m["is_c2"]]
C2A = [m for m in C2 if m["is_c2a"]]
C2B = [m for m in C2 if m["is_c2b"]]
assert len(C1) + len(C2) == N and len(C2A) + len(C2B) == len(C2)

# Ordinal blue scale (3 = stricter assumption / weaker evidence -> 1 = more flexible / stronger)
R_COL = {1: "#86b6ef", 2: "#2a78d6", 3: "#104281"}
DOT_COL = {1: "#0d366b", 2: "#ffffff", 3: "#ffffff"}

# Distinct Unstated (?) vs N/A (–) cells
NSF_BG, NSF_FG = "#E1E0D9", "#52514e"
NA_BG, NA_FG = "#F3F4F6", "#9AA3B2"

# Dedicated high-distinction 4-swatch categorical Transform palette (cells AND spark-bar!)
CAT_STYLE = {
    "R": ("#D4DEEC", "#1d2433", "Rigid"),
    "A": ("#AFC2DE", "#1d2433", "Affine/sim."),
    "N": ("#5D7FA8", "#ffffff", "Non-rigid"),
    "C": ("#F0D3A0", "#5A3604", "Corresp."),
}

# Concise workflow display labels matching Dec 13 readability
FIG4_SHORT = {
    "ANTsX MERFISH-to-CCFv3 workflow": "ANTsX MERFISH",
    "Zhang MERFISH-to-Nissl-to-CCF workflow": "Zhang MERFISH",
    "Yamazaki functional-imaging-to-EASI-FISH workflow": "Yamazaki EASI-FISH",
}


def row_label(m):
    base = FIG4_SHORT.get(m["name"], m["short"])
    sfx = " §" if m["is_c1b"] else (" W" if m["is_c1w"] else "")
    return base + sfx


def L(level, inferred, desc):
    return (level, inferred, desc)


def c_struct(m):
    v = m["Similar_Structure"]
    if v == "Required (stated)": return L(3, False, "required, stated by authors")
    if v == "Required (implicit)": return L(3, True, "required, implicit in math/code")
    if v == "Not required": return L(1, False, "not required (waived)")
    if v == "Not stated": return L("?", False, "not stated")
    raise ValueError(f"Unexpected Similar_Structure: {v!r}")


def c_overlap(m):
    v = m["Overlap"]
    if v == "Full (assumed)": return L(3, False, "full overlap assumed")
    if v == "Partial (user-set)": return L(2, False, "partial overlap, user cutoff")
    if v == "Partial (auto)": return L(1, False, "partial overlap automatic")
    if v == "Not stated": return L("?", False, "not stated")
    if v == "NA": return L(0, False, "not applicable")
    raise ValueError(f"Unexpected Overlap: {v!r}")


def c_start(m):
    v = m["Starting_Pose"]
    inf = m["Pose_Evidence_Type"] in ("Source code", "Review inference")
    if v == "Needs pre-align": return L(3, inf, "needs pre-alignment" + (" (code/inf.)" if inf else " (stated)"))
    if v == "Insensitive": return L(1, inf, "pose-insensitive" + (" (code/inf.)" if inf else ""))
    if v == "Unclear": return L("?", False, "unclear")
    if v == "NA": return L(0, False, "not applicable (Cohort II)")
    raise ValueError(f"Unexpected Starting_Pose: {v!r}")


def c_transform(m):
    return {
        "Rigid": L("R", False, "rigid transform"),
        "Affine/similarity": L("A", False, "affine or similarity transform"),
        "Non-rigid": L("N", False, "non-rigid warp"),
        "Correspondence": L("C", False, "correspondences only"),
        "Not stated": L("?", False, "not stated"),
        "None (Cohort II)": L(0, False, "no transform (Cohort II)"),
    }[m["Transform"]]


def c_batch(m):
    v = m["Batch_Handling"]
    if v == "Not handled": return L(3, False, "no adjustment recorded")
    if v == "Pre-proc.": return L(2, False, "external preprocessing")
    if v == "In model": return L(1, False, "in the model")
    if v == "No expr.": return L(0, False, "no expression input")
    raise ValueError(f"Unexpected Batch_Handling: {v!r}")


def c_labels(m):
    return L(3, False, "used in fitting") if m["Uses_Labels"] == "Yes" else L(1, False, "not used in fitting")


def c_image(m):
    if m["img_mode"] == "Required": return L(3, False, "required")
    if m["img_mode"] == "Optional": return L(2, False, "optional")
    return L(1, False, "not used")


def c_manual(m):
    if m["man_mode"] == "Required": return L(3, False, "required")
    if m["man_mode"] == "Optional": return L(2, False, "optional")
    return L(1, False, "not used")


def c_prior(m):
    return L(3, False, "uses pre-aligned input (Cohort II)") if m["is_c2"] else L(0, False, "self-aligning (Cohort I)")


def c_ref(m):
    return {
        "None": L(3, False, "no quantitative test"),
        "Surrogate": L(2, False, "surrogate only"),
        "Known answer": L(1, False, "known answer"),
    }[m["Eval_Truth"]]


def c_pert(m):
    return L(3, False, "no perturbation test") if m["Perturbation"] == "No" else L(1, False, "perturbation test reported")


def c_agree(m):
    if m["Eval_Truth"] == "None" or m["Annot_Agreement"] == "NA":
        return L(0, False, "no quantitative test")
    if m["Annot_Agreement"] == "Yes" and m["Eval_Truth"] == "Surrogate":
        return L(3, False, "label agreement without known answer")
    if m["Annot_Agreement"] == "Yes":
        return L(2, False, "label agreement with known answer")
    return L(1, False, "no label score")


def c_diag(m):
    if m["Reliability"] == "None": return L(3, False, "none recorded")
    if m["Reliability"] == "Incidental": return L(2, False, "incidental")
    return L(1, False, "designed diagnostic")


# Exact 13 columns matching Dec 13 names & Table S4 (9 Inputs & assumptions + 4 Evidence)
COLS = [
    ("Similar anatomy", "Anat.", c_struct),
    ("Overlap", "Ovlp.", c_overlap),
    ("Starting pose", "Pose", c_start),
    ("Transform", "Trans.", c_transform),
    ("Batch effects", "Batch", c_batch),
    ("Cell labels", "Labels", c_labels),
    ("Image or atlas", "Image", c_image),
    ("Manual input", "Manual", c_manual),
    ("Prior alignment", "Prior", c_prior),
    ("Reference", "Ref.", c_ref),
    ("Perturbation", "Pert.", c_pert),
    ("Label agreement", "Agr.", c_agree),
    ("Diagnostic", "Diag.", c_diag),
]
NA_SPLIT = 9  # 9 inputs/assumptions | 4 evidence


def by_filter(pred):
    return sorted([m for m in V if pred(m)], key=lambda m: row_label(m).lower())


# Dynamic balanced 3-column grouping: Col 1 (42 C-I) | Col 2 (43 C-I) | Col 3 (13 C-I + 23 II-A + 9 II-B)
COL1_GROUPS = [
    ("Image registration", "Image registration", by_filter(lambda m: m["is_c1"] and m["principle"] == "Image registration")),
    ("Gaussian processes", CLASS["Gaussian processes"]["en"], by_filter(lambda m: m["is_c1"] and m["principle"] == "Gaussian processes")),
    ("3D graph models", "3D graph models", by_filter(lambda m: m["is_c1"] and m["principle"] == "3D graph models")),
]
COL2_GROUPS = [
    ("Optimal transport", "Optimal transport", by_filter(lambda m: m["is_c1"] and m["principle"] == "Optimal transport")),
    ("Point-set registration", "Point-set registration", by_filter(lambda m: m["is_c1"] and m["principle"] == "Point-set registration")),
    ("Neural fields & generative models", "Neural fields & gen.", by_filter(lambda m: m["is_c1"] and m["principle"] == "Neural fields & generative models")),
]
COL3_C1_GROUPS = [
    ("Embedding matching", "Embedding matching", by_filter(lambda m: m["is_c1"] and m["principle"] == "Embedding matching")),
]

# Cohort II ordered by Principle group then alphabetically, explicitly split into II-A and II-B
C2_PRINC_ORDER = {
    "Neural fields & generative models": 0,
    "3D graph models": 1,
    "Optimal transport": 2,
    "Gaussian processes": 3,
}
C2A_ROWS = sorted(C2A, key=lambda m: (C2_PRINC_ORDER.get(m["principle"], 9), row_label(m).lower()))
C2B_ROWS = sorted(C2B, key=lambda m: (C2_PRINC_ORDER.get(m["principle"], 9), row_label(m).lower()))

n_col1 = sum(len(g[2]) for g in COL1_GROUPS)
n_col2 = sum(len(g[2]) for g in COL2_GROUPS)
n_col3_c1 = sum(len(g[2]) for g in COL3_C1_GROUPS)
assert n_col1 + n_col2 + n_col3_c1 == len(C1)
assert len(C2A_ROWS) + len(C2B_ROWS) == len(C2)

# Precompute column counts across all 130 AND Cohort I
cnt_all = [Counter() for _ in COLS]
cnt_c1 = [Counter() for _ in COLS]
for m in V:
    for i, (_, _, fn) in enumerate(COLS):
        lev, inf, _ = fn(m)
        cnt_all[i][(lev, inf)] += 1
        if m["is_c1"]:
            cnt_c1[i][(lev, inf)] += 1


def csum(cnt, ci, lev):
    return cnt[ci][(lev, False)] + cnt[ci][(lev, True)]


# Layout constants (Tier B: W = 1080 px, 1 px = 0.4462 pt -> 13.4 px = 5.98 pt, 12.4 px = 5.53 pt)
W, H = 1080, 1425
ML = 10
FS_BODY = 13.4   # 5.98 pt (>= 5.90 pt floor)
FS_CELL = 12.4   # 5.53 pt (>= 5.50 pt floor for micro-cells & %)
PITCH = 17.3
CS = 15.8
BGAP = 5.0
RP = 17.3        # row pitch


def colx(i):
    return i * PITCH + (BGAP if i >= NA_SPLIT else 0.0)


CW = colx(len(COLS) - 1) + CS  # 222.2 px
NW = [146.0, 94.0, 94.0]
NGAP = 5.0
PGAP = 11.0
X0 = [float(ML)]
XC = [X0[0] + NW[0] + NGAP]
X0.append(XC[0] + CW + PGAP)
XC.append(X0[1] + NW[1] + NGAP)
X0.append(XC[1] + CW + PGAP)
XC.append(X0[2] + NW[2] + NGAP)

B = Board(W, H, "Figure 4: Assumptions and reported evaluations across 130 approaches")

# ==============================================================================
# TITLE & SUBTITLE
# ==============================================================================
B.text(ML, 8, W - 2 * ML, f"What the {N} approaches assume and how they were evaluated", 20.5, 700, INK, lh=24)
B.text(
    ML, 33, W - 2 * ML,
    f"Cohort I aligns or matches ({len(C1)}: {S['cohorts_130']['I-A']} I-A, {S['cohorts_130']['I-B']} I-B §, "
    f"{S['cohorts_130']['I-W']} I-W W). Cohort II models pre-aligned 3D inputs ({len(C2)}: {len(C2A)} II-A, {len(C2B)} II-B). "
    "Darker blue = stricter assumption or weaker evaluation.",
    FS_BODY, 400, SUB, lh=17,
)

# ==============================================================================
# DEDUPLICATED TOP GLOBAL SHARE SUMMARY STRIP (ONCE across all 13 columns!)
# ==============================================================================
SH_Y, SH_H = 52, 52
B.box(ML, SH_Y, W - 2 * ML, SH_H, "", "background: #F6F8FB; border: 1px solid #D5DCE6; border-radius: 7px;")
B.text(ML + 8, SH_Y + 7, 94, "Global share", FS_BODY, 700, INK, "left", 16)
B.text(ML + 8, SH_Y + 26, 94, "(applicable n)", FS_BODY, 400, SUB, "left", 16)

SLOT_X0 = ML + 104
SLOT_GAP = 10.0
SLOT_W = (W - ML - 6 - SLOT_X0 - SLOT_GAP) / float(len(COLS))  # ~72.8 px per column
n_expr_all = sum(m["Batch_Handling"] != "No expr." for m in V)
n_quant_all = sum(m["Eval_Truth"] != "None" for m in V)

for i, (full_nm, short_nm, _) in enumerate(COLS):
    sx = SLOT_X0 + i * SLOT_W + (SLOT_GAP if i >= NA_SPLIT else 0.0)
    if i == NA_SPLIT:
        B.box(sx - SLOT_GAP / 2.0, SH_Y + 6, 1, SH_H - 12, "", "background: #CBD3DF;")
    # Short column header
    B.text(sx, SH_Y + 4, SLOT_W - 2, short_nm, FS_BODY, 600, INK, "center", 15.5)

    # Exact denominator & segments per column
    if i == 3:
        # Transform: Cohort I (n = len(C1) = 98) with exact 4-swatch categorical hexes!
        denom = len(C1)
        segs = [
            (csum(cnt_c1, i, "N"), CAT_STYLE["N"][0]),
            (csum(cnt_c1, i, "R"), CAT_STYLE["R"][0]),
            (csum(cnt_c1, i, "A"), CAT_STYLE["A"][0]),
            (csum(cnt_c1, i, "C"), CAT_STYLE["C"][0]),
            (csum(cnt_c1, i, "?"), NSF_BG),
        ]
        pct_str = f"{pct_int(csum(cnt_c1, i, 'N'), denom)}% N"
        pct_col = INK
    elif i in (1, 2):
        # Overlap & Starting pose: Cohort I (n = len(C1) = 98)
        denom = len(C1)
        segs = [
            (csum(cnt_c1, i, 3), R_COL[3]),
            (csum(cnt_c1, i, 2), R_COL[2]),
            (csum(cnt_c1, i, 1), R_COL[1]),
            (csum(cnt_c1, i, "?"), NSF_BG),
            (csum(cnt_c1, i, 0), NA_BG),
        ]
        pct_str = f"{pct_int(csum(cnt_c1, i, 3), denom)}%"
        pct_col = R_COL[3]
    elif i == 4:
        # Batch effects: expression-using (n = 99)
        denom = n_expr_all
        segs = [
            (csum(cnt_all, i, 3), R_COL[3]),
            (csum(cnt_all, i, 2), R_COL[2]),
            (csum(cnt_all, i, 1), R_COL[1]),
        ]
        pct_str = f"{pct_int(csum(cnt_all, i, 3), denom)}%"
        pct_col = R_COL[3]
    elif i == 11:
        # Label agreement: quantitative eval (n = 121)
        denom = n_quant_all
        segs = [
            (csum(cnt_all, i, 3), R_COL[3]),
            (csum(cnt_all, i, 2), R_COL[2]),
            (csum(cnt_all, i, 1), R_COL[1]),
        ]
        pct_str = f"{pct_int(csum(cnt_all, i, 3), denom)}%"
        pct_col = R_COL[3]
    else:
        # All 130 approaches
        denom = N
        segs = [
            (csum(cnt_all, i, 3), R_COL[3]),
            (csum(cnt_all, i, 2), R_COL[2]),
            (csum(cnt_all, i, 1), R_COL[1]),
            (csum(cnt_all, i, "?"), NSF_BG),
            (csum(cnt_all, i, 0), NA_BG),
        ]
        pct_str = f"{pct_int(csum(cnt_all, i, 3), denom)}%"
        pct_col = R_COL[3]

    # Horizontal stacked spark-bar (w = 58 px, h = 11 px)
    bw_tot = 58.0
    bx0 = sx + (SLOT_W - 2 - bw_tot) / 2.0
    by0 = SH_Y + 22
    cur_x = bx0
    for val_s, col_s in segs:
        if val_s <= 0:
            continue
        w_s = bw_tot * val_s / float(denom)
        B.box(cur_x, by0, max(1.0, w_s), 11, "", f"background: {col_s};")
        cur_x += w_s
    B.box(bx0, by0, bw_tot, 11, "", "background: transparent; border: 1px solid #BFC8D6; border-radius: 2.5px;")
    B.text(sx, SH_Y + 35, SLOT_W - 2, pct_str, FS_CELL, 700, pct_col, "center", 15)


# ==============================================================================
# VERTICAL (-90 deg) COLUMN HEADERS & GROUP STRIPS ABOVE ALL 3 PANELS
# ==============================================================================
HDR_BASE_Y = 216
STRIP_Y, STRIP_H = 219, 19
MAT_Y0 = 242
ANG = -90

for p in range(3):
    xc = XC[p]
    for i, (full_nm, _, _) in enumerate(COLS):
        cx = xc + colx(i) + CS / 2.0
        # At rotate(-90deg) with transform-origin: 0 100%, a 14px-tall box placed at left=cx+7
        # occupies horizontal strip [cx-7, cx+7] cleanly centered over column cx with ZERO overlap!
        B.add(
            f'<div style="position: absolute; left: {cx + 7.0:.1f}px; top: {HDR_BASE_Y - 14}px; '
            f'height: 14px; line-height: 14px; font-size: {FS_BODY}px; font-weight: 600; color: {INK}; '
            f'white-space: nowrap; transform: rotate({ANG}deg); transform-origin: 0 100%;">{esc(full_nm)}</div>'
        )
    for a_i, b_i, grp_lab in ((0, NA_SPLIT - 1, "Inputs & assumptions"), (NA_SPLIT, len(COLS) - 1, "Evidence")):
        x1 = xc + colx(a_i)
        x2 = xc + colx(b_i) + CS
        B.box(
            x1, STRIP_Y, x2 - x1, STRIP_H, esc(grp_lab),
            f"display: flex; align-items: center; justify-content: center; background: #EEF1F5; "
            f"border-radius: 4px; font-size: {FS_BODY}px; font-weight: 700; color: {SUB};",
        )


# ==============================================================================
# MATRIX RENDERER (with light row-guide hairlines & crisp N/A en-dash cells)
# ==============================================================================
def draw_banner(p, y, txt, accent=INK, bg="#F1F3F7"):
    w_tot = NW[p] + NGAP + CW
    B.box(
        X0[p], y, w_tot, 20, f"<span>{txt}</span>",
        f"display: flex; align-items: center; padding: 0 7px; background: {bg}; "
        f"border-left: 3.5px solid {accent}; border-radius: 4px; font-size: {FS_BODY}px; "
        f"font-weight: 700; white-space: nowrap; color: {INK};",
    )
    return y + 22


def draw_method_row(p, y, m, show_princ_dot=False):
    xc = XC[p]
    # Light row-guide hairline across full row span
    B.box(X0[p], y + RP - 1.0, NW[p] + NGAP + CW, 0.7, "", "background: #ECEFF4;")

    lbl = row_label(m)
    if show_princ_dot:
        pcol = CLASS[m["principle"]]["dark"]
        # Right-aligned method name with tiny colored Principle dot immediately left of text
        tw_lbl = tw(lbl, FS_BODY)
        dot_x = X0[p] + NW[p] - tw_lbl - 11
        B.box(dot_x, y + 4.5, 7, 7, "", f"background: {pcol}; border-radius: 3.5px;")
    B.text(X0[p], y + 0.5, NW[p], esc(lbl), FS_BODY, 400, INK, "right", 15.5)

    for i, (col_nm, _, fn) in enumerate(COLS):
        lev, inf, desc = fn(m)
        x = xc + colx(i)
        if lev == 0:
            # Explicit N/A cell (#F3F4F6 with centered en-dash –)
            B.box(
                x, y, CS, CS, "–",
                f"display: flex; align-items: center; justify-content: center; background: {NA_BG}; "
                f"border-radius: 3px; font-size: {FS_CELL}px; font-weight: 400; line-height: 12px; color: {NA_FG};",
            )
        elif lev == "?":
            B.box(
                x, y, CS, CS, "?",
                f"display: flex; align-items: center; justify-content: center; background: {NSF_BG}; "
                f"border-radius: 3px; font-size: {FS_CELL}px; font-weight: 700; line-height: 12px; color: {NSF_FG};",
            )
        elif lev in CAT_STYLE:
            bg_c, fg_c, _ = CAT_STYLE[lev]
            B.box(
                x, y, CS, CS, lev,
                f"display: flex; align-items: center; justify-content: center; background: {bg_c}; "
                f"border-radius: 3px; font-size: {FS_CELL}px; font-weight: 700; line-height: 12px; color: {fg_c};",
            )
        else:
            inner = (
                f'<div style="width: 5.5px; height: 5.5px; border-radius: 3px; background: {DOT_COL[lev]};"></div>'
                if inf else ""
            )
            B.box(
                x, y, CS, CS, inner,
                f"display: flex; align-items: center; justify-content: center; background: {R_COL[lev]}; border-radius: 3px;",
            )
    return y + RP


def draw_c1_group(p, y, cls_key, title_en, ms):
    col = CLASS[cls_key]["dark"]
    B.box(X0[p], y + 4.5, 9.5, 9.5, "", f"background: {col}; border-radius: 5px;")
    B.text(
        X0[p] + 14, y + 1, NW[p] + NGAP + CW - 14,
        f"<b>{esc(title_en)}</b> ({len(ms)})",
        FS_BODY, 400, INK, "left", 16.5,
    )
    y += 19
    for m in ms:
        y = draw_method_row(p, y, m, show_princ_dot=False)
    return y


# Render Column 1 (Cohort I: 42)
y1 = draw_banner(0, MAT_Y0, f"Cohort I · {n_col1} of {len(C1)} approaches")
for gi, (ck, ttl, ms) in enumerate(COL1_GROUPS):
    if gi:
        y1 += 5
    y1 = draw_c1_group(0, y1, ck, ttl, ms)

# Render Column 2 (Cohort I: 43)
y2 = draw_banner(1, MAT_Y0, f"Cohort I · {n_col2} of {len(C1)} approaches")
for gi, (ck, ttl, ms) in enumerate(COL2_GROUPS):
    if gi:
        y2 += 5
    y2 = draw_c1_group(1, y2, ck, ttl, ms)

# Render Column 3 (Cohort I: 13 + Cohort II-A: 23 + Cohort II-B: 9)
y3 = draw_banner(2, MAT_Y0, f"Cohort I · {n_col3_c1} of {len(C1)} approaches")
for gi, (ck, ttl, ms) in enumerate(COL3_C1_GROUPS):
    if gi:
        y3 += 5
    y3 = draw_c1_group(2, y3, ck, ttl, ms)

y3 += 8
y3 = draw_banner(
    2, y3, f"Cohort II-A: Tissue / RNA prediction ({len(C2A_ROWS)})",
    accent=CLASS["Neural fields & generative models"]["dark"], bg="#F8EEF3",
)
for m in C2A_ROWS:
    y3 = draw_method_row(2, y3, m, show_princ_dot=True)

y3 += 6
y3 = draw_banner(
    2, y3, f"Cohort II-B: Domains / deconvolution ({len(C2B_ROWS)})",
    accent=CLASS["3D graph models"]["dark"], bg="#F7F3E6",
)
for m in C2B_ROWS:
    y3 = draw_method_row(2, y3, m, show_princ_dot=True)

MAT_BOT = max(y1, y2, y3)

# Compact denominator & Cohort II Principle-dot note box cleanly tucked beneath Col 1 & Col 2
NOTE_W = (XC[1] + CW) - X0[0]
NOTE_H = 40
NOTE_Y = max(y1, y2) + 5
MAT_BOT = max(MAT_BOT, NOTE_Y + NOTE_H)
B.box(
    X0[0], NOTE_Y, NOTE_W, NOTE_H, "",
    "background: #F6F8FB; border: 1px solid #DDE3EC; border-radius: 6px;",
)
line1_plain = f"Top share n: Overlap/Pose/Transform = {len(C1)} (C-I) · Batch = {n_expr_all} (expr.) · Agr. = {n_quant_all} (quant.) · others = {N}."
assert tw(line1_plain, FS_BODY) < NOTE_W - 18, f"Note line 1 wraps: {tw(line1_plain, FS_BODY):.1f} vs {NOTE_W - 18:.1f}"
B.text(
    X0[0] + 10, NOTE_Y + 3, NOTE_W - 18,
    f"<b>Top share n:</b> Overlap/Pose/Transform = {len(C1)} (C-I) · Batch = {n_expr_all} (expr.) · "
    f"Agr. = {n_quant_all} (quant.) · others = {N}.",
    FS_BODY, 400, SUB, "left", 16.0,
)
c2_dots_html = (
    "<b>Cohort II principle dots:</b> "
    f'<span style="color:{CLASS["Neural fields & generative models"]["dark"]}">●</span> Neural fields &amp; gen. · '
    f'<span style="color:{CLASS["3D graph models"]["dark"]}">●</span> 3D graph · '
    f'<span style="color:{CLASS["Optimal transport"]["dark"]}">●</span> Optimal transport · '
    f'<span style="color:{CLASS["Gaussian processes"]["dark"]}">●</span> GP &amp; spatial priors'
)
B.text(
    X0[0] + 10, NOTE_Y + 21, NOTE_W - 18,
    c2_dots_html,
    FS_BODY, 400, SUB, "left", 16.0,
)


# ==============================================================================
# LEGEND STRIP (>= 24 px gap below matrix bottom; graphical SVG dot-in-cell chips!)
# ==============================================================================
LEG_Y = MAT_BOT + 24
LEG_H = 52
B.box(ML, LEG_Y, W - 2 * ML, LEG_H, "", "background: #F5F7FA; border: 1px solid #DCE2EC; border-radius: 7px;")


def svg_dot_chip(bg, dot_c):
    return (
        '<svg width="16" height="16" viewBox="0 0 16 16" style="display:block;width:16px;height:16px">'
        f'<rect x="0.5" y="0.5" width="15" height="15" rx="3" fill="{bg}"/>'
        f'<circle cx="8" cy="8" r="3" fill="{dot_c}"/></svg>'
    )


# Legend Row 1: Ordinal scale + ? + N/A + SVG dot-in-cell swatches
ly1 = LEG_Y + 6
lx = ML + 10
B.text(lx, ly1, 90, "Ordinal scale:", FS_BODY, 700, INK, "left", 16)
lx += 94
for lev in (3, 2, 1):
    B.box(lx, ly1, 16, 16, "", f"background: {R_COL[lev]}; border-radius: 3px;")
    lx += 19
B.text(lx + 2, ly1, 188, "stricter/weaker → flexible", FS_BODY, 400, INK, "left", 16)
lx += 194

B.box(lx, ly1, 16, 16, "?", f"display:flex;align-items:center;justify-content:center;background:{NSF_BG};border-radius:3px;font-size:{FS_CELL}px;font-weight:700;color:{NSF_FG};")
B.text(lx + 20, ly1, 66, "unstated", FS_BODY, 400, INK, "left", 16)
lx += 90

B.box(lx, ly1, 16, 16, "–", f"display:flex;align-items:center;justify-content:center;background:{NA_BG};border:1px solid #DCE1EA;border-radius:3px;font-size:{FS_CELL}px;color:{NA_FG};")
B.text(lx + 20, ly1, 34, "N/A", FS_BODY, 400, INK, "left", 16)
lx += 58

B.place(lx, ly1, svg_dot_chip(R_COL[3], "#ffffff"), 16, 16)
B.text(lx + 20, ly1, 160, "inferred / code-verified", FS_BODY, 400, INK, "left", 16)
lx += 184

B.place(lx, ly1, svg_dot_chip(R_COL[1], DOT_COL[1]), 16, 16)
B.text(lx + 20, ly1, 178, "pose-insensitive (code/inf.)", FS_BODY, 400, INK, "left", 16)

# Legend Row 2: Dedicated 4-swatch categorical Transform key (Cohort I, n = 98!) + § / W notes
ly2 = LEG_Y + 30
lx2 = ML + 10
B.text(lx2, ly2, 182, f"Transform (Cohort I, n = {len(C1)}):", FS_BODY, 700, INK, "left", 16)
lx2 += 186
for code, name_t in (("R", "Rigid"), ("A", "Affine/sim."), ("N", "Non-rigid"), ("C", "Corresp.")):
    bg_c, fg_c, _ = CAT_STYLE[code]
    cnt_t = csum(cnt_c1, 3, code)
    B.box(
        lx2, ly2, 16, 16, code,
        f"display:flex;align-items:center;justify-content:center;background:{bg_c};"
        f"border-radius:3px;font-size:{FS_CELL}px;font-weight:700;color:{fg_c};",
    )
    txt_t = f"{name_t} ({cnt_t})"
    w_t = tw(txt_t, FS_BODY) + 8
    B.text(lx2 + 20, ly2, w_t, txt_t, FS_BODY, 400, INK, "left", 16)
    lx2 += 20 + w_t + 10

B.text(
    lx2 + 6, ly2, W - ML - lx2 - 12,
    f"? Unstated ({csum(cnt_c1, 3, '?')}) · § I-B ({S['cohorts_130']['I-B']}) · W I-W ({S['cohorts_130']['I-W']})",
    FS_BODY, 400, SUB, "left", 16,
)


# ==============================================================================
# ORDINAL COLUMN KEY TABLE (12 ordinal columns ONLY — ZERO "or R/A / N / C"!)
# ==============================================================================
KEY_Y = LEG_Y + LEG_H + 6
KW = W - 2 * ML
KC = [138, 250, 200, 232, KW - 138 - 250 - 200 - 232]  # sums to 1060

n_c1_pert = sum(m["Perturbation"] == "Yes" for m in C1)
n_c2_pert = sum(m["Perturbation"] == "Yes" for m in C2)

ORDINAL_KEY = [
    ("Similar anatomy", f"Required ({csum(cnt_all,0,3)}: {cnt_all[0][(3,False)]} stated, {cnt_all[0][(3,True)]} inf.)", "–", f"Not required ({csum(cnt_all,0,1)})", f"? Unspecified ({csum(cnt_all,0,'?')})"),
    ("Overlap", f"Full assumed ({csum(cnt_c1,1,3)}/{len(C1)} C-I)", f"User cutoff ({csum(cnt_c1,1,2)})", f"Partial, auto ({csum(cnt_c1,1,1)})", f"? Unstated ({csum(cnt_c1,1,'?')}); – N/A ({csum(cnt_all,1,0)})"),
    ("Starting pose", f"Pre-align req. ({csum(cnt_c1,2,3)}/{len(C1)} C-I)", "–", f"Insensitive ({csum(cnt_c1,2,1)})", f"? Unclear ({csum(cnt_c1,2,'?')}); – C-II ({len(C2)})"),
    ("Batch effects", f"No adjustment ({csum(cnt_all,4,3)}/{n_expr_all})", f"Pre-proc. ({csum(cnt_all,4,2)})", f"In model ({csum(cnt_all,4,1)})", f"– No expr. ({csum(cnt_all,4,0)})"),
    ("Cell labels", f"Used in fitting ({csum(cnt_all,5,3)})", "–", f"Not used ({csum(cnt_all,5,1)})", "–"),
    ("Image or atlas", f"Required ({csum(cnt_all,6,3)})", f"Optional ({csum(cnt_all,6,2)})", f"Not used ({csum(cnt_all,6,1)})", "–"),
    ("Manual input", f"Required ({csum(cnt_all,7,3)})", f"Optional ({csum(cnt_all,7,2)})", f"Not used ({csum(cnt_all,7,1)})", "–"),
    ("Prior alignment", f"Uses aligned input ({csum(cnt_all,8,3)} C-II)", "–", "–", f"– Cohort I self-aligning ({len(C1)})"),
    ("Reference", f"No quant. test ({csum(cnt_all,9,3)})", f"Surrogate only ({csum(cnt_all,9,2)})", f"Known answer ({csum(cnt_all,9,1)})", "–"),
    ("Perturbation", f"No test recorded ({csum(cnt_all,10,3)})", "–", f"Geom. ({n_c1_pert}) / sampl. ({n_c2_pert})", "–"),
    ("Label agreement", f"Without known ans. ({csum(cnt_all,11,3)})", f"With known ans. ({csum(cnt_all,11,2)})", f"No label score ({csum(cnt_all,11,1)})", f"– No quant. test ({csum(cnt_all,11,0)})"),
    ("Diagnostic", f"None recorded ({csum(cnt_all,12,3)})", f"Incidental ({csum(cnt_all,12,2)})", f"Designed ({csum(cnt_all,12,1)})", "–"),
]

# Key header row (pure ordinal blue labels — NO "or R/A / N / C"!)
B.box(ML, KEY_Y, KW, 20, "", "background: #EEF1F5; border-radius: 5px;")
hx = ML
key_heads = [
    ("Column", None),
    ("Dark blue (stricter / weaker)", R_COL[3]),
    ("Medium blue", R_COL[2]),
    ("Light blue (flexible / stronger)", R_COL[1]),
    ("? Unstated · – N/A", None),
]
for i_h, (hlbl, swc) in enumerate(key_heads):
    if swc:
        B.box(hx + 6, KEY_Y + 4, 12, 12, "", f"background: {swc}; border-radius: 2.5px;")
        B.text(hx + 22, KEY_Y + 2, KC[i_h] - 26, hlbl, FS_BODY, 700, INK, "left", 16)
    else:
        B.text(hx + 6, KEY_Y + 2, KC[i_h] - 10, hlbl, FS_BODY, 700, INK, "left", 16)
    hx += KC[i_h]

ky = KEY_Y + 21
KROW_H = 16.0
for ri, krow in enumerate(ORDINAL_KEY):
    if ri % 2 == 1:
        B.box(ML, ky, KW, KROW_H, "", "background: #F8F9FB; border-radius: 3px;")
    hx = ML
    for ci_k in range(5):
        txt_k = krow[ci_k]
        w_k = 700 if ci_k == 0 else 400
        col_k = SUB if (ci_k == 4 or txt_k == "–") else INK
        B.text(hx + 6, ky + 0.5, KC[ci_k] - 10, esc(txt_k), FS_BODY, w_k, col_k, "left", 15.2)
        hx += KC[ci_k]
    ky += KROW_H

assert ky <= H - 2, f"Figure 4 bottom overflow: ky={ky} > H={H}"

if __name__ == "__main__":
    nbytes = B.save("Figure4_assumptions_heatmap.html")
    print(f"Figure 4 saved: {nbytes} bytes ({W}x{H}); N={N}, C1={len(C1)}, C2={len(C2)} ({len(C2A)} II-A, {len(C2B)} II-B)")
