"""The ULS research models and diagrams, drawn in code (they were slide crops in work/full/uls/).

  ecosystem    the five rings around the daily wage worker          SVG
  empathy      the empathy square: four parties, their concerns     HTML
  valueflow    the value flow of today's naka, with its breakdowns  SVG
  blueprint    the service blueprint, one job end to end            HTML
  trust        worker trust over a failure and its recovery         SVG

All in the ULS deck's own look: the #151515 ground, Satoshi, white and grey text, #1e1e1e cards
on #303030 hairlines and the deck's yellow #fcd824. The wording is the deck's, tidied (typos,
capitals), never new claims.

Each one is written between <!-- uls:NAME --> and <!-- /uls:NAME --> in tools/full/uls.html and
tools/trailers/uls.html, wherever those markers are.
Run:  py tools/uls_diagrams.py  then  py tools/build_work.py
"""
from pathlib import Path
from html import escape
import math

BG, CARD, LINE = '#151515', '#1e1e1e', '#303030'
FG, DIM, SOFT = '#ffffff', '#bdbdbd', '#8a8a8a'
Y, RED = '#fcd824', '#ff6b5b'
FONT = 'Satoshi,system-ui,sans-serif'


def mix(t):
    """the deck's yellow laid over the ground at strength t, as a solid colour"""
    a, b = (21, 21, 21), (252, 216, 36)
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def text(x, y, lines, size=14, weight=500, fill=FG, anchor='middle', lh=None):
    """lines: strings, or (string, colour) pairs; the block is centred on y"""
    lh = lh or size * 1.25
    y0 = y - (len(lines) - 1) * lh / 2
    out = []
    for i, ln in enumerate(lines):
        s, c = (ln, None) if isinstance(ln, str) else ln
        out.append('<tspan x="%g" y="%g"%s>%s</tspan>' % (x, y0 + i * lh, ' fill="%s"' % c if c else '', escape(s)))
    return ('<text text-anchor="%s" dominant-baseline="central" font-size="%g" font-weight="%d" fill="%s">%s</text>'
            % (anchor, size, weight, fill, ''.join(out)))


def svg_open(w, h, idp, title, desc):
    return ('<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-labelledby="%s-t %s-d" font-family="%s">'
            '<title id="%s-t">%s</title><desc id="%s-d">%s</desc>'
            % (w, h, w, h, idp, idp, FONT, idp, escape(title), idp, escape(desc)))


def arrows(idp, cols):
    o = ['<defs>']
    for k, c in cols.items():
        o.append('<marker id="%s-%s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                 'markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0.6 L9.6 5 L0 9.4z" fill="%s"/></marker>' % (idp, k, c))
    o.append('</defs>')
    return ''.join(o)


def path(pts, rad=10):
    """an orthogonal line with rounded corners"""
    d = 'M%g %g' % pts[0]
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        k = min(rad, (abs(x1 - x0) + abs(y1 - y0)) / 2, (abs(x2 - x1) + abs(y2 - y1)) / 2)
        sx = lambda a, b: (k if b > a else -k if b < a else 0)
        d += ' L%g %g Q%g %g %g %g' % (x1 - sx(x0, x1), y1 - sx(y0, y1), x1, y1, x1 + sx(x1, x2), y1 + sx(y1, y2))
    return d + ' L%g %g' % pts[-1]


# ── the ecosystem ───────────────────────────────────────────────────────────────────────────
# (ring, label lines, angle in degrees: taken from where the deck's model puts each label)
ECO = [
    (1, ['Family', 'members'], -134), (1, ['Naka', 'gatherings'], -48), (1, ['Contractors,', 'thekedars'], 2),
    (1, ['Fellow', 'workers'], 47), (1, ['Foremen,', 'supervisors'], 128), (1, ['Living', 'quarters'], 176),
    (2, ['Housing and', 'job access'], -135), (2, ['Transport', 'by bus or', 'share auto'], -24),
    (2, ['Recruiting', 'agencies'], 32), (2, ['Wages and', 'family support', 'back home'], 148),
    (3, ['NGO', 'support'], -112), (3, ["Employer's", 'business', 'decisions'], -66), (3, ['Capitalism,', 'wage', 'structures'], -8),
    (3, ['Government and', 'digital platforms'], 40), (3, ['Healthcare', 'systems'], 90), (3, ['Payment', 'systems'], 128),
    (3, ['Labour', 'markets,', 'hiring'], 178),
    (4, ['Migration', 'trends'], -134), (4, ['Economic', 'situation'], -52), (4, ['Contractor', 'regulations'], 6),
    (4, ['Government', 'policies'], 62), (4, ['Informal', 'economy'], 118), (4, ['Cultural', 'norms'], 178),
    (5, ['Urbanisation'], -136), (5, ['Infrastructure', 'growth'], -42), (5, ['Demand for', 'construction', 'labour'], 38),
    (5, ['Ageing and', 'physical decline'], 140),
]
RINGS = ['Microsystem', 'Mesosystem', 'Exosystem', 'Macrosystem', 'Chronosystem']
RAD = [66, 178, 274, 352, 428, 500]          # centre, then each ring's outer edge


def ecosystem():
    S, C = 1040, 520
    o = [svg_open(S, S, 'eco', 'Ecosystem model of the daily wage worker',
                  'Five rings around the daily wage worker. Microsystem: family, the naka, contractors, fellow workers, '
                  'foremen, living quarters. Mesosystem: housing and job access, transport, recruiting agencies, wages sent '
                  'home. Exosystem: NGO support, employers\' decisions, wage structures, government and digital platforms, '
                  'healthcare, payment systems, labour markets. Macrosystem: migration, the economy, contractor regulations, '
                  'government policies, the informal economy, cultural norms. Chronosystem: urbanisation, infrastructure '
                  'growth, demand for construction labour, ageing.')]
    for i in range(5, 0, -1):
        o.append('<circle cx="%d" cy="%d" r="%d" fill="%s" stroke="%s" stroke-width="2"/>' % (C, C, RAD[i], mix([0, .36, .26, .18, .115, .065][i]), BG))
    o.append('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (C, C, RAD[0], Y))
    o.append(text(C, C, ['Daily wage', 'worker'], 19, 700, BG))
    for ring, lines, ang in ECO:
        r = (RAD[ring - 1] + RAD[ring]) / 2 + (6 if ring == 1 else 0)
        a = math.radians(ang)
        o.append(text(C + r * math.cos(a), C + r * math.sin(a), lines, 17, 500, FG, lh=20))
    for i, name in enumerate(RINGS, 1):
        y = C - RAD[i] + 20
        w = len(name) * 8.6 + 30
        o.append('<rect x="%g" y="%g" width="%g" height="30" rx="15" fill="%s"/>' % (C - w / 2, y - 15, w, BG))
        o.append(text(C, y, [name], 15, 500, Y))
    o.append('</svg>')
    return ''.join(o)


# ── the empathy square ──────────────────────────────────────────────────────────────────────
EMP = [
    ('top', 'Service user', 'Contractor', 'Hires and pays for labour',
     ['Labour reliability', 'Skill mismatch', 'Workers who never show up'],
     ['Time pressure', 'Thin margins', 'Low trust'],
     ['Finish projects on time', 'A predictable labour supply']),
    ('left', 'Human touchpoint', 'Foremen and middlemen', 'Mediate between both sides',
     ['Losing control and power', 'Being cut out'],
     ['Little use of digital tools', 'Resistance to transparency'],
     ['Coordinate efficiently', 'Keep their earnings', 'Legitimacy']),
    ('right', 'Environment, society, governance', 'NGOs, municipalities, policy', 'Regulate the naka',
     ['Scheme adoption', 'Accurate data', 'Last-mile delivery'],
     ['Bureaucracy', 'The digital divide', 'Hard to verify workers'],
     ['Deliver welfare', 'Formalise labour', 'Plan the city']),
    ('bot', 'Service provider', 'Daily wage worker', 'Provides the labour',
     ['Certain daily income', 'Exploitation', 'Safety'],
     ['No smartphone', 'Low literacy', 'Time is money'],
     ['Get work', 'Earn fairly', 'Build something stable']),
]


def empathy():
    o = ['<div class="u-emp">']
    for pos, role, name, rel, con, cst, intent in EMP:
        o.append('<article class="u-emp-c u-emp-%s"><p class="u-emp-role">%s</p><p class="u-emp-name">%s</p>'
                 '<p class="u-emp-rel">%s</p><dl>' % (pos, escape(role), escape(name), escape(rel)))
        for h, items in (('Concerns', con), ('Constraints', cst), ('Intent', intent)):
            o.append('<div><dt>%s</dt><dd><ul>%s</ul></dd></div>' % (h, ''.join('<li>%s</li>' % escape(x) for x in items)))
        o.append('</dl></article>')
        if pos == 'left':
            o.append('<div class="u-emp-mid" aria-hidden="true"><svg viewBox="0 0 200 200">'
                     + arrows('emp', {'a': SOFT})
                     + ''.join('<path d="M%d %d L%d %d" stroke="%s" stroke-width="1.5" marker-end="url(#emp-a)"/>' % (*p, SOFT)
                               for p in ((100, 38, 100, 4), (100, 162, 100, 196), (38, 100, 4, 100), (162, 100, 196, 100)))
                     + '<circle cx="100" cy="100" r="58" fill="%s"/>' % Y
                     + '<text text-anchor="middle" font-family="%s" font-size="17" font-weight="700" fill="%s">'
                       '<tspan x="100" y="96">Empathy</tspan><tspan x="100" y="117">square</tspan></text>' % (FONT, BG)
                     + '</svg></div>')
    o.append('</div>')
    return ''.join(o)


# ── the value flow ──────────────────────────────────────────────────────────────────────────
VF = {'t': Y, 'i': Y, 'a': SOFT}


def valueflow():
    W, H = 1200, 1090
    o = [svg_open(W, H, 'vf', 'Value flow of the naka today',
                  'Workers supply labour to the naka, and contractors draw a pool of workers from it. Wages are mostly cash '
                  'with no agreement; middlemen take commission; government schemes and digital platforms barely reach the '
                  'naka. Red notes mark where each exchange breaks down.'),
         arrows('vf', {'t': Y, 'i': Y, 'a': SOFT})]

    def region(x, y, w, h, label):
        o.append('<rect x="%g" y="%g" width="%g" height="%g" rx="28" fill="%s" stroke="%s" stroke-width="1.4" stroke-dasharray="8 6"/>'
                 % (x, y, w, h, mix(.04), mix(.55)))
        o.append(text(x + 22, y + 24, [label], 15, 500, Y, 'start'))

    def node(x, y, w, h, title, sub=None, kind='y'):
        if kind == 'y':
            o.append('<rect x="%g" y="%g" width="%g" height="%g" rx="12" fill="%s"/>' % (x, y, w, h, Y))
            tc, sc = BG, '#3d3606'
        elif kind == 'dash':
            o.append('<rect x="%g" y="%g" width="%g" height="%g" rx="12" fill="%s" stroke="%s" stroke-width="1.6" stroke-dasharray="7 5"/>' % (x, y, w, h, BG, Y))
            tc, sc = FG, DIM
        else:
            o.append('<rect x="%g" y="%g" width="%g" height="%g" rx="12" fill="%s" stroke="%s" stroke-width="1.2"/>' % (x, y, w, h, CARD, mix(.5) if kind == 'c' else LINE))
            tc, sc = FG, DIM
        if sub:
            o.append(text(x + w / 2, y + 34, [title], 19, 700, tc))
            o.append(text(x + w / 2, y + 34 + 18 + len(sub) * 10.5, sub, 15, 500, sc, lh=21))
        else:
            o.append(text(x + w / 2, y + h / 2, [title], 18, 700, tc))

    def line(pts, k):
        dash = {'t': '', 'i': ' stroke-dasharray="7 5"', 'a': ' stroke-dasharray="3 4"'}[k]
        sw = {'t': 2.2, 'i': 1.7, 'a': 1.5}[k]
        o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%g"%s marker-end="url(#vf-%s)"/>' % (path(pts), VF[k], sw, dash, k))

    LAB = []
    def label(x, y, lines, anchor='middle', bg=True):
        LAB.append((x, y, lines, anchor, bg))

    # places
    region(40, 40, 400, 210, 'Welfare ecosystem')
    node(90, 84, 300, 128, 'Government schemes', ['e-Shram, NGOs'])
    node(880, 104, 280, 84, 'Digital platforms', kind='dash')
    region(24, 366, 444, 300, 'Naka affiliation network')
    node(48, 500, 118, 56, 'Family', kind='g')
    node(196, 414, 248, 230, 'Naka-based workers', ['Labour', 'Waiting hours', 'Skill', 'Daily travel'])
    node(600, 480, 176, 72, 'Naka system')
    node(900, 440, 260, 182, 'Contractor')
    node(36, 880, 180, 60, 'Municipalities', kind='g')
    node(520, 896, 290, 66, 'Middlemen, coordinators', kind='c')
    node(560, 1012, 210, 54, 'Private companies', kind='g')

    # family belongs to the network
    o.append('<path d="M166 528H196" stroke="%s" stroke-width="1.4"/>' % mix(.55))
    # welfare ⇄ workers
    line([(110, 366), (110, 252)], 'i')
    label(104, 309, ['Help with', 'registration,', 'awareness'])
    line([(240, 212), (240, 412)], 'i')
    label(240, 300, ['Schemes, insurance,', 'identity checks', ('Hard to understand', RED), ('Low awareness', RED), ('No link to hiring', RED)])
    line([(370, 414), (370, 214)], 'i')
    label(372, 330, ['Registration and', 'benefits (rare)'])
    # welfare → digital platforms
    line([(390, 146), (878, 146)], 'i')
    label(634, 146, ['Little-used job apps, digital payments', ('Low digital literacy', RED)])
    # workers ⇄ naka system ⇄ contractor
    line([(444, 500), (598, 500)], 't')
    label(521, 482, ['Labour supply'], bg=False)
    line([(600, 534), (446, 534)], 't')
    label(528, 572, ['Competition,', 'long waits', ('No guarantee of work', RED)])
    line([(776, 500), (898, 500)], 't')
    label(837, 482, ['Pool of workers'], bg=False)
    line([(900, 534), (778, 534)], 't')
    label(839, 556, ['Demand for', 'labour'], bg=False)
    # digital platforms ⇄ contractor
    line([(980, 188), (980, 438)], 't')
    line([(1030, 438), (1030, 190)], 't')
    label(1046, 312, ['Digital payments', ('Contractors avoid', RED), ('the formal system', RED)], 'start', bg=False)
    # workers ⇄ contractor, round the bottom
    line([(410, 644), (410, 690), (960, 690), (960, 624)], 't')
    label(770, 640, ['Pool of workers', ('No filtering or skill matching', RED), ('No reliable workforce', RED),
                     ("Workers don't show up", RED), ('No records kept', RED)], bg=False)
    line([(1120, 622), (1120, 730), (360, 730), (360, 646)], 't')
    label(686, 790, ['Wages (mostly cash), work, repeat hiring', ('No formal agreement', RED), ('Wage cuts', RED),
                     ('Picked by bias', RED)], bg=False)
    # workers ⇄ middlemen
    line([(300, 644), (300, 916), (518, 916)], 'i')
    line([(520, 946), (262, 946), (262, 646)], 'i')
    label(392, 1000, ['Informal matching, work access', ('Exploitation, commission,', RED), ('no transparency', RED)], bg=False)
    # contractor ⇄ middlemen
    line([(1150, 622), (1150, 912), (812, 912)], 't')
    label(980, 862, ['Recommendation, control,', 'hiring demand', ('Dependency', RED)], bg=False)
    line([(810, 948), (1182, 948), (1182, 560), (1162, 560)], 't')
    label(990, 968, ['Worker aggregation'], bg=False)
    # municipalities ⇄ the network; private companies → middlemen
    line([(96, 878), (96, 668)], 'a')
    label(96, 740, ['Work, space', 'for the naka'])
    line([(170, 668), (170, 878)], 'a')
    label(170, 812, ['City', 'development'])
    line([(665, 1010), (665, 964)], 'a')

    for x, y, lines, anchor, bg in LAB:
        if bg:
            w = max(len(s if isinstance(s, str) else s[0]) for s in lines) * 7.3 + 16
            h = len(lines) * 18 + 10
            bx = x - w / 2 if anchor == 'middle' else x - 6
            o.append('<rect x="%g" y="%g" width="%g" height="%g" rx="6" fill="%s"/>' % (bx, y - h / 2, w, h, BG))
        o.append(text(x, y, lines, 14, 500, DIM, anchor, lh=18))
    o.append('</svg>')
    return ''.join(o)


# ── the service blueprint ───────────────────────────────────────────────────────────────────
BP_STAGES = [('Pre-job', 1), ('Pre-arrival and naka check-in', 2), ('Working the site and payment', 4), ('Project end', 1)]
BP_ROWS = [
    ('Time', 'time', [
        '1-3 days before the job starts', '1-2 hours', '30-45 mins', '2-5 mins', '5-6 days',
        '30 days, one payment cycle; projects run longer', '1-2 days to confirm all wages', '5-10 mins']),
    ('Physical evidence', 'ev', [
        "Phone call or app confirmation of the worker's availability and details",
        'Group or solo transport (home to naka) and ULS transport (naka to site)',
        'Check-in form, QR card, skill badge, job board, wage benchmark poster',
        'Insurance details, report tabs, attendance (GPS logs) and skill tags, visible to all three roles',
        'Buddy evaluation, coordinator agreement, skill tags on the profile',
        'Site, tools, tasks and instructions',
        'Payment receipts, wage log, a printable work record',
        'Project-close record, QR-linked history, opportunity board, notice of the next phase']),
    ('Touchpoints', 'tp', [
        'Mobile app, paper form', 'ULS transport truck, if chosen', 'Mobile app, QR scanner, coordinator',
        'Mobile app, coordinator', 'Site, buddy', 'Site, coordinator, phone (mobile app)',
        'Payment platforms (UPI, bank transfer), coordinator, or the contractor in cash', 'Mobile app, coordinator']),
    ('Worker actions', 'wk', [
        'Discovers the app and signs up. Picks a job and accepts it. Knows the site, rate, time and wage for tomorrow.',
        'Arrives at the naka knowing the work. Boards group transport. No upfront cost, no uncertainty.',
        'Checks in at the site with phone or QR card, is briefed by the coordinator and starts work.',
        'Attendance is logged automatically. Knows their insurance status. Reports issues through the coordinator.',
        'Works with a buddy to finish verification. The buddy confirms their skill level with the coordinator.',
        "Works the site under the coordinator's instructions.",
        'Gets paid, with an SMS confirming the amount. Holds a first personal record of work and pay. Can dispute it with proof.',
        'Receives the project-close record. Sees the contractor rating, upcoming phases and new work. History carries forward.']),
    ('Line of interaction', None, None),
    ('Coordinator frontstage', 'co', [
        'Sees the workforce on the job, manages it and adds workers if needed.',
        'Greets workers at the naka, checks ULS ID cards, supervises transport to the site.',
        'Explains the job, completes e-Shram registration, handles issues, issues QR cards to first-timers.',
        'Resolves issues and manages attendance. Service recovery: brings in new workers if short-handed.',
        'Acknowledges skills and raises wages to match.',
        'Delegates tasks to workers and manages the site.',
        'Closes the monthly quota and pays workers, keeping their commission.',
        'Completes the work with the contractor, confirms the next job and starts again.']),
    ('Line of visibility', None, None),
    ('Contractor backstage', 'ct', [
        'Adds the job: tells the coordinator the work, workers needed, budget and technical details.',
        '',
        'Sees all the data on the dashboard.',
        'Tracks progress, attendance and site issues.',
        'Approves wage increases.',
        'Tracks the site, keeps the coordinator updated and sends new instructions when needed.',
        'Sends the monthly wages to the coordinator.',
        'Plans the next job and asks the coordinator to gather a new workforce.']),
    ('Line of internal operations', None, None),
    ('Support systems', 'sy', [
        'Coordinator app (pool management) holds job details and requirements.',
        'Stores and verifies ULS IDs automatically.',
        'Updates the contractor dashboard and keeps it current.',
        'Logs attendance; shows alerts, issues and delays.',
        'Logs the new wage; shows skill, market rate and the wage increase menu.',
        'Tracks material, funds and manpower; alerts when something is missing.',
        'Shows the contractor payments due and done.',
        "Logs the worker's history; lets the contractor add the next job."]),
]


def blueprint():
    o = ['<div class="u-bp" role="table" aria-label="Service blueprint: one job, from pre-job to project end">']
    o.append('<p class="u-bp-h" role="rowheader" style="grid-row:1">Stage</p>')
    col = 2
    for name, span in BP_STAGES:
        o.append('<p class="u-bp-stage" style="grid-row:1;grid-column:%d / span %d">%s</p>' % (col, span, escape(name)))
        col += span
    for c in range(8):
        o.append('<i class="u-bp-v" aria-hidden="true" style="grid-column:%d;grid-row:4 / 12"></i>' % (c + 2))
    for r, (name, cls, cells) in enumerate(BP_ROWS, 2):
        if cls is None:
            o.append('<p class="u-bp-line" style="grid-row:%d">%s</p>' % (r, escape(name)))
            continue
        o.append('<p class="u-bp-h" role="rowheader" style="grid-row:%d">%s</p>' % (r, escape(name)))
        for c, t in enumerate(cells):
            if t:
                arr = ' u-bp-arr' if cls == 'wk' and c < 7 else ''
                o.append('<p class="u-bp-c u-bp-%s%s" role="cell" style="grid-row:%d;grid-column:%d">%s</p>' % (cls, arr, r, c + 2, escape(t)))
    o.append('</div>')
    return ''.join(o)


# ── trust over a failure ────────────────────────────────────────────────────────────────────
def trust():
    W, H = 1200, 500
    curve = 'M150 214 L500 215 C560 216 600 348 653 352 C702 356 722 300 766 214 C820 112 880 80 962 78 C1040 76 1090 96 1160 110'
    o = [svg_open(W, H, 'tc', 'Worker trust over time, through a failure and its recovery',
                  'Trust holds steady at the expected level, drops sharply when the service breaks, for example a wage cut '
                  'after the agreement or attendance not marked, then rises once ULS steps in and settles above where it '
                  'started.'),
         '<defs><clipPath id="tc-up"><rect x="0" y="0" width="%d" height="214"/></clipPath></defs>' % W]
    # axes
    o.append('<path d="M120 40V400H1170" fill="none" stroke="%s" stroke-width="1.5"/>' % LINE)
    o.append('<path d="M120 34l-5 9h10zM1176 400l-9 -5v10z" fill="%s"/>' % LINE)
    for y, lab, c in ((80, 'High', DIM), (214, 'Borderline', DIM), (352, 'Low', RED)):
        o.append(text(106, y, [lab], 14, 500, c, 'end'))
    o.append('<text transform="translate(16 220) rotate(-90)" text-anchor="middle" dominant-baseline="central" font-size="13" font-weight="500" fill="%s">Worker trust</text>' % SOFT)
    # the expected level
    o.append('<path d="M150 214H1160" stroke="%s" stroke-width="1.4" stroke-dasharray="6 6"/>' % SOFT)
    o.append(text(160, 196, ['Expected daily work experience'], 13, 500, SOFT, 'start'))
    o.append(text(1160, 232, ['Baseline trust'], 13, 500, SOFT, 'end'))
    # above the line after ULS steps in: TRACE at work
    o.append('<path d="%s L1160 214 L150 214Z" fill="%s" clip-path="url(#tc-up)"/>' % (curve, mix(.16)))
    o.append(text(1010, 160, ['TRACE applied'], 15, 700, Y))
    o.append('<path d="%s" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % (curve, Y))
    # the moments
    o.append('<circle cx="653" cy="352" r="9" fill="%s" stroke="%s" stroke-width="3"/>' % (RED, BG))
    o.append(text(562, 280, ['Breakdown detected'], 15, 700, RED, 'end'))
    o.append(text(562, 312, ['e.g. a wage cut after the agreement,', 'attendance not marked'], 13, 500, DIM, 'end', lh=17))
    o.append(text(796, 300, ['ULS steps in'], 15, 700, Y, 'start'))
    o.append(text(962, 42, ['Higher trust in ULS than before the failure'], 15, 700, FG))
    for x, lab, c in ((480, 'Service breaks down', DIM), (653, 'Worker feels it', RED), (900, 'Resolved', DIM), (1160, 'Long-term trust', DIM)):
        o.append(text(x, 428, [lab], 14, 500, c, 'end' if x == 1160 else 'middle'))
    o.append(text(645, 476, ['Time'], 13, 500, SOFT))
    o.append('</svg>')
    return ''.join(o)


PARTS = {'ecosystem': ecosystem, 'empathy': empathy, 'valueflow': valueflow, 'blueprint': blueprint, 'trust': trust}

if __name__ == '__main__':
    root = Path(__file__).parent
    done = {k: f() for k, f in PARTS.items()}
    for f in (root / 'full' / 'uls.html', root / 'trailers' / 'uls.html'):
        s = f.read_text(encoding='utf-8')
        for k, v in done.items():
            a, b = '<!-- uls:%s -->' % k, '<!-- /uls:%s -->' % k
            while a in s:
                i = s.index(a) + len(a)
                j = s.index(b, i)
                s = s[:i] + v + s[j:]
                break
        f.write_text(s, encoding='utf-8')
        print(f.name, f.parent.name, [k for k in done if '<!-- uls:%s -->' % k in s])
