#!/usr/bin/env python3
"""Spec for content/great-western-railway (written Dec 2026 from web research and a Gemini research brief).
Run from repo root: python3 tools/gwr/gwr.py  (then images/build.py -> thumbs -> render -> merge -> events -> check -> shot)"""
# ONE-SHOT: produced the first draft. After that content/<id>/ is edited by hand; re-running overwrites it.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content is hand-edited after first generation (set REGEN=1 to override)")
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'dossiers'))
from lib import tbl, write, mkmap, esc, bars, cols
ID = 'great-western-railway'

# ---------- lead map ----------
C = dict(pad=(51.5154, -0.1755), read=(51.4587, -0.9718), didcot=(51.6131, -1.2464), swin=(51.5631, -1.7944),
         box=(51.4167, -2.2481), bath=(51.3777, -2.3569), bris=(51.4492, -2.5811), nort=(51.0233, -3.1494),
         exe=(50.7294, -3.5436), daw=(50.5806, -3.4644), plym=(50.3775, -4.1436), salt=(50.4078, -4.2036),
         pen=(50.1219, -5.5325), sud=(51.5847, -2.7253), card=(51.4759, -3.1791), swan=(51.6256, -3.941),
         brum=(52.4832, -1.8991), oxf=(51.7535, -1.2700), glou=(51.8645, -2.2380))
def L(*k): return [C[x] for x in k]
main = L('pad', 'read', 'didcot', 'swin', 'box', 'bath', 'bris')
west = L('bris', 'nort', 'exe', 'daw', 'plym', 'salt', 'pen')
wales = L('bris', 'sud', 'card', 'swan')
mids = L('didcot', 'oxf', 'brum')
towns = [('Paddington', *C['pad'], 'start', True, 16), ('Swindon', *C['swin'], 'start', True, -8),
         ('Bristol', *C['bris'], 'start', True, 16), ('Exeter', *C['exe'], 'end', False),
         ('Saltash', *C['salt'], 'end', False, 4), ('Penzance', *C['pen'], 'start', True, 0), ('Cardiff', *C['card'], 'end', False, 6), ('Swansea', *C['swan'], 'end', False, -6), ('Birmingham', *C['brum'], 'start', False)]
lead = mkmap([(main, 'sm-built lead-thick', 'London to Bristol, 1838–1841'), (west, 'sm-new', 'Bristol to Penzance, 1844–1867'),
              (wales, 'sm-closed', 'South Wales, 1850–1886'), (mids, 'sm-prop', 'Oxford and Birmingham, 1850s')],
             towns, [],
             'Schematic · principal routes', kw=165, kpos='tl', m=62, shift=(-28, 6), vs=1.0)
import re as _re
lead = _re.sub(r'<g transform="translate\(10,[^>]*>.*?</g>', '', lead, flags=_re.S)

# ---------- figures ----------
def stacked():
    data = [('1841', 171, 0, 0), ('1851', 269, 3, 0), ('1861', 327, 182, 81), ('1871', 524, 141, 655), ('1881', 210, 254, 1674),
            ('1891', 171, 252, 1982), ('1899', 0, 0, 2504), ('1921', 0, 0, 3005)]
    mx = 3100.0; base = 150; hh = 118
    o = ['<svg viewBox="0 0 360 188" role="img" aria-label="Stacked columns of Great Western Railway route miles by gauge, 1841 to 1921: broad gauge peaks around 1871 and disappears after 1892 while standard gauge grows to 3,005 miles">']
    step = 41
    for i, (y, b, m, s) in enumerate(data):
        x = 18 + i * step; w = 28; yy = base
        tip = f'{y}: broad {b} mi, mixed {m} mi, standard {s} mi (total {b+m+s})'
        o.append(f'<g tabindex="0" data-tip="{esc(tip)}"><title>{esc(tip)}</title>')
        for v, col in ((b, 'var(--accent)'), (m, 'var(--gold, #c9a227)'), (s, 'var(--rule)')):
            h = hh * v / mx
            if h > 0:
                yy -= h; o.append(f'<rect x="{x}" y="{yy:.1f}" width="{w}" height="{h:.1f}" fill="{col}"/>')
        o.append(f'<text x="{x+w/2}" y="{yy-3:.1f}" text-anchor="middle" class="val">{b+m+s:,}</text>'
                 f'<text x="{x+w/2}" y="{base+13}" text-anchor="middle" class="lbl">{y}</text></g>')
    o.append(f'<line x1="12" x2="350" y1="{base}" y2="{base}" stroke="var(--rule)"/>')
    for k, (lab, col) in enumerate((('Broad', 'var(--accent)'), ('Mixed', 'var(--gold, #c9a227)'), ('Standard', 'var(--rule)'))):
        o.append(f'<rect x="{20+k*86}" y="170" width="10" height="10" fill="{col}"/><text x="{34+k*86}" y="179" class="sm-key">{lab} gauge</text>')
    return ''.join(o) + '</svg>'

def gauge():
    # two rail pairs drawn to scale: 7 ft 0¼ in against 4 ft 8½ in
    s = 40.0 / 12  # px per foot-ish
    bg, sg = 7.02 * 40 / 4, 4.708 * 40 / 4
    def pair(y, w, label, sub):
        cx = 180; x1, x2 = cx - w / 2, cx + w / 2
        return (f'<rect x="{x1-5:.1f}" y="{y}" width="10" height="26" fill="var(--ink)" rx="2"/><rect x="{x2-5:.1f}" y="{y}" width="10" height="26" fill="var(--ink)" rx="2"/>'
                f'<line x1="{x1+5:.1f}" x2="{x2-5:.1f}" y1="{y+13}" y2="{y+13}" stroke="var(--accent)" stroke-width="2" marker-start="url(#a)" marker-end="url(#a)"/>'
                f'<text x="{cx}" y="{y+8}" text-anchor="middle" class="lbl">{label}</text><text x="{cx}" y="{y+40}" text-anchor="middle" class="sm-sub">{sub}</text>')
    return ('<svg viewBox="0 0 360 150" role="img" aria-label="Two pairs of rails to scale: Brunel’s 7 ft 0¼ in broad gauge is about half as wide again as the 4 ft 8½ in standard gauge">'
            '<defs><marker id="a" markerWidth="4" markerHeight="6" refX="2" refY="3" orient="auto"><path d="M0 3 L4 0 L4 6 Z" fill="var(--accent)"/></marker></defs>'
            + pair(14, bg, '', 'Broad gauge: 7 ft 0¼ in (2,140 mm)') + pair(84, sg, '', 'Standard gauge: 4 ft 8½ in (1,435 mm)') + '</svg>')

figures = {
 'fig1': '<figure><figcaption><b>Figure 1. How the main line grew</b>Distance from Paddington (miles) of each public opening of the London–Bristol main line. The Bath–Bristol section opened separately in 1840; the through route was completed at Box Tunnel.</figcaption>'
         + bars(1, '', '', [('Jun 1838 · Maidenhead', 22.5, '22½ mi'), ('Jul 1839 · Twyford', 31, '31 mi'), ('Mar 1840 · Reading', 35.75, '35¾ mi'),
                            ('Jun 1840 · Steventon', 56.5, '56½ mi'), ('Dec 1840 · Wootton Bassett', 80.25, '80¼ mi'),
                            ('May 1841 · Chippenham', 94, '94 mi'), ('Jun 1841 · Bristol', 118.25, '118¼ mi')], '').split('</figcaption>', 1)[1].rsplit('<div class="fsrc">', 1)[0].replace('Bar chart: "', 'Bar chart: distance from Paddington at each opening of the main line, 22 miles in 1838 to 118 miles in 1841"')
         + '<div class="fsrc">MacDermot, <i>History of the Great Western Railway</i>, vol. 1.{{r:1}}</div></figure>',
 'fig2': '<figure><figcaption><b>Figure 2. Route miles by gauge</b>Broad gauge peaked in the early 1870s and was gone after May 1892; standard gauge took over as the network grew. Mixed-gauge track carried both.</figcaption>'
         + stacked() + '<div class="fsrc">Mileage returns compiled in MacDermot, vols 1–2, and Nock, vol. 3.{{r:1,2,3}}</div></figure>',
 'fig3': '<figure><figcaption><b>Figure 3. Two gauges to scale</b>The extra 2 ft 4½ in of the broad gauge allowed a low, wide body and a big boiler between the wheels, but it could not run on anyone else’s track.</figcaption>'
         + gauge() + '<div class="fsrc">Gauges as defined by Brunel in 1835 and the Gauge Act of 1846.{{r:1,5}}</div></figure>',
 'fig4': bars(4, 'Passengers carried', 'Millions of journeys a year, excluding season tickets. Traffic doubled between 1875 and 1900 and peaked just after the 1923 Grouping.',
              [('1850', 2.49, '2.5 m'), ('1875', 36.0, '36.0 m'), ('1900', 80.9, '80.9 m'), ('1924', 140.2, '140.2 m'), ('1934', 110.8, '110.8 m')],
              'Company returns quoted in Wikipedia, “Great Western Railway”.{{r:9}}'),
 'fig5': bars(5, 'Locomotives built, by class', 'Number of engines in each of the best-known classes. The humble pannier tank outnumbered every express design.',
              [('5700 pannier tank', 863, '863'), ('2301 Dean Goods', 260, '260'), ('4900 Hall + Modified Hall', 330, '330'), ('4073 Castle', 171, '171'),
               ('Grange', 80, '80'), ('2900 Saint', 77, '77'), ('4000 Star', 73, '73'), ('Fire Fly', 62, '62'), ('King', 30, '30'), ('Iron Duke', 29, '29')],
              'Holcroft; Nock; Simmons and Biddle.{{r:3,11}}'),
 'fig6': bars(6, 'Deaths in the worst accidents', 'Passengers and crew killed. The 1874 Shipton-on-Cherwell derailment remains the deadliest accident in the company’s history.',
              [('Shipton, 1874', 34, '34'), ('Norton Fitz., 1940', 27, '27'), ('Norton Fitz., 1890', 10, '10'), ('Sonning, 1841', 9, '9'), ('Slough, 1900', 5, '5')],
              'Board of Trade reports; Rolt, <i>Red for Danger</i>.{{r:4,12}}'),
}

# ---------- tables ----------
tables = {}
tables['t1'] = tbl(['Date', 'Event'], [
 ['21 Jan 1833', 'Public meeting at Bristol founds the project; Brunel is made engineer on 7 March.{{r:1}}'],
 ['31 Aug 1835', 'Great Western Railway Act receives Royal Assent after the first Bill fails in 1834.{{r:1}}'],
 ['4 Jun 1838', 'First public service, Paddington to Maidenhead.{{r:1}}'],
 ['30 Jun 1841', 'Box Tunnel completes the 118-mile line from London to Bristol.{{r:1}}'],
 ['2 Jan 1843', 'Swindon Works opens.{{r:1,9}}'],
 ['18 Aug 1846', 'Gauge Act confines the broad gauge to the West and South Wales.{{r:5}}'],
 ['13 Sep 1847', 'Atmospheric trains begin on the South Devon line; abandoned a year later.{{r:1}}'],
 ['2 May 1859', 'Royal Albert Bridge opens; Brunel dies on 15 September.{{r:1,8}}'],
 ['1 Dec 1886', 'Severn Tunnel opens to passenger trains.{{r:2}}'],
 ['20–23 May 1892', 'The last broad-gauge trains run; the line to Penzance is converted over a weekend.{{r:2}}'],
 ['1 Jul 1904', '<i>Cornish Riviera Express</i> starts running.{{r:2}}'],
 ['1 Jan 1923', 'Railways Act merges the Welsh companies into the GWR, which alone keeps its name.{{r:6}}'],
 ['6 Jun 1932', '<i>Cheltenham Flyer</i> sets a world start-to-stop speed record.{{r:3}}'],
 ['1 Jan 1948', 'Nationalisation: the GWR becomes British Railways Western Region.{{r:7}}']], left=(0, 1))
tables['t2'] = tbl(['', 'Broad gauge', 'Standard gauge'], [
 ['Rail spacing', '7 ft 0¼ in (2,140 mm)', '4 ft 8½ in (1,435 mm)'],
 ['On the GWR', '1838 to 22 May 1892', 'From 1854; sole gauge from 23 May 1892'],
 ['Track', 'Bridge rail on continuous longitudinal timbers (“baulk road”)', 'Bullhead rail in chairs on cross-sleepers'],
 ['Strength', 'Larger boilers set low between the wheels; very smooth riding at speed', 'Compatible with nearly every other British railway'],
 ['Weakness', 'Transhipment wherever it met another line; costly dual-gauge track', 'Narrower body and boiler, until taller boilers were designed above the wheels']], left=(0, 1, 2))
tables['t3'] = tbl(['Class', 'Type', 'Designer', 'Built', 'Number'], [
 ['<i>North Star</i> type', '2-2-2', 'R. Stephenson / D. Gooch', '1837–41', '12'],
 ['<i>Fire Fly</i>', '2-2-2', 'Daniel Gooch', '1840–42', '62'],
 ['<i>Iron Duke</i>', '4-2-2', 'Daniel Gooch', '1847–55', '29'],
 ['2301 “Dean Goods”', '0-6-0', 'William Dean', '1883–99', '260'],
 ['3700 “City”', '4-4-0', 'G. J. Churchward', '1902–03', '20'],
 ['2900 “Saint”', '4-6-0', 'G. J. Churchward', '1902–13', '77'],
 ['4000 “Star”', '4-6-0', 'G. J. Churchward', '1907–23', '73'],
 ['4073 “Castle”', '4-6-0', 'C. B. Collett', '1923–50', '171'],
 ['6000 “King”', '4-6-0', 'C. B. Collett', '1927–30', '30'],
 ['4900 “Hall”, 6959 “Modified Hall”', '4-6-0', 'Collett, Hawksworth', '1928–50', '259 + 71'],
 ['5700 pannier tank', '0-6-0PT', 'C. B. Collett', '1929–50', '863'],
 ['1000 “County”', '4-6-0', 'F. W. Hawksworth', '1945–47', '30']], left=(0, 1, 2))
tables['t4'] = tbl(['Structure', 'Date', 'What makes it notable'], [
 ['Wharncliffe Viaduct, Hanwell', '1836–37', 'Eight brick arches of 70 ft over the Brent valley; the first major structure on the line, about 896 ft long.{{r:1,10}}'],
 ['Maidenhead Railway Bridge', '1837–39', 'Two brick arches of 128 ft span rising only 24 ft: the flattest, widest brick arches built to that date. Critics predicted collapse; it carries four tracks today.{{r:1,10}}'],
 ['Sonning Cutting', '1838–40', 'A mile-long cutting up to 60 ft deep, dug largely by hand through clay and gravel.{{r:1}}'],
 ['Box Tunnel', '1836–41', 'Nearly 1⅔ miles (2,937 m), straight and falling 1 in 100 westward; the longest railway tunnel in the world when it opened.{{r:1,13}}'],
 ['Bristol Temple Meads', '1839–41', 'Brunel’s Tudor-Gothic terminus with a timber-hammerbeam roof over the train shed.{{r:10}}'],
 ['Royal Albert Bridge, Saltash', '1854–59', 'Two 455 ft wrought-iron lenticular spans, 100 ft above high water.{{r:1,10}}'],
 ['Paddington station', '1854', 'Iron-and-glass train shed by Brunel with decoration by Matthew Digby Wyatt.{{r:10}}'],
 ['Severn Tunnel', '1873–86', 'Over 4 miles under the estuary, built by Hawkshaw and T. A. Walker; the Great Spring flooded the works in 1879 and pumping at Sudbrook continues.{{r:2}}']], left=(0, 1, 2))
tables['t5'] = tbl(['Company', 'Joined the GWR', 'Territory'], [
 ['Shrewsbury and Birmingham; Shrewsbury and Chester', '1854', 'Welsh Marches and the Midlands'],
 ['South Wales Railway', '1863', 'Chepstow to Neyland'],
 ['West Midland Railway', '1863', 'Oxford, Worcester and Wolverhampton'],
 ['Bristol and Exeter Railway', '1876', 'Bristol to Exeter'],
 ['South Devon Railway', '1876', 'Exeter to Plymouth'],
 ['Cornwall Railway', '1889', 'Plymouth to Truro'],
 ['Taff Vale, Rhymney, Barry, Cardiff and Cambrian railways and others', '1922–23', 'South and mid Wales']], left=(0, 1, 2))
tables['t6'] = tbl(['Train', 'Route', 'Notes'], [
 ['<i>Flying Dutchman</i>', 'Paddington–Exeter', 'Broad-gauge express named after a racehorse, 1849–1892.{{r:2}}'],
 ['<i>Cornish Riviera Express</i>', 'Paddington–Penzance', 'From 1 July 1904; non-stop to Plymouth by 1906 once the Castle Cary cut-off opened.{{r:2,14}}'],
 ['<i>Torbay Express</i>', 'Paddington–Paignton', 'Named 1923.{{r:3}}'],
 ['<i>Cheltenham Flyer</i>', 'Cheltenham–Paddington', 'Swindon to Paddington (77.25 mi) in 56 min 47 s on 6 June 1932, 81.6 mph.{{r:3}}'],
 ['<i>Bristolian</i>', 'Paddington–Bristol', 'Scheduled non-stop in 105 minutes from 1935.{{r:3}}']], left=(0, 1, 2))
tables['t7'] = tbl(['Place', 'What survives'], [
 ['London Paddington', 'Brunel’s train shed (Grade I) still serves the main line; a bronze Brunel statue stands on the concourse.'],
 ['Swindon', 'STEAM – Museum of the Great Western Railway (opened 2000) in former works buildings; Railway Village cottages and the Mechanics’ Institution.{{r:15}}'],
 ['Didcot Railway Centre', 'The Great Western Society’s working depot with a broad-gauge demonstration line and an <i>Iron Duke</i> replica.'],
 ['Bristol Temple Meads', 'Brunel’s original terminus and shed are Grade I listed.{{r:10}}'],
 ['Heritage lines', 'Severn Valley, West Somerset, Gloucestershire Warwickshire, South Devon and Dartmouth steam railways run on former GWR routes.'],
 ['Locomotives', 'Roughly 150 GWR locomotives are preserved, including <i>City of Truro</i>, <i>Caerphilly Castle</i> and <i>King George V</i>.{{r:15}}']], left=(0, 1))

# ---------- body ----------
body = '''<p>The <b>Great Western Railway</b> (GWR) was the British railway company that linked London with the West Country, South Wales and the West Midlands. Founded by Bristol merchants in 1833 and authorised by Act of Parliament on 31 August 1835, it opened its first section in 1838 and ceased to exist as an independent business on 1 January 1948, when it was nationalised as the Western Region of British Railways.{{r:1,7}} Its engineer was Isambard Kingdom Brunel, who built a fast, level main line from Paddington to Bristol and, against most of the industry, laid it to a “broad gauge” of 7 ft 0¼ in.{{r:1,8}}</p>
<p>The broad gauge made for fast, steady running, but it could not connect with the standard-gauge lines that came to dominate Britain. After a decade of argument known as the gauge war, the company laid third rails and finally converted its last broad-gauge route, west of Exeter, over the weekend of 20–23 May 1892.{{r:2,5}} The GWR then became one of the “Big Four” of the grouping of 1923, the only one to keep its old name, and by the 1930s it ran about 3,800 route miles together with docks, ships, buses and even an air service.{{r:3,6}}</p>
{{table:t1}}

<h2>Origins and the Act of 1835</h2>
<p>In the early 1830s Bristol, once Britain’s second port, was losing trade to Liverpool, whose railway to Manchester had opened in 1830. In 1832 merchants and the city corporation formed a committee, and a public meeting on 21 January 1833 launched the Bristol and London railway scheme; it took the name Great Western Railway that August.{{r:1,2}} The promoters included Thomas Guppy and George Henry Gibbs. On 7 March 1833 they chose the 26-year-old Brunel as engineer over more experienced rivals, after he argued for the best line rather than the cheapest.{{r:1,9}}</p>
<p>A first Bill was thrown out by the House of Lords in July 1834, but a second, covering the whole route, passed the following year after weeks of committee evidence in which Brunel’s command of detail impressed the peers. The Act of 31 August 1835 authorised £2.5 million in £100 shares and a line from Bristol to the London and Birmingham Railway.{{r:1,4}} Opposition had come from canal and turnpike interests and from Eton College, whose authorities feared for the morals of their pupils; the college won a restriction on a station at Slough.{{r:1,2}}</p>

<h2>Brunel’s main line</h2>
{{image:wharncliffe}}
<p>Brunel rejected a southern route through Newbury and Devizes for a northern one up the Thames valley, past Swindon and down to Bath. The result was a line so level that it earned the nickname “Brunel’s billiard table”: nothing steeper than about 1 in 660 between Paddington and Swindon, with the steepest pitches at Wootton Bassett and in Box Tunnel, both 1 in 100.{{r:1,9}} The line was built in sections and opened between 1838 and 1841.</p>
{{figure:fig1}}
<p>The earthworks and bridges were bold. Wharncliffe Viaduct at Hanwell carried the line across the Brent valley on eight brick arches. At Maidenhead a bridge of two very flat brick arches spanned the Thames; critics predicted it would fall, but when the timber centring was blown away in a gale in 1839 the arches stood. Sonning Cutting, a mile long and up to 60 ft deep, was dug by hand, and a landslip there caused the company’s first serious accident on Christmas Eve 1841.{{r:1,10,12}}</p>
{{table:t4}}
<p>Box Tunnel, between Chippenham and Bath, was the great gamble: straight, nearly 1⅔ miles long and, in 1836, the longest railway tunnel anywhere. It was driven from both ends and from shafts through Bath stone and clay, and opened on 30 June 1841, finishing the 118-mile line from Paddington to Temple Meads.{{r:1,13}} A popular story says that the rising sun shines through the whole tunnel only on Brunel’s birthday, 9 April; surveys show the alignment is closest around 6–7 April, and whether he planned this at all is unproven.{{r:16}}</p>
{{image:boxtunnel}}

<h2>The broad gauge and the gauge war</h2>
<p>In 1835 Brunel persuaded the directors to adopt a gauge of 7 ft, soon adjusted to 7 ft 0¼ in. A wide gauge, he argued, allowed a lower centre of gravity, bigger boilers set between the wheels and a smoother ride.{{r:1,8}} The first engines ordered to his specification performed badly, and the track he laid on continuous longitudinal timbers pinned to piles rode roughly until the piles were abandoned in 1839.{{r:1,8}} The young Daniel Gooch rescued the locomotive department, acquiring the Stephenson-built <i>North Star</i> and designing the successful <i>Fire Fly</i> class.{{r:1,11}}</p>
{{figure:fig3}}
<p>The trouble came where the gauges met. At Gloucester, from 1844, everything moving between the broad-gauge Bristol line and the standard-gauge Birmingham line had to be unloaded and reloaded by hand. Parliament appointed a Royal Commission, which tested broad- and standard-gauge engines in December 1845. The broad gauge ran faster, but the commissioners recommended the standard gauge for the sake of a national network.{{r:2,5}} The Gauge Act of 18 August 1846 required new lines to be standard gauge, except for the south-western and Welsh lines already authorised.</p>
{{table:t2}}
<p>The company coped by laying a third rail so that standard-gauge trains could use broad-gauge track, first near Gloucester and eventually all the way to Paddington (1861) and Bristol (1874).{{r:2}} As more of the network became standard gauge, broad gauge shrank to the original main line and the West of England.</p>

<h2>The atmospheric experiment</h2>
<p>On the South Devon Railway, worked by the GWR from Exeter to Plymouth, Brunel tried a radically different kind of traction. Between Exeter and Newton Abbot a cast-iron pipe was laid between the rails, with a leather-sealed slot along the top; stationary engines pumped the air out and a piston under the train, pushed by atmospheric pressure, drew it along. Trains ran from September 1847 but the leather flap perished, damaged by frost, salt air and, it was said, rats, and the system was given up within a year, at heavy cost to the South Devon company.{{r:1,9}} The Italianate engine house at Starcross still stands.</p>

<h2>West to Cornwall and Wales</h2>
<p>The Bristol and Exeter Railway, worked by the GWR, reached Exeter in 1844, and the South Devon Railway followed to Plymouth by 1849; Brunel’s route to Newton Abbot ran along the sea wall at Dawlish and through red sandstone cliffs, where it remains exposed to winter storms.{{r:1,2}} The Cornwall Railway crossed the Tamar at Saltash on the Royal Albert Bridge, opened by Prince Albert on 2 May 1859. Brunel, already ill, was carried across on a flatbed truck and died four months later.{{r:1,8,10}} Broad-gauge rails reached Penzance, over the West Cornwall Railway, in 1867.</p>
{{image:royalalbert}}
<p>In South Wales the South Wales Railway opened from Chepstow to Swansea in 1850 and was extended to Neyland, the port for Ireland, in 1856. It was a broad-gauge line cut off from England by the Severn until the Severn Tunnel opened in 1886, whose construction spanned 13 years. Water pouring into the workings, the “Great Spring” of 1879, almost ended the project; pumping at Sudbrook has continued ever since.{{r:2}} The tunnel shortened the journey between London and South Wales by some 20 miles, and with it the old jibe that GWR stood for “Great Way Round” lost its sting.</p>
{{table:t5}}

<h2>Swindon and the locomotives</h2>
<p>The company’s works were set up in 1843 at Swindon, where the Cheltenham branch left the main line and where a village of stone cottages for the workers was built by contractors J. and C. Rigby. For nearly a century Swindon built or maintained nearly everything the GWR ran, and by the 1920s it employed some 14,000 people.{{r:1,15}} The works closed in 1986.</p>
{{image:swindon}}
<p>Gooch, who became locomotive superintendent at 21, gave the broad gauge its best locomotives: the <i>Fire Fly</i> 2-2-2s of 1840 and the <i>Iron Duke</i> 4-2-2s, whose 8 ft driving wheels ran at 60 mph or more by the 1840s.{{r:1,11}} He left in 1864 and returned as chairman in 1865, rescuing a company brought to the edge of ruin by the financial crisis of 1866. Joseph Armstrong and William Dean built standard-gauge engines at Swindon, among them the 260 “Dean Goods” 0-6-0s.</p>
<p>The decisive change came under George Jackson Churchward, who took over in 1902. He combined a tapered, high-pressure boiler, the Belpaire firebox and long-travel piston valves in a family of interchangeable standard parts used across express, mixed-traffic and goods classes: the <i>Saint</i> and <i>Star</i> 4-6-0s, the 2-8-0 and 2-6-0 types and tank engines.{{r:3,11}} His successor Charles Collett scaled the design up into the <i>Castle</i> (1923) and <i>King</i> (1927) express classes and the <i>Hall</i> mixed-traffic 4-6-0s, and in the 1930s built hundreds of 5700-class pannier tanks. Frederick Hawksworth, the last chief mechanical engineer, brought out the <i>County</i> class in 1945.{{r:3,11}}</p>
{{table:t3}}
{{figure:fig5}}

<h2>The Great Conversion of 1892</h2>
<p>Once the company controlled the whole line to Penzance in 1889, it set about the final conversion. The last broad-gauge express, <i>The Cornishman</i>, left Paddington on Friday 20 May 1892. Over the weekend some 4,000 platelayers converted about 170 miles of track west of Exeter, and standard-gauge trains ran on Monday 23 May.{{r:2}} Locomotives and carriages built to be convertible were altered; older stock was broken up in the sidings at Swindon.</p>
{{image:broad1842}}

<h2>The twentieth-century railway</h2>
<p>Relieved of the burden of two gauges, the GWR spent the years before the First World War shortening its old, roundabout routes. The Badminton line (1903) cut the route to South Wales and Bristol, the Castle Cary cut-off (1906) shortened the way to Exeter and Cornwall, and the Ashendon–Aynho line (1910) gave a fast route to Birmingham.{{r:2}} The <i>Cornish Riviera Express</i> started on 1 July 1904 and by 1906 was non-stop from Paddington to Plymouth, a distance of over 225 miles.{{r:2,14}} The company’s publicity department, under men such as W. H. Fraser, promoted the “Cornish Riviera” and the <i>Holiday Haunts</i> guides, and commissioned posters from leading artists.</p>
{{table:t6}}
<p>On 9 May 1904 the 4-4-0 <i>City of Truro</i> hauled the Ocean Mails special from Plymouth to Paddington, and Charles Rous-Marten recorded a maximum of 102.3 mph on Wellington Bank. This could have been the first time a locomotive passed 100 mph, but without dynamometer-car records its peak speed is still debated.{{r:17}} In 1906 the company began fitting its Automatic Train Control, in which a ramp between the rails sounds a cab bell if a distant signal is clear and applies the brake if it is at caution. It was in use on main lines for decades, years ahead of the other British railways.{{r:3,12}}</p>
{{image:truro}}

<h2>Grouping, docks and the Depression</h2>
<p>The Railways Act 1921 amalgamated Britain’s railways into four groups from 1 January 1923. The GWR absorbed the Welsh coal railways, among them the Taff Vale, Rhymney, Barry, Cardiff and Cambrian, and several smaller lines, and kept its name, crest and chocolate-and-cream coaches. It was now the largest dock-owning railway in the world, with Cardiff, Barry, Newport, Swansea and Plymouth, as well as Fishguard, whose harbour opened in 1906 for the Irish and transatlantic trade.{{r:6,3}} Route mileage reached about 3,800.</p>
{{figure:fig2}}
<p>The company ran steamers to Ireland, the Channel Islands and France; motor buses from 1903, later passed to local companies; and from 12 April 1933 Britain’s first railway air service, between Cardiff, Torquay and Plymouth, operated with Imperial Airways.{{r:3}} In 1934 it adopted the “shirtbutton” roundel in place of the twin city shields, and introduced streamlined diesel railcars for branch and parcels work. Passenger numbers peaked soon after the Grouping and fell during the Depression, but the GWR kept paying a dividend throughout.</p>
{{figure:fig4}}
<p>The era’s most famous run was the <i>Cheltenham Flyer</i>. In July 1929 the Cheltenham Spa Express was timed from Swindon to Paddington in 70 minutes, an average of 66.2 mph, and billed as the fastest train in the world; it was accelerated again in 1931 and 1932. On 6 June 1932 the Castle class <i>Tregenna Castle</i> covered the 77.25 miles in 56 minutes 47 seconds, an average of 81.6 mph, the fastest start-to-stop run then recorded.{{r:3}} The King class was the most powerful in Britain; in 1927 <i>King George V</i> was shown at Baltimore and Ohio centenary celebrations in the United States.{{r:3}} The company celebrated its centenary in 1935 with new express trains, such as the <i>Bristolian</i>.</p>
{{image:castle}}

<h2>War and nationalisation</h2>
<p>In both world wars the GWR was run under government control. In the First World War 25,000 of its staff enlisted and more than 2,500 died; the memorial at Paddington was unveiled in 1922.{{r:2}} During the Second World War it evacuated hundreds of thousands of children from London in September 1939, carried troops and supplies for D-Day, and suffered heavy bombing at Bristol, Plymouth, Swansea and Paddington.{{r:3}} By 1947 it owned about 3,850 steam locomotives.</p>
<p>The Transport Act 1947 transferred the GWR, with the other three main companies, to the British Transport Commission on 1 January 1948. Shareholders were paid in government stock, and the GWR became the Western Region of British Railways. It kept much of its separate identity, for example by choosing diesel-hydraulic, rather than diesel-electric, locomotives in the 1950s.{{r:7,3}}</p>

<h2>Accidents</h2>
<p>The GWR’s early record was good, but there were several serious accidents. The worst, the Shipton-on-Cherwell derailment on Christmas Eve 1874, killed 34 when a carriage tyre fractured; the inquiry led to changes in wheel design and gave impetus to continuous brakes.{{r:4,12}} At Norton Fitzwarren the 1890 Cape Mail collided with a forgotten goods train, prompting “lever collars” on signal levers; the 1900 collision at Slough, after an express passed signals at danger, helped drive the introduction of ATC. A wartime blackout derailment at Norton Fitzwarren in 1940 killed 27.{{r:4,12}}</p>
{{figure:fig6}}

<h2>People</h2>
<ul>
<li><b>Isambard Kingdom Brunel</b> (1806–1859), engineer of the line, its stations, bridges and tunnels.</li>
<li><b>Charles Alexander Saunders</b> (1796–1864), the company’s first secretary and its chief administrator for three decades.</li>
<li><b>Sir Daniel Gooch</b> (1816–1889), locomotive superintendent 1837–64 and chairman 1865–89, who also oversaw the Severn Tunnel and the transatlantic telegraph cable.</li>
<li><b>George Jackson Churchward</b> (1857–1933), who standardised the company’s locomotives from 1902.</li>
<li><b>Charles Collett</b> (1871–1952) and <b>Frederick Hawksworth</b> (1884–1976), the last two chief mechanical engineers.</li>
<li><b>Sir Felix Pole</b> (1877–1956), general manager through the Grouping, who began as a telegraph clerk.</li>
</ul>

<h2>Legacy</h2>
<p>The route Brunel surveyed is still the Great Western Main Line, electrified to Cardiff and beyond in recent years; the bridges at Maidenhead and Saltash and Brunel’s stations at Paddington and Bristol are in daily use. The brand and the initials were revived in 2015 when First Great Western became “Great Western Railway”, with a dark green livery.{{r:10}}</p>
{{table:t7}}

<h2>Disputed or uncertain points</h2>
<ol>
<li><b>City of Truro’s speed.</b> Rous-Marten’s timing gives 102.3 mph on Wellington Bank; modern reconstructions put the peak nearer 98–100 mph.{{r:17}}</li>
<li><b>Box Tunnel sunrise.</b> The sun lines up with the tunnel around 6–7 April rather than 9 April, and whether Brunel intended the effect is unproven.{{r:16}}</li>
<li><b>Sonning landslip.</b> Eight passengers were killed at the scene and one died later; some lists give eight.{{r:12}}</li>
<li><b>Swindon employment.</b> Peak workforce figures range from about 14,000 to over 14,500 depending on which departments are counted.{{r:15}}</li>
<li><b>Speed of the broad gauge.</b> Its advantage lay in the 1840s and 1850s; once boilers were raised above the wheels, standard-gauge locomotives matched and beat it.{{r:3,11}}</li>
<li><b>Nicknames.</b> “God’s Wonderful Railway” and “Great Way Round” were informal; they were not official slogans.{{r:3}}</li>
</ol>

{{gallery}}
'''

refs = [
 {"n": 1, "html": "MacDermot, E. T., <i>History of the Great Western Railway</i>, vol. I, 1833–1863 (Great Western Railway, 1927; rev. C. R. Clinker, Ian Allan, 1964). Type: Secondary."},
 {"n": 2, "html": "MacDermot, E. T., <i>History of the Great Western Railway</i>, vol. II, 1863–1921 (1931). Type: Secondary."},
 {"n": 3, "html": "Nock, O. S., <i>History of the Great Western Railway</i>, vol. III, 1923–1947 (Ian Allan, 1967). Type: Secondary."},
 {"n": 4, "html": "Rolt, L. T. C., <i>Red for Danger</i> (Bodley Head, 1955), and Board of Trade accident reports (Yolland 1875; Rich 1890), Railways Archive. Type: Secondary and official reports."},
 {"n": 5, "html": "Railway Regulation (Gauge) Act 1846 (9 &amp; 10 Vict. c. 57); Report of the Gauge Commissioners, 1846. Type: Primary."},
 {"n": 6, "html": "Railways Act 1921 (11 &amp; 12 Geo. 5 c. 55). Type: Primary."},
 {"n": 7, "html": "Transport Act 1947 (10 &amp; 11 Geo. 6 c. 49). Type: Primary."},
 {"n": 8, "html": "Brunel, Isambard (the younger), <i>The Life of Isambard Kingdom Brunel, Civil Engineer</i> (Longmans, Green, 1870). Type: Secondary, by his son."},
 {"n": 9, "html": "Wikipedia, “Great Western Railway”, accessed December 2026 (passenger and receipts table, route description). Type: Secondary."},
 {"n": 10, "html": "Historic England, <i>National Heritage List for England</i>, entries for Paddington station, Wharncliffe Viaduct, Maidenhead Railway Bridge, Box Tunnel, Bristol Temple Meads and Royal Albert Bridge. Type: Official."},
 {"n": 11, "html": "Gooch, Sir Daniel, <i>Diaries of Sir Daniel Gooch</i>, ed. Sir Theodore Martin (Kegan Paul, 1892); Holcroft, H., <i>An Outline of Great Western Locomotive Practice</i> (1957). Type: Primary and secondary."},
 {"n": 12, "html": "Rolt, L. T. C., <i>Isambard Kingdom Brunel</i> (Longmans, 1957). Type: Secondary."},
 {"n": 13, "html": "Network Rail, “The history of Box Tunnel, Wiltshire”, <i>Iconic Infrastructure</i>. Type: Secondary."},
 {"n": 14, "html": "Wikipedia, “Cornish Riviera Express”, accessed December 2026. Type: Secondary."},
 {"n": 15, "html": "STEAM – Museum of the Great Western Railway, Swindon Borough Council; Cattell, J. and Falconer, K., <i>Swindon: The Legacy of a Railway Town</i> (HMSO, 1995). Type: Secondary."},
 {"n": 16, "html": "Morris, Steven, “New twist in mystery of Brunel’s birthday sunrise”, <i>The Guardian</i>, 5 April 2020. Type: Secondary."},
 {"n": 17, "html": "Science Museum Group Collection, “‘City of Truro’ steam locomotive”, object 1931-1064; Rous-Marten, C., “British Locomotive Practice and Performance”, <i>Railway Magazine</i>, 1904. Type: Secondary."},
]

# ---------- metadata ----------
places = [
 ("London Paddington", 51.5154, -0.1755, "brunel-s-main-line"), ("Wharncliffe Viaduct", 51.5094, -0.3436, "brunel-s-main-line"),
 ("Maidenhead Railway Bridge", 51.5212, -0.7010, "brunel-s-main-line"), ("Sonning Cutting", 51.4626, -0.9084, "brunel-s-main-line"),
 ("Swindon Works", 51.5631, -1.7944, "swindon-and-the-locomotives"), ("Box Tunnel, west portal", 51.4167, -2.2481, "brunel-s-main-line"),
 ("Bristol Temple Meads", 51.4492, -2.5811, "brunel-s-main-line"), ("Severn Tunnel, Sudbrook", 51.5847, -2.7253, "west-to-cornwall-and-wales"),
 ("Dawlish sea wall", 50.5806, -3.4644, "west-to-cornwall-and-wales"), ("Royal Albert Bridge, Saltash", 50.4078, -4.2036, "west-to-cornwall-and-wales"),
 ("Penzance", 50.1219, -5.5325, "west-to-cornwall-and-wales"), ("Didcot Railway Centre", 51.6131, -1.2464, "legacy"),
 ("Shipton-on-Cherwell", 51.8442, -1.3008, "accidents"), ("Norton Fitzwarren", 51.0233, -3.1494, "accidents")]
meta = {
 "id": ID, "title": "Great Western Railway",
 "shortDesc": "Brunel’s broad-gauge railway, London to the West, 1835–1947",
 "kicker": "Railway History · London, the West Country and Wales",
 "blurb": "Founded by Bristol merchants and engineered by Brunel, the GWR built a fast broad-gauge route to the West, lost the gauge war, and became the only “Big Four” company to keep its name until nationalisation in 1948.",
 "region": "United Kingdom", "era": "1833–1948", "kind": "Company history",
 "tags": ["england", "wales", "great western railway", "gwr", "brunel", "broad gauge", "gauge war", "swindon", "box tunnel", "gooch", "churchward", "collett", "cornish riviera", "1835", "1948"],
 "categories": ["Great Western Railway", "Pre-grouping British railway companies", "Railway companies established in 1835", "Railway companies disestablished in 1948", "Isambard Kingdom Brunel", "Broad gauge railways", "Rail transport in England", "Rail transport in Wales"],
 "coords": {"lat": 51.4492, "lon": -2.5811},
 "places": [{"name": n, "lat": la, "lon": lo, "section": s} for n, la, lo, s in places],
 "leadImage": {"file": "lead.svg",
   "caption": "The Great Western Railway’s principal routes: London to Bristol (1838–41), the West of England and Cornwall (1844–67), South Wales and the Midlands. Schematic, drawn through approximate station positions.",
   "alt": "Schematic map of the Great Western Railway: a main line from Paddington through Reading, Swindon and Box Tunnel to Bristol, a line west through Exeter and Saltash to Penzance, a line to Cardiff and Swansea through the Severn Tunnel, and a line from Didcot to Oxford and Birmingham."},
 "related": ["cornwall-first-railways", "plymouth-railways", "light-railways-england", "liverpool-manchester"],
 "see_also": [
  {"id": "cornwall-first-railways", "title": "Cornwall’s first railways", "note": "the mining lines the Cornwall Railway later joined"},
  {"id": "plymouth-railways", "title": "Plymouth railways", "note": "the broad-gauge terminus beyond Saltash"},
  {"id": "liverpool-manchester", "title": "Liverpool and Manchester Railway", "note": "the line that inspired the Bristol promoters"},
  {"id": "stockton-darlington", "title": "Stockton and Darlington Railway", "note": "the standard-gauge pattern the GWR defied"}],
 "ambox": [],
 "infobox": {"title": "Great Western Railway", "sub": "Britain’s West of England, Welsh and Midlands railway",
  "rows": [["Locale", "London, the West Country, South Wales, the West Midlands"], ["Founded", "1833; Act of 31 August 1835"], ["Opened", "4 June 1838 (Paddington to Maidenhead)"],
           ["Ended", "31 December 1947 (nationalised 1 January 1948)"], ["Headquarters", "Paddington, London"], ["Works", "Swindon (1843–1986)"],
           ["Gauge", "7 ft 0¼ in broad until 1892; 4 ft 8½ in standard"], ["Engineer", "Isambard Kingdom Brunel"],
           ["Route miles", "3,005 (1921); about 3,800 (1923–47)"], ["Successor", "British Railways Western Region"]]},
 "events": [
  {"date": "1833-03-07", "text": "Isambard Kingdom Brunel is appointed engineer of the Great Western Railway."},
  {"date": "1835-08-31", "text": "The Great Western Railway Act receives Royal Assent."},
  {"date": "1838-06-04", "text": "The Great Western Railway opens its first public section, from Paddington to Maidenhead."},
  {"date": "1841-06-30", "text": "Box Tunnel opens, completing the Great Western Railway from London to Bristol."},
  {"date": "1843-01-02", "text": "Swindon Works opens on the Great Western Railway."},
  {"date": "1846-08-18", "text": "The Gauge Act limits Brunel’s broad gauge to the West of England and South Wales."},
  {"date": "1847-09-13", "text": "Atmospheric trains begin on the South Devon Railway between Exeter and Teignmouth."},
  {"date": "1859-05-02", "text": "Prince Albert opens the Royal Albert Bridge at Saltash."},
  {"date": "1886-12-01", "text": "The Severn Tunnel opens to passenger trains on the Great Western Railway."},
  {"date": "1892-05-23", "text": "Standard-gauge trains replace the last broad-gauge trains on the Great Western Railway."},
  {"date": "1904-07-01", "text": "The Cornish Riviera Express begins running on the Great Western Railway."},
  {"date": "1923-01-01", "text": "The Grouping merges the Welsh railways into the Great Western Railway, which keeps its name."},
  {"date": "1932-06-06", "text": "The Cheltenham Flyer sets a world record start-to-stop railway speed."},
  {"date": "1948-01-01", "text": "The Great Western Railway is nationalised and becomes British Railways Western Region."}],
 "facts": ["the Great Western Railway changed the gauge of its entire line to Penzance over one weekend in May 1892?",
           "Brunel’s Maidenhead Railway Bridge had the flattest, widest brick arches ever built when it opened in 1839?",
           "the GWR was the only one of Britain’s “Big Four” railways to keep its original name after the 1923 Grouping?",
           "the most numerous GWR locomotive class was the humble 5700 pannier tank, with 863 built?"],
 "footer": "Figures are quoted from the sources listed; derived values are marked where they appear."}
write(ID, meta, body, tables, figures, refs, lead)
print('ok')
