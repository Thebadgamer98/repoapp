# ONE-SHOT (2026-12-14): generates figures, tables, lead map and refs for content/irish-railways.
# body.html and article.json are hand-written; this script writes only figures/, tables/, lead.svg, refs.json.
import os, sys, json, math
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content/irish-railways is the source of truth (REGEN=1 to override)")
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import *
ID = 'irish-railways'
D = ROOT / 'content' / ID
(D / 'figures').mkdir(parents=True, exist_ok=True); (D / 'tables').mkdir(exist_ok=True)

# ---------------- geography (approximate; maps are schematic) ----------------
P = dict(
 heuston=(53.3464,-6.2926), connolly=(53.3510,-6.2503), pearse=(53.3433,-6.2490), broadstone=(53.3542,-6.2744), harcourt=(53.3338,-6.2625),
 dunlaoghaire=(53.2943,-6.1356), bray=(53.2024,-6.0996), wicklow=(52.9800,-6.0400), enniscorthy=(52.5010,-6.5600), wexford=(52.3358,-6.4617), rosslare=(52.2528,-6.3358),
 kildare=(53.1569,-6.9117), portarlington=(53.1620,-7.1900), portlaoise=(53.0309,-7.3030), carlow=(52.8365,-6.9341), kilkenny=(52.6514,-7.2543), waterford=(52.2644,-7.1183),
 thurles=(52.6806,-7.8148), limjn=(52.4986,-8.2007), limerick=(52.6593,-8.6246), mallow=(52.1344,-8.6460), cork=(51.9020,-8.4580), cobh=(51.8500,-8.2950),
 killarney=(52.0592,-9.5026), tralee=(52.2703,-9.7043), dingle=(52.1408,-10.2689), listowel=(52.4467,-9.4856), ballybunion=(52.5122,-9.6700),
 athlone=(53.4256,-7.9386), ballinasloe=(53.3300,-8.2200), athenry=(53.2992,-8.7417), galway=(53.2735,-9.0468), castlerea=(53.7600,-8.4900), claremorris=(53.7228,-9.0000), westport=(53.7956,-9.5182),
 mullingar=(53.5255,-7.3438), longford=(53.7267,-7.7894), boyle=(53.9700,-8.3000), sligo=(54.2719,-8.4675),
 clifden=(53.4887,-10.0185), oughterard=(53.4260,-9.3177), newport=(53.8800,-9.5500), mulranny=(53.9050,-9.7700), achill=(53.9400,-9.9000),
 ennis=(52.8441,-8.9830), kilrush=(52.6400,-9.4833), kilkee=(52.6786,-9.6500), milltown=(52.8600,-9.3900),
 drogheda=(53.7157,-6.3486), dundalk=(54.0040,-6.4035), newry=(54.1778,-6.3380), portadown=(54.4247,-6.4410), lisburn=(54.5136,-6.0425), belfast=(54.5943,-5.9347), yorkrd=(54.6153,-5.9174),
 carrickfergus=(54.7160,-5.8060), larne=(54.8530,-5.8040), antrim=(54.7200,-6.2200), ballymena=(54.8620,-6.2757), coleraine=(55.1296,-6.6702), portrush=(55.2056,-6.6531),
 derry=(54.9954,-7.3001), strabane=(54.8266,-7.4665), omagh=(54.6012,-7.2965), dungannon=(54.5000,-6.7700), enniskillen=(54.3446,-7.6367), bundoran=(54.4785,-8.2788), manorhamilton=(54.3000,-8.1800),
 clones=(54.1800,-7.2300), castleblayney=(54.1200,-6.7400), cavan=(53.9908,-7.3606), armagh=(54.3503,-6.6528), warrenpoint=(54.1000,-6.2500), bangor=(54.6590,-5.6680),
 newcastle=(54.2145,-5.8930), downpatrick=(54.3267,-5.7167), letterkenny=(54.9500,-7.7333), stranorlar=(54.8000,-7.7667), donegal=(54.6528,-8.1105), killybegs=(54.6361,-8.4425), glenties=(54.7933,-8.2833),
 burtonport=(54.9833,-8.4333), buncrana=(55.1333,-7.4500), carndonagh=(55.2500,-7.2667), ballycastle=(55.2000,-6.2500), bushmills=(55.2050,-6.5200), dromod=(53.8700,-7.8800), belturbet=(54.1000,-7.4467),
 arigna=(54.0833,-8.1000), ballinamore=(54.0500,-7.8000), bantry=(51.6800,-9.4500), baltimore=(51.4833,-9.3667), skibbereen=(51.5500,-9.2667), drimoleague=(51.6600,-9.2500), dunmanway=(51.7200,-9.1100),
 bandon=(51.7467,-8.7400), clonakilty=(51.6233,-8.8700), macroom=(51.9067,-8.9667), dungarvan=(52.0880,-7.6230), fermoy=(52.1400,-8.2800), navan=(53.6528,-6.6814), howth=(53.3883,-6.0750),
 greenore=(54.0350,-6.1300), fintona=(54.5000,-7.3000), maguiresbridge=(54.3000,-7.4500), clogher=(54.4167,-7.1667), fivemiletown=(54.3833,-7.3167), dundrum=(53.2900,-6.2400),
 lisbellaw=(54.3300,-7.5500), pettigo=(54.5500,-7.8500), ballyshannon=(54.5000,-8.1800), newtownbutler=(54.1800,-7.3600), foynes=(52.6100,-9.1000), schull=(51.5267,-9.5453),
)
OUT = [  # Ireland coastline, clockwise from Malin Head (lat, lon); schematic
 (55.38,-7.37),(55.20,-6.99),(55.19,-6.72),(55.24,-6.51),(55.22,-6.15),(54.96,-5.99),(54.86,-5.80),(54.72,-5.81),(54.62,-5.92),(54.66,-5.67),(54.64,-5.53),
 (54.33,-5.49),(54.23,-5.66),(54.21,-5.88),(54.03,-6.13),(53.97,-6.30),(53.80,-6.22),(53.72,-6.24),(53.38,-6.05),(53.30,-6.13),(53.18,-6.08),(52.97,-5.99),(52.80,-6.15),
 (52.25,-6.33),(52.17,-6.36),(52.12,-6.93),(52.08,-7.62),(51.83,-8.00),(51.79,-8.26),(51.61,-8.53),(51.53,-8.95),(51.45,-9.82),(51.55,-9.85),(51.60,-10.20),(51.88,-10.35),
 (52.10,-10.45),(52.27,-10.17),(52.30,-9.90),(52.56,-9.93),(52.64,-9.48),(52.85,-9.43),(52.97,-9.43),(53.15,-9.27),(53.27,-9.05),(53.40,-10.24),(53.49,-10.02),(53.62,-9.88),
 (53.96,-10.21),(54.32,-10.00),(54.32,-9.35),(54.30,-8.77),(54.31,-8.57),(54.46,-8.45),(54.57,-8.45),(54.65,-8.70),(54.73,-8.76),(55.15,-8.28),(55.22,-7.98),(55.27,-7.63)]
BORDER = [(55.05,-7.27),(54.83,-7.47),(54.77,-7.62),(54.55,-7.85),(54.48,-8.09),(54.30,-7.88),(54.19,-7.72),(54.18,-7.23),(54.12,-6.95),(54.10,-6.75),(54.05,-6.38),(54.03,-6.18)]

def pl(*names): return [P[n] for n in names]

def irmap(lines, towns, key, note, bbox=None, size=(330, 420), pad=(26, 26), vs=1.0, kpos='tl', kw=215, border=False, alt='', cls='fig-map', land=True, shift=(0,0), reserve=0):
    pts = bbox or OUT
    la0 = min(p[0] for p in pts); la1 = max(p[0] for p in pts); lo0 = min(p[1] for p in pts); lo1 = max(p[1] for p in pts)
    cl = math.cos(math.radians((la0 + la1) / 2))
    W, H = size
    sc = min((W - 2*pad[0]) / ((lo1-lo0)*cl), (H - 2*pad[1] - reserve) / ((la1-la0)*vs))
    ox = (W - (lo1-lo0)*cl*sc)/2 + shift[0]; oy = (H - reserve - (la1-la0)*vs*sc)/2 + shift[1]
    def Pt(la, lo): return (ox + (lo-lo0)*cl*sc, oy + (la1-la)*vs*sc)
    s = f'<svg class="{cls}" viewBox="0 0 {W} {H}" role="img" aria-label="__ALT__"><rect width="{W}" height="{H}" fill="var(--water)" stroke="var(--rule)"/>'
    if land:
        s += '<polygon points="' + ' '.join('%.1f,%.1f' % Pt(*p) for p in OUT) + '" class="sm-land"/>'
    if border:
        s += '<polyline points="' + ' '.join('%.1f,%.1f' % Pt(*p) for p in BORDER) + '" fill="none" stroke="var(--hot)" stroke-width="1.2" stroke-dasharray="1 3"><title>Border (approximate)</title></polyline>'
    for pts_, c, title in lines:
        s += f'<polyline points="{" ".join("%.1f,%.1f" % Pt(*p) for p in pts_)}" class="{c}"><title>{esc(title)}</title></polyline>'
    for t in towns:
        name, la, lo, anc, bold = t[:5]; dy = t[5] if len(t) > 5 else 0
        x, y = Pt(la, lo); dx = 6 if anc == 'start' else -6
        s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" class="sm-town"/><text x="{x+dx:.1f}" y="{y+4+dy:.1f}" text-anchor="{anc}" class="sm-name"'
              f'{" style=&quot;font-weight:700&quot;" if bold else ""}>{esc(name)}</text>'.replace('&quot;', '"'))
    kh = 20 * len(key) + 6
    ky = H - kh - 14 if kpos == 'bl' else 10
    kx = 10 if kpos in ('tl', 'bl') else W - kw - 10
    s += f'<g transform="translate({kx},{ky})"><rect x="-4" y="-4" width="{kw}" height="{kh}" fill="var(--panel)" stroke="var(--rule)" opacity=".92"/>'
    for i, (c, lab) in enumerate(key):
        if c == 'border':
            s += f'<line x1="0" x2="22" y1="{i*20+8}" y2="{i*20+8}" stroke="var(--hot)" stroke-width="1.2" stroke-dasharray="1 3"/>'
        else:
            s += f'<line x1="0" x2="22" y1="{i*20+8}" y2="{i*20+8}" class="{c}"/>'
        s += f'<text x="28" y="{i*20+12}" class="sm-key">{esc(lab)}</text>'
    s += f'</g><text x="{W-8}" y="{H-5}" text-anchor="end" class="sm-sub">{esc(note)}</text></svg>'
    return s.replace('__ALT__', alt)

# ---------------- network lines ----------------
OPEN = [
 (pl('heuston','kildare','portlaoise','thurles','limjn','mallow','cork'), 'sm-built lead-thick', 'Dublin to Cork'),
 (pl('mallow','killarney','tralee'), 'sm-built', 'Mallow to Tralee'),
 (pl('limjn','limerick'), 'sm-built', 'Limerick Junction to Limerick'),
 (pl('connolly','drogheda','dundalk','newry','portadown','lisburn','belfast'), 'sm-built lead-thick', 'Dublin to Belfast'),
 (pl('kildare','portarlington','athlone','ballinasloe','athenry','galway'), 'sm-built lead-thick', 'Dublin to Galway'),
 (pl('athlone','castlerea','claremorris','westport'), 'sm-built', 'Athlone to Westport'),
 (pl('broadstone','mullingar','longford','boyle','sligo'), 'sm-built lead-thick', 'Dublin to Sligo'),
 (pl('connolly','dunlaoghaire','bray','wicklow','enniscorthy','wexford','rosslare'), 'sm-built lead-thick', 'Dublin to Rosslare Europort'),
 (pl('kildare','carlow','kilkenny','waterford'), 'sm-built', 'Dublin to Waterford'),
 (pl('limerick','ennis','athenry'), 'sm-built', 'Limerick to Athenry (reopened 2010)'),
 (pl('cork','cobh'), 'sm-built', 'Cork to Cobh'),
 (pl('yorkrd','carrickfergus','larne'), 'sm-built', 'Belfast to Larne'),
 (pl('yorkrd','antrim','ballymena','coleraine','derry'), 'sm-built', 'Belfast to Derry~Londonderry'),
 (pl('coleraine','portrush'), 'sm-built', 'Coleraine to Portrush'),
 (pl('belfast','bangor'), 'sm-built', 'Belfast to Bangor'),
]
CLOSED = [
 (pl('portadown','dungannon','omagh','strabane','derry'), 'sm-closed', 'Derry Road, closed 1965'),
 (pl('omagh','enniskillen','pettigo','bundoran'), 'sm-closed', 'Omagh to Bundoran, closed 1957'),
 (pl('sligo','manorhamilton','enniskillen'), 'sm-closed', 'Sligo, Leitrim and Northern Counties, closed 1957'),
 (pl('dundalk','castleblayney','clones','enniskillen'), 'sm-closed', 'Dundalk to Enniskillen, closed 1957'),
 (pl('galway','oughterard','clifden'), 'sm-closed', 'Galway to Clifden, closed 1935'),
 (pl('westport','newport','mulranny','achill'), 'sm-closed', 'Westport to Achill, closed 1937'),
 (pl('limerick','listowel','tralee'), 'sm-closed', 'Limerick to Tralee (North Kerry), passengers ended 1963'),
 (pl('cork','bandon','dunmanway','drimoleague','skibbereen','baltimore'), 'sm-closed', 'Cork to Skibbereen and Baltimore, closed 1961'),
 (pl('drimoleague','bantry'), 'sm-closed', 'Drimoleague to Bantry, closed 1961'),
 (pl('cork','macroom'), 'sm-closed', 'Cork to Macroom, closed 1953'),
 (pl('waterford','dungarvan','fermoy','mallow'), 'sm-closed', 'Waterford to Mallow, closed 1967'),
 (pl('belfast','downpatrick','newcastle'), 'sm-closed', 'Belfast and County Down, closed 1950'),
]
NARROW = [
 (pl('strabane','stranorlar','donegal','killybegs'), 'sm-prop', 'County Donegal Railways, 3 ft'),
 (pl('stranorlar','glenties'), 'sm-prop', 'County Donegal, Glenties branch'),
 (pl('derry','buncrana'), 'sm-prop', 'Lough Swilly to Buncrana'),
 (pl('derry','letterkenny','burtonport'), 'sm-prop', 'Lough Swilly to Letterkenny and Burtonport'),
 (pl('ennis','milltown','kilrush'), 'sm-prop', 'West Clare Railway, 3 ft'),
 (pl('tralee','dingle'), 'sm-prop', 'Tralee and Dingle, 3 ft'),
 (pl('dromod','ballinamore','belturbet'), 'sm-prop', 'Cavan and Leitrim, 3 ft'),
 (pl('portrush','bushmills'), 'sm-prop', 'Giant’s Causeway tramway'),
 (pl('maguiresbridge','fivemiletown'), 'sm-prop', 'Clogher Valley, 3 ft'),
]
KEY1 = [('sm-built lead-thick','Open today'),('sm-closed','Closed (broad gauge)'),('sm-prop','Closed 3 ft narrow gauge')]
T1 = [('Dublin',*P['connolly'],'start',True,2),('Belfast',*P['belfast'],'start',True,-4),('Cork',*P['cork'],'start',True,8),('Galway',*P['galway'],'end',True,2),
      ('Sligo',*P['sligo'],'end',True,0),('Derry',*P['derry'],'end',True,-4),('Limerick',*P['limerick'],'end',False,2),('Waterford',*P['waterford'],'start',False,8),
      ('Rosslare',*P['rosslare'],'end',False,8),('Westport',*P['westport'],'end',False,-2),('Tralee',*P['tralee'],'end',False,2),('Enniskillen',*P['enniskillen'],'end',False,2),
      ('Omagh',*P['omagh'],'end',False,0),('Clifden',*P['clifden'],'start',False,6),('Dundalk',*P['dundalk'],'start',False,2),('Killybegs',*P['killybegs'],'end',False,-2)]
ALT1 = ('Schematic map of Ireland. Solid lines mark the main lines still open: Dublin to Cork, Belfast, Galway, Sligo, Westport and Rosslare, with Cork to Tralee and Belfast to Derry. '
        'Dashed lines mark broad-gauge lines closed since 1935, notably the Derry Road, the Sligo–Enniskillen route and the West Cork lines, and dotted lines mark closed 3 ft narrow-gauge systems in Donegal, Clare, Kerry and Leitrim.')

lead = irmap(OPEN + CLOSED + NARROW, [t for t in T1 if t[0] in ('Dublin','Belfast','Cork','Galway','Sligo','Derry','Limerick','Waterford')], KEY1,
             'Schematic · alignments approximate', size=(330, 470), cls='lead-svg', alt='__ALT__', kpos='bl', kw=190, vs=1.0, reserve=70)
(D / 'lead.svg').write_text(lead)
LEADALT = ALT1
fig1 = ('<figure><figcaption><b>Figure 1. The Irish network, open and closed</b>The main lines that survive (solid) and the broad-gauge and narrow-gauge routes that closed between 1935 and the 1960s. '
        'The empty north-west and midlands are the legacy of the 1950s and 1960s closures. Schematic.</figcaption>' +
        irmap(OPEN + CLOSED + NARROW, T1, KEY1, 'Schematic · alignments approximate', size=(330, 500), kpos='bl', kw=200, alt=ALT1, reserve=70) + '</figure>')
(D / 'figures' / 'map1.html').write_text(fig1)

# ---------------- border map ----------------
bb = [(55.95,-8.80),(53.85,-5.55)]
bl = [
 (pl('connolly','drogheda','dundalk','newry','portadown','lisburn','belfast'), 'sm-built lead-thick', 'Dublin to Belfast'),
 (pl('yorkrd','antrim','ballymena','coleraine','derry'), 'sm-built', 'Belfast to Derry via Coleraine (former NCC)'),
 (pl('portadown','dungannon','omagh','strabane','derry'), 'sm-closed', 'Derry Road, closed 1965'),
 (pl('omagh','enniskillen','pettigo','bundoran'), 'sm-closed', 'Omagh to Bundoran, closed 1957'),
 (pl('dundalk','castleblayney','clones','enniskillen'), 'sm-closed', 'Dundalk to Enniskillen, closed 1957'),
 (pl('sligo','manorhamilton','enniskillen'), 'sm-closed', 'Sligo, Leitrim and Northern Counties, closed 1957'),
 (pl('strabane','stranorlar','donegal','killybegs'), 'sm-prop', 'County Donegal Railways'),
 (pl('stranorlar','glenties'), 'sm-prop', 'County Donegal, Glenties branch'),
 (pl('derry','letterkenny','burtonport'), 'sm-prop', 'Lough Swilly to Letterkenny and Burtonport'),
 (pl('derry','buncrana','carndonagh'), 'sm-prop', 'Lough Swilly to Buncrana and Carndonagh'),
 (pl('dromod','ballinamore','belturbet'), 'sm-prop', 'Cavan and Leitrim, 3 ft'),
]
bt = [('Belfast',*P['belfast'],'start',True,6),('Derry',*P['derry'],'end',True,-4),('Dundalk',*P['dundalk'],'start',False,6),('Portadown',*P['portadown'],'end',False,0),
      ('Omagh',*P['omagh'],'end',False,0),('Strabane',*P['strabane'],'end',False,-2),('Enniskillen',*P['enniskillen'],'end',False,4),('Clones',*P['clones'],'start',False,6),
      ('Letterkenny',*P['letterkenny'],'end',False,0),('Stranorlar',*P['stranorlar'],'start',False,6),('Killybegs',*P['killybegs'],'end',False,0),('Bundoran',*P['bundoran'],'end',False,2),
      ('Sligo',*P['sligo'],'end',False,0),('Coleraine',*P['coleraine'],'start',False,-4),('Burtonport',*P['burtonport'],'end',False,0),('Buncrana',*P['buncrana'],'start',False,-2),('Newry',*P['newry'],'end',False,4)]
fig5 = ('<figure><figcaption><b>Figure 5. The border and the north-west</b>Partition in 1921 put an international frontier across every cross-border line of the Great Northern, the County Donegal and the Lough Swilly. '
        'The 1953 Lough Swilly closure, the 1957 Great Northern closures and the 1959 County Donegal closure left the north-west with no railway at all. Schematic; the border is drawn approximately.</figcaption>' +
        irmap(bl, bt, [('sm-built lead-thick','Open today'),('sm-closed','Closed broad gauge'),('sm-prop','Closed 3 ft narrow gauge'),('border','Border (approximate)')],
              'Schematic · alignments approximate', bbox=bb, size=(330, 420), pad=(14, 14), kpos='tr', kw=170, border=True, vs=1.0,
              alt='Schematic map of the north of Ireland. The Dublin to Belfast line crosses the border near Newry. Dashed lines show the closed Derry Road from Portadown through Omagh and Strabane to Derry, the Omagh to Bundoran line, and the Sligo to Enniskillen route. Dotted lines show the closed narrow-gauge lines of County Donegal and the Lough Swilly company.') + '</figure>')
(D / 'figures' / 'map5.html').write_text(fig5)

# ---------------- charts ----------------
def figwrap(n, title, cap, svg, src):
    return f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>{svg}<div class="fsrc">{src}</div></figure>'

# Fig 2: company mileage
fig2 = bars(3, 'The main companies, by route miles', 'Route miles at or near the peak. The Great Southern and Western was about as large as the Great Northern and the Midland Great Western combined.',
 [('GS&WR (1919)',1148,'1,148'),('GNR(I) (1925)',617,'617'),('MGWR',538,'538'),('D&SER',161,'161'),('County Donegal',130.5,'130½'),('CB&SCR',94,'94'),('Lough Swilly',99,'99')],
 'Company figures as published for 1919–25; narrow-gauge totals include leased and worked lines. {{r:2,3,7}}')
(D / 'figures' / 'fig2.html').write_text(fig2)

# Fig 3: D&KR passengers
fig3 = cols(2, 'The Dublin and Kingstown Railway, 1840–48', 'Millions of passengers in the year to February. Traffic climbed every year to 1846 and fell after the first Famine winter.',
 [('1840',1.281,'1.28'),('1841',1.519,'1.52'),('1842',1.632,'1.63'),('1843',1.759,'1.76'),('1844',1.962,'1.96'),('1845',2.234,'2.23'),('1846',2.349,'2.35'),('1847',2.304,'2.30'),('1848',2.228,'2.23')],
 'Company returns for years ending in February. {{r:1,11}}')
(D / 'figures' / 'fig3.html').write_text(fig3)

# Fig 4: lifespans of narrow-gauge systems
LIFE = [('Listowel & Ballybunion',1888,1924),('Cork & Muskerry',1887,1934),('Clogher Valley',1887,1942),('Schull & Skibbereen',1886,1947),('Bessbrook & Newry',1885,1948),
        ('Giant’s Causeway',1883,1949),('Ballycastle',1880,1950),('Lough Swilly',1863,1953),('Tralee & Dingle',1891,1953),('Cavan & Leitrim',1887,1959),('County Donegal (committee)',1906,1959),
        ('Courtmacsherry line',1891,1960),('West Clare',1887,1961)]
x0, x1 = 1860, 1965
def X(y): return 150 + (y - x0) / (x1 - x0) * 200
g = ''
for yr in (1880, 1900, 1920, 1940, 1960):
    g += f'<line x1="{X(yr):.1f}" x2="{X(yr):.1f}" y1="4" y2="{8+22*len(LIFE)}" stroke="var(--rule)"/><text x="{X(yr):.1f}" y="{20+22*len(LIFE)}" text-anchor="middle" class="axis">{yr}</text>'
for i, (n, a, b) in enumerate(LIFE):
    y = 6 + 22 * i
    g += (f'<g tabindex="0" data-tip="{esc(n)}: {a}–{b}"><title>{esc(n)}: {a}–{b}</title><text x="144" y="{y+11}" text-anchor="end" class="lbl">{esc(n)}</text>'
          f'<rect x="{X(a):.1f}" y="{y}" width="{X(b)-X(a):.1f}" height="14" fill="var(--accent)"/></g>')
H = 30 + 22 * len(LIFE)
fig4 = figwrap(4, 'How long the narrow-gauge lines lasted', 'Opening to final closure. The Lough Swilly lasted longest, at ninety years; most of the 3 ft lines closed between 1947 and 1961, after the road competition of the 1930s and the coal shortages of the Second World War.',
 f'<svg viewBox="0 0 360 {H}" role="img" aria-label="Bar chart of the operating lives of thirteen Irish narrow-gauge railways, from the Lartigue monorail, which closed in 1924, to the West Clare, which closed in 1961.">{g}</svg>',
 'Opening and closure years as given for each line; passenger services on several lines ended earlier than the final closure. {{r:5,6,7,8,9,17,18,19}}')
(D / 'figures' / 'fig4.html').write_text(fig4)

# Fig 6: CIE receipts
fig6 = bars(6, 'CIÉ’s receipts by source, year to March 1960', 'Percentage of total receipts. By 1960 the road side of CIÉ earned almost twice as much from buses as the railway earned from all its passenger trains.',
 [('Buses',36.46,'36.5%'),('Rail passenger trains',18.89,'18.9%')], 'CIÉ annual report for the year ended 31 March 1960. {{r:21}}')
(D / 'figures' / 'fig6.html').write_text(fig6)

# Fig 7: stacked route miles
ST = [('1920',2668,754),('1950',2440,542),('1957',2221,336),('c. 2020',1210,207)]
mx = 3500; g = ''
for i, (lab, r, n) in enumerate(ST):
    x = 40 + i * 78; w = 46
    hr = 120 * r / mx; hn = 120 * n / mx
    g += (f'<g tabindex="0" data-tip="{lab}: Republic {r:,} mi, Northern Ireland {n:,} mi, total {r+n:,} mi"><title>{lab}: Republic {r:,} mi, Northern Ireland {n:,} mi, total {r+n:,} mi</title>'
          f'<rect x="{x}" y="{140-hr:.1f}" width="{w}" height="{hr:.1f}" fill="var(--accent)"/><rect x="{x}" y="{140-hr-hn:.1f}" width="{w}" height="{hn:.1f}" fill="var(--ink2)"/>'
          f'<text x="{x+w/2}" y="{134-hr-hn:.1f}" text-anchor="middle" class="val">{r+n:,}</text><text x="{x+w/2}" y="156" text-anchor="middle" class="lbl">{lab}</text></g>')
g += '<line x1="30" x2="350" y1="140" y2="140" stroke="var(--rule)"/><rect x="262" y="12" width="10" height="10" fill="var(--accent)"/><text x="276" y="21" class="lbl">Republic</text><rect x="262" y="30" width="10" height="10" fill="var(--ink2)"/><text x="276" y="39" class="lbl">Northern Ireland</text>'
fig7 = figwrap(7, 'Route miles open on the island', 'Combined route miles in the Republic and Northern Ireland. The 1957 total was about three-quarters of the peak; by about 2020 under half of it remained. The Northern Ireland network lost more than a third of its length between 1950 and 1957 alone.',
 f'<svg viewBox="0 0 360 164" role="img" aria-label="Stacked column chart of route miles: 3,422 in 1920, 2,982 in 1950, 2,557 in 1957 and about 1,417 around 2020.">{g}</svg>',
 'Totals are the sum of the two jurisdictions’ published figures; the c. 2020 figure comes from current operator lengths and is not strictly comparable. {{r:1,22,23}}')
(D / 'figures' / 'fig7.html').write_text(fig7)

# Fig 8: locomotive stock
fig8 = bars(8, 'Locomotives owned by the main companies', 'Steam locomotives at or just before 1924, except the GNR(I) figure (nearly 200 in the 1950s).',
 [('GS&WR',326,'326'),('GNR(I)',200,'≈200'),('MGWR',139,'139'),('D&SER',41,'41'),('CB&SCR',20,'20'),('Lough Swilly',18,'18'),('Cavan & Leitrim',9,'9'),('Tralee & Dingle',8,'8'),('West Clare',8,'8'),('Cork & Muskerry',7,'7')],
 'Company fleets as listed at amalgamation or in the 1912 <i>Railway Year Book</i>. {{r:3,4,26}}')
(D / 'figures' / 'fig8.html').write_text(fig8)

# ---------------- tables ----------------
T = {}
T['t1'] = tbl(['Measure','Figure'], [
 ['First railway','Dublin and Kingstown Railway, opened 17 December 1834{{r:11}}'],
 ['Gauge','5 ft 3 in (1,600 mm), fixed by the Gauge Act 1846; 3 ft narrow gauge for rural lines{{r:1}}'],
 ['Peak extent','About 3,420–3,500 route miles in 1920 (2,668 in the future Republic, 754 in Northern Ireland){{r:1,22}}'],
 ['Largest company','Great Southern and Western Railway, 1,148 route miles and 326 locomotives{{r:2,3}}'],
 ['Extent in 1957','2,557 route miles (2,221 Republic, 336 Northern Ireland){{r:1}}'],
 ['Extent today','About 1,400 route miles, under half the peak{{r:1,23}}'],
 ['Worst disaster','Armagh, 12 June 1889: 80 killed, about 260 injured{{r:15}}'],
 ['Last narrow-gauge passenger line','West Clare Railway, closed January 1961{{r:5}}'],
], left=(0,1))

T['t2'] = tbl(['Company','Territory','Route miles','Locomotives','Fate'], [
 ['Great Southern and Western (GS&WR)','Dublin to Cork, Limerick, Waterford and Tralee','1,148 (1919)','326','Merged into Great Southern Railway, 12 Nov 1924{{r:2}}'],
 ['Great Northern (Ireland) (GNR(I))','Dublin–Belfast, Derry, Bundoran, Enniskillen','617 (1925)','about 200','Nationalised 1953; divided between CIÉ and UTA, 1 Oct 1958{{r:4}}'],
 ['Midland Great Western (MGWR)','Dublin to Galway, Westport, Sligo and Clifden','538','139','Merged into the Great Southern Railway, 1924{{r:10}}'],
 ['Dublin and South Eastern (D&SER)','Dublin, Wicklow, Wexford and Rosslare','161','41','Joined Great Southern Railways, 1 Jan 1925{{r:3}}'],
 ['Belfast and Northern Counties / Northern Counties Committee','Antrim and Londonderry','—','—','Bought by the Midland Railway 1903; UTA 1949{{r:13}}'],
 ['Belfast and County Down (B&CDR)','County Down','—','—','UTA 1948; closed except Bangor 1950{{r:13}}'],
 ['Cork, Bandon and South Coast (CB&SCR)','West Cork','94','20','Merged into the Great Southern Railway, 1924{{r:3}}'],
 ['County Donegal Railways Joint Committee','County Donegal (3 ft)','111 + 19½','—','Closed 1947–60{{r:7}}'],
 ['Londonderry and Lough Swilly','Donegal and Derry (3 ft)','83 + 16','18','Last train 8 Aug 1953{{r:6}}'],
], left=(0,1,3,4))

T['t3'] = tbl(['Line','Gauge','Opened','Closed','Notes'], [
 ['Listowel and Ballybunion','Lartigue monorail','1888','1924','Opened 29 Feb 1888 (public service from 5 March); cost about £33,000, with no baronial guarantee{{r:17}}'],
 ['Cavan and Leitrim','3 ft','1887','1959','Built for cattle; survived on Arigna coal; the last all-steam narrow-gauge line{{r:9}}'],
 ['West Clare and South Clare','3 ft','1887 / 1892','1961','53 route miles; satirised in Percy French’s “Are Ye Right There Michael”{{r:5}}'],
 ['Tralee and Dingle','3 ft','1891','1953','Passenger trains ended 17 April 1939; monthly cattle trains to June 1953{{r:8}}'],
 ['Clogher Valley','3 ft','1887','1942','Closed 1 January 1942{{r:19}}'],
 ['Schull and Skibbereen','3 ft','1886','1947','Built under the 1883 Tramways Act, with a twelve-arch viaduct at Ballydehob{{r:19}}'],
 ['Cork and Muskerry','3 ft','1887','1934','Built partly for Blarney tourist traffic{{r:19}}'],
 ['Giant’s Causeway tramway','3 ft','1883','1949','Early hydro-electric tramway; not reopened after the 1949 season{{r:18}}'],
 ['Bessbrook and Newry','3 ft','1885','1948','Hydro-electric tramway{{r:18}}'],
 ['Ballycastle','3 ft','1880','1950','NCC-owned from 1924; closed by UTA{{r:13,19}}'],
], left=(0,1,4))

T['t4'] = tbl(['Date','Event'], [
 ['17 Dec 1834','The Dublin and Kingstown Railway opens to the public between Westland Row and Kingstown.{{r:11}}'],
 ['1843','The Board of Trade recommends 5 ft 3 in as the Irish gauge; the Gauge Act of 1846 makes it law.{{r:1}}'],
 ['4 Aug 1846','The GS&WR opens from Dublin to Carlow; Cork is reached in 1849.{{r:2}}'],
 ['1855','The Boyne Viaduct completes the Dublin–Belfast route.{{r:16}}'],
 ['1876','The Great Northern Railway (Ireland) is formed by merger.{{r:4}}'],
 ['1883–89','Tramways and light-railway Acts encourage the 3 ft lines.{{r:19}}'],
 ['12 Jun 1889','Armagh disaster: 80 killed.{{r:15}}'],
 ['1900–01','The GS&WR buys the Waterford, Limerick and Western; the Hill of Howth electric tramway opens.{{r:2,30}}'],
 ['1920','Route mileage peaks at about 3,420–3,500 miles.{{r:1,22}}'],
 ['1921','Partition puts a customs frontier across the Great Northern, the Donegal and the Swilly.{{r:4}}'],
 ['1925','Great Southern Railways formed from the railways wholly inside the Free State.{{r:3}}'],
 ['1929','Lough Swilly company begins buying buses.{{r:6}}'],
 ['1 Jan 1945','Córas Iompair Éireann formed by the Transport Act 1944.{{r:14}}'],
 ['1948','Ulster Transport Authority formed in Northern Ireland.{{r:13}}'],
 ['1953','Great Northern Railway Board created; Lough Swilly and Tralee and Dingle close.{{r:4,6,8}}'],
 ['1957–58','Beddy Report; Northern Ireland closes much of the GNRB network; GNRB divided; Harcourt Street closes on 31 Dec 1958.{{r:4,12}}'],
 ['1959–61','Cavan and Leitrim, County Donegal and West Clare close.{{r:5,7,9}}'],
 ['1965','The Derry Road closes on 13 February.{{r:13}}'],
 ['1984','DART opens.{{r:1}}'],
 ['2004','The Luas opens on the old Harcourt Street trackbed.{{r:12}}'],
], left=(0,1))

T['t5'] = tbl(['Response','Who and when','Outcome'], [
 ['Rail-and-coach tours','CB&SCR “Prince of Wales Route” (Bantry–Killarney); NCC Holden’s Popular Tour, 1903 (400 rail miles, 40 coach miles, six days’ hotel, £2 7s 6d){{r:1}}','Extended the reach of tourist traffic; small in volume.'],
 ['Railway-owned buses','Lough Swilly from 1929; County Donegal in the 1930s; Great Southern Railways, with a stake in the Irish Omnibus Company from 1929 and a bus department from 1934{{r:3,6,7}}','The Swilly turned profitable on the road and closed its railway in 1953.'],
 ['Diesel railcars','County Donegal petrol railcar 1926, diesel from 1930; Great Southern Railways Sentinel steam and Drewry petrol railcars c. 1927–28; Great Northern railbuses; CIÉ AEC railcars 1951; West Clare railcars 1952{{r:3,4,5,7}}','Cut costs on thin lines; Donegal’s cars carried almost all passenger traffic by 1951.'],
 ['Consolidation','Railways Act 1924; Transport Act 1944 (CIÉ from 1 Jan 1945); Transport Act 1950; UTA in 1948{{r:3,13,14}}','Single operators for road and rail, with buses subsidising or replacing trains.'],
 ['Dieselisation','CIÉ ordered 100 diesel locomotives in 1953; GM 071 class from 1977{{r:1}}','Ended steam in the south in the early 1960s; deficits remained.'],
 ['Containers','Iarnród Éireann container freight, ended 29 July 2005{{r:1}}','Said to be 10% of freight business and 70% of its losses.'],
], left=(0,1,2))

T['t6'] = tbl(['Year','Closures'], [
 ['1923','GNR(I) Keady–Castleblayney (first post-partition closure){{r:1}}'],
 ['1924','Listowel and Ballybunion monorail{{r:17}}'],
 ['1934','Cork and Muskerry{{r:19}}'],
 ['1935','Galway–Clifden{{r:10}}'],
 ['1937','Westport–Achill{{r:10}}'],
 ['1939','Tralee and Dingle passenger services; Castlegregory branch{{r:8}}'],
 ['1942','Clogher Valley{{r:19}}'],
 ['1947','Schull and Skibbereen; County Donegal Glenties branch{{r:7,19}}'],
 ['1948','Bessbrook and Newry{{r:18}}'],
 ['1949','Giant’s Causeway tramway{{r:18}}'],
 ['1950','UTA closes the Belfast and County Down except Bangor; Ballycastle line{{r:13}}'],
 ['1951','Dundalk, Newry and Greenore{{r:20}}'],
 ['1953','Londonderry and Lough Swilly; last Tralee and Dingle cattle trains{{r:6,8}}'],
 ['1954–55','County Donegal Strabane–Derry{{r:7}}'],
 ['1957','Northern Ireland has the GNRB close lines west of the Bann; Sligo, Leitrim and Northern Counties{{r:1,4}}'],
 ['1958','Harcourt Street line (31 Dec); GNRB divided on 1 Oct{{r:4,12}}'],
 ['1959','Cavan and Leitrim (31 Mar); Hill of Howth tramway; County Donegal (31 Dec){{r:4,7,9}}'],
 ['1960','Timoleague and Courtmacsherry; Waterford–Tramore{{r:1}}'],
 ['1961','West Clare, end of January{{r:5}}'],
 ['1965','Derry Road (13 Feb), and the Belfast Central Railway{{r:13}}'],
], left=(0,1))

T['t7'] = tbl(['Class or engine','Company','Type','Notes'], [
 ['<i>Hibernia</i>, <i>Vauxhall</i>','D&KR','Early steam engines of 1834','<i>Hibernia</i> hauled the first train on 17 December 1834; <i>Princess</i> (1841) was the first locomotive built by a railway company’s own works.{{r:11}}'],
 ['Class V compound 4-4-0','GNR(I)','Three-cylinder compound','Beyer, Peacock, 1932; Dundalk’s lifting shop was too short for a 4-6-0.{{r:4}}'],
 ['No. 800 <i>Maedhbh</i> class','GSR','4-6-0','The three largest steam locomotives in Ireland, late 1930s.{{r:3}}'],
 ['Slieve Callan (No. 5)','West Clare','0-6-2T, Dübs 1892','Restored to steam at Moyasta in 2009.{{r:5}}'],
 ['No. 5T','Tralee and Dingle','3 ft tank','Stored at Blennerville.{{r:8}}'],
 ['Railcars','County Donegal','Articulated diesel railcars, Walker Brothers','Eight built 1934–51; two sold to the Isle of Man in 1961.{{r:7}}'],
 ['A and C classes','CIÉ','Diesel locomotives','From the 1953 order for 100 locomotives.{{r:1}}'],
 ['071 and 201 classes','CIÉ / Iarnród Éireann','GM diesel-electric','071 from 1977; 201 from the 1990s.{{r:1}}'],
], left=(0,1,2,3))

T['t8'] = tbl(['Person','Role','Contribution'], [
 ['Charles Bianconi','Coach proprietor','Ran horse-car services from 1815 that the railways replaced.{{r:1}}'],
 ['William Dargan','Contractor','Built the Dublin and Kingstown, parts of the GS&WR main line and the Dalkey atmospheric extension.{{r:1,2,11}}'],
 ['Charles Vignoles','Engineer','Engineer of the Dublin and Kingstown.{{r:11}}'],
 ['Peter Purcell','Promoter','Mail-coach owner and first chairman of the GS&WR.{{r:2}}'],
 ['John Macneill','Engineer','Designed the Boyne Viaduct; engineer of the GS&WR promotion.{{r:2,16}}'],
 ['Charles Lartigue','Inventor','Designed the monorail used at Listowel.{{r:17}}'],
 ['William Hemingway Mills','Civil engineer','GNR(I) chief engineer from 1876.{{r:4}}'],
 ['Percy French','Songwriter','Wrote “Are Ye Right There Michael” after a late West Clare train.{{r:5}}'],
 ['James Beddy','Economist','Chaired the 1957 inquiry into transport.{{r:1}}'],
 ['Todd Andrews','CIÉ chairman','Appointed 1 September 1958; led the closures.{{r:1}}'],
 ['Henry Benson','Accountant','Wrote the 1963 report on Northern Ireland’s railways.{{r:13}}'],
], left=(0,1,2))

for k, v in T.items(): (D / 'tables' / f'{k}.html').write_text(v)
print('ok')
