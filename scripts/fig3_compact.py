"""Compact mechanism tree for the serial-section review (170 mm print width).
Every approach receives one mathematical principle branch and one mechanism family,
verified directly against unified_coding_130.csv and evidence_en.csv (Table S3).
"""
from pathlib import Path
from html import escape
from collections import Counter
from math import sin, cos, pi
import csv, sys, subprocess
from PIL import Image

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'scripts' / 'figures_v33'))
from fig3_spec import FAMS as source
from common import CLASS, tw

out = BASE / 'figures' / 'revision_20261213'
out.mkdir(parents=True, exist_ok=True)

R = list(csv.DictReader((BASE / 'data/selection_20261207/unified_coding_130.csv').open(encoding='utf-8-sig')))
EV = list(csv.DictReader((BASE / 'data/selection_20261207/evidence_en.csv').open(encoding='utf-8-sig')))
D = {r['Method']: r for r in R}
EV_BY_ID = {r['Method ID']: r for r in EV}

FAMS = [dict(f, mem=list(f['mem'])) for f in source]

# Group mixed methods by the defining component of the reviewed operation (locked 1:1 to Table S3).
changes = {
    0: ['PASTE', 'PASTE2', 'RAFT-UP', 'MUSE', 'TOAST', 'MGW', 'SpaOT', 'GARDEN', 'moscot'],
    1: ['DeST-OT', 'SOCS', 'GenOT', 'STORIES', 'SpaTrack', 'STIFT', 'stVCR'],
    6: ['SpatialMETA', 'ACCREDIT', 'MAGPIE', 'PIVOT'],
    13: ['TRU-FACT', 'SAME'],
    14: ['SANTO', 'MAPS', 'sc3D', 'SpatialData', 'SpaMTP', 'SpatialVista'],
    20: ['Spaceland', 'Histo3D-MO', 'STEP', 'Mushroom', 'VORTEX', 'X-Pression'],
    21: ['SINTER3D', 'HoloGene', 'NTF', 'HIM-INR', 'INST-Align'],
    22: ['HoloTea', 'DeepSpatial', 'HORIZON', 'STADiffuser', 'STITCH', 'MIMYR', 'MORPHE'],
    23: ['UniST', 'isoST', 'ST-DAI', 'SpatialZ', 'C2-STi', 'STAGE', 'FEAST'],
}
names = [
    'Spatial coupling', 'Time and synthesis', 'Transport on features and graphs',
    'Direct matches', 'Elastic fit', 'Rigid fit',
    'Multimodal mapping', 'Learned alignment', 'Image features', 'Histology and atlases', 'Registration chains', 'Deformation fields',
    'Feature-based fits', 'Topology and pairs', 'Landmark fits', 'Non-rigid point sets',
    'Spatial priors',
    'Graph and alignment', 'Profiles and mixtures', 'Linked domains',
    'Morphology-guided', 'Neural fields', 'Diffusion and flow', 'Virtual sections',
]
for i, f in enumerate(FAMS):
    f['mem'] = changes.get(i, f['mem'])
    f['title'] = names[i]
    for k in f['mem']:
        assert D[k]['Principle'] == f['cls'], f'Principle mismatch for {k}: {D[k]["Principle"]} vs {f["cls"]}'
        ev_fam = EV_BY_ID.get(D[k]['Method_ID'], {}).get('Figure 3 family', '').strip()
        if ev_fam:
            assert ev_fam == f['title'], f'Table S3 family mismatch for {k}: {ev_fam} vs {f["title"]}'

assert len(FAMS) == 24 and len(R) == 130 and sorted(k for f in FAMS for k in f['mem']) == sorted(D)

aliases = {
    'ANTsX MERFISH-to-CCFv3 workflow': 'ANTsX MERFISH',
    'Zhang MERFISH-to-Nissl-to-CCF workflow': 'Zhang MERFISH',
    'Yamazaki functional-imaging-to-EASI-FISH workflow': 'Yamazaki EASI-FISH',
    'IV-LDDMM / xIV-LDDMM': 'IV/xIV-LDDMM',
    'MIIT (GreedyFHist)': 'MIIT',
    'STIM': 'Open-ST / STIM',
}

W, H = 510, 632
PAD_L, PAD_R, PAD_T, PAD_B = 10, 12, 6, 8
VB_W = W + PAD_L + PAD_R
VB_H = H + PAD_T + PAD_B

FS = 8.45
TS = 7.90
ink = '#172638'
gray = '#46566B'
gold = '#AB6902'
red = '#B33331'

trunks = []
clouds = []
branches = []
nodes = []
labels = []
boxes = []
marks = []
shown = []
member = {k: f['title'] for f in FAMS for k in f['mem']}


def path(layer, d, fc='none', sc='none', sw=1, ext=''):
    layer.append(f'<path d="{d}" fill="{fc}" stroke="{sc}" stroke-width="{sw}" {ext}/>')


def ell(layer, x, y, rx, ry, c, sc='none', sw=.7):
    layer.append(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{c}" stroke="{sc}" stroke-width="{sw}"/>')


def circle(x, y, r, c, edge='none', sw=.7):
    ell(nodes, x, y, r, r, c, edge, sw)


def width(txt, sz, bold=False, italic=False):
    return tw(txt, sz, bold, italic)


def label(x, y, v, sz=FS, c=ink, align='middle', bold=False, italic=False, code='', buffer=False):
    w = width(v, sz, bold, italic)
    ll = x - {'middle': w / 2, 'end': w, 'start': 0}[align]
    boxes.append((ll, y - sz * .79, ll + w, y + sz * .23, v))
    paint = ' paint-order="stroke" stroke="#FFFFFF" stroke-width="3.5"' if buffer else ''
    labels.append(
        f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" font-size="{sz}" fill="{c}" '
        f'font-style="{"italic" if italic else "normal"}" font-weight="{700 if bold else 400}" {code}{paint}>{escape(v)}</text>'
    )


def star(x, y, r=3.6):
    p = []
    for i in range(10):
        a = i * pi / 5 - pi / 2
        u = r * (1 if i % 2 == 0 else .44)
        p.append(f'{x + u * cos(a):.2f},{y + u * sin(a):.2f}')
    path(nodes, 'M' + ' L'.join(p) + 'Z', '#DC9310', '#9B5C02', .4)


def leaf(x, y, k, direction):
    r = D[k]
    sec = r['Cohort'].startswith('II')
    c = CLASS[r['Principle']]['dark']
    flagged = r['Starting_Pose'] == 'Needs pre-align'
    unclear = r['Starting_Pose'] == 'Unclear'
    if flagged:
        circle(x, y, 3.65, 'white', red, 1.02)
    elif unclear:
        circle(x, y, 3.55, 'white', gray, .95)
    if sec:
        nodes.append(f'<rect x="{x - 2.1:.2f}" y="{y - 2.1:.2f}" width="4.2" height="4.2" fill="{c}"/>')
    else:
        circle(x, y, 2.14, c)
    marks.append((x, y, 3.7 if (flagged or unclear) else 2.3, k))
    name = aliases.get(k, k)
    xx = x + direction * 5.6
    no = r['Install'] in ('Empty repo', 'None found')
    disp_name = f'{name} ?' if unclear else name
    label(
        xx, y + FS * .339, disp_name, FS, gray if no else ink,
        'start' if direction == 1 else 'end', False, no,
        f'data-id="{r["Method_ID"]}" data-family="{escape(member[k], quote=True)}"',
    )
    if r['Designed_Reliability'] == 'Yes':
        sx = xx + direction * (width(disp_name, FS, False, no) + 4.7)
        star(sx, y)
        marks.append((sx, y, 3.6, 'star ' + k))
    shown.append(k)


def lozenge(x0, x1, y0, y1, co, i, outline='none'):
    # Unequal lobes keep neighbouring mechanism groups distinct.
    # outline: 'none' | 'dashed' (Cohort I-B histology/atlases) | 'dotted' (Cohort I-W workflows)
    w = x1 - x0
    h = y1 - y0
    di = .06 * sin(i * 6.91)
    def v(u, k):
        return f'{x0 + w * u:.2f},{y0 + h * k:.2f}'
    z = (
        f'M{v(.47 + di, -.018)} C{v(.74 + di, -.025)} {v(.94, .01)} {v(.985, .26 + di)} '
        f'C{v(1.04, .53 + di)} {v(1, .85 + di)} {v(.82, .96)} '
        f'C{v(.64, .99)} {v(.17 + di, 1.10)} {v(.047, .86 + di)} '
        f'C{v(-.047, .65)} {v(-.021, .29 + di)} {v(.073, .14)} '
        f'Q{v(.153, .0)} {v(.47 + di, -.018)} Z'
    )
    if outline == 'dashed':
        path(clouds, z, co['light'], co['dark'], .85, 'stroke-dasharray="4.0 2.1"')
    elif outline == 'dotted':
        path(clouds, z, co['light'], co['dark'], 1.05, 'stroke-dasharray="1.1 2.2"')
    else:
        path(clouds, z, co['light'], 'none', .67, '')


def spine(i, points):
    c = CLASS[FAMS[i]['cls']]['dark']
    start = points[0]
    d = 'M %.2f %.2f' % start
    for end in points[1:]:
        x, y = start
        X, Y = end
        d += f' C{x:.2f} {y + (Y - y) * .44:.2f} {X:.2f} {Y - (Y - y) * .46:.2f} {X:.2f} {Y:.2f}'
        start = end
    path(branches, d, 'none', c, 1.95)


def branch(start, end, c, sw=1.45, v=.52, w=.48):
    x, y = start
    a, b = end
    path(branches, f'M{x:.2f} {y:.2f} C{x + (a - x) * v:.2f} {y:.2f} {a - (a - x) * w:.2f} {b:.2f} {a:.2f} {b:.2f}', 'none', c, sw)


def fan(idx, x, y, d, mem=None, step=10.4, L=24, offset=.0, anchor=None):
    f = FAMS[idx]
    co = CLASS[f['cls']]
    c = co['dark']
    seq = f['mem'] if mem is None else mem
    for j, k in enumerate(seq):
        rel = (j - (len(seq) - 1) / 2) / max(1, (len(seq) - 1) / 2)
        lx = x + d * (L * (1 - .24 * rel ** 2) + 1.7 * sin(4 * j + idx) + offset * rel)
        ly = y + step * (j - (len(seq) - 1) / 2)
        start = (x + d * (2.5 - abs(rel) * 2.5), y + rel * .5) if len(seq) > 1 else (x, y)
        branch(start, (lx, ly), c, .84, .55, .46)
        leaf(lx, ly, k, d)
    if len(seq) > 1:
        branch((x, y), (x + d * 4, y), c, 1.45)
    if anchor:
        branch(anchor, (x, y), c, 1.47)


def group(idx, x, y, d, tx, ty, box, step=10.4, L=24, offset=0, anchor=None, ts=TS):
    c = CLASS[FAMS[idx]['cls']]
    outline = 'dashed' if idx == 9 else ('dotted' if idx == 10 else 'none')
    lozenge(*box, c, idx, outline=outline)
    fan(idx, x, y, d, step=step, L=L, offset=offset, anchor=anchor)
    label(tx, ty, names[idx], ts, c['dark'], bold=True)


def trunk(idx, cmd):
    co = CLASS[FAMS[idx]['cls']]
    path(trunks, cmd, 'none', co['dark'], 2.8)


def head(i, x, y, txt, sz=10.4):
    k = FAMS[i]['cls']
    n = sum(r['Principle'] == k for r in R)
    label(x, y, f'{txt} ({n})', sz, CLASS[k]['dark'], bold=True)


def legend():
    n_c1 = sum(not r['Cohort'].startswith('II') for r in R)
    n_c2 = sum(r['Cohort'].startswith('II') for r in R)
    n_pre = sum(r['Starting_Pose'] == 'Needs pre-align' for r in R)
    n_unc = sum(r['Starting_Pose'] == 'Unclear' for r in R)
    n_diag = sum(r['Designed_Reliability'] == 'Yes' for r in R)
    n_nocode = sum(r['Install'] in ('Empty repo', 'None found') for r in R)

    y_rule = 588
    y1 = 602
    y2 = 621
    path(labels, f'M 4 {y_rule} H508', 'none', '#BECAD5', .72)

    # Row 1: exact dynamic counts from unified_coding_130.csv
    lsz = 8.05
    circle(10, y1 - 2.6, 2.34, ink)
    label(17.5, y1, f'Align or match ({n_c1})', lsz, ink, 'start')

    nodes.append(f'<rect x="108.8" y="{y1 - 4.8:.2f}" width="4.4" height="4.4" fill="{ink}"/>')
    label(118, y1, f'Pre-aligned inputs ({n_c2})', lsz, ink, 'start')

    circle(227, y1 - 2.6, 3.6, 'white', red, 1.05)
    circle(227, y1 - 2.6, 2.0, ink)
    label(234.5, y1, f'Pre-align flag ({n_pre})', lsz, ink, 'start')

    circle(336, y1 - 2.6, 3.5, 'white', gray, .95)
    circle(336, y1 - 2.6, 2.0, ink)
    label(343.5, y1, f'? Pose unclear ({n_unc})', lsz, ink, 'start')

    star(431, y1 - 2.6)
    label(438.5, y1, f'Diagnostic ({n_diag})', lsz, ink, 'start')

    # Row 2: dynamic Italics spacing + I-B dashed vs I-W dotted distinction
    r2sz = 7.9
    x_it = 6.0
    label(x_it, y2, 'Italics', r2sz, gray, 'start', italic=True)
    x_after_it = x_it + width('Italics', r2sz, italic=True) + 2.6
    s_nocode = f'indicate no usable public code ({n_nocode}).'
    label(x_after_it, y2, s_nocode, r2sz, gray, 'start')

    # Inline dashed swatch (I-B) + dotted swatch (I-W)
    x_ib = x_after_it + width(s_nocode, r2sz) + 12.0
    path(labels, f'M {x_ib:.1f} {y2 - 2.5:.1f} h 14', 'none', CLASS['Image registration']['dark'], 1.0, 'stroke-dasharray="4.0 2.0"')
    s_ib = 'Histology/atlas (I-B);'
    label(x_ib + 17.5, y2, s_ib, r2sz, gray, 'start')

    x_iw = x_ib + 17.5 + width(s_ib, r2sz) + 8.0
    path(labels, f'M {x_iw:.1f} {y2 - 2.5:.1f} h 14', 'none', CLASS['Image registration']['dark'], 1.15, 'stroke-dasharray="1.1 2.2"')
    label(x_iw + 17.5, y2, 'Workflows (I-W).', r2sz, gray, 'start')


def draw():
    # Left crown: Image registration (35, 6 families)
    head(6, 117, 13, 'Image registration')
    trunk(6, 'M248 279 C224 224 270 118 219 96 C194 87 148 93 117 93')
    spine(6, [(117, 62), (117, 75), (117, 93), (115, 118), (118, 145), (122, 202), (120, 224)])
    group(9, 95, 59, -1, 56, 31, (3, 110, 18, 88), 9.5, 15, 2, (117, 75))
    group(7, 147, 59, 1, 180, 31, (130, 234, 20, 86), 10.1, 21, -3, (117, 62))
    group(6, 95, 134, -1, 56, 108, (2, 108, 96, 160), 10.8, 20, 0, (115, 118))
    # Widen group 8 right edge slightly for 'Open-ST / STIM' + star
    group(8, 138, 141, 1, 183, 108, (128, 240, 98, 173), 10.0, 15, 0, (118, 145))
    # Slightly open vertical step for group 10 (Cohort I-W workflows) so red rings clear twigs
    group(10, 105, 225, -1, 60, 176, (2, 116, 164, 276), 10.5, 12, 5, (122, 202))
    group(11, 140, 229, 1, 181, 189, (128, 233, 178, 270), 10.15, 16, 1, (120, 224))

    # Left central: Embedding matching (13, 3 families) — clean split node at (118, 354), zero trunk crossing
    head(3, 82, 293, 'Embedding matching')
    trunk(3, 'M240 296 C195 295 148 292 128 320 Q121 339 118 354')
    group(3, 91, 344, -1, 51, 318, (11, 96, 307, 369), 11.4, 23, 0, (118, 354))
    group(4, 94, 400, -1, 54, 386, (17, 101, 375, 410), 10.5, 34, 0, (118, 354))
    group(5, 144, 361, 1, 185, 315, (136, 228, 304, 409), 11.3, 26, -2, (118, 354))

    # Bottom left: Point-set registration (15, 4 families; Landmark fits now has 6 incl. SpatialVista)
    head(12, 111, 433, 'Point-set registration')
    trunk(12, 'M241 317 C222 370 276 481 201 492 Q167 497 115 494')
    spine(12, [(116, 475), (114, 481), (115, 494), (119, 517), (112, 536)])
    group(12, 95, 471, -1, 56, 454, (2, 107, 441, 487), 11.5, 23, 1, (116, 475))
    group(13, 145, 469, 1, 181, 452, (127, 234, 440, 485), 11.7, 20, 0, (114, 481))
    group(15, 97, 544, -1, 57, 513, (8, 106, 502, 576), 11.0, 25, -3, (112, 536))
    group(14, 144, 545, 1, 183, 507, (132, 236, 496, 584), 10.1, 22, 1, (119, 517))

    # Top right: Optimal transport (26, 3 families; Spatial coupling now 9 incl. moscot, Time & synthesis 7)
    head(0, 391, 13, 'Optimal transport')
    trunk(0, 'M261 280 C293 200 209 128 311 124 C338 124 359 125 388 124')
    co = CLASS[FAMS[0]['cls']]
    spine(0, [(388, 72), (393, 100), (388, 124), (391, 155)])
    group(0, 365, 76, -1, 324, 31, (268, 381, 18, 120), 9.4, 24, 1, (388, 72), 7.85)
    group(1, 415, 75, 1, 452, 33, (399, 507, 20, 118), 10.5, 24, -3, (393, 100), 7.8)
    # Widened bottom OT lozenge + pulled right fan so MaskGraphene sits comfortably inside the pill
    lozenge(282, 509, 128, 197, co, 2)
    label(395, 191, names[2], TS, co['dark'], bold=True)
    fan(2, 374, 155, -1, FAMS[2]['mem'][:5], 10.4, 20, 2, (391, 155))
    fan(2, 405, 155, 1, FAMS[2]['mem'][5:], 10.4, 15.5, -2, (391, 155))

    # Middle right: 3D graph models (11, 3 families) — lifted 6 units to give clean separation above GP title
    head(17, 391, 208, '3D graph models')
    trunk(17, 'M263 286 C285 253 342 276 383 266')
    group(17, 363, 242, -1, 325, 225, (272, 375, 215, 261), 10.3, 24, 1, (383, 266))
    group(18, 362, 294, -1, 324, 277, (276, 379, 267, 312), 10.2, 23, 0, (383, 266), 7.75)
    group(19, 412, 266, 1, 452, 234, (401, 505, 223, 302), 11.4, 23, 1, (383, 266))

    # Gaussian processes and spatial priors (5, 1 family — title cleanly ABOVE trunk, zero overlap!)
    head(16, 395, 324, 'Gaussian processes and spatial priors', 9.9)
    trunk(16, 'M265 311 C279 342 356 329 391 362')
    co = CLASS[FAMS[16]['cls']]
    lozenge(277, 504, 340, 398, co, 16)
    label(391, 392, names[16], TS, co['dark'], bold=True)
    fan(16, 372, 363, -1, FAMS[16]['mem'][:3], 10.2, 28, 1, (391, 362))
    fan(16, 406, 362, 1, FAMS[16]['mem'][3:], 11.0, 16, 0, (391, 362))

    # Bottom right: Neural fields and generative models (25, 4 families)
    head(20, 388, 414, 'Neural fields and generative models', 10.2)
    trunk(21, 'M253 317 C249 402 227 500 313 496 Q350 493 391 495')
    spine(20, [(392, 456), (393, 472), (391, 495), (390, 510), (394, 539)])
    group(20, 366, 461, -1, 326, 431, (274, 377, 420, 491), 9.4, 22, 4, (393, 472))
    group(21, 414, 463, 1, 452, 431, (401, 502, 421, 489), 10.2, 23, -2, (392, 456))
    group(22, 367, 546, -1, 326, 508, (276, 377, 498, 580), 9.5, 21, 2, (394, 539))
    group(23, 409, 546, 1, 451, 508, (401, 506, 498, 580), 9.5, 22, 2, (390, 510))

    # Central hub (dynamic total count)
    ell(nodes, 252, 299, 24.8, 24.7, '#E4EBF3', '#C7D4E1', .85)
    label(252, 300, str(len(R)), 14, ink, bold=True)
    label(252, 310.5, 'approaches', 7.95, ink)

    legend()


def check():
    assert Counter(shown) == Counter(D.keys())
    for j, (a, b, c, d, v) in enumerate(boxes):
        if a < -PAD_L + 2 or b < -PAD_T + 2 or c > W + PAD_R - 2 or d > H + PAD_B - 2:
            raise ValueError(('edge', v, a, b, c, d))
        for x, y, z, w, n in boxes[:j]:
            if min(z, c) - max(x, a) > -.35 and min(w, d) - max(y, b) > -.15:
                raise ValueError(('text overlap', v, n))
        for x, y, r, n in marks:
            if (x - min(max(x, a), c)) ** 2 + (y - min(max(y, b), d)) ** 2 < (r + .3) ** 2:
                raise ValueError(('symbol overlap', v, n))
    for j, (x, y, r, k) in enumerate(marks):
        for a, b, c, name in marks[:j]:
            if (x - a) ** 2 + (y - b) ** 2 < (r + c + .35) ** 2:
                raise ValueError(('symbol collision', k, name))


def export():
    dst = out / 'Figure3_method_tree.svg'
    body = '\n'.join(clouds + trunks + branches + nodes + labels)
    h_mm = 170.0 * VB_H / VB_W
    dst.write_text(
        f'''<svg xmlns="http://www.w3.org/2000/svg" width="170mm" height="{h_mm:.5f}mm" viewBox="{-PAD_L} {-PAD_T} {VB_W} {VB_H}" font-family="Arial, sans-serif" stroke-linecap="round" stroke-linejoin="round">
<title>Alignment and reconstruction by mathematical principle</title>
<desc>Seven coloured branches group {len(R)} approaches in 24 families. Nodes refer to the operation reviewed.</desc>
<rect x="{-PAD_L}" y="{-PAD_T}" width="{VB_W}" height="{VB_H}" fill="white"/>
{body}
</svg>''',
        encoding='utf-8',
    )
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(dst.with_suffix('.pdf')), str(dst)], check=True)
    subprocess.run(['rsvg-convert', '-w', '4016', '-o', str(dst.with_suffix('.png')), str(dst)], check=True)
    im = Image.open(dst.with_suffix('.png'))
    im.load()
    im.convert('RGB').save(dst.with_suffix('.png'), dpi=(600, 600), optimize=True)
    print(f'Built Figure3_method_tree: 170.0 x {h_mm:.2f} mm, {len(shown)} methods, 0 collisions')


if __name__ == '__main__':
    draw()
    check()
    export()
