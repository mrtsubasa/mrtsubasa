"""Shared palette and SVG helpers for the README assets (stdlib only).

Every asset is written twice: <dir>/<name> (dark) and <dir>/light/<name> (light, colours swapped).
"""
import os, random, re

BG = "#0B0A1E"
PANEL = "#110F2E"
LINE = "#2C2C59"
INDIGO = "#665093"
BLUE = "#33409D"
PERI = "#708DC2"
ICE = "#9BD9EF"
SILVER = "#EEF8F7"
MAGENTA = "#E85D9F"
CYAN = "#50DCF0"
SKY = "#1A1745"
MONO = "'JetBrains Mono','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

LIGHT = {
    BG: "#F6F7FC", PANEL: "#FFFFFF", LINE: "#D6DAEC", INDIGO: "#A595D6", BLUE: "#AAB6E6",
    PERI: "#5B6A96", ICE: "#1F78A3", SILVER: "#1B1942", MAGENTA: "#D23F84", CYAN: "#1590B3", SKY: "#E4E7F6",
}
_LIGHT_RE = re.compile("|".join(re.escape(k) for k in LIGHT), re.IGNORECASE)
_LIGHT_UP = {k.upper(): v for k, v in LIGHT.items()}


def lighten(content):
    return _LIGHT_RE.sub(lambda m: _LIGHT_UP[m.group(0).upper()], content)


def svg(w, h, body, style=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
<style>
text {{ font-family: {MONO}; }}
{style}
</style>
{body}
</svg>
"""


def write(outdir, name, content):
    os.makedirs(os.path.join(outdir, "light"), exist_ok=True)
    with open(os.path.join(outdir, name), "w") as f:
        f.write(content)
    with open(os.path.join(outdir, "light", name), "w") as f:
        f.write(lighten(content))


def brackets(x0, y0, x1, y1, l, col, w=2):
    out = []
    for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        out.append(f'<path d="M{x + sx * l} {y}H{x}V{y + sy * l}" stroke="{col}" stroke-width="{w}"/>')
    return "\n".join(out)


def dot_grid(pid, step=20, col=LINE):
    return (f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step / 2}" cy="{step / 2}" r="1" fill="{col}"/></pattern>')


def particles(w, h, n, dur=9):
    out = []
    for _ in range(n):
        x, y, s = random.uniform(0, w), random.uniform(0, h), random.choice((2, 3, 4))
        d, delay = random.uniform(dur * 0.6, dur * 1.4), random.uniform(0, dur)
        col = random.choice((INDIGO, BLUE, PERI))
        out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" fill="{col}" class="pt" '
                   f'style="animation-duration:{d:.1f}s;animation-delay:-{delay:.1f}s"/>')
    return "\n".join(out)


PARTICLE_CSS = """
.pt { animation: rise linear infinite; }
@keyframes rise { 0% { transform: translateY(0); opacity: 0; } 15% { opacity: .9; } 100% { transform: translateY(-120px); opacity: 0; } }
"""

BLINK_CSS = """
.cur { animation: blink 1s steps(1) infinite; }
@keyframes blink { 50% { opacity: 0; } }
.led { animation: pulse 1.4s ease-in-out infinite; }
@keyframes pulse { 50% { opacity: .15; } }
"""


def card(w, h, inner, pid="dots", n_particles=16):
    """Standard dark card: dotted background, rising particles, corner brackets."""
    return f"""
<defs>{dot_grid(pid)}<clipPath id="frame"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/></clipPath></defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="url(#{pid})"/>{particles(w, h, n_particles)}</g>
{brackets(12, 12, w - 13, h - 13, 16, PERI)}
{inner}
"""
