"""Charts and tables for content/light-railways-england (run from repo root). Figure numbers are set in FIG below."""
import sys
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import bars, cols, tbl, esc
from pathlib import Path
OUT = Path('/home/user/repoapp/content/light-railways-england')
def w(kind, name, s): (OUT / kind / f'{name}.html').write_text(s)

# Figure numbers (match body.html order)
F = dict(lead=0, cost=14, life=13, middy_plan=2, middy_dec=3, swold=5, wl_money=9, dorn=11)

# ---- cost per mile (£, as reported or derived) ----
w('figures', 'fig-cost', bars(F['cost'], 'Construction cost per mile',
  'Chester and Holyhead main line against light and branch lines. Lines marked capital or target show share capital or the promoters\' aim rather than final cost. Pounds per route mile.',
  [('Chester & Holyhead', 44000, '£44,000'), ('UK main-line avg, pre-1844', 34000, '£34,000'), ('Southwold (3 ft)', 10285, '£10,285'), ('Helston (capital)', 8235, '£8,235'), ('Buntingford (capital)', 7744, '£7,744'),
   ('K&ESR', 4651, '£4,651'), ('Mid-Suffolk (target)', 4500, '£4,500'), ('Dornoch (≈7 mi)', 4000, '≈£4,000')],
  'Sources: Chester &amp; Holyhead and main-line average;[12] Southwold;[11] Buntingford £106,871 subscribed over 13.8 mi;[5] Helston £70,000 over 8.5 mi;[6] K&amp;ESR;[4] Mid-Suffolk;[2] Dornoch £28,000 over about 7 mi.[8]', color='var(--s1)'))

# ---- lifespans ----
lines = [('Buntingford', 1863, 1965, 'var(--s1)'), ('Southwold (3 ft)', 1879, 1929, 'var(--s2)'), ('Helston', 1887, 1964, 'var(--s1)'),
         ('K&ESR', 1900, 1961, 'var(--s2)'), ('Dornoch', 1902, 1960, 'var(--s2)'), ('Wick &amp; Lybster', 1903, 1944, 'var(--s2)'), ('Mid-Suffolk', 1904, 1952, 'var(--s2)')]
x0, x1 = 1860, 1970; X = lambda y: 96 + (y - x0) / (x1 - x0) * 250
g = ''
for i, (n, a, b, c) in enumerate(lines):
    y = 8 + i * 22
    g += (f'<g tabindex="0" data-tip="{n.replace("&amp;","&")}: {a}–{b} ({b-a} years)"><title>{n.replace("&amp;","&")}: {a}–{b} ({b-a} years)</title>'
          f'<text x="90" y="{y+12}" text-anchor="end" class="lbl">{n}</text><rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="15" fill="{c}"/>'
          f'<text x="{X(b)+4:.1f}" y="{y+12}" class="val">{b-a} yr</text></g>')
H = 8 + len(lines) * 22 + 22
for yr in (1870, 1896, 1920, 1960):
    g += (f'<line x1="{X(yr):.1f}" x2="{X(yr):.1f}" y1="2" y2="{H-18}" stroke="var(--rule)" {"stroke-dasharray=\"3 3\"" if yr==1896 else ""}/>'
          f'<text x="{X(yr):.1f}" y="{H-5}" text-anchor="middle" class="axis">{yr}</text>')
w('figures', 'fig-life', f'<figure><figcaption><b>Figure {F["life"]}. How long the case-study lines lasted</b>From first opening to last closure. The dashed line marks the Light Railways Act of 1896; Buntingford and Helston were ordinary branches and are shown for comparison.</figcaption>'
  f'<div class="legend"><span><i style="background:var(--s2)"></i>Light railway or light-railway order</span><span><i style="background:var(--s1)"></i>Standard branch</span></div>'
  f'<svg viewBox="0 0 360 {H}" role="img" aria-label="Bar chart of each line\'s years of operation">{g}</svg><div class="fsrc">Sources: line histories.[2],[3],[4],[5],[6],[7],[8] Southwold was a company line of 1879 later run as a light railway; Helston and Wick &amp; Lybster closed to goods in 1964 and 1944.</div></figure>')

# ---- Mid-Suffolk planned vs built ----
w('figures', 'fig-middy-plan', bars(F['middy_plan'], 'Mid-Suffolk: the plan against what was built',
  'Route miles at each stage. The line never reached its main-line connections at either end.',
  [('Promoters, 1898', 50, '50 mi'), ('Order, 1900', 42, '42 mi'), ('Built to Laxfield', 19, '19 mi')],
  'Source: Mid-Suffolk Light Railway.[2]', color='var(--s2)'))
w('figures', 'fig-middy-dec', cols(F['middy_dec'], 'Mid-Suffolk: passenger bookings from the branch stations',
  'Bookings at the branch stations fell by a third in three years; in 1930 the whole line took £990.',
  [('1925', 3296, '3,296'), ('1928', 2162, '2,162')], 'Source: Mid-Suffolk Light Railway.[2]', color='var(--s2)'))
# ---- Southwold journeys ----
w('figures', 'fig-southwold', cols(F['swold'], 'Southwold Railway: passenger journeys a year',
  'Traffic was steady for the first decade and grew by about a third by 1900.',
  [('1880s', 76000, '76,000'), ('1900', 100000, '100,000')], 'Source: Southwold Railway, after Taylor and Tonks.[3]', color='var(--s2)'))
# ---- Wick & Lybster money ----
w('figures', 'fig-wl-money', bars(F['wl_money'], 'Wick and Lybster: who put up the money',
  'Contributions reported for the line, in pounds. Authorised share capital was only £30,000, so most of the money came as grants, advances and guarantees from public bodies.',
  [('Treasury grant', 25000, '£25,000'), ('Duke of Portland', 15000, '£15,000'), ('Caithness County Council', 15000, '£15,000'), ('Wick Corporation', 15000, '£15,000'),
   ('Highland Railway', 1000, '£1,000'), ('Pulteneytown Corp.', 1000, '£1,000')],
  'Source: Wick and Lybster Light Railway.[7] A further £5,000 Treasury loan was agreed in 1900; £8,000 of shares were unsubscribed in March 1900.', color='var(--s2)'))
# ---- Dornoch 1921 ----
w('figures', 'fig-dornoch', cols(F['dorn'], 'Dornoch: earnings against costs, 1921',
  'After modest profits the branch went into deficit in 1921, two years before the grouping.',
  [('Earnings', 4868, '£4,868'), ('Costs', 5612, '£5,612')], 'Source: Dornoch Light Railway.[8]', color='var(--s2)'))
print('charts ok')
