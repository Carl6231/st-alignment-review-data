# Shared helpers for the native 170 mm print-ready figure suite.
# 100% data-driven from data/selection_20261207/unified_coding_130.csv,
# data/selection_20261207/evidence_en.csv, and data/stats_summary_130.json.
import csv, json, math, os
from decimal import Decimal, ROUND_HALF_UP
from PIL import ImageFont

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(os.path.dirname(CODE_DIR))
ROOT = os.environ.get(
    "FIG_OUT",
    os.path.join(REPO_DIR, "figures", "revision_20261213", "source"),
)
os.makedirs(ROOT, exist_ok=True)

# Unified cross-figure color tokens
INK = "#1d2433"
SUB = "#4a5466"
MUTE = "#5f687a"
LINE = "#3d4656"
ARROW = "#5b6475"
RULE = "#D9DEE7"

# Harmonized Cohort I vs Cohort II neutral grey polarity (Figs 5c & 6a)
COHORT_C1_GREY = "#7A869A"
COHORT_C2_GREY = "#C9D1DF"

# Collision-free Category 2 ("Incidental") slate-teal (distinct from OT #2F6DB5)
INCIDENTAL_DARK = "#4F6D7A"
INCIDENTAL_LIGHT = "#EBF1F4"

# Empirically benchmarked badge color (Fig 7)
BENCH_TEAL = "#0E7C7B"

CLASS = {
    "Optimal transport":                 dict(en="Optimal transport",                     dark="#2F6DB5", light="#DCE8F7"),
    "Image registration":                dict(en="Image registration",                    dark="#2E8B57", light="#DDF1E4"),
    "Embedding matching":                dict(en="Embedding matching",                    dark="#7A4FB3", light="#ECE3F7"),
    "Point-set registration":            dict(en="Point-set registration",                dark="#C46A1B", light="#FBE8D5"),
    "Gaussian processes":                dict(en="Gaussian processes and spatial priors", dark="#167F86", light="#D6EFF0"),
    "3D graph models":                   dict(en="3D graph models",                       dark="#8A6A12", light="#F3EACB"),
    "Neural fields & generative models": dict(en="Neural fields & generative models",     dark="#B03C76", light="#F7DDEA"),
}

_FONT_CANDIDATES = {
    (False, False): [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ],
    (True, False): [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    (False, True): [
        "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
        "/Library/Fonts/Arial Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    ],
    (True, True): [
        "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
        "/Library/Fonts/Arial Bold Italic.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf",
    ],
}
_FONTS = {}


def font(size, bold=False, italic=False):
    sz = max(1, int(round(size)))
    k = (sz, bold, italic)
    if k not in _FONTS:
        path = next((p for p in _FONT_CANDIDATES[(bold, italic)] if os.path.exists(p)), None)
        if path is None:
            path = next((p for p in _FONT_CANDIDATES[(False, False)] if os.path.exists(p)), None)
        _FONTS[k] = ImageFont.truetype(path, sz)
    return _FONTS[k]


def tw(s, size=14, bold=False, italic=False):
    # Scale at 10x for fractional font sizes without rounding drift
    return font(round(size * 10), bold, italic).getlength(str(s)) / 10.0


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def pct_int(k, n):
    if n == 0:
        return 0
    val = (Decimal(k) * Decimal(100)) / Decimal(n)
    return int(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


CODE_SYM = {"pip/conda": "■", "Source": "□", "Scripts": "△", "None found": "×", "Empty repo": "×"}

SHORT_DISPLAY = {
    "ANTsX MERFISH-to-CCFv3 workflow": "ANTsX MERFISH-CCFv3",
    "Zhang MERFISH-to-Nissl-to-CCF workflow": "Zhang MERFISH-Nissl-CCF",
    "Yamazaki functional-imaging-to-EASI-FISH workflow": "Yamazaki EASI-FISH",
    "IV-LDDMM / xIV-LDDMM": "IV/xIV-LDDMM",
    "STIM": "Open-ST / STIM",
}


def code_glyph_svg(install, size=9, color=INK):
    """Return a crisp, optically balanced inline SVG micro-glyph for install mode."""
    s = size
    vb = "0 0 10 10"
    style = f'display:inline-block;vertical-align:-1px;width:{s}px;height:{s}px;flex-shrink:0'
    if install == "pip/conda":
        return f'<svg viewBox="{vb}" style="{style}" aria-hidden="true"><rect x="1.5" y="1.5" width="7" height="7" rx="0.8" fill="{color}"/></svg>'
    if install == "Source":
        return f'<svg viewBox="{vb}" style="{style}" aria-hidden="true"><rect x="1.7" y="1.7" width="6.6" height="6.6" rx="0.6" fill="none" stroke="{color}" stroke-width="1.45"/></svg>'
    if install == "Scripts":
        return f'<svg viewBox="{vb}" style="{style}" aria-hidden="true"><polygon points="5,1.4 8.8,8.4 1.2,8.4" fill="none" stroke="{color}" stroke-width="1.45" stroke-linejoin="round"/></svg>'
    return f'<svg viewBox="{vb}" style="{style}" aria-hidden="true"><path d="M2 2 L8 8 M8 2 L2 8" stroke="{color}" stroke-width="1.55" stroke-linecap="round"/></svg>'


def bench_diamond_svg(size=8, color=BENCH_TEAL):
    """Crisp inline SVG diamond marking approaches included in >=1 published empirical benchmark."""
    style = f'display:inline-block;vertical-align:-0.5px;width:{size}px;height:{size}px;flex-shrink:0'
    return f'<svg viewBox="0 0 10 10" style="{style}" aria-hidden="true"><polygon points="5,0.8 9.2,5 5,9.2 0.8,5" fill="{color}"/></svg>'


def load_stats():
    with open(os.path.join(REPO_DIR, "data", "stats_summary_130.json"), encoding="utf-8") as fh:
        return json.load(fh)


def load_evidence():
    ev_path = os.path.join(REPO_DIR, "data", "selection_20261207", "evidence_en.csv")
    by_id = {}
    if os.path.exists(ev_path):
        with open(ev_path, encoding="utf-8-sig") as f:
            for r_ in csv.DictReader(f):
                by_id[r_["Method ID"]] = r_
    return by_id


def load():
    uc_path = os.path.join(REPO_DIR, "data", "selection_20261207", "unified_coding_130.csv")
    with open(uc_path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    ev_by_id = load_evidence()
    M = {}
    for r_ in rows:
        nm = r_["Method"]
        mid = r_["Method_ID"]
        ev = ev_by_id.get(mid, {})
        ex = r_["Extra_Inputs"]
        img_req = "Image/atlas" in ex
        img_opt = "Image (opt.)" in ex
        man_req = ("Manual" in ex) and ("Manual (opt.)" not in ex)
        man_opt = "Manual (opt.)" in ex
        bm_raw = (ev.get("Empirical benchmarks") or "").strip()
        is_bm = bool(bm_raw) and bm_raw.lower() not in ("none", "no", "na", "n/a", "-", "—")
        row = dict(r_)
        row["name"] = nm
        row["en"] = nm
        row["short"] = SHORT_DISPLAY.get(nm, nm)
        row["cohort"] = r_["Cohort"]
        row["principle"] = r_["Principle"]
        row["coding_depth"] = r_["Coding_Depth"]
        # Compatible with 7-tier Coding_Depth vocabulary
        cd_l = r_["Coding_Depth"].lower()
        row["is_deep"] = ("full-text" in cd_l) and ("code" in cd_l)
        row["year"] = int(r_["Year"])
        row["lang"] = None if r_["Language"] == "None/Unknown" else r_["Language"]
        row["install"] = r_["Install"]
        row["cred"] = r_["Designed_Reliability"] == "Yes"
        row["prealign"] = r_["Starting_Pose"] == "Needs pre-align"
        row["pose_unaudited"] = r_["Starting_Pose"] == "Unclear"
        row["nocode"] = r_["Install"] in ("None found", "Empty repo")
        row["is_preprint"] = r_["Pub_Status"] == "Preprint"
        row["is_c1"] = r_["Cohort"] in ("I-A", "I-B", "I-W")
        row["is_c1a"] = r_["Cohort"] == "I-A"
        row["is_c1b"] = r_["Cohort"] == "I-B"
        row["is_c1w"] = r_["Cohort"] == "I-W"
        row["is_c2"] = r_["Cohort"] in ("II-A", "II-B")
        row["is_c2a"] = r_["Cohort"] == "II-A"
        row["is_c2b"] = r_["Cohort"] == "II-B"
        row["img_mode"] = "Required" if img_req else ("Optional" if img_opt else "No")
        row["man_mode"] = "Required" if man_req else ("Optional" if man_opt else "No")
        row["ref"] = int(r_["Ref_No"])
        row["f3_family"] = (ev.get("Figure 3 family") or "").strip()
        row["benchmarks"] = bm_raw if is_bm else ""
        row["is_benchmarked"] = is_bm
        M[nm] = row
    assert len(M) == len(rows), f"Duplicate method names detected: {len(M)} vs {len(rows)}"
    return M


class Board:
    def __init__(self, W, H, title, target_w_mm=170.0):
        self.W, self.H, self.title = W, H, title
        self.target_w_mm = float(target_w_mm)
        self.E = []
        self.k = 0

    def add(self, s):
        self.E.append(s)

    def text(self, left, top, w, s, size=12, weight=400, color=INK, align="left", lh=None, extra=""):
        lh = lh or round(size * 1.32, 1)
        self.E.append(
            f'<div style="position: absolute; left: {r(left)}px; top: {r(top)}px; width: {r(w)}px; '
            f'font-size: {f(size)}px; line-height: {f(lh)}px; font-weight: {weight}; color: {color}; '
            f'text-align: {align};{extra}">{s}</div>'
        )

    def box(self, left, top, w, h, inner="", style=""):
        self.E.append(
            f'<div style="position: absolute; left: {r(left)}px; top: {r(top)}px; width: {r(w)}px; height: {r(h)}px; '
            f'box-sizing: border-box; {style}">{inner}</div>'
        )

    def place(self, left, top, inner, w=None, h=None, style=""):
        sz = (f" width: {r(w)}px;" if w else "") + (f" height: {r(h)}px;" if h else "")
        self.E.append(f'<div style="position: absolute; left: {r(left)}px; top: {r(top)}px;{sz} {style}">{inner}</div>')

    def seg(self, x1, y1, x2, y2, color=ARROW, sw=1.8, head=True, label=None, dash=None):
        x1, y1, x2, y2 = r(x1), r(y1), r(x2), r(y2)
        assert x1 == x2 or y1 == y2, "Only horizontal or vertical segments supported"
        h = 2.2 * sw if head else 0
        aria = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
        st = f"stroke: {color}; stroke-width: {sw}; stroke-linecap: round; stroke-linejoin: round" + (
            f"; stroke-dasharray: {dash}" if dash else ""
        )
        defs = mk = ""
        if head:
            self.k += 1
            mid = f"dc-arrow-head-filled-{self.k}"
            defs = (
                f'<defs><marker id="{mid}" orient="auto" markerWidth="5" markerHeight="5" refX="2.2" refY="2" overflow="visible">'
                f'<path d="M0 0 L4.4 2 L0 4 Z" fill="{color}" stroke="none"/></marker></defs>'
            )
            mk = f' marker-end="url(#{mid})"'
        if y1 == y2:
            n = max(1, abs(x2 - x1))
            left = min(x1, x2)
            d = f"M 0 4 L {n - h:.1f} 4" if x2 > x1 else f"M {n} 4 L {h:.1f} 4"
            self.E.append(
                f'<svg {aria} width="{n}" height="8" viewBox="0 0 {n} 8" preserveAspectRatio="none" '
                f'style="position: absolute; left: {left}px; top: {y1 - 4}px; width: {n}px; height: 8px; overflow: visible; fill: none; {st}">'
                f'{defs}<path d="{d}"{mk}></path></svg>'
            )
        else:
            n = max(1, abs(y2 - y1))
            top = min(y1, y2)
            d = f"M 4 0 L 4 {n - h:.1f}" if y2 > y1 else f"M 4 {n} L 4 {h:.1f}"
            self.E.append(
                f'<svg {aria} width="8" height="{n}" viewBox="0 0 8 {n}" preserveAspectRatio="none" '
                f'style="position: absolute; left: {x1 - 4}px; top: {top}px; width: 8px; height: {n}px; overflow: visible; fill: none; {st}">'
                f'{defs}<path d="{d}"{mk}></path></svg>'
            )

    def polyline(self, pts, color=ARROW, sw=1.8, head=True, dash=None):
        """Draw a single crisp mitered SVG path through pts = [(x, y), ...] in board coordinates."""
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, y0 = min(xs) - 8, min(ys) - 8
        w = max(xs) - x0 + 8
        h = max(ys) - y0 + 8
        defs = mk = ""
        if head:
            self.k += 1
            mid = f"dc-poly-head-{self.k}"
            defs = (
                f'<defs><marker id="{mid}" orient="auto" markerWidth="5" markerHeight="5" refX="3.4" refY="2" overflow="visible">'
                f'<path d="M0 0 L4.4 2 L0 4 Z" fill="{color}" stroke="none"/></marker></defs>'
            )
            mk = f' marker-end="url(#{mid})"'
        d = "M " + " L ".join(f"{x - x0:.1f} {y - y0:.1f}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.E.append(
            f'<svg aria-hidden="true" width="{r(w)}" height="{r(h)}" viewBox="0 0 {r(w)} {r(h)}" '
            f'style="position: absolute; left: {r(x0)}px; top: {r(y0)}px; overflow: visible;">'
            f'{defs}<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linejoin="miter" stroke-linecap="butt"{da}{mk}/></svg>'
        )

    def html(self):
        body = "\n".join(self.E)
        css_px_target = self.target_w_mm / 25.4 * 96.0
        zoom = css_px_target / float(self.W)
        h_mm = self.target_w_mm * float(self.H) / float(self.W)
        return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(self.title)}</title>
<style>
@page {{ size: {self.target_w_mm:.3f}mm {h_mm:.3f}mm; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #ffffff; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
* {{ box-sizing: border-box; }}
@media print {{
  html, body {{ width: {self.target_w_mm:.3f}mm; height: {h_mm:.3f}mm; overflow: hidden; }}
  .board {{ zoom: {zoom:.6f}; }}
}}
</style>
</head>
<body>
<div class="board" style="position: relative; width: {self.W}px; height: {self.H}px; overflow: hidden; background: #ffffff; font-family: Arial, Helvetica, sans-serif; color: {INK}">
{body}
</div>
</body>
</html>
'''

    def save(self, fname):
        os.makedirs(ROOT, exist_ok=True)
        s = self.html()
        with open(os.path.join(ROOT, fname), "w", encoding="utf-8") as fh:
            fh.write(s)
        return len(s)


def r(x):
    return int(round(x))


def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")
