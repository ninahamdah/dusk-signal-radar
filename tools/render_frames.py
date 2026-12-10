#!/usr/bin/env python3
"""Render the 3 entry frames (1440x900) from data.js. v6: scaled range bars,
wrapped farm-plan text, FARM net/hour distribution panel on frame 3."""
import json, math, statistics, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = __file__.rsplit('/tools/', 1)[0]
s = open(f'{ROOT}/data.js').read()
rows = json.loads(s[s.index('{'):s.rindex('}') + 1])['rows']
farm = sorted([r for r in rows if r['verdict'] == 'FARM'], key=lambda r: -r['net_per_hour'])
# Exclusive percentile (type-6 / PERCENTILE.EXC) over FARM net/hour, from data.js.
_fv = sorted(r['net_per_hour'] for r in farm)
def pct_exc(p):
    h = (len(_fv) + 1) * p - 1; lo = max(0, math.floor(h)); hi = min(len(_fv) - 1, lo + 1)
    return _fv[lo] + (_fv[hi] - _fv[lo]) * (h - lo)
FARM_P25, FARM_MED, FARM_P75 = pct_exc(.25), pct_exc(.5), pct_exc(.75)
print(f'FARM net/h exclusive pct: P25 {FARM_P25:.4f} median {FARM_MED:.4f} P75 {FARM_P75:.4f} n={len(_fv)}')
BG, CARD, LINE = (8, 10, 18), (24, 28, 44), (43, 51, 80)
FG, MUT, ORG, GRN, RED, YEL = (238, 241, 248), (159, 176, 207), (255, 184, 107), (126, 226, 160), (255, 143, 163), (255, 209, 102)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(sz, bold=False): return ImageFont.truetype(FB if bold else FR, sz)
def money(v): return f"${v/1e9:.2f}B" if v >= 1e9 else f"${v/1e6:.1f}M" if v >= 1e6 else f"${v/1e3:.1f}K"
VC = {'FARM': GRN, 'THIN': YEL, 'SKIP': RED}

def canvas():
    im = Image.new('RGB', (1440, 900), BG); return im, ImageDraw.Draw(im)

def rangebar(d, x, y, w, lo, hi, mid, axis_lo, axis_hi, h=13):
    """P25-P75 bar on a shared log axis; white tick = point estimate."""
    d.rounded_rectangle([x, y, x + w, y + h], 6, fill=(43, 51, 80))
    pos = lambda v: x + w * (math.log10(max(v, axis_lo)) - math.log10(axis_lo)) / (math.log10(axis_hi) - math.log10(axis_lo))
    d.rectangle([pos(lo), y, max(pos(hi), pos(lo) + 3), y + h], fill=ORG)
    d.rectangle([pos(mid) - 2, y - 3, pos(mid) + 2, y + h + 3], fill=(255, 255, 255))

def table(d, data, y0, axis_lo, axis_hi, axis_label):
    cols = [(48, '#'), (104, 'Protocol'), (560, 'TVL'), (700, 'Odds'), (800, 'Implied'), (945, 'P25-P75 (log)'), (1210, 'Verdict net/h')]
    for x, t in cols: d.text((x, y0), t, font=f(19, True), fill=MUT)
    d.text((945, y0 + 24), axis_label, font=f(14), fill=MUT)
    y = y0 + 48
    for r in data:
        d.line([48, y - 6, 1392, y - 6], fill=LINE)
        d.text((48, y), str(r['rank']), font=f(20), fill=FG)
        d.text((104, y), r['name'][:32], font=f(20, True), fill=FG)
        d.text((560, y), money(r['tvl_usd']), font=f(20), fill=FG)
        d.text((700, y), f"{r['token_odds']*100:.0f}%", font=f(20), fill=FG)
        d.text((800, y), money(r['implied_value_usd']), font=f(20, True), fill=ORG)
        rangebar(d, 945, y + 2, 220, r['p25_usd'], r['p75_usd'], r['implied_value_usd'], axis_lo, axis_hi)
        d.text((945, y + 20), f"{money(r['p25_usd'])}-{money(r['p75_usd'])}", font=f(14), fill=MUT)
        d.text((1210, y), f"{r['verdict']} ${r['net_per_hour']:.2f}/h", font=f(20, True), fill=VC[r['verdict']])
        y += 46
    return y

# Frame 1 — board / hero cover
im, d = canvas()
d.text((48, 36), 'Dusk Signal Radar', font=f(52, True), fill=FG)
d.text((48, 102), '198 ranked · 758 accounted · watchlist 40/40 · live filters', font=f(22), fill=MUT)
d.rounded_rectangle([48, 140, 1392, 292], 16, fill=CARD, outline=LINE)
d.text((76, 158), 'FARM DECISION · median net', font=f(19, True), fill=MUT)
d.text((76, 186), '$73.21/hour', font=f(54, True), fill=ORG)
d.text((76, 252), '106 FARM rows · $5,000 ticket · costs deducted', font=f(19), fill=MUT)
d.text((560, 158), 'TOP PICK', font=f(19, True), fill=MUT)
d.text((560, 186), 'Katana DEX #83', font=f(36, True), fill=FG)
d.text((560, 232), '$293.40/hour', font=f(40, True), fill=GRN)
d.text((985, 158), 'FARM net/h P25-P75 excl. (axis $0-$300)', font=f(17, True), fill=MUT)
# hero bar scaled 0..300, white tick = median
hx, hw = 985, 380
d.rounded_rectangle([hx, 196, hx + hw, 212], 8, fill=(43, 51, 80))
d.rounded_rectangle([hx + hw * FARM_P25 / 300, 196, hx + hw * FARM_P75 / 300, 212], 8, fill=ORG)
d.rectangle([hx + hw * FARM_MED / 300 - 2, 190, hx + hw * FARM_MED / 300 + 2, 218], fill=(255, 255, 255))
d.text((hx, 224), f'${FARM_P25:.2f} — ${FARM_P75:.2f}', font=f(18, True), fill=FG)
d.text((hx + 190, 224), f'tick = median ${FARM_MED:.2f}', font=f(16), fill=MUT)
chips = ['Odds 0.864/0.712 recount pending', 'Value miss 3.12x/2.90x', 'Evidence per term kept/dropped', 'Ledger 198+416+144=758']
x = 48
for c in chips:
    w = d.textlength(c, font=f(17, True)) + 28
    d.rounded_rectangle([x, 308, x + w, 346], 19, fill=(22, 37, 28), outline=(53, 84, 63))
    d.text((x + 14, 318), c, font=f(17, True), fill=(191, 232, 203)); x += w + 14
d.text((48, 362), 'Search protocol   |   All verdicts   |   All categories   |   Sort: implied value   |   198 of 198 rows', font=f(20), fill=MUT)
y = table(d, rows[:9], 398, 1e6, 6e7, 'axis $1M — $10M — $60M · white tick = implied')
d.text((48, y + 14), 'Rank = implied value, not farm return: 7 of top 10 SKIP, first FARM #5.', font=f(20), fill=ORG)
im.save(f'{ROOT}/screenshots/01-board.png')

# Frame 2 — detail
im, d = canvas()
r = rows[4]
d.text((48, 36), r['name'], font=f(52, True), fill=FG)
d.text((48, 102), '#5 · Prediction Market · Polygon', font=f(22), fill=MUT)
d.text((48, 136), money(r['implied_value_usd']), font=f(58, True), fill=ORG)
rangebar(d, 48, 212, 560, r['p25_usd'], r['p75_usd'], r['implied_value_usd'], 1e6, 6e7, 16)
d.text((48, 238), f"Implied value · P25 {money(r['p25_usd'])} – P75 {money(r['p75_usd'])} (log axis $1M-$60M, tick = implied)", font=f(18), fill=MUT)
d.text((48, 272), f"TVL {money(r['tvl_usd'])} · odds 90% · launch {money(r['launch_value_usd'])}", font=f(21), fill=FG)
d.text((48, 304), 'FARM $31.49/hour · 9 costed steps · $5,000 ticket', font=f(21), fill=FG)
d.rounded_rectangle([820, 136, 1392, 330], 16, fill=CARD, outline=LINE)
d.text((848, 154), 'Era-drift evidence', font=f(26, True), fill=FG)
for i, t in enumerate(['Blind AUC 0.8643 (n=305)', 'Walk-forward AUC 0.7123 (n=259)',
                       'Train to 13 Jan 2025 · test from 23 Jan 2025',
                       '14 variants peaked WF 0.7211 · recount pending']):
    d.text((848, 196 + i * 32), t, font=f(20), fill=YEL if i == 3 else MUT)
d.text((48, 352), 'Comparables — nearest TVL', font=f(30, True), fill=FG)
comp = sorted([x for x in rows if x['slug'] != r['slug']],
              key=lambda x: abs(math.log(x['tvl_usd'] / r['tvl_usd'])))[:5]
y = table(d, comp, 398, 1e6, 6e7, 'axis $1M — $10M — $60M · white tick = implied')
d.text((48, y + 10), 'Costed farm plan — 9 steps, $5,000 ticket, 15% drop share', font=f(28, True), fill=FG)
short = ['Verify official app link; fresh wallet.',
         'Bridge/buy $5,000; ~$1.80 gas, 9 transactions.',
         'Deposit unleveraged; keep TVL share measurable.',
         'Claim + restake weekly for 12 weeks; log claims.',
         'Second small interaction weekly.',
         'Track points/quests; stop below break-even.',
         'Week 12: withdraw principal, then rewards.',
         'Compare airdrop vs $31.80 all-in cost.',
         'Expected: $69.59 gross, $37.79 net, $31.49/h.']
sy = y + 56
for i, t in enumerate(short):
    cx = 48 + (i % 3) * 456; cy = sy + (i // 3) * 52
    lines = textwrap.wrap(f'{i+1}. {t}', 42)
    for j, ln in enumerate(lines[:2]):
        d.text((cx, cy + j * 22), ln, font=f(18), fill=MUT)
im.save(f'{ROOT}/screenshots/02-detail.png')

# Frame 3 — FARM sorted + distribution panel
im, d = canvas()
d.text((48, 36), 'Top FARM picks — sorted by net/hour', font=f(50, True), fill=FG)
d.text((48, 102), '106 FARM of 198 · median $73.21/h · best $293.40/h · $5,000 ticket', font=f(22), fill=MUT)
d.rounded_rectangle([48, 140, 1392, 252], 16, fill=CARD, outline=LINE)
d.text((76, 156), 'BEST PICK', font=f(19, True), fill=MUT)
d.text((76, 184), 'Katana DEX #83 — $293.40/hour', font=f(42, True), fill=GRN)
d.text((940, 168), 'Filter: FARM · Sort: net/hour', font=f(22, True), fill=FG)
d.text((940, 202), 'Watchlist 40/40 · 758 accounted', font=f(20), fill=MUT)
y = table(d, farm[:8], 272, 1e6, 1e7, 'axis $1M — $3M — $10M · white tick = implied')
# distribution panel fills lower third
vals = [x['net_per_hour'] for x in farm]
buckets = [(0, 50), (50, 100), (100, 150), (150, 200), (200, 250), (250, 300)]
counts = [sum(a <= v < b for v in vals) for a, b in buckets]
py = y + 18
d.rounded_rectangle([48, py, 1392, 868], 16, fill=CARD, outline=LINE)
d.text((76, py + 16), 'FARM net/hour distribution — 106 rows (planning number = median, best = upside)', font=f(23, True), fill=FG)
bx, bw, base = 110, 150, 840
for i, ((a, b), c) in enumerate(zip(buckets, counts)):
    h = max(6, c / max(counts) * 34)
    d.rounded_rectangle([bx + i * 175, base - h, bx + i * 175 + bw, base], 6, fill=GRN if a >= 100 else ORG)
    d.text((bx + i * 175 + bw / 2 - 14, base - h - 26), str(c), font=f(19, True), fill=FG)
    d.text((bx + i * 175 + 18, base + 8), f'${a}-{b}/h', font=f(16), fill=MUT)
d.text((76, py + 44), '30 of 106 FARM rows clear $100/h; top net/hour rows are small-TVL ($5-12M), so returns dilute fast if TVL grows.', font=f(19), fill=MUT)
im.save(f'{ROOT}/screenshots/03-filtered.png')
print('frames rendered', counts)
