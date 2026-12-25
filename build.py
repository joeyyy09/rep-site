#!/usr/bin/env python3
"""Builds the Rep website into dist/. Python standard library only.

The site's address is used for canonical links, the sitemap and sharing. It comes from SITE_URL if set,
otherwise it's DOMAIN below. Exercise data in data/ is copied from the app by sync.py.
"""
import html, json, os, re, shutil
from pathlib import Path

HERE = Path(__file__).parent; SRC = HERE / 'src'; DIST = HERE / 'dist'
DOMAIN = 'https://repsss.vercel.app'  # change this if the site moves: Google and link previews use it
SITE = os.environ.get('SITE_URL', DOMAIN).rstrip('/') + '/'
REPO = 'https://github.com/joeyyy09/rep'
APK = REPO + '/releases/latest/download/rep.apk'
E = lambda s: html.escape(str(s), quote=True)
fmt = lambda v: f'{v:g}'

# ---------- data from the app
EX = {e['id']: e for e in json.loads((HERE / 'data/exercises.json').read_text())}
_app = json.loads((HERE / 'data/program.json').read_text())
META, SWAPS, DAYS, PROGRAM = _app['meta'], _app['swaps'], _app['days'], _app['program']
assert len(EX) == 31 and set(EX) == set(META) and len(PROGRAM) == 6 and sum(map(len, PROGRAM.values())) == 33, 'data/ is incomplete: run sync.py'
slug = lambda i: re.sub(r'[^a-z0-9]+', '-', EX[i]['name'].lower().replace('’', '').replace('°', '-degree')).strip('-')
GROUPS = [('Chest', 'ember', ['chest']), ('Shoulders', 'ember', ['shoulders', 'sidedelt', 'reardelt']), ('Triceps', 'ember', ['triceps']), ('Back', 'pull', ['lats', 'midback', 'lowerback']),
          ('Biceps', 'pull', ['biceps']), ('Quads', 'legs', ['quads', 'quadiso']), ('Hamstrings', 'legs', ['hams']), ('Calves', 'legs', ['calves']), ('Core', 'rest', ['core'])]
group = lambda i: next(g for g in GROUPS if META[i][1] in g[2])
rest_text = lambda s: f'{s // 60} min' if s % 60 == 0 else f'{s} s'
def start_text(e):
    if not e['startKg']: return 'Bodyweight'
    return f"{fmt(e['startKg'])} kg" + (' per side' if e['perSide'] else '')

MARK = '<svg class="mk" viewBox="30 35 48 38" aria-hidden="true"><path d="M30 44h6v20h-6zM38 38h6v32h-6zM43 51h22v6H43zM64 38h6v32h-6zM72 44h6v20h-6z"/></svg>'
TICK = '<span class="tick"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 13l6 6L20 6"/></svg></span>'

# ---------- page shell
PAGES = []
NAV = [('#features', 'Features'), ('machine-only-workout-plan/', 'Workout plan'), ('exercises/', 'Exercises'), ('what-weight-should-i-lift/', 'Calculator')]
QR = (HERE / 'data/qr.svg').read_text().strip()
def end(h, lead='', col='ember'):
    '''The download panel that closes every page. The QR code only shows on computers.'''
    return f'<section class="band end" id="get" style="--c:var(--{col})"><div>{MARK}<h2>{h}</h2>' + (f'<p class="lead">{lead}</p>' if lead else '') + f'<div class="cta"><a class="btn dark" href="{APK}">Download for Android</a></div><ol><li>Download the APK</li><li>Open it and allow the install</li><li>Tick your gym’s machines</li></ol></div><div class="scan">{QR}Scan with your Android phone</div></section>'
def page(path, title, desc, body, schema=(), js=True, index=True):
    depth = path.count('/'); root = '../' * depth or './'; url = SITE + path
    assert len(title) <= 65, (len(title), title); assert 70 <= len(desc) <= 160, (len(desc), desc)
    if index: PAGES.append(path)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': list(schema)}, ensure_ascii=False).replace('<', '\\u003c')
    nav = ''.join(f'<a href="{root}{h}"' + (' aria-current="page"' if path and path.startswith(h) else '') + f'>{n}</a>' for h, n in NAV)
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{f'<link rel="canonical" href="{E(url)}">' if index else '<meta name="robots" content="noindex">'}
<meta name="theme-color" content="#0B0B0C">
<meta property="og:type" content="website"><meta property="og:site_name" content="Rep"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{SITE}og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Rep, the gym app that tells you what to lift">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{root}icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{root}icon.png">
<link rel="preload" href="{root}fonts/grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}style.css">
{f'<script type="application/ld+json">{ld}</script>' if schema else ''}
{f'<script type="module" src="{root}main.js"></script>' if js else ''}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><a class="home" href="{root}">{MARK}Rep</a><nav aria-label="Main">{nav}</nav><a class="btn" href="#get">Get the app</a><details class="menu"><summary aria-label="Menu"><i></i></summary><div>{nav}</div></details></header>
<main id="main">
{body.replace('@/', root)}
</main>
<footer><p>Rep is free, with no account and no ads.</p><a href="{root}#faq">Questions</a><a href="{root}exercises/">Exercise guides</a><a href="{root}machine-only-workout-plan/">Machine-only plan</a><a href="{root}what-weight-should-i-lift/">Weight calculator</a><a href="{REPO}">Code on GitHub</a></footer>
</body>
</html>
'''
    f = DIST / path / 'index.html' if not path.endswith('.html') else DIST / path
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(re.sub(r'\n{2,}', '\n', out))
def crumbs(*items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + p} for i, (n, p) in enumerate(items)]}

if DIST.exists(): shutil.rmtree(DIST)
shutil.copytree(SRC, DIST)
for f in (HERE / 'media').iterdir(): shutil.copy(f, DIST / f.name)
(DIST / 'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 108"><rect width="108" height="108" rx="26" fill="#0B0B0C"/><path transform="translate(-27 -27) scale(1.5)" fill="#FF6B2C" d="M30 44h6v20h-6zM38 38h6v32h-6zM43 51h22v6H43zM64 38h6v32h-6zM72 44h6v20h-6z"/></svg>')

# ---------- phone screens (SVG, 390 x 844, redrawn from the app)
t = lambda s, x, y, size, fill='#F5F2EE', g=False, w=400, a='start', extra='': f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{a}"' + (' class="g"' if g else f' font-weight="{w}"') + f' {extra}>{E(s)}</text>'
box = lambda x, y, w, h, r, fill='#141416', st='': f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {st}/>'
chk = lambda x, y, c='#0B0B0C', k=1: f'<path d="M{x-8*k} {y}l{6*k} {6*k} {10*k} {-12*k}" fill="none" stroke="{c}" stroke-width="{3.4*k}" stroke-linecap="round" stroke-linejoin="round"/>'
def screen(label, body): return f'<div class="phone"><svg viewBox="0 0 390 844" role="img" aria-label="{E(label)}"><g>{body}</g></svg></div>'
WEEK = ''.join(f'<circle cx="{46+i*50}" cy="172" r="16" fill="none" stroke="{c}" stroke-width="3"/>' + t(d, 46 + i * 50, 177, 13, w=700, a='middle') for i, (d, c) in enumerate(zip('MTWTFSS', ['#FF6B2C', '#5C9DFF', '#F2B53A'] * 2 + ['#4CB07A'])))
rows = ''.join(box(20, 312 + i * 62, 30, 30, 9, '#1A1A1C') + t(i + 1, 35, 333 + i * 62, 15, '#FF6B2C', True, a='middle') + t(META[x[0]][0], 64, 325 + i * 62, 16, w=600) + t(f'2 × {x[2]}–{x[3]} · rest {rest_text(x[4])}', 64, 345 + i * 62, 13, '#9A958F') + t(f"{fmt(EX[x[0]]['startKg'])} kg", 370, 334 + i * 62, 19, g=True, a='end') for i, x in enumerate(PROGRAM['1']))
S_TODAY = t('Monday · Week 1', 20, 64, 14, '#9A958F') + t('Push A', 20, 106, 42, '#FF6B2C', True) + t('Chest, shoulders, triceps', 20, 132, 15, '#C9C4BE') + WEEK + box(20, 212, 350, 74, 24, '#FF6B2C') + t('Start Push A', 40, 244, 22, '#0B0B0C', True) + t('12 sets · ~39 min · ends 10:39 PM', 40, 267, 13.5, '#0B0B0C', w=500) + rows + t('Do a different day', 195, 735, 16, w=600, a='middle') + box(60, 706, 270, 48, 16, 'none', 'stroke="#6E6A66" stroke-width="1.5"')
STK = ''.join(box(-262, -110 + i * 22, 96, 18, 4, '#FF6B2C' if i == 3 else '#5A514B') for i in range(4)); STK2 = ''.join(box(-262, -110 + i * 22, 96, 18, 4, '#5A514B') for i in range(4, 9))
LIFTER = f'<g transform="translate(222 248) scale(.78)" stroke-linecap="round" stroke-linejoin="round" fill="none"><g stroke="none"><g id="stack">{STK}</g>{STK2}</g><path d="M-268-210V90M-160-210V90M-268-212H-160" stroke="#5A514B" stroke-width="7"/><path d="M-70 112L-62-170M-90 112H150M-20 40V112" stroke="#5A514B" stroke-width="14"/><path d="M-54-168L-42-12M-36 26H62" stroke="#2C2C30" stroke-width="25"/><path id="lever" d="M40-262L40-160V-92" stroke="#6E6A66" stroke-width="11"/><path d="M4-6L96-8 104 98H128" stroke="#C9C4BE" stroke-width="31"/><path d="M-12-112L0-8" stroke="#C9C4BE" stroke-width="48"/><circle cx="-10" cy="-186" r="27" fill="#C9C4BE"/><ellipse cx="6" cy="-96" rx="15" ry="27" fill="#FF6B2C"/><path id="arm" d="M-16-128L5-72 50-118" stroke="#A9A49D" stroke-width="23"/></g>'
S_VIDEO = box(0, 0, 390, 360, 0, '#2A1B14') + LIFTER + box(0, 356, 390, 5, 0, '#232326') + box(110, 356, 130, 5, 0, '#FF6B2C') + t('Chest press', 20, 410, 30, g=True) + t('2 × 8–10 · rest 2 min', 20, 436, 15, '#9A958F') + ''.join(box(20, 462 + i * 90, 350, 78, 20) + t(a, 38, 492 + i * 90, 13.5, c, w=600) + t(b, 38, 518 + i * 90, 15.5) for i, (a, b, c) in enumerate([('Set up the machine', 'Handles level with mid-chest', '#FF6B2C'), ('Feel it in', 'Chest, front shoulders, triceps', '#F2B53A'), ('Breathing', 'Out as you press, in as you return', '#5C9DFF'), ('Common mistake', 'Shoulders rolling off the pad', '#E5484D')]))
S_SETS = t('1 of 6 · Push A', 20, 70, 15, '#9A958F') + t('Chest press', 20, 118, 36, g=True) + t('25', 20, 222, 96, '#5C9DFF', True) + t('kg', 136, 222, 34, '#5C9DFF', True) + t('Weight', 62, 278, 14, '#9A958F') + t('Reps', 208, 278, 14, '#9A958F') + ''.join(t(i + 1, 28, 335 + i * 92, 20, '#9A958F', True) + box(56, 294 + i * 92, 136, 76, 20, '#1A1A1C') + t('25 kg', 72, 332 + i * 92, 25, g=True) + t('last 22.5', 72, 354 + i * 92, 12.5, '#9A958F') + box(202, 294 + i * 92, 84, 76, 20, '#1A1A1C') + t('10', 218, 332 + i * 92, 25, g=True) + t('last 10', 218, 354 + i * 92, 12.5, '#9A958F') + (box(296, 294 + i * 92, 74, 76, 20, '#5C9DFF') + chk(333, 333 + i * 92, k=1.5) if i < 2 else box(297, 295 + i * 92, 72, 74, 20, 'none', 'stroke="#6E6A66" stroke-width="2"') + chk(333, 333 + i * 92, '#6E6A66', 1.3)) for i in range(3)) + t('Reps left on the last set?', 20, 612, 16, w=600) + ''.join(box(20 + i * 120, 630, 110, 60, 20, '#5C9DFF' if i == 1 else '#1A1A1C') + t(s, 75 + i * 120, 668, 23, '#0B0B0C' if i == 1 else '#F5F2EE', True, a='middle') for i, s in enumerate(['4+', '2–3', '0–1'])) + box(20, 736, 168, 60, 20, 'none', 'stroke="#6E6A66" stroke-width="1.5"') + t('Machine taken', 104, 772, 16, w=600, a='middle') + box(202, 736, 168, 60, 20, 'none', 'stroke="#6E6A66" stroke-width="1.5"') + t('Hurts', 286, 772, 16, w=600, a='middle')
S_REST = t('Rest', 195, 150, 22, '#9A958F', w=500, a='middle') + '<circle cx="195" cy="330" r="140" fill="none" stroke="#232326" stroke-width="18"/><circle id="rest" cx="195" cy="330" r="140" fill="none" stroke="#4CB07A" stroke-width="18" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="30" transform="rotate(-90 195 330)"/>' + t('1:24', 195, 354, 78, g=True, a='middle', extra='id="clock"') + ''.join(box(85 + i * 116, 510, 104, 58, 19, 'none', 'stroke="#6E6A66" stroke-width="1.5"') + t(s, 137 + i * 116, 545, 17, g=True, a='middle') for i, s in enumerate(['−15 s', '+15 s'])) + box(20, 620, 350, 84, 24) + t('Next up · set 2', 40, 652, 14, '#9A958F') + t('25 kg × 8–10', 40, 684, 26, g=True) + box(20, 720, 350, 68, 22, '#4CB07A') + t('Skip rest, start set 2', 195, 761, 19, '#0B0B0C', True, a='middle')
S_NEXT = t('Friday · Push A · Week 3', 20, 72, 14, '#9A958F') + t('Session done', 20, 116, 38, g=True) + ''.join(box(20 + i * 120, 146, 110, 88, 22) + t(a, 34 + i * 120, 188, 25, g=True) + t(b, 34 + i * 120, 214, 13, '#9A958F') for i, (a, b) in enumerate([('48 min', 'Time'), ('18', 'Working sets'), ('6,240', 'kg lifted')])) + box(20, 250, 350, 84, 24, '#F2B53A') + t('New record', 40, 284, 15, '#0B0B0C', w=600) + t('Chest press: 27.5 kg', 40, 313, 23, '#0B0B0C', True) + t('Next time', 20, 382, 18, w=650) + ''.join(t(a, 20, 428 + i * 62, 16, '#C9C4BE') + t(b, 370, 428 + i * 62, 17, c, True, a='end') + box(20, 449 + i * 62, 350, 1, 0, '#2A2A2D') for i, (a, b, c) in enumerate([('Chest press', '+2.5 kg → 30', '#F2B53A'), ('Shoulder press', 'Stay at 15, beat 8 reps', '#C9C4BE'), ('Pec deck', '20 kg · range 12–17', '#F2B53A'), ('Rope pushdown', '15 kg · range 10–14', '#F2B53A'), ('Lateral raise', 'Stay at 2.5', '#C9C4BE')])) + box(20, 732, 350, 66, 22, '#F2B53A') + t('Done', 195, 772, 20, '#0B0B0C', True, a='middle')

SCENES = [('ember', 'Tonight, decided.', 'Open Rep and the session is there: every exercise, the weight for each one, and what time you’ll be done.', 'The Today screen: Push A, six exercises with their weights', S_TODAY),
  ('ink', 'See it done right.', 'All 31 exercises come with a form video that loops inside the app, plus setup, steps, breathing and the mistakes to avoid.', 'An exercise screen with a form video and technique notes', S_VIDEO),
  ('pull', 'One tap per set.', 'Weight and reps are filled in, with last time’s numbers underneath. Tap the tick. Say how many reps you had left.', 'Logging sets of chest press', S_SETS),
  ('rest', 'Rest runs itself.', 'The timer starts when you tick a set and stays on your lock screen. Two buzzes mean go.', 'The rest timer counting down', S_REST),
  ('legs', 'Next time, heavier.', 'Hit the top of the range on every set and the weight goes up. Struggle twice and it drops 10% so you can rebuild.', 'The session summary with next session’s weights', S_NEXT)]
stage = f'<section class="stage" style="--n:{len(SCENES)}" aria-label="How a session works"><div class="pin">' + ''.join(f'<article class="scene" style="--bg:var(--{c})"><div>{MARK}<h2>{h}</h2><p>{p}</p></div>{screen(a, s)}</article>' for c, h, p, a, s in SCENES) + '<div class="dots" role="group" aria-label="Jump to a step">' + ''.join(f'<button type="button" aria-label="{h}"></button>' for _, h, *_ in SCENES) + '</div></div></section>'

FEATURES = [('Set up', 'ember', [('Your days and hour', 'Pick when you train. Finish times follow from it.'), ('Your gym’s machines', 'Untick what’s missing and Rep swaps in one for the same muscle.'), ('Your plates and sleds', 'Set the smallest plate, sled weight and add-on weight, so targets are loadable.')]),
  ('Train', 'pull', [('Guided warm-up', 'A cardio timer, mobility moves to tick off, and two light sets on the first machine.'), ('Form videos', 'Muted and looping. Loop just the demo part, or paste your own link.'), ('First-session calibration', 'Tell it how many reps you had left and your next set adjusts.'), ('Plate math', 'Leg press, hack squat and high row show the plates for each side.'), ('Machine taken?', 'Swap to another exercise for the same muscle, for today or for good.'), ('Something hurts?', 'Flag it. That exercise stops adding weight until you clear the flag.'), ('Seat settings', 'Save “seat 4” once and see it every time.'), ('Cool-down', 'Timed stretches, left side then right.')]),
  ('Rest', 'rest', [('Starts by itself', 'Two minutes, 90 seconds or 60, depending on the exercise.'), ('On your lock screen', 'Add 15 seconds or skip without unlocking.'), ('Two buzzes, then Go', 'With headphones in, a short sound plays and your music dips.')]),
  ('Progress', 'legs', [('Automatic weight increases', 'Every number comes from what you did last time.'), ('Backs off when you need it', 'Two tough sessions in a row and the weight drops 10%.'), ('Ramp-in and deloads', 'Two easy weeks to start, and a lighter week offered every eighth week.'), ('Missed days', 'The next session in line runs. Nothing doubles up.'), ('Back after a break', 'A week away and it offers to restart at 90%.'), ('Health Connect', 'Connect it to see steps, sleep, resting heart rate and bodyweight.')]),
  ('Plan', 'pull', [('Edit any day', 'Reorder, swap, add or remove exercises. Change sets, reps and rest.'), ('Honest session length', 'The finish time updates as you edit.')]),
  ('Eat', 'kcal', [('Your meal plan', 'Load your own from a file. It stays on your phone.'), ('Recipes', 'Ingredients, macros and steps.'), ('Eating out', 'See how much that meal needs to cover to stay on target.'), ('Shopping and water', 'A weekly list to tick off, and a glass counter.')])]
_feat = {n: (i, c, items) for i, (n, c, items) in enumerate(FEATURES)}
def grp(n):
    i, c, items = _feat[n]
    return f'<details class="grp" open style="--c:var(--{c});--o:{i}"><summary><h3>{n}</h3></summary><ul>' + ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in items) + '</ul></details>'
feats = '<div class="feats">' + ''.join('<div class="fcol">' + ''.join(map(grp, col)) + '</div>' for col in (('Set up', 'Rest', 'Plan'), ('Train',), ('Progress', 'Eat'))) + '</div>'

MEALS = [('Oats, milk and banana', 520, 18), ('Chicken wrap', 640, 42), ('Peanut butter toast and milk', 450, 18), ('Rice, dal and 4-egg bhurji', 860, 41), ('Milk and a banana', 250, 9)]
meals = ''.join(f'<li><button class="meal" type="button" aria-pressed="{"true" if i < 2 else "false"}" data-k="{k}" data-p="{p}">{TICK}<span>{n}<small>{k} kcal · {p} g protein</small></span></button></li>' for i, (n, k, p) in enumerate(MEALS))

def exlist(root):
    return '<div class="exs">' + ''.join(f'<section style="--c:var(--{c})"><h3>{n}</h3>' + ''.join(f'<a href="{root}exercises/{slug(i)}/">{E(EX[i]["name"])}<small>{start_text(EX[i])}</small></a>' for i in EX if META[i][1] in ms) + '</section>' for n, c, ms in GROUPS) + '</div>'

CALC = f'''<div class="calc"><form id="calc"><div class="two"><div><label for="kg">Weight used (kg)</label><input id="kg" name="kg" type="number" inputmode="decimal" min="0" step="any" value="25"></div><div><label for="step">Smallest jump (kg)</label><input id="step" name="step" type="number" inputmode="decimal" min="0" step="any" value="2.5"></div></div>
<fieldset><legend>Target rep range, low and high</legend><div class="two"><input name="lo" type="number" inputmode="numeric" min="1" value="8" aria-label="Low end of the rep range"><input name="hi" type="number" inputmode="numeric" min="1" value="10" aria-label="High end of the rep range"></div></fieldset>
<fieldset><legend>Reps you got on each set</legend><div class="two" style="--k:3">{''.join(f'<input name="r" type="number" inputmode="numeric" min="0" value="10" aria-label="Reps on set {i}">' for i in (1, 2, 3))}</div></fieldset>
<fieldset><legend>Reps left in the tank on the last set</legend><div class="two" style="--k:3">{''.join(f'<label class="chip"><input type="radio" name="rir" value="{v}"{" checked" if v == "2-3" else ""}><span>{v.replace("-", "–")}</span></label>' for v in ("4+", "2-3", "0-1"))}</div></fieldset>
<label class="sw"><input type="checkbox" name="tough"> I also missed the low end last session, at this weight</label></form>
<output id="out" for="calc" aria-live="polite"><span>Next session</span><b><i>27.5</i><small>kg</small></b><p>Up 2.5 kg: 10 on every set with reps to spare.</p></output></div>'''

FAQ = [('Is Rep free?', 'Yes. There’s no subscription, no account and no ads.'),
  ('Does it work on iPhone?', 'There’s an iPhone version, but it isn’t in the App Store. The code is on GitHub, and you install it yourself with a Mac and Xcode. The download here is for Android 12 and newer.'),
  ('Why isn’t it on Google Play?', 'You download the APK from GitHub and open it to install. Android asks you to allow installs from your browser the first time. New versions install over the old one and keep your history.'),
  ('Is it good for beginners?', 'It’s built for people who want to be told what to do. Start weights are light, the first two weeks use two sets per exercise, and every exercise has a video and written steps. If you have an injury or a medical condition, check with a professional first.'),
  ('Does it use free weights?', 'No. The program is machines and cables only, plus a couple of bodyweight moves. That makes it simple to learn and easy to train alone.'),
  ('How does it choose my weight?', 'Each exercise has a light starting weight. In your first session you say how many reps you had left, and the next set adjusts. After that, the weight moves only on what you log.'),
  ('Does it work without internet?', 'Logging, the timer and your plan all work offline. The form videos stream from YouTube, so those need a connection.'),
  ('Where is my data kept?', 'On your phone. There’s no Rep server and no account.')]

app_schema = {'@type': 'MobileApplication', '@id': SITE + '#app', 'name': 'Rep', 'url': SITE, 'description': 'A free Android gym app that tells you what to lift, shows the form, times your rest and works out your next weight.', 'operatingSystem': 'Android 12+', 'applicationCategory': 'HealthApplication', 'downloadUrl': APK, 'image': SITE + 'og.png', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}
bar = lambda x, y, w, h, cls='', o='': f'<rect class="plate {cls}" data-x="{x + w / 2}" x="{x}" y="{y}" width="{w}" height="{h}" {o}/>'
hero_svg = '<svg viewBox="12 36 84 36" aria-hidden="true">' + bar(43, 51, 22, 6) + bar(38, 38, 6, 32) + bar(64, 38, 6, 32) + bar(30, 44, 6, 20) + bar(72, 44, 6, 20) + ''.join(f'<g class="extra" style="opacity:0;transition:opacity .2s">{bar(a, y, 4, h)}{bar(b, y, 4, h)}</g>' for a, b, y, h in ((24, 80, 46, 16), (18, 86, 48, 12), (12, 92, 50, 8))) + '</svg>'
home = f'''<section class="hero"><button class="lift" type="button" aria-label="Lift the dumbbell">{hero_svg}<span class="tally"><b></b><span>Tap to do a rep</span></span></button>
<h1><span class="l" style="--i:0"><span>The gym app that</span></span> <span class="l" style="--i:1"><span>tells you what to lift.</span></span></h1>
<p class="lead">Rep picks tonight’s session, shows you the form, times your rest and works out your next weight.</p><div class="cta"><a class="btn" data-get href="{APK}">Download for Android</a><a class="btn alt" href="#tour">Watch the tour</a></div><p class="fine">Free. No account, no ads. Android 12 or newer.</p></section>
{stage}
<section class="band" id="features"><h2 class="rv">Everything it does.</h2>{feats}</section>
<section class="band eat"><div class="rv"><h2>Training is half of it.</h2><p class="lead">Load your own meal plan and tick meals off as you eat. Calories and protein fill up as you go. Try it: these are sample meals.</p></div>
<div class="meals rv"><div class="rings"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" stroke="#232326"/><circle id="rk" cx="60" cy="60" r="52" stroke="#F0A868" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="59"/><circle cx="60" cy="60" r="36" stroke="#232326"/><circle id="rp" cx="60" cy="60" r="36" stroke="#F2B53A" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="50"/></svg><div><b id="k" style="color:var(--kcal)">1,160</b> <small>of 2,800 kcal</small><br><b id="p" style="color:var(--legs)">60 g</b> <small>of 120 g protein</small></div></div><ul>{meals}</ul></div></section>
<section class="band"><h2 class="rv">What should you lift next?</h2><p class="lead">These are the app’s real rules. Put in your last session and see what Rep would do. <a href="@/what-weight-should-i-lift/">How the rules work</a></p>{CALC}</section>
<section class="band" id="tour"><h2 class="rv">The whole app in 98 seconds.</h2><div class="tour rv"><video controls preload="none" playsinline poster="@/tour.jpg" width="1280" height="720" aria-label="Video tour of every Rep feature"><source src="@/rep-tour.mp4" type="video/mp4"></video></div></section>
<section class="band"><h2 class="rv">31 exercises, explained.</h2><p class="lead">Every exercise in the app has a guide: how to set the machine, how to do the rep, and what to avoid. They all fit together in a <a href="@/machine-only-workout-plan/">six-day machine-only plan</a>.</p>{exlist('@/')}</section>
<section class="band faq" id="faq"><h2>Questions</h2><div>{''.join(f'<details name="faq"><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)}</div></section>
{end('Zero thinking at the gym.')}'''
page('', 'Rep: the free gym app that tells you what to lift', 'Free Android gym app. Rep picks tonight’s workout, shows form videos, times your rest and works out your next weight. No account, no ads.', home,
     [{'@type': 'WebSite', '@id': SITE + '#site', 'name': 'Rep', 'url': SITE}, app_schema])

# ---------- exercise guides
ways = {}
for d, name, kind, _ in DAYS:
    for i, sets, lo, hi, rest in PROGRAM.get(d, []): ways.setdefault(i, []).append((name, sets, lo, hi, rest))
for i, e in EX.items():
    short, mus, muscles = META[i]; gname, col, _ = group(i); alts = [a for a in SWAPS[mus] if a != i][:3]; use = ways.get(i); name = e['name']; low = name[0].lower() + name[1:] if not name.startswith('Captain') else name
    title = f'{name}: setup, form and mistakes'; title = title if len(title) <= 65 else f'{name}: form guide'
    desc = f'How to do the {low}: set up the machine, follow {len(e["steps"])} simple steps and avoid common mistakes. Works {muscles.lower()}.'
    if len(desc) > 160: desc = f'How to do the {low}: setup, {len(e["steps"])} simple steps and common mistakes. Works {muscles.lower()}.'
    if e['startKg']: prog = f'Rep starts you at {start_text(e)}, which is light on purpose. Machines vary between gyms, so pick a weight that leaves three or four reps in the tank. When you hit the top of the rep range on every set with two or more reps to spare, add {fmt(e["increment"])} kg{" per side" if e["perSide"] else ""}.'
    else: prog = 'This one uses your bodyweight. When you hit the top of the rep range on every set with two or more reps to spare, aim for one more rep next time.'
    if use: prog += ' In Rep’s plan it’s ' + ' and '.join(f'{s} sets of {lo}–{hi} with {rest_text(r)} rest on {n}' for n, s, lo, hi, r in use) + '.'
    if e['startKg'] and e['increment'] > .1 * e['startKg']: prog += f' That’s a big jump at light weights, so first build to {(use[0][3] + 2) if use else "two extra"} reps.'
    facts = [('Works', muscles), ('Start at', start_text(e))] + ([('Do', f'{use[0][1]} × {use[0][2]}–{use[0][3]}'), ('Rest', rest_text(use[0][4]))] if use else [])
    path = f'exercises/{slug(i)}/'
    body = f'''<div style="--c:var(--{col})"><header class="gh"><nav class="crumb" aria-label="Breadcrumb"><a href="@/">Rep</a><span>/</span><a href="@/exercises/">Exercises</a><span>/</span><span>{gname}</span></nav><h1>{E(name)}</h1><dl>{''.join(f'<div><dt>{a}</dt><dd>{E(b)}</dd></div>' for a, b in facts)}</dl></header>
<div class="band gb"><div><section><h2>Set it up</h2><p>{E(e['setup'])}</p></section><section><h2>Do the rep</h2><ol class="steps">{''.join(f'<li><span>{E(s)}</span></li>' for s in e['steps'])}</ol></section><section><h2>How heavy, and when to add weight</h2><p>{prog}</p><p class="note"><a href="@/what-weight-should-i-lift/">Work out your next weight</a></p></section></div>
<div><section><button class="yt" type="button" data-id="{E(e['youtubeId'])}" data-t="{E(name)} form video"><i></i>Play the form video<small>Loads from YouTube</small></button></section><section><h2>Common mistakes</h2><ul class="miss">{''.join(f'<li>{E(m)}</li>' for m in e['mistakes'])}</ul></section><section><h2>Where you’ll feel it</h2><p>{E(e['feelIt'])}</p><p class="note">Breathing: {E(e['breathing'][0].lower() + e['breathing'][1:])}</p></section><section><h2>Machine taken?</h2><ul class="links">{''.join(f'<li><a href="@/exercises/{slug(a)}/">{E(EX[a]["name"])}</a></li>' for a in alts)}</ul></section></div></div>
{end('Take this to the gym.', 'Rep loops this video next to your sets and remembers your weight.', col)}</div>'''
    page(path, title, desc, body, [crumbs(('Rep', ''), ('Exercises', 'exercises/'), (name, path))])

page('exercises/', 'Gym machine guide: how to use 31 machines and cables', 'How to use 31 gym machines and cable exercises: seat setup, step-by-step form, common mistakes and a light starting weight for each one.',
     f'<section class="band guide"><h1>How to use the machines at your gym.</h1><p class="lead">Setup, steps, mistakes and a light starting weight for 31 machine and cable exercises. Pick the one in front of you.</p>{exlist("@/")}<p class="note">Starting weights are Rep’s defaults. They’re light on purpose, and machines differ between gyms.</p></section>' + end('Take these to the gym.', 'Rep shows the right one at the right time, with your weight filled in.'),
     [crumbs(('Rep', ''), ('Exercises', 'exercises/'))])

# ---------- the program
tables = ''
for d, name, kind, focus in DAYS:
    if d not in PROGRAM: continue
    col = {'push': 'ember', 'pull': 'pull', 'legs': 'legs'}[kind]; wd = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][int(d) - 1]
    tables += f'<section class="day" style="--c:var(--{col})"><h2>{name}</h2><p>{wd}. {focus}.</p><table><thead><tr><th>Exercise</th><th>Sets × reps</th><th>Rest</th></tr></thead><tbody>' + ''.join(f'<tr><td><a href="@/exercises/{slug(i)}/">{E(EX[i]["name"])}</a></td><td>{s} × {lo}–{hi}</td><td>{rest_text(r)}</td></tr>' for i, s, lo, hi, r in PROGRAM[d]) + '</tbody></table></section>'
page('machine-only-workout-plan/', 'Machine-only push pull legs: a 6-day workout plan', 'A six-day push pull legs plan using only machines and cables. Sets, reps, rest times and how to add weight, with a form guide for each exercise.',
     f'''<section class="band guide"><h1>Machine-only push pull legs.</h1><p class="lead">Six days, machines and cables only, about 50 minutes a session. No barbells, no spotter. This is the plan Rep runs.</p><div class="days">{tables}</div>
<section class="rules"><h2>How to run it</h2><ol class="steps" style="--c:var(--ember)"><li><span>For the first two weeks, do two sets of everything. Learn the machines.</span></li><li><span>From week three, do the full sets in the tables.</span></li><li><span>When every set hits the top of the rep range with reps to spare, go up by the smallest jump the machine has.</span></li><li><span>If you fall short of the range two sessions running, drop the weight by 10% and build back.</span></li><li><span>Every eighth week, go lighter: two sets at about 60% of your usual weights.</span></li><li><span>Miss a day? Do the next session in line. Don’t double up.</span></li></ol><p class="note">General guidance, not medical advice. If you’re injured or new to exercise with a health condition, talk to a professional first.</p></section></section>
{end('Let Rep run it.', 'The whole plan, already in the app, with your weights filled in.')}''', [crumbs(('Rep', ''), ('Machine-only workout plan', 'machine-only-workout-plan/'))])

page('what-weight-should-i-lift/', 'What weight should I lift next? Free calculator', 'Enter your last session and see whether to add weight, stay or back off. A free progressive overload calculator that uses simple, clear rules.',
     f'''<section class="band guide"><h1>What weight should I lift next?</h1><p class="lead">Put in your last session for one exercise. You’ll get the weight for next time, and the reason.</p>{CALC}
<section class="rules"><h2>The rules</h2><ol class="steps" style="--c:var(--ember)"><li><span><b>Go up</b> when every set reached the top of your rep range and you had at least two reps left.</span></li><li><span><b>Stay, and aim for two more reps</b> when the next jump is more than 10% of the weight. Small muscles on big weight stacks need this.</span></li><li><span><b>Stay</b> when you hit the top but it was close to your max. Own it first.</span></li><li><span><b>Stay, and beat last time by a rep</b> when you’re inside the range.</span></li><li><span><b>Drop 10%</b> when a set fell below the range two sessions in a row at the same weight.</span></li></ol><p class="note">Never lifted this before? Pick a weight that leaves three or four reps in the tank, then use the calculator. <a href="@/exercises/">See light starting weights for 31 machines</a>.</p></section></section>
{end('Or never work it out again.', 'Rep does this for every exercise, every session.')}''',
     [crumbs(('Rep', ''), ('Weight calculator', 'what-weight-should-i-lift/')), {'@type': 'WebApplication', 'name': 'Next weight calculator', 'url': SITE + 'what-weight-should-i-lift/', 'applicationCategory': 'HealthApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}])

page('404.html', 'Page not found · Rep', 'That page isn’t here. Head back to the Rep home page, or look through the exercise guides instead.', f'<section class="band guide"><h1>No rep there.</h1><p class="lead">That page doesn’t exist. <a href="{SITE}">Go to the home page</a> or <a href="{SITE}exercises/">find an exercise</a>.</p></section>' + end('Get Rep instead.'), js=False, index=False)
p404 = DIST / '404.html'; p404.write_text(p404.read_text().replace('"./', f'"{SITE}'))  # served at any depth, so links are absolute

(DIST / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{p}</loc></url>\n' for p in PAGES) + '</urlset>\n')
(DIST / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n')
(DIST / '.nojekyll').touch()
print(f'{len(PAGES)} pages for {SITE}')
