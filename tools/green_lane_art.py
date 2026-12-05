"""The Green Lane thumbnail and cover: a vector city map drawn here, not exported.

    py tools/green_lane_art.py     writes img/thumbs/green-lane.svg, and the same SVG into
                                   green-lane-art.js (which also holds the motion)

The story it tells is the project's own: a rider's usual auto is the slow, expensive default;
Green Lane offers one honest alternative, the metro plus a feeder auto, sold as one trip on one
fare. The map is quiet at rest (streets, the metro line, the planned route as a faint dash, the
name); on hover (thumbs.js) the lane lights up and draws itself, the train runs to the
interchange, the auto takes the last leg, and the app's own card arrives.

Text is set in the deck's faces and turned into outlines so the home page loads no extra fonts:
Instrument Sans (the deck) for the name, Hanken Grotesk (the app) for the card. Neither has a
rupee sign, so the one in the card is drawn by hand below. The fonts are fetched from the
google/fonts repository into tools/.fonts/ (ignored) the first time this runs.

Colours are the deck's (Figma ISZtMfEXM7od7IXiOC3U4b): ground #f3f3ee, ink #12382b, accent
#3fb86a, the app's green #6fd39a on #183a27, the app's card #1c1c1c."""
import os
import re
import urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'tools', '.fonts')
SRC = {
    'inst': 'https://github.com/google/fonts/raw/main/ofl/instrumentsans/InstrumentSans%5Bwdth%2Cwght%5D.ttf',
    'hank': 'https://github.com/google/fonts/raw/main/ofl/hankengrotesk/HankenGrotesk%5Bwght%5D.ttf',
}
_cache = {}


def font(key, wght):
    if (key, wght) in _cache:
        return _cache[key, wght]
    os.makedirs(FONTS, exist_ok=True)
    path = os.path.join(FONTS, key + '.ttf')
    if not os.path.exists(path):
        urllib.request.urlretrieve(SRC[key], path)
    f = TTFont(path)
    axes = {'wght': wght}
    if key == 'inst':
        axes['wdth'] = 100
    f = instantiateVariableFont(f, axes)
    _cache[key, wght] = f
    return f


def rnd(d):
    return re.sub(r'-?\d+\.\d+', lambda m: ('%.1f' % float(m.group())).rstrip('0').rstrip('.'), d)


def text(s, key, wght, size, x, y, track=0.0, anchor='start'):
    """Outlines for `s` with its baseline at (x, y). Returns (path d, advance width in px)."""
    f = font(key, wght)
    upm = f['head'].unitsPerEm
    cmap, gs, hmtx = f.getBestCmap(), f.getGlyphSet(), f['hmtx']
    k = size / upm
    names = [cmap[ord(c)] for c in s]
    w = sum(hmtx[n][0] for n in names) * k + track * size * (len(s) - 1)
    if anchor == 'middle':
        x -= w / 2
    elif anchor == 'end':
        x -= w
    pen = SVGPathPen(gs)
    cx = x
    for n in names:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        cx += hmtx[n][0] * k + track * size
    return rnd(pen.getCommands()), w


def rupee(x, y, s, colour):
    """A rupee sign drawn as strokes, cap height s, its left edge at x, baseline y."""
    h = s
    return (f'<path d="M{x:.1f} {y - h:.1f}h{.62 * h:.1f}M{x:.1f} {y - .72 * h:.1f}h{.62 * h:.1f}'
            f'M{x + .05 * h:.1f} {y - h:.1f}h{.18 * h:.1f}a{.2 * h:.1f} {.2 * h:.1f} 0 0 1 0 {.44 * h:.1f}h-{.2 * h:.1f}'
            f'l{.42 * h:.1f} {.56 * h:.1f}" fill="none" stroke="{colour}" stroke-width="{.11 * h:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


BG, INK, ACC, APPG, APPBG, CARD = '#f3f3ee', '#12382b', '#3fb86a', '#6fd39a', '#183a27', '#1c1c1c'
ROAD, BLOCK, PARK, WATER = '#e6e8df', '#ecede6', '#e2eadc', '#dfe8e4'

# the route: home -> station A, the metro to station B, then the feeder auto to college
A, B = (262, 548), (690, 548)
LANE = 'M690 548H780Q808 548 828 528L912 444Q932 424 960 424H1034'
COLLEGE = (1046, 424)
HOME = (262, 642)


def build():
    word, ww = text('Green Lane', 'inst', 500, 132, 596, 380, track=-.02, anchor='middle')
    out = []
    out.append(f'<svg class="gl" viewBox="0 0 1192 708" preserveAspectRatio="xMidYMid meet" overflow="visible" '
               f'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">')
    # ── the city: streets run well past the frame so a tall phone card is still all map
    out.append(f'<g class="gl-map" fill="none" stroke-linecap="round">')
    out.append(f'<path d="M-700 140H1900M-700 640H1900M150 -600V1300M560 -600V1300M1010 -600V1300'
               f'M-200 1100L470 -100M760 1300L1300 330" stroke="{ROAD}" stroke-width="24"/>')
    out.append(f'<path d="M-700 380C-380 360 -150 300 10 210S260 -20 420 -260" stroke="{WATER}" stroke-width="40"/>')
    # blocks and a park, set in the gaps between the roads
    out.append(f'<g stroke="none">'
               f'<rect x="186" y="176" width="134" height="92" rx="14" fill="{BLOCK}"/>'
               f'<rect x="596" y="176" width="150" height="72" rx="14" fill="{BLOCK}"/>'
               f'<rect x="1046" y="176" width="190" height="120" rx="14" fill="{BLOCK}"/>'
               f'<rect x="40" y="430" width="78" height="170" rx="14" fill="{BLOCK}"/>'
               f'<rect x="596" y="22" width="380" height="92" rx="16" fill="{PARK}"/>'
               f'<rect x="186" y="666" width="340" height="120" rx="16" fill="{PARK}"/>'
               f'<rect x="1046" y="666" width="200" height="100" rx="16" fill="{BLOCK}"/>'
               f'</g>')
    trees = [(640, 70), (676, 56), (712, 78), (900, 64), (934, 84), (232, 700), (270, 692), (470, 704)]
    out.append('<g fill="#d3e0cc">' + ''.join(f'<circle cx="{x}" cy="{y}" r="11"/>' for x, y in trees) + '</g>')
    out.append('</g>')
    # ── the route: the planned lane as a faint dash at rest, lit and drawn on hover
    out.append(f'<path class="gl-ghost" d="{LANE}" fill="none" stroke="#c9cfc3" stroke-width="5" '
               f'stroke-dasharray="2 12" stroke-linecap="round"/>')
    out.append(f'<path class="gl-lane" d="{LANE}" fill="none" stroke="{ACC}" stroke-width="12" '
               f'stroke-linecap="round" stroke-linejoin="round" pathLength="1"/>')
    # the walk from home to the first station
    out.append(f'<path d="M{HOME[0]} {HOME[1] - 54}V{A[1] + 22}" stroke="{INK}" stroke-width="5" '
               f'stroke-dasharray="1 11" stroke-linecap="round" opacity=".5"/>')
    # the metro: a heavy line along the foot of the frame
    out.append(f'<path class="gl-metro" d="M-700 {A[1]}H{B[0]}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>')
    for (x, y) in (A, B):
        out.append(f'<circle cx="{x}" cy="{y}" r="15" fill="{BG}" stroke="{INK}" stroke-width="6"/>')
    # ── the train, parked at station A: carriages in the ink, a green band, windows lit
    tx, ty = A[0], A[1] - 30
    win = ''.join(f'<rect x="{-62 + i * 22}" y="-9" width="14" height="10" rx="3"/>' for i in range(5))
    out.append(f'<g transform="translate({tx} {ty})"><g class="gl-train">'
               f'<path d="M-76 -14Q-76 -22 -68 -22H44Q66 -22 76 4V12H-76Z" fill="{INK}"/>'
               f'<rect x="-76" y="5" width="152" height="5" fill="{ACC}"/>'
               f'<g fill="#d8efe0">{win}</g>'
               f'<path d="M50 -15H58Q68 -12 72 -2H50Z" fill="#d8efe0"/>'
               f'</g></g>')
    # ── the feeder auto, waiting at station B: an auto-rickshaw side on, its open side showing,
    #    a green body under an ink canopy, one wheel at the front and one at the back
    out.append(f'<g class="gl-auto" transform="translate({B[0] + 54} {B[1] - 10})"><g class="gl-auto-in">'
               f'<path d="M-40 -20V-46Q-40 -57 -29 -57H14Q27 -57 31 -46L40 -20Z" fill="{INK}"/>'
               f'<path d="M-30 -47H2V-21H-30Z" fill="{BG}"/>'
               f'<path d="M14 -48H19Q24 -48 26 -43L33 -22H14Z" fill="#d8efe0"/>'
               f'<path d="M-42 -22H40Q47 -22 48 -15L49 -6Q49 0 43 0H-42Q-46 0 -46 -4V-18Q-46 -22 -42 -22Z" fill="{ACC}"/>'
               f'<path d="M-26 -22V-10H4V-22" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
               f'<circle cx="-28" cy="2" r="9" fill="{INK}"/><circle cx="-28" cy="2" r="3.2" fill="{BG}"/>'
               f'<circle cx="34" cy="2" r="9" fill="{INK}"/><circle cx="34" cy="2" r="3.2" fill="{BG}"/>'
               f'</g></g>')
    # ── pins: home, and the college the trip ends at
    pin = 'M0 0C-5 -9 -17 -19 -17 -31A17 17 0 1 1 17 -31C17 -19 5 -9 0 0Z'
    out.append(f'<g class="gl-pin gl-home" transform="translate({HOME[0]} {HOME[1]})">'
               f'<path d="{pin}" fill="{BG}" stroke="{INK}" stroke-width="3.5"/>'
               f'<path d="M-8 -28L0 -36L8 -28V-21H-8Z" fill="{INK}"/></g>')
    out.append(f'<g class="gl-pin gl-end" transform="translate({COLLEGE[0] + 8} {COLLEGE[1] - 8})">'
               f'<path d="{pin}" fill="{INK}"/><circle cy="-31" r="6.5" fill="{BG}"/></g>')
    # ── the name, knocked out of the map
    out.append(f'<path class="gl-word" d="{word}" fill="{INK}" stroke="{BG}" stroke-width="16" '
               f'stroke-linejoin="round" paint-order="stroke"/>')
    # ── the card: the app's honest low-carbon option, as the deck shows it
    cx, cy, cw, ch = 806, 70, 318, 172
    lab, _ = text('LOW-CARBON OPTION', 'hank', 650, 11.5, cx + 22, cy + 32, track=.08)
    ttl, _ = text('Metro + feeder auto', 'hank', 600, 21, cx + 22, cy + 66)
    sub1, sw = text('One fare ', 'hank', 500, 14.5, cx + 22, cy + 92)
    sub2, _ = text('45  ·  34-41 min door to door', 'hank', 500, 14.5, cx + 22 + sw + 7.5, cy + 92)
    sv, svw = text('Save ', 'hank', 600, 13, cx + 50, cy + 136)
    chip2, c2w = text('40 vs your usual auto', 'hank', 600, 13, cx + 50 + svw + 7, cy + 136)
    out.append(f'<g class="gl-card"><g class="gl-card-in">'
               f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="20" fill="{CARD}" stroke="{APPG}" stroke-width="1.6"/>'
               f'<path d="{lab}" fill="{APPG}"/><path d="{ttl}" fill="#f6f6f6"/>'
               f'<path d="{sub1}" fill="#a6a6a6"/>{rupee(cx + 22 + sw, cy + 92, 10.6, "#a6a6a6")}<path d="{sub2}" fill="#a6a6a6"/>'
               f'<g class="gl-chip"><rect x="{cx + 22}" y="{cy + 114}" width="{28 + svw + 7 + c2w + 16:.0f}" height="32" rx="16" fill="{APPBG}"/>'
               f'<path d="M{cx + 36} {cy + 124}v12M{cx + 31} {cy + 131}l5 5 5-5" fill="none" stroke="{APPG}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<path d="{sv}" fill="{APPG}"/>{rupee(cx + 50 + svw, cy + 136, 9.6, APPG)}<path d="{chip2}" fill="{APPG}"/></g>'
               f'</g></g>')
    # ── what the trip saved, once the auto arrives
    co, cow = text('1.1 kg CO', 'hank', 600, 15, 0, 0)
    co2, _ = text('2', 'hank', 600, 10, 0, 0)
    less, lw = text(' less', 'hank', 600, 15, 0, 0)
    px, py = 846, 600
    pw = 40 + cow + 8 + lw + 18
    out.append(f'<g class="gl-co2" transform="translate({px} {py})"><g class="gl-co2-in">'
               f'<rect width="{pw:.0f}" height="38" rx="19" fill="#fff" stroke="#dfe3d9"/>'
               f'<path d="M17 25C15 17 19 11 29 10C30 20 25 25 17 25ZM17 25L24 17" fill="none" stroke="{ACC}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<g transform="translate(38 24)"><path d="{co}" fill="{INK}"/></g>'
               f'<g transform="translate({38 + cow + .5:.1f} 28)"><path d="{co2}" fill="{INK}"/></g>'
               f'<g transform="translate({38 + cow + 7:.1f} 24)"><path d="{less}" fill="{INK}"/></g>'
               f'</g></g>')
    out.append('</svg>')
    return ''.join(out)


if __name__ == '__main__':
    import json
    svg = build()
    # the SVG on its own: the project pages inline it as their cover (tools/build_work.py) ...
    dest = os.path.join(ROOT, 'img', 'thumbs', 'green-lane.svg')
    with open(dest, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print('wrote', os.path.relpath(dest, ROOT), len(svg), 'bytes')
    # ... and as a string in green-lane-art.js, which the home card builds itself from
    js = os.path.join(ROOT, 'green-lane-art.js')
    with open(js, encoding='utf-8') as f:
        src = f.read()
    src, n = re.subn(r'/\*SVG\*/.*?/\*SVG\*/', lambda m: '/*SVG*/' + json.dumps(svg) + '/*SVG*/', src, flags=re.S)
    assert n == 1, 'the /*SVG*/ ... /*SVG*/ marker is missing from green-lane-art.js'
    with open(js, 'w', encoding='utf-8', newline='\n') as f:
        f.write(src)
    print('wrote the SVG into', os.path.relpath(js, ROOT))
