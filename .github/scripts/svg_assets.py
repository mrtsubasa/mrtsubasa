"""Generate the animated SVG assets of the README (cards, section headers, buttons, footer).

usage: python3 .github/scripts/svg_assets.py   (run from the repo root)
"""
import base64, html, io, math, os, random, re, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Assets", "svg")
ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")

import theme
from theme import (BG, PANEL, LINE, INDIGO, BLUE, PERI, ICE, SILVER, MAGENTA, CYAN, MONO,
                   svg, brackets, dot_grid, particles, PARTICLE_CSS, BLINK_CSS, card)

random.seed(999)


def write(name, content):
    theme.write(OUT, name, content)


def icon(name, x, y, size, col):
    raw = open(os.path.join(ICONS, f"{name}.svg")).read()
    d = re.search(r' d="([^"]+)"', raw).group(1)
    k = size / 24
    return f'<path transform="translate({x} {y}) scale({k})" d="{d}" fill="{col}"/>'


# ───────────────────────────── section headers ─────────────────────────────
SECTIONS = [
    ("01", "player.dat", "who's behind the screen"),
    ("02", "loaded_modules", "what I build"),
    ("03", "skill_tree", "equipped tech"),
    ("04", "active_quests", "faction files"),
    ("05", "pinned_repos", "featured builds"),
    ("06", "party_members", "allied trailblazers"),
    ("07", "now_playing", "vybe check"),
    ("08", "achievements", "progress unlocked"),
    ("09", "combat_stats", "live telemetry"),
    ("0A", "battle_log", "recent activity"),
    ("0B", "gallery", "captured frames"),
    ("0C", "open_channel", "establish connection"),
]


def section(num, title, sub):
    w, h = 900, 64
    body = f"""
<defs>
  <linearGradient id="sheen" x1="0" x2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset=".5" stop-color="{ICE}" stop-opacity=".18"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="6"/></clipPath>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="6" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#c)">
  <rect class="sheen" x="-200" y="0" width="200" height="{h}" fill="url(#sheen)"/>
  <rect x="0" y="0" width="92" height="{h}" fill="{MAGENTA}"/>
  <path d="M92 0 L112 0 L92 {h} Z" fill="{MAGENTA}"/>
</g>
<text x="20" y="41" font-size="22" font-weight="700" fill="{BG}">0x{num}</text>
<text x="132" y="31" font-size="22" font-weight="700" fill="{SILVER}">{title}<tspan class="cur" fill="{ICE}">_</tspan></text>
<text x="132" y="50" font-size="12" fill="{PERI}">// {sub}</text>
<g transform="translate({w - 170} 26)">
  {''.join(f'<rect class="bar" x="{i * 9}" y="0" width="5" height="12" fill="{ICE}" style="animation-delay:{i * 0.12:.2f}s"/>' for i in range(10))}
</g>
<circle class="led" cx="{w - 190}" cy="32" r="4" fill="{MAGENTA}"/>
"""
    style = f"""
.sheen {{ animation: sweep 4s ease-in-out infinite; }}
@keyframes sweep {{ 0% {{ transform: translateX(0); }} 60%,100% {{ transform: translateX({w + 400}px); }} }}
.cur {{ animation: blink 1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
.bar {{ animation: eq 1.2s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: bottom; }}
@keyframes eq {{ 0% {{ transform: scaleY(.25); opacity: .35; }} 100% {{ transform: scaleY(1); opacity: 1; }} }}
.led {{ animation: pulse 1.6s ease-in-out infinite; }}
@keyframes pulse {{ 50% {{ opacity: .2; }} }}
"""
    write(f"section-{num}.svg", svg(w, h, body, style))


# ───────────────────────────── player card ─────────────────────────────
def portrait_b64():
    im = Image.open(os.path.join(ROOT, "Assets", "Images", "silverwolf_999_face.webp")).convert("RGB")
    im.thumbnail((280, 300))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82)
    return im.size, base64.b64encode(buf.getvalue()).decode()


def player_card():
    w, h = 900, 360
    (pw, ph), b64 = portrait_b64()
    px, py = w - pw - 40, (h - ph) // 2
    rows = [
        ("player", "Tsubasa (mrtsubasa)"),
        ("level", "999"),
        ("class", "Full-stack Developer"),
        ("region", "Yugoslavia"),
        ("main_build", "TypeScript · Node.js · Go"),
        ("playstyle", "Adaptive · Strategic · Passionate"),
        ("guild", "Clarity"),
        ("side_quest", "iHorizon (contributor)"),
        ("languages", "English · Français"),
        ("interests", "Anime · Gaming · Strategy"),
    ]
    lines = []
    for i, (k, v) in enumerate(rows):
        y = 104 + i * 22
        col = MAGENTA if k in ("level", "guild") else SILVER
        lines.append(f'<g class="row" style="animation-delay:{0.4 + i * 0.18:.2f}s">'
                     f'<text x="48" y="{y}" font-size="15" fill="{PERI}">{k}</text>'
                     f'<text x="176" y="{y}" font-size="15" fill="{PERI}">:</text>'
                     f'<text x="196" y="{y}" font-size="15" fill="{col}">{v}</text></g>')
    body = f"""
<defs>
  {dot_grid("dots")}
  <clipPath id="frame"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/></clipPath>
  <clipPath id="pic"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6"/></clipPath>
  <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset="1" stop-color="{ICE}" stop-opacity=".35"/></linearGradient>
  <pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="{BG}" opacity=".35"/></pattern>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#frame)">
  <rect width="{w}" height="{h}" fill="url(#dots)"/>
  {particles(w, h, 34)}
  <rect class="scan" x="0" y="-60" width="{w}" height="60" fill="url(#scan)"/>
</g>
{brackets(16, 16, w - 17, h - 17, 22, PERI)}
<text x="48" y="56" font-size="13" fill="{PERI}">&gt; cat player.dat</text>
<text x="48" y="78" font-size="13" fill="{LINE}">────────────────────────────────────────────────</text>
{''.join(lines)}
<g class="row" style="animation-delay:2.4s">
  <text x="48" y="{h - 34}" font-size="13" fill="{ICE}">"I stay in the shadows to shine brighter when it truly matters."</text>
</g>
<g clip-path="url(#pic)">
  <image x="{px}" y="{py}" width="{pw}" height="{ph}" href="data:image/webp;base64,{b64}"/>
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="url(#lines)"/>
  <rect class="glitch" x="{px}" y="{py + ph * 0.4:.0f}" width="{pw}" height="10" fill="{MAGENTA}" opacity=".0"/>
</g>
<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" stroke="{ICE}" stroke-width="2"/>
<rect x="{px + 10}" y="{py + ph - 34}" width="92" height="24" rx="3" fill="{MAGENTA}"/>
<text x="{px + 20}" y="{py + ph - 17}" font-size="14" font-weight="700" fill="{BG}">LV.999</text>
<circle class="led" cx="{px + pw - 18}" cy="{py + 18}" r="5" fill="{CYAN}"/>
"""
    style = PARTICLE_CSS + f"""
.row {{ animation: type .35s ease-out both; }}
@keyframes type {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}
.scan {{ animation: scan 5s linear infinite; }}
@keyframes scan {{ to {{ transform: translateY({h + 60}px); }} }}
.glitch {{ animation: gl 6s steps(1) infinite; }}
@keyframes gl {{ 0%,90%,100% {{ opacity: 0; transform: none; }} 91% {{ opacity: .55; transform: translate(-6px,-40px); }} 93% {{ opacity: .4; transform: translate(4px,60px) scaleY(.5); }} 95% {{ opacity: 0; }} }}
.led {{ animation: pulse 1.4s ease-in-out infinite; }}
@keyframes pulse {{ 50% {{ opacity: .15; }} }}
"""
    write("player-card.svg", svg(w, h, body, style))


# ───────────────────────────── intro transmission ─────────────────────────────
INTRO = [  # list of (text, colour) segments per line
    [("I'm ", "SILVER"), ("Tsubasa", "MAGENTA"), (", a full-stack developer from Yugoslavia.", "SILVER")],
    [("I build web platforms, APIs and backend services end-to-end —", "SILVER")],
    [("from database schema to the last pixel of the UI — and I treat", "SILVER")],
    [("every project like a game to be cleared:", "SILVER")],
    [("scan the map, find the exploit, execute cleanly.", "ICE")],
]


def intro():
    w, lh, y0 = 900, 26, 78
    h = y0 + len(INTRO) * lh + 30
    lines = []
    for i, segs in enumerate(INTRO):
        n = sum(len(t) for t, _ in segs)
        spans = "".join(f'<tspan fill="{globals()[c]}">{html.escape(t)}</tspan>' for t, c in segs)
        y = y0 + i * lh
        lines.append(f'<clipPath id="l{i}"><rect class="type" x="44" y="{y - 18}" width="{n * 9.4 + 20:.0f}" height="{lh}" '
                     f'style="animation-delay:{0.6 + i * 0.9:.1f}s;animation-timing-function:steps({n})"/></clipPath>'
                     f'<text clip-path="url(#l{i})" x="44" y="{y}" font-size="16">{spans}</text>')
    body = f"""
<defs>{dot_grid("dots")}</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="url(#dots)"/>
<rect x="1" y="1" width="6" height="{h - 2}" rx="3" fill="{MAGENTA}"/>
<circle class="led" cx="36" cy="38" r="5" fill="{MAGENTA}"/>
<text x="50" y="43" font-size="12" font-weight="700" fill="{MAGENTA}" letter-spacing="3">INCOMING TRANSMISSION</text>
<text x="{w - 30}" y="43" font-size="12" fill="{PERI}" text-anchor="end">from: mrtsubasa · ch.01</text>
<path d="M30 56H{w - 30}" stroke="{LINE}"/>
{''.join(lines)}
{brackets(12, 12, w - 13, h - 13, 16, PERI)}
"""
    style = """
.type { transform-box: fill-box; transform-origin: left; animation: type .9s both; }
@keyframes type { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.led { animation: pulse 1s ease-in-out infinite; }
@keyframes pulse { 50% { opacity: .15; } }
"""
    write("intro.svg", svg(w, h, body, style))


# ───────────────────────────── contact prompt ─────────────────────────────
def contact():
    w, h = 900, 150
    body = f"""
<defs>{dot_grid("dots")}<clipPath id="t1"><rect class="type" x="40" y="66" width="760" height="26" style="animation-delay:.4s;animation-timing-function:steps(76)"/></clipPath></defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="url(#dots)"/>
{brackets(12, 12, w - 13, h - 13, 16, PERI)}
<text x="40" y="46" font-size="13" fill="{PERI}">&gt; ping mrtsubasa --any-channel</text>
<circle class="led" cx="{w - 150}" cy="41" r="5" fill="{CYAN}"/>
<text x="{w - 138}" y="46" font-size="12" font-weight="700" fill="{CYAN}" letter-spacing="2">REACHABLE</text>
<text clip-path="url(#t1)" x="40" y="84" font-size="16" fill="{SILVER}">Got a project, a bug worth hunting, or an idea worth building? Ping me.</text>
<g class="reply">
  <text x="40" y="120" font-size="13" fill="{PERI}">fastest reply on</text>
  <rect x="190" y="103" width="78" height="24" rx="4" fill="{MAGENTA}"/>
  <text x="229" y="120" font-size="13" font-weight="800" fill="{BG}" text-anchor="middle">VYBE</text>
  <text x="280" y="120" font-size="13" fill="{PERI}">&amp;</text>
  <rect x="300" y="103" width="100" height="24" rx="4" fill="{ICE}"/>
  <text x="350" y="120" font-size="13" font-weight="800" fill="{BG}" text-anchor="middle">DISCORD</text>
  <text x="414" y="120" font-size="13" fill="{PERI}">— latency: <tspan fill="{CYAN}">low</tspan> <tspan class="cur" fill="{ICE}">█</tspan></text>
</g>
"""
    style = """
.type { transform-box: fill-box; transform-origin: left; animation: type 2.2s both; }
@keyframes type { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.reply { animation: fade .5s ease-out 2.8s both; }
@keyframes fade { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
.led { animation: pulse 1.2s ease-in-out infinite; }
@keyframes pulse { 50% { opacity: .15; } }
.cur { animation: blink 1s steps(1) infinite; }
@keyframes blink { 50% { opacity: 0; } }
"""
    write("contact.svg", svg(w, h, body, style))


# ───────────────────────────── loaded modules ─────────────────────────────
MODULES = [  # title, glyph, description lines, tech chips
    ("WEB PLATFORMS", "◧", ["Modern front-ends, typed", "end-to-end. Performance,", "accessibility and clean", "component architecture."],
     ["React", "Next.js", "TypeScript", "Tailwind"]),
    ("BACKEND & APIs", "⚙", ["REST services and real-time", "systems, data modelled", "through Prisma."],
     ["Node.js", "Go", "Laravel", "Symfony", "PostgreSQL", "MongoDB"]),
    ("TOOLING & INFRA", "⛭", ["Containerised deployments,", "CI pipelines and fast", "runtimes. Automation wherever", "it saves time."],
     ["Docker", "GitHub Actions", "Bun", "Deno"]),
]


def modules():
    w, h = 900, 278
    cw, gap, x0, y0 = 276, 18, 18, 18
    cards = []
    for i, (title, glyph, lines, chips) in enumerate(MODULES):
        x = x0 + i * (cw + gap)
        d = 0.5 + i * 0.6
        chip_svg, cx, cy = [], x + 18, 198
        for c in chips:
            cwid = len(c) * 7.2 + 16
            if cx + cwid > x + cw - 14:
                cx, cy = x + 18, cy + 26
            chip_svg.append(f'<rect x="{cx}" y="{cy}" width="{cwid:.0f}" height="20" rx="3" fill="{BG}" stroke="{BLUE}"/>'
                            f'<text x="{cx + 8}" y="{cy + 14}" font-size="11" fill="{ICE}">{html.escape(c)}</text>')
            cx += cwid + 6
        cards.append(f"""
<g>
  <rect x="{x}" y="{y0}" width="{cw}" height="{h - 2 * y0}" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
  <rect x="{x}" y="{y0}" width="{cw}" height="4" rx="2" fill="{LINE}"/>
  <rect class="load" x="{x}" y="{y0}" width="{cw}" height="4" rx="2" fill="{CYAN}" style="animation-delay:{d:.1f}s"/>
  <rect x="{x + 18}" y="{y0 + 22}" width="44" height="20" rx="3" fill="{MAGENTA}"/>
  <text x="{x + 26}" y="{y0 + 36}" font-size="11" font-weight="800" fill="{BG}">MOD</text>
  <text x="{x + 72}" y="{y0 + 36}" font-size="11" fill="{PERI}">0{i + 1}.sys</text>
  <g class="ok" style="animation-delay:{d + 1.2:.1f}s"><text x="{x + cw - 18}" y="{y0 + 36}" font-size="11" font-weight="700" fill="{CYAN}" text-anchor="end">LOADED ✓</text></g>
  <text x="{x + cw - 20}" y="{y0 + 118}" font-size="64" fill="{ICE}" opacity=".08" text-anchor="end">{glyph}</text>
  <text x="{x + 18}" y="{y0 + 74}" font-size="17" font-weight="800" fill="{SILVER}">{html.escape(title)}</text>
  {''.join(f'<text x="{x + 18}" y="{y0 + 100 + k * 18}" font-size="12" fill="{PERI}">{html.escape(l)}</text>' for k, l in enumerate(lines))}
  {''.join(chip_svg)}
</g>""")
    body = f"""
<defs>{dot_grid("dots")}</defs>
<rect width="{w}" height="{h}" rx="10" fill="{BG}"/>
<rect width="{w}" height="{h}" rx="10" fill="url(#dots)"/>
{particles(w, h, 20)}
{''.join(cards)}
"""
    style = PARTICLE_CSS + """
.load { transform-box: fill-box; transform-origin: left; animation: load 1.2s ease-out both; }
@keyframes load { from { transform: scaleX(0); } to { transform: scaleX(1); } }
.ok { animation: ok .4s ease-out both; }
@keyframes ok { from { opacity: 0; } to { opacity: 1; } }
"""
    write("modules.svg", svg(w, h, body, style))


# ───────────────────────────── skill tree ─────────────────────────────
TREE = [
    ("LANGUAGES", ["ts", "js", "go", "rust", "php"]),
    ("FRONTEND", ["react", "nextjs", "angular", "tailwind"]),
    ("BACKEND", ["nodejs", "bun", "deno", "laravel", "symfony"]),
    ("DATA", ["postgres", "mongodb", "prisma"]),
    ("DEVOPS", ["docker", "git", "github", "githubactions", "linux"]),
]
LEVELING = {"rust": "systems programming, perf", "bun": "next-gen JS runtimes",
            "deno": "next-gen JS runtimes", "go": "concurrency, scalable APIs"}


def skill_icon_b64(name):
    req = urllib.request.Request(f"https://skillicons.dev/icons?i={name}&theme=dark", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return base64.b64encode(r.read()).decode()


def skill_tree():
    w, rh, y0 = 900, 74, 96
    h = y0 + len(TREE) * rh + 40
    trunk, nx, step, ns = 200, 236, 80, 56
    rows = []
    for i, (label, icons) in enumerate(TREE):
        cy = y0 + i * rh + ns / 2
        end = nx + (len(icons) - 1) * step + ns / 2
        rows.append(f'<rect x="28" y="{cy - 14}" width="150" height="28" rx="4" fill="{PANEL}" stroke="{LINE}"/>'
                    f'<text x="42" y="{cy + 5}" font-size="13" font-weight="700" fill="{ICE}" letter-spacing="2">{label}</text>'
                    f'<path d="M178 {cy}H{end}" stroke="{LINE}" stroke-width="2"/>'
                    f'<rect class="pulse" x="{trunk}" y="{cy - 2}" width="18" height="4" rx="2" fill="{CYAN}" '
                    f'style="--d:{end - trunk - 18}px;animation-delay:{i * 0.45:.2f}s"/>')
        for j, ic in enumerate(icons):
            x, y = nx + j * step, cy - ns / 2
            lv = ic in LEVELING
            rows.append(f'<rect x="{x}" y="{y}" width="{ns}" height="{ns}" rx="10" fill="{BG}" stroke="{MAGENTA if lv else LINE}" stroke-width="2"/>'
                        f'<image x="{x + 8}" y="{y + 8}" width="{ns - 16}" height="{ns - 16}" href="data:image/svg+xml;base64,{skill_icon_b64(ic)}"/>')
            if lv:
                rows.append(f'<rect class="lvl" x="{x - 5}" y="{y - 5}" width="{ns + 10}" height="{ns + 10}" rx="13" stroke="{MAGENTA}" stroke-width="1.5" stroke-dasharray="6 5"/>'
                            f'<rect x="{x + ns - 30}" y="{y - 10}" width="38" height="15" rx="3" fill="{MAGENTA}"/>'
                            f'<text x="{x + ns - 11}" y="{y + 1}" font-size="9" font-weight="800" fill="{BG}" text-anchor="middle">LV▲</text>')
    py = y0 - 4
    patch = [f'<text x="{w - 230}" y="{py + 52 + k * 44}" font-size="13" font-weight="700" fill="{SILVER}">{n.capitalize()}</text>'
             f'<text x="{w - 230}" y="{py + 70 + k * 44}" font-size="11" fill="{PERI}">{d}</text>'
             for k, (n, d) in enumerate(LEVELING.items())]
    body = f"""
<defs>{dot_grid("dots")}<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/></clipPath></defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#dots)"/>{particles(w, h, 26)}</g>
{brackets(14, 14, w - 15, h - 15, 20, PERI)}
<text x="34" y="52" font-size="13" fill="{PERI}">&gt; skill_tree --equipped</text>
<text x="{w - 254}" y="52" font-size="12" fill="{PERI}"><tspan fill="{ICE}">■</tspan> equipped   <tspan fill="{MAGENTA}">■</tspan> leveling up</text>
<path d="M{trunk} {y0 + ns / 2}V{y0 + (len(TREE) - 1) * rh + ns / 2}" stroke="{PERI}" stroke-width="2"/>
{''.join(rows)}
<rect x="{w - 250}" y="{py}" width="222" height="{len(LEVELING) * 44 + 40}" rx="8" fill="{PANEL}" stroke="{MAGENTA}" stroke-opacity=".6"/>
<text x="{w - 230}" y="{py + 24}" font-size="11" fill="{MAGENTA}" letter-spacing="2">// PATCH IN PROGRESS<tspan class="cur">_</tspan></text>
{''.join(patch)}
"""
    style = PARTICLE_CSS + f"""
.pulse {{ animation: flow 2.8s ease-in infinite; }}
@keyframes flow {{ 0% {{ transform: translateX(0); opacity: 0; }} 10% {{ opacity: 1; }} 90% {{ opacity: 1; }} 100% {{ transform: translateX(var(--d)); opacity: 0; }} }}
.lvl {{ animation: lvl 1.8s ease-in-out infinite; }}
@keyframes lvl {{ 50% {{ opacity: .2; }} }}
.cur {{ animation: blink 1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
"""
    write("skill-tree.svg", svg(w, h, body, style))


# ───────────────────────────── faction cards ─────────────────────────────
FACTIONS = [  # slug, name, rank, status, lines, emblem
    ("clarity", "CLARITY", "MAIN QUEST", "IN PROGRESS",
     ["My current focus — a project and community", "I'm building from the ground up.",
      "Join the Discord to follow development", "and get early access."], "◆"),
    ("ihorizon", "iHORIZON", "SIDE QUEST", "CONTRIBUTOR",
     ["Open-source contributions to the", "iHorizon organisation.", "",
      "Patches shipped, bugs hunted."], "✶"),
]


def faction(slug, name, rank, status, lines, emblem):
    w, h = 440, 240
    main = rank == "MAIN QUEST"
    accent = MAGENTA if main else ICE
    body = f"""
<defs>
  {dot_grid("dots", 16)}
  <clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/></clipPath>
  <linearGradient id="glow" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent}" stop-opacity=".22"/><stop offset=".6" stop-color="{BG}" stop-opacity="0"/></linearGradient>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#c)">
  <rect width="{w}" height="{h}" fill="url(#dots)"/>
  <rect width="{w}" height="{h}" fill="url(#glow)"/>
  {particles(w, h, 14)}
  <text x="{w - 20}" y="{h - 6}" font-size="150" font-weight="800" fill="{accent}" opacity=".07" text-anchor="end">{emblem}</text>
</g>
<g transform="translate(46 52)">
  <rect class="spin" x="-18" y="-18" width="36" height="36" stroke="{accent}" stroke-width="2" transform="rotate(45)"/>
  <rect x="-8" y="-8" width="16" height="16" fill="{accent}" transform="rotate(45)"/>
</g>
<text x="84" y="48" font-size="24" font-weight="800" fill="{SILVER}" letter-spacing="2">{name}</text>
<text x="84" y="68" font-size="11" fill="{PERI}" letter-spacing="3">// FACTION FILE · {slug.upper()}.SYS</text>
<rect x="24" y="88" width="{len(rank) * 8 + 20}" height="22" rx="3" fill="{accent}"/>
<text x="34" y="103" font-size="12" font-weight="700" fill="{BG}">{rank}</text>
<rect x="{len(rank) * 8 + 52}" y="88" width="{len(status) * 8 + 20}" height="22" rx="3" stroke="{accent}" stroke-width="1.5"/>
<text x="{len(rank) * 8 + 62}" y="103" font-size="12" font-weight="700" fill="{accent}">{status}</text>
{''.join(f'<text x="24" y="{136 + i * 19}" font-size="13" fill="{SILVER if i < 2 else PERI}">{l}</text>' for i, l in enumerate(lines))}
<rect x="24" y="{h - 26}" width="{w - 48}" height="4" rx="2" fill="{LINE}"/>
<rect class="load" x="24" y="{h - 26}" width="90" height="4" rx="2" fill="{accent}"/>
{brackets(8, 8, w - 9, h - 9, 16, PERI)}
"""
    style = PARTICLE_CSS + f"""
.spin {{ animation: spin 6s linear infinite; transform-box: fill-box; transform-origin: center; }}
@keyframes spin {{ from {{ transform: rotate(45deg); }} to {{ transform: rotate(405deg); }} }}
.load {{ animation: load 2.4s ease-in-out infinite; }}
@keyframes load {{ 0% {{ transform: translateX(0); }} 50% {{ transform: translateX({w - 48 - 90}px); }} 100% {{ transform: translateX(0); }} }}
"""
    write(f"faction-{slug}.svg", svg(w, h, body, style))


# ───────────────────────────── party members ─────────────────────────────
PARTY = [  # github login, display name, tag (from their GitHub bio)
    ("hommesympathique", "Homme sympathique", "Community Manager · xDefender"),
    ("S0cial-Lain", "s0cial-lain", "OwlSec CTF Captain"),
    ("zanarelkov", "Zanarelkov", "Nexalyx Founder"),
    ("xaineur", "xaineur_222", "Discord bots & websites"),
    ("thatCharlotte", "Charlotte", "✦ hii there"),
    ("y3t2", "Zeno", "Frontend & bot developer"),
    ("Celentroft", "Celentroft", "Python dev · Toha Industries"),
]


def avatar_b64(login):
    # README images can't load remote files from inside an SVG, so the avatar is embedded at build time
    with urllib.request.urlopen(f"https://github.com/{login}.png?size=160", timeout=20) as r:
        im = Image.open(io.BytesIO(r.read())).convert("RGB")
    im.thumbnail((160, 160))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def party_card(slot, login, name, tag):
    w, h = 280, 300
    cx, cy, r = w / 2, 104, 58
    circ = 2 * math.pi * (r + 10)
    pill = (len(login) + 3) * 7.6 + 20
    body = f"""
<defs>
  {dot_grid("dots", 16)}
  <clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10"/></clipPath>
  <clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
  <radialGradient id="halo"><stop offset=".6" stop-color="{ICE}" stop-opacity=".25"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#c)">
  <rect width="{w}" height="{h}" fill="url(#dots)"/>
  {particles(w, h, 12)}
</g>
<text x="18" y="28" font-size="11" fill="{PERI}" letter-spacing="2">PARTY · SLOT {slot}</text>
<circle class="led" cx="{w - 22}" cy="24" r="4" fill="{CYAN}"/>
<circle cx="{cx}" cy="{cy}" r="{r + 22}" fill="url(#halo)"/>
<image clip-path="url(#av)" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" href="data:image/webp;base64,{avatar_b64(login)}"/>
<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{ICE}" stroke-width="2"/>
<circle class="ring" cx="{cx}" cy="{cy}" r="{r + 10}" stroke="{MAGENTA}" stroke-width="2" stroke-dasharray="{circ * 0.18:.1f} {circ * 0.07:.1f}"/>
<text x="{cx}" y="{cy + r + 40}" font-size="18" font-weight="800" fill="{SILVER}" text-anchor="middle">{html.escape(name)}</text>
<text x="{cx}" y="{cy + r + 60}" font-size="12" fill="{ICE}" text-anchor="middle">{html.escape(tag)}</text>
<rect x="{cx - pill / 2}" y="{h - 46}" width="{pill}" height="26" rx="4" fill="{PANEL}" stroke="{LINE}"/>
<text x="{cx}" y="{h - 28}" font-size="12" fill="{PERI}" text-anchor="middle">@{login} <tspan fill="{MAGENTA}">↗</tspan></text>
{brackets(8, 8, w - 9, h - 9, 14, PERI)}
"""
    style = PARTICLE_CSS + f"""
.ring {{ animation: ring 8s linear infinite; transform-box: fill-box; transform-origin: center; }}
@keyframes ring {{ to {{ transform: rotate(360deg); }} }}
.led {{ animation: pulse 1.4s ease-in-out infinite; }}
@keyframes pulse {{ 50% {{ opacity: .15; }} }}
"""
    write(f"party-{login.lower()}.svg", svg(w, h, body, style))


# ───────────────────────────── gallery ─────────────────────────────
GALLERY = ["d1a2fcf0cfef98b36e41fae20c81bbcb.jpg", "e902e75918ccc373d917e454f6bfbf6c.jpg", "39a0ba9ccecfa7614ae0fa337d67d7e1.jpg"]


def gallery():
    w, h = 900, 330
    fw, fh, gap = 272, 250, 18
    x0 = (w - 3 * fw - 2 * gap) / 2
    frames = []
    for i, name in enumerate(GALLERY):
        im = Image.open(os.path.join(ROOT, "Assets", "Images", name)).convert("RGB")
        k = max(fw / im.width, fh / im.height)  # cover-crop to the frame
        im = im.resize((round(im.width * k), round(im.height * k)))
        l, t = (im.width - fw) // 2, (im.height - fh) // 4
        im = im.crop((l, t, l + fw, t + fh))
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=78)
        b64 = base64.b64encode(buf.getvalue()).decode()
        x, y = x0 + i * (fw + gap), 36
        frames.append(f"""
<clipPath id="f{i}"><rect x="{x}" y="{y}" width="{fw}" height="{fh}" rx="6"/></clipPath>
<g clip-path="url(#f{i})">
  <image x="{x}" y="{y}" width="{fw}" height="{fh}" href="data:image/webp;base64,{b64}"/>
  <rect x="{x}" y="{y}" width="{fw}" height="{fh}" fill="url(#lines)"/>
  <rect class="scan" x="{x}" y="{y - 40}" width="{fw}" height="40" fill="url(#scan)" style="animation-delay:{i * 1.3:.1f}s"/>
</g>
<rect x="{x}" y="{y}" width="{fw}" height="{fh}" rx="6" stroke="{ICE}" stroke-width="2"/>
<rect x="{x + 10}" y="{y + 10}" width="58" height="18" rx="3" fill="{BG}" opacity=".8"/>
<circle class="led" cx="{x + 20}" cy="{y + 19}" r="3.5" fill="{MAGENTA}" style="animation-delay:{i * .4:.1f}s"/>
<text x="{x + 28}" y="{y + 23}" font-size="10" font-weight="700" fill="{MAGENTA}">REC</text>
<text x="{x}" y="{y + fh + 22}" font-size="12" fill="{PERI}">frame_0{i + 1}.jpg <tspan fill="{LINE}">·</tspan> <tspan fill="{ICE}">captured</tspan></text>""")
    body = card(w, h, f"""
<defs>
  <pattern id="lines" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="{BG}" opacity=".3"/></pattern>
  <linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset="1" stop-color="{ICE}" stop-opacity=".3"/></linearGradient>
</defs>
{''.join(frames)}""", n_particles=10)
    style = PARTICLE_CSS + BLINK_CSS + """
.scan { animation: scan 4s linear infinite; }
@keyframes scan { to { transform: translateY(290px); } }
"""
    write("gallery.svg", svg(w, h, body, style))


# ───────────────────────────── easter egg + back to top ─────────────────────────────
def secret():
    w, h = 900, 170
    body = card(w, h, f"""
<text x="40" y="48" font-size="13" fill="{PERI}">&gt; sudo unlock --secret</text>
<text x="40" y="70" font-size="13" fill="{PERI}">[sudo] password for trailblazer: <tspan fill="{ICE}">********</tspan></text>
<g class="pop">
  <text x="40" y="108" font-size="22" font-weight="800" fill="{MAGENTA}">ACHIEVEMENT UNLOCKED · CURIOUS TRAILBLAZER</text>
  <text x="40" y="136" font-size="13" fill="{SILVER}">You clicked a random button on a stranger's profile. Respect. <tspan class="cur" fill="{ICE}">█</tspan></text>
</g>""", n_particles=14)
    style = PARTICLE_CSS + BLINK_CSS + """
.pop { animation: pop .6s steps(4) .8s both; }
@keyframes pop { 0% { opacity: 0; transform: translateX(-12px); } 50% { opacity: 1; transform: translateX(8px); } 100% { opacity: 1; transform: none; } }
"""
    write("secret.svg", svg(w, h, body, style))


def back_to_top():
    w, h = 220, 52
    body = f"""
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<text x="22" y="32" font-size="15" font-weight="700" fill="{SILVER}">&gt; cd ~</text>
<text x="96" y="32" font-size="12" fill="{PERI}">back to top</text>
<text class="up" x="{w - 32}" y="33" font-size="18" fill="{MAGENTA}">↑</text>
"""
    style = """
.up { animation: up 1.4s ease-in-out infinite; }
@keyframes up { 50% { transform: translateY(-4px); } }
"""
    write("btn-top.svg", svg(w, h, body, style))


# ───────────────────────────── link buttons ─────────────────────────────
GLYPHS = {"gunslol": "✦", "nexalyx": "◈", "vybe": "♪"}  # buttons without a brand icon
BUTTONS = [
    ("discord", "Discord", "1tsubasa · Clarity", "discord"),
    ("x", "X / Twitter", "@_1tsubasa", "x"),
    ("github", "GitHub", "mrtsubasa", "github"),
    ("gitlab", "GitLab", "1Tsubasa", "gitlab"),
    ("gunslol", "guns.lol", "tsubabadev", None),
    ("nexalyx", "Nexalyx", "members/tsubasa", None),
    ("vybe", "Vybe", "1tsubasa", None),
]


def button(slug, label, handle, ico):
    w, h = 280, 72
    per = 2 * (w - 4 + h - 4)
    glyph = icon(ico, 22, 20, 32, ICE) if ico else (
        f'<text x="38" y="47" font-size="26" font-weight="700" fill="{ICE}" text-anchor="middle">'
        f'{GLYPHS[slug]}</text>')
    arrow = "" if slug == "vybe" else f'<text class="arrow" x="{w - 30}" y="42" font-size="18" fill="{MAGENTA}">↗</text>'
    body = f"""
<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<rect class="run" x="2" y="2" width="{w - 4}" height="{h - 4}" rx="8" stroke="{ICE}" stroke-width="2" stroke-dasharray="70 {per - 70}"/>
<rect x="2" y="2" width="72" height="{h - 4}" rx="8" fill="{BG}"/>
<path d="M74 2V{h - 2}" stroke="{LINE}" stroke-width="2"/>
{glyph}
<text x="92" y="33" font-size="17" font-weight="700" fill="{SILVER}">{label}</text>
<text x="92" y="54" font-size="13" fill="{PERI}">{handle}</text>
{arrow}
"""
    style = f"""
.run {{ animation: run 3.2s linear infinite; }}
@keyframes run {{ to {{ stroke-dashoffset: -{per}; }} }}
.arrow {{ animation: nudge 1.6s ease-in-out infinite; }}
@keyframes nudge {{ 50% {{ transform: translate(3px,-3px); }} }}
"""
    write(f"btn-{slug}.svg", svg(w, h, body, style))


# ───────────────────────────── footer ─────────────────────────────
FOOTER_MSGS = [
    "SEE YOU IN THE NEXT RUN",
    "THANKS FOR VISITING, TRAILBLAZER",
    "NO ONE HAS SEEN ME AT 100% YET",
    "SESSION SAVED · GG WP",
]


def footer():
    w, h = 1200, 320
    hz = 150                      # horizon
    vx = w / 2
    dur = 2.4
    floor = []
    n = 10
    f = lambda p: hz + (h - hz) * p ** 2.4
    for i in range(n):
        vals = ";".join(f"{f((i + k / 8) / n):.1f}" for k in range(9))
        floor.append(f'<line x1="0" x2="{w}" stroke="{INDIGO}" stroke-width="1.5">'
                     f'<animate attributeName="y1" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="y2" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></line>')
    for k in range(-14, 15):
        floor.append(f'<line x1="{vx + k * 14}" y1="{hz}" x2="{vx + k * 160}" y2="{h}" stroke="{INDIGO}" stroke-width="1.5"/>')
    stars = "".join(
        f'<circle cx="{random.uniform(0, w):.0f}" cy="{random.uniform(8, hz - 12):.0f}" r="{random.choice((1, 1, 1.5, 2))}" '
        f'fill="{random.choice((SILVER, ICE, PERI))}" class="tw" style="animation-delay:-{random.uniform(0, 3):.1f}s"/>'
        for _ in range(70))
    msg_t = 12
    msgs = "".join(
        f'<g class="msg" style="animation-delay:{i * msg_t / len(FOOTER_MSGS) - msg_t:.1f}s">'
        f'<text x="{vx - 2}" y="{hz - 30}" font-size="34" font-weight="800" fill="{MAGENTA}" text-anchor="middle" opacity=".6">{m}</text>'
        f'<text x="{vx + 2}" y="{hz - 30}" font-size="34" font-weight="800" fill="{CYAN}" text-anchor="middle" opacity=".6">{m}</text>'
        f'<text x="{vx}" y="{hz - 30}" font-size="34" font-weight="800" fill="{SILVER}" text-anchor="middle">{m}</text></g>'
        for i, m in enumerate(FOOTER_MSGS))
    body = f"""
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#1A1745"/></linearGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".45" stop-color="{BG}" stop-opacity="0"/></linearGradient>
  <radialGradient id="glow" cx=".5" cy="1" r=".6"><stop offset="0" stop-color="{MAGENTA}" stop-opacity=".55"/><stop offset=".5" stop-color="{INDIGO}" stop-opacity=".25"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>
  <clipPath id="floor"><rect y="{hz}" width="{w}" height="{h - hz}"/></clipPath>
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{stars}
<ellipse cx="{vx}" cy="{hz}" rx="520" ry="110" fill="url(#glow)"/>
<rect y="{hz}" width="{w}" height="{h - hz}" fill="{BG}"/>
<g clip-path="url(#floor)">{''.join(floor)}</g>
<rect y="{hz}" width="{w}" height="{h - hz}" fill="url(#fade)"/>
<line x1="0" y1="{hz}" x2="{w}" y2="{hz}" stroke="{ICE}" stroke-width="2"/>
{msgs}
<text x="{vx}" y="{hz - 82}" font-size="13" fill="{PERI}" text-anchor="middle" letter-spacing="4">// LOGOUT SEQUENCE</text>
<rect x="24" y="{h - 52}" width="{w - 48}" height="30" rx="4" fill="{BG}" opacity=".85" stroke="{LINE}"/>
<text x="40" y="{h - 32}" font-size="13" fill="{PERI}">&gt; silverwolf.exe --logout --save <tspan class="cur" fill="{ICE}">█</tspan></text>
<circle class="led" cx="{w - 196}" cy="{h - 37}" r="4" fill="{CYAN}"/>
<text x="{w - 184}" y="{h - 32}" font-size="13" fill="{ICE}">PROGRESS SAVED</text>
{brackets(10, 10, w - 11, h - 11, 26, PERI)}
"""
    seg = 100 / len(FOOTER_MSGS)
    style = f"""
.msg {{ opacity: 0; animation: msg {msg_t}s infinite; }}
@keyframes msg {{
  0% {{ opacity: 0; transform: translateX(-30px); }}
  2% {{ opacity: 1; transform: translateX(12px); }}
  3% {{ opacity: .3; transform: translateX(-6px); }}
  4%, {seg - 4:.1f}% {{ opacity: 1; transform: none; }}
  {seg - 2:.1f}% {{ opacity: .4; transform: translateX(20px) skewX(-12deg); }}
  {seg:.1f}%, 100% {{ opacity: 0; transform: translateX(40px); }}
}}
.tw {{ animation: tw 3s ease-in-out infinite; }}
@keyframes tw {{ 50% {{ opacity: .15; }} }}
.cur {{ animation: blink 1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
.led {{ animation: pulse 1.4s ease-in-out infinite; }}
@keyframes pulse {{ 50% {{ opacity: .15; }} }}
"""
    write("footer.svg", svg(w, h, body, style))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for s in SECTIONS:
        section(*s)
    player_card()
    intro()
    contact()
    skill_tree()
    modules()
    for f in FACTIONS:
        faction(*f)
    for i, m in enumerate(PARTY, 1):
        party_card(i, *m)
    for b in BUTTONS:
        button(*b)
    footer()
    gallery()
    secret()
    back_to_top()
