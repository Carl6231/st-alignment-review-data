"""Render Figures 1–7 from the review data at 170 mm width."""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

REPO = Path(__file__).resolve().parent.parent
GEN_DIR = REPO / "scripts" / "figures_v33"
REV_DIR = REPO / "figures" / "revision_20261213"
SRC_DIR = REV_DIR / "source"
CUR_DIR = REPO / "figures" / "current"

CHROME = (
    os.environ.get("CHROME")
    or (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
        if Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome").exists()
        else None
    )
    or shutil.which("google-chrome")
    or shutil.which("chromium")
)
RSVG = shutil.which("rsvg-convert") or "/opt/homebrew/bin/rsvg-convert"

FIGURE_SPECS = {
    "fig1": {
        "stem": "Figure1_overview",
        "kind": "html",
        "script": GEN_DIR / "fig1_gen.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
    },
    "fig2": {
        "stem": "Figure2_information_use",
        "kind": "html",
        "script": GEN_DIR / "fig2c.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
    },
    "fig3": {
        "stem": "Figure3_method_tree",
        "kind": "svg",
        "script": REPO / "scripts" / "fig3_compact.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
        "png_w": 4016,
    },
    "fig4": {
        "stem": "Figure4_assumptions_heatmap",
        "kind": "html",
        "script": GEN_DIR / "fig4h.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
    },
    "fig5": {
        "stem": "Figure5_evaluation",
        "kind": "html",
        "script": GEN_DIR / "fig5.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
    },
    "fig6": {
        "stem": "Figure6_reliability",
        "kind": "html",
        "script": GEN_DIR / "fig6.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
    },
    "fig7": {
        "stem": "Figure7_decision_guide",
        "kind": "html",
        "script": GEN_DIR / "fig4.py",
        "args": [],
        "target_w_mm": 170.0,
        "max_h_mm": 226.0,
    },
}

ALL_KEYS = ["fig1", "fig2", "fig3", "fig4", "fig5", "fig6", "fig7"]


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def run_generator(key: str):
    spec = FIGURE_SPECS[key]
    env = os.environ.copy()
    env["FIG_OUT"] = str(SRC_DIR)
    cmd = [sys.executable, "-B", str(spec["script"]), *spec["args"]]
    res = subprocess.run(cmd, cwd=str(spec["script"].parent), env=env, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Generator failed for {key} ({spec['script'].name}):\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    if res.stdout.strip():
        print(f"  [{key}] {res.stdout.strip().splitlines()[-1]}")


def export_html_board(key: str):
    spec = FIGURE_SPECS[key]
    stem = spec["stem"]
    html_path = SRC_DIR / f"{stem}.html"
    pdf_path = REV_DIR / f"{stem}.pdf"
    png_path = REV_DIR / f"{stem}.png"
    if not html_path.exists():
        raise FileNotFoundError(f"Missing generated HTML: {html_path}")
    if not CHROME:
        raise RuntimeError("Google Chrome not found.")

    cmd_pdf = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=3000",
        "--no-pdf-header-footer",
        f"--print-to-pdf={str(pdf_path)}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd_pdf, capture_output=True, text=True)
    if res.returncode != 0 or not pdf_path.exists():
        raise RuntimeError(f"Chrome PDF export failed for {stem}:\n{res.stderr}")

    with fitz.open(pdf_path) as doc:
        if len(doc) != 1:
            raise RuntimeError(f"{stem}.pdf spilled onto {len(doc)} pages (expected 1)!")
        pix = doc[0].get_pixmap(dpi=600, alpha=False)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if "png_w" in spec and "png_h" in spec and im.size != (spec["png_w"], spec["png_h"]):
            im = im.resize((spec["png_w"], spec["png_h"]), Image.Resampling.LANCZOS)
        im.save(png_path, format="PNG", dpi=(600, 600), optimize=True)


def export_svg_board(key: str):
    spec = FIGURE_SPECS[key]
    stem = spec["stem"]
    svg_path = REV_DIR / f"{stem}.svg"
    pdf_path = REV_DIR / f"{stem}.pdf"
    png_path = REV_DIR / f"{stem}.png"
    if not svg_path.exists():
        raise FileNotFoundError(f"Missing generated SVG: {svg_path}")

    subprocess.run([RSVG, "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    cmd_png = [RSVG, "-f", "png", "-w", str(spec["png_w"])]
    if "png_h" in spec:
        cmd_png += ["-h", str(spec["png_h"])]
    cmd_png += ["-b", "#ffffff", "-o", str(png_path), str(svg_path)]
    subprocess.run(cmd_png, check=True)
    with Image.open(png_path) as im:
        rgb = im.convert("RGB")
        rgb.save(png_path, format="PNG", dpi=(600, 600), optimize=True)


def sync_to_current(keys: list[str]):
    CUR_DIR.mkdir(parents=True, exist_ok=True)
    for key in keys:
        spec = FIGURE_SPECS[key]
        stem = spec["stem"]
        exts = [".pdf", ".png"] + ([".svg"] if spec["kind"] == "svg" else [])
        for ext in exts:
            src = REV_DIR / f"{stem}{ext}"
            dst = CUR_DIR / f"{stem}{ext}"
            if src.exists():
                shutil.copy2(src, dst)


def preflight_figure(key: str, check_sync: bool = True) -> dict:
    spec = FIGURE_SPECS[key]
    stem = spec["stem"]
    pdf_path = REV_DIR / f"{stem}.pdf"
    png_path = REV_DIR / f"{stem}.png"
    issues = []

    with fitz.open(pdf_path) as doc:
        n_pages = len(doc)
        if n_pages != 1:
            issues.append(f"pages={n_pages}")
        page = doc[0]
        pw_pt, ph_pt = page.rect.width, page.rect.height
        pw_mm = pw_pt * 25.4 / 72.0
        ph_mm = ph_pt * 25.4 / 72.0

        tw_mm = spec["target_w_mm"]
        if abs(pw_mm - tw_mm) > 0.6:
            issues.append(f"width={pw_mm:.2f}mm!=expected {tw_mm}mm")
        if ph_mm > spec["max_h_mm"]:
            issues.append(f"height={ph_mm:.2f}mm>{spec['max_h_mm']}mm")
        if "target_h_mm" in spec and abs(ph_mm - spec["target_h_mm"]) > 0.6:
            issues.append(f"height={ph_mm:.2f}mm!=expected {spec['target_h_mm']}mm")

        spans = []
        raw = page.get_text("dict")
        for blk in raw.get("blocks", []):
            for line in blk.get("lines", []):
                for sp in line.get("spans", []):
                    txt = sp.get("text", "").strip()
                    if not txt:
                        continue
                    x0, y0, x1, y1 = sp["bbox"]
                    sz = float(sp["size"])
                    spans.append((txt, sz, x0, y0, x1, y1))

    n_spans = len(spans)
    min_pt = min((s[1] for s in spans), default=0.0)
    lt5 = [s for s in spans if s[1] < 4.95]
    lt55 = [s for s in spans if s[1] < 5.45]
    lt6 = [s for s in spans if s[1] < 5.90]

    # Check margin clipping (< 0.5 pt from page boundary)
    clipped = []
    for txt, sz, x0, y0, x1, y1 in spans:
        if x0 < 0.5 or y0 < 0.5 or x1 > pw_pt - 0.5 or y1 > ph_pt - 0.5:
            clipped.append((txt[:24], round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)))

    # Check text-to-text bounding box overlaps (shrinking bbox slightly by 12% vertically for font ascent/descent padding)
    overlaps = []
    for i in range(len(spans)):
        t1, sz1, a0, b0, a1, b1 = spans[i]
        # Shrink vertical padding slightly so tight line-height lines aren't false positives
        vh1 = (b1 - b0) * 0.16
        bb0, bb1 = b0 + vh1, b1 - vh1
        for j in range(i + 1, len(spans)):
            t2, sz2, c0, d0, c1, d1 = spans[j]
            vh2 = (d1 - d0) * 0.16
            dd0, dd1 = d0 + vh2, d1 - vh2
            ix = min(a1, c1) - max(a0, c0)
            iy = min(bb1, dd1) - max(bb0, dd0)
            if ix > 1.2 and iy > 1.2:
                area_i = ix * iy
                area_min = min((a1 - a0) * max(1e-3, bb1 - bb0), (c1 - c0) * max(1e-3, dd1 - dd0))
                if area_i / max(1e-3, area_min) > 0.18:
                    overlaps.append((t1[:22], t2[:22], round(ix, 1), round(iy, 1)))

    with Image.open(png_path) as im:
        px_w, px_h = im.size
        dpi = im.info.get("dpi", (0, 0))

    if abs(dpi[0] - 600) > 2 or abs(dpi[1] - 600) > 2:
        issues.append(f"dpi={dpi}")

    sync_ok = True
    if check_sync:
        for ext in [".pdf", ".png"]:
            cur_f = CUR_DIR / f"{stem}{ext}"
            rev_f = REV_DIR / f"{stem}{ext}"
            if not cur_f.exists() or sha256_file(cur_f) != sha256_file(rev_f):
                sync_ok = False
                issues.append(f"desync:{stem}{ext}")

    if lt5:
        issues.append(f"lt5pt={len(lt5)}")
    if clipped:
        issues.append(f"clipped={len(clipped)}")
    if overlaps:
        issues.append(f"overlaps={len(overlaps)}")

    return {
        "key": key,
        "stem": stem,
        "w_mm": pw_mm,
        "h_mm": ph_mm,
        "px_w": px_w,
        "px_h": px_h,
        "dpi": dpi,
        "n_spans": n_spans,
        "min_pt": min_pt,
        "n_lt5": len(lt5),
        "n_lt55": len(lt55),
        "n_lt6": len(lt6),
        "pct_lt6": (100.0 * len(lt6) / n_spans) if n_spans else 0.0,
        "lt55_samples": [(s[0][:24], round(s[1], 2)) for s in lt55[:6]],
        "lt6_samples": [(s[0][:24], round(s[1], 2)) for s in lt6[:6]],
        "clipped": clipped[:6],
        "overlaps": overlaps[:6],
        "sync_ok": sync_ok,
        "issues": issues,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+", choices=ALL_KEYS, help="Build/preflight only selected figure keys")
    ap.add_argument("--no-sync", action="store_true", help="Skip mirroring into figures/current/")
    ap.add_argument("--preflight-only", action="store_true", help="Skip generation/export; run preflight only")
    args = ap.parse_args()

    keys = args.only or ALL_KEYS
    REV_DIR.mkdir(parents=True, exist_ok=True)
    SRC_DIR.mkdir(parents=True, exist_ok=True)

    if not args.preflight_only:
        for k in keys:
            print(f"Building {k} ({FIGURE_SPECS[k]['stem']})...")
            run_generator(k)
            if FIGURE_SPECS[k]["kind"] == "html":
                export_html_board(k)
            elif FIGURE_SPECS[k]["kind"] == "svg":
                export_svg_board(k)
        if not args.no_sync:
            sync_to_current(keys)

    print("\n=== PREFLIGHT REPORT (170 mm Print Standard / 600 DPI) ===")
    print(f"{'Key':<5} {'PDF (mm)':<16} {'PNG (px)':<12} {'DPI':<7} {'MinPt':<6} {'<6pt':<11} {'<5pt':<5} {'Ovlp':<5} {'Clip':<5} {'Sync':<5} Status")
    any_fail = False
    for k in keys:
        r = preflight_figure(k, check_sync=not args.no_sync)
        status = "PASS" if not r["issues"] else "WARN: " + ", ".join(r["issues"])
        if r["n_lt5"] > 0 or r["clipped"] or r["overlaps"] or not r["sync_ok"]:
            any_fail = True
        print(
            f"{k:<5} {r['w_mm']:6.1f}x{r['h_mm']:<7.1f}  {r['px_w']:4d}x{r['px_h']:<5d}  "
            f"{int(round(r['dpi'][0])):3d}     {r['min_pt']:5.2f}  "
            f"{r['n_lt6']:3d} ({r['pct_lt6']:4.1f}%) {r['n_lt5']:<5d} "
            f"{len(r['overlaps']):<5d} {len(r['clipped']):<5d} {'OK' if r['sync_ok'] else 'NO':<5} {status}"
        )
        if r["lt55_samples"]:
            print(f"      <5.5pt samples: {r['lt55_samples']}")
        if r["lt6_samples"] and r["n_lt6"] <= 12:
            print(f"      <6.0pt samples: {r['lt6_samples']}")
        if r["clipped"]:
            print(f"      clipped: {r['clipped']}")
        if r["overlaps"]:
            print(f"      overlaps: {r['overlaps']}")

    if any_fail:
        print("\nPreflight detected issues needing attention.")
        sys.exit(1)
    print("\nALL PREFLIGHT CHECKS PASSED!")


if __name__ == "__main__":
    main()
