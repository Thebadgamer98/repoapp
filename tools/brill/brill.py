#!/usr/bin/env python3
"""Spec for content/brill-tramway, converted from a pasted research dossier (Dec 2026).
Run from repo root: python3 tools/brill/brill.py  (then thumbs -> render -> merge -> events -> check -> shot)"""
# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'dossiers'))
from lib import tbl, write, mkmap, esc, bars, cols
ID = 'brill-tramway'

# ---- schematic geometry (approximate; chainage-interpolated, not surveyed) ----
MI = {'qr': 0.0, 'wad': 1 + 20/80, 'wes': 2 + 25/80, 'wot': 3 + 65/80, 'chs': 4 + 30/80, 'wood': 5 + 15/80, 'brill': 6 + 18/80}
TOT = MI['brill']
A = (51.8610, -0.9240); B = (51.8200, -1.0000)
import math
def pt(m):
    f = m / TOT
    return (A[0] + (B[0]-A[0]) * f + 0.0022 * math.sin(f * 9.0), A[1] + (B[1]-A[1]) * f + 0.0030 * math.sin(f * 6.0 + 1))
main = [pt(TOT * i / 24) for i in range(25)]
wotp = pt(MI['wot']); wesp = pt(MI['wes'])
kings = [wotp, (wotp[0]-0.004, wotp[1]-0.004), (wotp[0]-0.008, wotp[1]-0.009), (wotp[0]-0.011, wotp[1]-0.015)]
gas = [wesp, (wesp[0]-0.002, wesp[1]-0.001), (wesp[0]-0.004, wesp[1]-0.001)]
towns = [('Quainton Road', *pt(0), 'end', True), ('Waddesdon Road', *pt(MI['wad']), 'start', False),
         ('Westcott', *wesp, 'start', False), ('Wotton', *wotp, 'start', True, -7), ('Church Siding', *pt(MI['chs']), 'start', False, 7),
         ('Wood Siding', *pt(MI['wood']), 'start', False, 4), ('Brill', *pt(MI['brill']), 'start', True, 6)]
lead = mkmap([(main, 'sm-built lead-thick', 'Brill Tramway main line, 1871-72'),
              (kings, 'sm-new', 'Kingswood branch, 1871 to c.1915'), (gas, 'sm-new', 'Westcott gasworks siding, 1888 to c.1916')],
             towns, [('sm-built lead-thick', 'Main line to Brill, 6 mi 18 ch'), ('sm-new', 'Branches and sidings')],
             'Schematic · Aylesbury Vale', kw=190, kpos='bl', m=50, shift=(0, 0), vs=1.0)

# ---- figures ----
def strip():
    y0, sc, x = 34, 60, 150
    Y = lambda m: y0 + sc * m
    o = [f'<svg viewBox="0 0 360 {int(Y(TOT))+30}" role="img" aria-label="Route diagram of the Brill Tramway from Quainton Road to Brill with station mileposts">']
    o.append(f'<line x1="{x}" x2="{x}" y1="{Y(0)}" y2="{Y(TOT)}" class="sm-built" style="stroke-width:3"/>')
    st = [('Quainton Road', 'qr', '0 mi 00 ch · 1871', True), ('Waddesdon Road', 'wad', '~1 mi 20 ch · 1871', False), ('Westcott', 'wes', '~2 mi 25 ch · 1871', False),
          ('Wotton', 'wot', '~3 mi 65 ch · 1871', True), ('Church Siding', 'chs', '~4 mi 30 ch · 1872, c.1899 closed', False),
          ('Wood Siding', 'wood', '~5 mi 15 ch · 1872', False), ('Brill', 'brill', '6 mi 18 ch · 1872', True)]
    for n, k, sub, b in st:
        yy = Y(MI[k])
        o.append(f'<g tabindex="0" data-tip="{esc(n)}: {esc(sub)}"><title>{esc(n)}: {esc(sub)}</title><circle cx="{x}" cy="{yy:.1f}" r="5" class="sm-town"/>'
                 f'<text x="{x+12}" y="{yy+1:.1f}" class="sm-name"{" style=\"font-weight:700\"" if b else ""}>{esc(n)}</text><text x="{x+12}" y="{yy+13:.1f}" class="sm-sub">{esc(sub)}</text></g>')
    yw = Y(MI['wot']) + 9
    o.append(f'<path d="M{x},{yw:.1f} L{x-26},{yw+22:.1f} L{x-52},{yw+40:.1f}" class="sm-new" style="stroke-width:2.5" fill="none"/><text x="{x-56}" y="{yw+44:.1f}" text-anchor="end" class="sm-sub">Kingswood branch</text><text x="{x-56}" y="{yw+56:.1f}" text-anchor="end" class="sm-sub">1 mi 54 ch, to c.1915</text>')
    yg = Y(MI['wes']) + 6
    o.append(f'<path d="M{x},{yg:.1f} L{x-40},{yg+10:.1f}" class="sm-new" style="stroke-width:2.5" fill="none"/><text x="{x-44}" y="{yg+8:.1f}" text-anchor="end" class="sm-sub">Gasworks siding</text><text x="{x-44}" y="{yg+20:.1f}" text-anchor="end" class="sm-sub">1888 to c.1916</text>')
    yb = Y(MI['wood']) + 22
    o.append(f'<line x1="{x-14}" x2="{x+14}" y1="{yb-3:.1f}" y2="{yb-3:.1f}" class="sm-closed" style="stroke-width:2.5"/><text x="{x+12}" y="{Y(MI["wood"])+25:.1f}" class="sm-sub">GWR Bicester cut-off below, 1910</text>')
    o.append(f'<text x="{x}" y="14" text-anchor="middle" class="sm-sub">to Aylesbury and Verney Junction</text><text x="{x}" y="{Y(TOT)+26:.1f}" text-anchor="middle" class="sm-sub">Oxford extension never built</text></svg>')
    return ''.join(o)

def gantt(rows, y0=1870, y1=1936, W=360, x0=8, x1=352):
    sc = (x1 - x0) / (y1 - y0); X = lambda y: x0 + (y - y0) * sc
    H = 24 + 30 * len(rows)
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Timeline of operators and motive power on the Brill Tramway, 1870 to 1936">']
    for yr in range(1870, 1940, 10):
        o.append(f'<line x1="{X(yr):.1f}" x2="{X(yr):.1f}" y1="14" y2="{H-6}" stroke="var(--rule)" stroke-dasharray="2 3"/><text x="{X(yr):.1f}" y="10" text-anchor="middle" class="sm-sub">{yr}</text>')
    for i, (lab, a, b, cls, tip) in enumerate(rows):
        yy = 22 + 30 * i
        o.append(f'<g tabindex="0" data-tip="{esc(lab)}: {esc(tip)}"><title>{esc(lab)}: {esc(tip)}</title><text x="{(X(b) if a>1920 else X(a)):.1f}" y="{yy+8:.1f}" class="lbl" style="text-anchor:{'end' if a>1920 else 'start'}">{esc(lab)}</text>'
                 f'<rect x="{X(a):.1f}" y="{yy+12:.1f}" width="{max(3,X(b)-X(a)):.1f}" height="10" fill="{cls}"/></g>')
    return ''.join(o) + '</svg>'
rowsA = [('Horse tramway', 1871, 1872, 'var(--rule)', '1871 to 1872'), ('Aveling & Porter geared engines', 1872, 1895, 'var(--accent)', '1872 to 1895'),
         ('Manning Wardle saddle tanks', 1894, 1909, 'var(--accent)', '1894 to 1909'), ('MR D Class trials', 1906, 1909, 'var(--rule)', '1906 to 1909'),
         ('MR A Class 4-4-0T pair', 1909, 1935, 'var(--accent)', 'About 1909 to 1935; start inferred from the end of the D Class trials'),
         ('Wotton Tramway (estate)', 1871, 1894, 'var(--rule)', '1871 to 1894'), ('Oxford & Aylesbury Tramroad', 1894, 1899, 'var(--rule)', '1894 to 1899'),
         ('Metropolitan Railway lease', 1899, 1933, 'var(--accent)', '1 Dec 1899 to 1 Jul 1933'), ('London Passenger Transport Board', 1933, 1935.9, 'var(--rule)', '1 Jul 1933 to 30 Nov 1935')]

figures = {
 'fig1': '<figure><figcaption><b>Figure 1. Route diagram</b>Stations at their dossier mileposts, drawn to scale from Quainton Road (top) to Brill (bottom). Milepost values marked ~ are approximate in the source.</figcaption>' + strip()
         + '<div class="fsrc">Mileposts and opening years from the dossier station table {{R}}{{r:6,8,9,10}}. Diagram is schematic {{D}}.</div></figure>',
 'fig2': '<figure><figcaption><b>Figure 2. Operators and motive power, 1871–1935</b>Grey bars are operators and trials; red bars are the principal locomotive classes. Locomotive start and end years are as given in the text; ranges for individual engines are in the locomotive table.</figcaption>' + gantt(rowsA)
         + '<div class="fsrc">Dates from the dossier {{R}}{{r:7,9,10,11,12}}. The A Class start (about 1909) is inferred from the end of the D Class trials {{I}}.</div></figure>',
 'fig3': bars(3, 'Aylesbury to Oxford: three routes', 'Miles. The Brill route was the shortest on paper.',
              [('Via Brill (proposed)', 23, '23 mi'), ('GWR, Princes Risborough', 28, '28 mi'), ('Via Verney Junction', 34, '34 mi')], 'Dossier distances {{R}}.{{r:10,11}}'),
 'fig4': bars(4, 'End-to-end journey time', 'Minutes for the 6-mile trip, bars at the midpoint of the quoted range. Average speeds of about 5.3 and 9.6 mph follow from the 6.23-mile route length {{D}}.',
              [('1872–94, estate era', 70, '65–75'), ('After 1894–95 renewal', 39, '35–43')], 'Dossier timings {{R}}.{{r:6,8,9,10}}'),
 'fig5': bars(5, 'The O&AT rent and what it paid for', 'Annual figures in pounds. The remainder is a difference, not a reported item.',
              [('Rent from the MR', 600, '£600'), ('Dividend to the trustees', 400, '£400'), ('Wayleave and costs', 200, '£200')], 'Dossier {{R}}; remainder derived {{D}}.{{r:10}}'),
 'fig6': bars(6, 'Ruling gradients', 'Steepest grade as a percentage; the 1 in 44 sat on the approaches to Brill; 1 in 60 is 1.67% {{D}}.',
              [('1 in 44', 2.27, '2.27%'), ('1 in 60', 1.67, '1.67%'), ('1 in 100', 1.0, '1.00%')], 'Dossier {{R}}.{{r:6,9}}'),
}

# ---- tables ----
tables = {}
tables['t1'] = tbl(['Date', 'Event'], [
 ['23 Sep 1868', 'A&amp;BR opens Aylesbury to Verney Junction through Quainton Road.{{r:8,10}}'],
 ['Sep 1870', 'Earthworks begin under estate manager R. A. Jones.{{r:9,10}}'],
 ['1 Apr 1871', 'Quainton Road to Wotton (4 mi) and the Kingswood spur open for horse-drawn goods.{{r:8,9}}'],
 ['20 Oct 1871', 'Jones recommends steam locomotives.{{r:9,10}}'],
 ['Mar 1872', 'Extension to Brill opens for passengers.{{r:6,9}}'],
 ['8 Mar 1883', 'Only fatal accident: Ellen Maria Nickalls (or Nicholls) killed near Church Siding.{{r:5,10}}'],
 ['20 Aug 1883', 'Oxford, Aylesbury and Metropolitan Junction Railway Act.{{r:1}}'],
 ['7 Aug 1888', 'Oxford and Aylesbury Tramroad Act incorporates the O&amp;AT.{{r:2}}'],
 ['26 Mar 1889', 'Death of the 3rd Duke of Buckingham and Chandos.{{r:9,10}}'],
 ['1 Apr 1894', 'O&amp;AT takes over the Wotton Tramway.{{r:9,10}}'],
 ['23 Sep 1895', 'Both Aveling &amp; Porter locomotives sold to the Heyford Iron Company.{{r:10,12}}'],
 ['1 Dec 1899', 'Metropolitan Railway working lease begins at £600 a year.{{r:10,11}}'],
 ['2 Apr 1906', 'GC&amp;GW Joint Railway opens through Wotton Underwood.{{r:10}}'],
 ['1 Jul 1910', 'GWR Bicester cut-off opens beneath the tramway; Brill and Ludgershall station opens.{{r:10}}'],
 ['1 Jul 1933', 'Metropolitan Railway passes to the London Passenger Transport Board.{{r:11,14}}'],
 ['30 Nov 1935', 'Last trains run; line closed.{{r:7,10}}'],
 ['Early 1936', 'Track lifted and station fittings auctioned.{{r:10}}']])
tables['t2'] = tbl(['Act', 'Royal Assent', 'Effect'], [
 ['Oxford, Aylesbury and Metropolitan Junction Railway Act 1883 (46 &amp; 47 Vict. c. ccx)', '20 Aug 1883', 'Authorises a 23-mile main line via Brill to Oxford with a 1,650-yd Muswell Hill tunnel {{R}}{{r:1}}'],
 ['Oxford and Aylesbury Tramroad Act 1888 (51 &amp; 52 Vict. c. clxxxv)', '7 Aug 1888', 'Replaces the railway with a roadside tramroad; incorporates the O&amp;AT; power to buy the Wotton Tramway {{R}}{{r:2}}'],
 ['Oxford and Aylesbury Tramroad Act 1892 (55 &amp; 56 Vict. c. cxxxvii)', '27 Jun 1892', 'Further extension of powers {{R}}{{r:3}}'],
 ['Oxford and Aylesbury Tramroad Act 1894 (57 &amp; 58 Vict. c. clxxix)', '17 Aug 1894', 'Further extension of powers {{R}}{{r:4}}'],
 ['London Passenger Transport Act 1933 (23 &amp; 24 Geo. 5 c. 14)', '1933', 'Creates the LPTB and absorbs the Metropolitan Railway {{R}}{{r:14}}']], left=(0, 1, 2))
tables['t3'] = tbl(['Milepost from Quainton Road', 'Station or siding', 'Opened', 'Closed', 'Facilities and notes'], [
 ['0 mi 00 ch', 'Quainton Road', '1 Apr 1871', '30 Nov 1935', 'Interchange with the A&amp;BR (later MR/GCR). Originally a 13 ft (4.0 m) wagon turntable; replaced in 1894–95 by a direct junction curve and bay platform.{{r:8,10}}'],
 ['~1 mi 20 ch', 'Waddesdon Road', '1 Apr 1871', '30 Nov 1935', 'Opened as Waddesdon Road Siding; renamed Waddesdon in 1894 and Waddesdon Road in 1922. Took stone and materials for Waddesdon Manor (1874–89).{{r:9,10}}'],
 ['~2 mi 25 ch', 'Westcott', '1 Apr 1871', '30 Nov 1935', 'Two 1871 brick staff cottages and a timber station hut. Gasworks spur south (1888–1916).{{r:9,10}}'],
 ['~3 mi 65 ch', 'Wotton', '1 Apr 1871', '30 Nov 1935', 'Principal intermediate depot: passing loop, goods siding, blacksmith’s forge. Junction for the Kingswood branch.{{r:8,10}}'],
 ['~4 mi 30 ch', 'Church Siding', 'Mar 1872', 'c. 1899', 'Unstaffed halt and loading bank near Wotton Underwood church; omitted in the 1894–95 rebuild, goods loadings continued to 1899.{{r:9,10}}'],
 ['~5 mi 15 ch', 'Wood Siding', 'Mar 1872', '30 Nov 1935', 'Request halt in Bernwood Forest; resited in 1910 onto the overbridge across the GWR Bicester cut-off.{{r:9,10}}'],
 ['6 mi 18 ch', 'Brill', 'Mar 1872', '30 Nov 1935', 'Terminus at the foot of Tram Hill, 0.75 mi (1.2 km) north of the village. Run-round loop, brick engine shed, goods shed and siding to the Brill Brick &amp; Tile Works.{{r:6,10}}']], left=(0, 1, 4))
tables['t4'] = tbl(['Branch', 'Years', 'Length', 'Purpose'], [
 ['Kingswood / Winchendon', '1871 to c. 1915', '1 mi 54 ch (2.70 km)', 'Coal wharf at Kingswood and an adjacent brick and tile works; lifted soon after traffic ceased.{{r:8,9,10}}'],
 ['Westcott gasworks siding', '1888 to c. 1916', 'Short spur', 'Coal for Baron Ferdinand de Rothschild’s private gasworks lighting Waddesdon Manor; closed in First World War coal rationing.{{r:9,10}}']], left=(0, 1, 3))
tables['t5'] = tbl(['Locomotive', 'Builder and works no.', 'Built', 'Type', 'Years on the line', 'Fate'], [
 ['Aveling No. 1', 'Aveling &amp; Porter, 807', 'Jan 1872', '0-4-0 geared', '1872–95', 'Sold 23 Sep 1895 to Heyford Iron Co.{{r:9,12}}'],
 ['Aveling No. 2', 'Aveling &amp; Porter, 846', 'Jun or Sep 1872', '0-4-0 geared', '1872–95', 'Sold 23 Sep 1895 to Heyford Iron Co.{{r:9,12}}'],
 ['<i>Huddersfield</i>', 'Manning Wardle, 616', '1876 (ex-<i>Prestwich</i>)', '0-6-0ST', '1894–96/99', 'Withdrawn, sold 1901.{{r:9,10}}'],
 ['<i>Earl Temple</i> / Brill No. 1', 'Manning Wardle, 1249', '1894', '0-6-0ST', '1894–1909', 'Renamed 1899; sold by the MR 1909.{{r:9,10}}'],
 ['<i>Wotton</i> No. 2', 'Manning Wardle, 1415', '1899', '0-6-0ST', '1899–1909', 'Bought 7 Feb 1899; sold 1909.{{r:9,10}}'],
 ['MR D Class Nos 71, 72', 'Metropolitan Railway', 'not given', '2-4-0T', '1906–09', 'Unsatisfactory trials.{{r:10,11}}'],
 ['MR No. 23 (later L45)', 'Beyer, Peacock, 710', '1866', 'A Class 4-4-0T', 'to 1935', 'Renumbered L45 in 1933.{{r:10,12}}'],
 ['MR No. 41', 'Beyer, Peacock, 904', '1869', 'A Class 4-4-0T', 'to 1935', 'Worked alternate weeks with No. 23.{{r:10,12}}']], left=(0, 1, 2, 3, 4, 5))
tables['t6'] = tbl(['Stock', 'Period', 'Description'], [
 ['Combined passenger and brake carriage', '1872–95', 'Four-wheeled, resembling an enclosed horse tramcar, with a second-hand GWR coach.{{r:6,10}}'],
 ['Two Bristol-built carriages', '1895', '40 seats each, four-wheeled, bought by the O&amp;AT from the Bristol Wagon &amp; Carriage Works.{{r:10}}'],
 ['MR eight-wheeler', 'Oct 1899 onward', '70 seats, rigid, built 1865–66; later a small pool of similar MR stock, one on passengers and others as goods brake vans.{{r:10,11}}'],
 ['Estate goods wagons', '1870s onward', 'Four-wheeled open coal and agricultural wagons, 5 long tons tare, 10 long tons capacity, 3.75-ton axle-end wheel load.{{r:6,10}}'],
 ['Cattle wagons', '1920s', 'Two added; foreign LNWR, GWR, Midland and Great Central wagons ran routinely.{{r:6,10}}']], left=(0, 1, 2))
tables['t7'] = tbl(['Period', 'Trains each way', 'End-to-end time', 'Stops'], [
 ['1872–94 (Wotton Tramway)', '2 mixed daily', '65–75 min; under 6 mph', 'All stations'],
 ['After 1894–95 and 1899', '4 weekdays, no Sunday service', '35–43', 'Westcott and Wood Siding by request']], left=(0, 1, 2, 3))
tables['t8'] = tbl(['Competing line', 'Opened', 'Effect on the tramway'], [
 ['GC&amp;GW Joint Railway', '2 Apr 1906', 'Main-line station at Wotton within walking distance of the tramway halt; no physical junction.{{r:10,11}}'],
 ['GWR Bicester cut-off', '1 Jul 1910', 'Passes beneath the tramway near Wood Siding; Brill and Ludgershall station about 0.75 mi (1.2 km) northwest of the terminus.{{r:10,11}}']], left=(0, 1, 2))
tables['t9'] = tbl(['Measure', 'Value'], [
 ['Gauge', '4 ft 8½ in (1,435 mm) {{R}}'],
 ['Main line length (post-1895)', '6 mi 18 ch (6.23 mi, 10.02 km); sources quote 6 mi to 6 mi 36 ch'],
 ['Ruling gradients', '1 in 44 near Brill; 1 in 60 to 1 in 100 elsewhere'],
 ['Minimum curve radius', '75 ft (23 m) in original sidings, eased in 1894'],
 ['Rail, post-1894', 'Second-hand bullhead and flat-bottom, about 70–75 lb/yd'],
 ['Original track', 'Light bridge-section rails on longitudinal sleepers'],
 ['Working', 'Single track, “one engine in steam”, no block signalling']], left=(0, 1))

refs = [
 {'n': 1, 'html': 'Oxford, Aylesbury and Metropolitan Junction Railway Act 1883 (46 &amp; 47 Vict. c. ccx), Royal Assent 20 August 1883. Type: Primary (statute).'},
 {'n': 2, 'html': 'Oxford and Aylesbury Tramroad Act 1888 (51 &amp; 52 Vict. c. clxxxv), Royal Assent 7 August 1888. Type: Primary (statute).'},
 {'n': 3, 'html': 'Oxford and Aylesbury Tramroad Act 1892 (55 &amp; 56 Vict. c. cxxxvii), Royal Assent 27 June 1892. Type: Primary (statute).'},
 {'n': 4, 'html': 'Oxford and Aylesbury Tramroad Act 1894 (57 &amp; 58 Vict. c. clxxix), Royal Assent 17 August 1894. Type: Primary (statute).'},
 {'n': 5, 'html': '<i>Bucks Herald</i>, report of the inquest on the Church Siding fatality, March 1883. Type: Primary (press).'},
 {'n': 6, 'html': '<i>The Railway Magazine</i>, 1899 survey of the Brill line. Type: Contemporary press.'},
 {'n': 7, 'html': 'London Passenger Transport Board closure records, 1935. Type: Primary (administrative).'},
 {'n': 8, 'html': 'Jones, Kenneth G. Railway monograph on the Brill Tramway. Type: Secondary. Title and imprint were not given in the text supplied.'},
 {'n': 9, 'html': 'Melton, Ian. Railway monograph on the Brill Tramway. Type: Secondary. Title and imprint were not given in the text supplied.'},
 {'n': 10, 'html': 'Simpson, Bill. Railway monograph on the Brill Tramway and the Metropolitan Railway. Type: Secondary. Title and imprint were not given in the text supplied.'},
 {'n': 11, 'html': 'Jackson, Alan A. Railway monograph on the Metropolitan Railway. Type: Secondary. Title and imprint were not given in the text supplied.'},
 {'n': 12, 'html': 'London Transport Museum accession files (locomotive and rolling-stock records). Type: Museum archive.'},
 {'n': 13, 'html': 'Buckinghamshire Railway Centre collection records. Type: Museum archive. Listed in the research plan; not cited for a specific claim in the text supplied.'},
 {'n': 14, 'html': 'London Passenger Transport Act 1933 (23 &amp; 24 Geo. 5 c. 14). Type: Primary (statute). Cited in the dossier text but not named in its research plan.'},
]

body = '''<p>The <b>Brill Tramway</b> (built as the Wotton Tramway, later the Oxford &amp; Aylesbury Tramroad, and from 1899 the Metropolitan Railway Brill Branch) was a standard-gauge rural light railway in the Aylesbury Vale of Buckinghamshire.{{r:8,10}} The 3rd Duke of Buckingham and Chandos built it between 1870 and 1872 to carry agricultural produce, coal and bricks, and it ran about 6 miles (9.7 km) southwest from a junction at Quainton Road to a terminus near Brill.{{r:6,10}}</p>
<p>It was rebuilt in 1894–95 as the first stage of an Oxford trunk tramroad that was never built, leased to the Metropolitan Railway (MR) in 1899 and absorbed by the London Passenger Transport Board (LPTB) in 1933, which made an isolated rural shuttle the northwestern extremity of the London Underground network.{{r:10,11}} Persistent deficits after two main lines were built through the district led the LPTB to close it after the last trains on 30 November 1935.{{r:7,10}}</p>
<p>Station milepost values marked “~” and several dates are approximate in the source; where sources disagree the differences are listed under <a href="#conflicts-and-open-points">Conflicts and open points</a>. The finance section of the source text breaks off mid-sentence; see <a href="#financial-performance-and-closure">Financial performance and closure</a>.</p>
{{table:t1}}

<h2>History</h2>
<h3>Estate origins and construction (1870–1872)</h3>
<p>The Aylesbury and Buckingham Railway (A&amp;BR) opened a single-track line from Aylesbury to Verney Junction through Quainton Road on 23 September 1868, but the estates of Richard Plantagenet Campbell Temple-Nugent-Brydges-Chandos-Grenville, 3rd Duke of Buckingham and Chandos, around Wotton Underwood lay several miles west of it.{{r:8,10}} The Duke, who had chaired the London and North Western Railway from 1853 to 1861, resolved to build a low-cost private tramway for coal, timber, livestock and farm goods.{{r:8,9}}</p>
<p>The route crossed the Duke’s own land except for a short strip near Quainton Road leased from the Winwood Charity Trust, so no Act of Parliament was needed.{{r:8,10}} Earthworks began in September 1870 under estate surveyor and manager R. A. Jones.{{r:9,10}} The first 4 miles (6.4 km) from Quainton Road to Wotton, with a 1 mile 54 chain (2.7 km) freight spur to a coal wharf at Kingswood, opened for horse-drawn goods on 1 April 1871.{{r:8,9}}</p>
<p>Merchants and residents of Brill, about 2 miles (3.2 km) west of Wotton, petitioned the Duke for an extension and passenger carriages. A line of about 2 miles via Wood Siding to a terminus at the foot of Tram Hill, 0.75 miles (1.2 km) north of the village, opened in March 1872.{{r:6,8,9,10}} On 20 October 1871 Jones had already recommended steam locomotives, and two geared Aveling &amp; Porter engines arrived in 1872 as the enterprise became the Brill Tramway.{{r:9,10}}</p>
{{figure:fig1}}

<h3>Main-line neighbours and the 1883 accident</h3>
<p>Through the 1870s and early 1880s the tramway was a semi-independent estate railway under Jones.{{r:8,10}} Interchange at Quainton Road was hampered by a 13 ft (4.0 m) wagon turntable instead of a direct turnout and by the A&amp;BR secretary and traffic manager J. G. Rowe, who levied punitive transfer charges on through wagons in an attempt to divert traffic or force a sale.{{r:9,10}}</p>
<p>Despite frequent low-speed derailments, the line had one fatal accident in 64 years. On 8 March 1883 Ellen Maria Nickalls (or Nicholls), a domestic servant at Wotton House, was struck and killed near Church Siding while walking along the unfenced formation. The coroner returned a verdict of accidental death and cleared the driver, James Challis.{{r:5,10}}</p>

<h3>Oxford extension schemes and statutory reconstitution (1883–1895)</h3>
<p>In the early 1880s the MR began projecting routes northwest from London, and absorbed the A&amp;BR in 1891.{{r:11}} The Duke, allied with Sir Harry Verney and Baron Ferdinand de Rothschild of Waddesdon Manor, promoted a 23-mile (37 km) standard-gauge line from Quainton Road via Brill to Oxford.{{r:10,11}} The Oxford, Aylesbury and Metropolitan Junction Railway Act 1883 authorised upgrading the tramway, a 1,650-yard (1,510 m) tunnel under Muswell Hill west of Brill, and a terminus near Magdalen Bridge at St Clement’s.{{r:1,10}}</p>
<p>The MR funded surveys, and the route was shorter than the GWR’s 28 miles via Princes Risborough and the 34 miles via Verney Junction, but investors balked at the tunnel cost.{{r:10,11}}</p>
{{figure:fig3}}
<p>After the five-year construction window lapsed, the Oxford and Aylesbury Tramroad Act 1888 swapped the railway for a cheaper roadside tramroad climbing over Muswell Hill, incorporated the Oxford &amp; Aylesbury Tramroad Company (O&amp;AT) and empowered it to buy and rebuild the Wotton Tramway.{{r:2,10}} The 3rd Duke died on 26 March 1889, and his nephew William Stephen Gore-Langton, 4th Earl Temple of Stowe, took over.{{r:9,10}} Acts of 1892 and 1894 followed. Because these powers pre-dated the Light Railways Act 1896 (59 &amp; 60 Vict. c. 48), the line was reconstituted under its private Tramroad Acts rather than a Light Railway Order.{{r:3,4,10}}</p>
{{table:t2}}
<p>The O&amp;AT took over the Wotton Tramway on 1 April 1894, keeping Jones as general manager.{{r:9,10}} Between 1894 and 1895 contractors relaid the line with transverse sleepers and heavier rails, eased sharp curves, put in a direct junction curve at Quainton Road and replaced the geared engines with saddle tanks to meet Board of Trade passenger standards.{{r:6,10}} The Brill–Oxford capital never appeared and the western section stayed unbuilt.{{r:10,11}}</p>

<h3>Metropolitan lease, main-line encirclement and closure (1899–1935)</h3>
<p>The MR took over operation under a working lease on 1 December 1899, paying the O&amp;AT a fixed £600 a year.{{r:10,11}} The O&amp;AT survived as a holding company, using the rent to pay the Winwood Charity Trust wayleave and a £400 dividend to the 4th Earl Temple’s trustees.{{r:10}}</p>
{{figure:fig5}}
<p>Within a decade two new main lines cut across the catchment.{{r:10,11}}</p>
{{table:t8}}
<p>Neither had a junction with the tramway, but both offered faster direct services to London, Aylesbury and the Midlands and took away its core traffic.{{r:10,11}} On 1 July 1933 the MR became part of the LPTB under the London Passenger Transport Act 1933.{{r:11,14}} Facing deficits and rural bus competition, the LPTB withdrew all services after the last trains on Saturday 30 November 1935, and the track was lifted and station fittings auctioned in early 1936.{{r:7,10}}</p>
{{figure:fig2}}

<h2>Route, gauge, length and key stations</h2>
<h3>Track geometry, permanent way and civil engineering</h3>
<p>The tramway was built to standard gauge, 4 ft 8½ in (1,435 mm), so main-line goods wagons could run onto estate sidings without transshipment.{{r:6,8}}</p>
<ul>
<li><b>Permanent way.</b> In 1870–72 light bridge-section rails were spiked to longitudinal timber sleepers flush with the ballast so horses would not trip. The 1894–95 rebuild replaced them with transverse sleepers carrying second-hand bullhead and flat-bottom rail of about 70–75 lb/yd.{{r:6,8,9,10}}</li>
<li><b>Alignment and gradients.</b> To avoid cuttings, embankments and viaducts the route followed the contours and curved around field boundaries. The ruling gradient was 1 in 44 (2.27%) on the Brill approaches and 1 in 60 to 1 in 100 elsewhere; the tightest curves, 75 ft (23 m) radius in original sidings, were eased in 1894.{{r:6,9,10}}</li>
<li><b>Signalling and crossings.</b> Single track throughout, worked on “one engine in steam” principles with no fixed block signalling. Farm tracks and parish roads were crossed on the level without keepers, and crews stopped to open and shut wooden field gates.{{r:6,8,10}}</li>
<li><b>Platforms.</b> The 1871–72 stations were earth banks about 6 in (150 mm) high retained by timber planking. When the MR loaned a main-line eight-wheeled carriage in October 1899, 80–100 ft (24–30 m) of each platform was raised to standard height.{{r:9,10}}</li>
</ul>
{{table:t9}}
{{figure:fig6}}
<h3>Route length and branches</h3>
<p>After 1895 the main line from Quainton Road to Brill measured 6 miles 18 chains (6.23 mi, 10.02 km), though contemporary sources quote anywhere from 6 miles to 6 miles 36 chains depending on whether terminal headshunts and the Quainton Road junction curves are counted.{{r:6,8,10}} Two industrial spurs left the main line.</p>
{{table:t4}}
<h3>Stations, halts and sidings</h3>
{{table:t3}}

<h2>Locomotives and rolling stock</h2>
<h3>Motive power</h3>
<ul>
<li><b>Horses (1871–72).</b> Draught horses walked between the longitudinal sleepers, hauling one or two wagons at roughly 3 to 4 mph (5 to 6.5 km/h).{{r:8,9}}</li>
<li><b>Aveling &amp; Porter geared engines (1872–95).</b> Two single-cylinder, flywheel-and-chain-driven 0-4-0 traction-engine locomotives from Aveling &amp; Porter of Rochester cost £398 to £400 each.{{r:6,12}} Each weighed about 7 to 9 long tons, with a 7 in × 10 in (178 × 254 mm) cylinder on top of the boiler, 3 ft (914 mm) wheels and an open footplate. Locals called them “Old Chainey” for the noisy drive chains, and they struggled on grades with a governed maximum of 4 to 8 mph (6.5 to 13 km/h).{{r:6,10,12}} Barred from passenger working after the rebuild, both were sold on 23 September 1895 to the Heyford Iron Company (later Nether Heyford Brickworks) in Northamptonshire.{{r:10,12}}</li>
<li><b>Manning Wardle 0-6-0 saddle tanks (1894–1909).</b> The O&amp;AT bought three inside-cylinder engines from Manning, Wardle &amp; Co. of Leeds, weighing about 10–13 long tons on 3 ft 0 in coupled wheels with a 10 ft 9 in wheelbase.{{r:6,10}} <i>Huddersfield</i> (No. 616, built 1876, ex-<i>Prestwich</i>) came second-hand in 1894 and was withdrawn between 1896 and 1899 for worn condition and sold in 1901. <i>Earl Temple</i> (No. 1249, 1894) was bought new by the 4th Earl and leased to the O&amp;AT, renamed Brill No. 1 in 1899 and sold by the MR in 1909. <i>Wotton</i> No. 2 (No. 1415, 1899) was bought on 7 February 1899 to replace <i>Huddersfield</i> and also sold in 1909.{{r:9,10}}</li>
<li><b>Metropolitan Railway locomotives (1906–35).</b> After unsatisfactory trials of MR D Class 2-4-0T Nos 71 and 72 in 1906–09, the MR gave the branch to two veteran Beyer, Peacock A Class 4-4-0T condensing tank engines, worked in alternate weeks until closure: No. 23 (works no. 710, 1866, renumbered London Transport L45 in 1933) and No. 41 (no. 904, 1869).{{r:10,11,12}}</li>
</ul>
{{table:t5}}
<h3>Passenger carriages and goods stock</h3>
{{table:t6}}

<h2>Operations, traffic and finances</h2>
<h3>Freight and passenger traffic</h3>
<p>Freight was always the mainstay.{{r:6,8}} Outbound loads were bricks, tiles and drainpipes from the Brill Brick and Tile Works, which supplied millions of bricks for the Great Central Railway’s London Extension in 1895–99, plus Bernwood Forest timber, hay, grain, livestock and daily milk churns for London. Inbound came coal, road stone and fertiliser, and in the 1870s and 1880s large quantities of building stone and coal for Waddesdon Manor.{{r:6,9,10}}</p>
<p>Passenger traffic was sparse. Brill parish had only 1,206 inhabitants at the 1901 census, and the station stood 0.75 miles north of the town.{{r:10}} Journey times roughly halved after the renewal, from about 5.3 mph to about 9.6 mph {{D}}.</p>
{{table:t7}}
{{figure:fig4}}
<h3>Financial performance and closure</h3>
<p>Even in its busiest years in the late 1890s the tramway made minimal net profit.{{r:9,10}} <b>The source text breaks off in the middle of the next sentence</b>, which begins to describe the effect of the Great Central (1906) and Great Western (1910) lines. The remaining finance discussion, any traffic or revenue tables and the dossier’s own conflicts and source sections were not supplied, so no further figures are given here. The only reported money figures are the £600 rent and £400 dividend above, and the £398–£400 price of each Aveling &amp; Porter engine.</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Opening dates.</b> The dossier flags exact 1871–72 opening dates as disputed between primary documents and secondary histories; the pasted text uses 1 April 1871 for Quainton Road to Wotton and “March 1872” for the Brill extension, and does not give the competing dates.{{r:6,8,9}}</li>
<li><b>Route length.</b> 6 mi 18 ch is used here; sources quote 6 mi to 6 mi 36 ch depending on headshunts and junction curves.{{r:6,8,10}} The first section is described as 4 miles to Wotton, while the station table puts Wotton at about 3 mi 65 ch.</li>
<li><b>Locomotive histories.</b> The dossier flags renumbering sequences as inconsistent between sources; the pasted text does not list them. Aveling No. 2 was delivered in June or September 1872, and <i>Huddersfield</i> was withdrawn at some point in 1896–99.{{r:9,10,12}}</li>
<li><b>Date of the MR takeover.</b> The lease is dated 1 December 1899, but the text also places the MR’s loan of a carriage and takeover of operations in October 1899.{{r:10,11}}</li>
<li><b>Closure.</b> The dossier flags the formal date of final closure as disputed; 30 November 1935, when services ended, is the only date given in the pasted text.{{r:7,10}}</li>
<li><b>The 1883 victim.</b> Ellen Maria Nickalls is also recorded as Nicholls.{{r:5,10}}</li>
<li><b>Waddesdon Manor deliveries.</b> This dossier gives 1874–89 for the heavy stone and material deliveries; the <i>Metropolitan Railway</i> article in this app dates the Manor’s construction 1876–89 and gives its own goods tonnages for the line.</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>The pasted dossier ends mid-sentence in the finances section, so traffic and revenue series, any conflicts section and the dossier’s own numbered source list are missing. The reference list above is rebuilt from the research plan and the citation numbers in the text.</li>
<li>Station mileposts marked “~” are approximate. The route map and diagram are schematic, with station positions placed by milepost along an approximate course, and are not surveyed.</li>
<li>The book titles of the monographs by Jones, Melton, Simpson and Jackson were not in the text supplied.</li>
<li>The A Class start year of about 1909 in Figure 2 is inferred from the end of the D Class trials.</li>
</ul>
'''

meta = {
 "id": ID, "title": "Brill Tramway", "shortDesc": "Rural Buckinghamshire branch of the Metropolitan Railway",
 "kicker": "Railway History · Aylesbury Vale, Buckinghamshire, England",
 "blurb": "An estate tramway built by the Duke of Buckingham in 1871, rebuilt for an Oxford line that never came, run by the Metropolitan Railway from 1899 and closed in 1935.",
 "region": "United Kingdom", "era": "1870–1935", "kind": "Line history",
 "tags": ["england", "buckinghamshire", "tramway", "light railway", "metropolitan railway", "duke of buckingham", "1871"],
 "categories": ["Railway lines in South East England", "Metropolitan Railway", "Closed railway lines in South East England", "Rail transport in Buckinghamshire", "Estate railways", "Standard gauge railways in England"],
 "coords": {"lat": 51.84, "lon": -0.96},
 "places": [
  {"name": "Quainton Road", "lat": 51.861, "lon": -0.924, "section": "route-gauge-length-and-key-stations"},
  {"name": "Wotton Underwood", "lat": 51.845, "lon": -0.968, "section": "route-gauge-length-and-key-stations"},
  {"name": "Brill", "lat": 51.820, "lon": -1.000, "section": "route-gauge-length-and-key-stations"}],
 "leadImage": {"file": "lead.svg",
   "caption": "The Brill Tramway from Quainton Road to Brill, with the Kingswood branch and the Westcott gasworks siding. Schematic: stations are placed by milepost along an approximate course, not surveyed.",
   "alt": "Schematic map of a single heavy line running southwest from Quainton Road through Waddesdon Road, Westcott, Wotton, Church Siding and Wood Siding to Brill, with short branches at Westcott and Wotton."},
 "related": ["metropolitan-railway", "light-railways-england", "waverley-route"],
 "see_also": [
  {"id": "metropolitan-railway", "title": "Metropolitan Railway", "note": "the operator from 1899, with a case study of this line"},
  {"id": "light-railways-england", "title": "Light railways in England", "note": "other rural lines of the same kind"},
  {"id": "waverley-route", "title": "Waverley Route", "note": "another line closed after main-line competition"}],
 "ambox": [{"title": "About this article", "html": "Built from a pasted research dossier whose text ends mid-sentence in the finance section; no figures were added to fill the gap. Source discrepancies are kept; see <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox": {"title": "Brill Tramway", "sub": "Estate tramway, later Metropolitan Railway branch",
  "rows": [["Locale", "Aylesbury Vale, Buckinghamshire, England"], ["Termini", "Quainton Road and Brill"], ["Opened", "1 April 1871 (goods); March 1872 (to Brill) {{R}}"], ["Closed", "30 November 1935 {{R}}"], ["Length", "6 mi 18 ch (10.02 km) {{R}}"], ["Gauge", "4 ft 8½ in (1,435 mm)"], ["Builder", "3rd Duke of Buckingham and Chandos"], ["Operators", "Wotton Tramway; Oxford &amp; Aylesbury Tramroad (1894); Metropolitan Railway (1899); LPTB (1933)"], ["#", "Operations"], ["Rent from MR", "£600 a year {{R}}"], ["Trains in 1900s", "4 each way, weekdays {{S}}"], ["End-to-end time", "35–43 min {{S}}"], ["Fatal accidents", "One, 8 March 1883 {{R}}"]]},
 "events": [
  {"date": "1871-04-01", "text": "Quainton Road to Wotton and the Kingswood spur open for horse-drawn goods."},
  {"date": "1871-10-20", "text": "Estate manager R. A. Jones recommends buying steam locomotives."},
  {"date": "1883-03-08", "text": "Ellen Maria Nickalls is killed near Church Siding, the line's only fatal accident."},
  {"date": "1883-08-20", "text": "Royal Assent for the Oxford, Aylesbury and Metropolitan Junction Railway Act."},
  {"date": "1888-08-07", "text": "Oxford and Aylesbury Tramroad Act incorporates the company that will rebuild the line."},
  {"date": "1889-03-26", "text": "The 3rd Duke of Buckingham and Chandos dies."},
  {"date": "1894-04-01", "text": "The Oxford & Aylesbury Tramroad Company takes over the Wotton Tramway."},
  {"date": "1895-09-23", "text": "The two Aveling & Porter locomotives are sold to the Heyford Iron Company."},
  {"date": "1899-12-01", "text": "The Metropolitan Railway starts working the line for £600 a year."},
  {"date": "1933-07-01", "text": "The Metropolitan Railway passes to the London Passenger Transport Board."},
  {"date": "1935-11-30", "text": "The last trains run on the Brill branch."}],
 "facts": ["the Brill Tramway, built by a duke to move bricks and coal, ended up as the northwestern tip of the London Underground?", "the Brill Tramway had one fatal accident in 64 years, on 8 March 1883?", "the Brill Tramway's two first steam engines were nicknamed Old Chainey for their noisy drive chains?"],
 "footer": "Converted from a pasted research dossier, Dec 2026. Figures follow the dossier; the source text ends mid-sentence in the finance section."}
write(ID, meta, body, tables, figures, refs, lead)
print('ok')
