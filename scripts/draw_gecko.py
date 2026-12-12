"""Draw dated-gecko.svg from the owner's public GitHub contribution calendar.

The calendar is read from the same HTML fragment GitHub renders on the profile
page, so every cell uses GitHub's own date and activity level (0-4).
"""
import os
import sys
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = os.environ.get('GITHUB_REPOSITORY_OWNER', 'daivikmank-bit')
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else 'dated-gecko.svg')

# Layout
CELL, GAP = 13, 3
STEP = CELL + GAP
X0, Y0 = 70, 168
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        f = dict(attrs)
        if tag == 'td' and 'data-date' in f and 'data-level' in f:
            self.days[date.fromisoformat(f['data-date'])] = int(f['data-level'])


def fetch():
    req = Request(f'https://github.com/users/{OWNER}/contributions',
                  headers={'User-Agent': 'GitHub-Profile-Calendar'})
    cal = Calendar()
    with urlopen(req, timeout=30) as r:
        cal.feed(r.read().decode())
    days = cal.days
    if not 365 <= len(days) <= 372 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError(f'Incomplete contribution calendar ({len(days)} days)')
    return days


def leg(x, y, side, rear, phase, dur):
    if rear:
        bone = 'M0 0 L-1 13 L-11 19'
        wrist, toes = (-11, 19), [(-18, 16.5), (-19.5, 21), (-17, 25), (-12.5, 26.5), (-7.5, 25)]
    else:
        bone = 'M0 0 L5 12 L12 17'
        wrist, toes = (12, 17), [(18.5, 14), (20, 18.5), (17.5, 22.5), (13, 24), (8.5, 22)]
    toe_path = ''.join(f'M{wrist[0]} {wrist[1]}L{tx} {ty}' for tx, ty in toes)
    pads = ''.join(f'<ellipse cx="{tx}" cy="{ty}" rx="1.6" ry="1.3"/>' for tx, ty in toes)
    return f'''<g transform="translate({x} {y}) scale(1 {side})"><g>
  <animateTransform attributeName="transform" type="rotate" values="-26;24;-26" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" dur="{dur}s" begin="{phase}s" repeatCount="indefinite"/>
  <path d="{toe_path}" stroke="#163a1b" stroke-width="2.6" stroke-linecap="round" fill="none"/>
  <path d="{toe_path}" stroke="#6fbf45" stroke-width="1.3" stroke-linecap="round" fill="none"/>
  <g fill="#9ee06a" stroke="#163a1b" stroke-width=".6">{pads}</g>
  <path d="{bone}" stroke="#1d4d22" stroke-width="6.4" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <path d="{bone}" stroke="#5fb73c" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
</g></g>'''


def gecko(route, dur_path=36, gait=.9):
    half = gait / 2
    tail = {
        'L': 'M-20 -7.5C-36 -8 -48 -9 -62 -10C-74 -11 -86 -15 -98 -12C-86 -12 -74 -6 -62 -4C-48 -1 -36 5 -20 7.5Z',
        'R': 'M-20 -7.5C-36 -5 -48 1 -62 4C-74 6 -86 12 -98 12C-86 15 -74 11 -62 10C-48 9 -36 8 -20 7.5Z',
    }
    spots = [(21, -2.5, 1), (18, 2, .8), (14, -4.5, 1.1), (11, 1, .9), (9, 5, .7), (7, -2, 1.2),
             (3, 3.5, .9), (1, -5.5, .8), (-2, 0, 1.1), (-5, -3.5, .9), (-7, 5, .8), (-10, 1.5, 1),
             (-13, -4, .8), (-16, 3, .9), (-19, -1, .8), (-24, 1.5, .7), (-30, -1, .7), (-36, .8, .6)]
    spot_svg = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r*1.5}" ry="{r}"/>' for x, y, r in spots)
    legs = (leg(19, -7, -1, False, 0, gait) + leg(19, 7, 1, False, -half, gait)
            + leg(-17, -8, -1, True, -half, gait) + leg(-17, 8, 1, True, 0, gait))
    body = ('M31 -5.5C27 -6 23 -9 17 -9.5C8 -10.5 -2 -11.5 -10 -10.5C-17 -9.5 -20 -9 -24 -7.5'
            'L-24 7.5C-20 9 -17 9.5 -10 10.5C-2 11.5 8 10.5 17 9.5C23 9 27 6 31 5.5Z')
    body_edge = ('M31 -5.5C27 -6 23 -9 17 -9.5C8 -10.5 -2 -11.5 -10 -10.5C-17 -9.5 -20 -9 -24 -7.5'
                 'M-24 7.5C-20 9 -17 9.5 -10 10.5C-2 11.5 8 10.5 17 9.5C23 9 27 6 31 5.5')
    head_edge = 'M27 -5.5C30 -8.5 34 -10 39 -9.5C45 -9 51 -5 54 -2C55 -1 55 1 54 2C51 5 45 9 39 9.5C34 10 30 8.5 27 5.5'
    head = 'M27 -5.5C30 -8.5 34 -10 39 -9.5C45 -9 51 -5 54 -2C55 -1 55 1 54 2C51 5 45 9 39 9.5C34 10 30 8.5 27 5.5Z'
    sway = f'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" dur="{gait}s" repeatCount="indefinite"'
    return f'''<g class="crawler" filter="url(#shade)">
<animateMotion dur="{dur_path}s" repeatCount="indefinite" rotate="auto" path="{route}"/>
<g transform="scale(.48)">
 <path d="{tail['L']}" fill="url(#skin)" stroke="#1d4d22" stroke-width=".9">
  <animate attributeName="d" values="{tail['L']};{tail['R']};{tail['L']}" {sway}/>
 </path>
 <g><animateTransform attributeName="transform" type="rotate" values="-5;5;-5" {sway}/>
  {legs}
  <path d="{body}" fill="url(#skin)"/>
  <path d="{body_edge}" fill="none" stroke="#1d4d22" stroke-width=".9"/>
  <path d="{body}" fill="url(#scales)"/>
  <path d="M28 0C14 0 0 0 -22 0" stroke="#c8f58e" stroke-width="3" stroke-linecap="round" opacity=".35" fill="none"/>
  <g fill="#e0512f" opacity=".85">{spot_svg}</g>
  <g><animateTransform attributeName="transform" type="rotate" values="4;-4;4" {sway}/>
   <path d="{head}" fill="url(#skin)"/>
   <path d="{head_edge}" fill="none" stroke="#1d4d22" stroke-width=".9"/>
   <path d="{head}" fill="url(#scales)"/>
   <path d="M52 -1.2C48 -2.5 44 -4 37 -4.5M52 1.2C48 2.5 44 4 37 4.5" stroke="#e0512f" stroke-width="1.3" stroke-linecap="round" fill="none"/>
   <path d="M29 -2.5C32 -1 35 -1.5 38 -1M29 2.5C32 1 35 1.5 38 1" stroke="#e0512f" stroke-width="1.3" stroke-linecap="round" fill="none" opacity=".8"/>
   <circle cx="52.3" cy="-1.8" r=".7" fill="#163a1b"/><circle cx="52.3" cy="1.8" r=".7" fill="#163a1b"/>
   <g stroke="#163a1b" stroke-width=".8">
    <circle cx="40" cy="-7.6" r="2.9" fill="url(#eye)"/><circle cx="40" cy="7.6" r="2.9" fill="url(#eye)"/>
   </g>
   <circle cx="40.3" cy="-7.8" r="1.4" fill="#0b0f0c"/><circle cx="40.3" cy="7.8" r="1.4" fill="#0b0f0c"/>
   <circle cx="41" cy="-8.5" r=".55" fill="#fff"/><circle cx="41" cy="7.1" r=".55" fill="#fff"/>
  </g>
 </g>
</g>
</g>'''


def draw(days):
    start = min(days) - timedelta(days=(min(days).weekday() + 1) % 7)  # Sunday
    columns = (max(days) - start).days // 7 + 1
    svg_w = 960
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{svg_w}" height="262" viewBox="0 50 {svg_w} 262">
<title>Daivik Mankame · Gecko on the contribution calendar</title>
<style>
text {{font-family:-apple-system,"Segoe UI",Arial,sans-serif;fill:#f0f6fc}}
.label {{font:15px monospace;letter-spacing:1px;fill:#9198a1}}
.axis {{font-size:11px;fill:#9198a1}}
.l0{{fill:#151b23}}.l1{{fill:#033a16}}.l2{{fill:#196c2e}}.l3{{fill:#2ea043}}.l4{{fill:#56d364}}
rect.day{{stroke:#ffffff0d;stroke-width:1}}
@media(prefers-color-scheme:light){{
 text{{fill:#1f2328}}.label,.axis{{fill:#59636e}}
 .l0{{fill:#eff2f5}}.l1{{fill:#aceebb}}.l2{{fill:#4ac26b}}.l3{{fill:#2da44e}}.l4{{fill:#116329}}
 rect.day{{stroke:#1f23280d}}
}}
@media(prefers-reduced-motion:reduce){{.crawler{{display:none}}}}
</style>
<defs>
 <linearGradient id="skin" x2="0" y2="1">
  <stop offset="0" stop-color="#2f7d2c"/><stop offset=".3" stop-color="#6fcf45"/>
  <stop offset=".5" stop-color="#9be65c"/><stop offset=".7" stop-color="#6fcf45"/>
  <stop offset="1" stop-color="#2f7d2c"/>
 </linearGradient>
 <radialGradient id="eye" cx=".4" cy=".4"><stop offset="0" stop-color="#ffe27a"/><stop offset="1" stop-color="#b07a1e"/></radialGradient>
 <pattern id="scales" width="2.6" height="2.6" patternUnits="userSpaceOnUse">
  <circle cx="1.3" cy="1.3" r=".55" fill="#0b2a10" opacity=".22"/>
 </pattern>
 <filter id="shade" x="-50%" y="-50%" width="200%" height="200%">
  <feDropShadow dx="0" dy="0" stdDeviation="1.6" flood-color="#000" flood-opacity=".55"/>
 </filter>
</defs>
<text x="34" y="96" font-size="40" font-weight="bold" letter-spacing="-1">Daivik Mankame</text>
<text x="34" y="129" class="label">APPLIED ML  /  EMBEDDED SYSTEMS</text>''']

    # Month labels: at the first column whose week contains the 1st of a month.
    last = -9
    for c in range(columns):
        week = [start + timedelta(days=c * 7 + r) for r in range(7)]
        first = next((d for d in week if d.day == 1 and d in days), None)
        if c == 0 and first is None and week[-1].day <= 14:
            first = week[-1]
        if first and c - last >= 3 and c <= columns - 2:
            out.append(f'<text class="axis" x="{X0 + c * STEP}" y="{Y0 - 6}">{MONTHS[first.month - 1]}</text>')
            last = c
    for r, name in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')):
        out.append(f'<text class="axis" x="{X0 - 34}" y="{Y0 + r * STEP + 10}">{name}</text>')

    for day, level in sorted(days.items()):
        c, r = divmod((day - start).days, 7)
        out.append(f'<rect class="day l{level}" data-date="{day}" data-level="{level}" '
                   f'x="{X0 + c * STEP}" y="{Y0 + r * STEP}" rx="2.5" width="{CELL}" height="{CELL}"/>')

    # Legend, like GitHub's "Less ▢▢▢▢▢ More"
    right = X0 + columns * STEP - GAP
    lx = right - 5 * STEP - 30
    ly = Y0 + 7 * STEP + 10
    out.append(f'<text class="axis" x="{lx - 32}" y="{ly + 10}">Less</text>')
    for i in range(5):
        out.append(f'<rect class="day l{i}" x="{lx + i * STEP}" y="{ly}" rx="2.5" width="{CELL}" height="{CELL}"/>')
    out.append(f'<text class="axis" x="{lx + 5 * STEP + 4}" y="{ly + 10}">More</text>')

    # Route: snake along rows 0, 2, 4, 6, then climb back up the left edge.
    cx0 = X0 + CELL / 2
    cx1 = X0 + (columns - 1) * STEP + CELL / 2
    ys = [Y0 + r * STEP + CELL / 2 for r in (0, 2, 4, 6)]
    rad = STEP
    p = [f'M {cx0} {ys[0]}']
    for i, y in enumerate(ys):
        going_right = i % 2 == 0
        p.append(f'H {cx1 if going_right else cx0}')
        if i < len(ys) - 1:
            p.append(f'A {rad} {rad} 0 0 {1 if going_right else 0} {cx1 if going_right else cx0} {ys[i + 1]}')
    edge = cx0 - 16
    p.append(f'Q {edge} {ys[-1]} {edge} {ys[-1] - rad} V {ys[0] + rad} Q {edge} {ys[0]} {cx0} {ys[0]}')
    out.append(gecko(' '.join(p)))
    out.append('</svg>')
    doc = '\n'.join(out)
    ET.fromstring(doc)  # must be well-formed
    return doc


if __name__ == '__main__':
    OUT.write_text(draw(fetch()))
    print(f'Wrote {OUT}')
