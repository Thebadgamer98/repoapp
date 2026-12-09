#!/usr/bin/env python3
"""Spec for content/liverpool-overhead-railway, converted from a pasted research dossier (Dec 2026).
Run from repo root: python3 tools/liverpool/lor.py  (then thumbs -> render -> merge -> events -> check -> shot)"""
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
from lib import tbl, write, mkmap, esc, bars
ID = 'liverpool-overhead-railway'

# ---- coordinates exactly as given in the dossier (section 12); only those sites have a position ----
C = {'sl': (53.4675, -3.0086), 'sands': (53.4614, -3.0147), 'glad': (53.4558, -3.0119), 'alex': (53.4494, -3.0089),
     'canada': (53.4350, -3.0011), 'nelson': (53.4233, -3.0008), 'bram': (53.4267, -3.0014), 'pier': (53.4051, -2.9939),
     'james': (53.4036, -2.9922), 'canning': (53.4008, -2.9906), 'wapping': (53.3975, -2.9892),
     'herc': (53.3803, -2.9722), 'portal': (53.3803, -2.9704), 'dingle': (53.3806, -2.9589)}
core = [C[k] for k in ('alex', 'canada', 'nelson', 'pier', 'james', 'canning', 'wapping', 'herc')]
north = [C[k] for k in ('alex', 'glad', 'sands')]
south = [C[k] for k in ('herc', 'portal', 'dingle')]
link = [C[k] for k in ('sands', 'sl')]
towns = [('Seaforth & Litherland', *C['sl'], 'start', True), ('Seaforth Sands', *C['sands'], 'start', False, 2), ('Gladstone Dock', *C['glad'], 'start', False),
         ('Alexandra Dock', *C['alex'], 'start', False), ('Canada Dock', *C['canada'], 'start', False), ('Nelson Dock', *C['nelson'], 'start', False),
         ('Pier Head', *C['pier'], 'start', True, -5), ('Canning', *C['canning'], 'start', False, 5),
         ('Herculaneum', *C['herc'], 'end', False, -6), ('Dingle', *C['dingle'], 'start', True, 0)]
lead = mkmap([(core, 'sm-built lead-thick', 'Original line, 1893'), (north, 'sm-new', 'Seaforth Sands extension, 1894'),
              (south, 'sm-closed', 'Dingle extension and tunnel, 1896'), (link, 'sm-prop', 'Link to the Lancashire & Yorkshire line, 1905')],
             towns, [('sm-built lead-thick', '1893 original line'), ('sm-new', '1894 northern extension'), ('sm-closed', '1896 Dingle tunnel'), ('sm-prop', '1905 L&YR link')],
             'Schematic · Mersey docks', kw=150, kpos='bl', m=40, shift=(55, 0), vs=1.0)

# ---- figures ----
ST = [  # (name, opened, closed note, flag) flag: 0 normal,1 closed early,2 key
 ('Seaforth & Litherland', 1905.5, 1956.99, 2), ('Seaforth Sands', 1894.3, 1956.99, 0), ('Gladstone Dock', 1930.45, 1956.99, 0),
 ('Alexandra Dock', 1893.17, 1956.99, 0), ('Langton Dock', 1893.17, 1906.17, 1), ('Brocklebank Dock', 1893.17, 1956.99, 0), ('Canada Dock', 1893.17, 1956.99, 0),
 ('Huskisson Dock', 1893.17, 1956.99, 0), ('Sandon Dock', 1893.17, 1896.3, 1), ('Nelson Dock', 1896.3, 1956.99, 0), ('Clarence Dock', 1893.17, 1956.99, 0),
 ('Princes Dock', 1893.17, 1941.2, 1), ('Pier Head', 1893.17, 1956.99, 2), ('James Street', 1893.17, 1956.99, 0), ('Canning', 1893.17, 1956.99, 0),
 ('Wapping Dock', 1893.17, 1956.99, 0), ('Brunswick Dock', 1893.17, 1956.99, 0), ('Toxteth Dock', 1893.17, 1956.99, 0), ('Herculaneum Dock', 1893.17, 1956.99, 0),
 ('Dingle', 1896.97, 1956.99, 2)]
TIPS = {'Seaforth & Litherland': '2 Jul 1905 to 30/31 Dec 1956', 'Seaforth Sands': '30 Apr 1894 to 30/31 Dec 1956', 'Gladstone Dock': '16 Jun 1930 to 30/31 Dec 1956',
        'Langton Dock': '6 Mar 1893 to 5 Mar 1906', 'Sandon Dock': '6 Mar 1893 to before May 1896', 'Nelson Dock': 'by May 1896 to 30/31 Dec 1956',
        'Princes Dock': '6 Mar 1893 to 13 Mar 1941', 'Dingle': '21 Dec 1896 to 30/31 Dec 1956', 'Herculaneum Dock': '6 Mar 1893 (1st site); resited 21 Dec 1896'}

def strip():
    x, y0, dy = 150, 30, 24
    H = y0 + dy * len(ST) + 36
    o = [f'<svg viewBox="0 0 360 {H}" role="img" aria-label="Route diagram of the Liverpool Overhead Railway: 20 stations in order from Seaforth and Litherland in the north to Dingle in the south, not to scale">']
    o.append(f'<text x="{x}" y="12" text-anchor="middle" class="sm-sub">NORTH · to Southport (L&amp;YR)</text>')
    o.append(f'<line x1="{x}" x2="{x}" y1="{y0}" y2="{y0+dy*(len(ST)-1)}" class="sm-built" style="stroke-width:3"/>')
    o.append(f'<line x1="{x}" x2="{x}" y1="{y0+dy*(len(ST)-1)-dy*0.9:.0f}" y2="{y0+dy*(len(ST)-1)}" class="sm-closed" style="stroke-width:5"/>')
    for i, (n, a, b, f) in enumerate(ST):
        yy = y0 + dy * i
        tip = TIPS.get(n, '6 Mar 1893 to 30/31 Dec 1956')
        cls = 'sm-town'
        extra = ' style="opacity:.55"' if f == 1 else ''
        o.append(f'<g tabindex="0" data-tip="{esc(n)}: {esc(tip)}"><title>{esc(n)}: {esc(tip)}</title><circle cx="{x}" cy="{yy}" r="{5 if f==2 else 4}" class="{cls}"{extra}/>'
                 f'<text x="{x+12}" y="{yy+4}" class="sm-name"{" style=\"font-weight:700\"" if f==2 else (" style=\"opacity:.65\"" if f==1 else "")}>{esc(n)}</text></g>')
    notes = {'Langton Dock': 'closed 1906', 'Sandon Dock': 'replaced by Nelson', 'Princes Dock': 'bombed 1941', 'Gladstone Dock': 'added 1930',
             'Seaforth & Litherland': 'L&YR interchange', 'Pier Head': 'ferry', 'James Street': 'Mersey Railway', 'Dingle': 'underground'}
    for i, (n, a, b, f) in enumerate(ST):
        if n in notes:
            o.append(f'<text x="{x-12}" y="{y0+dy*i+4}" text-anchor="end" class="sm-sub">{esc(notes[n])}</text>')
    o.append(f'<text x="{x}" y="{H-8}" text-anchor="middle" class="sm-sub">SOUTH · Dingle tunnel (dashed, ~0.5 mi)</text></svg>')
    return ''.join(o)

def lifespans(W=360, x0=118, x1=350, y0=1890, y1=1960):
    sc = (x1 - x0) / (y1 - y0); X = lambda y: x0 + (y - y0) * sc
    rh = 17; H = 26 + rh * len(ST) + 8
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Station lifespans on the Liverpool Overhead Railway, 1893 to 1956">']
    for yr in range(1900, 1960, 20):
        o.append(f'<line x1="{X(yr):.1f}" x2="{X(yr):.1f}" y1="16" y2="{H-6}" stroke="var(--rule)" stroke-dasharray="2 3"/><text x="{X(yr):.1f}" y="11" text-anchor="middle" class="sm-sub">{yr}</text>')
    for i, (n, a, b, f) in enumerate(ST):
        yy = 22 + rh * i; tip = TIPS.get(n, '6 Mar 1893 to 30/31 Dec 1956')
        fill = 'var(--rule)' if f == 1 else 'var(--accent)'
        o.append(f'<g tabindex="0" data-tip="{esc(n)}: {esc(tip)}"><title>{esc(n)}: {esc(tip)}</title><text x="{x0-4}" y="{yy+9}" text-anchor="end" class="lbl">{esc(n)}</text>'
                 f'<rect x="{X(a):.1f}" y="{yy}" width="{max(3, X(b)-X(a)):.1f}" height="10" fill="{fill}"/></g>')
    return ''.join(o) + '</svg>'

figures = {
 'fig1': '<figure><figcaption><b>Figure 1. Route diagram</b>The 20 stations in the dossier’s north-to-south order. Spacing is even and is NOT to scale: station-by-station chainages are NOT FOUND in the dossier. Faded names closed early.</figcaption>' + strip()
         + '<div class="fsrc">Order and dates from the dossier station table {{R}}{{r:1,9,10,11}}. Diagram is schematic {{D}}.</div></figure>',
 'fig2': '<figure><figcaption><b>Figure 2. When each station was open</b>Bars run from opening to closure. Grey bars are stations that closed before 1956. Years before 1896 for Nelson Dock and Sandon Dock are shown at the dossier’s “May 1896” bound.</figcaption>' + lifespans()
         + '<div class="fsrc">Dates from the dossier {{R}}{{r:1,8,9,10,11}}. Closure at 30/31 December 1956 is drawn as the end of 1956 {{D}}.</div></figure>',
 'fig3': bars(3, 'Passengers carried per year', 'Millions. Only two points exist in the dossier; the 1955–56 bar is the middle of the 8–9 million range. Nothing between the two years was found.',
              [('1919 (peak)', 18, '18 m'), ('1955–56', 8.5, '8–9 m')], 'Dossier {{R}}.{{r:4,17}} Bar at the range midpoint {{D}}.'),
 'fig4': bars(4, 'Capital against the repair bill', 'Pounds sterling. The deck renewal estimate was more than three times the subscribed share capital (£2,000,000 ÷ £658,000 = 3.04 {{D}}).',
              [('Net liquid assets, 1956', 90000, '£90,000'), ('Opening cost, 1893', 510000, '£510,000'), ('Share capital', 658000, '£658,000'), ('Deck renewal estimate', 2000000, '£2,000,000')],
              'Dossier {{R}}.{{r:1,4,5}}'),
 'fig5': bars(5, 'Journey time end to end', 'Minutes. Bars at the midpoint of the quoted range. The 1893 value is from pre-opening trials on a 6-mile line, the others on the longer line.',
              [('1893 trials (6 mi)', 24.4, '23:47–24:57'), ('Before 1902', 32, '32'), ('After 1902', 21, '20–22')], 'Dossier {{R}}.{{r:1,6}} Midpoint bars {{D}}.'),
 'fig6': bars(6, 'Workman’s return fare, 1956', 'Pence. Liverpool Corporation’s replacement buses charged 1s (12d) for the same journey, a rise of 50% (12 − 8) ÷ 8 {{D}}.',
              [('Overhead Railway', 8, '8d'), ('Replacement bus', 12, '12d')], 'Dossier {{R}}.{{r:1}}'),
}

# ---- tables ----
tables = {}
tables['t1'] = tbl(['Date', 'Event'], [
 ['1852', 'An elevated railway along the docks is first proposed.{{r:1}}'],
 ['22 Jul 1878', 'Mersey Docks and Harbour Board (Over-Head Railways) Act; Board of Trade rejects the single-track steam plan.{{r:1}}'],
 ['24 Jul 1888', 'Liverpool Overhead Railway Act incorporates the company.{{r:1}}'],
 ['1889', 'Construction begins under Fox and Greathead.{{r:1,8}}'],
 ['4 Feb 1893', 'Ceremonial opening by the Marquess of Salisbury.{{r:1,3,8}}'],
 ['6 Mar 1893', 'Public service begins, Alexandra Dock to Herculaneum Dock.{{r:1,8}}'],
 ['30 Apr 1894', 'Extension to Seaforth Sands opens (“May 1894” in some sources).{{r:2,8,9}}'],
 ['21 Dec 1896', 'Dingle tunnel and underground terminus open; Herculaneum Dock resited.{{r:1,8,10}}'],
 ['23 Dec 1901', 'Fire in Dingle tunnel; Board of Trade inquiry.{{r:14}}'],
 ['1902', 'Higher-powered motors cut the journey from 32 to about 20–22 minutes.{{r:1}}'],
 ['2 Jul 1905', 'Link to the Lancashire &amp; Yorkshire line at Seaforth &amp; Litherland opens.{{r:10,11}}'],
 ['2 Feb 1906', 'L&amp;YR through trains begin from Dingle to Southport.{{r:10}}'],
 ['16 Jun 1930', 'Gladstone Dock station opens, the last added.{{r:1,11}}'],
 ['13 Mar 1941', 'Princes Dock station closed after bombing, never reopened.{{r:11}}'],
 ['31 Aug 1954', 'Ward, Ashcroft and Partners commissioned to survey the structure.{{r:4}}'],
 ['2 Aug 1956', 'Liverpool Overhead Railway Act 1956 receives Royal Assent.{{r:1,4}}'],
 ['30 Dec 1956', 'Last public trains run (statutory closure 31 December).{{r:1,11}}'],
 ['23 Sep 1957', 'Demolition of the viaduct begins; finished January 1958.{{r:1,8}}'],
 ['24 Jul 2012', 'Part of the Dingle tunnel lining collapses beneath gardens on Sundridge Street.{{r:20}}']])
tables['t2'] = tbl(['Act', 'Royal Assent', 'Effect'], [
 ['Mersey Docks and Harbour Board (Over-Head Railways) Act 1878 (41 &amp; 42 Vict. c. cxcviii)', '22 Jul 1878', 'Authorises a single-line, steam-worked elevated railway with passing loops; not built {{R}}{{r:1}}'],
 ['Overhead Railways Acts 1882 and 1887', 'not given', 'Refine the powers; the Board does not build or operate {{R}}{{r:1,8}}'],
 ['Liverpool Overhead Railway Act 1888 (51 &amp; 52 Vict. c. cx)', '24 Jul 1888', 'Transfers the powers to a new company; double-track line; 999-year lease of dock land from 1 Jan 1888 {{R}}{{r:1,8}}'],
 ['Liverpool Overhead Railway Act 1956 (4 &amp; 5 Eliz. 2. c. lxxxii)', '2 Aug 1956', 'Relieves the company of its duty to run trains and authorises voluntary liquidation {{R}}{{r:1,4}}']], left=(0, 1, 2))
tables['t3'] = tbl(['#', 'Station', 'Chainage', 'Opened', 'Closed', 'Notes and interchanges'], [
 ['1', '<b>Seaforth &amp; Litherland</b>', '0 mi 00 ch (L&amp;YR)', '2 Jul 1905', '30 Dec 1956 (last train); 31 Dec (official)', 'Interchange with the L&amp;YR Liverpool–Southport electric line, 37 ch beyond the LOR boundary.{{r:10,11}}'],
 ['2', 'Seaforth Sands', '0 mi 37 ch', '30 Apr 1894', '30/31 Dec 1956', 'Northern terminus 1894–1905, beside the carriage sheds and workshops.{{r:8,9,11}}'],
 ['3', 'Gladstone Dock', 'NOT FOUND', '16 Jun 1930', '30/31 Dec 1956', 'Last station added.{{r:1,11}}'],
 ['4', 'Alexandra Dock', 'NOT FOUND (“~6.75 mi north of Dingle”)', '6 Mar 1893', '30/31 Dec 1956', 'Original northern terminus; Alexandra and Hornby Docks.{{r:1,8,11}}'],
 ['5', 'Langton Dock', 'NOT FOUND', '6 Mar 1893', '5 Mar 1906', 'Closed early for low use and closeness to its neighbours.{{r:1,11}}'],
 ['6', 'Brocklebank Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Brocklebank and Carriers Docks.{{r:1,11}}'],
 ['7', 'Canada Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Opposite the LNWR Canada Dock goods station; damaged in the December 1940 Blitz.{{r:2,11}}'],
 ['8', 'Huskisson Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Huskisson Dock and the nearby CLC goods depot.{{r:1,11}}'],
 ['9', 'Sandon Dock', 'NOT FOUND', '6 Mar 1893', 'before May 1896', 'Replaced by Nelson Dock.{{r:9,11}}'],
 ['10', 'Nelson Dock', 'NOT FOUND', 'by May 1896', '30/31 Dec 1956', 'West side of Waterloo Road just south of Fulton Street.{{r:9,11}}'],
 ['11', 'Clarence Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Clarence Dock and coastal steamer berths.{{r:1,11}}'],
 ['12', 'Princes Dock', 'NOT FOUND', '6 Mar 1893', '13 Mar 1941', 'Bombed in the March 1941 Blitz; never reopened.{{r:11}}'],
 ['13', '<b>Pier Head</b>', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Mersey ferry landing stage and the city centre.{{r:1,11}}'],
 ['14', 'James Street', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Pedestrian link to the Mersey Railway tunnel to Birkenhead.{{r:1,11}}'],
 ['15', 'Canning', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Opened as Custom House; Canning and Albert Docks.{{r:1,11}}'],
 ['16', 'Wapping Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Wapping and King’s Docks.{{r:1,11}}'],
 ['17', 'Brunswick Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Beside the CLC Brunswick goods station.{{r:1,10,11}}'],
 ['18', 'Toxteth Dock', 'NOT FOUND', '6 Mar 1893', '30/31 Dec 1956', 'Toxteth and Harrington Docks.{{r:1,11}}'],
 ['19', 'Herculaneum Dock', 'NOT FOUND (“~0.5 mi north of Dingle”)', '6 Mar 1893 (1st); 21 Dec 1896 (2nd)', '30/31 Dec 1956', 'Resited slightly north-east in 1896 to suit the tunnel approach.{{r:1,10,11}}'],
 ['20', '<b>Dingle</b>', '7 mi 44 ch (southern end)', '21 Dec 1896', '30/31 Dec 1956', 'Underground island-platform terminus in sandstone beneath Park Road.{{r:1,10,11}}']], left=(1, 2, 5))
tables['t4'] = tbl(['Measure', 'Value'], [
 ['Gauge and track', 'Standard gauge 4 ft 8½ in (1,435 mm), double track throughout {{R}}{{r:1,7}}'],
 ['Worked length', '7 mi 44 ch (7.55 mi) {{R}}{{r:11}}'],
 ['Owned by the LOR', '7 mi 7 ch (7.0875 mi), Dingle to the L&amp;YR boundary {{R}}{{r:11}}'],
 ['Over L&amp;YR tracks', '0 mi 37 ch (0.4625 mi) to Seaforth South Junction {{R}}{{r:11}}'],
 ['Viaduct height', 'About 16 ft (4.9 m) above the dock road {{R}}{{r:1,5}}'],
 ['Spans', '567, most about 50 ft (15 m), on iron columns on mass-concrete bases {{R}}{{r:1,5}}'],
 ['Iron and steel', 'About 25,000 tons {{R}}{{r:1}}'],
 ['Deck', 'Arched wrought-iron trough flooring (Hobson’s patent), riveted to the girders; rails on longitudinal timbers inside the troughs {{R}}{{r:1,5}}'],
 ['Movable bridges', 'Hydraulic lifting bridges at Brunswick and Sandon Docks; hydraulic swing bridge at Langton Dock {{R}}{{r:1}}'],
 ['Dingle extension', '200 ft (61 m) lattice-girder bridge, then a tunnel of about half a mile (800 m) {{R}}{{r:1,8,10}}'],
 ['Opening cost, 1893', '£510,000, about £90,000 a mile including rolling stock and powerhouse {{R}}{{r:1,5}}'],
 ['Engineers and contractors', 'Sir Douglas Fox and James Henry Greathead; J. W. Willans (viaduct); Electric Construction Corporation (electrical plant) {{R}}{{r:1,6,8}}']], left=(0, 1))
tables['t5'] = tbl(['Part', 'Opened', 'What it added'], [
 ['Original line', '6 Mar 1893', 'Alexandra Dock to Herculaneum Dock.{{r:1,8}}'],
 ['Northern extension', '30 Apr 1894', 'Alexandra Dock to Seaforth Sands.{{r:2,8,9}}'],
 ['Southern extension', '21 Dec 1896', 'Herculaneum Dock (resited), 200 ft bridge, tunnel and Dingle; LOR route 6.75 mi {{R}}.{{r:1,8,10}}'],
 ['Northern link', '2 Jul 1905', '37 ch spur from Seaforth Sands to the L&amp;YR at Seaforth &amp; Litherland.{{r:10,11}}']], left=(0, 1, 2))
tables['t6'] = tbl(['Item', 'Detail'], [
 ['Powerhouse', 'Coal-fired, beside Bramley-Moore Dock, roughly midway along the line {{R}}{{r:6}}'],
 ['Plant, 1894', 'Four horizontal compound condensing engines driving four rope-driven double-line dynamos {{R}}{{r:6}}'],
 ['Each dynamo', '475 A at 500 V DC, 420 rpm {{R}}{{r:6}}'],
 ['Station output', '1,200 electrical horsepower; dynamo efficiency 97.77%; overall 88% {{R}}{{r:6}}'],
 ['Protection', 'Magnetic circuit-breaker tripping at 3,606 to 4,000 A {{R}}{{r:6}}'],
 ['Conductor rail', 'Steel, 4 sq in section, on porcelain insulators; no feeders; return through bonded running rails {{R}}{{r:6}}'],
 ['Rail position', 'Central until 1905, then moved outside to match the L&amp;YR {{R}}{{r:10}}'],
 ['Voltage', '500 V DC (600 V in one source); 630 V DC on the L&amp;YR, run in series mode {{R}}{{r:6,7}}'],
 ['Station lighting', '50 V incandescent lamps from accumulators charged off the traction circuit {{R}}{{r:6}}'],
 ['Later', 'Siemens multipolar dynamos by 1909; own powerhouse later closed, current bought from the city supply {{S}}{{r:8,12}}'],
 ['Consumption', '16 lb of coal per train-mile; 37 E.H.P. average per train {{R}}{{r:5,6}}'],
 ['Signalling', 'Timmis automatic electro-mechanical block, then colour-light daylight signals in 1921–23 {{S}}{{r:8}}']], left=(0, 1))
tables['t7'] = tbl(['Phase', 'Period', 'Stock'], [
 ['Original two-car sets', '1893', 'Brown, Marshall &amp; Co.; about 45 ft on two bogies; 19–20 tons a car; 56 seats (16 First, 40 Third); one Eickemeyer motor per car; Westinghouse air brakes {{R}}{{r:5,6,13}}'],
 ['Faster motors', '1902', 'Journey cut from 32 to about 20–22 minutes {{R}}{{r:1}}'],
 ['Three-car sets', '1909–21', '50 motor cars and 2 baggage cars in 1909; Metropolitan-Cammell deliveries 1916–18; by 1921 19 sets of three (57 coaches), a First Class trailer between two motor cars {{S}}{{r:2,7,12}}'],
 ['Modernised sets', '1945–55', '8 of the 19 sets rebuilt at Seaforth with streamlined cabs, enclosed vestibules and air-operated sliding doors {{S}}{{r:2,7}}'],
 ['Service locomotives', '1890s; 1947', '0-4-0 saddle tank (sold 1949 to Rea Ltd, Birkenhead) and a Ruston four-wheel diesel shunter bought 1947 {{S}}{{r:1}}']], left=(0, 1, 2))
tables['t8'] = tbl(['Metric', '1893–94', '1919', '1938', '1954–55'], [
 ['Passengers carried', 'NOT FOUND (£17,400 partial-period receipts reported)', '18,000,000', 'NOT FOUND', '8–9 million (about 28,000 a day)'],
 ['Passenger revenue', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND'],
 ['Other revenue', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND'],
 ['Operating expenses', 'Motive power about 4d a train-mile (6d with 2d renewal)', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND'],
 ['Wages', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND'],
 ['Employees', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND'],
 ['Net income', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND', '“Never once ran at a loss”; amount NOT FOUND'],
 ['Ordinary dividend', 'NOT FOUND', 'none paid 1921–45', 'none (0%)', 'NOT FOUND; £10 shares at 25s 6d in July 1956'],
 ['Train-miles', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND', 'NOT FOUND'],
 ['Cars in service', 'about 30–40; 12 trains in service tests', '57 (19 × 3)', '57 (19 × 3)', '57; 8 sets modernised']], left=(0,))
tables['t9'] = tbl(['Ratio', 'Formula', 'Result'], [
 ['Revenue per passenger', 'passenger revenue ÷ passengers carried', 'NOT FOUND for any full year. 1956 workman’s return of 8d gives 4d a single trip {{D}}.'],
 ['Operating ratio', 'operating expenses ÷ gross revenue × 100', 'NOT FOUND'],
 ['Wage share of costs', 'wages ÷ operating expenses × 100', 'NOT FOUND'],
 ['Return on capital', 'net income ÷ capital × 100', 'Annual net income NOT FOUND. Each £10,000 of net revenue is 1.52% of £658,000 share capital, or 1.96% of the £510,000 opening cost {{D}}.']], left=(0, 1, 2))
tables['t10'] = tbl(['Site', 'Latitude', 'Longitude', 'OS grid', 'Status'], [
 ['Seaforth &amp; Litherland', '53.4675', '−3.0086', 'SJ331973', 'Merseyrail station active; LOR bay and viaduct demolished'],
 ['Seaforth Sands', '53.4614', '−3.0147', 'SJ327966', 'Demolished; container terminal approach'],
 ['Gladstone Dock', '53.4558', '−3.0119', 'SJ329960', 'Demolished'],
 ['Alexandra Dock', '53.4494', '−3.0089', 'SJ331953', 'Demolished'],
 ['Canada Dock', '53.4350', '−3.0011', 'SJ336937', 'Demolished'],
 ['Nelson Dock', '53.4233', '−3.0008', 'SJ336924', 'Demolished'],
 ['Bramley-Moore power station', '53.4267', '−3.0014', 'SJ336928', 'Demolished'],
 ['Pier Head (column bases)', '53.4051', '−2.9939', 'SJ340904', 'Station demolished; two column bases and plaque survive'],
 ['James Street', '53.4036', '−2.9922', 'SJ341902', 'LOR station demolished; Merseyrail station active'],
 ['Canning (Custom House)', '53.4008', '−2.9906', 'SJ342899', 'Demolished'],
 ['Wapping Quay stanchions', '53.3975', '−2.9892', 'SJ343895', 'Row of iron stanchions survives along the dock wall'],
 ['Herculaneum Dock (2nd)', '53.3803', '−2.9722', 'SJ354876', 'Demolished; Grafton Street abutment survives'],
 ['Dingle tunnel north portal', '53.3803', '−2.9704', 'SJ355876', 'Grade II listed portal survives'],
 ['Dingle station (Park Road)', '53.3806', '−2.9589', 'SJ363876', 'Underground cavern survives as a garage']], left=(0, 4))
tables['t11'] = tbl(['Role or decade', 'Commons file', 'Licence stated in the dossier'], [
 ['Lead candidate, 1911 engraving', 'Liverpool Overhead Railway - Every boy’s book of railways and steamships (1911) (14572313920) (cropped).jpg', 'Public domain'],
 ['1890s, viaduct at George’s Dock', 'George’s Dock 1897.jpg', 'Public domain (before 1931)'],
 ['1890s, share certificate', 'Liverpool Overhead Railway Comp. 1897.jpg', 'Public domain'],
 ['1900s, early train', 'The Street railway journal (1902) (14574158560).jpg', 'Public domain'],
 ['1950s–60s, coach in storage', 'Liverpool Overhead Railway coach, Tuebrook - 1966 - geograph.org.uk - 6723185.jpg', 'CC BY-SA 2.0'],
 ['2008, Pier Head plaque', 'Liverpool Overhead Railway plaque - geograph.org.uk - 720699.jpg', 'CC BY-SA 2.0'],
 ['2012, Dingle tunnel', 'Dingle tunnel, Liverpool.jpg', 'CC BY-SA 3.0'],
 ['2023, Car No. 3', 'Liverpool overhead railway 2023B.JPG', 'CC BY-SA 4.0'],
 ['1920s–1940s', 'NOT FOUND on Commons', '—']], left=(0, 1, 2))

refs = [
 {'n': 1, 'html': 'Wikipedia, “Liverpool Overhead Railway”, citing the Mersey Docks and Harbour Board (Over-Head Railways) Act 1878, the Liverpool Overhead Railway Act 1888 and the Liverpool Overhead Railway Act 1956. Type: Secondary.'},
 {'n': 2, 'html': 'Wright, Paul, and Paul Bolger, “Liverpool Overhead Railway: A Brief History” and “Canada Dock Station”, <i>Disused Stations</i> site record, incorporating Bolger, <i>The Dockers’ Umbrella</i> (Bluecoat Press, 1992). Type: Secondary.'},
 {'n': 3, 'html': 'Wikimedia Commons, “Category: Liverpool Overhead Railway”. Type: Image catalogue.'},
 {'n': 4, 'html': 'UK Parliament, <i>Hansard</i> House of Commons, 4 July 1956, vol. 555, cols. 1395–1416, “Liverpool Overhead Railway Bill [Lords]”. Type: Primary.'},
 {'n': 5, 'html': 'Greathead, J. H., and Francis Fox, with discussion, “The Liverpool Overhead Railway”, <i>Minutes of the Proceedings of the Institution of Civil Engineers</i>, vol. 117 (January 1894), pp. 58–122. Type: Primary (engineering paper); behind a paywall, abstract and extracts only.'},
 {'n': 6, 'html': 'Parker, Thomas, “The Electrical Equipment of the Liverpool Overhead Railway”, <i>Minutes of the Proceedings of the ICE</i>, vol. 117 (presented 2 March 1894), transcribed on the Wolverhampton History and Heritage website. Type: Primary.'},
 {'n': 7, 'html': 'Wikipedia, “Liverpool Overhead Railway electric units”, citing Gahan, <i>Seventeen Stations to Dingle</i> (Countyvise, 1982), and Marsden (2008). Type: Secondary.'},
 {'n': 8, 'html': 'Grace’s Guide, “Liverpool Overhead Railway” and “Liverpool Overhead Railway: 1923 Visit to the Works”. Type: Secondary.'},
 {'n': 9, 'html': 'Wright, Paul, “Seaforth Sands Station” and “Nelson Dock Station”, <i>Disused Stations</i> site record. Type: Secondary.'},
 {'n': 10, 'html': 'Wright, Paul, “Herculaneum Dock (2nd)” and “Station Name: Dingle”, <i>Disused Stations</i> site record. Type: Secondary.'},
 {'n': 11, 'html': 'Register of Closed Railways, “Seaforth South Jct. – Dingle”, line sections closed 1956. Type: Secondary (database).'},
 {'n': 12, 'html': 'Grace’s Guide, “1909 Institution of Mechanical Engineers: Visits to Works”. Type: Secondary.'},
 {'n': 13, 'html': 'Science Museum Group Collection, poster “Liverpool Overhead Railway, Splendid View of 6 Miles of Docks and River Frontage”, about 1908, object co233235. Type: Museum record.'},
 {'n': 14, 'html': 'Yorke, Lt-Col H. A., R.E., Board of Trade accident report on the Liverpool Overhead Railway Dingle fire (1902), archived on <i>Disused Stations</i>. Type: Primary. The report itself was not retrieved.'},
 {'n': 15, 'html': 'Beavan, Arthur H., <i>Tube, Train, Tram, and Car; or Up-to-date Locomotion</i> (Routledge, 1903). Type: Contemporary book. Cited in the dossier’s figures table only.'},
 {'n': 16, 'html': 'Córas Iompair Éireann archive, <i>Irish and British Railway Companies Annual Reports, 1938</i>. Type: Archive. Listed in the dossier; no 1938 figure was retrieved from it.'},
 {'n': 17, 'html': 'UK Parliament, <i>Hansard</i> House of Commons, 5 December 1956, vol. 561, cols. 1228–1229, “Railways: Liverpool Overhead Railway”. Type: Primary.'},
 {'n': 18, 'html': 'National Transport Trust, “Liverpool Overhead Railway”, heritage site record. Type: Secondary.'},
 {'n': 19, 'html': 'Wikimedia Commons, “Category: Dingle extension tunnel” (NHLE 1052277), “Category: Liverpool Overhead Railway electric units” and the Pier Head plaque file. Type: Image catalogue.'},
 {'n': 20, 'html': 'Forgotten Relics, “Dingle Tunnel”, including the 24 July 2012 partial collapse. Type: Secondary.'},
]

body = '''<p>The <b>Liverpool Overhead Railway</b> (LOR), known locally as the “Dockers’ Umbrella” or the “Ovee”, was a standard-gauge, double-track elevated electric railway that ran along the Liverpool dock estate on the east bank of the Mersey from 1893 to 1956.{{r:1}} Designed by Sir Douglas Fox and James Henry Greathead, it opened to the public on 6 March 1893 and is best described as the world’s first elevated railway electrically operated from its opening.{{r:1,5}} It was later extended north to Seaforth &amp; Litherland and south through a half-mile sandstone tunnel to an underground terminus at Dingle, giving a worked length of 7 miles 44 chains.{{r:1,11}}</p>
<p>The company was left out of the 1948 nationalisation. After the Second World War its wrought-iron decking was corroded, and a survey put renewal at about £2,000,000, more than three times its £658,000 share capital. The line closed at the end of December 1956 and the viaduct was demolished between September 1957 and January 1958.{{r:1,4,18}} Many figures that a financial history would need, such as annual revenue, wages and staff, were not found and are shown as <b>NOT FOUND</b>; the open points are collected under <a href="#disputed-or-uncertain">Disputed or uncertain</a>.</p>
{{table:t1}}

<h2>Background and promotion</h2>
<p>By the 1880s the seven miles of enclosed docks along the Mersey were nearly complete and the dockside road (Regent Road, Waterloo Road, Bath Street, Wapping and Sefton Street) was badly congested. Carts, drays, the Mersey Docks and Harbour Board’s (MD&amp;HB) shunting locomotives and horse omnibuses at five-minute intervals competed for space, delaying freight and the daily journey of tens of thousands of dockers.{{r:1,2}}</p>
<p>An elevated railway was first proposed in 1852, but action came only with the Mersey Docks and Harbour Board (Over-Head Railways) Act 1878 (Royal Assent 22 July 1878), which authorised a single-line, steam-worked viaduct. The Board of Trade rejected the single-track plan and nothing was built. Acts of 1882 and 1887 refined the powers, but the Board chose not to build or run the line itself.{{r:1,8}}</p>
<p>Alternatives included extra horse tramways and omnibuses and a steam viaduct with under-floor ash pans to keep cinders off the traffic and cargo below. Fox and Greathead rejected steam because of the fire hazard, the extra weight on the girders and the smoke, and persuaded the promoters to adopt electric traction, following London’s City and South London Railway.{{r:1,5}}</p>
<p>Private promoters then formed the company under the Liverpool Overhead Railway Act 1888 (Royal Assent 24 July 1888). It took over the Board’s powers, authorised a double-track line and gave a 999-year lease of the dock land from 1 January 1888.{{r:1,8}}</p>
{{table:t2}}

<h2>Financing and construction</h2>
<p>The company raised capital through ordinary and preference shares and redeemable debentures; total subscribed share capital was £658,000 by July 1956.{{r:1,4}} The original line cost £510,000 by its February 1893 opening, about £90,000 a mile, with £73,744 of that spent on rolling stock and the generating station in the half-yearly accounts.{{r:1,5}}</p>
<p>Work began in 1889 under joint chief engineers Fox and Greathead. J. W. Willans held the viaduct contract and the Electric Construction Corporation of Wolverhampton supplied the generating plant, conductor rails and traction equipment.{{r:1,6,8}} The viaduct stood about 16 ft (4.9 m) above the road on 567 wrought-iron spans, most about 50 ft (15 m), carried on iron columns set in mass concrete, using some 25,000 tons of iron and steel. Its deck was arched trough flooring riveted to the girders, which gave a watertight roof over the street; rails lay on longitudinal timbers inside the troughs.{{r:1,5}} Four longer spans crossed major streets, and three movable bridges let tall masted ships and oversized cargo pass: lifting bridges at Brunswick and Sandon Docks and a swing bridge at Langton Dock.{{r:1}}</p>
<p>Civil works on the first section finished in January 1893. The Marquess of Salisbury threw the switch at Bramley-Moore Dock power station and rode the first train at a ceremony on Saturday 4 February 1893; public service began on Monday 6 March between Alexandra Dock and Herculaneum Dock.{{r:1,3,8}}</p>
{{table:t4}}
<h3>Extensions</h3>
{{table:t5}}
<p>The Dingle extension crossed a 200 ft (61 m) lattice-girder bridge and entered a brick-lined tunnel through the sandstone cliff, ending at an island platform beneath Park Road.{{r:1,8,10}}</p>

<h2>Route and stations</h2>
<p>The railway ran at standard gauge, double track throughout.{{r:1,7}} At its greatest extent it worked 7 miles 44 chains (7.55 miles): 7 miles 7 chains owned by the LOR from Dingle to the L&amp;YR boundary near Seaforth Sands, plus 37 chains over L&amp;YR tracks to Seaforth South Junction.{{r:11}} <b>Station-by-station chainages are NOT FOUND</b> in the retrieved sources. They would be in the Railway Clearing House station handbook and the company’s working timetables (Liverpool Record Office; The National Archives, RAIL 387), neither of which was retrieved.</p>
{{figure:fig1}}
<p>The table runs from north to south. The dossier lists 20 stations served over the railway’s life, counting the L&amp;YR interchange at Seaforth &amp; Litherland and four that closed or were replaced before 1956.{{r:1,9,11}}</p>
{{table:t3}}
{{figure:fig2}}
<p>Elevated stations stood on the viaduct itself, with cantilevered timber or iron platforms, timber shelters, ticket offices at platform or street level and twin staircases to the dock pavements.{{r:2,9,10}} The line connected with the Mersey ferries at Pier Head, the Mersey Railway at James Street and the L&amp;YR Southport line at Seaforth &amp; Litherland, and had through-booking arrangements with the LNWR, L&amp;YR and CLC.{{r:1,10}}</p>

<h2>Power and rolling stock</h2>
<h3>Electrical supply</h3>
<p>Power came from the company’s own coal-fired powerhouse beside Bramley-Moore Dock. Thomas Parker described the 1894 plant to the Institution of Civil Engineers: four compound condensing engines driving four rope-driven dynamos, each giving 475 A at 500 V, for 1,200 electrical horsepower.{{r:6}} Power reached trains through a steel conductor rail with no separate feeders and returned through the running rails.{{r:6}}</p>
{{table:t6}}
<p>The conductor rail began between the running rails. In 1905, before through services began on the L&amp;YR Southport line, it was moved outside to match L&amp;YR practice. The LOR ran at 500 V and the L&amp;YR at 630 V, so LOR motor cars were fitted with series-parallel switching to run their motors in series on the higher voltage.{{r:7,10}}</p>
<h3>Fleet</h3>
<p>The passenger fleet passed through four phases. The first cars had a single Eickemeyer motor on one bogie, driver’s controls at one end and Westinghouse air brakes, and could be coupled back to back as a multiple unit.{{r:6}} Faced with the city’s electric trams, the company fitted stronger motors in 1902 and cut the end-to-end time from 32 to about 20–22 minutes.{{r:1}} Rather than buy new trains after the war, it rebuilt eight of its 19 three-car sets in its Seaforth workshops between 1945 and 1955.{{r:2,7}}</p>
{{table:t7}}
{{figure:fig5}}

<h2>Operations and fares</h2>
<p>The 1893 plant was designed for a three-minute headway on a six-mile double line, and pre-opening trials gave end-to-end times of 23 min 47 s to 24 min 57 s with 25-second station stops.{{r:6}} In service, trains ran every 3 to 5 minutes at shift times and every 10 minutes off-peak and on Sundays. Workmen’s trains began about 4:45–5:00 a.m. ahead of the 6:00 and 7:30 dock calls, and the last trains ran at about 11:00–11:30 p.m.{{r:2,8,10,11}}</p>
<p>There were two classes, First (leather seats in the middle trailer) and Third (slatted wood), plus workmen’s and dockers’ returns.{{r:1,7}} In 1956 the workman’s return was 8d; the replacement bus charged 1s (12d), a rise of 50% {{D}}.{{r:1}} The L&amp;YR ran through trains from Dingle to Southport from 2 February 1906 until August 1914, and to Aintree Sefton Arms from 1906 to September 1908 and afterwards on Grand National and Jump Sunday race days, using its own lightweight electric units.{{r:10}}</p>
{{figure:fig6}}
<p>Apart from the 1905 passenger junction at Seaforth, the line had no track link to main-line goods yards and carried no freight; it lived on fares and minor advertising and rent receipts.{{r:1,11}} Signalling was first Timmis automatic block, worked by striking bars on the trains, replaced in 1921–23 by colour-light daylight signals.{{r:8}} Sea spray, gales and frost called for winter de-icing runs by the maintenance locomotive.{{r:1}}</p>
<p>The Liverpool Blitz of December 1940 and May 1941 hit the viaduct at Canada Dock, Princes Dock (closed permanently on 13 March 1941) and elsewhere. Because buses could not cope with the rubble or the shift surges, the Ministry of War Transport paid for emergency repairs so the line stayed open throughout the war.{{r:2,4,11}}</p>

<h2>Operating statistics</h2>
<p>No single surviving extract gives every accounting line for the railway’s 63 years. The table gathers the benchmark figures found in the 1894 ICE papers, the 1956 <i>Hansard</i> debates and period manuals, and leaves every other cell as NOT FOUND. The dossier names where the missing figures are recorded: Board of Trade and Ministry of Transport <i>Railway Returns</i> (1893–1913, 1919–38), the company’s annual reports (The National Archives, RAIL 387; Liverpool Record Office), <i>Bradshaw’s Railway Manual</i> and the <i>Railway Year Book</i>.{{r:4,5,15,17}}</p>
{{table:t8}}
<p>The £17,400 in the 1893–94 column is described only as receipts for an early partial period.{{r:15}} The 1955–56 passenger range is discussed under <a href="#disputed-or-uncertain">Disputed or uncertain</a>.</p>
<h3>Derived ratios</h3>
<p>The four standard ratios cannot be evaluated for any year with the figures found. Their formulas are given so they can be filled in when the annual accounts are located.</p>
{{table:t9}}

<h2>Financial results</h2>
<p>In the 4 July 1956 Commons debate, speakers confirmed that the company had never recorded an annual operating loss.{{r:4}} Even so, its capital and dividends show a line under steady pressure from fixed costs and road competition.</p>
<ul>
<li><b>Capital and debt.</b> Subscribed share capital was £658,000, in preference shares and £10 ordinary shares, with redeemable debenture stock ranking first in a winding-up. In July 1956 the £10 ordinary shares stood at about 25s 6d (£1.275), a discount of 87.25% to par {{D}}.{{r:4}}</li>
<li><b>Dividends.</b> No ordinary dividend was paid for 24 years, 1921 to 1945. Modest ordinary dividends returned after the war, peaking in 1946, 1948 and 1949.{{r:4}}</li>
<li><b>No nationalisation, no receivership.</b> The LOR was excluded from the Transport Act 1947 and stayed a private company. It went straight into statutory voluntary liquidation under the 1956 Act. Net liquid assets in July 1956 were £90,000, mostly earmarked for compensation to redundant staff.{{r:1,4,18}}</li>
</ul>
{{figure:fig4}}

<h2>Decline and closure</h2>
<ol>
<li><b>Competition and dock work.</b> From 1902 Liverpool Corporation trams, and after the 1930s motor buses, took short street journeys.{{r:1,10}} Passengers fell from 18,000,000 in 1919 to 8–9 million a year in 1955–56, roughly half {{D}}. The railway carried about 28,000 journeys a day (about 14,000 workers making return trips), with only 5,000–6,000 in the peak hour out of over 36,000 people employed on the dock estate.{{r:4,17}}</li>
<li><b>Corroded decking.</b> The main girders and columns were sound, but the trough decking had suffered from salt air, condensation under the timbers and exhaust fumes from below. Wartime damage was patched and post-war renewal deferred.{{r:4}}</li>
<li><b>The 1954–55 survey.</b> On 31 August 1954 the company commissioned Ward, Ashcroft and Partners. Over five months the engineer compiled 125 pages of field notes and put renewal at about £2,000,000, more than three times the company’s subscribed capital {{D}}.{{r:4}}</li>
</ol>
{{figure:fig3}}
<p>Unable to raise that sum, the company told its lessor, the MD&amp;HB, in late 1954; the Board said it would not object to abandonment. Approaches to Liverpool City Council in 1954 and 1955 produced no takeover offer. The Corporation faced a housing shortfall of 20,000–30,000 dwellings and was itself scrapping its trams for diesel buses.{{r:4,17}}</p>
<p>The company promoted the Liverpool Overhead Railway Act 1956 (Royal Assent 2 August 1956), which relieved it of the duty to run trains and authorised liquidation.{{r:1,4}} In autumn and early December 1956, helped by the Suez petrol shortage, MPs, unions and citizens asked the Minister of Transport and Civil Aviation and the Corporation to defer closure or set up a joint rescue board. Neither would underwrite the £2,000,000.{{r:1,17}}</p>
<p>The last public trains ran on Sunday 30 December 1956 and statutory closure took effect on Monday 31 December, with Liverpool Corporation putting 60 new buses on the route.{{r:1,11}} Demolition began on 23 September 1957 and the whole 567-span structure and its stations were gone by January 1958.{{r:1,8}}</p>

<h2>Impact</h2>
<p>For 63 years the LOR gave dockers fast north–south movement along the estate and shelter from the rain, which earned the “Dockers’ Umbrella” nickname.{{r:1,2}} In both world wars it carried dockers, shipyard workers and service personnel to the ships, 18,000,000 passengers in 1919 alone.{{r:4}} It also took omnibuses off the cobbles and separated commuters from freight traffic.{{r:2}}</p>
<p>The dossier adds that in 1897 the Lumière brothers filmed a panorama from a moving LOR carriage, widely cited as one of the earliest tracking shots, and that the company sold sightseeing tickets for views of liners and the river.{{r:1,13}} The Science Museum poster (about 1908, reference 13) supports the sightseeing promotion; the dossier gives no separate source for the film.</p>
<h3>Case studies the dossier proposes</h3>
<ul>
<li><b>Place: Dingle underground station and tunnel (1896–2012).</b> The 200 ft bridge, 800 m tunnel and underground platform; a motor-repair workshop from 1977, Grade II listing in 1985 and the roof collapse of 24 July 2012. Possible data: OS 1:2,500 plans (1898, 1906, 1928), NHLE 1052277, <i>Disused Stations</i> surveys.{{r:10,19,20}}</li>
<li><b>Decision: the 1954–56 deck-renewal cost and abandonment.</b> A profitable private line closed over a £2,000,000 hurdle, set against £658,000 of capital, £90,000 of net liquid assets, 60 replacement buses and a fare rise from 8d to 1s. Possible data: the Ward, Ashcroft survey (125 pages), <i>Hansard</i> of 4 July and 5 December 1956, the 1956 Act.{{r:1,4,17}}</li>
<li><b>Event: the 23 December 1901 Dingle fire.</b> The dossier says an electrical arc fire aboard a train entering the tunnel killed six people and shaped British rules on rolling-stock materials, tunnel ventilation and emergency lighting. This is stated only in the case-study section; the Board of Trade report (Lt-Col Yorke, 1902) was not retrieved to confirm the toll.{{r:14}}</li>
</ul>

<h2>What survives</h2>
<p>The viaduct is gone, but some structures and relics remain.{{r:1,19,20}}</p>
<ul>
<li><b>Dingle tunnel and station cavern.</b> About 800 m of brick-lined sandstone tunnel and the underground station beneath Park Road, in commercial use since 1977 (Roscoe Engineering) and Grade II listed (NHLE 1052277, listed 1985). On 24 July 2012 part of the lining collapsed beneath gardens on Sundridge Street; the tunnel was grouted and stabilised.{{r:10,19,20}}</li>
<li><b>Pier Head.</b> Two truncated iron column bases and a cast plaque near the Cunard Building.{{r:19}}</li>
<li><b>Wapping Quay.</b> A row of iron stanchions and brackets in the dock wall.{{r:19}}</li>
<li><b>Herculaneum Dock.</b> The masonry entrance abutment and stair bridge on Grafton Street.{{r:10}}</li>
<li><b>Museum of Liverpool.</b> Brown, Marshall &amp; Co. motor car No. 3, of 1892–93, displayed at about its original 16 ft height with conductor rails, signals, tickets and ironwork.{{r:1,19}}</li>
<li><b>Trailer car No. 7.</b> A post-war rebuilt trailer survives in private preservation, once stored at the Electric Railway Museum in Warwickshire and later moved to Merseyside.{{r:7}}</li>
</ul>

<h2>Coordinates</h2>
<p>The dossier gives these positions in decimal degrees (WGS84), derived from OS grid references and OpenStreetMap or Commons survey points, and states an accuracy of ±15 m for surviving structures and ±30 m for demolished station sites.{{r:2,9,10,19}} Those accuracy figures are the dossier’s own and were not checked independently. Only these 14 sites have a position; the other stations are NOT FOUND, so the lead map draws the line through the listed points and is <b>schematic</b>.</p>
{{table:t10}}

<h2>Images on Wikimedia Commons</h2>
<p>The dossier lists these Commons files as candidates, with the licences it records. They were not downloaded or re-checked for this article, so the licences below are the dossier’s statements only; the lead image is a schematic map drawn for this article instead.{{r:19}}</p>
{{table:t11}}

<h2>Disputed or uncertain</h2>
<p>The dossier lists nine points on which sources differ.</p>
<ol>
<li><b>“World’s first”.</b> The LOR is often called the world’s first elevated railway or electric metro. Steam elevated lines ran in New York from 1868 and Chicago from June 1892, and the City and South London opened with electric traction in November 1890. The defensible claim is the first elevated railway electrically operated from opening; Chicago’s elevated lines were not electrified until 1895–98.{{r:1,5}}</li>
<li><b>Opening date.</b> 4 February 1893 was the ceremonial opening; fare-paying service began on 6 March 1893.{{r:1,3,8}}</li>
<li><b>Seaforth Sands.</b> 30 April 1894 in <i>Disused Stations</i>; “May 1894” in Grace’s Guide.{{r:2,8}}</li>
<li><b>Length.</b> Parker’s 1894 paper calls the first line 6 miles; station histories say 5 miles, then 6.75 miles after 1896. The Register of Closed Railways gives 7 mi 7 ch for the LOR-owned line and 7 mi 44 ch including the 37 ch L&amp;YR spur.{{r:1,6,8,11}}</li>
<li><b>Cost and capital.</b> £510,000 at opening; £90,000 a mile in the 1894 ICE discussion; £658,000 subscribed capital in 1956. These measure different things.{{r:1,4,5}}</li>
<li><b>Voltage.</b> 500 V DC (Parker 1894; Gahan 1982) against 600 V DC (Marsden 2008); 630 V DC on the L&amp;YR.{{r:6,7}}</li>
<li><b>Passengers in 1955–56.</b> On 5 December 1956 one MP said “about 8 million” and another interjected “Nine million”; on 4 July 1956 the figure was 28,000 journeys a day.{{r:4,17}} For a cross-check, 28,000 a day over a year is about 10.2 million {{D}}, above both quoted annual figures.</li>
<li><b>Closure date.</b> Sunday 30 December 1956 (last trains, plaques) against Monday 31 December 1956 (Register of Closed Railways).{{r:1,11}}</li>
<li><b>Demolition.</b> “Towards the end of 1957” in one station history; 23 September 1957 to January 1958 in the detailed chronology.{{r:1,2,8}}</li>
</ol>
<h3>Further gaps in the dossier</h3>
<ul>
<li>The dossier gives both “6.75 miles” for the LOR route after 1896 and 7 mi 7 ch for the LOR-owned length, and puts Alexandra Dock about 6.75 miles north of Dingle against a total of 7 mi 44 ch with Seaforth Sands 37 ch from the north end. These are not reconciled here.{{r:1,10,11}}</li>
<li>Reference 16 (the 1938 Irish and British railway returns) is listed but no figure from it appears; the 1938 column is NOT FOUND.</li>
<li>The 1920s–1940s photographs are NOT FOUND on Commons.</li>
<li>The six deaths in the 1901 fire, the Lumière filming and the surviving Trailer No. 7 each rest on a single mention in the dossier.</li>
<li>Coordinates are as given, are approximate, and the lead map and Figure 1 are schematic.</li>
</ul>
'''

meta = {
 "id": ID, "title": "Liverpool Overhead Railway", "shortDesc": "Elevated electric dock railway, Liverpool, 1893–1956",
 "kicker": "Railway History · Liverpool docks, Merseyside, England",
 "blurb": "The “Dockers’ Umbrella”: the first elevated railway worked by electricity from opening, carrying dockers along seven miles of the Mersey until a £2 million repair bill closed it in 1956.",
 "region": "United Kingdom", "era": "1893–1956", "kind": "Line history",
 "tags": ["england", "liverpool", "merseyside", "elevated railway", "electric", "docks", "dockers umbrella", "1893", "1956"],
 "categories": ["Railway lines in North West England", "Closed railway lines in North West England", "Elevated railways", "Electric railways in the United Kingdom", "Rail transport in Liverpool", "Standard gauge railways in England", "Railway lines opened in 1893"],
 "coords": {"lat": 53.4051, "lon": -2.9939},
 "places": [
  {"name": "Pier Head", "lat": 53.4051, "lon": -2.9939, "section": "route-and-stations"},
  {"name": "Seaforth & Litherland", "lat": 53.4675, "lon": -3.0086, "section": "route-and-stations"},
  {"name": "Alexandra Dock", "lat": 53.4494, "lon": -3.0089, "section": "route-and-stations"},
  {"name": "Bramley-Moore Dock power station", "lat": 53.4267, "lon": -3.0014, "section": "power-and-rolling-stock"},
  {"name": "Herculaneum Dock", "lat": 53.3803, "lon": -2.9722, "section": "route-and-stations"},
  {"name": "Dingle", "lat": 53.3806, "lon": -2.9589, "section": "what-survives"}],
 "leadImage": {"file": "lead.svg",
   "caption": "The Liverpool Overhead Railway from Seaforth & Litherland to Dingle. Schematic: the line is drawn through the dossier’s approximate station coordinates, and stations without a coordinate are omitted.",
   "alt": "Schematic map of a line running north to south along the Mersey docks, from Seaforth and Litherland through Alexandra Dock, Pier Head and Canning to Herculaneum and an underground Dingle terminus, with four colours marking the 1893, 1894, 1896 and 1905 sections."},
 "related": ["metropolitan-railway", "light-railways-england", "waverley-route"],
 "see_also": [
  {"id": "metropolitan-railway", "title": "Metropolitan Railway", "note": "another early urban electric railway"},
  {"id": "liverpool-manchester", "title": "Liverpool and Manchester Railway", "note": "Liverpool’s first main line, six decades earlier"},
  {"id": "waverley-route", "title": "Waverley Route", "note": "another line closed after a costly repair question"}],
 "ambox": [{"title": "About this article", "html": "Built from a pasted research dossier. Figures the dossier did not find are shown as NOT FOUND, derived values are tagged, and coordinates and diagrams are schematic. Sources that disagree are listed under <a href=\"#disputed-or-uncertain\">Disputed or uncertain</a>."}],
 "infobox": {"title": "Liverpool Overhead Railway", "sub": "Elevated electric railway along the Mersey docks",
  "rows": [["Locale", "Liverpool docks, Merseyside, England"], ["Termini", "Seaforth &amp; Litherland and Dingle"], ["Opened", "6 March 1893 (public) {{R}}"], ["Closed", "30/31 December 1956 {{R}}"], ["Stations", "20 over its life (dossier list)"], ["Length", "7 mi 44 ch worked (7 mi 7 ch owned) {{R}}"], ["Gauge", "4 ft 8½ in (1,435 mm), double track"], ["Electrification", "500 V DC third rail {{R}}"], ["Engineers", "Sir Douglas Fox and J. H. Greathead"], ["Operator", "Liverpool Overhead Railway Company"], ["#", "Figures"], ["Cost, 1893", "£510,000 {{R}}"], ["Share capital", "£658,000 {{R}}"], ["Passengers, 1919", "18,000,000 {{R}}"], ["Passengers, 1955–56", "8–9 million {{R}}"], ["Deck repair estimate", "£2,000,000 {{R}}"]]},
 "events": [
  {"date": "1878-07-22", "text": "Royal Assent for the Mersey Docks and Harbour Board (Over-Head Railways) Act."},
  {"date": "1888-07-24", "text": "The Liverpool Overhead Railway Act incorporates the company."},
  {"date": "1893-02-04", "text": "The Marquess of Salisbury opens the Liverpool Overhead Railway at a ceremony."},
  {"date": "1893-03-06", "text": "Public passenger service begins on the Liverpool Overhead Railway."},
  {"date": "1894-04-30", "text": "The Liverpool Overhead Railway is extended to Seaforth Sands."},
  {"date": "1896-12-21", "text": "The Dingle tunnel and underground station open on the Liverpool Overhead Railway."},
  {"date": "1905-07-02", "text": "The Liverpool Overhead Railway links to the Lancashire & Yorkshire line at Seaforth & Litherland."},
  {"date": "1930-06-16", "text": "Gladstone Dock, the last station on the Liverpool Overhead Railway, opens."},
  {"date": "1941-03-13", "text": "Princes Dock station on the Liverpool Overhead Railway closes after bombing."},
  {"date": "1956-08-02", "text": "The Liverpool Overhead Railway Act 1956 receives Royal Assent."},
  {"date": "1956-12-30", "text": "The last public trains run on the Liverpool Overhead Railway."},
  {"date": "1957-09-23", "text": "Demolition of the Liverpool Overhead Railway viaduct begins."}],
 "facts": ["the Liverpool Overhead Railway, nicknamed the Dockers' Umbrella, was the first elevated railway worked by electricity from opening?", "the Liverpool Overhead Railway closed because repairing its corroded deck was estimated at £2,000,000, more than three times its share capital?", "part of the Liverpool Overhead Railway's Dingle tunnel still survives, Grade II listed, and a section collapsed in 2012?"],
 "footer": "Converted from a pasted research dossier, Dec 2026. Figures follow the dossier; NOT FOUND cells are gaps in the dossier, not zeros."}
write(ID, meta, body, tables, figures, refs, lead)
print('ok')
