"""Generate the live README cards from the GitHub API (stdlib only, runs in the profile workflow).

usage: python3 .github/scripts/live.py <out_dir>   (GITHUB_TOKEN is used when set)
Writes hud-stats, projects, activity, achievements and daily-quest SVGs (+ light/ variants).
"""
import html, json, os, random, re, sys, time, urllib.request
from datetime import datetime, timezone

from theme import (BG, PANEL, LINE, INDIGO, BLUE, PERI, ICE, SILVER, MAGENTA, CYAN,
                   svg, write, card, PARTICLE_CSS, BLINK_CSS)

USER = "mrtsubasa"
OUT = sys.argv[1]
PINNED = ["tsu-dots", "Git_Cloner_Rs", "cle-sous-le-paillasson", "Nvim-Config"]  # must match the README links
LANG_COLORS = {"TypeScript": "#3178C6", "JavaScript": "#F1E05A", "Go": "#00ADD8", "Rust": "#DEA584", "PHP": "#4F5D95",
               "Lua": "#000080", "QML": "#44A51C", "Shell": "#89E051", "CSS": "#663399", "Python": "#3572A5"}
NOW = datetime.now(timezone.utc)
random.seed(int(NOW.strftime("%Y%j")))


def get(url, api=True):
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "application/vnd.github+json"}
    if api and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return r.read().decode()


def api(path):
    return json.loads(get(f"https://api.github.com/{path}"))


def ago(iso):
    s = (NOW - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds()
    for unit, n in (("y", 31536000), ("mo", 2592000), ("d", 86400), ("h", 3600), ("m", 60)):
        if s >= n:
            return f"{int(s // n)}{unit} ago"
    return "just now"


def esc(text):
    return html.escape(text or "")


def wrap(text, width, lines):
    out, cur = [], ""
    for word in (text or "").split():
        if len(cur) + len(word) + 1 > width:
            out.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    out.append(cur)
    out = [l for l in out if l]
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: width - 1].rstrip() + "…"
    return out


user = api(f"users/{USER}")
repos = api(f"users/{USER}/repos?per_page=100")
own = [r for r in repos if not r["fork"]]
events = api(f"users/{USER}/events/public?per_page=100")
prs = api(f"search/issues?q=author:{USER}+type:pr&per_page=1")["total_count"]
stars = sum(r["stargazers_count"] for r in own)
# komarev has no read-only endpoint: this read counts as one view per run
views = int(re.findall(r">([\d,]+)</text>", get(f"https://komarev.com/ghpvc/?username={USER}", api=False))[-1].replace(",", ""))


# ───────────────────────────── HUD stats bar ─────────────────────────────
def hud():
    w, h = 900, 76
    stats = [("PROFILE VIEWS", f"{views:,}"), ("FOLLOWERS", f"{user['followers']:,}"),
             ("REPOS", f"{user['public_repos']}"), ("STARS", f"{stars}")]
    x0, sw = 330, 142
    cells = "".join(
        f'<path d="M{x0 + i * sw} 16V{h - 16}" stroke="{LINE}"/>'
        f'<text x="{x0 + i * sw + 18}" y="33" font-size="10" fill="{PERI}" letter-spacing="2">{label}</text>'
        f'<text x="{x0 + i * sw + 18}" y="57" font-size="22" font-weight="800" fill="{ICE if i % 2 else SILVER}">{value}</text>'
        for i, (label, value) in enumerate(stats))
    body = f"""
<defs>
  <clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8"/></clipPath>
  <linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="{ICE}" stop-opacity="0"/><stop offset=".5" stop-color="{ICE}" stop-opacity=".12"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></linearGradient>
</defs>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>
<g clip-path="url(#c)"><rect class="sheen" x="-200" width="200" height="{h}" fill="url(#sh)"/></g>
<circle class="led" cx="30" cy="29" r="5" fill="{CYAN}"/>
<text x="44" y="33" font-size="10" fill="{PERI}" letter-spacing="2">STATUS · ONLINE</text>
<text class="status" x="24" y="57" font-size="17" font-weight="800" fill="{MAGENTA}">OPEN TO COLLABORATION</text>
{cells}
<text x="{w - 4}" y="{h + 14}" font-size="10" fill="{PERI}" text-anchor="end">// last sync {NOW:%Y-%m-%d %H:%M} UTC</text>
"""
    style = BLINK_CSS + f"""
.status {{ animation: flick 3s steps(1) infinite; }}
@keyframes flick {{ 0%, 100% {{ fill: {MAGENTA}; }} 50% {{ fill: {SILVER}; }} 52% {{ fill: {MAGENTA}; }} 54% {{ fill: {SILVER}; }} }}
.sheen {{ animation: sweep 5s ease-in-out infinite; }}
@keyframes sweep {{ 0% {{ transform: translateX(0); }} 60%, 100% {{ transform: translateX({w + 300}px); }} }}
"""
    write(OUT, "hud-stats.svg", svg(w, h + 18, body, style))


# ───────────────────────────── pinned projects ─────────────────────────────
def project(i, name):
    r = next((r for r in repos if r["name"] == name), None)
    w, h = 440, 186
    if r is None:
        desc, lang, st, fk, pushed = "repository not found", None, 0, 0, None
    else:
        desc, lang, st, fk, pushed = r["description"], r["language"], r["stargazers_count"], r["forks_count"], r["pushed_at"]
    lines = wrap(desc or "No description yet.", 50, 3)
    lc = LANG_COLORS.get(lang, PERI)
    inner = f"""
<rect x="24" y="26" width="58" height="20" rx="3" fill="{MAGENTA}"/>
<text x="32" y="40" font-size="11" font-weight="800" fill="{BG}">REPO</text>
<text x="92" y="40" font-size="11" fill="{PERI}">slot_0{i + 1}</text>
<text x="{w - 26}" y="40" font-size="11" fill="{PERI}" text-anchor="end">{ago(pushed) if pushed else ""}</text>
<text x="24" y="72" font-size="18" font-weight="800" fill="{SILVER}">{esc(name)}<tspan fill="{MAGENTA}"> ↗</tspan></text>
{''.join(f'<text x="24" y="{96 + k * 17}" font-size="12" fill="{PERI}">{esc(l)}</text>' for k, l in enumerate(lines))}
<circle cx="30" cy="{h - 24}" r="5" fill="{lc}"/>
<text x="42" y="{h - 20}" font-size="12" fill="{ICE}">{esc(lang or "—")}</text>
<text x="{w - 26}" y="{h - 20}" font-size="12" fill="{ICE}" text-anchor="end">★ {st}   ⑂ {fk}</text>
"""
    write(OUT, f"project-{i + 1}.svg", svg(w, h, card(w, h, inner, n_particles=10), PARTICLE_CSS))


# ───────────────────────────── activity log ─────────────────────────────
def activity():
    items = []
    for e in events:
        repo, p, t = e["repo"]["name"], e.get("payload", {}), e["created_at"]
        kind = e["type"]
        if kind == "PushEvent":
            n = p.get("size") or len(p.get("commits", [])) or 1
            items.append((t, "PUSH", CYAN, f"pushed {n} commit{'s' * (n > 1)} to {repo}"))
        elif kind == "PullRequestEvent":
            act = "merged" if p.get("pull_request", {}).get("merged") else p.get("action", "opened")
            items.append((t, "PR", MAGENTA, f"{act} PR #{p.get('number')} in {repo}"))
        elif kind == "IssuesEvent":
            items.append((t, "ISSUE", MAGENTA, f"{p.get('action')} issue #{p.get('issue', {}).get('number')} in {repo}"))
        elif kind == "WatchEvent":
            items.append((t, "STAR", ICE, f"starred {repo}"))
        elif kind == "ForkEvent":
            items.append((t, "FORK", ICE, f"forked {repo}"))
        elif kind == "CreateEvent" and p.get("ref_type") == "repository":
            items.append((t, "NEW", CYAN, f"created repository {repo}"))
        elif kind == "ReleaseEvent":
            items.append((t, "RELEASE", CYAN, f"released {p.get('release', {}).get('tag_name')} in {repo}"))
    seen = {i[3].split(" to ")[-1] for i in items if i[1] == "PUSH"}
    for r in own:  # the events feed is short: fill in with the latest push of each repo
        full = f"{USER}/{r['name']}"
        if full not in seen and r["name"] != USER and r["pushed_at"]:
            items.append((r["pushed_at"], "PUSH", CYAN, f"pushed to {full}"))
    items = sorted(items, key=lambda i: i[0], reverse=True)[:7]
    w, lh = 900, 28
    h = 92 + len(items) * lh + 40
    rows = "".join(
        f'<g class="row" style="animation-delay:{0.3 + k * 0.25:.2f}s">'
        f'<text x="40" y="{96 + k * lh}" font-size="12" fill="{PERI}">{ago(t):>8}</text>'
        f'<rect x="130" y="{82 + k * lh}" width="70" height="19" rx="3" stroke="{col}" stroke-width="1.5"/>'
        f'<text x="165" y="{96 + k * lh}" font-size="11" font-weight="800" fill="{col}" text-anchor="middle">{tag}</text>'
        f'<text x="216" y="{96 + k * lh}" font-size="14" fill="{SILVER}">{esc(msg)}</text></g>'
        for k, (t, tag, col, msg) in enumerate(items))
    inner = f"""
<text x="40" y="50" font-size="13" fill="{PERI}">&gt; tail -f battle.log</text>
<circle class="led" cx="{w - 120}" cy="45" r="5" fill="{MAGENTA}"/>
<text x="{w - 108}" y="50" font-size="12" font-weight="700" fill="{MAGENTA}" letter-spacing="2">LIVE</text>
<path d="M30 64H{w - 30}" stroke="{LINE}"/>
{rows}
<text x="40" y="{h - 26}" font-size="12" fill="{PERI}">waiting for next event<tspan class="cur" fill="{ICE}">_</tspan></text>
"""
    style = PARTICLE_CSS + BLINK_CSS + """
.row { animation: in .4s ease-out both; }
@keyframes in { from { opacity: 0; transform: translateX(-10px); } to { opacity: 1; transform: none; } }
"""
    write(OUT, "activity.svg", svg(w, h, card(w, h, inner, n_particles=14), style))


# ───────────────────────────── achievements ─────────────────────────────
def achievements():
    created = datetime.fromisoformat(user["created_at"].replace("Z", "+00:00"))
    years = (NOW - created).days / 365.25
    langs = {r["language"] for r in own if r["language"]}
    list_ = [  # title, description, value, goal, glyph
        ("FIRST BLOOD", f"joined GitHub in {created.year}", 1, 1, "⚔"),
        ("REPO HOARDER", "15+ public repositories", user["public_repos"], 15, "▣"),
        ("POLYGLOT", "6+ languages across repos", len(langs), 6, "✦"),
        ("PULL REQUESTER", "50+ pull requests opened", prs, 50, "⇄"),
        ("CROWD FAVORITE", "50+ followers", user["followers"], 50, "♥"),
        ("STAR COLLECTOR", "10+ stars on own repos", stars, 10, "★"),
        ("VETERAN", "2 years on GitHub", round(years, 1), 2, "⌛"),
        ("CENTURION", "100+ followers", user["followers"], 100, "♛"),
    ]
    w, h = 900, 330
    cw, ch, gx, gy, x0, y0 = 198, 118, 14, 14, 36, 64
    cells = []
    for i, (title, desc, val, goal, glyph) in enumerate(list_):
        x, y = x0 + (i % 4) * (cw + gx), y0 + (i // 4) * (ch + gy)
        done = val >= goal
        col = MAGENTA if done else LINE
        prog = min(1, val / goal)
        cells.append(f"""
<g class="{'unlock' if done else 'locked'}" style="animation-delay:{0.2 + i * 0.15:.2f}s">
  <rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{PANEL}" stroke="{col}" stroke-width="2"/>
  <circle cx="{x + 30}" cy="{y + 34}" r="18" fill="{BG}" stroke="{col if done else PERI}" stroke-width="2"/>
  <text x="{x + 30}" y="{y + 41}" font-size="18" fill="{ICE if done else PERI}" text-anchor="middle">{glyph if done else '🔒'}</text>
  <text x="{x + 58}" y="{y + 31}" font-size="12" font-weight="800" fill="{SILVER if done else PERI}">{title}</text>
  <text x="{x + 58}" y="{y + 47}" font-size="10" fill="{CYAN if done else PERI}">{'UNLOCKED' if done else 'LOCKED'}</text>
  <text x="{x + 14}" y="{y + 78}" font-size="11" fill="{PERI}">{esc(desc)}</text>
  <rect x="{x + 14}" y="{y + 92}" width="{cw - 28}" height="6" rx="3" fill="{BG}"/>
  <rect x="{x + 14}" y="{y + 92}" width="{(cw - 28) * prog:.0f}" height="6" rx="3" fill="{MAGENTA if done else BLUE}"/>
  <text x="{x + cw - 14}" y="{y + 47}" font-size="10" fill="{PERI}" text-anchor="end">{val}/{goal}</text>
</g>""")
    got = sum(v >= g for _, _, v, g, _ in list_)
    inner = f"""
<text x="36" y="46" font-size="13" fill="{PERI}">&gt; achievements --list</text>
<text x="{w - 36}" y="46" font-size="13" font-weight="800" fill="{MAGENTA}" text-anchor="end">{got}/{len(list_)} UNLOCKED</text>
{''.join(cells)}
"""
    style = PARTICLE_CSS + """
.unlock { animation: unlock .5s cubic-bezier(.3,1.6,.6,1) both; transform-box: fill-box; transform-origin: center; }
@keyframes unlock { from { opacity: 0; transform: scale(.8); } to { opacity: 1; transform: none; } }
.locked { opacity: .55; }
"""
    write(OUT, "achievements.svg", svg(w, h, card(w, h, inner, n_particles=14), style))


# ───────────────────────────── WakaTime ─────────────────────────────
WAKATIME = "1e92967b-03d3-412f-a59b-94bdc37c5417"


def wakatime():
    try:
        data = json.loads(get(f"https://wakatime.com/api/v1/users/{WAKATIME}/stats/last_7_days", api=False))["data"]
    except Exception:
        data = {}
    langs = [l for l in data.get("languages", []) if l.get("total_seconds", 0) > 0][:6]
    w = 900
    h = 120 + max(1, len(langs)) * 30
    if langs:
        top = langs[0]["total_seconds"]
        rows = "".join(
            f'<g class="row" style="animation-delay:{0.3 + k * 0.15:.2f}s">'
            f'<text x="40" y="{116 + k * 30}" font-size="13" fill="{SILVER}">{esc(l["name"])}</text>'
            f'<rect x="200" y="{104 + k * 30}" width="480" height="14" rx="3" fill="{PANEL}" stroke="{LINE}"/>'
            f'<rect class="bar" x="200" y="{104 + k * 30}" width="{480 * l["total_seconds"] / top:.0f}" height="14" rx="3" '
            f'fill="{LANG_COLORS.get(l["name"], ICE)}" style="animation-delay:{0.3 + k * 0.15:.2f}s"/>'
            f'<text x="{w - 40}" y="{116 + k * 30}" font-size="12" fill="{PERI}" text-anchor="end">{esc(l["text"])} · {l["percent"]:.0f}%</text></g>'
            for k, l in enumerate(langs))
        total = esc(data.get("human_readable_total", ""))
        avg = esc(data.get("human_readable_daily_average", ""))
    else:
        rows = f'<text x="40" y="116" font-size="14" fill="{PERI}">no coding time logged this week<tspan class="cur" fill="{ICE}">_</tspan></text>'
        total, avg = "0 hrs", "—"
    inner = f"""
<text x="40" y="48" font-size="13" fill="{PERI}">&gt; wakatime --last-7-days</text>
<text x="{w - 40}" y="48" font-size="13" fill="{PERI}" text-anchor="end">total <tspan fill="{MAGENTA}" font-weight="800">{total}</tspan>   daily avg <tspan fill="{CYAN}" font-weight="800">{avg}</tspan></text>
<path d="M30 70H{w - 30}" stroke="{LINE}"/>
{rows}
"""
    style = PARTICLE_CSS + BLINK_CSS + """
.row { animation: in .4s ease-out both; }
@keyframes in { from { opacity: 0; } to { opacity: 1; } }
.bar { transform-box: fill-box; transform-origin: left; animation: grow .9s ease-out both; }
@keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
"""
    write(OUT, "wakatime.svg", svg(w, h, card(w, h, inner, n_particles=12), style))


# ───────────────────────────── daily quest ─────────────────────────────
QUESTS = [
    ("Refactor one function you were scared to touch.", "+150 EXP"),
    ("Delete more lines than you write today.", "+120 EXP"),
    ("Write the test before the fix.", "+200 EXP"),
    ("Close one browser tab. Just one.", "+50 EXP"),
    ("Read the error message. The whole thing.", "+100 EXP"),
    ("Ship something small, but ship it.", "+250 EXP"),
    ("Rename a variable called data.", "+80 EXP"),
    ("Drink water between two git pushes.", "+60 EXP"),
    ("Answer an open issue you've been ignoring.", "+180 EXP"),
    ("Leave the codebase cleaner than you found it.", "+150 EXP"),
    ("Commit with a message your future self will understand.", "+90 EXP"),
    ("Learn one new shortcut in your editor.", "+70 EXP"),
]


def daily_quest():
    quest, reward = random.choice(QUESTS)
    w, h = 900, 120
    inner = f"""
<rect x="30" y="30" width="118" height="22" rx="3" fill="{MAGENTA}"/>
<text x="40" y="45" font-size="12" font-weight="800" fill="{BG}">DAILY QUEST</text>
<text x="160" y="45" font-size="12" fill="{PERI}">{NOW:%Y-%m-%d} · resets in &lt;24h</text>
<text x="{w - 34}" y="45" font-size="13" font-weight="800" fill="{CYAN}" text-anchor="end">{reward}</text>
<text x="30" y="84" font-size="17" font-weight="700" fill="{SILVER}"><tspan fill="{ICE}">▸ </tspan>{esc(quest)}<tspan class="cur" fill="{ICE}">_</tspan></text>
"""
    write(OUT, "daily-quest.svg", svg(w, h, card(w, h, inner, n_particles=10), PARTICLE_CSS + BLINK_CSS))


os.makedirs(OUT, exist_ok=True)
hud()
for i, name in enumerate(PINNED):
    project(i, name)
activity()
achievements()
daily_quest()
wakatime()
