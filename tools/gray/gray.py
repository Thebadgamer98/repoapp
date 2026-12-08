#!/usr/bin/env python3
"""Spec for content/gray-iron-rail-way: Thomas Gray's 1825 plan vs today's network.
Run from repo root: python3 tools/gray/gray.py   (then thumbs -> render -> merge -> events -> check)"""
import sys, html
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'dossiers'))
from lib import tbl, write, mkmap, esc
import geo
from geo import proj, path as gpath, GRAY, G, PXL, PX, IRL, IRLL, W, H, hav, tot
from data import MODERN, CITIES_ON_GRAY, MISSED, LABELS
ID = 'gray-iron-rail-way'

# ---------- lead image (schematic, near-square) ----------
def L(lat, lon): return (lat, lon)
lead_lines = []
for cid, name, pts in GRAY:
    lead_lines.append((pts, 'sm-new', "Gray's plan, 1822: " + name))
for m in MODERN:
    if m['gray'] and not m.get('closed') and m['id'] in ('ecml', 'wcml', 'gwml', 'gw-west', 'mml', 'ger', 'dover', 'portsmouth', 'lm', 'holyhead', 'gjr', 'bb'):
        lead_lines.append((m['pts'], 'sm-built', m['name']))
lt = [(LABELS[k], *G[k], 'end' if k in ('glasgow', 'holyhead', 'liverpool', 'plymouth', 'falmouth', 'bristol', 'carlisle') else 'start', k in ('london', 'edinburgh')) for k in
      ('london', 'edinburgh', 'glasgow', 'leeds', 'manchester', 'liverpool', 'birmingham', 'bristol', 'plymouth', 'dover', 'norwich', 'holyhead', 'newcastle')]
lead = mkmap(lead_lines, lt, [('sm-new', "Gray's plan, 1822"), ('sm-built', "Today's main routes")], 'Schematic · Great Britain', size=330, kw=150, kpos='tl', m=46, shift=(34,24))

# ---------- figure 1: overlay map ----------
def overlay():
    o = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Map of Britain: Gray\'s 1822 plan in red over today\'s mainlines in grey and routes he never drew dashed">']
    o.append(f'<rect width="{W:.0f}" height="{H:.0f}" class="sm-water"/>')
    for n, p in geo.coast: o.append(f'<path d="{p}" class="sm-land"/>')
    for m in MODERN:
        cls = 'sm-closed' if (m['gray'] is None or m.get('closed')) else 'sm-built'
        sty = ' style="stroke-width:1.8"' if cls == 'sm-built' else ''
        o.append(f'<path d="{gpath(m["pts"])}" class="{cls}"{sty} fill="none"><title>{esc(m["name"])} ({m["opened"]})</title></path>')
    for cid, name, pts in GRAY:
        o.append(f'<path d="{gpath(pts)}" class="sm-new" style="stroke-width:3;opacity:.85"><title>Gray 1822: {esc(name)}</title></path>')
    left = {'glasgow', 'holyhead', 'liverpool', 'plymouth', 'falmouth', 'bristol', 'carlisle', 'birmingham', 'durham'}
    for k in CITIES_ON_GRAY:
        x, y = proj(*G[k]); a = 'end' if k in left else 'start'; dx = -6 if k in left else 6
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" class="sm-town"/><text x="{x+dx:.1f}" y="{y+4:.1f}" text-anchor="{a}" class="sm-name" style="font-size:12px;font-weight:700">{LABELS[k]}</text>')
    for k in ('sheffield', 'cardiff', 'southampton', 'brighton', 'cambridge', 'aberdeen', 'inverness'):
        x, y = proj(*G[k]); a = 'end' if k in ('cardiff', 'southampton', 'inverness') else 'start'; dx = -5 if a == 'end' else 5
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" class="sm-town" style="stroke-dasharray:2 1"/><text x="{x+dx:.1f}" y="{y+3.5:.1f}" text-anchor="{a}" class="sm-sub">{LABELS[k]}</text>')
    o.append('</svg>')
    return ''.join(o)

def drawn():
    o = ['<svg viewBox="20 56 560 814" role="img" aria-label="Redrawing of Gray\'s 1822 Plan of a General Iron-Rail-Way for Great Britain">',
         '<rect x="20" y="56" width="560" height="814" class="sm-land"/>']
    o.append('<text x="300" y="86" text-anchor="middle" class="sm-title" style="font-size:13px">PLAN OF A GENERAL IRON-RAIL-WAY FOR GREAT BRITAIN</text>')
    for pts in PXL: o.append('<path d="M' + ' L'.join(f'{x:.0f},{y:.0f}' for x, y in pts) + '" class="sm-built" style="stroke-width:1.8"/>')
    for k, (x, y) in PX.items():
        left = k in ('glasgow', 'holyhead', 'liverpool', 'plymouth', 'bristol', 'carlisle', 'birmingham', 'leicester')
        ax, a, dy = (x - 6, 'end', 4) if left else (x + 6, 'start', 4)
        if k == 'london': ax, a = x + 8, 'start'
        if k == 'manchester': ax, a, dy = x - 2, 'middle', -8
        if k == 'leeds': ax, a, dy = x - 4, 'end', -5
        if k in ('durham', 'newcastle'): ax, a = x - 6, 'end'
        o.append(f'<circle cx="{x}" cy="{y}" r="3.2" class="sm-town"/><text x="{ax:.0f}" y="{y+dy}" text-anchor="{a}" class="sm-name" style="font-size:13px;font-style:italic">{LABELS[k]}</text>')
    o.append('<text x="300" y="846" text-anchor="middle" class="sm-sub">Redrawn from the plate dated March 1822</text></svg>')
    return ''.join(o)

# ---------- tables ----------
SC = [
 ('London–Edinburgh trunk, dead straight via Nottingham and Leeds', 'Built twice, on neither line', 'East Coast Main Line (1844–50) and West Coast Main Line (1837–48) bracket the straight line. Its route survives only as the Midland Main Line to Leeds, the Settle–Carlisle line (1876) and the Waverley Route, which closed in 1969.'),
 ('Trunk to Glasgow', 'Built', 'Carlisle–Beattock–Glasgow, 1848.'),
 ('Edinburgh–Glasgow', 'Built', 'Edinburgh and Glasgow Railway, 1842.'),
 ('Branch to Durham and Newcastle', 'Built', 'York–Darlington–Durham–Newcastle became the heart of the East Coast route.'),
 ('Carlisle spur', 'Built, promoted', 'Carlisle became a major junction.'),
 ('Leeds–Hull and Leeds–Scarborough', 'Built', 'Leeds and Selby (1834), Hull and Selby (1840), York and North Midland to Scarborough (1845).'),
 ('Nottingham and Leicester spurs', 'Built, promoted', 'Midland Counties (1839–40), then the Midland Main Line to St Pancras (1868).'),
 ('Holyhead–Liverpool–Manchester–Leeds', 'Built piecemeal', 'Liverpool and Manchester (1830), Manchester–Leeds (1841–49). Holyhead–Liverpool was left to the sea.'),
 ('Holyhead–Birmingham, straight through Wales', 'Built differently', 'Irish Mail via Chester and Crewe to Euston (1848).'),
 ('Birmingham–London', 'Built', 'London and Birmingham Railway, 1838; Chiltern line added 1910.'),
 ('Liverpool–Birmingham', 'Built', 'Grand Junction Railway, 1837, via Crewe.'),
 ('Birmingham–Bristol', 'Built', 'Birmingham and Gloucester (1840) plus Bristol and Gloucester (1844).'),
 ('Bristol–London', 'Built', 'Great Western Railway, 1841: the best match on the plan.'),
 ('London–Plymouth–Falmouth', 'Built in stages', 'The straight line follows the Waterloo–Salisbury–Exeter route (1860). The GWR reached Plymouth in 1848, Truro in 1859 and Falmouth in 1863.'),
 ('London–Portsmouth', 'Built', 'Portsmouth Direct line, 1859.'),
 ('London–Dover', 'Built, rebuilt', 'South Eastern Railway, 1844; High Speed 1 completed 2007.'),
 ('London–Harwich with Norwich branch', 'Built', 'Eastern Counties and Great Eastern, 1843–54.'),
]
RAILROWS = [('Birmingham','birmingham',112,'1h20'),('Bristol','bristol',118,'1h40'),('Manchester','manchester',184,'2h05'),('Liverpool','liverpool',193,'2h10'),('Leeds','leeds',186,'2h15'),('Newcastle','newcastle',268,'2h50'),('Edinburgh','edinburgh',393,'4h20'),('Glasgow','glasgow',401,'4h30'),('Holyhead','holyhead',263,'3h40'),('Plymouth','plymouth',226,'3h10'),('Norwich','norwich',115,'1h50'),('Portsmouth','portsmouth',74,'1h35'),('Dover','dover',78,'1h05')]
dist_rows = []
for nm, k, rail, t in RAILROWS:
    d = hav(G['london'], G[k]); dist_rows.append([nm, f'{d:.0f} {{{{D}}}}', f'≈{rail} {{{{E}}}}', f'{rail/d:.2f}× {{{{D}}}}', f'≈{t} {{{{E}}}}'])
tables = {
 't1': tbl(['Gray’s line (1822)', 'Verdict', 'What was built'], [list(r) for r in SC], left=(0, 1, 2)),
 't2': tbl(['City from London', 'Crow-flies (mi)', 'Main rail route (mi)', 'Ratio', 'Fastest today'], dist_rows),
 't3': tbl(['Item', 'Gray (1825)', 'What happened'], [
   ['Network size', 'About 2,000 miles {{R}}', 'Straight-line length of the drawn plan ≈1,800 miles {{D}}; Great Britain has about 10,000 route-miles today {{E}}'],
   ['Capital', '£12 million for everything; £8,000–12,000 a mile for four tracks {{R}}', 'Roughly £26,000 a mile on the Liverpool and Manchester, £49,000 on the London and Birmingham, £55,000 on the Great Western {{E}}'],
   ['Horses vs engines, 12 years', '£173.5m for 500,000 horses against £35.46m for 10,000 engines {{R}}', 'Horse numbers rose through the 19th century {{S}}'],
   ['London–Edinburgh', '30 hours for three coaches behind one engine, against 50 hours {{R}}', 'About 4h20 scheduled today; record 3h29 in 1991 {{R}}'],
   ['Mail, London–Manchester', 'Within 12 hours {{R}}', 'Travelling Post Office from 1838; about 2 hours by train today {{E}}'],
   ['Track', 'Six parallel tracks with a central cog-rail {{R}}', 'Double track on smooth rails; four-track sections on the busiest lines {{S}}'],
   ['Ownership', 'One company, tolls on all users {{R}}', 'Hundreds of companies, Grouping 1923, nationalisation 1948, track-access charges since 1994 {{S}}']], left=(0, 1, 2)),
}
figures = {
 'fig1': ('<figure><figcaption><b>Figure 1. Gray’s plan against today’s network</b>Red lines are Gray’s 1822 plan, laid between the true positions of the towns he named. Grey lines are today’s main routes on his corridors; dashed lines are routes he never drew. Schematic, not survey accuracy.</figcaption>'
          + overlay() + '<div class="fsrc">Plan: Gray 1825, plates of March 1822 {{R}}. Today’s lines are simplified through main stations {{E}}. Coastline: Natural Earth.</div></figure>'),
 'fig2': ('<figure class="scroll"><figcaption><b>Figure 2. The plate as printed</b>A redrawing of Gray’s own Great Britain plate. The trunk is dead straight and Leeds, Nottingham and the line to Edinburgh sit on it.</figcaption>'
          + drawn() + '<div class="fsrc">Redrawn from the plate dated March 1822 in the 1825 fifth edition {{R}}.</div></figure>'),
}

refs = [
 {'n': 1, 'html': 'Gray, Thomas. <i>Observations on a General Iron Rail-way, or Land Steam-Conveyance</i>, 5th edition. London: Baldwin, Cradock and Joy, 1825. Digitised copy from the New York Public Library via HathiTrust (public domain). Type: Primary. Useful for: all quotations, the plan, costs, the p. 76 comparison and the appendix.'},
 {'n': 2, 'html': 'Department for Transport. <i>HS2 six-monthly report to Parliament</i>, May 2026. Type: Primary (government). Useful for: opening window May 2036 to October 2039 for Old Oak Common to Birmingham, £87.7–102.7bn.'},
 {'n': 3, 'html': 'Office of Rail and Road. <i>Rail infrastructure and assets</i>, 2025–26. Type: Primary (regulator). Useful for: 2,595 mainline stations in Great Britain at 31 March 2026.'},
 {'n': 4, 'html': '<i>East Coast Main Line</i>. Wikipedia. Type: Secondary. Useful for: 393 miles, 125 mph, electrification 1976–91, 3h29 record of 26 September 1991.'},
 {'n': 5, 'html': '<i>Thomas Gray (1788–1848)</i>. Wikipedia. Type: Secondary. Useful for: editions from 1820, his later neglect, the Rue Gray in Brussels.'},
 {'n': 6, 'html': 'General railway histories of the lines named in the scorecard (opening dates, route-miles, build costs, journey times). Type: Secondary and estimated. Useful for: the comparison columns; figures are rounded and should be checked before formal use.'},
]

body = '''<p><b><i>Observations on a General Iron Rail-way, or Land Steam-Conveyance</i></b> is a campaigning book by <b>Thomas Gray</b>, first published in 1820 and printed in a fifth edition by Baldwin, Cradock and Joy in 1825.{{r:1,5}} It proposed one national railway, steam-hauled and open to any carrier on payment of a toll, radiating from London to the main cities and ports of Great Britain and Ireland.{{r:1}} Its map shows what Britain’s mainline network might have looked like if it had been planned in advance. About fifteen of its eighteen corridors were later built on essentially the same line, but its engineering was already out of date.{{r:1,6}}</p>

<h2>The book</h2>
<h3>Argument</h3>
<p>Gray attacks turnpike roads and canals as expensive, indebted and slow, and argues that rails had been in use since about 1680 and should have been laid instead of canals.{{r:1}} He sets steam on land beside the steam packets that had already taken the Channel and Irish Sea mail, and asks why the same should not be done inland.{{r:1}} The Advertisement promises mails from London to Manchester, Liverpool and Leeds “within the space of twelve hours” and to Glasgow and Edinburgh within twenty-four.{{r:1}} One engine would draw three stage-coaches from London to Edinburgh in thirty hours, replacing about 300 horses and fifty hours.{{r:1}}</p>
<p>Further claims cover fish for inland towns, coal from Newcastle to London at a toll of five shillings a chaldron, cheaper farm produce, land freed from horse-feed, troops moved in a quarter of the time in war or unrest, and a new source of revenue for government.{{r:1}} Petitions of 29 March 1822 to ministers, the Board of Agriculture and the City of London asked for an official inquiry.{{r:1}}</p>
<h3>Plan and engineering</h3>
<p>The plates show six parallel tracks the whole length of London–Edinburgh and London–Falmouth, with one or two on branches.{{r:1}} Circular plates (turntables) turn vehicles into branches, and sliding frames shift a vehicle across to any of the six tracks, so that a fast carriage can pass a slow one.{{r:1}} A central rack, or cog-rail, gives the engine its grip and excludes horses.{{r:1}} The line should be kept level, with old roads carried over or under it.{{r:1}}</p>
<h3>Costs and the horse comparison</h3>
<p>Gray prices a single track at £1,000 a mile, six tracks over about 2,000 miles at roughly £12 million, and elsewhere £8,000 a mile for four tracks rising to £12,000 with contingencies.{{r:1}} The abstract on p. 76 sets 500,000 horses over twelve years at £173.5 million against 10,000 steam engines at £35.46 million, a claimed saving of about £138 million.{{r:1}} He recommends a trial between Liverpool and Manchester.{{r:1}}</p>
<h3>Extracts and appendix</h3>
<p>The book reprints fourteen extracts: Blenkinsop’s rack locomotive at Leeds (26 wagons at 4 mph), histories of railways and locomotives, two Jessop reports, material on roads, canals and steam navigation, and a letter from “Agricola”.{{r:1}} The appendix of 1824–25 newspaper cuttings describes the Stockton and Darlington line under construction at a gauge of 4 ft 8 in, colliery locomotives managing about 4 mph and once about 11 mph, and the appointment of George Stephenson for the Liverpool and Manchester survey.{{r:1}} The people actually building railways in 1825 were therefore already using smooth rails and adhesion, not Gray’s design.{{r:1}}</p>

<h2>Gray’s plan against today’s network</h2>
<p>Gray’s lines run straight between the towns he names, and a straight-line total of about 1,800 miles {{D}} agrees with his own estimate of about 2,000.{{r:1}} Figure 1 lays the plan over today’s main routes.</p>
{{figure:fig1}}
{{figure:fig2}}
<h3>Corridor by corridor</h3>
<p>Of the 18 corridors, 15 were built on essentially the line he drew and three were built differently.{{r:6}}</p>
{{table:t1}}
<h3>Where the plan meets the map</h3>
<ul>
<li><b>The straight trunk.</b> London–Nottingham–Leeds–Edinburgh falls between the East Coast route, roughly 25 to 40 miles east {{E}}, and the West Coast route, roughly 20 to 45 miles west {{E}}. The nearest real chain is the Midland Main Line, Settle–Carlisle and the Waverley Route, whose northern half closed in 1969 and partly reopened as the Borders Railway to Tweedbank in 2015.{{r:6}}</li>
<li><b>The Midlands–North–Mersey ladder.</b> Liverpool–Manchester–Leeds, Liverpool–Birmingham and Birmingham–London match the Liverpool and Manchester (1830), Grand Junction (1837) and London and Birmingham (1838).{{r:6}}</li>
<li><b>The southern spokes.</b> Bristol, Portsmouth, Dover, Harwich and Norwich, and Plymouth–Falmouth all became main lines, and all still end in a London terminus.{{r:6}}</li>
<li><b>Port logic.</b> Falmouth, Holyhead, Harwich, Dover and Portsmouth were packet or naval ports, so the plan is shaped by the mail and the Admiralty. Falmouth lost its packets in 1850.{{r:1,6}}</li>
</ul>
<h3>Directness</h3>
<p>Gray’s pitch was that a straight road would shorten journeys by a quarter or a third against winding coach roads.{{r:1}} Every main route below is 9 to 19 per cent longer than the crow-flies line {{D}}, so directness largely survived, though his specific saving cannot be checked against 1825 roads.</p>
{{table:t2}}
<p>Edinburgh’s 393 miles are by the East Coast Main Line, which runs at 125 mph.{{r:4}}</p>

<h2>What he missed</h2>
<p>Gray names 22 places. The largest omissions are Sheffield, Derby, Stoke, Coventry, Bradford and Preston among industrial towns; Southampton, Brighton, Cambridge and Oxford in the south; Cardiff and Swansea in Wales; and everything north of Edinburgh and Glasgow, including Dundee, Aberdeen and Inverness.{{r:6}} More important are the missing layers: no cross-London links, no suburban railways, no orbital or freight routes, no branch lines and no competing routes to the same city.{{r:6}} His hub-and-spoke instinct survived, though: most British intercity lines still radiate from London.{{r:6}}</p>

<h2>Predictions held and failed</h2>
<h3>Held</h3>
<ul>
<li>Steam on rails replaced horses for public land transport.{{r:6}}</li>
<li>Goods, parcels, mail and passengers shared one system; the first Travelling Post Office ran on the Grand Junction in 1838.{{r:6}}</li>
<li>Canals and coasting trade lost long-distance traffic; rail overtook sea carriage for London’s coal by the late 1860s.{{r:6}}</li>
<li>Liverpool–Manchester was the pilot line, opening in 1830.{{r:6}}</li>
<li>Dividends brought capital in the Railway Mania of 1845–47.{{r:6}}</li>
</ul>
<h3>Failed</h3>
<ul>
<li>The central cog-rail; adhesion on smooth rails worked.{{r:6}}</li>
<li>Turntables and sliding frames, replaced by points and passing loops.{{r:6}}</li>
<li>Six parallel tracks as a standard.{{r:6}}</li>
<li>A perfectly level line; real railways used cuttings, tunnels and viaducts.{{r:6}}</li>
<li>The cost: £8,000–12,000 a mile against roughly £26,000–55,000 on the first main lines {{E}}.{{r:6}}</li>
<li>One company, and an end to the horse, whose numbers kept rising through the century.{{r:6}}</li>
</ul>
{{table:t3}}

<h2>Legacy</h2>
<p>Gray (1788–1848) spent most of his adult life campaigning for a national passenger railway and received little credit in Britain; Belgium named the Rue Gray in Brussels after him.{{r:5}} Whether the Stephensons or William James read him is plausible but undocumented.{{r:5}}</p>
<p>The strongest echo is institutional. Gray proposed one national track on which any operator pays a toll, which early railway companies rejected and which privatisation revived in 1994 as track-access charges on Network Rail’s infrastructure.{{r:6}} HS2 is the nearest modern case to his straight, new-alignment idea; its Old Oak Common–Birmingham section is now scheduled for between May 2036 and October 2039, with a full-scheme cost range of £87.7–102.7 billion.{{r:2}} Great Britain has 2,595 mainline stations today, against 22 named places on his plan.{{r:3,1}}</p>

<h2>Plan for Ireland</h2>
<p>The companion plate for Ireland is a Dublin hub with a northern spine to Londonderry carrying branches to Sligo, Donegal, Belfast and Downpatrick, a line west to Galway, and a south-western arm to Kinsale with junctions for Limerick, Waterford and Cork.{{r:1}} Ireland’s real railways, built from 1834, took a similarly radial shape out of Dublin, with Belfast reached by a through service from 1855.{{r:6}} Gray’s Dublin–Londonderry spine was never built as one line.{{r:6}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Gray’s birth year.</b> The library catalogue gives 1787; Wikipedia gives 1788.{{r:1,5}}</li>
<li><b>Cost per mile.</b> Gray gives £1,000 a mile per track in one passage and £8,000–12,000 a mile for four tracks in another; the £12 million total follows the lower figure.{{r:1}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>The scan’s OCR is noisy, especially in footnotes, so some figures were read from the cleanest passage available. The coal toll of about half a million pounds a year is the least certain.{{r:1}}</li>
<li>Fourteen reprinted extracts were sampled rather than read in full.</li>
<li>Route-miles, journey times, build costs and opening dates in the comparison are rounded from general railway histories and should be checked before formal use.{{r:6}}</li>
<li>Gray’s direct-distance saving of a quarter to a third was not checked against 1825 coach roads.</li>
</ul>
'''

meta = {
 "id": ID, "title": "Gray's General Iron Rail-way", "shortDesc": "Thomas Gray's 1825 plan for a national railway",
 "kicker": "Railway History · Great Britain and Ireland, 1820–1825",
 "blurb": "A 1825 book proposing one tolled, steam-hauled national railway from London. Fifteen of its eighteen corridors were built; its cog-rails, six tracks and £12 million price were not.",
 "region": "United Kingdom", "era": "1820–1825", "kind": "Book review",
 "tags": ["england", "scotland", "ireland", "1825", "thomas gray", "national railway", "plan"],
 "categories": ["Early railways", "Railways in England", "Proposed railways in the United Kingdom", "Transport books"],
 "spatial": False, "coords": None, "places": [],
 "leadImage": {"file": "lead.svg",
   "caption": "Gray's 1822 plan (red) over today's main routes (grey). Schematic: his straight lines are laid between the real positions of the towns he named.",
   "alt": "Schematic map of Great Britain. Heavy red straight lines radiate from London to Edinburgh, Glasgow, Holyhead, Bristol, Plymouth and the south-east ports, with thinner grey lines for today's main railways nearby."},
 "related": ["stockton-darlington", "liverpool-manchester", "waverley-route", "metropolitan-railway"],
 "see_also": [
  {"id": "stockton-darlington", "title": "Stockton and Darlington Railway", "note": "opened in 1825, the year of this edition"},
  {"id": "liverpool-manchester", "title": "Liverpool and Manchester Railway", "note": "the pilot line Gray recommended, opened in 1830"},
  {"id": "waverley-route", "title": "Waverley Route", "note": "the closest real chain to Gray's straight trunk, closed in 1969"}],
 "ambox": [{"title": "About the figures", "html": "Built from a close reading of the 1825 fifth edition. Figures from the book are tagged reported. The comparison with today's network uses rounded figures from general railway histories; see <a href='#conflicts-and-open-points'>Conflicts and open points</a>."}],
 "infobox": {"title": "Observations on a General Iron Rail-way", "sub": "Book, 5th edition, 1825",
  "rows": [["Author", "Thomas Gray (1788–1848)"], ["Published", "1st edition 1820; 5th edition London, 1825 {{R}}"], ["Plan", "Radial national railway from London, Great Britain and Ireland"], ["Length", "About 2,000 mi claimed; ≈1,800 mi drawn {{D}}"], ["Price", "£12 million {{R}}"], ["Corridors built", "15 of 18 on the same line {{E}}"], ["Great Britain today", "≈10,000 route-miles {{E}}"], ["Stations", "2,595 (31 Mar 2026) {{R}}"]]},
 "events": [
  {"date": "1822-03-29", "text": "Gray petitions ministers for an inquiry into a general iron rail-way."}],
 "facts": ["Gray's 1822 plan for Great Britain was about 1,800 miles of straight lines, against his own estimate of 2,000 miles?", "Gray priced his whole national railway at £12 million?", "Gray's plan promised London–Edinburgh in 30 hours for three coaches behind one engine?"],
 "footer": "Built Dec 2026 from the 1825 fifth edition and public sources. Maps are redrawn schematics, not survey accuracy."
}
write(ID, meta, body, tables, figures, refs, lead)
print('ok')
