"""The ICCC swim lane, drawn in code (was a slide crop, work/full/iccc-surveillance/swimlane.webp).

One alert, followed across the seven roles: a column per role, time running down. Two paths
leave the operations manager: a routine fault (grey) and a critical incident (the deck's purple).
Handoffs that break down are red and dashed, numbered 1 to 6 like the list under the diagram.
The deck drew the repair's return as a long line back to "Operator pings device to check"; here
it is the operator pinging the device again, then the same confirm, close and update steps.

Writes the SVG between the swimlane markers in tools/full/iccc-surveillance.html.
Run:  python tools/iccc_swimlane.py  then  python tools/build_work.py
"""
from pathlib import Path
from html import escape

LW, NW = 176, 140            # lane width, node width
MG = (LW - NW) // 2          # space either side of a node
RO = 9                       # a rail's distance in from the lane edge
HEAD, PT, RP, NH = 60, 26, 84, 60   # header, top pad, row pitch, node height
ROWS = 11
W = LW * 7
H = HEAD + PT + (ROWS - 1) * RP + NH + PT

FG, DIM, SOFT, LINE, CARD = '#1e1b39', '#5e5e5e', '#6b6882', '#e4e1f0', '#f6f5fc'
ACC, ACC_CARD, ACC_LINE = '#583bc0', '#f2effd', '#d3c9f7'
RED = '#c93b3b'
ROUTE = '#8a87a0'
FONT = "'DM Sans',system-ui,sans-serif"

LANES = ['ICCC operator', 'Operations manager', 'Assistant engineer', 'Field supervisor',
         'Deputy chief engineer', 'Field engineer', 'Field technician']

# id: (lane, row, label lines, kind)  kind: n routine, e emergency, d decision, s start
N = {
  'O1': (0, 0, ['Alert appears on', "the operator's", 'screen'], 's'),
  'O2': (0, 1, ['Pings the device', 'to check it'], 'n'),
  'D1': (0, 2, ['Is the device', 'responding?'], 'd'),
  'O3': (0, 3, ['Acknowledges,', 'informs the', 'manager'], 'n'),
  'O7': (0, 6, ['Pings the device', 'again'], 'n'),
  'O4': (0, 7, ['Confirms it', 'is working'], 'n'),
  'O5': (0, 8, ['Closes the', 'ticket'], 'n'),
  'O6': (0, 9, ['Updates the', 'master sheet'], 'n'),
  'M1': (1, 0, ['Reviews the', 'alert summary'], 'n'),
  'M2': (1, 1, ['Notes incident', 'type and ring', 'location'], 'n'),
  'D2': (1, 2, ['High-severity or', 'critical?'], 'd'),
  'M3': (1, 3, ['Forwards it for', 'technical', 'analysis'], 'n'),
  'M4': (1, 5, ['Briefs the', 'assistant', 'engineer'], 'e'),
  'A1': (2, 0, ['Reviews system', 'data and device', 'logs'], 'n'),
  'A2': (2, 1, ['Finds the', 'probable cause'], 'n'),
  'A3': (2, 2, ['Defines and', 'assigns the', 'repair task'], 'n'),
  'A4': (2, 5, ['Assesses the', 'emergency'], 'e'),
  'D3': (2, 6, ['Is it an', 'emergency?'], 'd'),
  'A5': (2, 7, ['Escalates to the', 'deputy chief', 'engineer'], 'e'),
  'S1': (3, 0, ['Receives the', 'work request'], 'n'),
  'S2': (3, 1, ['Assigns an', 'engineer or', 'technician'], 'n'),
  'S3': (3, 2, ['Dispatches the', 'team to site'], 'n'),
  'S4': (3, 8, ['Dispatches the', 'emergency team'], 'e'),
  'C1': (4, 4, ['Reviews the', 'incident details'], 'e'),
  'C2': (4, 5, ['Authorises an', 'emergency', 'response'], 'e'),
  'C3': (4, 6, ['Tells the field', 'supervisor to', 'deploy a team'], 'e'),
  'E1': (5, 0, ['Travels to', 'the site'], 'n'),
  'E2': (5, 1, ['Inspects the', 'device and', 'infrastructure'], 'n'),
  'E3': (5, 2, ['Assigns field', 'technicians'], 'n'),
  'E4': (5, 8, ['Assesses the', 'site'], 'e'),
  'E5': (5, 9, ['Assigns and', 'supervises', 'technicians'], 'e'),
  'E6': (5, 10, ['Confirms the job', 'is done, tells', 'the operator'], 'n'),
  'T1': (6, 2, ['Performs the', 'repair'], 'n'),
  'T2': (6, 9, ['Performs urgent', 'mitigation or', 'repair'], 'e'),
}


def L(c): return c * LW + MG            # node's left edge
def R(c): return c * LW + MG + NW       # node's right edge
def CX(c): return c * LW + LW / 2
def LR(c): return c * LW + RO           # left rail
def RR(c): return (c + 1) * LW - RO     # right rail
def TOP(r): return HEAD + PT + r * RP
def CY(r): return TOP(r) + NH / 2
def BOT(r): return TOP(r) + NH


def at(i): return N[i][0], N[i][1]


def down(a, b):
    (c, r), (_, r2) = at(a), at(b)
    return [(CX(c), BOT(r)), (CX(c), TOP(r2))]


def right(a, b, dy=0):
    (c, r), (c2, _) = at(a), at(b)
    return [(R(c), CY(r) + dy), (L(c2), CY(r) + dy)]


# edges: (points, style, label, label position, breakdown number, marker position)
E = []
def edge(pts, st='n', lab=None, lpos=None, mark=None, mpos=None):
    E.append((pts, st, lab, lpos, mark, mpos))


def gapmark(a, b):
    """a breakdown number beside a short vertical handoff"""
    (c, r), (_, r2) = at(a), at(b)
    return (CX(c) + 24, (BOT(r) + TOP(r2)) / 2)


edge(down('O1', 'O2'), 'x', mark=1, mpos=gapmark('O1', 'O2'))
edge(down('O2', 'D1'), 'x', mark=2, mpos=gapmark('O2', 'D1'))
edge(down('D1', 'O3'), 'n', 'No', (CX(0) + 8, BOT(2) + 15))
edge([(L(0), CY(2)), (LR(0), CY(2)), (LR(0), CY(7)), (L(0), CY(7))], 'n', 'Yes', (LR(0) + 6, BOT(2) + 15))
edge([(R(0), CY(3)), (RR(0), CY(3)), (RR(0), CY(0)), (L(1), CY(0))])
edge(down('M1', 'M2'))
edge(down('M2', 'D2'))
edge(down('D2', 'M3'), 'n', 'No', (CX(1) + 8, BOT(2) + 15))
edge([(L(1), CY(2)), (LR(1), CY(2)), (LR(1), CY(5)), (L(1), CY(5))], 'e', 'Yes', (LR(1) + 6, BOT(2) + 15))
edge([(R(1), CY(3)), (RR(1), CY(3)), (RR(1), CY(0)), (L(2), CY(0))])
edge(right('M4', 'A4'), 'e')
edge(down('A1', 'A2'), 'x', mark=3, mpos=gapmark('A1', 'A2'))
edge(down('A2', 'A3'))
edge([(R(2), CY(2)), (RR(2), CY(2)), (RR(2), CY(0)), (L(3), CY(0))])
edge(down('A4', 'D3'), 'e')
edge(down('D3', 'A5'), 'e', 'Yes', (CX(2) + 8, BOT(6) + 15))
ym = BOT(2) + 34
edge([(R(2), CY(6)), (RR(2), CY(6)), (RR(2), ym), (CX(2), ym), (CX(2), BOT(2))], 'n', 'No', (RR(2) - 7, TOP(6) - 8, 'end'))
edge([(R(2), CY(7)), (LR(3), CY(7)), (LR(3), CY(4)), (L(4), CY(4))], 'e')
edge(down('C1', 'C2'), 'e')
edge(down('C2', 'C3'), 'e')
edge([(L(4), CY(6)), (CX(3), CY(6)), (CX(3), TOP(8))], 'e')
edge(right('S4', 'E4'), 'e')
edge(down('S1', 'S2'))
edge(down('S2', 'S3'))
edge([(R(3), CY(2)), (RR(3), CY(2)), (RR(3), CY(0)), (L(5), CY(0))], 'x', mark=4, mpos=(CX(4), CY(0)))
edge(down('E1', 'E2'), 'x', mark=6, mpos=gapmark('E1', 'E2'))
edge(down('E2', 'E3'))
edge(right('E3', 'T1'))
edge([(R(6), CY(2)), (RR(6), CY(2)), (RR(6), CY(10) + 13), (R(5), CY(10) + 13)])
edge(down('E4', 'E5'), 'e')
edge(right('E5', 'T2'), 'e')
edge([(CX(6), BOT(9)), (CX(6), CY(10) - 13), (R(5), CY(10) - 13)], 'e')
edge([(L(5), CY(10)), (RR(0), CY(10)), (RR(0), CY(6)), (R(0), CY(6))])
edge(down('O7', 'O4'))
edge(down('O4', 'O5'))
edge(down('O5', 'O6'), 'x', mark=5, mpos=gapmark('O5', 'O6'))

COL = {'n': ROUTE, 'e': ACC, 'x': RED}


def path(pts, rad=7):
    """an orthogonal line with rounded corners"""
    d = 'M%g %g' % pts[0]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1 = abs(x1 - x0) + abs(y1 - y0)
        l2 = abs(x2 - x1) + abs(y2 - y1)
        k = min(rad, l1 / 2, l2 / 2)
        ax = x1 - (k if x1 > x0 else -k if x1 < x0 else 0)
        ay = y1 - (k if y1 > y0 else -k if y1 < y0 else 0)
        bx = x1 + (k if x2 > x1 else -k if x2 < x1 else 0)
        by = y1 + (k if y2 > y1 else -k if y2 < y1 else 0)
        d += ' L%g %g Q%g %g %g %g' % (ax, ay, x1, y1, bx, by)
    return d + ' L%g %g' % pts[-1]


def text(x, y, lines, size, weight, fill, lh=None):
    lh = lh or size * 1.22
    y0 = y - (len(lines) - 1) * lh / 2
    t = ''.join('<tspan x="%g" y="%g">%s</tspan>' % (x, y0 + i * lh, escape(s)) for i, s in enumerate(lines))
    return ('<text text-anchor="middle" dominant-baseline="central" font-size="%g" font-weight="%d" fill="%s">%s</text>'
            % (size, weight, fill, t))


def svg():
    o = ['<svg class="sl" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-labelledby="sl-t sl-d" font-family="%s">'
         % (W, H, W, H, FONT.replace("'", '&#39;')),
         '<title id="sl-t">Swim lane: one alert across seven roles</title>',
         '<desc id="sl-d">An alert reaches the ICCC operator, who pings the device. If it does not respond, the '
         'operations manager reviews it. A routine fault goes to the assistant engineer, the field supervisor, the '
         'field engineer and the field technician for repair. A critical incident goes through the assistant engineer '
         'and the deputy chief engineer to an emergency team. After the repair the operator checks the device again, '
         'closes the ticket and updates the master sheet. Six handoffs break down, numbered as in the list below.</desc>',
         '<defs>']
    for k, c in COL.items():
        o.append('<marker id="sl-a%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                 'markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.8 L9.4 5 L0 9.2z" fill="%s"/></marker>' % (k, c))
    o.append('</defs>')
    # lanes: a faint tint on every other one, hairlines between, the role on top
    for i, name in enumerate(LANES):
        if i % 2:
            o.append('<rect x="%d" y="0" width="%d" height="%d" fill="#fbfaff"/>' % (i * LW, LW, H))
        if i:
            o.append('<path d="M%d 0V%d" stroke="%s"/>' % (i * LW, H, LINE))
        o.append(text(CX(i), HEAD / 2, [name], 15, 600, ACC))
    o.append('<path d="M0 %dH%d" stroke="%s"/>' % (HEAD, W, LINE))
    # lines first, so the boxes sit over their ends
    for pts, st, *_ in E:
        dash = ' stroke-dasharray="5 4"' if st == 'x' else ''
        o.append('<path d="%s" fill="none" stroke="%s" stroke-width="1.6"%s marker-end="url(#sl-a%s)"/>'
                 % (path(pts), COL[st], dash, st))
    for i, (c, r, lines, kind) in N.items():
        x, y = L(c), TOP(r)
        if kind == 'd':
            o.append('<rect x="%g" y="%g" width="%d" height="%d" rx="%d" fill="#fff" stroke="%s" stroke-width="1.6"/>'
                     % (x, y, NW, NH, NH / 2, FG))
            o.append(text(CX(c), CY(r), lines, 14, 600, FG))
        elif kind == 's':
            o.append('<rect x="%g" y="%g" width="%d" height="%d" rx="10" fill="%s"/>' % (x, y, NW, NH, FG))
            o.append(text(CX(c), CY(r), lines, 14, 500, '#fff'))
        else:
            fill, stroke = (ACC_CARD, ACC_LINE) if kind == 'e' else (CARD, LINE)
            o.append('<rect x="%g" y="%g" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>' % (x, y, NW, NH, fill, stroke))
            o.append(text(CX(c), CY(r), lines, 14, 400, FG))
    # yes / no on the branches, and the numbered breakdowns
    for pts, st, lab, lpos, mark, mpos in E:
        if lab:
            anchor = lpos[2] if len(lpos) > 2 else 'start'
            o.append('<text x="%g" y="%g" text-anchor="%s" dominant-baseline="central" font-size="12" font-weight="600" fill="%s">%s</text>'
                     % (lpos[0], lpos[1], anchor, SOFT, lab))
        if mark:
            o.append('<circle cx="%g" cy="%g" r="10.5" fill="#fff" stroke="%s" stroke-width="1.6"/>' % (mpos[0], mpos[1], RED))
            o.append('<text x="%g" y="%g" text-anchor="middle" dominant-baseline="central" font-size="12" font-weight="600" fill="%s">%d</text>'
                     % (mpos[0], mpos[1] + .5, RED, mark))
    o.append('</svg>')
    return ''.join(o)


if __name__ == '__main__':
    f = Path(__file__).parent / 'full' / 'iccc-surveillance.html'
    s = f.read_text(encoding='utf-8')
    a, b = '<!-- swimlane -->', '<!-- /swimlane -->'
    i, j = s.index(a) + len(a), s.index(b)
    f.write_text(s[:i] + svg() + s[j:], encoding='utf-8')
    print('swim lane: %dx%d, %d boxes, %d lines' % (W, H, len(N), len(E)))
