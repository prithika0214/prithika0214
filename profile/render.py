#!/usr/bin/env python3
"""Animated GitHub profile cards. One script -> profile/cards/*.svg
Env: GITHUB_TOKEN (live data), GITHUB_USER, STATIC=1 (final frame, no animation)."""
import os, io, re, json, math, base64, random, datetime as dt, urllib.request, urllib.error
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CARDS = ROOT / 'cards'; FONTS = ROOT / 'fonts'
STATIC = os.environ.get('STATIC') == '1'
ANIM = not STATIC

BG, BORDER, TEXT, MUTED = '#0F1012', '#26292E', '#F3EEE6', '#A29C94'
TAN, BUT, SAGE, BLUSH = '#FF8A3D', '#FFD45C', '#8FD694', '#FF9EB1'
HEAT = ['#1C1E22', '#2E4429', '#4C7A38', '#8FD694', '#FFD45C', '#FF8A3D']
INK = '#17130E'

# ───────────────────────── configuration (edit me) ─────────────────────────
CFG = dict(
    user=os.environ.get('GITHUB_USER', 'prithika0214'),
    name='Prithika C',
    roles=['AI & Data Science Student', 'Machine Learning Enthusiast',
           'LLM Fundamentals Explorer', 'Python Developer'],
    location='The Nilgiris, Tamil Nadu, India',
    college='Sri Ramakrishna Institute of Technology · AI & DS · 2025–2029',
    learning='Building an LLM from first principles + a custom ML library',
    status='open to ML internships',
    email='prithikamallika@gmail.com',
    linkedin='https://www.linkedin.com/in/prithika-chandru',
    # TODO: put your real handles / counts here. count=None -> labelled sample data.
    platforms=[
        dict(label='LeetCode', slug='leetcode', handle='your-handle', url='https://leetcode.com/u/your-handle', count=None, unit='problems solved', goal=300, color=TAN),
        dict(label='CodeChef', slug='codechef', handle='your-handle', url='https://www.codechef.com/users/your-handle', count=None, unit='problems solved', goal=200, color=BLUSH),
        dict(label='GeeksforGeeks', slug='geeksforgeeks', handle='your-handle', url='https://www.geeksforgeeks.org/user/your-handle', count=None, unit='problems solved', goal=300, color=SAGE),
        dict(label='HackerRank', slug='hackerrank', handle='your-handle', url='https://www.hackerrank.com/profile/your-handle', count=None, unit='badges & solves', goal=100, color=BUT),
    ],
    projects=[
        dict(repo='VERIDOC-2.0', color=TAN, lang='Python', chips=['python', 'OCR', 'ELA'],
             desc='AI document verification for Aadhaar, PAN and passports: OCR extraction, Verhoeff checksum, ELA forensics and risk scoring.'),
        dict(repo='DIABETES-PREDICTION-SYSTEM', color=BLUSH, lang='Python', chips=['python', 'scikitlearn', 'pandas', 'numpy'],
             desc='Machine learning system that predicts the likelihood of diabetes from patient health data for early risk identification.'),
        dict(repo='AIR-QUALITY-PREDICTION-SYSTEM', color=SAGE, lang='Python', chips=['python', 'scikitlearn', 'pandas', 'matplotlib'],
             desc='Estimates the Air Quality Index from pollutant levels and weather conditions using machine learning models.'),
        dict(repo='CONTINUOUS-MONITORING-FORSMART-INVENTORY-SYSTEM', color=BUT, lang='Python', chips=['docker', 'Compose', 'mysql'],
             desc='StockPulse: smart grocery inventory with stock management, low-stock alerts and demand prediction (IBM academic project).'),
    ],
    links=[
        ('Email', 'gmail', 'mailto:prithikamallika@gmail.com', '#EA4335'),
        ('LinkedIn', 'linkedin', 'https://www.linkedin.com/in/prithika-chandru', '#4C9AE6'),
        ('GitHub', 'github', 'https://github.com/prithika0214', TEXT),
        ('LeetCode', 'leetcode', 'https://leetcode.com/u/your-handle', '#FFA116'),
        ('CodeChef', 'codechef', 'https://www.codechef.com/users/your-handle', BUT),
        ('GeeksforGeeks', 'geeksforgeeks', 'https://www.geeksforgeeks.org/user/your-handle', '#2F8D46'),
        ('HackerRank', 'hackerrank', 'https://www.hackerrank.com/profile/your-handle', '#00EA64'),
    ],
    footer="Thanks for stopping by — let's build something that scales.",
)
ORBIT = ['python', 'numpy', 'pandas', 'scikitlearn', 'jupyter', 'docker', 'mysql', 'streamlit']
RINGS = [
    ('Languages & Foundations', TAN, ['python', 'c', 'cplusplus', 'mysql', 'sqlite', 'javascript', 'html5', 'git', 'github', 'linux', 'gnubash', 'postgresql']),
    ('Data & Machine Learning', BUT, ['numpy', 'pandas', 'scikitlearn', 'matplotlib', 'scipy', 'plotly', 'jupyter', 'tensorflow', 'pytorch', 'keras', 'kaggle', 'tableau']),
    ('Tools & Platforms', SAGE, ['streamlit', 'docker', 'githubactions', 'googlesheets', 'mongodb', 'googlecolab', 'flask', 'fastapi', 'anthropic', 'claude', 'huggingface', 'ibm']),
]
BRAND = dict(python='3776AB', c='A8B9CC', cplusplus='00599C', mysql='4479A1', sqlite='003B57', javascript='F7DF1E', html5='E34F26',
    git='F05032', github='181717', linux='FCC624', gnubash='4EAA25', postgresql='4169E1', numpy='4DABCF', pandas='150458',
    scikitlearn='F7931E', matplotlib='11557C', scipy='8CAAE6', plotly='3F4F75', jupyter='F37626', tensorflow='FF6F00',
    pytorch='EE4C2C', keras='D00000', kaggle='20BEFF', tableau='E97627', streamlit='FF4B4B', docker='2496ED',
    githubactions='2088FF', googlesheets='34A853', mongodb='47A248', googlecolab='F9AB00', flask='000000', fastapi='009688',
    anthropic='191919', claude='D97757', huggingface='FFD21E', ibm='052FAD', leetcode='FFA116', codechef='5B4638',
    geeksforgeeks='2F8D46', hackerrank='00EA64', gmail='EA4335', linkedin='0A66C2')

# ───────────────────────── helpers ─────────────────────────
def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
def n(v, d=1):
    s = f'{v:.{d}f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s
def fmt(v): return f'{int(v):,}'
def hex2rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def rgb2hex(c): return '#%02X%02X%02X' % tuple(max(0, min(255, int(x))) for x in c)
def shade(h, f): return rgb2hex([x * f for x in hex2rgb(h)])
def mix(a, b, t): return rgb2hex([x + (y - x) * t for x, y in zip(hex2rgb(a), hex2rgb(b))])
def lum(h): r, g, b = hex2rgb(h); return (0.299 * r + 0.587 * g + 0.114 * b) / 255
def brand(slug, on_dark=False):
    h = '#' + BRAND.get(slug, 'A29C94')
    if lum(h) > 0.72: h = shade(h, 0.62)           # darken very light brand colours
    if on_dark and lum(h) < 0.28: h = TEXT           # lift near-black brands on dark surfaces
    return h
def heat(i): return HEAT[max(0, min(5, i))]
def level(c, mx): return 0 if c <= 0 or mx <= 0 else max(1, min(5, math.ceil(c / mx * 5)))
def mon(d): return d.strftime('%b ') + str(d.day)
def mdy(d): return d.strftime('%b ') + f'{d.day}, {d.year}'

# ───────────────────────── fonts (hmtx metrics + subsetting) ─────────────────────────
FONT_KEYS = {('sans', 500): 'bricolage-grotesque-latin-500-normal', ('sans', 700): 'bricolage-grotesque-latin-700-normal',
             ('sans', 800): 'bricolage-grotesque-latin-800-normal', ('mono', 400): 'fragment-mono-latin-400-normal'}
PKG = {'sans': 'bricolage-grotesque', 'mono': 'fragment-mono'}
LOCAL_FALLBACK = {  # only used when the fontsource download is impossible (offline preview)
    ('sans', 500): ['/mnt/skills/examples/canvas-design/canvas-fonts/BricolageGrotesque-Regular.ttf'],
    ('sans', 700): ['/mnt/skills/examples/canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf'],
    ('sans', 800): ['/mnt/skills/examples/canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf'],
    ('mono', 400): ['/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf']}

def font_file(fam, w):
    p = FONTS / (FONT_KEYS[(fam, w)] + '.woff')
    if p.exists(): return p
    try:
        FONTS.mkdir(exist_ok=True)
        url = f'https://cdn.jsdelivr.net/npm/@fontsource/{PKG[fam]}/files/{FONT_KEYS[(fam, w)]}.woff'
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'profile-render'}), timeout=20) as r:
            p.write_bytes(r.read())
        return p
    except Exception:
        for q in LOCAL_FALLBACK[(fam, w)]:
            if Path(q).exists(): return Path(q)
    return None

class Metric:
    def __init__(self, fam, w):
        self.fam, self.w, self.path = fam, w, font_file(fam, w)
        self.ok = False
        if self.path:
            try:
                from fontTools.ttLib import TTFont
                self.f = TTFont(str(self.path)); self.cmap = self.f.getBestCmap(); self.hmtx = self.f['hmtx']
                self.upm = self.f['head'].unitsPerEm; self.ok = True
            except Exception: pass
    def width(self, text, size):
        if not self.ok: return len(text) * size * (0.6 if self.fam == 'mono' else 0.54)
        tot = 0
        for ch in text:
            g = self.cmap.get(ord(ch))
            tot += self.hmtx[g][0] if g else self.upm * 0.5
        return tot * size / self.upm
METRICS = {k: Metric(*k) for k in FONT_KEYS}
def tw(text, size, fam='sans', w=700): return METRICS[(fam, w)].width(text, size)
def mono_adv(size): return tw('0', size, 'mono', 400)

def wrap(text, size, maxw, fam='sans', w=500, maxlines=None):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if tw(t, size, fam, w) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    if maxlines and len(lines) > maxlines:
        lines = lines[:maxlines]; l = lines[-1]
        while tw(l + '…', size, fam, w) > maxw and ' ' in l: l = l.rsplit(' ', 1)[0]
        lines[-1] = l + '…'
    return lines

def subset_b64(fam, w, chars):
    m = METRICS[(fam, w)]
    if not m.ok: return None
    from fontTools import subset
    opt = subset.Options(); opt.flavor = 'woff'; opt.layout_features = ['kern']; opt.name_IDs = []; opt.notdef_outline = False
    f = subset.load_font(str(m.path), opt); s = subset.Subsetter(opt)
    s.populate(text=''.join(sorted(chars))); s.subset(f); f.flavor = 'woff'
    buf = io.BytesIO(); f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()

# ───────────────────────── icons (simple-icons path data in icons.json) ─────────────────────────
ICON_FILE = ROOT / 'icons.json'
ICONS = json.loads(ICON_FILE.read_text()) if ICON_FILE.exists() else {}
def icon_path(slug):
    if slug in ICONS: return ICONS[slug]
    p = None
    try:
        url = f'https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg'
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'profile-render'}), timeout=15) as r:
            m = re.search(r'\sd="([^"]+)"', r.read().decode()); p = m.group(1) if m else None
    except Exception: p = None
    if p: ICONS[slug] = p
    return p
def save_icons():
    if ICONS: ICON_FILE.write_text(json.dumps(ICONS, indent=0, sort_keys=True))
LABEL = dict(cplusplus='C++', gnubash='sh', githubactions='GA', googlesheets='GS', googlecolab='Co', scikitlearn='sk', huggingface='HF',
             postgresql='Pg', javascript='JS', fastapi='FA', tensorflow='TF', pytorch='Pt', linkedin='in', geeksforgeeks='GfG', hackerrank='HR',
             codechef='CC', leetcode='LC', mongodb='Mg', html5='H5', ibm='IBM', sqlite='SQ', matplotlib='Mpl')

# ───────────────────────── Card ─────────────────────────
class Card:
    def __init__(s, name, w, h):
        s.name, s.w, s.h = name, w, h
        s.d, s.c, s.b = [], [], []
        s.chars = defaultdict(set)
    def defs(s, x): s.d.append(x)
    def css(s, x): s.c.append(x)
    def anim(s, x):
        if ANIM: s.c.append(x)
    def add(s, x): s.b.append(x)
    def T(s, x, y, txt, size=16, fill=TEXT, fam='sans', w=700, anchor='start', extra='', op=None):
        s.chars[(fam, w)].update(str(txt))
        o = f' opacity="{op}"' if op is not None else ''
        return (f'<text x="{n(x)}" y="{n(y)}" class="{fam}" font-weight="{w}" font-size="{n(size)}" fill="{fill}" '
                f'text-anchor="{anchor}"{o} {extra}>{esc(txt)}</text>')
    def t(s, *a, **k): s.add(s.T(*a, **k))
    def logo(s, slug, x, y, size, color=None, label=None):
        """simple-icons logo centred on (x,y); monogram fallback if path unavailable."""
        color = color or brand(slug, True); p = icon_path(slug)
        if p: return f'<path transform="translate({n(x - size / 2)} {n(y - size / 2)}) scale({n(size / 24, 3)})" fill="{color}" d="{p}"/>'
        lab = label or LABEL.get(slug, slug[:2].capitalize()); fs = size * (0.5 if len(lab) < 3 else 0.38)
        return (f'<rect x="{n(x - size / 2)}" y="{n(y - size / 2)}" width="{n(size)}" height="{n(size)}" rx="{n(size * .22)}" fill="{color}"/>'
                + s.T(x, y + fs * 0.35, lab, fs, INK if lum(color) > 0.45 else TEXT, 'sans', 800, 'middle'))
    def save(s):
        faces = ''
        for (fam, w), ch in s.chars.items():
            b = subset_b64(fam, w, ch | set(' ?'))
            if b: faces += f"@font-face{{font-family:'{'BG' if fam == 'sans' else 'FM'}';font-weight:{w};src:url(data:font/woff;base64,{b}) format('woff')}}"
        base = (faces + ".sans{font-family:'BG','Segoe UI',Helvetica,Arial,sans-serif}"
                ".mono{font-family:'FM',ui-monospace,Menlo,Consolas,monospace}"
                + ('*{animation:none!important}' if STATIC else '')
                + '@media (prefers-reduced-motion:reduce){*{animation:none!important}.live{display:none}.stl{display:inline!important}}')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{esc(s.name)}">'
               f'<defs>{"".join(s.d)}</defs><style>{base}{"".join(s.c)}</style>'
               f'<rect x=".5" y=".5" width="{s.w - 1}" height="{s.h - 1}" rx="18" fill="{BG}" stroke="{BORDER}"/>'
               f'{"".join(s.b)}</svg>')
        CARDS.mkdir(parents=True, exist_ok=True)
        (CARDS / f'{s.name}.svg').write_text(svg, encoding='utf-8')
        print(f'  {s.name}.svg  {len(svg) // 1024} KB')

def kf(name, pts, body_fn):
    """keyframes from [(pct, ...)] where body_fn(pt)->css declarations."""
    return '@keyframes %s{%s}' % (name, ''.join(f'{p[0]:.2f}%{{{body_fn(p)}}}' for p in pts))

# ───────────────────────── data ─────────────────────────
GQL = 'https://api.github.com/graphql'
def gql(q, v=None):
    tok = os.environ.get('GITHUB_TOKEN')
    if not tok: raise RuntimeError('no token')
    req = urllib.request.Request(GQL, json.dumps({'query': q, 'variables': v or {}}).encode(),
                                 {'Authorization': f'bearer {tok}', 'User-Agent': 'profile-render', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r: out = json.load(r)
    if 'errors' in out and not out.get('data'): raise RuntimeError(out['errors'])
    return out['data']

Q_MAIN = '''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){name createdAt avatarUrl
 followers{totalCount} pullRequests{totalCount} issues{totalCount}
 repositoriesContributedTo(first:1,contributionTypes:[COMMIT,PULL_REQUEST,ISSUE]){totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{stargazerCount languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'''

def sample_data():
    rnd = random.Random(7); today = dt.date.today()
    sun = today - dt.timedelta(days=(today.weekday() + 1) % 7); first = sun - dt.timedelta(weeks=52)
    weeks = []
    for w in range(53):
        col = []
        for d in range(7):
            day = first + dt.timedelta(days=w * 7 + d)
            if day > today: break
            base = 0 if rnd.random() < 0.38 else rnd.randint(1, 4)
            if 14 < w < 30 or w > 40: base = base * 2 + rnd.randint(0, 3) if rnd.random() < .7 else 0
            if d in (0, 6): base = base // 2
            col.append(dict(date=day, count=base))
        weeks.append(col)
    return dict(sample=True, name=CFG['name'], login=CFG['user'], followers=24, stars=18, repos=14, commits=612, prs=19, issues=6,
                contributed=5, years=1, weeks=weeks, avatar=None,
                langs=[('Python', 520000), ('Jupyter Notebook', 310000), ('JavaScript', 90000), ('C++', 62000), ('HTML', 41000), ('CSS', 26000)],
                ach=[('Pull Shark', 2), ('Quickdraw', 1), ('YOLO', 1), ('Starstruck', 1)], ach_sample=True)

def http(url, binary=False):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 profile-render'})
    with urllib.request.urlopen(req, timeout=25) as r: b = r.read()
    return b if binary else b.decode('utf-8', 'replace')

def load_data():
    D = sample_data(); u = CFG['user']
    try:
        now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None, microsecond=0)
        d = gql(Q_MAIN, dict(login=u, **{'from': (now - dt.timedelta(days=364)).isoformat() + 'Z', 'to': now.isoformat() + 'Z'}))['user']
        weeks = [[dict(date=dt.date.fromisoformat(x['date']), count=x['contributionCount']) for x in w['contributionDays']]
                 for w in d['contributionsCollection']['contributionCalendar']['weeks']]
        created = dt.datetime.fromisoformat(d['createdAt'].replace('Z', '')); years = max(1, round((now - created).days / 365))
        commits = 0                                  # lifetime commits = sum of per-year collections
        aliases = ''.join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{min(y + 1, now.year + 1)}-01-01T00:00:00Z"){{totalCommitContributions}} '
                          for y in range(created.year, now.year + 1))
        try:
            yr = gql('query($l:String!){user(login:$l){' + aliases + '}}', dict(l=u))['user']
            commits = sum(v['totalCommitContributions'] for v in yr.values())
        except Exception: commits = sum(x['count'] for w in weeks for x in w)
        langs = defaultdict(int); stars = 0
        for r in d['repositories']['nodes']:
            stars += r['stargazerCount']
            for e in r['languages']['edges']: langs[e['node']['name']] += e['size']
        D.update(sample=False, name=d.get('name') or CFG['name'], login=u, followers=d['followers']['totalCount'], stars=stars,
                 repos=d['repositories']['totalCount'], commits=commits, prs=d['pullRequests']['totalCount'], issues=d['issues']['totalCount'],
                 contributed=d['repositoriesContributedTo']['totalCount'], years=years, weeks=weeks,
                 langs=sorted(langs.items(), key=lambda kv: -kv[1]) or D['langs'], avatar_url=d['avatarUrl'])
        print('  live GitHub data loaded')
    except Exception as e:
        print('  ! using SAMPLE data (', str(e)[:80], ')')
    try:                                              # achievements + tiers (HTML scrape)
        html = http(f'https://github.com/{u}?tab=achievements'); found = []
        for m in re.finditer(r'alt="Achievement: ([^"]+)"(.*?)(?=alt="Achievement:|</main>|$)', html, re.S):
            t = re.search(r'achievement-tier-label[^>]*>\s*x(\d+)', m.group(2)); found.append((m.group(1).strip(), int(t.group(1)) if t else 1))
        seen = {}; [seen.setdefault(a, t) for a, t in found]
        if seen: D['ach'] = list(seen.items()); D['ach_sample'] = False
    except Exception: pass
    try: D['avatar'] = http(D.get('avatar_url') or f'https://avatars.githubusercontent.com/{u}?s=240', True)
    except Exception: D['avatar'] = None
    return D

def derived(D):
    days = [x for w in D['weeks'] for x in w]; D['days'] = days
    D['total'] = sum(x['count'] for x in days); D['maxc'] = max([x['count'] for x in days] + [1])
    today = dt.date.today(); cur = best = run = 0; best_end = None; cur_start = None; best_start = None; rs = None
    for x in days:
        if x['count'] > 0:
            if run == 0: rs = x['date']
            run += 1
            if run > best: best, best_start, best_end = run, rs, x['date']
        else: run = 0
    run = 0; cs = None; last = days[-1]
    seq = days[:-1] if (last['date'] == today and last['count'] == 0) else days
    for x in reversed(seq):
        if x['count'] > 0: run += 1; cs = x['date']
        else: break
    D['cur'], D['cur_start'], D['best'], D['best_start'], D['best_end'] = run, cs, best, best_start, best_end
    D['cur_end'] = seq[-1]['date'] if run else None
    def sat(v, k): return min(1, math.log(1 + v) / math.log(1 + k))
    sc = 25 * sat(D['commits'], 1000) + 15 * sat(D['prs'], 100) + 10 * sat(D['issues'], 50) + 20 * sat(D['stars'], 200) \
        + 15 * sat(D['followers'], 200) + 10 * sat(D['repos'], 40) + 5 * sat(D['years'], 5)
    D['score'] = sc; D['rank'] = 'S' if sc >= 90 else 'A+' if sc >= 75 else 'A' if sc >= 60 else 'A-' if sc >= 45 else 'B+' if sc >= 30 else 'B'
    return D

def avatar_image(D):
    from PIL import Image, ImageDraw
    try: im = Image.open(io.BytesIO(D['avatar'])).convert('RGB')
    except Exception:                                # clearly generic placeholder avatar
        im = Image.new('RGB', (200, 200), '#2a2d33'); dr = ImageDraw.Draw(im)
        for i in range(200): dr.line([(0, i), (200, i)], fill=mix('#FF8A3D', '#FFD45C', i / 200))
        dr.ellipse((70, 40, 130, 100), fill='#17130E'); dr.ellipse((35, 110, 165, 260), fill='#17130E')
    im = im.resize((200, 200)); small = im.resize((24, 24), Image.BILINEAR)
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=82)
    return base64.b64encode(buf.getvalue()).decode(), small

# ───────────────────────── 1. header ─────────────────────────
GLYPH = dict(
    pin='M12 2a7 7 0 00-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 00-7-7zm0 9.5a2.5 2.5 0 110-5 2.5 2.5 0 010 5z',
    cap='M12 3L1 9l11 6 9-4.9V17h2V9L12 3zM5 13.2v4L12 21l7-3.8v-4L12 17l-7-3.8z',
    book='M4 4h7a2 2 0 012 2v14a2 2 0 00-2-2H4V4zm16 0h-7a2 2 0 00-2 2v14a2 2 0 012-2h7V4z',
    flame='M12 2c.6 3-1.4 4.6-2.6 6.6C8.2 10.7 9 12 10 12.4 8.3 12.6 6.5 11 6.2 8.8 4.6 10.6 4 12.6 4 14.5a8 8 0 0016 0c0-4.8-3.600-7.600-5.200-9.800-.5 1.200-.9 2-1.800 2.800C13.500 6 13.200 3.800 12 2z')

def card_header(D):
    c = Card('header', 1280, 540); cx, cy = 250, 272; ph, small = avatar_image(D)
    c.defs(f'<linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{TAN}"/><stop offset=".5" stop-color="{BUT}"/><stop offset="1" stop-color="{SAGE}"/></linearGradient>')
    c.defs(f'<clipPath id="av"><circle cx="{cx}" cy="{cy}" r="100"/></clipPath>')
    c.defs('<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    # halo of 52 radial bars = weekly contributions
    wk = [sum(x['count'] for x in w) for w in D['weeks']][-52:]; wk = [0] * (52 - len(wk)) + wk; mx = max(wk) or 1
    for i, v in enumerate(wk):
        a = 2 * math.pi * i / 52 - math.pi / 2; r0, r1 = 120, 120 + 6 + 36 * v / mx
        c.add(f'<line class="hb" style="animation-delay:{n(i * .07, 2)}s" x1="{n(cx + r0 * math.cos(a))}" y1="{n(cy + r0 * math.sin(a))}" '
              f'x2="{n(cx + r1 * math.cos(a))}" y2="{n(cy + r1 * math.sin(a))}" stroke="{heat(level(v, mx))}" stroke-width="5" stroke-linecap="round"/>')
    c.anim('.hb{animation:hb 3.4s ease-in-out infinite}@keyframes hb{0%,100%{opacity:.55}50%{opacity:1}}')
    # spinning gradient ring
    c.add(f'<circle class="spin" cx="{cx}" cy="{cy}" r="110" fill="none" stroke="url(#rg)" stroke-width="4" stroke-dasharray="520 172" stroke-linecap="round"/>')
    c.add(f'<circle cx="{cx}" cy="{cy}" r="110" fill="none" stroke="{BORDER}" stroke-width="1"/>')
    c.anim('.spin{transform-box:fill-box;transform-origin:center;animation:spin 7s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}')
    # avatar: photo + 24x24 tile mosaic (~450 tiles) that assembles, cross-fades, scans, scatters
    c.add(f'<circle cx="{cx}" cy="{cy}" r="100" fill="#1C1E22"/>')
    c.add(f'<image class="photo" href="data:image/jpeg;base64,{ph}" x="{cx - 100}" y="{cy - 100}" width="200" height="200" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
    N = 24; ts = 200 / N; rnd = random.Random(3); tiles = []; ntile = 0
    for i in range(N):
        for j in range(N):
            x = cx - 100 + (i + .5) * ts; y = cy - 100 + (j + .5) * ts; dist = math.hypot(x - cx, y - cy)
            if dist > 100: continue
            ntile += 1; ang = rnd.uniform(0, 6.283); far = rnd.uniform(220, 420); dly = dist / 100 * 2.4 + rnd.uniform(0, .5)
            col = rgb2hex(small.getpixel((i, j)))
            tiles.append(f'<rect class="tile" x="{n(x - ts / 2 - .15, 2)}" y="{n(y - ts / 2 - .15, 2)}" width="{n(ts + .3, 2)}" height="{n(ts + .3, 2)}" fill="{col}" '
                         f'style="--dx:{n(far * math.cos(ang))}px;--dy:{n(far * math.sin(ang))}px;--r:{n(rnd.uniform(-200, 200), 0)}deg;animation-delay:-{n(14 - dly, 2)}s"/>')
    c.add(f'<g clip-path="url(#av)">{"".join(tiles)}</g>')
    c.add(f'<g clip-path="url(#av)"><rect class="scanr" x="{cx - 100}" y="{cy - 100}" width="46" height="200" fill="url(#scan)"/></g>')
    c.anim('.photo{animation:photo 14s ease-in-out infinite}'
           '@keyframes photo{0%,28%{opacity:0}40%{opacity:1}66%{opacity:1}74%,100%{opacity:0}}'
           '.tile{opacity:0;animation:tile 14s cubic-bezier(.22,.9,.3,1) infinite;transform-box:fill-box;transform-origin:center}'
           '@keyframes tile{0%{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}4%{opacity:1}22%{transform:none;opacity:1}34%{transform:none;opacity:1}'
           '40%{transform:none;opacity:0}66%{transform:none;opacity:0}68%{transform:none;opacity:1}74%{transform:none;opacity:1}'
           '92%{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}100%{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}}'
           '.scanr{opacity:0;animation:scan 14s linear infinite}'
           '@keyframes scan{0%,40%{transform:translateX(-60px);opacity:0}42%{opacity:1}54%{transform:translateX(230px);opacity:1}56%,100%{transform:translateX(230px);opacity:0}}')
    # orbit of 8 logos on a dashed circle
    c.add(f'<circle cx="{cx}" cy="{cy}" r="190" fill="none" stroke="{MUTED}" stroke-opacity=".35" stroke-dasharray="3 8" stroke-linecap="round"/>')
    orb = []
    for i, slug in enumerate(ORBIT):
        a = math.radians(22.5 + 45 * i); x, y = cx + 190 * math.cos(a), cy + 190 * math.sin(a)
        orb.append(f'<g transform="translate({n(x)} {n(y)})"><g class="ctr"><circle r="23" fill="#17191C" stroke="{BORDER}"/>{c.logo(slug, 0, 0, 24)}</g></g>')
    c.add(f'<g class="orb">{"".join(orb)}</g>')
    c.anim(f'.orb{{transform-origin:{cx}px {cy}px;animation:orb 40s linear infinite}}@keyframes orb{{to{{transform:rotate(360deg)}}}}'
           '.ctr{transform-box:fill-box;transform-origin:center;animation:ctr 40s linear infinite}@keyframes ctr{to{transform:rotate(-360deg)}}')
    # status bubble
    st = CFG['status']; sw = tw(st, 15, 'sans', 700) + 44
    c.add(f'<g class="float"><rect x="{n(cx - sw / 2)}" y="496" width="{n(sw)}" height="30" rx="15" fill="#17191C" stroke="{BORDER}"/>'
          f'<circle cx="{n(cx - sw / 2 + 16)}" cy="511" r="5" fill="{SAGE}" class="pulse"/>' + c.T(cx - sw / 2 + 28, 516.5, st, 15, TEXT, 'sans', 700) + '</g>')
    c.anim('.float{animation:fl 4s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-4px)}}'
           '.pulse{transform-box:fill-box;transform-origin:center;animation:pl 1.8s ease-in-out infinite}@keyframes pl{50%{transform:scale(1.5);opacity:.5}}')
    # right column
    x0 = 560
    c.add(c.T(x0, 110, '~/github', 21, TAN, 'mono', 400) + c.T(x0 + mono_adv(21) * 8 + 8, 110, '$ whoami', 21, MUTED, 'mono', 400))
    c.t(x0 - 3, 192, CFG['name'], 70, TEXT, 'sans', 800)
    # typewriter roles
    ty = 252; adv = mono_adv(28); px = x0 + adv * 2
    c.t(x0, ty, '>', 28, TAN, 'mono', 400)
    c.defs(f'<clipPath id="twc"><rect x="{px - 4}" y="{ty - 34}" width="{1236 - px}" height="50"/></clipPath>')
    roles = CFG['roles']; K = len(roles); slot = 100 / K
    for k, role in enumerate(roles):
        L = len(role); W = L * adv; s0, e0 = k * slot, (k + 1) * slot
        if ANIM:
            ty_pct = min(slot * .45, L * .42); a = s0 + .6; b = a + ty_pct
            ops = f'0%{{opacity:0}}' + (f'{s0:.2f}%{{opacity:0}}' if s0 > 0 else '') + f'{s0 + .5:.2f}%{{opacity:1}}{e0 - 1.2:.2f}%{{opacity:1}}{e0:.2f}%{{opacity:0}}100%{{opacity:0}}'
            if s0 == 0: ops = f'0%{{opacity:1}}{e0 - 1.2:.2f}%{{opacity:1}}{e0:.2f}%{{opacity:0}}100%{{opacity:0}}'
            mv = f'0%,{a:.2f}%{{transform:translateX(0);animation-timing-function:steps({L},end)}}{b:.2f}%,100%{{transform:translateX({n(W)}px)}}'
            c.css(f'@keyframes ro{k}{{{ops}}}@keyframes mv{k}{{{mv}}}.ro{k}{{animation:ro{k} 20s linear infinite;opacity:{1 if k == 0 else 0}}}.mv{k}{{animation:mv{k} 20s linear infinite}}')
            grp = (f'<g class="ro{k}">' + c.T(px, ty, role, 28, TEXT, 'mono', 400) +
                   f'<rect class="mv{k}" x="{n(px)}" y="{ty - 27}" width="{n(W + 6)}" height="38" fill="{BG}"/>'
                   f'<g class="mv{k}"><rect class="blink" x="{n(px)}" y="{ty - 25}" width="{n(adv * .62)}" height="32" fill="{TAN}"/></g></g>')
        else:
            grp = (c.T(px, ty, role, 28, TEXT, 'mono', 400) + f'<rect x="{n(px + W)}" y="{ty - 25}" width="{n(adv * .62)}" height="32" fill="{TAN}"/>') if k == 0 else ''
        c.add(f'<g clip-path="url(#twc)">{grp}</g>')
    c.anim('.blink{animation:bk 1s steps(1) infinite}@keyframes bk{50%{opacity:0}}')
    rows = [('pin', CFG['location'], TAN), ('cap', CFG['college'], BUT), ('book', CFG['learning'], SAGE)]
    for i, (g, txt, col) in enumerate(rows):
        y = 318 + i * 42
        c.add(f'<path transform="translate({x0} {y - 19}) scale(1.05)" d="{GLYPH[g]}" fill="{col}"/>' + c.T(x0 + 36, y, txt, 21, TEXT, 'sans', 500))
    stats = [('followers', D['followers'], TAN), ('stars', D['stars'], BUT), ('repos', D['repos'], SAGE), ('contributions / yr', D['total'], BLUSH)]
    sx = x0
    for lab, v, col in stats:
        c.t(sx, 474, fmt(v), 42, col, 'sans', 800); c.t(sx, 502, lab, 15, MUTED, 'mono', 400)
        sx += max(tw(fmt(v), 42, 'sans', 800), tw(lab, 15, 'mono', 400)) + 56
    if D['sample']: c.t(1252, 30, 'SAMPLE DATA', 12, MUTED, 'mono', 400, 'end')
    c.save()

# ───────────────────────── 2. about (chat) ─────────────────────────
CHAT = [
    ('Hey! Who are you?', "I'm Prithika, a B.Tech AI & Data Science student at Sri Ramakrishna Institute of Technology, Coimbatore."),
    ('What are you building right now?', 'An LLM from first principles, plus a custom machine learning library written from scratch.'),
    ('Any real-world experience?', 'I interned as a Machine Learning Intern at App Innovation Technologies: preprocessing, training and evaluation.'),
    ('Which project are you proudest of?', 'VeriDoc 2.0 for SIH 2026: OCR, Verhoeff checksums, ELA forensics and risk scoring for Aadhaar, PAN and passports.'),
    ("What's your stack?", 'Python, C and C++, NumPy, Pandas, Scikit-learn, Matplotlib, Streamlit, MySQL and Docker.'),
    ('Where are you from?', 'The Nilgiris, Tamil Nadu. Hills, tea gardens and a lot of fog.'),
    ('What do you do beyond code?', 'Sketching, calligraphy, badminton, basketball and a little cooking.'),
    ('Are you open to opportunities?', "Yes! I'm looking for ML and data science internships. Let's talk."),
]
def card_about(D):
    ph, _ = avatar_image(D); bw = 600; lh = 27; gap = 16; top = 118
    msgs = []
    for i, (q, a) in enumerate(CHAT[:4]): msgs += [(q, True), (a, False)]
    y = top; lay = []
    for txt, isq in msgs:
        ls = wrap(txt, 20, bw - 44); h = len(ls) * lh + 26; lay.append((y, h, ls, isq, txt)); y += h + gap
    H = int(y + 22); c = Card('about', 1280, H)
    c.defs(f'<clipPath id="mini"><circle cx="76" cy="52" r="24"/></clipPath>')
    c.add(f'<rect x="1" y="1" width="1278" height="86" rx="18" fill="#15171A"/><rect x="1" y="60" width="1278" height="27" fill="#15171A"/><line x1="1" x2="1279" y1="87" y2="87" stroke="{BORDER}"/>')
    c.add(f'<image href="data:image/jpeg;base64,{ph}" x="52" y="28" width="48" height="48" clip-path="url(#mini)" preserveAspectRatio="xMidYMid slice"/>')
    c.add(f'<circle cx="76" cy="52" r="25" fill="none" stroke="{TAN}" stroke-width="2"/><circle class="pulse" cx="98" cy="73" r="6" fill="{SAGE}" stroke="#15171A" stroke-width="3"/>')
    c.t(118, 48, CFG['name'], 22, TEXT, 'sans', 800); c.t(118, 72, 'online · usually replies in a commit', 14, MUTED, 'mono', 400)
    c.anim('.pulse{transform-box:fill-box;transform-origin:center;animation:pl 1.8s ease-in-out infinite}@keyframes pl{50%{transform:scale(1.35);opacity:.6}}'
           '.dt{animation:bn 1s ease-in-out infinite}@keyframes bn{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-6px)}}')
    T = 22.0; step = 2.4; t0 = .6
    def pc(sec): return sec / T * 100
    for i, (yy, h, ls, isq, txt) in enumerate(lay):
        x = 40 if isq else 1280 - 40 - bw; w = max(tw(l, 20, 'sans', 500) for l in ls) + 44
        x = 40 if isq else 1240 - w; ts = t0 + i * step; te = ts + .95
        fill, tc = (BORDER, TEXT) if isq else (TAN, INK)
        dots = ''.join(f'<circle class="dt" style="animation-delay:{j * .16}s" cx="{(x if isq else 1240 - 76) + 24 + j * 14}" cy="{yy + 22}" r="4.5" fill="{MUTED if isq else INK}"/>' for j in range(3))
        bub = (f'<rect x="{n(x)}" y="{yy}" width="{n(w)}" height="{h}" rx="20" fill="{fill}"/>'
               + ''.join(c.T(x + 22, yy + 33 + k * lh - 4, l, 20, tc, 'sans', 500) for k, l in enumerate(ls)))
        c.anim(f'@keyframes b{i}{{0%,{pc(te):.2f}%{{opacity:0;transform:translateY(10px)}}{pc(te) + 1.4:.2f}%{{opacity:1;transform:none}}95%{{opacity:1;transform:none}}100%{{opacity:0}}}}'
               f'@keyframes d{i}{{0%,{pc(ts):.2f}%{{opacity:0}}{pc(ts) + .6:.2f}%{{opacity:1}}{pc(te) - .2:.2f}%{{opacity:1}}{pc(te):.2f}%,100%{{opacity:0}}}}'
               f'.b{i}{{animation:b{i} {T}s ease-out infinite}}.d{i}{{opacity:0;animation:d{i} {T}s linear infinite}}')
        if ANIM:
            c.add(f'<g class="d{i}"><rect x="{n(x if isq else 1240 - 76)}" y="{yy}" width="76" height="44" rx="22" fill="{fill if isq else "#3a2a1c"}"/>{dots}</g>')
        c.add(f'<g class="b{i}">{bub}</g>')
    c.save()

# ───────────────────────── 3. tech stack (3D rings) ─────────────────────────
def card_tech(D):
    W, H = 1280, 640; c = Card('tech', W, H); cx, cy = 640, 352
    c.defs('<radialGradient id="ball" cx=".35" cy=".28" r=".8"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#F0E8DB"/><stop offset="1" stop-color="#B7AD9E"/></radialGradient>'
           '<radialGradient id="rim" cx=".5" cy=".5" r=".5"><stop offset=".7" stop-color="#4a3d2c" stop-opacity="0"/><stop offset="1" stop-color="#4a3d2c" stop-opacity=".5"/></radialGradient>'
           '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.2"/></filter>')
    c.t(40, 58, 'Tech Stack', 30, TEXT, 'sans', 800); c.t(40, 84, f'{sum(len(r[2]) for r in RINGS)} tools · 3 rings · alternating orbits', 14, MUTED, 'mono', 400)
    c.t(cx, cy + 12, '36', 74, BORDER, 'sans', 800, 'middle'); c.t(cx, cy + 40, 'TOOLS', 14, MUTED, 'mono', 400, 'middle', op=.7)
    geo = [(250, 66, -5, 1, 28), (405, 108, 4, -1, 38), (560, 150, -3, 1, 48)]; titles = []
    for i, (title, col, slugs) in enumerate(RINGS):
        rx, ry, rot, _, _ = geo[i]
        c.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-opacity=".28" stroke-dasharray="2 7" transform="rotate({rot} {cx} {cy})"/>')
        titles.append(c.T(cx, cy - ry - 54, title.upper(), 13, col, 'mono', 400, 'middle', extra=f'letter-spacing="2" stroke="{BG}" stroke-width="5" paint-order="stroke"'))
    # glossy 3D ball per tool, defined once
    k = 0; ids = []
    for ri, (_, _, slugs) in enumerate(RINGS):
        for s_ in slugs:
            lab = LABEL.get(s_, s_[:2].capitalize())
            c.defs(f'<g id="t{k}"><ellipse cx="0" cy="31" rx="19" ry="5" fill="#000" opacity=".5" filter="url(#blur)"/><circle r="28" fill="url(#ball)"/>'
                   f'{c.logo(s_, 0, 1, 30, brand(s_), lab)}<circle r="28" fill="url(#rim)"/><ellipse cx="-9" cy="-14" rx="10" ry="5.5" fill="#fff" opacity=".85" transform="rotate(-32 -9 -14)"/></g>')
            ids.append((ri, k)); k += 1
    def place(ri, j, u):
        rx, ry, rot, d, per = geo[ri]; m = len(RINGS[ri][2]); th = 2 * math.pi * j / m + d * 2 * math.pi * u
        x, y, z = rx * math.cos(th), ry * math.sin(th), math.sin(th); r = math.radians(rot)
        X, Y = cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)
        depth = (z + 1) / 2; back = max(0, min(1, .5 - z * 2))
        return X, Y, .7 + .42 * depth, .55 + .45 * depth, back
    def layers(static):
        B, F = [], []
        for ri, kid in ids:
            j = sum(1 for r2, k2 in ids if r2 == ri and k2 < kid); per = geo[ri][4]; NS = 36
            for layer, out in (('b', B), ('f', F)):
                if static:
                    X, Y, s_, o, bk = place(ri, j, 0); op = o * (bk if layer == 'b' else 1 - bk)
                    if op > .01: out.append(f'<g transform="translate({n(X)} {n(Y)}) scale({n(s_, 3)})" opacity="{n(op, 2)}"><use href="#t{kid}"/></g>')
                else:
                    pts = [place(ri, j, i / NS) for i in range(NS + 1)]
                    tr = ';'.join(f'{n(p[0])},{n(p[1])}' for p in pts); sc = ';'.join(n(p[2], 3) for p in pts)
                    op = ';'.join(n(p[3] * (p[4] if layer == 'b' else 1 - p[4]), 2) for p in pts)
                    out.append(f'<g><animateTransform attributeName="transform" type="translate" values="{tr}" dur="{per}s" repeatCount="indefinite"/>'
                               f'<g><animateTransform attributeName="transform" type="scale" values="{sc}" dur="{per}s" repeatCount="indefinite"/>'
                               f'<animate attributeName="opacity" values="{op}" dur="{per}s" repeatCount="indefinite"/><use href="#t{kid}"/></g></g>')
        return ''.join(B), ''.join(F)
    sb, sf = layers(True)
    if ANIM:
        ab, af = layers(False)
        c.css('.stl{display:none}')
        c.add(f'<g class="live">{ab}</g><g class="stl">{sb}</g>')
        c.add(f'<g class="live">{af}</g><g class="stl">{sf}</g>')
    else:
        c.add(sb); c.add(sf)
    c.add(''.join(titles)); c.save()

# ───────────────────────── 4a. GitHub stats (isometric bars + rank coin) ─────────────────────────
def iso(x, y, z, ox, oy): return ox + (x - y) * .866, oy + (x + y) * .5 - z

def card_stats(D):
    c = Card('stats', 630, 440); ox, oy = 118, 238; pitch, bw = 50, 28
    c.t(32, 50, 'GitHub Stats', 26, TEXT, 'sans', 800); c.t(32, 74, f'@{D["login"]}' + (' · sample' if D['sample'] else ''), 13, MUTED, 'mono', 400)
    M = [('commits', D['commits'], TAN), ('PRs', D['prs'], BUT), ('issues', D['issues'], SAGE), ('stars', D['stars'], BLUSH),
         ('followers', D['followers'], TAN), ('repos', D['repos'], BUT)]
    top = math.log10(1 + max(v for _, v, _ in M)) or 1
    # isometric floor
    fl = [iso(-14, -14, 0, ox, oy), iso(pitch * 6 + 10, -14, 0, ox, oy), iso(pitch * 6 + 10, bw + 24, 0, ox, oy), iso(-14, bw + 24, 0, ox, oy)]
    c.add('<polygon points="%s" fill="#15171A" stroke="%s"/>' % (' '.join(f'{n(a)},{n(b)}' for a, b in fl), BORDER))
    for i, (lab, v, col) in enumerate(M):
        h = 20 + 100 * math.log10(1 + v) / top; x0 = i * pitch
        P = lambda x, y, z: iso(x0 + x, y, z, ox, oy)
        pts = lambda L: ' '.join(f'{n(a)},{n(b)}' for a, b in L)
        left = [P(0, bw, 0), P(bw, bw, 0), P(bw, bw, h), P(0, bw, h)]; right = [P(bw, 0, 0), P(bw, bw, 0), P(bw, bw, h), P(bw, 0, h)]
        topf = [P(0, 0, h), P(bw, 0, h), P(bw, bw, h), P(0, bw, h)]
        bx, by = P(bw, bw, 0); dl = i * .18
        c.add(f'<g style="animation-delay:{dl}s" class="grow" transform-origin="0 0"><g class="gs" style="transform-origin:{n(bx)}px {n(by)}px;animation-delay:-{n(10 - dl, 2)}s">'
              f'<polygon points="{pts(left)}" fill="{shade(col, .72)}"/><polygon points="{pts(right)}" fill="{shade(col, .5)}"/></g>'
              f'<g class="gt" style="--h:{n(h)}px;animation-delay:-{n(10 - dl, 2)}s"><polygon points="{pts(topf)}" fill="{col}"/></g></g>')
        tx, ty = P(bw / 2, bw / 2, h)
        c.add(f'<g class="gp" style="animation-delay:-{n(10 - dl, 2)}s">' + c.T(tx, ty - 11, fmt(v), 15, TEXT, 'mono', 400, 'middle') + '</g>')
        lx, ly = P(bw, bw, 0); c.t(lx - 8, ly + 18, lab, 11, MUTED, 'mono', 400, 'middle')
    c.anim('.gs{animation:gs 10s cubic-bezier(.2,.8,.2,1) infinite}@keyframes gs{0%{transform:scaleY(0)}14%,86%{transform:scaleY(1)}96%,100%{transform:scaleY(0)}}'
           '.gt{animation:gt 10s cubic-bezier(.2,.8,.2,1) infinite}@keyframes gt{0%{transform:translateY(var(--h))}14%,86%{transform:none}96%,100%{transform:translateY(var(--h))}}'
           '.gp{animation:gp 10s ease-out infinite}@keyframes gp{0%,12%{opacity:0;transform:translateY(8px)}20%{opacity:1;transform:translateY(-3px)}24%,86%{opacity:1;transform:none}94%,100%{opacity:0}}')
    # gold rank coin
    kx, ky, r = 520, 238, 62
    c.defs('<radialGradient id="gold" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#FFF3B0"/><stop offset=".45" stop-color="#FFD45C"/><stop offset="1" stop-color="#B8791A"/></radialGradient>'
           '<linearGradient id="goldE" x1="0" x2="1"><stop offset="0" stop-color="#8a5a10"/><stop offset=".5" stop-color="#e0a93a"/><stop offset="1" stop-color="#7a4d08"/></linearGradient>')
    c.add(f'<ellipse cx="{kx}" cy="{ky + r + 18}" rx="{r * .8}" ry="9" fill="#000" opacity=".45"/>')
    c.add(f'<g class="cf"><circle cx="{kx}" cy="{ky + 9}" r="{r}" fill="url(#goldE)"/><circle cx="{kx}" cy="{ky}" r="{r}" fill="url(#gold)" stroke="#8a5a10" stroke-width="2"/>'
          f'<circle cx="{kx}" cy="{ky}" r="{r - 9}" fill="none" stroke="#B8791A" stroke-width="2" stroke-dasharray="3 4"/>'
          + c.T(kx, ky - 26, 'RANK', 11, '#7a4d08', 'mono', 400, 'middle') + c.T(kx, ky + 26, D['rank'], 66 if len(D['rank']) < 2 else 54, '#5a3708', 'sans', 800, 'middle') + '</g>')
    c.add(f'<g class="cb" style="opacity:0"><circle cx="{kx}" cy="{ky + 9}" r="{r}" fill="url(#goldE)"/><circle cx="{kx}" cy="{ky}" r="{r}" fill="url(#gold)" stroke="#8a5a10" stroke-width="2"/>'
          + c.T(kx, ky - 22, 'SCORE', 11, '#7a4d08', 'mono', 400, 'middle') + c.T(kx, ky + 12, n(D['score'], 1), 38, '#5a3708', 'sans', 800, 'middle') + c.T(kx, ky + 34, 'of 100', 12, '#7a4d08', 'mono', 400, 'middle') + '</g>')
    c.anim(f'.cf,.cb{{transform-origin:{kx}px {ky}px}}.cf{{animation:cf 12s ease-in-out infinite}}.cb{{animation:cb 12s ease-in-out infinite}}'
           '@keyframes cf{0%,44%{transform:scaleX(1)}50%,94%{transform:scaleX(0)}100%{transform:scaleX(1)}}'
           '@keyframes cb{0%,44%{transform:scaleX(0);opacity:1}50%,94%{transform:scaleX(1);opacity:1}100%{transform:scaleX(0);opacity:1}}')
    c.save()

# ───────────────────────── 4b. languages (tilted 3D donut) ─────────────────────────
def card_langs(D):
    c = Card('langs', 630, 440); cx, cy, R, ri, k, dep = 190, 252, 128, 66, .5, 26
    c.t(32, 50, 'Most Used Languages', 26, TEXT, 'sans', 800); c.t(32, 74, 'by bytes of code' + (' · sample' if D['sample'] else ''), 13, MUTED, 'mono', 400)
    langs = D['langs'][:6]; other = sum(b for _, b in D['langs'][6:])
    if other: langs = langs + [('Other', other)]
    tot = sum(b for _, b in langs) or 1; pal = [TAN, BUT, SAGE, BLUSH, '#E6C9A8', '#7FB3A5', '#9A948C']
    def pt(a, rr, z=0): return cx + rr * math.cos(a), cy + k * rr * math.sin(a) + z
    def arc(a0, a1, rr, z=0, steps=28): return [pt(a0 + (a1 - a0) * i / steps, rr, z) for i in range(steps + 1)]
    P = lambda L: ' '.join(f'{n(x)},{n(y)}' for x, y in L)
    a = -math.pi / 2; sl = []
    for i, (nm, b) in enumerate(langs):
        sp = 2 * math.pi * b / tot; sl.append((nm, b, a + .012, a + sp - .012, pal[i % len(pal)])); a += sp
    inner, tops, outer = [], [], []
    for i, (nm, b, a0, a1, col) in enumerate(sl):
        dl = f'animation-delay:-{n(12 - i * .28, 2)}s'
        # inner back wall (sin<0 part of inner circle)
        for off in (-2 * math.pi, 0, 2 * math.pi):
            l, h = max(a0, math.pi + off), min(a1, 2 * math.pi + off)
            if h > l: inner.append(f'<polygon points="{P(arc(l, h, ri) + arc(h, l, ri, dep))}" fill="{shade(col, .42)}"/>')
        topp = f'<polygon points="{P(arc(a0, a1, R) + arc(a1, a0, ri))}" fill="{col}"/>'
        wall = ''
        for off in (-2 * math.pi, 0, 2 * math.pi):
            l, h = max(a0, off), min(a1, math.pi + off)
            if h > l: wall += f'<polygon points="{P(arc(l, h, R) + arc(h, l, R, dep))}" fill="{shade(col, .6)}"/>'
        lift = ' lift' if i == 0 else ''
        tops.append((f'<g class="dr" style="{dl}"><g class="{lift.strip()}">{{}}</g></g>', topp, wall))
    body_in = ''.join(inner)
    c.add(f'<ellipse cx="{cx}" cy="{cy + dep + 14}" rx="{R + 6}" ry="{R * k + 6}" fill="#000" opacity=".35" filter="url(#bl)"/>')
    c.defs('<filter id="bl" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>')
    for i, (shell, topp, wall) in enumerate(tops):
        # draw per slice: inner wall is shared underneath all; each slice = top + front wall
        c.add(shell.format(topp + wall))
    # re-insert inner walls beneath tops: simplest is to prepend
    c.b.insert(len(c.b) - len(tops), f'<g>{body_in}</g>')
    c.anim('.dr{animation:dr 12s cubic-bezier(.2,.9,.3,1.2) infinite}@keyframes dr{0%{transform:translateY(-80px);opacity:0}9%{transform:none;opacity:1}86%{transform:none;opacity:1}95%,100%{transform:translateY(-80px);opacity:0}}'
           '.lift{animation:lf 12s ease-in-out infinite}@keyframes lf{0%,30%{transform:none}38%,58%{transform:translateY(-12px)}66%,100%{transform:none}}')
    lx, ly = 374, 148
    for i, (nm, b, a0, a1, col) in enumerate(sl):
        y = ly + i * 40
        c.add(f'<circle cx="{lx}" cy="{y - 6}" r="7" fill="{col}"/>' + c.T(lx + 20, y, nm, 16, TEXT, 'sans', 700) + c.T(606, y, f'{b / tot * 100:.1f}%', 15, MUTED, 'mono', 400, 'end'))
    c.save()

# ───────────────────────── 5. streak ─────────────────────────
def card_streak(D):
    c = Card('streak', 1280, 300); days = D['days']; first, last = days[0]['date'], days[-1]['date']
    for x in (426, 853): c.add(f'<line x1="{x}" x2="{x}" y1="40" y2="260" stroke="{BORDER}"/>')
    # total contributions
    c.t(213, 150, fmt(D['total']), 74, TAN, 'sans', 800, 'middle'); c.t(213, 192, 'Total Contributions', 20, TEXT, 'sans', 700, 'middle')
    c.t(213, 222, f'{mdy(first)} – {mdy(last)}', 14, MUTED, 'mono', 400, 'middle')
    # current streak: ring + flame
    cx, cy, r = 640, 138, 70; frac = min(1, D['cur'] / max(D['best'], 1)); circ = 2 * math.pi * r
    c.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BORDER}" stroke-width="9"/>'
          f'<circle class="sring" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BUT}" stroke-width="9" stroke-linecap="round" stroke-dasharray="{n(circ * frac)} {n(circ)}" transform="rotate(-90 {cx} {cy})"/>')
    c.add(f'<g class="flame" style="transform-origin:{cx}px {cy - 50}px"><path transform="translate({cx - 20} {cy - 92}) scale(1.7)" d="{GLYPH["flame"]}" fill="{TAN}"/>'
          f'<path transform="translate({cx - 9} {cy - 70}) scale(.75)" d="{GLYPH["flame"]}" fill="{BUT}"/></g>')
    c.t(cx, cy + 22, str(D['cur']), 58, TEXT, 'sans', 800, 'middle'); c.t(cx, cy + 46, 'days', 14, MUTED, 'mono', 400, 'middle')
    c.t(cx, 238, 'Current Streak', 20, TEXT, 'sans', 700, 'middle')
    rng = f'{mon(D["cur_start"])} – {mon(D["cur_end"])}' if D['cur'] else 'start one today'
    c.t(cx, 262, rng, 14, MUTED, 'mono', 400, 'middle')
    c.t(1066, 150, f'{D["best"]}', 74, SAGE, 'sans', 800, 'middle'); c.t(1066, 192, 'Longest Streak', 20, TEXT, 'sans', 700, 'middle')
    c.t(1066, 222, f'{mon(D["best_start"])} – {mon(D["best_end"])}' if D['best'] else '—', 14, MUTED, 'mono', 400, 'middle')
    if D['sample']: c.t(1252, 30, 'SAMPLE DATA', 12, MUTED, 'mono', 400, 'end')
    c.anim('.flame{animation:fk 1.3s ease-in-out infinite}@keyframes fk{0%,100%{transform:scale(1,1) rotate(-2deg)}35%{transform:scale(.95,1.1) rotate(2deg)}70%{transform:scale(1.04,.96) rotate(-1deg)}}'
           f'.sring{{animation:sr 3s cubic-bezier(.3,.8,.3,1) both}}@keyframes sr{{from{{stroke-dasharray:0 {n(circ)}}}}}')
    c.save()

# ───────────────────────── 6. contribution tetris ─────────────────────────
def card_tetris(D):
    wk = D['weeks']; ncol = len(wk); L, TOP, P = 74, 178, 22; Wd, Hd = 1280, 392; c = Card('tetris', Wd, Hd); T = 16.0
    c.t(40, 46, 'Contribution Tetris', 26, TEXT, 'sans', 800)
    c.t(1240, 44, f'{fmt(D["total"])} contributions in the last year' + (' · sample' if D['sample'] else ''), 14, MUTED, 'mono', 400, 'end')
    mx = D['maxc']; best = max(D['days'], key=lambda x: x['count']); cells = []; masks = []; pos = {}
    for ci, col in enumerate(wk):
        for ri, x in enumerate(col):
            X, Y = L + ci * P, TOP + ri * P; pos[x['date']] = (X, Y); col_ = heat(level(x['count'], mx)); dly = ci * .12 + ri * .018
            cells.append(f'<rect class="cell" style="animation-delay:-{n(T - dly, 2)}s" x="{X}" y="{Y}" width="19" height="19" rx="4.5" fill="{col_}"/>'); masks.append(f'<rect x="{X}" y="{Y}" width="19" height="19" rx="4.5"/>')
    c.add(''.join(cells))
    # light sweep through the squares (mask)
    c.defs(f'<mask id="gm"><g fill="#fff">{"".join(masks)}</g></mask><linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    c.add(f'<g mask="url(#gm)"><rect class="sweep" x="{L - 130}" y="{TOP - 4}" width="130" height="{7 * P + 6}" fill="url(#sw)" opacity="0"/></g>')
    # labels
    seen = None
    lab = []
    for ci, col in enumerate(wk):
        m = col[0]['date'].month
        if m != seen and ci < ncol - 2: lab.append((ci, col[0]['date'].strftime('%b'))); seen = m
    if len(lab) > 1 and lab[1][0] - lab[0][0] < 3: lab.pop(0)
    for ci, t_ in lab: c.t(L + ci * P, TOP - 12, t_, 12, MUTED, 'mono', 400)
    for ri, lab in ((1, 'Mon'), (3, 'Wed'), (5, 'Fri')): c.t(L - 10, TOP + ri * P + 14, lab, 12, MUTED, 'mono', 400, 'end')
    # legend
    lx = 1240 - 5 * 26 - tw('More', 12, 'mono', 400) - 10
    c.t(lx - tw('Less', 12, 'mono', 400) - 10, 372, 'Less', 12, MUTED, 'mono', 400)
    for i in range(6): c.add(f'<rect x="{n(lx - 4 + i * 26 - 5 * 26 + 5 * 26 - 130 + 130 - 0) if False else n(lx - 6 + i * 22 - 120 + 120)}" y="360" width="16" height="16" rx="4" fill="{heat(i)}"/>')
    c.t(lx - 6 + 6 * 22 + 4, 372, 'More', 12, MUTED, 'mono', 400)
    # tooltip on busiest day, pulse on today
    bx, by = pos[best['date']]; txt = f'{mon(best["date"])} · {best["count"]} contributions'; tww = tw(txt, 13, 'mono', 400) + 22
    tx = min(max(bx + 9.5 - tww / 2, 12), Wd - tww - 12); ty = by - 40 if by > TOP + P else by + 30
    c.add(f'<g class="tip"><rect x="{n(tx)}" y="{n(ty)}" width="{n(tww)}" height="28" rx="8" fill="{TEXT}"/>' + c.T(tx + 11, ty + 19, txt, 13, INK, 'mono', 400) + '</g>')
    tdx, tdy = pos[D['days'][-1]['date']]
    c.add(f'<rect class="today" x="{tdx - 2}" y="{tdy - 2}" width="23" height="23" rx="6" fill="none" stroke="{TEXT}" stroke-width="2"/>')
    # gantry crane riding a rail
    rail = 70; span = (ncol - 1) * P
    c.add(f'<rect x="{L - 14}" y="{rail - 4}" width="{ncol * P + 8}" height="8" rx="4" fill="#2a2d33"/><rect x="{L - 14}" y="{rail - 4}" width="{ncol * P + 8}" height="2" fill="#3a3e45"/>')
    hold = heat(4)
    c.add(f'<g class="crane"><rect x="{L - 2}" y="{rail - 14}" width="26" height="22" rx="5" fill="{BUT}" stroke="#b8941f"/><circle cx="{L + 4}" cy="{rail + 10}" r="3" fill="#b8941f"/><circle cx="{L + 18}" cy="{rail + 10}" r="3" fill="#b8941f"/>'
          f'<line x1="{L + 11}" x2="{L + 11}" y1="{rail + 8}" y2="{TOP - 64}" stroke="{MUTED}" stroke-width="2"/>'
          f'<path d="M{L - 1} {TOP - 66} h24 M{L + 1} {TOP - 66} v14 q0 6 6 6 M{L + 21} {TOP - 66} v14 q0 6 -6 6" fill="none" stroke="{BUT}" stroke-width="3" stroke-linecap="round"/>'
          f'<rect x="{L + 2}" y="{TOP - 54}" width="19" height="19" rx="4.5" fill="{hold}"/></g>')
    c.anim(f'@keyframes cell{{0%{{opacity:0;transform:translateY(-150px)}}5%{{opacity:1}}9%{{transform:translateY(0)}}11%{{transform:translateY(-7px)}}13%{{transform:translateY(0)}}'
           f'80%{{opacity:1;transform:none}}90%{{opacity:.9;transform:scale(1.35)}}96%,100%{{opacity:0;transform:scale(0)}}}}'
           f'.cell{{transform-box:fill-box;transform-origin:center;animation:cell {T}s ease-out infinite}}'
           f'.crane{{animation:cr {T}s linear infinite}}@keyframes cr{{0%,2.5%{{transform:translateX(0)}}42.5%{{transform:translateX({span}px)}}55%,100%{{transform:translateX(0)}}}}'
           f'.sweep{{animation:sw {T}s linear infinite}}@keyframes sw{{0%,52%{{transform:translateX(0);opacity:0}}54%{{opacity:1}}74%{{transform:translateX({ncol * P + 160}px);opacity:1}}76%,100%{{transform:translateX({ncol * P + 160}px);opacity:0}}}}'
           f'.tip{{animation:tp {T}s ease-in-out infinite}}@keyframes tp{{0%,50%{{opacity:0;transform:translateY(6px)}}56%,76%{{opacity:1;transform:none}}82%,100%{{opacity:0}}}}'
           '.today{transform-box:fill-box;transform-origin:center;animation:td 1.6s ease-in-out infinite}@keyframes td{50%{transform:scale(1.25);opacity:.35}}')
    c.save()

# ───────────────────────── 7. contribution activity (60-day 3D ribbon) ─────────────────────────
def card_activity(D):
    W, H = 1280, 450; c = Card('activity', W, H); days = D['days'][-60:]; N = len(days)
    X0, Y0, sx, wd, dxy, dyy = 64, 372, 19.4, 40, .55, .45
    P = lambda i, y, z: (X0 + i * sx + y * dxy, Y0 - z - y * dyy)
    pts = lambda L: ' '.join(f'{n(a)},{n(b)}' for a, b in L)
    raw = [x['count'] for x in days]; sm = [(raw[max(i - 1, 0)] + 2 * raw[i] + raw[min(i + 1, N - 1)]) / 4 for i in range(N)]
    mxc = max(sm) or 1; hs = 190 / mxc; hv = [v * hs + 3 for v in sm]
    c.t(40, 50, 'Contribution Activity', 26, TEXT, 'sans', 800); c.t(1240, 48, f'last 60 days · {sum(x["count"] for x in days)} contributions' + (' · sample' if D['sample'] else ''), 14, MUTED, 'mono', 400, 'end')
    c.defs(f'<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TAN}"/><stop offset="1" stop-color="#3a2410"/></linearGradient>')
    # isometric floor + grid
    c.add(f'<polygon points="{pts([P(0, 0, 0), P(N - 1, 0, 0), P(N - 1, wd, 0), P(0, wd, 0)])}" fill="#1A1D21" stroke="#34383F"/>')
    for k in range(1, 4): c.add(f'<line x1="{n(P(0, wd * k / 4, 0)[0])}" y1="{n(P(0, wd * k / 4, 0)[1])}" x2="{n(P(N - 1, wd * k / 4, 0)[0])}" y2="{n(P(N - 1, wd * k / 4, 0)[1])}" stroke="{BORDER}" stroke-opacity=".7"/>')
    for i in range(0, N, 5): c.add(f'<line x1="{n(P(i, 0, 0)[0])}" y1="{n(P(i, 0, 0)[1])}" x2="{n(P(i, wd, 0)[0])}" y2="{n(P(i, wd, 0)[1])}" stroke="{BORDER}" stroke-opacity=".7"/>')
    for i in range(0, N, 10): c.add(c.T(P(i, 0, 0)[0], Y0 + 22, mon(days[i]['date']), 11, MUTED, 'mono', 400, 'middle'))
    segs = []
    for i in range(N - 1):
        h0, h1 = hv[i], hv[i + 1]
        roof = [P(i, 0, h0), P(i + 1, 0, h1), P(i + 1, wd, h1), P(i, wd, h0)]; front = [P(i, 0, h0), P(i + 1, 0, h1), P(i + 1, 0, 0), P(i, 0, 0)]
        rc = mix(BUT, TAN, min(1, ((h0 + h1) / 2) / 190)); ox = P(i, 0, 0)
        segs.append(f'<g class="rise" style="transform-origin:{n(ox[0])}px {n(ox[1])}px;animation-delay:-{n(10 - i * .035, 2)}s"><polygon points="{pts(roof)}" fill="{rc}" stroke="{rc}" stroke-width=".6"/>'
                    f'<polygon points="{pts(front)}" fill="url(#face)" stroke="#3a2410" stroke-width=".4"/></g>')
    c.add(''.join(segs))
    c.anim('.rise{animation:rs 10s cubic-bezier(.2,.8,.2,1) infinite}@keyframes rs{0%{transform:scaleY(0)}18%,88%{transform:scaleY(1)}96%,100%{transform:scaleY(0)}}')
    pk = max(range(N), key=lambda i: days[i]['count']); px_, py_ = P(pk + .5, wd / 2, hv[pk]); ptxt = f'peak · {days[pk]["count"]} on {mon(days[pk]["date"])}'; ww = tw(ptxt, 13, 'mono', 400) + 22
    c.add(f'<line x1="{n(px_)}" y1="{n(py_)}" x2="{n(px_)}" y2="{n(py_ - 26)}" stroke="{TEXT}" stroke-opacity=".6"/><rect x="{n(px_ - ww / 2)}" y="{n(py_ - 54)}" width="{n(ww)}" height="28" rx="8" fill="{TEXT}"/>' + c.T(px_ - ww / 2 + 11, py_ - 35, ptxt, 13, INK, 'mono', 400))
    ridge = [P(i + .5, wd / 2, hv[i]) for i in range(N)]; d = 'M' + ' L'.join(f'{n(a)},{n(b)}' for a, b in ridge)
    dot = lambda x, y, extra='': f'<g {extra}><circle cx="{n(x)}" cy="{n(y)}" r="11" fill="{BUT}" opacity=".3"/><circle cx="{n(x)}" cy="{n(y)}" r="5.5" fill="#fff"/></g>'
    if ANIM:
        c.add(f'<g class="live"><g><circle r="11" fill="{BUT}" opacity=".3"/><circle r="5.5" fill="#fff"/><animateMotion dur="9s" repeatCount="indefinite" path="{d}"/></g></g>')
        c.css('.stl{display:none}'); c.add(f'<g class="stl">{dot(px_, py_)}</g>')
    else: c.add(dot(px_, py_))
    c.save()

# ───────────────────────── 8. trophy cabinet ─────────────────────────
METAL = dict(
    gold=('#7A4D08', '#D9A520', '#FFF3B0', '#FFD45C', '#8A5A10'), silver=('#4F545B', '#AEB4BB', '#FFFFFF', '#D5DADF', '#5A5F66'),
    bronze=('#5C2F14', '#B87038', '#F4C9A0', '#D98E52', '#6E3A1C'))
THRESH = dict(commits=(100, 500, 1000), stars=(5, 25, 100), PRs=(5, 25, 100), repos=(5, 15, 30), followers=(5, 20, 100), issues=(3, 15, 50), years=(1, 3, 5))
def trophy_rank(key, v):
    b, s_, g = THRESH[key]; tier = 'gold' if v >= g else 'silver' if v >= s_ else 'bronze'
    nxt = {'bronze': s_, 'silver': g, 'gold': None}[tier]; prev = {'bronze': 0, 'silver': b if False else s_ * 0, 'gold': g}[tier]
    lo = {'bronze': 0, 'silver': s_, 'gold': g}[tier]
    pr = 1 if nxt is None else max(0, min(1, (v - lo) / (nxt - lo)))
    return tier, nxt, pr

def card_trophies(D):
    W, H = 1280, 560; c = Card('trophies', W, H); c.t(40, 52, 'Trophy Cabinet', 26, TEXT, 'sans', 800)
    c.t(1240, 50, 'ranked automatically from your stats' + (' · sample' if D['sample'] else ''), 14, MUTED, 'mono', 400, 'end')
    items = [('Commits', 'commits', D['commits']), ('Stars', 'stars', D['stars']), ('Pull Requests', 'PRs', D['prs']), ('Repositories', 'repos', D['repos']),
             ('Followers', 'followers', D['followers']), ('Issues', 'issues', D['issues']), ('Years', 'years', D['years'])]
    floor = 410; pitch = 176; x0 = W / 2 - 3 * pitch
    c.add(f'<rect x="1" y="{floor - 6}" width="{W - 2}" height="{H - floor - 6}" fill="#13151A"/><line x1="1" x2="{W - 1}" y1="{floor - 6}" y2="{floor - 6}" stroke="{BORDER}"/>')
    for tier, st in METAL.items():
        c.defs(f'<linearGradient id="m_{tier}" x1="0" x2="1"><stop offset="0" stop-color="{st[0]}"/><stop offset=".22" stop-color="{st[1]}"/><stop offset=".45" stop-color="{st[2]}"/><stop offset=".7" stop-color="{st[3]}"/><stop offset="1" stop-color="{st[4]}"/></linearGradient>')
    c.defs('<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF3D0" stop-opacity=".22"/><stop offset="1" stop-color="#FFF3D0" stop-opacity="0"/></linearGradient>'
           '<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    cup = 'M-36 -112 H36 C36 -70 24 -48 0 -42 C-24 -48 -36 -70 -36 -112 Z'
    for i, (label, key, v) in enumerate(items):
        cx = x0 + i * pitch; tier, nxt, pr = trophy_rank(key, v); st = METAL[tier]; top = floor - 62
        c.defs(f'<clipPath id="tc{i}"><path d="{cup}"/><rect x="-6" y="-44" width="12" height="26"/><rect x="-26" y="-20" width="52" height="16" rx="4"/></clipPath>')
        c.add(f'<polygon points="{n(cx - 8)},74 {n(cx + 8)},74 {n(cx + 74)},{top + 14} {n(cx - 74)},{top + 14}" fill="url(#cone)"/><ellipse cx="{n(cx)}" cy="72" rx="16" ry="5" fill="#2a2d33"/>')
        # pedestal (isometric box)
        c.add(f'<polygon points="{n(cx - 52)},{top + 14} {n(cx)},{top} {n(cx + 52)},{top + 14} {n(cx)},{top + 28}" fill="#3a3e45"/>'
              f'<polygon points="{n(cx - 52)},{top + 14} {n(cx)},{top + 28} {n(cx)},{floor + 16} {n(cx - 52)},{floor + 2}" fill="#26292E"/>'
              f'<polygon points="{n(cx)},{top + 28} {n(cx + 52)},{top + 14} {n(cx + 52)},{floor + 2} {n(cx)},{floor + 16}" fill="#1D2024"/>')
        c.add(f'<ellipse class="tsh" cx="{n(cx)}" cy="{top + 14}" rx="30" ry="7" fill="#000" opacity=".4"/>')
        body = (f'<path d="{cup}" fill="url(#m_{tier})"/><rect x="-6" y="-44" width="12" height="26" fill="url(#m_{tier})"/><rect x="-26" y="-20" width="52" height="16" rx="4" fill="url(#m_{tier})"/>'
                f'<path d="M-36 -100 C-58 -100 -58 -66 -30 -62 M36 -100 C58 -100 58 -66 30 -62" fill="none" stroke="{st[1]}" stroke-width="7" stroke-linecap="round"/>'
                f'<g clip-path="url(#tc{i})"><rect class="tshine" style="animation-delay:-{n(i * .6, 1)}s" x="-60" y="-120" width="22" height="130" fill="url(#shine)" transform="skewX(-12)"/></g>'
                + c.T(0, -76, tier.upper(), 13, '#000', 'mono', 400, 'middle', op=.5, extra='letter-spacing="2"') + c.T(0, -77.5, tier.upper(), 13, st[2], 'mono', 400, 'middle', op=.35, extra='letter-spacing="2"'))
        c.add(f'<g transform="translate({n(cx)} {top + 8})"><g class="tfl" style="animation-delay:-{n(i * .5, 1)}s">{body}</g></g>')
        c.add(c.T(cx, floor + 50, label, 18, TEXT, 'sans', 800, 'middle') + c.T(cx, floor + 72, f'{fmt(v)} {key if key != "years" else ("year" if v == 1 else "years")}', 13, MUTED, 'mono', 400, 'middle'))
        c.add(f'<rect x="{n(cx - 56)}" y="{floor + 86}" width="112" height="7" rx="3.500" fill="{BORDER}"/><rect class="tbar" x="{n(cx - 56)}" y="{floor + 86}" width="{n(112 * pr)}" height="7" rx="3.500" fill="{st[3]}"/>'
              + c.T(cx, floor + 112, 'MAX TIER' if nxt is None else f'next: {fmt(nxt)}', 11, MUTED, 'mono', 400, 'middle'))
    c.anim('.tfl{animation:tf 4.4s ease-in-out infinite}@keyframes tf{50%{transform:translateY(-7px)}}.tsh{animation:ts 4.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes ts{50%{transform:scale(.82);opacity:.25}}'
           '.tshine{animation:tsh 3.6s ease-in-out infinite}@keyframes tsh{0%{transform:translateX(0) skewX(-12deg)}100%{transform:translateX(130px) skewX(-12deg)}}'
           '.tbar{transform-box:fill-box;transform-origin:left;animation:tb 2s cubic-bezier(.2,.8,.2,1) both}@keyframes tb{from{transform:scaleX(0)}}')
    c.save()

# ───────────────────────── 9. achievements ─────────────────────────
def glyph(name):
    k = name.lower()
    if 'shark' in k: return 'M-15 12C-6 10-2 0-2-15 6-5 15 3 15 12Z M-17 18q4.500-5 9 0t9 0t9 0'
    if 'quick' in k: return 'M5-18-11 3H-2L-6 18 11-4H2Z'
    if 'star' in k: return 'M0-18 5-6 18-5 8 4 11 17 0 10-11 17-8 4-18-5-5-6Z'
    if 'brain' in k: return 'M-12 0a8 8 0 018-8 8 8 0 018 0 8 8 0 018 8 8 8 0 01-8 8H-4A8 8 0 01-12 0ZM0-8V8M-7-2h5M2 3h6'
    if 'pair' in k: return 'M-3 0a9 9 0 11-18 0 9 9 0 0118 0ZM21 0a9 9 0 11-18 0 9 9 0 0118 0Z'
    if 'arctic' in k or 'vault' in k: return 'M0-18V18M-16-9 16 9M-16 9 16-9M-4-15 0-11 4-15M-4 15 0 11 4 15'
    if 'heart' in k or 'sponsor' in k: return 'M0 15C-20 1-14-15 0-6 14-15 20 1 0 15Z'
    if 'sourcer' in k or 'open' in k: return 'M-10-12a3 3 0 106 0 3 3 0 10-6 0ZM-10 12a3 3 0 106 0 3 3 0 10-6 0ZM8-4a3 3 0 106 0 3 3 0 10-6 0ZM-7-9V9M-7 4Q-7-1 8-1'
    if 'highlight' in k: return 'M0-18C1-6 6-1 18 0 6 1 1 6 0 18-1 6-6 1-18 0-6-1-1-6 0-18Z'
    if 'mars' in k or 'planet' in k: return 'M-10 0a10 10 0 1020 0 10 10 0 10-20 0ZM-20 8Q0-6 20-8'
    if 'yolo' in k: return 'M-15 14 0-16 15 14ZM-8 5H8'
    return 'M0-18 16 0 0 18-16 0Z'

def card_achievements(D):
    ach = D['ach']; per = 8; rows = math.ceil(len(ach) / per); H = 110 + rows * 180; c = Card('achievements', 1280, H)
    c.t(40, 52, 'GitHub Achievements', 26, TEXT, 'sans', 800)
    c.t(1240, 50, ('sample badges · ' if D.get('ach_sample') else '') + f'{len(ach)} earned', 14, MUTED, 'mono', 400, 'end')
    cols = [TAN, BUT, SAGE, BLUSH]
    for i, (nm, tier) in enumerate(ach):
        r_, k_ = divmod(i, per); inrow = min(per, len(ach) - r_ * per); gx = 1280 / 2 + (k_ - (inrow - 1) / 2) * 152; gy = 150 + r_ * 190
        col = cols[i % 4]; R = 54; hx = ' '.join(f'{n(R * math.cos(math.radians(-90 + 60 * j)))},{n(R * math.sin(math.radians(-90 + 60 * j)))}' for j in range(6))
        R2 = 44; hx2 = ' '.join(f'{n(R2 * math.cos(math.radians(-90 + 60 * j)))},{n(R2 * math.sin(math.radians(-90 + 60 * j)))}' for j in range(6))
        chip = ''
        if tier > 1: chip = f'<g transform="translate(34 36)"><circle r="16" fill="{BG}" stroke="{col}" stroke-width="2.500"/>' + c.T(0, 5.500, f'x{tier}', 14, col, 'sans', 800, 'middle') + '</g>'
        fs = 15
        while tw(nm, fs, 'sans', 700) > 140 and fs > 11: fs -= 1
        c.add(f'<g transform="translate({n(gx)} {gy})"><g class="hx" style="animation-delay:-{n(18 - i * .35, 2)}s"><polygon points="{hx}" fill="{col}"/><polygon points="{hx2}" fill="{shade(col, .82)}" stroke="{shade(col, .6)}" stroke-width="2"/>'
              f'<path d="{glyph(nm)}" fill="none" stroke="{INK}" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/>{chip}</g>'
              + c.T(0, 90, nm, fs, TEXT, 'sans', 700, 'middle') + '</g>')
    c.anim('.hx{transform-box:fill-box;transform-origin:center;animation:hx 18s cubic-bezier(.3,1.3,.5,1) infinite}'
           '@keyframes hx{0%{transform:rotate(-200deg) scale(0);opacity:0}5%{transform:none;opacity:1}8%{transform:scale(1.08)}10%,60%{transform:none;opacity:1}62%{transform:scaleX(0)}66%,100%{transform:none;opacity:1}}')
    c.save()

# ───────────────────────── 10. competitive programming ─────────────────────────
SAMPLE_COUNTS = {'LeetCode': 142, 'CodeChef': 64, 'GeeksforGeeks': 118, 'HackerRank': 46}
def card_cp(D):
    W, H = 1280, 330; c = Card('cp', W, H); c.t(40, 52, 'Competitive Programming', 26, TEXT, 'sans', 800)
    pl = CFG['platforms']; anysample = any(p['count'] is None for p in pl)
    c.t(1240, 50, 'sample counts · edit CFG in render.py' if anysample else 'problems & badges', 14, MUTED, 'mono', 400, 'end')
    cw, gap = 285, 20; x0 = (W - (4 * cw + 3 * gap)) / 2
    for i, p in enumerate(pl):
        x = x0 + i * (cw + gap); y = 84; ch = 214; cnt = p['count'] if p['count'] is not None else SAMPLE_COUNTS.get(p['label'], 0); col = p['color']
        c.defs(f'<clipPath id="cc{i}"><rect x="0" y="0" width="{cw}" height="{ch}" rx="20"/></clipPath>')
        wm = c.logo(p['slug'], cw - 70, ch - 62, 150, shade(col, .72))
        c.add(f'<g transform="translate({n(x)} {y})"><g class="cpf" style="animation-delay:-{n(i * .9, 1)}s"><rect width="{cw}" height="{ch}" rx="20" fill="{col}"/>'
              f'<g clip-path="url(#cc{i})"><g opacity=".28">{wm}</g><rect class="cps" style="animation-delay:-{n(i * 1.1, 1)}s" x="-90" y="-10" width="70" height="{ch + 20}" fill="url(#shine)" transform="skewX(-16)"/></g>'
              + c.T(24, 44, p['label'], 25, INK, 'sans', 800) + c.T(24, 68, '@' + p['handle'], 13, shade(col, .45), 'mono', 400)
              + c.T(24, 130, fmt(cnt), 58, INK, 'sans', 800) + c.T(24 + tw(fmt(cnt), 58, 'sans', 800) + 10, 130, p['unit'], 13, shade(col, .45), 'mono', 400)
              + f'<rect x="24" y="156" width="{cw - 48}" height="10" rx="5" fill="{INK}" opacity=".16"/><rect class="cpb" x="24" y="156" width="{n((cw - 48) * min(1, cnt / p["goal"]))}" height="10" rx="5" fill="{INK}" opacity=".8"/>'
              + c.T(24, 190, f'goal {p["goal"]}' + (' · sample' if p['count'] is None else ''), 12, shade(col, .45), 'mono', 400) + '</g></g>')
    c.defs('<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    c.anim('.cpf{animation:cpf 4.5s ease-in-out infinite}@keyframes cpf{50%{transform:translateY(-5px)}}.cps{animation:cps 5s ease-in-out infinite}@keyframes cps{0%,55%{transform:translateX(0) skewX(-16deg)}100%{transform:translateX(420px) skewX(-16deg)}}'
           '.cpb{transform-box:fill-box;transform-origin:left;animation:cpb 2.2s cubic-bezier(.2,.8,.2,1) both}@keyframes cpb{from{transform:scaleX(0)}}')
    c.save()

# ───────────────────────── 11. project cards ─────────────────────────
def project_cards(D):
    W, H = 630, 290
    for i, p in enumerate(CFG['projects']):
        c = Card(f'project{i + 1}', W, H); col = p['color']; dark = shade(col, .45)
        c.defs('<linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        c.defs(f'<clipPath id="pc"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17"/></clipPath>')
        c.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="{col}"/><g clip-path="url(#pc)"><rect class="ps" x="-120" y="0" width="90" height="{H}" fill="url(#shine)" transform="skewX(-16)"/></g>')
        c.add(f'<path transform="translate(28 30) scale(.95)" d="{GLYPH["book"]}" fill="{INK}"/>' + c.T(60, 48, f'{CFG["user"]} /', 15, dark, 'mono', 400))
        pw = tw('Public', 13, 'sans', 700) + 24
        c.add(f'<rect x="{W - 28 - pw}" y="28" width="{n(pw)}" height="26" rx="13" fill="none" stroke="{INK}" stroke-opacity=".6" stroke-width="1.500"/>' + c.T(W - 28 - pw / 2, 46, 'Public', 13, INK, 'sans', 700, 'middle'))
        fs = 30
        while tw(p['repo'], fs, 'sans', 800) > W - 56 and fs > 14: fs -= 1
        c.t(28, 98, p['repo'], fs, INK, 'sans', 800)
        for k, l in enumerate(wrap(p['desc'], 17, W - 56, 'sans', 500, 3)): c.t(28, 130 + k * 24, l, 17, shade(col, .32), 'sans', 500)
        c.add(f'<circle cx="38" cy="{H - 36}" r="6" fill="{INK}"/>' + c.T(52, H - 31, p['lang'], 14, INK, 'sans', 700))
        x = W - 28
        for ch in reversed(p['chips']):
            if re.match(r'^[a-z0-9]+$', ch) and ch in BRAND:
                x -= 32; c.add(f'<circle cx="{x + 16}" cy="{H - 36}" r="16" fill="{INK}"/>' + c.logo(ch, x + 16, H - 36, 18, col, LABEL.get(ch)))
                x -= 8
            else:
                wd = tw(ch, 13, 'mono', 400) + 22; x -= wd
                c.add(f'<rect x="{n(x)}" y="{H - 52}" width="{n(wd)}" height="32" rx="16" fill="{INK}"/>' + c.T(x + wd / 2, H - 31.5, ch, 13, col, 'mono', 400, 'middle')); x -= 8
        c.anim('.ps{animation:ps 6s ease-in-out infinite}@keyframes ps{0%,60%{transform:translateX(0) skewX(-16deg)}100%{transform:translateX(840px) skewX(-16deg)}}')
        c.save()

# ───────────────────────── 12. link buttons + footer ─────────────────────────
def buttons(D):
    for label, slug, url, col in CFG['links']:
        c = Card('btn-' + label.lower().replace(' ', ''), 160, 100); fs = 16
        while tw(label, fs, 'sans', 800) > 140: fs -= 1
        c.defs(f'<linearGradient id="ul" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/><stop offset=".5" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'
               '<filter id="gl" x="-30%" y="-300%" width="160%" height="700%"><feGaussianBlur stdDeviation="4"/></filter>')
        if slug == 'gmail' and not icon_path('gmail'):
            lg = f'<rect x="-17" y="-12" width="34" height="24" rx="4" fill="none" stroke="{col}" stroke-width="3"/><path d="M-16-9 0 3 16-9" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>'
        else: lg = c.logo(slug, 0, 0, 36, col, LABEL.get(slug))
        c.add(f'<g transform="translate(80 38)"><g class="bl">{lg}</g></g>' + c.T(80, 78, label, fs, TEXT, 'sans', 800, 'middle'))
        c.add(f'<rect class="glow" x="24" y="88" width="112" height="3" rx="1.500" fill="{col}" filter="url(#gl)"/><rect x="24" y="88" width="112" height="3" rx="1.500" fill="url(#ul)"/>')
        c.anim('.bl{animation:bl 3.6s ease-in-out infinite}@keyframes bl{50%{transform:translateY(-3px)}}.glow{animation:gw 2.4s ease-in-out infinite}@keyframes gw{0%,100%{opacity:.3}50%{opacity:1}}')
        c.save()

def footer(D):
    c = Card('footer', 1280, 96); txt = CFG['footer']; fs = 26; adv = mono_adv(fs); x0 = 640 - (len(txt) + 2) * adv / 2; y = 58; L = len(txt); W = L * adv
    px = x0 + adv * 2
    c.t(x0, y, '$', fs, SAGE, 'mono', 400)
    if ANIM:
        c.defs(f'<clipPath id="fcl"><rect x="{n(px - 4)}" y="{y - 34}" width="{n(W + 18)}" height="52"/></clipPath>')
        c.add('<g clip-path="url(#fcl)">' + c.T(px, y, txt, fs, TEXT, 'mono', 400) + f'<rect class="fcov" x="{n(px)}" y="{y - 28}" width="{n(W + 8)}" height="42" fill="{BG}"/><g class="fcov"><rect class="blink" x="{n(px)}" y="{y - 26}" width="{n(adv * .62)}" height="34" fill="{TAN}"/></g></g>')
        c.css(f'.fcov{{animation:fc 9s linear infinite}}@keyframes fc{{0%,4%{{transform:translateX(0);animation-timing-function:steps({L},end)}}44%,92%{{transform:translateX({n(W)}px)}}100%{{transform:translateX({n(W)}px)}}}}'
              '.blink{animation:bk 1s steps(1) infinite}@keyframes bk{50%{opacity:0}}')
    else: c.add(c.T(px, y, txt, fs, TEXT, 'mono', 400) + f'<rect x="{n(px + W)}" y="{y - 26}" width="{n(adv * .62)}" height="34" fill="{TAN}"/>')
    c.save()

# ───────────────────────── main ─────────────────────────
def main():
    print('Rendering profile cards', '(STATIC final frame)' if STATIC else '')
    for k in FONT_KEYS: print(f'  font {k[0]}-{k[1]}:', METRICS[k].path.name if METRICS[k].path else 'MISSING (system fallback)')
    D = derived(load_data())
    for fn in (card_header, card_about, card_tech, card_stats, card_langs, card_streak, card_tetris, card_activity,
               card_trophies, card_achievements, card_cp, project_cards, buttons, footer): fn(D)
    save_icons(); print('done')

if __name__ == '__main__': main()
