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

# the auto-rickshaw, drawn for the deck in its flat vehicle style (the same drawing replaced every
# veh/auto in Figma ISZtMfEXM7od7IXiOC3U4b on 2026-12-05): 56 x 42, facing right, wheels on y 40
AUTO_DECK = (
    '<ellipse cx="29" cy="40.3" rx="24" ry="1.3" fill="#0B1A12" fill-opacity=".14"/>'
    '<path d="M10 8.8H21.5V33.4H9.6C7.6 33.4 6.4 32.2 6.1 30C5.5 25.4 5.6 19 6.6 14.6C7.2 11.6 8.2 9.6 10 8.8Z" fill="#1E7A3C"/>'
    '<path d="M10 8.8H21.5V24H5.75C5.8 20.4 6.1 17.2 6.6 14.6C7.2 11.6 8.2 9.6 10 8.8Z" fill="#B9412C"/>'
    '<path d="M10 8.8H12.4C10.6 11 9.6 14.6 9.3 18.4C9.1 20.4 9.1 22.2 9.2 24H5.75C5.8 20.4 6.1 17.2 6.6 14.6C7.2 11.6 8.2 9.6 10 8.8Z" fill="#962F20"/>'
    '<path d="M5.75 24H21.5V25.5H5.8Z" fill="#F2C230"/>'
    '<path d="M7.6 28.2H11.8M7.8 29.8H11.8" stroke="#F2C230" stroke-width=".7" stroke-linecap="round"/>'
    '<path d="M19.6 8.8H44.4L47.9 22.8C48.2 24 47.6 24.8 46.4 24.8H41.4V33.4H19.6Z" fill="#F2C230"/>'
    '<path d="M22.4 14C22.4 12 23.6 10.6 25.6 10.6H35.4C37.4 10.6 38.8 12 38.8 14V31.2H22.4Z" fill="#FBF4DC"/>'
    '<path d="M22.4 14C22.4 12 23.6 10.6 25.6 10.6H35.4C37.4 10.6 38.8 12 38.8 14V31.2H22.4Z" stroke="#DDA516" stroke-width=".6"/>'
    '<path d="M23.2 16.4C23.2 15.5 23.8 15 24.6 15H25.6C26.5 15 27 15.6 26.9 16.5L26.4 25H23.2Z" fill="#B9412C"/>'
    '<rect x="23" y="24.4" width="10.6" height="2.4" rx="1" fill="#C9503A"/>'
    '<path d="M23 26.8H34V31.2H23Z" fill="#F2C230"/>'
    '<path d="M33.4 10.6V31.2" stroke="#17592C" stroke-width=".8"/>'
    '<path d="M41 18.2L37.4 15.2" stroke="#1A1D1B" stroke-width=".9" stroke-linecap="round"/>'
    '<ellipse cx="37" cy="14.9" rx="1.2" ry=".65" transform="rotate(40 37 14.9)" fill="#1A1D1B"/>'
    '<path d="M42.3 10.4H43.8L46.4 20.6H42.3Z" fill="#BFE3EE"/>'
    '<path d="M41.4 24.6H47.2C48.7 24.6 49.6 25.7 49.6 27.2V29.4C49.6 30.4 48.8 31.2 47.8 31.2H41.4Z" fill="#1E7A3C"/>'
    '<rect x="48.3" y="25.5" width="2.2" height="2.6" rx=".8" fill="#FFE39A"/>'
    '<path d="M9.4 8.8L12.6 4.3C13 3.8 13.6 3.5 14.2 3.5H39.6C42.6 3.5 44.9 5.4 45.5 8.2L45.6 8.8Z" fill="#1E7A3C"/>'
    '<path d="M9.4 8.8L12.6 4.3C13 3.8 13.6 3.5 14.2 3.5H15.8L12.8 8.8Z" fill="#17592C"/>'
    '<rect x="8.2" y="8" width="38" height="1.3" rx=".65" fill="#17592C"/>'
    '<rect x="20" y="31.8" width="22" height="1.8" rx=".9" fill="#1A1D1B"/>'
    '<path d="M9.3 34.6A6.2 6.2 0 0 1 21.7 34.6" stroke="#17592C" stroke-width="1.5"/>'
    '<path d="M40.4 33.4C40.8 29.8 43.2 27.6 46.4 27.6C49.6 27.6 52 29.8 52.4 33.2H50.4C50 31 48.4 29.6 46.4 29.6C44.4 29.6 42.8 31.2 42.5 33.4Z" fill="#1E7A3C"/>'
    '<path d="M46.1 35.4L45 28.6" stroke="#1A1D1B" stroke-width=".9" stroke-linecap="round"/>'
    '<circle cx="15.5" cy="35.2" r="4.7" fill="#1A1D1B"/>'
    '<circle cx="15.5" cy="35.2" r="2.4" fill="#F2C230"/>'
    '<circle cx="15.5" cy="35.2" r=".9" fill="#B9412C"/>'
    '<circle cx="46.4" cy="35.6" r="4.3" fill="#1A1D1B"/>'
    '<circle cx="46.4" cy="35.6" r="2.2" fill="#F2C230"/>'
    '<circle cx="46.4" cy="35.6" r=".8" fill="#B9412C"/>'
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
    # ── the feeder auto, waiting at station B: the deck's auto-rickshaw (AUTO_DECK above), at 1.7x,
    #    in a group with fill none, so its outline-only paths stay open as they are in the deck,
    #    centred on the lane with its wheels on the road at y 11
    out.append(f'<g class="gl-auto" transform="translate({B[0] + 54} {B[1] - 10})"><g class="gl-auto-in">'
               f'<g transform="translate(0 11) scale(1.7) translate(-29 -40)" fill="none">{AUTO_DECK}</g>'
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
