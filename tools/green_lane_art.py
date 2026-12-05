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

# the deck's auto-rickshaw (Figma ISZtMfEXM7od7IXiOC3U4b, node 788:283), paths as exported
AUTO_DECK = (
    '<path d="M27.29 8.885H36.176C36.429 8.885 36.671 8.985 36.849 9.164C37.028 9.342 37.128 9.584 37.128 9.837V23.482C37.128 23.735 37.028 23.977 36.849 24.155C36.671 24.334 36.429 24.434 36.176 24.434H27.29Z" fill="#1E7A3C"/>'
    '<path d="M13.963 18.088H27.925V24.435H13.963Z" fill="#1E7A3C"/>'
    '<path d="M3.491 16.501C3.808 13.962 5.395 11.423 7.933 9.519L9.52 8.885H14.28V24.434H3.173C2.221 22.213 2.221 19.039 3.491 16.501Z" fill="#1E7A3C"/>'
    '<path d="M9.837 9.838H13.328V15.867H5.077C5.712 13.329 7.299 11.107 9.837 9.838Z" fill="#EAF6FA" stroke="#F2C230" stroke-width=".7616" stroke-linejoin="round"/>'
    '<path d="M8.885 7.935C9.52 4.761 12.376 2.857 17.136 2.857H35.541C36.493 2.857 37.128 3.492 37.128 4.444V8.252H8.885Z" fill="#1A1D1B"/>'
    '<rect x="8.568" y="8.092" width="28.56" height=".952" rx=".317" fill="#F2C230"/>'
    '<path d="M3.491 16.818H14.28V18.246H3.491ZM27.29 16.818H37.128V18.246H27.29ZM13.963 18.088H27.925V18.881H13.963Z" fill="#F2C230"/>'
    '<rect x="13.645" y="8.568" width=".825" height="9.837" rx=".381" fill="#1A1D1B"/>'
    '<rect x="26.973" y="8.568" width=".825" height="9.837" rx=".381" fill="#1A1D1B"/>'
    '<rect x="22.848" y="11.424" width="2.221" height="6.029" rx=".793" fill="#7A4524"/>'
    '<rect x="17.771" y="16.184" width="9.202" height="1.587" rx=".635" fill="#8C5530"/>'
    '<path d="M14.28 13.962L16.819 12.852" stroke="#1A1D1B" stroke-width=".5712" stroke-linecap="round"/>'
    '<circle cx="3.967" cy="19.991" r=".793" fill="#FFE39A"/>'
    '<rect x="32.368" y="19.674" width="3.491" height="1.587" rx=".317" fill="#F7E7A8"/>'
    '<path d="M4.125 24.434C4.125 22.213 5.712 20.943 7.775 20.943S11.424 22.213 11.424 24.434ZM27.925 24.434C27.925 22.213 29.512 20.943 31.575 20.943S35.224 22.213 35.224 24.434Z" fill="#1A1D1B"/>'
    '<circle cx="7.775" cy="24.752" r="2.697" fill="#1A1D1B"/><circle cx="7.775" cy="24.753" r="1.111" fill="#B9C2BC"/>'
    '<circle cx="31.575" cy="24.752" r="2.697" fill="#1A1D1B"/><circle cx="31.575" cy="24.753" r="1.111" fill="#B9C2BC"/>'
)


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
    # ── the feeder auto, waiting at station B: the deck's own auto-rickshaw (Figma 788:283,
    #    "veh/auto", 38 x 28.5), drawn in its colours. It faces left in the deck, so it is
    #    mirrored here to face the way it drives; scaled 2.5x, wheels on the road at y 11.
    out.append(f'<g class="gl-auto" transform="translate({B[0] + 54} {B[1] - 10})"><g class="gl-auto-in">'
               f'<g transform="translate(0 11) scale(-2.5 2.5) translate(-19.8 -27.45)">{AUTO_DECK}</g>'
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
