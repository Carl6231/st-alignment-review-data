# Figure 5: Evaluation design, annotation reuse, benchmark coverage, and DLPFC associations (n = 130).
# Native 170 mm print standard (Tier A: W = 964 px -> 1 CSS px = 0.500 pt exact).
# 100% data-driven from data/selection_20261207/unified_coding_130.csv and data/stats_summary_130.json.
# Round-2 hardened 3-row flagship editorial architecture:
#   a (full width): 4x3 Cohort I temporal evidence matrix + Wilson 95% CI Cohort I vs II & pub-status
#                   decomposition + Cohort II target profile + 3 crisp micro-mechanism schematics
#   b (mid-left):   Strictly proportional (2.0 px/approach) Sankey flow of all 98 Cohort I approaches
#   c (mid-right):  Aligned 10-row dataset ranking table + external 4-benchmark coverage bars
#   d (full width): Log-scale Odds-Ratio (95% CI) forest plot (primary Cohort I + evaluated I-A sensitivity)
from collections import Counter
import math
from lay import *

M = load()
S = load_stats()
V = list(M.values())
N = len(V)
C1 = [m for m in V if m["is_c1"]]
C2 = [m for m in V if m["is_c2"]]
assert N == S["n_total"] and len(C1) == S["c1_130"] and len(C2) == S["c2_130"]

# Harmonized Botanical-Mineral / Editorial Palette (consistent with Figures 1, 2, 6 & Graphical Abstract)
INK_D   = "#111C2E"
SUB_D   = "#425466"
MUTE_D  = "#64748B"
RULE_L  = "#DCE3EC"
CARD_BG = "#F8FAFC"
TRACK   = "#EEF2F6"

BLUE    = "#0066A8"   # Cohort I / Known-answer / DLPFC highlight
BLUE_D  = "#004C7E"
BLUE_L  = "#E6F2FA"
TEAL    = "#00846D"   # Annotation agreement
TEAL_D  = "#006352"
TEAL_L  = "#E3F5F0"
VERM    = "#D84A31"   # Annotation-only risk / geometric perturbation / DLPFC bias
VERM_D  = "#B0321B"
VERM_L  = "#FDECE8"
AMBER   = "#D99500"   # Cohort II / pre-aligned / designed reliability
AMBER_F = "#E6A100"
AMBER_D = "#815000"
AMBER_L = "#FEF6E4"
PLUM    = "#6D4AA3"   # Cohort II sampling-holdout test
PLUM_L  = "#F0EAF8"
STEEL   = "#527B8B"


def wilson_pct(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    p = k / n
    den = 1.0 + z * z / n
    ctr = (p + z * z / (2.0 * n)) / den
    hw = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / den
    return 100.0 * p, 100.0 * max(0.0, ctr - hw), 100.0 * min(1.0, ctr + hw)


def blend_hex(hex_col: str, frac: float) -> str:
    h = hex_col.lstrip("#")
    rc, gc, bc = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    rr = round(255 * (1.0 - frac) + rc * frac)
    gg = round(255 * (1.0 - frac) + gc * frac)
    bb = round(255 * (1.0 - frac) + bc * frac)
    return f"#{rr:02x}{gg:02x}{bb:02x}"


# =========================================================================
# BOARD SETUP (Tier A: W = 964 px -> 1 px = 0.500 pt exact at 170.0 mm)
# =========================================================================
W = 964
MX = 16
FW = W - 2 * MX           # 932 px
CG = 24
PW = (FW - CG) // 2       # 454 px
XA = MX                   # 16
XB = MX + PW + CG         # 494

B = RBoard(W, 1265, "Figure 5: Evaluation design, annotation reuse, benchmark coverage and DLPFC associations across 130 approaches")


def header(x, y, letter, title, sub=None, w=FW):
    B.t(x, y - 1, 22, [letter], 20, 700, INK_D, "left", 22, tag=f"letter-{letter}")
    B.t(x + 24, y + 1, w - 24, [title], 15.0, 700, INK_D, "left", 19, tag=f"title-{letter}")
    if sub:
        lines = wrap(sub, 12.0, w - 24)
        return B.t(x + 24, y + 22, w - 24, lines, 12.0, 400, SUB_D, "left", 15.5, tag=f"sub-{letter}")
    return y + 22


def svg_at(x, y, w, h, body, label):
    B.E.append(
        f'<svg role="img" aria-label="{esc(label)}" width="{r(w)}" height="{r(h)}" viewBox="0 0 {r(w)} {r(h)}" '
        f'style="position: absolute; left: {r(x)}px; top: {r(y)}px; width: {r(w)}px; height: {r(h)}px; overflow: visible">{body}</svg>'
    )


def hrule(y, x0=MX, x1=W - MX, col=RULE_L, lw=1.0):
    svg_at(x0, y, x1 - x0, 2, f'<line x1="0" y1="1" x2="{r(x1 - x0)}" y2="1" stroke="{col}" stroke-width="{lw}"/>', "section divider")


# =========================================================================
# PANEL a (FULL WIDTH): Temporal matrix + Cohort/Pub-status CIs + Micro-mechanisms
# =========================================================================
YA = 14
FP = S["fisher_primary"]
f_c2c1 = FP["c2_vs_c1_known_answer"]
cmh_pv = S["period_change_known_answer"]["cmh_cohort_adjusted"]
c2_pub = S["c2_vs_c1_known_answer_by_pub_status"]

yb_a = header(
    XA, YA, "a", "Validation targets across periods, cohorts and publication status",
    "Cohort I temporal evidence matrix (n = 98) paired with Cohort I vs Cohort II Wilson 95% CIs (n = 130) and what each check tests",
    w=FW,
)

# --- Panel a Left: 4 x 3 Cohort I Temporal Evidence Matrix ---
def yg(y):
    return "2019–2024" if y <= 2024 else str(y)

GROUPS = ["2019–2024", "2025", "2026"]
NG = Counter(yg(m["year"]) for m in C1)

def share_c1(pred):
    return [(sum(1 for m in C1 if yg(m["year"]) == g and pred(m)), NG[g]) for g in GROUPS]

MAT_ROWS = [
    ("Known-answer test",  BLUE,   BLUE_D,  share_c1(lambda m: m["Eval_Truth"] == "Known answer")),
    ("Geometric perturb.", VERM,   VERM_D,  share_c1(lambda m: m["Perturbation"] == "Yes")),
    ("Annotation agree.",  TEAL,   TEAL_D,  share_c1(lambda m: m["Annot_Agreement"] == "Yes")),
    ("Designed rel.",      AMBER,  AMBER_D, share_c1(lambda m: m["cred"])),
]

ax_l0 = XA + 16        # 32
al_top = yb_a + 10
B.t(ax_l0, al_top, 416, ["Cohort I temporal matrix (self-aligning, n = 98)"], 12.5, 700, INK_D, "left", 16, tag="a-mat-hdr")

lbl_w_a = 122
cell_x0 = ax_l0 + lbl_w_a + 12  # 166 (generous gap from labels!)
cell_w = 84
cell_gap = 8
col_hdr_y = al_top + 22
for gi, g in enumerate(GROUPS):
    cx = cell_x0 + gi * (cell_w + cell_gap)
    B.t(cx, col_hdr_y, cell_w, [g], 12.0, 700, INK_D, "center", 14.0, tag=f"a-col-{gi}")
    B.t(cx, col_hdr_y + 16, cell_w, [f"n = {NG[g]}"], 12.0, 400, MUTE_D, "center", 14.0, tag=f"a-coln-{gi}")

mat_y0 = col_hdr_y + 34
row_h_a = 42
row_gap_a = 6
for ri, (rname, col, tcol, vals) in enumerate(MAT_ROWS):
    ry = mat_y0 + ri * (row_h_a + row_gap_a)
    B.rect("swatch", f"a-sw-{ri}", ax_l0, ry + 15, 8, 12, f"background: {col}; border-radius: 2px")
    B.t(ax_l0 + 13, ry + 13, lbl_w_a - 13, [rname], 12.0, 600, INK_D, "left", 15, tag=f"a-rl-{ri}")
    for gi, (k, n) in enumerate(vals):
        cx = cell_x0 + gi * (cell_w + cell_gap)
        pct = pct_int(k, n)
        frac = k / n
        bg_c = blend_hex(col, 0.08 + 0.21 * frac)
        bd_c = blend_hex(col, 0.36)
        bar_w = max(3.0, (cell_w - 14) * frac)
        # Generous vertical separation: pct top=3, frac top=17 (bottom ~30), 3px uniform bar at bottom=4 (top=35) -> 5px clear gap!
        inner = (
            f'<div style="width:100%;height:100%;position:relative;">'
            f'<div style="position:absolute;left:0;right:0;top:3px;text-align:center;font-size:12.5px;font-weight:700;color:{tcol};line-height:14px;">{pct}%</div>'
            f'<div style="position:absolute;left:0;right:0;top:17px;text-align:center;font-size:12px;font-weight:400;color:{SUB_D};line-height:13px;">{k}/{n}</div>'
            f'<div style="position:absolute;left:7px;right:7px;bottom:4px;height:3px;background:rgba(255,255,255,0.85);border-radius:1.5px;overflow:hidden;">'
            f'<div style="width:{r(bar_w)}px;height:3px;background:{col};border-radius:1.5px;"></div></div></div>'
        )
        B.rect("tile", f"a-cell-{ri}-{gi}", cx, ry, cell_w, row_h_a,
               f"background: {bg_c}; border: 1px solid {bd_c}; border-radius: 5px", inner)

mh_y = mat_y0 + 4 * (row_h_a + row_gap_a) + 2
mh_txt = (
    f"2026 vs earlier (cohort-adjusted Mantel–Haenszel): OR\u00a0=\u00a0{cmh_pv['common_odds_ratio']:.2f} "
    f"(95% CI {cmh_pv['ci95_str']}, P\u00a0=\u00a0{cmh_pv['p_str']}; cc P\u00a0=\u00a0{cmh_pv['p_cc_str']}; Breslow–Day P\u00a0=\u00a0{cmh_pv['breslow_day_p_str']})."
)
a_left_end = B.t(ax_l0, mh_y, 412, wrap(mh_txt, 12.0, 412), 12.0, 400, SUB_D, "left", 15.0, tag="a-mh-note")

vsep_x = 456
svg_at(vsep_x, al_top + 2, 2, a_left_end - al_top - 4,
       f'<line x1="1" y1="0" x2="1" y2="{r(a_left_end - al_top - 4)}" stroke="{RULE_L}" stroke-width="1"/>',
       "panel a vertical divider")

# --- Panel a Right: Known-answer Wilson 95% CIs by Cohort & Pub Status + Cohort II Profile ---
ax_r0 = 472
ar_w = W - MX - ax_r0  # 476 px
B.t(ax_r0, al_top, ar_w, ["Known-answer testing: Cohort I vs Cohort II (Wilson 95% CI)"], 12.5, 700, INK_D, "left", 16, tag="a-ci-hdr")

leg_ry = al_top + 22
svg_at(ax_r0, leg_ry + 2, 16, 12,
       f'<line x1="0" y1="6" x2="16" y2="6" stroke="{BLUE}" stroke-width="1.8"/>'
       f'<circle cx="8" cy="6" r="4.0" fill="{BLUE}" stroke="#fff" stroke-width="1.2"/>', "Cohort I")
B.reg("legmark", "a-leg-c1", ax_r0, leg_ry + 2, 16, 12)
B.t(ax_r0 + 20, leg_ry, 118, [f"Cohort I (n = {len(C1)})"], 12.0, 600, BLUE_D, "left", 15, tag="a-leg-c1t")

svg_at(ax_r0 + 148, leg_ry + 2, 16, 12,
       f'<line x1="0" y1="6" x2="16" y2="6" stroke="{AMBER}" stroke-width="1.8"/>'
       f'<rect x="4" y="2" width="8" height="8" rx="1.5" fill="{AMBER_F}" stroke="#fff" stroke-width="1.2"/>', "Cohort II")
B.reg("legmark", "a-leg-c2", ax_r0 + 148, leg_ry + 2, 16, 12)
B.t(ax_r0 + 168, leg_ry, 125, [f"Cohort II (n = {len(C2)})"], 12.0, 600, AMBER_D, "left", 15, tag="a-leg-c2t")
B.t(ax_r0 + 332, leg_ry, ar_w - 332, ["C-II vs C-I"], 12.0, 700, SUB_D, "right", 15, tag="a-leg-stat")

CI_ROWS = [
    ("Overall", "n = 130",
     (c2_pub["overall"]["b_k"], c2_pub["overall"]["b_n"]),
     (c2_pub["overall"]["a_k"], c2_pub["overall"]["a_n"]),
     f"OR = {c2_pub['overall']['or_str']}, P = {c2_pub['overall']['p_str']}", False),
    ("Peer-reviewed", "n = 92",
     (c2_pub["jc"]["b_k"], c2_pub["jc"]["b_n"]),
     (c2_pub["jc"]["a_k"], c2_pub["jc"]["a_n"]),
     f"OR = {c2_pub['jc']['or_str']}, P = {c2_pub['jc']['p_str']}", False),
    ("Preprints", "n = 38",
     (c2_pub["preprint"]["b_k"], c2_pub["preprint"]["b_n"]),
     (c2_pub["preprint"]["a_k"], c2_pub["preprint"]["a_n"]),
     f"OR = {c2_pub['preprint']['or_str']}, P = {c2_pub['preprint']['p_str']}", True),
]

ci_lbl_w = 96
ci_px0 = ax_r0 + ci_lbl_w + 8   # 576
ci_pw = 216                     # 576 .. 792
ci_stat_x = ci_px0 + ci_pw + 10 # 802
ci_stat_w = W - MX - ci_stat_x  # 146 px
ci_y0 = leg_ry + 22
ci_rh = 38

def x_ci(pct_v):
    return ci_px0 + (pct_v / 100.0) * ci_pw

svg_ci = ""
ci_plot_h = len(CI_ROWS) * ci_rh
for tk in (0, 25, 50, 75, 100):
    tx = x_ci(tk) - ax_r0
    svg_ci += f'<line x1="{f(tx)}" y1="0" x2="{f(tx)}" y2="{r(ci_plot_h)}" stroke="{RULE_L if tk else "#94A3B8"}" stroke-width="1"/>'
svg_ci += f'<line x1="{f(ci_px0 - ax_r0)}" y1="{r(ci_plot_h)}" x2="{f(ci_px0 + ci_pw - ax_r0)}" y2="{r(ci_plot_h)}" stroke="#94A3B8" stroke-width="1"/>'

for ri, (rtitle, rsub, (k1, n1), (k2, n2), stxt, hi) in enumerate(CI_ROWS):
    ry = ci_y0 + ri * ci_rh
    if hi:
        B.rect("band", f"a-ci-hi-{ri}", ax_r0, ry, ar_w, ci_rh - 2, f"background: {AMBER_L}; border-radius: 4px")
    B.t(ax_r0 + 4, ry + 3, ci_lbl_w - 4, [rtitle], 12.0, 700, INK_D, "left", 14.0, tag=f"a-cir-{ri}")
    B.t(ax_r0 + 4, ry + 19, ci_lbl_w - 4, [rsub], 12.0, 400, MUTE_D, "left", 14.0, tag=f"a-cis-{ri}")

    p1, lo1, hi1 = wilson_pct(k1, n1)
    p2, lo2, hi2 = wilson_pct(k2, n2)
    y1_s = ri * ci_rh + 12.0
    y2_s = ri * ci_rh + 26.0

    # Cohort I whisker + circle + value with >= 7px clearance from whisker cap
    svg_ci += (
        f'<line x1="{f(x_ci(lo1) - ax_r0)}" y1="{f(y1_s)}" x2="{f(x_ci(hi1) - ax_r0)}" y2="{f(y1_s)}" stroke="{BLUE}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<circle cx="{f(x_ci(p1) - ax_r0)}" cy="{f(y1_s)}" r="4.3" fill="{BLUE}" stroke="#ffffff" stroke-width="1.3"/>'
        f'<text x="{f(x_ci(lo1) - ax_r0 - 7)}" y="{f(y1_s + 4)}" font-size="12" font-weight="700" text-anchor="end" fill="{BLUE_D}">{round(p1)}%</text>'
    )
    # Cohort II whisker + square + value (>= 8px clearance from cap!)
    lbl2_x = (x_ci(lo2) - ax_r0 - 8) if hi2 > 82 else (x_ci(hi2) - ax_r0 + 8)
    lbl2_anc = "end" if hi2 > 82 else "start"
    svg_ci += (
        f'<line x1="{f(x_ci(lo2) - ax_r0)}" y1="{f(y2_s)}" x2="{f(x_ci(hi2) - ax_r0)}" y2="{f(y2_s)}" stroke="{AMBER}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<rect x="{f(x_ci(p2) - ax_r0 - 4.0)}" y="{f(y2_s - 4.0)}" width="8.0" height="8.0" rx="1.4" fill="{AMBER_F}" stroke="#ffffff" stroke-width="1.3"/>'
        f'<text x="{f(lbl2_x)}" y="{f(y2_s + 4)}" font-size="12" font-weight="700" text-anchor="{lbl2_anc}" fill="{AMBER_D}">{round(p2)}%</text>'
    )
    B.t(ci_stat_x, ry + 10, ci_stat_w - 4, [stxt], 12.0, 700 if hi else 400, AMBER_D if hi else SUB_D, "right", 15, tag=f"a-cist-{ri}")

svg_at(ax_r0, ci_y0, ar_w, ci_plot_h + 4, svg_ci, "Wilson 95% CI Cohort I vs Cohort II by publication status")
B.reg("plot", "plotA-ci", ci_px0, ci_y0, ci_pw, ci_plot_h)

for tk in (0, 25, 50, 75, 100):
    B.t(x_ci(tk) - 18, ci_y0 + ci_plot_h + 4, 36, [f"{tk}%"], 12.0, 400, MUTE_D, "center", 14, tag=f"a-cix-{tk}")

# Compact Cohort II (n = 32) target profile strip aligned near bottom of left matrix footnote
c2_pose_k = S["c2_upstream_pose_pert"]
c2_drop_k = S["c2_slice_dropout"]
c2_ann_k = sum(1 for m in C2 if m["Annot_Agreement"] == "Yes")
c2_rel_k = sum(1 for m in C2 if m["cred"])
c2_prof_y = max(ci_y0 + ci_plot_h + 26, a_left_end - 56)
B.t(ax_r0, c2_prof_y, ar_w, [f"Cohort II target profile (n = {len(C2)}; II-A 23/23 vs II-B 1/9 known-answer):"],
    12.0, 700, INK_D, "left", 15, tag="a-c2p-hdr")

c2_chips = [
    ("Sampling holdout", f"{c2_drop_k}/{len(C2)} ({pct_int(c2_drop_k, len(C2))}%)", PLUM,    PLUM_L),
    ("Annot. agree.",    f"{c2_ann_k}/{len(C2)} ({pct_int(c2_ann_k, len(C2))}%)",   TEAL_D,  TEAL_L),
    ("Upstream pose",    f"{c2_pose_k}/{len(C2)} ({pct_int(c2_pose_k, len(C2))}%)", VERM_D,  VERM_L),
    ("Designed rel.",    f"{c2_rel_k}/{len(C2)} ({pct_int(c2_rel_k, len(C2))}%)",   AMBER_D, AMBER_L),
]
chip_w = (ar_w - 18) / 4.0
chip_y = c2_prof_y + 18
for ci_i, (clbl, cval, ccol, cbg) in enumerate(c2_chips):
    cx = ax_r0 + ci_i * (chip_w + 6)
    inner = (
        f'<div style="width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;">'
        f'<div style="font-size:12px;font-weight:700;color:{ccol};line-height:13px;">{cval}</div>'
        f'<div style="font-size:12px;font-weight:400;color:{INK_D};line-height:13px;">{clbl}</div></div>'
    )
    B.rect("chip", f"a-c2chip-{ci_i}", cx, chip_y, chip_w, 38,
           f"background: {cbg}; border: 1px solid {blend_hex(ccol, 0.35)}; border-radius: 5px", inner)
a_right_end = chip_y + 38

# --- Panel a Bottom Strip: 3 Crisp Micro-Mechanism SVG Schematics (refined zero-collision icons!) ---
mech_y = max(a_left_end, a_right_end) + 10
mech_w = (FW - 20) / 3.0  # 304 px
mech_h = 78

def draw_mech_card(idx: int, x0: float, accent: str, title: str, subtitle: str, icon_svg: str):
    B.rect("card", f"a-mech-{idx}", x0, mech_y, mech_w, mech_h,
           f"background: {CARD_BG}; border: 1px solid {RULE_L}; border-left: 3.5px solid {accent}; border-radius: 6px")
    svg_at(x0 + 9, mech_y + 7, 76, 64, icon_svg, f"schematic: {title}")
    B.reg("icon", f"a-mico-{idx}", x0 + 9, mech_y + 7, 76, 64)
    B.t(x0 + 92, mech_y + 9, mech_w - 100, [title], 12.2, 700, accent, "left", 15, tag=f"a-mt-{idx}")
    B.t(x0 + 92, mech_y + 27, mech_w - 100, wrap(subtitle, 12.0, mech_w - 100), 12.0, 400, SUB_D, "left", 15, tag=f"a-ms-{idx}")

# Icon 1: Known-answer / geometric perturbation recovery (clear displacement arrows + well-spaced TRE!)
ico_m1 = (
    f'<rect x="1.5" y="1.5" width="73" height="61" rx="5" fill="#ffffff" stroke="#E2E8F0" stroke-width="0.8"/>'
    f'<rect x="12" y="9" width="35" height="29" rx="3.5" fill="{BLUE_L}" fill-opacity="0.55" stroke="{BLUE}" stroke-width="1.2" stroke-dasharray="3 2" transform="rotate(-14 29 23)"/>'
    f'<rect x="26" y="11" width="35" height="29" rx="3.5" fill="{BLUE_L}" fill-opacity="0.72" stroke="{BLUE_D}" stroke-width="1.4"/>'
    # Two explicit red displacement arrows with clean arrowheads linking rotated -> true landmarks
    f'<line x1="17" y1="18" x2="28" y2="19" stroke="{VERM}" stroke-width="1.5"/>'
    f'<polygon points="27,16 32.5,19 27,22" fill="{VERM}"/>'
    f'<circle cx="34.5" cy="19" r="2.4" fill="{BLUE_D}"/>'
    f'<line x1="38" y1="36" x2="49" y2="33" stroke="{VERM}" stroke-width="1.5"/>'
    f'<polygon points="48,30.2 53.8,31.8 49.4,35.8" fill="{VERM}"/>'
    f'<circle cx="55.5" cy="31.5" r="2.4" fill="{BLUE_D}"/>'
    f'<text x="38" y="57" font-size="12" font-weight="700" text-anchor="middle" fill="{BLUE_D}">TRE</text>'
)
# Icon 2: Region-label overlap trap (clean 4 px gap between red arrowhead and green destination spot!)
ico_m2 = (
    f'<rect x="1.5" y="1.5" width="73" height="61" rx="5" fill="#ffffff" stroke="#E2E8F0" stroke-width="0.8"/>'
    f'<path d="M6 17 Q 38 9 70 17 L 70 39 Q 38 31 6 39 Z" fill="{TEAL_L}" stroke="{TEAL}" stroke-width="1.2"/>'
    f'<circle cx="18" cy="25" r="3.6" fill="#ffffff" stroke="{TEAL_D}" stroke-width="1.6"/>'
    f'<line x1="24" y1="25" x2="44" y2="25" stroke="{VERM}" stroke-width="1.7" stroke-dasharray="3 2"/>'
    f'<polygon points="43,21.8 49.5,25 43,28.2" fill="{VERM}"/>'
    f'<circle cx="58" cy="25" r="3.6" fill="{TEAL_D}"/>'
    f'<text x="38" y="56" font-size="12" font-weight="700" text-anchor="middle" fill="{TEAL_D}">Same layer</text>'
)
# Icon 3: Cohort II withheld intermediate slice (NO colliding text inside lines — pure iconic 3-slice stack!)
ico_m3 = (
    f'<rect x="1.5" y="1.5" width="73" height="61" rx="5" fill="#ffffff" stroke="#E2E8F0" stroke-width="0.8"/>'
    f'<line x1="38" y1="15" x2="38" y2="49" stroke="{PLUM}" stroke-width="1.1" stroke-dasharray="2 2" stroke-opacity="0.6"/>'
    f'<polygon points="10,16 46,9 66,16 30,23" fill="{BLUE_L}" stroke="{BLUE}" stroke-width="1.35"/>'
    f'<polygon points="10,32 46,25 66,32 30,39" fill="{PLUM_L}" stroke="{PLUM}" stroke-width="1.6" stroke-dasharray="3.5 2.2"/>'
    f'<polygon points="10,48 46,41 66,48 30,55" fill="{BLUE_L}" stroke="{BLUE}" stroke-width="1.35"/>'
    f'<circle cx="38" cy="32" r="3.0" fill="{PLUM}"/>'
)

draw_mech_card(0, XA, BLUE_D,
               "Known-answer & pose test",
               "Recovers known coordinates or withheld landmarks across warps.", ico_m1)
draw_mech_card(1, XA + mech_w + 10, TEAL_D,
               "Region-label agreement",
               "Broad cortical layers tolerate large tangential displacement.", ico_m2)
draw_mech_card(2, XA + 2 * (mech_w + 10), PLUM,
               "Cohort II slice holdout",
               "Tests RNA prediction at fixed coordinates (1/32 tests pose).", ico_m3)

A_END = mech_y + mech_h + 9
hrule(A_END)


# =========================================================================
# PANEL b (MIDDLE-LEFT): Strictly Proportional Sankey Flow of 98 Cohort I
# =========================================================================
YM = A_END + 10
yb_b = header(
    XA, YM, "b", "Annotation reuse in Cohort I (n = 98)",
    "Proportional branching from label input during fitting to annotation scoring and validation target",
    w=PW,
)

lab_y = [m for m in C1 if m["Uses_Labels"] == "Yes"]
lab_n = [m for m in C1 if m["Uses_Labels"] != "Yes"]
ly_ay = [m for m in lab_y if m["Annot_Agreement"] == "Yes"]
ly_an = [m for m in lab_y if m["Annot_Agreement"] != "Yes"]
ly_ay_ka = sum(1 for m in ly_ay if m["Eval_Truth"] == "Known answer")
ly_ay_ao = len(ly_ay) - ly_ay_ka
ly_an_ka = sum(1 for m in ly_an if m["Eval_Truth"] == "Known answer")
ly_an_oth = [m["name"] for m in ly_an if m["Eval_Truth"] != "Known answer"]
ln_ay = [m for m in lab_n if m["Annot_Agreement"] == "Yes"]
ln_ay_ka = sum(1 for m in ln_ay if m["Eval_Truth"] == "Known answer")
ln_ay_ao = len(ln_ay) - ln_ay_ka
ln_an = len(lab_n) - len(ln_ay)
assert ly_ay_ka + ly_ay_ao + ly_an_ka + len(ly_an_oth) + ln_ay_ka + ln_ay_ao + ln_an == len(C1) == 98

# Strict 100% proportional scale: UNIT_H = 1.90 px per approach (98 approaches = 186.2 px exact!)
UNIT_H = 1.90
sk_y0 = yb_b + 24
B.t(XA + 2,   yb_b + 6, 70,  ["Cohort I"],         12.0, 700, SUB_D, "left", 14, tag="sk-h0")
B.t(XA + 94,  yb_b + 6, 108, ["Label in fitting"], 12.0, 700, SUB_D, "left", 14, tag="sk-h1")
B.t(XA + 216, yb_b + 6, 100, ["Annot. scored"],    12.0, 700, SUB_D, "left", 14, tag="sk-h2")
B.t(XA + 324, yb_b + 6, 130, ["Validation target"],12.0, 700, SUB_D, "left", 14, tag="sk-h3")

def rib(x0, y0a, y0b, x1, y1a, y1b, col, op=0.34):
    xm = (x0 + x1) / 2.0
    return (
        f'<path d="M {f(x0)} {f(y0a)} C {f(xm)} {f(y0a)} {f(xm)} {f(y1a)} {f(x1)} {f(y1a)} '
        f'L {f(x1)} {f(y1b)} C {f(xm)} {f(y1b)} {f(xm)} {f(y0b)} {f(x0)} {f(y0b)} Z" '
        f'fill="{col}" fill-opacity="{op}"/>'
    )

bw_s = 11.0
cx0, cx1, cx2, cx3 = 26.0, 122.0, 232.0, 314.0

# Exact proportional node heights (NO artificial inflation of tiny 1-method or 2-method ribbons!)
term_specs = [
    (ly_ay_ka,        BLUE,      BLUE_D,  f"{ly_ay_ka} + known ans."),
    (ly_ay_ao,        VERM,      VERM_D,  f"{ly_ay_ao} annot.-only"),
    (ly_an_ka,        STEEL,     SUB_D,   f"{ly_an_ka} + known ans."),
    (len(ly_an_oth),  AMBER,     AMBER_D, f"{len(ly_an_oth)} {ly_an_oth[0]}"),
    (ln_ay_ka,        BLUE,      BLUE_D,  f"{ln_ay_ka} + known ans."),
    (ln_ay_ao,        VERM,      VERM_D,  f"{ln_ay_ao} annot.-only"),
    (ln_an,           "#8E9BAE", SUB_D,   f"{ln_an} not annot."),
]
term_hs = [v * UNIT_H for v, _, _, _ in term_specs]  # exact: 19, 13.3, 1.9, 1.9, 39.9, 41.8, 68.4
term_gaps = [4.0, 11.0, 6.0, 14.0, 4.0, 8.0]
t_ys = []
cur_y = 6.0
for idx_t, th in enumerate(term_hs):
    t_ys.append((cur_y, cur_y + th))
    if idx_t < len(term_gaps):
        cur_y += th + term_gaps[idx_t]

# Column 2 nodes (STRICT proportional height: 17*U, 2*U, 43*U, 36*U!)
def center_span(ya, yb, exact_h):
    mid = (ya + yb) / 2.0
    return (mid - exact_h / 2.0, mid + exact_h / 2.0)

c2_ly_ay = center_span(t_ys[0][0], t_ys[1][1], len(ly_ay) * UNIT_H)
c2_ly_an = center_span(t_ys[2][0], t_ys[3][1], len(ly_an) * UNIT_H)
c2_ln_ay = center_span(t_ys[4][0], t_ys[5][1], len(ln_ay) * UNIT_H)
c2_ln_an = center_span(t_ys[6][0], t_ys[6][1], ln_an * UNIT_H)

# Column 1 nodes (STRICT proportional height: 19*U, 79*U!)
c1_ly = center_span(c2_ly_ay[0], c2_ly_an[1], len(lab_y) * UNIT_H)
c1_ln = center_span(c2_ln_ay[0], c2_ln_an[1], len(lab_n) * UNIT_H)

# Column 0 root node (STRICT proportional height: 98*U!)
c0_root = center_span(c1_ly[0], c1_ln[1], len(C1) * UNIT_H)
c0_split = c0_root[0] + len(lab_y) * UNIT_H

sk_svg = ""
# Col 0 -> Col 1 (strict proportional)
sk_svg += rib(cx0 + bw_s, c0_root[0], c0_split, cx1, c1_ly[0], c1_ly[1], TEAL, 0.34)
sk_svg += rib(cx0 + bw_s, c0_split, c0_root[1], cx1, c1_ln[0], c1_ln[1], "#8E9BAE", 0.30)

# Col 1 -> Col 2 (strict proportional)
c1_ly_sp = c1_ly[0] + len(ly_ay) * UNIT_H
sk_svg += rib(cx1 + bw_s, c1_ly[0], c1_ly_sp, cx2, c2_ly_ay[0], c2_ly_ay[1], TEAL, 0.38)
sk_svg += rib(cx1 + bw_s, c1_ly_sp, c1_ly[1], cx2, c2_ly_an[0], c2_ly_an[1], AMBER, 0.55)

c1_ln_sp = c1_ln[0] + len(ln_ay) * UNIT_H
sk_svg += rib(cx1 + bw_s, c1_ln[0], c1_ln_sp, cx2, c2_ln_ay[0], c2_ln_ay[1], TEAL, 0.28)
sk_svg += rib(cx1 + bw_s, c1_ln_sp, c1_ln[1], cx2, c2_ln_an[0], c2_ln_an[1], "#8E9BAE", 0.28)

# Col 2 -> Col 3 (strict proportional)
sp_2a = c2_ly_ay[0] + ly_ay_ka * UNIT_H
sk_svg += rib(cx2 + bw_s, c2_ly_ay[0], sp_2a, cx3, t_ys[0][0], t_ys[0][1], BLUE, 0.40)
sk_svg += rib(cx2 + bw_s, sp_2a, c2_ly_ay[1], cx3, t_ys[1][0], t_ys[1][1], VERM, 0.44)

sp_2b = c2_ly_an[0] + ly_an_ka * UNIT_H
sk_svg += rib(cx2 + bw_s, c2_ly_an[0], sp_2b, cx3, t_ys[2][0], t_ys[2][1], STEEL, 0.62)
sk_svg += rib(cx2 + bw_s, sp_2b, c2_ly_an[1], cx3, t_ys[3][0], t_ys[3][1], AMBER, 0.68)

sp_2c = c2_ln_ay[0] + ln_ay_ka * UNIT_H
sk_svg += rib(cx2 + bw_s, c2_ln_ay[0], sp_2c, cx3, t_ys[4][0], t_ys[4][1], BLUE, 0.34)
sk_svg += rib(cx2 + bw_s, sp_2c, c2_ln_ay[1], cx3, t_ys[5][0], t_ys[5][1], VERM, 0.34)

sk_svg += rib(cx2 + bw_s, c2_ln_an[0], c2_ln_an[1], cx3, t_ys[6][0], t_ys[6][1], "#8E9BAE", 0.30)

def node_bar(x, ya, yb, col):
    return f'<rect x="{f(x)}" y="{f(ya)}" width="{f(bw_s)}" height="{f(max(1.8, yb - ya))}" rx="1.8" fill="{col}"/>'

sk_svg += node_bar(cx0, c0_root[0], c0_root[1], INK_D)
sk_svg += node_bar(cx1, c1_ly[0], c1_ly[1], TEAL_D)
sk_svg += node_bar(cx1, c1_ln[0], c1_ln[1], "#64748B")
sk_svg += node_bar(cx2, c2_ly_ay[0], c2_ly_ay[1], TEAL)
sk_svg += node_bar(cx2, c2_ly_an[0], c2_ly_an[1], AMBER)
sk_svg += node_bar(cx2, c2_ln_ay[0], c2_ln_ay[1], TEAL)
sk_svg += node_bar(cx2, c2_ln_an[0], c2_ln_an[1], "#8E9BAE")
for (ya, yb), (_, col, _, _) in zip(t_ys, term_specs):
    sk_svg += node_bar(cx3, ya, yb, col)

# Generous >= 8 px clearance between left labels and their vertical node bars!
y0_m = (c0_root[0] + c0_root[1]) / 2.0
y1_ly_m = (c1_ly[0] + c1_ly[1]) / 2.0
y1_ln_m = (c1_ln[0] + c1_ln[1]) / 2.0
sk_svg += f'<text x="{f(cx0 - 6)}" y="{f(y0_m + 4)}" font-size="12.5" font-weight="700" text-anchor="end" fill="{INK_D}">98</text>'
sk_svg += f'<text x="{f(cx1 - 8)}" y="{f(y1_ly_m - 1)}" font-size="12" font-weight="700" text-anchor="end" fill="{TEAL_D}">19</text>'
sk_svg += f'<text x="{f(cx1 - 8)}" y="{f(y1_ly_m + 13)}" font-size="12" font-weight="400" text-anchor="end" fill="{SUB_D}">label-in</text>'
sk_svg += f'<text x="{f(cx1 - 8)}" y="{f(y1_ln_m - 1)}" font-size="12" font-weight="700" text-anchor="end" fill="{INK_D}">79</text>'
sk_svg += f'<text x="{f(cx1 - 8)}" y="{f(y1_ln_m + 13)}" font-size="12" font-weight="400" text-anchor="end" fill="{SUB_D}">no label</text>'

sk_svg += f'<text x="{f(cx2 - 8)}" y="{f((c2_ly_ay[0]+c2_ly_ay[1])/2 + 4)}" font-size="12" font-weight="700" text-anchor="end" fill="{TEAL_D}">17 yes</text>'
y_2no = (c2_ly_an[0] + c2_ly_an[1]) / 2.0
sk_svg += f'<rect x="{f(cx2 - 36)}" y="{f(y_2no - 7)}" width="30" height="14" rx="2.5" fill="#ffffff" fill-opacity="0.90"/>'
sk_svg += f'<text x="{f(cx2 - 8)}" y="{f(y_2no + 4)}" font-size="12" font-weight="700" text-anchor="end" fill="{AMBER_D}">2 no</text>'
sk_svg += f'<text x="{f(cx2 - 8)}" y="{f((c2_ln_ay[0]+c2_ln_ay[1])/2 + 4)}" font-size="12" font-weight="700" text-anchor="end" fill="{TEAL_D}">43 yes</text>'
sk_svg += f'<text x="{f(cx2 - 8)}" y="{f((c2_ln_an[0]+c2_ln_an[1])/2 + 4)}" font-size="12" font-weight="600" text-anchor="end" fill="{SUB_D}">36 no</text>'

# Spread right-hand terminal labels cleanly (>= 17.5 px spacing) with delicate horizontal/elbow ticks for tiny 1-method rows!
raw_ty = [(ya + yb) / 2.0 for ya, yb in t_ys]
lbl_ty = list(raw_ty)
MIN_TY_GAP = 17.5
for i in range(1, len(lbl_ty)):
    if lbl_ty[i] - lbl_ty[i - 1] < MIN_TY_GAP:
        lbl_ty[i] = lbl_ty[i - 1] + MIN_TY_GAP
# Keep bottom two large labels aligned closely to their natural centers while spreading only the tight top 4
for idx_t, ((ya, yb), ly_t, (cnt, col, tcol, tlbl)) in enumerate(zip(t_ys, lbl_ty, term_specs)):
    ym_t = (ya + yb) / 2.0
    wt = "700" if idx_t in (1, 3) else "600"
    if abs(ly_t - ym_t) > 2.0 or cnt <= 2:
        # Clean delicate tick linking exact proportional terminal bar to its non-overlapping label
        sk_svg += (
            f'<path d="M {f(cx3 + bw_s + 2)} {f(ym_t)} L {f(cx3 + bw_s + 8)} {f(ym_t)} '
            f'L {f(cx3 + bw_s + 13)} {f(ly_t)}" fill="none" stroke="{col}" stroke-width="1.0" stroke-opacity="0.75"/>'
        )
    sk_svg += f'<text x="{f(cx3 + bw_s + 16)}" y="{f(ly_t + 4)}" font-size="12" font-weight="{wt}" text-anchor="start" fill="{tcol}">{esc(tlbl)}</text>'

sk_actual_h = round(max(t_ys[-1][1], lbl_ty[-1] + 8) + 4)
svg_at(XA, sk_y0, PW, sk_actual_h, sk_svg, "Strictly proportional Cohort I annotation reuse branching flow")
B.reg("plot", "plotB-sankey", XA, sk_y0, PW, sk_actual_h)

# 3 Summary KPI chips with balanced internal spacing
used_c1 = sum(1 for m in C1 if m["Annot_Agreement"] == "Yes")
sur_c1 = [m for m in C1 if m["Eval_Truth"] == "Surrogate"]
sur_used = sum(1 for m in sur_c1 if m["Annot_Agreement"] == "Yes")
kpi_b_y = sk_y0 + sk_actual_h + 10
kpi_bw = (PW - 12) / 3.0
kpi_b_items = [
    ("All Cohort I",   f"{used_c1}/{len(C1)} ({pct_int(used_c1, len(C1))}%)",     BLUE_D, BLUE_L),
    ("Surrogate-only", f"{sur_used}/{len(sur_c1)} ({pct_int(sur_used, len(sur_c1))}%)", VERM_D, VERM_L),
    ("Label-input",    f"{len(ly_ay)}/{len(lab_y)} ({pct_int(len(ly_ay), len(lab_y))}%)", TEAL_D, TEAL_L),
]
for ki, (kl, kv, kcol, kbg) in enumerate(kpi_b_items):
    kx = XA + ki * (kpi_bw + 6)
    inner = (
        f'<div style="width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;">'
        f'<div style="font-size:12.5px;font-weight:700;color:{kcol};line-height:13px;">{kv}</div>'
        f'<div style="font-size:12px;font-weight:400;color:{INK_D};line-height:13px;">{kl} scored</div></div>'
    )
    B.rect("chip", f"b-kpi-{ki}", kx, kpi_b_y, kpi_bw, 38,
           f"background: {kbg}; border: 1px solid {blend_hex(kcol, 0.35)}; border-radius: 5px", inner)

# Concise 3-line audit callout (NO orphan 4th line!)
b_note_y = kpi_b_y + 46
b_note_txt = (
    f"{ly_ay_ao + len(ly_an_oth)}/{len(lab_y)} label-input tools lack a known-answer test "
    f"({ly_ay_ao} annot.-only + {ly_an_oth[0]}). Wrapper audits (SABench SPACEL Region; "
    f"Chen et al. 20× unit check) illustrate why independent targets matter."
)
b_note_lines = wrap(b_note_txt, 12.0, PW - 20)
b_note_h = len(b_note_lines) * 15.0 + 12
B.rect("callout", "b-callout", XA, b_note_y, PW, b_note_h,
       f"background: {CARD_BG}; border: 1px solid {RULE_L}; border-left: 3.5px solid {VERM}; border-radius: 5px")
B_END = B.t(XA + 10, b_note_y + 6, PW - 18, b_note_lines, 12.0, 400, SUB_D, "left", 15.0, tag="b-note") + 6


# =========================================================================
# PANEL c (MIDDLE-RIGHT): Aligned 10-Row Dataset Table + External 4-Benchmark Coverage
# =========================================================================
SHORT_DS = {
    "Visium (non-DLPFC tissues)": "Visium (non-DLPFC)",
    "MERFISH / MERSCOPE (mouse brain / organs)": "MERFISH / MERSCOPE",
    "Simulated / synthetic datasets": "Simulated / synthetic",
    "10x Xenium": "10x Xenium",
    "Mouse embryo (MOSTA / Stereo-seq / seqFISH)": "Mouse embryo (MOSTA)",
    "STARmap / STARmap PLUS": "STARmap / PLUS",
    "Slide-seq / Slide-seqV2": "Slide-seq / V2",
    "Allen Brain CCF atlas": "Allen brain CCFv3",
    "Drosophila embryo": "Drosophila embryo",
}
ds_rows = [
    ("DLPFC (human, Visium)", S["dlpfc_130"]["c1"], S["dlpfc_130"]["c2"], S["dlpfc_130"]["total"], True)
]
for d in S["datasets_130"]:
    ds_rows.append((SHORT_DS[d["label"]], d["c1"], d["c2"], d["total"], False))
ds_rows.sort(key=lambda z: (-z[3], z[0]))

ci_dl = S["wilson_ci95"]["dlpfc_130"]["ci95"]
yb_c = header(
    XB, YM, "c", f"Benchmark datasets and external audit coverage (n = {N})",
    f"Categories can co-occur; DLPFC = {S['dlpfc_130']['total']}/{N} ({pct_int(S['dlpfc_130']['total'], N)}%, 95% CI {ci_dl[0]}–{ci_dl[1]}%)",
    w=PW,
)

c_hdr_y = yb_c + 8
c_lbl_w = 148
c_bar_x = XB + c_lbl_w + 10   # 652 (clean 10 px buffer from labels!)
c_bar_w = 174                 # 652 .. 826
c_col1_x = 832                # C-I (34 px -> 866)
c_col2_x = 870                # C-II (34 px -> 904)
c_colt_x = 908                # Total (38 px -> 946)

B.rect("legmark", "c-leg1", XB + 4, c_hdr_y + 2, 10, 10, f"background: {STEEL}; border-radius: 2px")
B.t(XB + 18, c_hdr_y, 58, ["Cohort I"], 12.0, 600, INK_D, "left", 14.5, tag="c-leg1t")
B.rect("legmark", "c-leg2", XB + 78, c_hdr_y + 2, 10, 10, f"background: {AMBER_F}; border-radius: 2px")
B.t(XB + 92, c_hdr_y, 62, ["Cohort II"], 12.0, 600, AMBER_D, "left", 14.5, tag="c-leg2t")
B.t(c_col1_x, c_hdr_y, 34, ["C-I"],   12.0, 700, SUB_D,   "right", 14.5, tag="c-h-c1")
B.t(c_col2_x, c_hdr_y, 34, ["C-II"],  12.0, 700, AMBER_D, "right", 14.5, tag="c-h-c2")
B.t(c_colt_x, c_hdr_y, 38, ["Total"], 12.0, 700, INK_D,   "right", 14.5, tag="c-h-tot")

c_y0 = c_hdr_y + 20
c_rh = 22
c_bh = 14
c_sc = (c_bar_w - 4) / 65.0
c_grid_h = len(ds_rows) * c_rh

# Draw DLPFC soft highlight band FIRST (strictly BEHIND vertical gridlines!)
for ri, (_, _, _, _, hi) in enumerate(ds_rows):
    if hi:
        ry = c_y0 + ri * c_rh
        B.rect("band", "c-dlpfc-band", XB, ry - 1, PW, c_rh, f"background: {BLUE_L}; border-radius: 4px")

# Draw vertical gridlines cleanly ON TOP of background highlight band!
c_grid_svg = ""
for tk in (0, 20, 40, 60):
    gx = c_bar_x + tk * c_sc - XB
    c_grid_svg += f'<line x1="{f(gx)}" y1="0" x2="{f(gx)}" y2="{r(c_grid_h)}" stroke="{RULE_L if tk else "#94A3B8"}" stroke-width="1"/>'
svg_at(XB, c_y0, PW, c_grid_h + 2, c_grid_svg, "Panel c dataset gridlines")

# Draw bars preserving 100% consistent legend colors (Cohort I = Cobalt/Steel, Cohort II = Amber everywhere!)
for ri, (lab_, c1v, c2v, tot, hi) in enumerate(ds_rows):
    ry = c_y0 + ri * c_rh
    B.t(XB + 2, ry + 3, c_lbl_w - 2, [lab_], 12.0, 700 if hi else 400, BLUE_D if hi else INK_D, "right", 15, tag=f"c-ds-{ri}")
    w1 = c1v * c_sc
    w2 = c2v * c_sc
    col1 = BLUE if hi else STEEL
    col2 = AMBER_F  # Always consistent with Cohort II Amber legend!
    sep_gap = 1.0 if c2v <= 5 else 1.5
    rad1 = "0 3px 3px 0" if c2v == 0 else "0"
    B.rect("bar", f"c-b1-{ri}", c_bar_x, ry + 3, w1, c_bh, f"background: {col1}; border-radius: {rad1}")
    if c2v > 0:
        B.rect("bar", f"c-b2-{ri}", c_bar_x + w1 + sep_gap, ry + 3, max(2.0, w2 - sep_gap), c_bh,
               f"background: {col2}; border-radius: 0 3px 3px 0")
    B.t(c_col1_x, ry + 3, 34, [str(c1v)], 12.0, 700 if hi else 400, BLUE_D if hi else SUB_D, "right", 15, tag=f"c-v1-{ri}")
    B.t(c_col2_x, ry + 3, 34, [str(c2v)], 12.0, 700 if hi else 400, AMBER_D, "right", 15, tag=f"c-v2-{ri}")
    B.t(c_colt_x, ry + 3, 38, [str(tot)], 12.0, 700, BLUE_D if hi else INK_D, "right", 15, tag=f"c-vt-{ri}")

for tk in (0, 20, 40, 60):
    B.t(c_bar_x + tk * c_sc - 14, c_y0 + c_grid_h + 2, 28, [str(tk)], 12.0, 400, MUTE_D, "center", 14, tag=f"c-xt-{tk}")

# Bottom Sub-Panel of c: External Coverage in Four Major Alignment Benchmarks (balanced vertically with Panel b!)
eb = S["empirical_benchmarks"]
cov_y0 = c_y0 + c_grid_h + 28
hrule(cov_y0 - 5, XB, XB + PW)
B.t(XB, cov_y0 + 3, PW, ["Included in any of 4 alignment benchmarks (SABench, Yao, Hu, Dong)"],
    12.0, 700, INK_D, "left", 15, tag="c-cov-hdr")

cov_rows = [
    ("All approaches",     eb["total_benchmarked"], eb["total_n"], BLUE),
    ("Cohort I (align)",   eb["c1_benchmarked"],    eb["c1_n"],    STEEL),
    ("Cohort II (frame)",  eb["c2_benchmarked"],    eb["c2_n"],    AMBER_F),
    ("Cohort II-A (3D)",   eb["ii_a_benchmarked"],  eb["ii_a_n"],  VERM),
]
cv_lbl_w = 128
cv_bx = XB + cv_lbl_w + 10  # 632
cv_bw = 212                 # 632 .. 844
cv_vx = 852                 # 852 .. 946 (94 px)
cv_y = cov_y0 + 24
cv_rh = 24
for ri, (clbl, ck, cn, ccol) in enumerate(cov_rows):
    ry = cv_y + ri * cv_rh
    pct = pct_int(ck, cn)
    B.t(XB + 2, ry + 2, cv_lbl_w - 2, [clbl], 12.0, 700 if ck == 0 else 400, VERM_D if ck == 0 else INK_D, "right", 15, tag=f"c-cvl-{ri}")
    B.rect("track", f"c-cvt-{ri}", cv_bx, ry + 3, cv_bw, 13, f"background: {TRACK}; border-radius: 3px")
    if ck > 0:
        B.rect("bar", f"c-cvb-{ri}", cv_bx, ry + 3, max(3.0, cv_bw * ck / cn), 13, f"background: {ccol}; border-radius: 3px")
    else:
        # Explicit crisp 2.5 px red zero-tick mark so 0/23 reads unmistakably as audited 0%, not missing data!
        B.rect("bar", f"c-cvb-{ri}", cv_bx, ry + 2, 2.5, 15, f"background: {VERM}; border-radius: 1px")
    B.t(cv_vx, ry + 2, 94, [f"{ck}/{cn} ({pct}%)"], 12.0, 700 if ck == 0 else 600,
        VERM_D if ck == 0 else INK_D, "right", 15, tag=f"c-cvv-{ri}")

C_END = cv_y + len(cov_rows) * cv_rh + 6


# =========================================================================
# PANEL d (FULL WIDTH — STATISTICAL CROWN JEWEL): Log-Scale OR Forest Plot
# =========================================================================
YD = round(max(B_END, C_END) + 14)
hrule(YD - 8)
ia_ev = S["dlpfc_evaluated_only"]["ia_eval_only"]
yb_d = header(
    XA, YD, "d", "Observational associations with DLPFC evaluation — odds-ratio forest plot",
    f"Primary Cohort I (n = {len(C1)}: 38 vs 60; BH q across {S['n_fisher_primary']} tests) and evaluated Cohort I-A sensitivity (n = {ia_ev['n']})",
    w=FW,
)

# Column geometry with generous 10 px right padding inside tinted row bands (rightmost text ends at 938 <= 948!)
d_c_out  = XA + 8      # 24 .. 196 (172 px)
d_c_dl   = 200         # 200 .. 286 (86 px)
d_c_oth  = 290         # 290 .. 376 (86 px)
d_fx0    = 390         # Forest plot left edge (log10 OR in [-1.0, 2.0] -> OR 0.1 to 100)
d_fw     = 264         # 390 .. 654
d_c_or   = 666         # 666 .. 794 (128 px)
d_c_p    = 800         # 800 .. 866 (66 px)
d_c_q    = 872         # 872 .. 938 (66 px -> clean 10 px right padding inside 948 px bands!)

d_hdr_y = yb_d + 10
B.t(d_c_out, d_hdr_y, 172, ["Evaluation outcome"], 12.0, 700, SUB_D, "left", 15, tag="d-h-out")
B.t(d_c_dl,  d_hdr_y, 86,  ["DLPFC (38)"],         12.0, 700, BLUE_D, "right", 15, tag="d-h-dl")
B.t(d_c_oth, d_hdr_y, 86,  ["Other (60)"],         12.0, 700, SUB_D, "right", 15, tag="d-h-oth")
B.t(d_fx0,   d_hdr_y, d_fw,["Odds ratio (log scale, 95% CI)"], 12.0, 700, INK_D, "center", 15, tag="d-h-for")
B.t(d_c_or,  d_hdr_y, 128, ["OR (95% CI)"],        12.0, 700, SUB_D, "right", 15, tag="d-h-or")
B.t(d_c_p,   d_hdr_y, 66,  ["Fisher P"],           12.0, 700, SUB_D, "right", 15, tag="d-h-p")
B.t(d_c_q,   d_hdr_y, 66,  ["BH q"],               12.0, 700, SUB_D, "right", 15, tag="d-h-q")

LOG_MIN, LOG_MAX = -1.0, 2.0
def x_or(or_val: float) -> float:
    lv = math.log10(max(1e-6, or_val))
    lv_c = min(LOG_MAX, max(LOG_MIN, lv))
    return d_fx0 + (lv_c - LOG_MIN) / (LOG_MAX - LOG_MIN) * d_fw

PRIM_D = [
    ("Annotation agreement",   FP["c1_dlpfc_annot"],        TEAL, TEAL_D, TEAL_L, True),
    ("Annotation-only scoring",FP["c1_dlpfc_annot_only"],   VERM, VERM_D, VERM_L, True),
    ("Known-answer test",      FP["c1_dlpfc_known_answer"], BLUE, BLUE_D, None,   False),
    ("Geometric perturbation", FP["c1_dlpfc_perturbation"], AMBER,AMBER_D,None,   False),
]
SENS_D = [
    ("Known-answer (eval. I-A)",    ia_ev["known_answer"],  BLUE, BLUE_D),
    ("Annotation-only (eval. I-A)", ia_ev["annot_only"],    VERM, VERM_D),
]

d_row_y0 = d_hdr_y + 20
d_rh = 32
d_sens_hdr_y = d_row_y0 + len(PRIM_D) * d_rh + 8
d_sens_y0 = d_sens_hdr_y + 22
d_sens_rh = 30
d_axis_y = d_sens_y0 + len(SENS_D) * d_sens_rh + 4
d_svg_h = d_axis_y - d_row_y0 + 2

# Soften OR = 1 dashed reference line (#475569, lw=1.0) & place strictly beneath white-haloed CI whiskers!
f_svg = ""
for tick_v in (0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0, 100.0):
    gx = x_or(tick_v) - XA
    is_one = abs(tick_v - 1.0) < 1e-6
    f_svg += (
        f'<line x1="{f(gx)}" y1="0" x2="{f(gx)}" y2="{r(d_svg_h)}" '
        f'stroke="{"#475569" if is_one else RULE_L}" stroke-width="{1.05 if is_one else 0.85}" '
        f'{"stroke-dasharray=\"4 3\"" if is_one else ""}/>'
    )
f_svg += f'<line x1="{f(d_fx0 - XA)}" y1="{r(d_svg_h)}" x2="{f(d_fx0 + d_fw - XA)}" y2="{r(d_svg_h)}" stroke="#94A3B8" stroke-width="1"/>'

# Render Primary Cohort I rows
for ri, (oname, rec, col, tcol, band_bg, sig) in enumerate(PRIM_D):
    ry = d_row_y0 + ri * d_rh
    yc = ry - d_row_y0 + d_rh / 2.0
    if band_bg:
        B.rect("band", f"d-band-{ri}", XA, ry + 1, FW, d_rh - 2, f"background: {band_bg}; border-radius: 4px")
    B.t(d_c_out, ry + 8, 172, [oname], 12.0, 700 if sig else 400, INK_D, "left", 15, tag=f"d-on-{ri}")
    B.t(d_c_dl,  ry + 8, 86,  [f"{rec['a']} ({rec['a_pct']}%)"], 12.0, 700 if sig else 600, BLUE_D, "right", 15, tag=f"d-dl-{ri}")
    B.t(d_c_oth, ry + 8, 86,  [f"{rec['b']} ({rec['b_pct']}%)"], 12.0, 400, SUB_D, "right", 15, tag=f"d-ot-{ri}")

    or_v = float(rec["odds_ratio"])
    lo_v, hi_v = float(rec["or_ci95"][0]), float(rec["or_ci95"][1])
    x_pt = x_or(or_v) - XA
    x_lo = x_or(lo_v) - XA
    clipped_hi = hi_v > 100.0
    # Stop >100 arrow tip cleanly 3 px LEFT of the 100 vertical gridline!
    x_hi = (d_fx0 + d_fw - 9.0 - XA) if clipped_hi else (x_or(hi_v) - XA)
    # Crisp white halo under CI whisker so intersections with gridlines/OR=1 stay razor-sharp
    f_svg += f'<line x1="{f(x_lo)}" y1="{f(yc)}" x2="{f(x_hi)}" y2="{f(yc)}" stroke="#ffffff" stroke-width="4.2" stroke-linecap="round"/>'
    f_svg += f'<line x1="{f(x_lo)}" y1="{f(yc)}" x2="{f(x_hi)}" y2="{f(yc)}" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>'
    f_svg += f'<line x1="{f(x_lo)}" y1="{f(yc - 4)}" x2="{f(x_lo)}" y2="{f(yc + 4)}" stroke="{col}" stroke-width="1.6"/>'
    if clipped_hi:
        f_svg += f'<polygon points="{f(x_hi - 1)},{f(yc - 3.8)} {f(x_hi + 5.5)},{f(yc)} {f(x_hi - 1)},{f(yc + 3.8)}" fill="{col}"/>'
    else:
        f_svg += f'<line x1="{f(x_hi)}" y1="{f(yc - 4)}" x2="{f(x_hi)}" y2="{f(yc + 4)}" stroke="{col}" stroke-width="1.6"/>'
    f_svg += f'<circle cx="{f(x_pt)}" cy="{f(yc)}" r="5.0" fill="{col}" stroke="#ffffff" stroke-width="1.5"/>'

    ci_txt = f"{lo_v:.2f}–{hi_v:.0f}" if hi_v >= 100 else f"{lo_v:.2f}–{hi_v:.2f}"
    B.t(d_c_or, ry + 8, 128, [f"{or_v:.2f} ({ci_txt})"], 12.0, 700 if sig else 400, tcol if sig else INK_D, "right", 15, tag=f"d-or-{ri}")
    B.t(d_c_p,  ry + 8, 66,  [rec["p_str"]], 12.0, 700 if sig else 400, INK_D if sig else SUB_D, "right", 15, tag=f"d-p-{ri}")
    B.t(d_c_q,  ry + 8, 66,  [rec["q_str"]], 12.0, 700 if sig else 400, tcol if sig else MUTE_D, "right", 15, tag=f"d-q-{ri}")

# Sensitivity Sub-Header & Band (soft lighter dashed divider to avoid heavy cross with OR=1!)
B.rect("band", "d-sens-bg", XA, d_sens_hdr_y - 2, FW, (d_axis_y - d_sens_hdr_y) + 1,
       f"background: {CARD_BG}; border-top: 1px dashed #B8C4D4; border-radius: 0 0 5px 5px")
B.t(d_c_out, d_sens_hdr_y + 3, 356,
    [f"Sensitivity: evaluated Cohort I-A (n = {ia_ev['n']}: 38 vs 41)"],
    12.0, 700, BLUE_D, "left", 15, tag="d-sens-hdr")
B.t(d_c_q, d_sens_hdr_y + 3, 66, ["P type"], 12.0, 700, MUTE_D, "right", 15, tag="d-sens-qh")

for ri, (oname, rec, col, tcol) in enumerate(SENS_D):
    ry = d_sens_y0 + ri * d_sens_rh
    yc = ry - d_row_y0 + d_sens_rh / 2.0
    B.t(d_c_out, ry + 7, 172, [oname], 12.0, 600, INK_D, "left", 15, tag=f"d-son-{ri}")
    B.t(d_c_dl,  ry + 7, 86,  [f"{rec['a']} ({rec['a_pct']}%)"], 12.0, 600, BLUE_D, "right", 15, tag=f"d-sdl-{ri}")
    B.t(d_c_oth, ry + 7, 86,  [f"{rec['b']} ({rec['b_pct']}%)"], 12.0, 400, SUB_D, "right", 15, tag=f"d-sot-{ri}")

    or_v = float(rec["odds_ratio"])
    lo_v, hi_v = float(rec["or_ci95"][0]), float(rec["or_ci95"][1])
    x_pt = x_or(or_v) - XA
    x_lo = x_or(lo_v) - XA
    x_hi = x_or(hi_v) - XA
    # White halo under CI & caps cleanly separates OR=1.03 upper cap from the OR=1 dashed reference line!
    f_svg += f'<line x1="{f(x_lo)}" y1="{f(yc)}" x2="{f(x_hi)}" y2="{f(yc)}" stroke="#ffffff" stroke-width="4.4" stroke-linecap="round"/>'
    f_svg += f'<line x1="{f(x_hi)}" y1="{f(yc - 4.2)}" x2="{f(x_hi)}" y2="{f(yc + 4.2)}" stroke="#ffffff" stroke-width="3.6"/>'
    f_svg += f'<line x1="{f(x_lo)}" y1="{f(yc)}" x2="{f(x_hi)}" y2="{f(yc)}" stroke="{col}" stroke-width="2.0" stroke-linecap="round"/>'
    f_svg += f'<line x1="{f(x_lo)}" y1="{f(yc - 3.5)}" x2="{f(x_lo)}" y2="{f(yc + 3.5)}" stroke="{col}" stroke-width="1.5"/>'
    f_svg += f'<line x1="{f(x_hi)}" y1="{f(yc - 3.5)}" x2="{f(x_hi)}" y2="{f(yc + 3.5)}" stroke="{col}" stroke-width="1.5"/>'
    f_svg += (
        f'<polygon points="{f(x_pt)},{f(yc - 5.4)} {f(x_pt + 5.4)},{f(yc)} {f(x_pt)},{f(yc + 5.4)} {f(x_pt - 5.4)},{f(yc)}" '
        f'fill="#ffffff" stroke="{col}" stroke-width="2.2"/>'
    )

    B.t(d_c_or, ry + 7, 128, [f"{or_v:.2f} ({lo_v:.2f}–{hi_v:.2f})"], 12.0, 600, tcol, "right", 15, tag=f"d-sor-{ri}")
    B.t(d_c_p,  ry + 7, 66,  [rec["p_str"]], 12.0, 700, INK_D, "right", 15, tag=f"d-sp-{ri}")
    B.t(d_c_q,  ry + 7, 66,  ["nominal"],    12.0, 400, MUTE_D, "right", 15, tag=f"d-sq-{ri}")

svg_at(XA, d_row_y0, FW, d_svg_h + 4, f_svg, "Log-scale odds-ratio forest plot for DLPFC associations")
B.reg("plot", "plotD-forest", d_fx0, d_row_y0, d_fw, d_svg_h)

for tick_v, tlbl in ((0.1, "0.1"), (0.25, "0.25"), (1.0, "1"), (5.0, "5"), (10.0, "10"), (100.0, "100")):
    tx = x_or(tick_v)
    B.t(tx - 16, d_axis_y + 4, 32, [tlbl], 12.0, 700 if tick_v == 1.0 else 400, INK_D if tick_v == 1.0 else MUTE_D, "center", 14, tag=f"d-xt-{tlbl}")

# Cleanly separated direction cues (18 px center gap around OR = 1!) + generous footnote clearance
dir_y = d_axis_y + 21
B.t(x_or(1.0) - 127, dir_y, 118, ["← Lower on DLPFC"], 12.0, 400, SUB_D, "right", 14.5, tag="d-dir-l")
B.t(x_or(1.0) + 9,   dir_y, 150, ["Higher on DLPFC →"], 12.0, 600, BLUE_D, "left", 14.5, tag="d-dir-r")

D_END = B.t(
    XA + 8, dir_y + 21, FW - 16,
    ["Exploratory observational associations: cannot distinguish dataset-selection effects from evaluation habits; arrows denote 95% CI upper bounds > 100."],
    12.0, 400, MUTE_D, "left", 15, tag="d-foot"
)

H = round(D_END + 14)
assert H <= 1275, f"Figure 5 height {H} exceeds 1275 px 225 mm cap"
B.H = H


def allow(a, b):
    if b[0] in ("card", "band", "callout", "track", "bar", "tile", "chip") and a[0] in ("text", "icon", "swatch", "legmark"):
        return True
    if a[0] == "text" and b[0] == "plot" and a[1].startswith(("d-sens-", "d-on-", "d-dl-", "d-ot-", "d-or-", "d-p-", "d-q-", "d-s")):
        return True
    return False


if __name__ == "__main__":
    iss = check(B, allow)
    assert not iss, f"Figure 5 layout issues: {iss[:12]}"
    print("Fig 5 saved:", B.save("Figure5_evaluation.html"), "bytes", W, H)
