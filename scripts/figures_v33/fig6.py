# Figure 6: Case-specific reliability reporting across all 130 uniformly audited approaches.
# Native 170 mm print standard (Tier A: W = 964 px -> 1 CSS px = 0.500 pt exact).
# 100% data-driven from data/selection_20261207/unified_coding_130.csv and data/stats_summary_130.json.
from lay import *

M = load()
S = load_stats()
V = list(M.values())
N = len(V)
C1 = [m for m in V if m["is_c1"]]
C2 = [m for m in V if m["is_c2"]]
assert N == S["n_total"] and len(C1) == S["c1_130"] and len(C2) == S["c2_130"]

ORDER = [
    "Optimal transport",
    "Image registration",
    "Neural fields & generative models",
    "Point-set registration",
    "3D graph models",
    "Embedding matching",
    "Gaussian processes",
]
SHORT_P = {
    "Optimal transport": "OT",
    "Image registration": "Image",
    "Neural fields & generative models": "Neural fields",
    "Point-set registration": "Point-set",
    "3D graph models": "3D graph",
    "Embedding matching": "Embedding",
    "Gaussian processes": "GP",
}
LABEL_B = {
    "Optimal transport": ["Optimal transport"],
    "Image registration": ["Image registration"],
    "Neural fields & generative models": ["Neural fields &", "generative models"],
    "Point-set registration": ["Point-set registration"],
    "3D graph models": ["3D graph models"],
    "Embedding matching": ["Embedding matching"],
    "Gaussian processes": ["Gaussian processes", "and spatial priors"],
}

GOLD = "#B57F00"
GOLD_STAR = "#C9840A"
GRAYF = "#E4E6EA"

# Dec 13 refined per-method descriptions (keyed by CSV Method name)
DESC = {
    "spAlignDE": "confidence, stability map, mismatch DE risk",
    "CODA (Tan)": "pseudo-slice controls + automated QC gate",
    "SLAT": "P value from random cell pairs",
    "CAST": "cosine similarity score per cell",
    "SPOmiAlign": "RoMa pixel matchability",
    "TRU-FACT": "likelihood ratio per cell pair",
    "STIM": "RANSAC flags failed slice pairs",
    "ACCREDIT": "composite quality score & cutoffs",
    "Space-map": "slice-order & dissimilarity flag",
    "VALIS": "landmark comparison (rTRE, I-B)",
    "STalign": "pixel matching prob.",
    "ST-GEARS": "anchor probabilities",
    "GMSA": "high-conf. matches",
    "DIME": "inlier probabilities",
    "THiRST": "match overlap (IoU)",
    "PHARAOH": "coverage & tile Dice",
}

LEVELS = [
    (6, "Systematic propagation", "Stability maps feed DE tests", "Systematic"),
    (5, "Controls + QC gate", "Gain gate + negative controls", "Controls + QC"),
    (4, "Cell / point score", "Filters uncertain local matches", "Cell score"),
    (3, "Pair flag or error", "Flags failed pairs / pair error", "Pair flag/error"),
    (2, "Incidental quantity", "Internal score or intermediate", "Incidental"),
    (1, "None recorded", "No alignment check recorded", "None"),
]

# Verify Panel c balanced-OT examples strictly against CSV Overlap == "Full (assumed)"
BALANCED_OT_EX = ["PASTE", "OT-knn", "JADE", "TOAST"]
assert all(
    m in M and M[m]["principle"] == "Optimal transport" and M[m]["Overlap"] == "Full (assumed)"
    for m in BALANCED_OT_EX
), "Panel c balanced-OT examples must all be coded Optimal transport + Full (assumed)"

def members(code):
    sub = [m for m in V if m["Reliability"] == code]
    return sorted(sub, key=lambda m: (ORDER.index(m["principle"]), m["short"].lower()))

N_DES = sum(1 for m in V if m["cred"])
N_INC = len(members("Incidental"))
N_NONE = len(members("None"))
C1_NONE = [m for m in members("None") if m["is_c1"]]
C2_NONE = [m for m in members("None") if m["is_c2"]]
assert N_DES + N_INC + N_NONE == N

ci_no = S["wilson_ci95"]["no_rel_130"]["ci95"]
ci_des = S["wilson_ci95"]["designed_rel_130"]["ci95"]
ex_inf = S["sensitivity_excluding_infrastructure"]

# ---------- Board setup (Tier A: W = 964 px -> 1 CSS px = 0.500 pt exact at 170 mm) ----------
W = 964
MX = 16
INNER_W = W - 2 * MX  # 932 px
B = RBoard(W, 1220, "Figure 6: Case-specific reliability reporting across all 130 approaches")

def header(x, y, letter, title, sub=None, w=INNER_W):
    B.t(x, y - 1, 22, [letter], 20, 700, INK, "left", 22, tag=f"letter-{letter}")
    B.t(x + 24, y + 1, w - 24, [title], 15.0, 700, INK, "left", 19, tag=f"title-{letter}")
    if sub:
        lines = wrap(sub, 12.0, w - 24)
        return B.t(x + 24, y + 22, w - 24, lines, 12.0, 400, SUB, "left", 15.5, tag=f"sub-{letter}")
    return y + 22

def svg_at(x, y, w, h, body, label):
    B.E.append(
        f'<svg role="img" aria-label="{esc(label)}" width="{r(w)}" height="{r(h)}" viewBox="0 0 {r(w)} {r(h)}" '
        f'style="position: absolute; left: {r(x)}px; top: {r(y)}px; width: {r(w)}px; height: {r(h)}px; overflow: visible">{body}</svg>'
    )

def mech_spalignde_html():
    s1 = '<rect x="1" y="4" width="38" height="36" rx="4" fill="#EEF4FA" stroke="#C4D3E6" stroke-width="1"/>'
    pal = ["#2E8B57", "#4CA772", "#9DD4B2", "#F5C56B", "#E06D53"]
    for i in range(4):
        for j in range(4):
            c = pal[min(4, max(0, i + (1 if j == 3 else 0)))]
            s1 += f'<rect x="{5 + j * 8}" y="{8 + i * 7.2}" width="6.5" height="6" rx="1" fill="{c}"/>'
    s2 = '<rect x="57" y="4" width="38" height="36" rx="4" fill="#FBF7EE" stroke="#E2D2AA" stroke-width="1"/>'
    s2 += '<path d="M 62 13 Q 76 7 90 15 M 62 22 Q 76 18 90 24 M 62 31 Q 76 35 90 29" fill="none" stroke="#B57F00" stroke-width="1.5"/>'
    s2 += '<circle cx="83" cy="27" r="4.5" fill="#D23A2F" fill-opacity="0.25" stroke="#D23A2F" stroke-width="1.2"/>'
    s3 = '<rect x="113" y="4" width="38" height="36" rx="4" fill="#FDF3F2" stroke="#E5C0BC" stroke-width="1"/>'
    for idx, (bh, col) in enumerate([(22, "#2F6DB5"), (13, "#2F6DB5"), (19, "#D23A2F"), (9, "#9AA4B5")]):
        s3 += f'<rect x="{118 + idx * 7.5}" y="{36 - bh}" width="5.2" height="{bh}" rx="1" fill="{col}"/>'
    arrs = (
        '<path d="M 41 22 L 51 22" stroke="#6b7385" stroke-width="1.6" stroke-linecap="round"/>'
        '<polygon points="51,19 55,22 51,25" fill="#6b7385"/>'
        '<path d="M 97 22 L 107 22" stroke="#6b7385" stroke-width="1.6" stroke-linecap="round"/>'
        '<polygon points="107,19 111,22 107,25" fill="#6b7385"/>'
    )
    svg_m = f'<svg width="152" height="44" viewBox="0 0 152 44" style="flex:0 0 152px">{s1}{s2}{s3}{arrs}</svg>'
    txt_m = (
        f'<div style="flex:1; min-width:0">'
        f'<div style="font-size:12px; font-weight:700; color:{INK}; line-height:15px">Local confidence → stability map → DE risk</div>'
        f'<div style="font-size:12px; color:{SUB}; line-height:15px; margin-top:2px">'
        f'<span style="color:#8A5A00; font-weight:600">Preprint; assumes stable genes &amp; external batch correction.</span></div></div>'
    )
    return f'<div style="display:flex; align-items:center; gap:10px; width:100%; height:100%">{svg_m}{txt_m}</div>'

def mech_coda_html():
    # All embedded SVG text >= 12.0 px (6.0 pt at 170 mm) with generous horizontal spacing
    svg_c = (
        '<svg width="168" height="54" viewBox="0 0 168 54" style="flex:0 0 168px">'
        '<rect x="0.5" y="1" width="167" height="52" rx="5" fill="#FAFBFC" stroke="#D5DCE6" stroke-width="1"/>'
        '<path d="M 6 48 C 18 48, 22 20, 40 20 C 58 20, 62 48, 74 48 Z" fill="#CBD2DE" fill-opacity="0.65" stroke="#7E8899" stroke-width="1.2"/>'
        '<path d="M 90 48 C 102 48, 108 18, 126 18 C 144 18, 150 48, 162 48 Z" fill="#2E8B57" fill-opacity="0.22" stroke="#2E8B57" stroke-width="1.4"/>'
        '<line x1="82" y1="16" x2="82" y2="50" stroke="#C8382D" stroke-width="1.8" stroke-dasharray="3 2"/>'
        '<text x="40" y="43" font-size="12" text-anchor="middle" fill="#4a5466">controls</text>'
        '<text x="126" y="43" font-size="12" text-anchor="middle" fill="#1F6B40" font-weight="700">real pair</text>'
        '<text x="82" y="13" font-size="12" text-anchor="middle" fill="#C8382D" font-weight="700">QC gate</text>'
        '</svg>'
    )
    txt_c = (
        f'<div style="flex:1; min-width:0">'
        f'<div style="font-size:12px; font-weight:700; color:{INK}; line-height:15px">Gain gate calibrated on negative controls</div>'
        f'<div style="font-size:12px; color:{SUB}; line-height:15px; margin-top:2px">'
        f'Residual error at the interface in µm remains unknown.</div></div>'
    )
    return f'<div style="display:flex; align-items:center; gap:10px; width:100%; height:100%">{svg_c}{txt_c}</div>'

# =========================================================================
# PANEL a: Six categories of case-specific reliability reporting
# =========================================================================
yb_a = header(
    MX, 14, "a", f"Six categories of case-specific reliability reporting (all {N} approaches)",
    f"Classification by highest reported check (Box 3): {N_NONE}/{N} ({pct_int(N_NONE, N)}%; 95% CI {ci_no[0]}–{ci_no[1]}%) "
    f"had no recorded diagnostic ({ex_inf['no_rel']} [{ex_inf['no_rel_pct']}%] excl. 2 infrastructure tools). "
    f"Only VALIS (I-B) compared pair error with manual fiducials."
)

# Top Designed-Reliability Banner with gold ★ and explicit 95% CI
BAN_Y = yb_a + 8
BAN_H = 26
B.rect("banner", "top-banner", MX + 28, BAN_Y, W - MX - (MX + 28), BAN_H,
       "background: #FBF4E2; border: 1px solid #E5CE94; border-radius: 7px")
banner_html = (
    f'<span style="color:{GOLD_STAR}; font-weight:700">★</span> '
    f'<b>Categories 3–6, designed reliability:</b> '
    f'{N_DES}/{N} ({pct_int(N_DES, N)}%, 95% CI {ci_des[0]}–{ci_des[1]}%; '
    f'Cohort I {N_DES}/{len(C1)} [{pct_int(N_DES, len(C1))}%]; Cohort II 0/{len(C2)})'
)
B.text(MX + 38, BAN_Y + 5, W - MX - (MX + 48), banner_html, 12.0, 400, INK, "left", 16)
B.reg("text", "banner-txt", MX + 38, BAN_Y + 5, W - MX - (MX + 48), 16)

ROW0 = BAN_Y + BAN_H + 8
BAND_X = MX + 28        # 44
BAND_W = W - MX - BAND_X  # 904 (right edge = 948)
BADGE_X = BAND_X + 10   # 54
TX = BADGE_X + 34       # 88
TW_ = 172               # 88..260
CX0 = TX + TW_ + 8      # 268
PAD_R = 14              # Mandatory >= 14 px right inner padding inside row bands
CAV = (W - MX - PAD_R) - CX0  # 934 - 268 = 666 px
RG = 7

zero_parts = []
for p in ORDER:
    sub_p = [m for m in V if m["principle"] == p]
    if not any(m["cred"] for m in sub_p):
        zero_parts.append(f"0/{len(sub_p)} {SHORT_P[p]}")
zero_strip = "0 designed: " + " · ".join(zero_parts)

rows_y = {}
rows_h = {}
cur_y = ROW0

def render_card(m, x, y, w, h):
    assert x + w <= W - MX - 10, f"Card {m['name']} overflows right edge: {x + w} > {W - MX - 10}"
    cl = CLASS[m["principle"]]
    is_valis = m["name"] == "VALIS"
    pills = []
    if is_valis:
        pills.append(
            '<span style="display:inline-block;white-space:nowrap;font-size:11px;font-weight:700;'
            'color:#8A6000;background:#FBF0CF;padding:0.5px 4px;border-radius:3px">FIDUCIAL-CHECKED</span>'
        )
    if m["is_preprint"]:
        pills.append(
            '<span style="display:inline-block;white-space:nowrap;font-size:11px;font-weight:600;'
            'color:#5f687a;background:#EEF0F4;padding:0.5px 4px;border-radius:3px">PREPRINT</span>'
        )
    if m["nocode"]:
        pills.append(
            '<span style="display:inline-block;white-space:nowrap;font-size:11px;font-weight:600;'
            'color:#A3291F;background:#F9E2E0;padding:0.5px 4px;border-radius:3px">NO CODE</span>'
        )
    pill_html = (" " + " ".join(pills)) if pills else ""
    disp_name = m["short"]  # Cleanly renders "Open-ST / STIM" for STIM!
    desc_txt = DESC.get(m["name"], m["Reliability"])
    if is_valis:
        # VALIS fix: warm cream fill, outer gold border, inset 4px green stripe (zero gold/green seam clash!)
        stripe = f'<div style="position:absolute;left:4px;top:4px;bottom:4px;width:4px;border-radius:2px;background:{cl["dark"]}"></div>'
        inner = (
            f'{stripe}'
            f'<div style="font-size:12.4px;line-height:15.5px;font-weight:700;color:{INK}">{esc(disp_name)}{pill_html}</div>'
            f'<div style="font-size:12px;line-height:15px;color:{SUB};margin-top:2px">{esc(desc_txt)}</div>'
        )
        B.rect(
            "chip", f"chip-{m['name']}", x, y, w, h,
            f"padding:6px 8px 6px 14px;background:#FFFDF4;border:1.8px solid {GOLD};border-radius:7px",
            inner,
        )
    else:
        inner = (
            f'<div style="font-size:12.4px;line-height:15.5px;font-weight:700;color:{INK}">{esc(disp_name)}{pill_html}</div>'
            f'<div style="font-size:12px;line-height:15px;color:{SUB};margin-top:2px">{esc(desc_txt)}</div>'
        )
        B.rect(
            "chip", f"chip-{m['name']}", x, y, w, h,
            f"padding:6px 8px 6px 10px;background:#ffffff;border:1px solid #DDE2EB;border-left:4.5px solid {cl['dark']};border-radius:7px",
            inner,
        )

for lv, name, desc, code in LEVELS:
    y = cur_y
    rows_y[lv] = y
    designed = lv >= 3
    mem = members(code)
    n = len(mem)

    if lv in (6, 5):
        row_h = 84
    elif lv in (4, 3):
        n_rows_g = math.ceil(n / 2)
        row_h = 16 + n_rows_g * 54 + (n_rows_g - 1) * 7
    elif lv == 2:
        n_rows_g = math.ceil(n / 3)
        row_h = 16 + n_rows_g * 52 + (n_rows_g - 1) * 7
    else:
        row_h = 92

    rows_h[lv] = row_h
    cur_y += row_h + RG

    band_bg = "#FBF4E2" if designed else (INCIDENTAL_LIGHT if lv == 2 else "#F4F5F7")
    badge_bg = GOLD if designed else (INCIDENTAL_DARK if lv == 2 else "#5f6878")
    B.rect("band", f"band{lv}", BAND_X, y, BAND_W, row_h, f"background: {band_bg}; border-radius: 10px")
    B.rect("badge", f"badge{lv}", BADGE_X, y + row_h / 2 - 14, 28, 28,
           f"display:flex;align-items:center;justify-content:center;background:{badge_bg};border-radius:14px;"
           f"font-size:14px;font-weight:700;color:#ffffff", f"<span>{lv}</span>")

    cnt = f"{n} approach" + ("es" if n != 1 else "") + (f" ({pct_int(n, N)}%)" if lv in (1, 2) else "")
    desc_lines = wrap(desc, 12.0, TW_)
    blk_h = 16 + 2 + len(desc_lines) * 15 + 4 + 15.5
    t_top = y + (row_h - blk_h) / 2
    y_n = B.t(TX, t_top, TW_, [[(name, True)]], 12.5, 400, INK, "left", 16, tag=f"lvname{lv}")
    y_d = B.t(TX, y_n + 2, TW_, desc_lines, 12.0, 400, SUB, "left", 15, tag=f"lvdesc{lv}")
    B.t(TX, y_d + 4, TW_, [cnt], 12.0, 700, INK, "left", 15.5, tag=f"lvcnt{lv}")

    if lv == 1:
        # White backing box makes harmonized Cohort I (#7A869A) vs Cohort II (#C9D1DF) greys pop cleanly!
        cols = 29
        pitch = 10.6
        d_dot = 7.4
        gw = cols * pitch + 2
        gh = 4 * pitch + 2
        dot_box_w = gw + 14
        dot_box_h = row_h - 16
        B.rect("dotbox", "dotbox1", CX0, y + 8, dot_box_w, dot_box_h,
               "background:#ffffff;border:1px solid #DDE2EB;border-radius:7px")
        body_dots = ""
        order_1 = C1_NONE + C2_NONE
        for k, m in enumerate(order_1):
            cx_d = (k % cols) * pitch + d_dot / 2 + 1
            cy_d = (k // cols) * pitch + d_dot / 2 + 1
            if m["is_c1"]:
                body_dots += f'<circle cx="{f(cx_d)}" cy="{f(cy_d)}" r="{f(d_dot / 2)}" fill="{COHORT_C1_GREY}"><title>{esc(m["short"])}</title></circle>'
            else:
                body_dots += f'<circle cx="{f(cx_d)}" cy="{f(cy_d)}" r="{f(d_dot / 2 - 0.3)}" fill="{COHORT_C2_GREY}" stroke="#9AA4B5" stroke-width="0.6"><title>{esc(m["short"])}</title></circle>'
        gx = CX0 + 7
        gy = y + (row_h - gh) / 2
        svg_at(gx, gy, gw, gh, body_dots, f"{N_NONE} dots without recorded reliability diagnostics")
        B.reg("dots", "dots1", gx, gy, gw, gh)

        kx = CX0 + dot_box_w + 14
        kw = (W - MX - PAD_R) - kx
        B.rect("legdot", "legdot-a", kx, y + 14, 10, 10, f"background:{COHORT_C1_GREY};border-radius:5px")
        B.t(kx + 15, y + 11, kw - 15,
            [f"Cohort I: {len(C1_NONE)}/{len(C1)} ({pct_int(len(C1_NONE), len(C1))}%)"],
            12.0, 600, INK, "left", 15.5, tag="leg1a")
        B.rect("legdot", "legdot-b", kx, y + 34, 10, 10,
               f"background:{COHORT_C2_GREY};border:1px solid #9AA4B5;border-radius:5px")
        B.t(kx + 15, y + 31, kw - 15,
            [f"Cohort II: {len(C2_NONE)}/{len(C2)} ({pct_int(len(C2_NONE), len(C2))}%)"],
            12.0, 400, INK, "left", 15.5, tag="leg1b")
        B.t(kx, y + 52, kw, wrap(zero_strip, 12.0, kw, bold=True), 12.0, 600, SUB, "left", 15, tag="leg1c")
        continue

    if lv in (6, 5):
        card_w = 216
        card_h = 66
        render_card(mem[0], CX0, y + (row_h - card_h) / 2, card_w, card_h)
        ix = CX0 + card_w + 10
        iw = (W - MX - PAD_R) - ix  # 440 px
        mech_html = mech_spalignde_html() if lv == 6 else mech_coda_html()
        B.rect("mech", f"mech-{lv}", ix, y + (row_h - card_h) / 2, iw, card_h,
               "padding: 5px 10px; background: #FFFDF7; border: 1px solid #E9DAB4; border-radius: 7px", mech_html)
    else:
        ncols = 2 if lv in (4, 3) else 3
        chg = 10 if ncols == 2 else 8
        card_h = 54 if lv in (4, 3) else 52
        card_w = (CAV - (ncols - 1) * chg) / ncols
        for k, m in enumerate(mem):
            rc, cc = divmod(k, ncols)
            cx_c = CX0 + cc * (card_w + chg)
            cy_c = y + 8 + rc * (card_h + 7)
            render_card(m, cx_c, cy_c, card_w, card_h)

ROWS_END = cur_y - RG

# Left grouping brackets + rotated labels (12.0 px = 6.0 pt)
bx = MX + 18
y_top36 = rows_y[6] + 4
y_bot36 = rows_y[3] + rows_h[3] - 4
y_top12 = rows_y[2] + 4
y_bot12 = rows_y[1] + rows_h[1] - 4
br_svg = (
    f'<path d="M 8 {f(y_top36 - ROW0)} L 2 {f(y_top36 - ROW0)} L 2 {f(y_bot36 - ROW0)} L 8 {f(y_bot36 - ROW0)}" '
    f'fill="none" stroke="{GOLD}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    f'<path d="M 8 {f(y_top12 - ROW0)} L 2 {f(y_top12 - ROW0)} L 2 {f(y_bot12 - ROW0)} L 8 {f(y_bot12 - ROW0)}" '
    f'fill="none" stroke="#8A92A1" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
)
svg_at(bx, ROW0, 10, ROWS_END - ROW0, br_svg, "Grouping brackets")
B.reg("bracket", "br-left", bx, ROW0, 10, ROWS_END - ROW0)

lbl_des = "Designed (Categories 3–6)"
B.rot_label(MX + 13, (y_top36 + y_bot36) / 2 + tw(lbl_des, 12.0, True) / 2, lbl_des, 12.0, 700, GOLD, 15, -90, tag="br-lbl-des")
lbl_abs = "Incidental / none"
B.rot_label(MX + 13, (y_top12 + y_bot12) / 2 + tw(lbl_abs, 12.0) / 2, lbl_abs, 12.0, 400, SUB, 15, -90, tag="br-lbl-abs")

# Compact 4-chip Principle Color Legend anchored directly under Panel a
PLEG_Y = ROWS_END + 8
px_l = BAND_X
B.t(px_l, PLEG_Y, 154, ["Card left bar (principle):"], 12.0, 700, SUB, "left", 15.5, tag="pleg-hdr")
px_l += 148
for p_key, p_short in [
    ("Image registration", "Image registration"),
    ("Point-set registration", "Point-set registration"),
    ("Embedding matching", "Embedding matching"),
    ("Optimal transport", "Optimal transport"),
]:
    col_p = CLASS[p_key]["dark"]
    B.rect("legmark", f"pleg-{p_key}", px_l, PLEG_Y + 2, 6, 12, f"background:{col_p};border-radius:2px")
    w_lbl = math.ceil(tw(p_short, 12.0) + 4)
    B.t(px_l + 10, PLEG_Y, w_lbl, [p_short], 12.0, 400, INK, "left", 15.5, tag=f"pleg-t-{p_key}")
    px_l += 10 + w_lbl + 16
A_BOTTOM = PLEG_Y + 20

# =========================================================================
# BOTTOM ROW: Panel b (left) + Panel c (right)
# =========================================================================
YB = A_BOTTOM + 16
PWB = 496
CG_BC = 22
XC = MX + PWB + CG_BC  # 534
PWC = W - MX - XC      # 414

# ---------- Panel b ----------
yb2 = header(
    MX, YB, "b", f"Reliability by mathematical principle (n = {N})",
    "Within-principle shares (0–100%); approach count (n) shown on y-axis", w=PWB
)
ly_b = yb2 + 8
leg_b_spec = [
    (GOLD, "Designed (3–6)", 0, 102),
    (INCIDENTAL_DARK, "Incidental (2)", 118, 92),
    (GRAYF, "None recorded", 226, 100),
]
for k, (col, s, dx, wt) in enumerate(leg_b_spec):
    lx_ = MX + 24 + dx
    B.rect("legmark", f"legB{k}", lx_, ly_b + 2, 12, 12, f"background:{col};border-radius:3px")
    B.t(lx_ + 16, ly_b, wt, [s], 12.0, 400, INK, "left", 15.5, tag=f"legB-{s}")

by = ly_b + 26
LWB = 158
BXB = MX + 24 + LWB + 8   # 206
BWB = 166                 # 206..372
NOTE_X = BXB + BWB + 8    # 380
NOTE_W = MX + PWB - NOTE_X  # 132 px

for c in ORDER:
    sub = [m for m in V if m["principle"] == c]
    des = sum(1 for m in sub if m["cred"])
    inc = sum(1 for m in sub if m["Reliability"] == "Incidental")
    non = len(sub) - des - inc
    lbl_lines = list(LABEL_B[c])
    lbl_lines[-1] = f"{lbl_lines[-1]} ({len(sub)})"
    row_h_b = 34 if len(lbl_lines) == 2 else 28
    bar_h_b = 20
    bar_y = by + (row_h_b - bar_h_b) / 2
    lh_lbl = 14.5
    B.t(MX + 24, by + (row_h_b - len(lbl_lines) * lh_lbl) / 2, LWB, lbl_lines, 12.0, 400, INK, "right", lh_lbl, tag=f"clsB-{c}")

    x = BXB
    segs = [(des, GOLD), (inc, INCIDENTAL_DARK), (non, GRAYF)]
    nz = [i for i, (v, _) in enumerate(segs) if v]
    for si, (v, col) in enumerate(segs):
        if not v:
            continue
        wv = BWB * v / len(sub)
        gap = 1.5 if si != nz[-1] else 0
        rad = "3px" if len(nz) == 1 else ("3px 0 0 3px" if si == nz[0] else ("0 3px 3px 0" if si == nz[-1] else "0"))
        B.rect("bar", f"bB-{c}-{si}", x, bar_y, max(2.5, wv - gap), bar_h_b, f"background:{col};border-radius:{rad}")
        x += wv

    if des:
        note = f"{des}/{len(sub)} ({pct_int(des, len(sub))}%)" + (f", {inc} incid." if inc else "")
    elif inc:
        note = f"0/{len(sub)}, {inc} incid."
    else:
        note = f"0/{len(sub)}"
    B.t(NOTE_X, bar_y + 2, NOTE_W, [note], 12.0, 600 if des else 400, INK if des else SUB, "left", 15.5, tag=f"noteB-{c}")
    by += row_h_b + 3

B.rect("axis", "b-xaxis", BXB, by - 1, BWB, 1, "background:#c3c2b7")
for frac, lbl_t in [(0.0, "0%"), (0.5, "50%"), (1.0, "100%")]:
    tx_ = BXB + frac * BWB
    B.t(tx_ - 20, by + 3, 40, [lbl_t], 12.0, 400, SUB, "center", 15, tag=f"b-xt-{lbl_t}")
B_END = B.t(
    MX + 24, by + 23, PWB - 24,
    wrap("Note: Categories 3–6 reflect mechanism design; only VALIS (I-B) compares pair error with manual fiducials.", 12.0, PWB - 24),
    12.0, 400, SUB, "left", 15.5, tag="b-note"
)

# ---------- Panel c ----------
yc = header(
    XC, YB, "c", "Quantities with a different purpose",
    "These quantities need not measure spatial displacement.", w=PWC
)
NOT = [
    ("Optimal-transport coupling weights (Π<sub style=\"font-size:11px;vertical-align:-2px\">ij</sub>)",
     "Optimal-transport coupling weights (Πij)",
     "Balanced transport assigns all prescribed mass, even to unrelated tissue patches.",
     ", ".join(BALANCED_OT_EX)),
    ("Uncertainty in predicted expression",
     "Uncertainty in predicted expression",
     "Expression uncertainty at a given position need not quantify errors in that position.",
     "GPSA, Eggplant, Splotch"),
    ("Internal scores and model fit",
     "Internal scores and model fit",
     "Internal fit or reconstruction accuracy may be reported without alignment diagnostics.",
     "Spateo, NTF, INST-Align, STADiffuser"),
]
cy_c = yc + 12
for k, (h1_html, h1_plain, h2, ex) in enumerate(NOT):
    # Solid dark dot • (replacing hollow ☐ squares)
    B.rect("mark", f"cmark{k}", XC + 25, cy_c + 5, 7, 7, f"background:{INK};border-radius:4px")
    B.text(XC + 38, cy_c, PWC - 38, h1_html, 12.5, 700, INK, "left", 16.5)
    B.reg("text", f"c-h{k}", XC + 38, cy_c, min(PWC - 38, tw(h1_plain, 12.5, True)), 16.5)
    yy_c = cy_c + 18
    yy_c = B.t(XC + 38, yy_c, PWC - 38, wrap(h2, 12.0, PWC - 38), 12.0, 400, SUB, "left", 15.5, tag=f"c-d{k}")
    yy_c = B.t(XC + 38, yy_c + 2, PWC - 38, [[("Examples: ", False), (ex, True)]], 12.0, 400, INK, "left", 15.5, tag=f"c-e{k}")
    cy_c = yy_c + 14
C_END = cy_c

H = round(max(B_END, C_END) + 16)
assert H <= 1265, f"Figure 6 height {H} exceeds 1265 px NAR 223 mm cap"
B.H = H

def allow(a, b):
    if b[0] in ("band", "banner", "dotbox") and a[0] in ("text", "dots"):
        return True
    return False

if __name__ == "__main__":
    iss = check(B, allow)
    assert not iss, f"Figure 6 layout issues: {iss[:10]}"
    print("Fig 6 saved:", B.save("Figure6_reliability.html"), "bytes", W, H)
