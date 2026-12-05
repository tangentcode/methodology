#!/usr/bin/env python3
"""Draws the board as a Petri net, in portrait: work enters at the top and falls to Done or Cancelled.

Places (circles) are board columns. Steps (bars) are what moves a card. A card is a token.
Run:  python3 petri.py ../assets/diagrams/petri.svg
Needs only the Python standard library. Edit the PLACES / STEPS / ARCS tables, then re-run.
"""
import sys

W, H = 1000, 1470
R = 40
SPINE, RIGHT, FAR, TRUNK_L, TRUNK_R, SLOT_X = 430, 700, 950, 250, 850, 120

# name -> (x, y, label lines, kind)   kind: plain | human | done | cancel | slot
PLACES = {
    'triage':  (SPINE, 130, ['Triage'], 'human'),
    'backlog': (SPINE, 320, ['Backlog'], 'plain'),
    'prog':    (SPINE, 510, ['In', 'Progress'], 'plain'),
    'needs':   (RIGHT, 440, ['Needs', 'Input'], 'human'),
    'auto':    (SPINE, 700, ['Auto', 'Review'], 'plain'),
    'staging': (SPINE, 890, ['Staging'], 'plain'),
    'human':   (640, 1085, ['Human', 'Review'], 'human'),
    'ready':   (SPINE, 1175, ['Ready'], 'plain'),
    'done':    (SPINE, 1380, ['Done'], 'done'),
    'cancel':  (RIGHT, 1380, ['Cancelled'], 'cancel'),
    'slot':    (SLOT_X, 415, ['Worker', 'slot'], 'slot'),
}

# name -> (x, y, orientation, name, who, label side, kind)   kind: auto | human
STEPS = {
    'new':     (SPINE, 40, 'h', 'new issue', 'webhook', 'r', 'auto'),
    'approve': (SPINE, 225, 'h', 'triage: approve', 'manager agent', 'r', 'auto'),
    'close':   (610, 130, 'v', 'close: not planned', 'manager agent', 'u', 'auto'),
    'launch':  (SPINE, 415, 'h', 'launch', 'free slot', 'r', 'auto'),
    'ask':     (565, 408, 'v', 'ask', 'worker', 'u', 'auto'),
    'answer':  (565, 472, 'v', 'answer', 'human', 'd', 'human'),
    'handoff': (SPINE, 605, 'h', 'push, mark ready', 'worker', 'r', 'auto'),
    'codex':   (TRUNK_L, 700, 'v', 'Codex finding', 'back to draft', 'l', 'auto'),
    'clean':   (SPINE, 795, 'h', 'clean + post-check', 'next in line', 'r', 'auto'),
    'fail':    (TRUNK_L, 890, 'v', 'tests or gate fail', 'back to draft', 'l', 'auto'),
    'gate':    (SPINE, 995, 'h', 'no label', 'gate passes', 'l', 'auto'),
    'tagged':  (640, 985, 'h', 'human-review label', 'gate passes', 'r', 'auto'),
    'approveh':(545, 1150, 'v', 'moves card to Ready', 'human approves', 'd', 'human'),
    'reject':  (TRUNK_R, 1085, 'v', 'reject', 'comments, then moves the card', 'd', 'human'),
    'sendback':(TRUNK_L, 1175, 'v', 'sent back', 'manager agent', 'l', 'auto'),
    'merge':   (SPINE, 1280, 'h', 'merge to main', 'manager agent', 'r', 'auto'),
}
BAR_LONG, BAR_SHORT = 110, 12

# polylines (list of points); the arrow is on the last segment. '@place' / '#step' resolve to the edge point.
ARCS = [
    ('#new', '@triage'), ('@triage', '#approve'), ('#approve', '@backlog'),
    ('@triage', '#close'), ('#close', [(FAR, 130), (FAR, 1380)], '@cancel'),
    ('@backlog', '#launch'), ('@slot', '#launch'), ('#launch', '@prog'),
    ('@prog', '#ask'), ('#ask', '@needs'), ('@needs', '#answer'), ('#answer', '@prog'),
    ('@prog', '#handoff'), ('#handoff', '@auto'),
    ('@auto', '#codex'), ('@auto', '#clean'), ('#clean', '@staging'),
    ('@staging', '#fail'), ('@staging', '#gate'), ('@staging', '#tagged'),
    ('#gate', '@ready'), ('#tagged', '@human'),
    ('@human', '#approveh'), ('#approveh', '@ready'), ('@human', '#reject'),
    ('@ready', '#sendback'), ('@ready', '#merge'), ('#merge', '@done'),
]
# trunks: several steps that all feed In Progress share one line
TRUNKS = [(TRUNK_L, ['codex', 'fail', 'sendback'], 'prog', 'left'),
          (TRUNK_R, ['reject'], 'prog', 'right')]
SLOT_RETURN = ('merge', 'slot')

INK, MUTE = '#1b1f24', '#5b6470'
FILL = {'plain': '#eef4ff', 'human': '#fff1d6', 'done': '#d8f3dc', 'cancel': '#fde0e0', 'slot': '#e9ecef'}
EDGE = {'plain': '#3b5bdb', 'human': '#c77700', 'done': '#2b8a3e', 'cancel': '#c92a2a', 'slot': '#495057'}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def step_box(s):
    x, y, o, *_ = STEPS[s]
    return (x - BAR_LONG / 2, y - BAR_SHORT / 2, BAR_LONG, BAR_SHORT) if o == 'h' else (x - BAR_SHORT / 2, y - 22, BAR_SHORT, 44)


def edge_point(frm, to):
    """Point on the boundary of node `frm` heading toward point `to`."""
    import math
    kind, name = frm[0], frm[1:]
    if kind == '@':
        cx, cy = PLACES[name][:2]
        dx, dy = to[0] - cx, to[1] - cy
        d = math.hypot(dx, dy) or 1
        return (cx + dx / d * R, cy + dy / d * R)
    x, y, w, h = step_box(name)
    cx, cy = x + w / 2, y + h / 2
    dx, dy = to[0] - cx, to[1] - cy
    if STEPS[name][2] == 'h':
        return (cx + max(-w / 2 + 8, min(w / 2 - 8, dx)), cy + (h / 2 if dy > 0 else -h / 2))
    return (cx + (w / 2 if dx > 0 else -w / 2), cy + max(-h / 2 + 6, min(h / 2 - 6, dy)))


def center(ref):
    if ref[0] == '@':
        return PLACES[ref[1:]][:2]
    x, y, w, h = step_box(ref[1:])
    return (x + w / 2, y + h / 2)


def path(pts, r=14):
    """SVG path through pts with rounded corners."""
    import math
    d = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        a, b = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
        k = min(r, a / 2, b / 2)
        px, py = x1 - (x1 - x0) / a * k, y1 - (y1 - y0) / a * k
        qx, qy = x1 + (x2 - x1) / b * k, y1 + (y2 - y1) / b * k
        d += f' L{px:.1f},{py:.1f} Q{x1:.1f},{y1:.1f} {qx:.1f},{qy:.1f}'
    return d + f' L{pts[-1][0]:.1f},{pts[-1][1]:.1f}'


def main(out):
    svg = []
    add = svg.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">')
    add('<title>The board as a Petri net</title>')
    add('<desc>Portrait Petri net of the board. Issues enter at the top in Triage and fall through Backlog, In Progress, Auto Review and Staging. '
        'After Staging, a pull request with the human-review label goes to Human Review and a human moves it to Ready; every other pull request goes to Ready. '
        'The manager agent merges from Ready to Done. Needs Input is a side loop from In Progress. Four steps send work back to In Progress. '
        'A worker slot is taken at launch and returned at merge. The drawing shows routes only; the swarm itself limits Staging to one pull request and merges an unlabelled one before the next enters Staging.</desc>')
    add('<defs>' + ''.join(
        f'<marker id="a-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in
        [('n', '#495057'), ('r', '#c92a2a'), ('s', '#868e96')]) + '</defs>')
    add(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')

    def arrow(pts, color='#495057', marker='n', dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ''
        add(f'<path d="{path(pts)}" fill="none" stroke="{color}" stroke-width="1.8"{extra} marker-end="url(#a-{marker})"/>')

    # arcs between places and steps
    for arc in ARCS:
        if len(arc) == 3:
            a, mid, b = arc
            pts = [edge_point(a, mid[0])] + list(mid)
            end = edge_point(b, mid[-1]) if b[0] == '@' else center(b)
            if b[0] == '@':
                cx, cy = PLACES[b[1:]][:2]
                end = (cx + R, cy)
                pts = [edge_point(a, (mid[0][0], mid[0][1]))] + list(mid[:-1]) + [(mid[-1][0], cy), end]
            arrow(pts)
            continue
        a, b = arc
        pa, pb = edge_point(a, center(b)), edge_point(b, center(a))
        if a[0] == '#':
            pa = edge_point(a, center(b))
        arrow([pa, pb])
    # trunks: each step goes out its top, up the lane, into In Progress
    for lane, members, target, side in TRUNKS:
        tx, ty = PLACES[target][:2]
        for m in members:
            sx, sy, *_ = STEPS[m]
            # step -> place arcs are drawn from the place to the step; here the step to the trunk
        top = min(STEPS[m][1] for m in members)
        dy = 0 if side == 'left' else 35
        ex = tx - R if side == 'left' else tx + (R * R - dy * dy) ** 0.5
        add(f'<path d="{path([(lane, max(STEPS[m][1] for m in members) - 22), (lane, ty + dy), (ex, ty + dy)])}" fill="none" stroke="#495057" stroke-width="1.8" marker-end="url(#a-n)"/>')
    # worker slot comes back from the merge step
    mx, my = center('#merge')
    sx, sy = PLACES['slot'][:2]
    add(f'<path d="{path([(mx - BAR_LONG / 2 + 8, my), (SLOT_X, my), (SLOT_X, sy + R)])}" fill="none" stroke="#868e96" stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#a-s)"/>')

    # steps
    for name, (x, y, o, label, who, side, kind) in STEPS.items():
        bx, by, bw, bh = step_box(name)
        col = '#c77700' if kind == 'human' else '#212529'
        add(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="2" fill="{col}"/>')
        if side == 'r':
            tx, anchor, ty = bx + bw + 10, 'start', y
        elif side == 'l':
            tx, anchor, ty = bx - 10, 'end', y
        elif side == 'u':
            tx, anchor, ty = x, 'middle', by - 20
        else:
            tx, anchor, ty = x, 'middle', by + bh + 16
        lines = [(label, 12.5, INK, '600')] + ([(who, 11, MUTE, '400')] if who else [])
        y0 = ty - (len(lines) - 1) * 7 + 4
        for i, (t, sz, c, wt) in enumerate(lines):
            add(f'<text x="{tx}" y="{y0 + i * 15}" text-anchor="{anchor}" font-size="{sz}" fill="{c}" font-weight="{wt}">{esc(t)}</text>')

    # places
    for name, (x, y, lines, kind) in PLACES.items():
        add(f'<circle cx="{x}" cy="{y}" r="{R}" fill="{FILL[kind]}" stroke="{EDGE[kind]}" stroke-width="2.2"/>')
        fs = 13 if max(len(l) for l in lines) < 9 else 12
        y0 = y + 5 - (len(lines) - 1) * 8
        for i, t in enumerate(lines):
            add(f'<text x="{x}" y="{y0 + i * 16}" text-anchor="middle" font-size="{fs}" font-weight="700" fill="{INK}">{esc(t)}</text>')
    # tokens
    for (x, y) in [(SLOT_X - 9, 428), (SLOT_X + 9, 428)]:
        pass
    for x, y in [(SLOT_X - 11, 397), (SLOT_X + 11, 397)]:
        add(f'<circle cx="{x}" cy="{y + 45}" r="4.5" fill="#212529"/>')
    # a card entering at the top, and exits labelled
    add(f'<text x="{SPINE}" y="16" text-anchor="middle" font-size="11" fill="{MUTE}">a card enters here</text>')

    # legend
    lx, ly = 40, 60
    add(f'<rect x="{lx - 14}" y="{ly - 24}" width="300" height="190" rx="8" fill="#f8f9fa" stroke="#dee2e6"/>')
    add(f'<text x="{lx}" y="{ly - 4}" font-size="12" font-weight="700" fill="{INK}">How to read it</text>')
    add(f'<circle cx="{lx + 8}" cy="{ly + 16}" r="8" fill="{FILL["plain"]}" stroke="{EDGE["plain"]}" stroke-width="1.8"/><text x="{lx + 26}" y="{ly + 20}" font-size="11" fill="{INK}">column (a card is a token in it)</text>')
    add(f'<circle cx="{lx + 8}" cy="{ly + 38}" r="8" fill="{FILL["human"]}" stroke="{EDGE["human"]}" stroke-width="1.8"/><text x="{lx + 26}" y="{ly + 42}" font-size="11" fill="{INK}">column the human watches</text>')
    add(f'<rect x="{lx}" y="{ly + 55}" width="16" height="8" rx="1.5" fill="#212529"/><text x="{lx + 26}" y="{ly + 63}" font-size="11" fill="{INK}">step done by a tool or a bot</text>')
    add(f'<rect x="{lx}" y="{ly + 73}" width="16" height="8" rx="1.5" fill="#c77700"/><text x="{lx + 26}" y="{ly + 81}" font-size="11" fill="{INK}">step done by the human</text>')
    notes = ['Routes only: the drawing does not count cards.', 'The swarm enforces two limits itself: Staging', 'holds one pull request, and an unlabelled one', 'is merged to main before the next enters Staging.']
    for i, t in enumerate(notes):
        add(f'<text x="{lx}" y="{ly + 106 + i * 14}" font-size="10.5" fill="{MUTE}"' + (' font-style="italic"' if i == 0 else '') + f'>{esc(t)}</text>')
    add('</svg>')
    open(out, 'w').write('\n'.join(svg) + '\n')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'petri.svg')
