# Geometric bounding-box & polygon collision checker for RBoard figures (0 overlap verified before save).
import math
from common import *

def seg_w(segs, size):
    return sum(tw(t, size, b) for t, b in segs)

def wrap(text, size, width, bold=False):
    words = str(text).split(" ")
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_) if cur else w_
        if tw(t, size, bold) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

class RBoard(Board):
    def __init__(self, W, H, title):
        super().__init__(W, H, title)
        self.R = []
        self.P = []

    def reg(self, kind, tag, x, y, w, h):
        self.R.append((kind, tag, x, y, w, h))

    def t(self, left, top, w, lines, size=15, weight=400, color=INK, align="left", lh=None, tag="", extra=""):
        lh = lh or round(size * 1.3)
        html_lines, widths = [], []
        for ln in lines:
            segs = [(ln, weight >= 600)] if isinstance(ln, str) else ln
            widths.append(seg_w(segs, size))
            html_lines.append("".join(f"<b>{esc(s)}</b>" if (b and weight < 600) else esc(s) for s, b in segs))
        self.text(left, top, w, "<br>".join(html_lines), size, weight, color, align, lh, extra)
        tw_ = max(widths) if widths else 0
        assert tw_ <= w + 1.0, (tag, lines, tw_, w)
        x0 = left if align == "left" else (left + w - tw_ if align == "right" else left + (w - tw_) / 2)
        self.reg("text", tag or (lines[0] if isinstance(lines[0], str) else lines[0][0][0]), x0, top, tw_, lh * len(lines))
        return top + lh * len(lines)

    def rect(self, kind, tag, left, top, w, h, style, inner="", title=None):
        ttl = f' title="{esc(title)}"' if title else ""
        self.E.append(f'<div{ttl} style="position: absolute; left: {r(left)}px; top: {r(top)}px; width: {r(w)}px; height: {r(h)}px; '
                      f'box-sizing: border-box; {style}">{inner}</div>')
        self.reg(kind, tag, left, top, w, h)

    def rot_label(self, x0, ybase, s, size, weight, color, lh, ang=-45, tag=""):
        L = tw(s, size, weight >= 600)
        self.E.append(f'<div style="position: absolute; left: {r(x0)}px; top: {r(ybase - lh)}px; height: {lh}px; line-height: {lh}px; '
                      f'font-size: {size}px; font-weight: {weight}; color: {color}; white-space: nowrap; '
                      f'transform: rotate({ang}deg); transform-origin: 0 100%">{esc(s)}</div>')
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        vx, vy = math.sin(a), -math.cos(a)
        p0 = (x0, ybase); p1 = (x0 + L * ux, ybase + L * uy)
        p2 = (p1[0] + lh * vx, p1[1] + lh * vy); p3 = (x0 + lh * vx, ybase + lh * vy)
        self.P.append(("rot", tag or s, [p0, p1, p2, p3]))

def _rect_poly(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]

def _sat(P, Q, gap=0.0):
    for poly in (P, Q):
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
            ax, ay = -(y2 - y1), x2 - x1
            ln = math.hypot(ax, ay) or 1; ax /= ln; ay /= ln
            pa = [px * ax + py * ay for px, py in P]; qa = [px * ax + py * ay for px, py in Q]
            if max(pa) + gap <= min(qa) or max(qa) + gap <= min(pa):
                return False
    return True

def check(B, allow=lambda a, b: False, gap=1.5, verbose=True):
    issues = []
    items = [(k, t, _rect_poly(x, y, w, h)) for k, t, x, y, w, h in B.R] + [(k, t, p) for k, t, p in B.P]
    for k, t, p in items:
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        if min(xs) < -1.0 or min(ys) < -1.0 or max(xs) > B.W + 1.0 or max(ys) > B.H + 1.0:
            issues.append(("bounds", t, round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))))
    texts = [i for i in items if i[0] in ("text", "rot")]
    others = [i for i in items if i[0] not in ("text", "rot")]
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = texts[i], texts[j]
            if allow(a, b) or allow(b, a): continue
            if _sat(a[2], b[2], gap): issues.append(("text-text", a[1], b[1]))
    for a in texts:
        for b in others:
            if allow(a, b) or allow(b, a): continue
            if _sat(a[2], b[2], gap): issues.append(("text-" + b[0], a[1], b[1]))
    if verbose:
        for s in issues[:30]: print("ISSUE", s)
        print(len(issues), "issues")
    return issues
