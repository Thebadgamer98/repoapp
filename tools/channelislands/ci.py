# ONE-SHOT (2026-12-11): first draft of the Channel Islands railways article. After the first run content/<id>/ is
# edited by hand; re-running overwrites it, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content/channel-islands-railways is the source of truth (REGEN=1 to override)")
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import *
ID = 'channel-islands-railways'

# ---------- coordinates (approximate; maps are schematic) ----------
C = dict(
 weighbridge=(49.1830,-2.1105), firsttower=(49.1850,-2.1240), millbrook=(49.1935,-2.1400), beaumont=(49.1985,-2.1570),
 lahaule=(49.1925,-2.1640), staubin=(49.1874,-2.1704), pontmarquet=(49.1860,-2.1930), donbridge=(49.1840,-2.2090),
 lamoye=(49.1810,-2.2330), corbiere=(49.1799,-2.2501), ronez=(49.2500,-2.1650), snowhill=(49.18298,-2.10355),
 greve=(49.1745,-2.0905), pontac=(49.1665,-2.0560), larocque=(49.1635,-2.0345), fauvic=(49.1745,-2.0330),
 grouville=(49.1880,-2.0440), gorey=(49.1999,-2.0213), goreypier=(49.1996,-2.0150), stcath=(49.2160,-2.0090),
 spp=(49.4575,-2.5340), bouet=(49.4650,-2.5330), mid=(49.4730,-2.5280), stsamp=(49.4800,-2.5200),
 vale=(49.4930,-2.5330), lancresse=(49.4980,-2.5500), lislet=(49.4880,-2.5720), leree=(49.4730,-2.6190),
 sausmarez=(49.4356,-2.5472), brayeroad=(49.7220,-2.2000), mannez=(49.7270,-2.1670), braye=(49.7248,-2.2065),
 hermharbour=(49.4695,-2.4505), rosaire=(49.4640,-2.4520), portgorey=(49.4195,-2.3600), sark=(49.4330,-2.3600))

def fig_map(n, title, cap, lines, towns, key, note, size=330, vs=1.0, m=48, alt='', kpos='tl', kw=200, shift=(0,0)):
    s = mkmap(lines, towns, key, note, kw=kw, kpos=kpos, size=size, m=m, vs=vs, shift=shift).replace('__ALT__', alt)
    s = s.replace('class="lead-svg"', 'class="fig-map"')
    return f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>{s}</figure>'

# ---------- lead map: the whole archipelago ----------
lead_lines = [
 ([C['weighbridge'], C['staubin'], C['lamoye'], C['corbiere']], 'sm-closed lead-thick', 'Jersey Railway, 1870-1936'),
 ([C['snowhill'], C['pontac'], C['larocque'], C['grouville'], C['goreypier']], 'sm-closed lead-thick', 'Jersey Eastern Railway, 1873-1929'),
 ([C['spp'], C['mid'], C['stsamp']], 'sm-closed lead-thick', 'Guernsey tramway, 1879-1934'),
 ([C['brayeroad'], C['mannez']], 'sm-built lead-thick', 'Alderney Railway, open since 1847'),
 ([C['portgorey'], (49.4215,-2.3680)], 'sm-prop lead-thick', 'Little Sark mine railway, 1835-47'),
]
lead_towns = [('Jersey',49.215,-2.13,'start',True,-36),('Guernsey',49.47,-2.58,'end',True,-26),('Alderney',49.72,-2.2,'start',True,-14),
              ('Sark',*C['sark'],'start',False,10),('Herm',*C['hermharbour'],'start',False,-8)]
lead = mkmap(lead_lines, lead_towns,
  [('sm-closed lead-thick','Closed passenger line'),('sm-built lead-thick','Alderney Railway (open)'),('sm-prop lead-thick','Mine railway, Sark')],
  'Schematic · Channel Islands lines', kw=200, kpos='bl', size=330, m=48, vs=1.5, shift=(0,0))

# ---------- Jersey map ----------
jersey_lines = [
 ([C['weighbridge'], C['firsttower'], C['millbrook'], C['beaumont'], C['lahaule'], C['staubin'], C['pontmarquet'], C['donbridge'], C['lamoye'], C['corbiere']],
  'sm-closed lead-thick', 'Jersey Railway, St Helier to La Corbière'),
 ([C['snowhill'], C['greve'], C['pontac'], C['larocque'], C['fauvic'], C['grouville'], C['gorey'], C['goreypier']],
  'sm-built', 'Jersey Eastern Railway, Snow Hill to Gorey Pier'),
 ([C['pontmarquet'], (49.2150,-2.1900), C['ronez']], 'sm-new', 'German metre-gauge branch to Ronez'),
 ([C['gorey'], C['stcath']], 'sm-prop', 'Authorised extension to St Catherine’s Bay, never built'),
]
jersey_towns = [('St Helier',*C['weighbridge'],'start',True,6),('St Aubin',*C['staubin'],'end',True,10),('La Corbière',*C['corbiere'],'end',True,10),
 ('Snow Hill',*C['snowhill'],'start',False,-8),('Gorey',*C['gorey'],'start',True,-4),('Grouville',*C['grouville'],'end',False,0),
 ('Pontac',*C['pontac'],'start',False,6),('Ronez Quarry',*C['ronez'],'start',True,0),('Pont Marquet',*C['pontmarquet'],'start',False,-4),
 ('St Catherine’s Bay',*C['stcath'],'end',False,-6)]
fig_jersey = fig_map(1, 'Jersey’s railways', 'The western line follows St Aubin’s Bay and climbs to La Moye; the eastern line hugs the south-east coast to Gorey. Occupation-era branches are drawn on the same corridors. Schematic.',
 jersey_lines, jersey_towns, [('sm-closed lead-thick','Jersey Railway, 1870–1936'),('sm-built','Jersey Eastern Railway, 1873–1929'),('sm-new','Occupation branch to Ronez'),('sm-prop','Gorey–St Catherine’s, unbuilt')],
 'Schematic · stations approximate', size=330, vs=1.3, m=60, kpos='tl', kw=225, shift=(10,52),
 alt='Schematic map of Jersey. A heavy line runs west from St Helier along St Aubin’s Bay to St Aubin and on to La Corbière; a second line runs east from Snow Hill to Gorey; a short branch runs north from Pont Marquet to Ronez Quarry.')

# ---------- Guernsey map ----------
gsy_lines = [
 ([C['spp'], C['bouet'], C['mid'], C['stsamp']], 'sm-closed lead-thick', 'Guernsey steam and electric tramway, 1879-1934'),
 ([C['spp'], C['bouet'], C['mid'], C['stsamp'], C['vale'], C['lancresse'], C['lislet'], C['leree']], 'sm-new', 'German 900 mm line, 1941-42'),
]
gsy_towns = [('St Peter Port',*C['spp'],'start',True,6),('St Sampson’s',*C['stsamp'],'end',True,-2),('L’Ancresse',*C['lancresse'],'start',False,-8),
 ('L’Islet',*C['lislet'],'end',False,6),('L’Erée',*C['leree'],'end',True,0),('Vale',*C['vale'],'start',False,-4)]
fig_gsy = fig_map(2, 'Guernsey’s tramway and the Occupation line', 'The tramway ran three miles along the east shore; the German line of 1941–42 followed it and then turned west to L’Erée. Schematic.',
 gsy_lines, gsy_towns, [('sm-closed lead-thick','Tramway, 1879–1934'),('sm-new','German 900 mm line, 1941–45')],
 'Schematic · alignment approximate', size=330, vs=1.45, m=64, kpos='tl', kw=200, shift=(-10,18),
 alt='Schematic map of northern Guernsey. A heavy line runs north from St Peter Port to St Sampson’s along the east coast; a second line continues from St Sampson’s through Vale and L’Ancresse and then south-west to L’Erée on the west coast.')

# ---------- Alderney map ----------
ald_lines = [
 ([C['brayeroad'], (49.7240,-2.1930), (49.7255,-2.1800), C['mannez']], 'sm-built lead-thick', 'Alderney Railway, Braye Road to Mannez Quarry'),
 ([C['braye'], C['brayeroad']], 'sm-closed', 'Line towards Braye Harbour and the breakwater (stone traffic, 1847-1970s)'),
]
ald_towns = [('Braye Road',*C['brayeroad'],'start',True,8),('Mannez Quarry',*C['mannez'],'end',True,-6),('Braye Harbour',*C['braye'],'end',False,8)]
fig_ald = fig_map(4, 'The Alderney Railway', 'The line carried quarry stone from the east of the island to Braye Harbour; today’s trains run between Braye Road and Mannez Quarry. Schematic.',
 ald_lines, ald_towns, [('sm-built lead-thick','Operating section today'),('sm-closed','Former harbour end of the line')],
 'Schematic · alignment approximate', size=330, vs=1.4, m=70, kpos='bl', kw=215, shift=(14,0),
 alt='Schematic map of the north coast of Alderney. A heavy line runs east from Braye Road to Mannez Quarry; a thinner line continues west to Braye Harbour.')

# ---------- tables ----------
tables = {}
tables['t1'] = tbl(['Date','Event','Island'], [
 ['1847','The Government’s railway opens on Alderney to haul stone for the Admiralty breakwater.{{r:4,6}}','Alderney'],
 ['25 Oct 1870','The Jersey Railway opens between St Helier and St Aubin.{{r:1}}','Jersey'],
 ['6 Aug 1873','The Jersey Eastern Railway opens from St Helier towards Gorey.{{r:2}}','Jersey'],
 ['6 Jun 1879','The Guernsey Steam Tramway opens between St Peter Port and St Sampson’s.{{r:3}}','Guernsey'],
 ['15 Mar 1884','The Jersey Railway reopens as a 3 ft 6 in line and is extended westwards.{{r:1}}','Jersey'],
 ['20 Feb 1892','The Guernsey line is electrified.{{r:3}}','Guernsey'],
 ['1899','The Jersey Railway reaches La Corbière Pavilion.{{r:1}}','Jersey'],
 ['1923','Steam railcars and rival motor buses both appear on Jersey.{{r:1,2}}','Jersey'],
 ['1925','Peak year on the Jersey Railway: almost 1.1 million passengers.{{r:1}}','Jersey'],
 ['21 Jun 1929','The Jersey Eastern Railway closes.{{r:2}}','Jersey'],
 ['9 Jun 1934','The last Guernsey tram runs.{{r:3}}','Guernsey'],
 ['Oct 1936','A fire at St Aubin destroys the station roof and 16 carriages; the Jersey Railway does not reopen.{{r:1}}','Jersey'],
 ['1 Apr 1937','The States of Jersey buy the Jersey Railway’s route for £25,000.{{r:1}}','Jersey'],
 ['1940–45','German forces build and run military light railways on Jersey, Guernsey and Alderney.{{r:5,7}}','All three'],
 ['1947–49','Alderney’s line is restored to standard gauge.{{r:4}}','Alderney'],
 ['1980','Volunteers begin passenger services on the Alderney Railway.{{r:4}}','Alderney'],
], left=(0,1,2))

tables['t2'] = tbl(['Line','Island','Gauge','Length','Traction','Opened','Closed'], [
 ['Alderney Railway','Alderney','1,435 mm','2 mi open; 2½–3 mi historic','Horse, steam, diesel','1847','Open'],
 ['Jersey Railway','Jersey','1,435 mm to 1884, then 1,067 mm','3¾ mi, later 7¾ mi','Steam; railcars from 1923','1870','1936'],
 ['Jersey Eastern Railway','Jersey','1,435 mm','6⅜–6¾ mi','Steam; railcars from 1927','1873','1929'],
 ['Guernsey Steam Tramway / Guernsey Railway','Guernsey','1,435 mm','3 mi','Steam, then 500 V DC from 1892','1879','1934'],
 ['German Occupation lines','Jersey, Guernsey, Alderney','1,000, 900 and 600 mm','—','Steam and Feldbahn diesel','1940–42','1945'],
 ['Sausmarez Manor and Alderney miniature railways','Guernsey, Alderney','184 mm (7¼ in)','Quarter-mile loop (Guernsey)','Petrol-hydraulic and others','1985 (Guernsey)','Open'],
], left=(0,1,2,3,4))

tables['t3'] = tbl(['No. / name','Builder, year','Type','Notes'], [
 ['<i>Haro Haro</i>, <i>Duke of Normandy</i>','Sharp Stewart, 1870','2-4-0T, standard gauge','Withdrawn when the line was regauged in 1884; later used on the Manchester Ship Canal works.{{r:1}}'],
 ['<i>North Western</i>','Sharp Stewart, 1872','2-4-0T, standard gauge','Sold to the Jersey Eastern Railway in 1878; left Jersey for a Scottish quarry in 1898.{{r:1,2}}'],
 ['1 <i>St. Heliers</i>','Manning Wardle, 1884','2-4-0T','Reboilered 1910; scrapped in Jersey; nameplates at the National Railway Museum.{{r:1}}'],
 ['2 <i>St. Aubins</i>','Manning Wardle, 1884','2-4-0T','Reboilered 1909; scrapped in Jersey.{{r:1}}'],
 ['3 <i>Corbiere</i>','W. G. Bagnall, 1893','2-4-0T','Reboilered 1907; scrapped in Jersey.{{r:1}}'],
 ['4 <i>St. Brelades</i>','W. G. Bagnall, 1896','2-4-0T','Reboilered 1912; offered to the National Railway Museum in 1937; chimney and nameplates survive there.{{r:1}}'],
 ['5 <i>La Moye</i>','Andrew Barclay, 1907','2-4-0T','Little used after 1918; sold in 1928 to a South African power company; withdrawn 1992 and now on the New Cape Central Railway.{{r:1}}'],
 ['<i>Pioneer No. 1</i>, <i>Pioneer No. 2</i>, <i>La Moye</i> (the “Wembley Car”)','Sentinel-Cammell, 1923–25','Steam railcars, 56 seats','The first of their kind built by Sentinel-Cammell; <i>La Moye</i> was shown at the 1925 Wembley exhibition.{{r:1}}'],
 ['<i>Normandy</i>','Sentinel, 1925','Steam railcar','Bought from the Eastern Railway in 1930 and regauged; used to lift the track after closure.{{r:1}}'],
], left=(0,1,2,3))

tables['t4'] = tbl(['Date','Figure','Notes'], [
 ['1872','Share capital £40,000, in 8,000 shares of £5','Nominal capital reported at the time of promotion; loans and debentures are not recorded.{{r:15}}'],
 ['1877','Traffic receipts £4,860; no ordinary dividend','About £760 per route-mile on 6⅜ miles.{{r:13}}'],
 ['1884','First ordinary dividend declared','{{r:13}}'],
 ['c. 1900–1914','Ordinary dividend of 4% paid regularly','{{r:13}}'],
 ['1926','Net loss of £853; dividend paid from reserves','The year after the Jersey Railway’s peak, with buses in their fourth season.{{r:13}}'],
 ['1929','Company ceases operation on 21 June','Placed in liquidation soon afterwards; one account dates the liquidation to 1932.{{r:2,13}}'],
], left=(0,1,2))

# Guernsey statistics
G = {1880:(319033, 2071), 1885:(416970, 2941), 1912:(914222, None), 1922:(1276913, None), 1932:(783647, None)}
cm = {1912:143272, 1922:150924, 1932:163479}
def per_cm(y): return G[y][0] / cm[y]
tables['t5'] = tbl(['Year','Passengers','Revenue','Car-miles','Passengers per car-mile','Notes'], [
 ['Week ending 23 Aug 1879','6,780','£67 1s 10d','—','—','Revenue per passenger about 2.4d; only one engine for the first four weeks.{{r:3}}'],
 ['1880','319,033','£2,071','—','—','About 1.6d per passenger.{{r:3}}'],
 ['1885','416,970','£2,941','—','—','Up 31% in passengers and 42% in revenue on 1880; about 1.7d per passenger.{{r:3}}'],
 ['Q4 1893','—','—','51,520 (8 cars × 70 mi × 92 days)','7 (reported average)','Operating cost 5.791d per car-mile; 8 lb of coal per car-mile; about £1,243 for the quarter.{{r:3}}'],
 ['1912','914,222','—','143,272',f'{per_cm(1912):.1f}','{{r:3}}'],
 ['1922','1,276,913','—','150,924',f'{per_cm(1922):.1f}','Peak year in the published series.{{r:3}}'],
 ['1932','783,647','—','163,479',f'{per_cm(1932):.1f}','Down 39% on 1922 while car-miles rose 8%.{{r:3}}'],
], left=(0,5))

tables['t6'] = tbl(['Period','Owner or user','Traffic and motive power'], [
 ['1847–1854','The Government','Stone for the Braye breakwater; first locomotives arrive in 1847 and horses are also used.{{r:4,6}}'],
 ['1854–1923','Admiralty','Breakwater stone; small tank engines (the Hunslet <i>No. 1</i> arrived in 1893 and the Peckett <i>No. 2</i> in 1904).{{r:4}}'],
 ['1923–1940','Channel Islands Granite Co. Ltd','Crushed granite and roadstone for export; the Manning Wardle <i>Nitro</i> joins <i>No. 2</i>.{{r:4}}'],
 ['1940–1945','German occupation','Part of the line lifted and relaid to a narrower gauge; two Feldbahn diesels; the British engines are taken to Cherbourg.{{r:4,7}}'],
 ['1945–1970s','Home Office, later the Department of the Environment','Standard gauge restored 1947–49; Sentinel <i>Molly</i> (1947–58), then diesel traction, for breakwater maintenance.{{r:4}}'],
 ['1980–present','Alderney Railway Co. Ltd (volunteers)','Passenger trains behind Vulcan Drewry <i>Elizabeth</i> (D100, bought 1985) and former London Underground cars.{{r:4}}'],
], left=(0,1,2))

tables['t7'] = tbl(['Line','Island','Period','Traffic','Gauge and traction'], [
 ['Harbour-works tramway, St Peter Port','Guernsey','From about 1825','Stone for the harbour and breakwater','Horse-drawn; gauge not recorded{{r:10}}'],
 ['Herm quarry tramways and harbour crane','Herm','1820s to the 1880s','Dressed granite for export','Gauge and traction not recorded{{r:8,19}}'],
 ['Little Sark mine railway','Sark','1835–1847','Silver ore and stores between the shafts and Port Gorey','Narrow gauge; haulage not recorded{{r:18}}'],
 ['Ronez Quarry and St Helier harbour lines','Jersey','From the 19th century','Granite and port materials','Not recorded{{r:17}}'],
 ['Sausmarez Manor Miniature Railway','Guernsey','1985–','Visitors; quarter-mile woodland loop','184 mm; petrol-hydraulic <i>Remus</i> (1989){{r:5}}'],
 ['Alderney miniature railway','Alderney','Summer seasons','Visitors','184 mm{{r:5}}'],
], left=(0,1,2,3,4))

tables['t8'] = tbl(['Island','Gauge','Route and notes'], [
 ['Jersey','1,000 mm','St Helier to La Corbière on the old Jersey Railway formation, bypassing the Weighbridge terminus to reach the docks; branch from Pont Marquet to Ronez Quarry. First line opened in July 1942.{{r:1,7}}'],
 ['Jersey','600 mm','Lines along the west coast and east from St Helier towards Gorey, following the old Eastern Railway corridor.{{r:1,7}}'],
 ['Guernsey','900 mm, with 600 mm spurs','St Peter Port to L’Erée by St Sampson’s and L’Ancresse, with sidings at L’Islet; built 1941–42 to supply coastal fortifications such as Fort Hommet.{{r:5}}'],
 ['Alderney','Reported as 600, 900 or 1,000 mm','Part of the standard-gauge quarry line relaid and worked by two Feldbahn 0-4-0 diesels.{{r:4,5,7}}'],
 ['Herm, Sark','—','No Occupation railways are recorded.{{r:8}}'],
], left=(0,1,2))

jr_pax = 1_100_000; jr_len = 7.75; g22 = G[1922][0]; g12 = G[1912][0]; g32 = G[1932][0]
tables['t9'] = tbl(['Measure','Jersey Railway','Jersey Eastern','Guernsey','Alderney'], [
 ['Route length','7¾ mi (3¾ mi to 1884)','6⅜–6¾ mi','3 mi','2 mi open'],
 ['Peak annual passengers','Almost 1.1 million (1925)','Not recorded','1.28 million (1922)','—'],
 ['Passengers per route-mile at peak',f'{jr_pax/jr_len:,.0f}','—',f'{g22/3:,.0f}','—'],
 ['Capital or construction cost','Not recorded; route sold for £25,000 in 1937','£40,000 nominal share capital (1872)','Contract a little over £4,000 per mile','Government-funded'],
 ['Capital per route-mile','£3,226 (1937 sale price)',f'£{40000/6.75:,.0f}','£4,000+','—'],
 ['Fares quoted','Not recorded','Return to Gorey: 9d first, 6d second','Fares: 3d first, 2d second (1879)','—'],
 ['Main reason for closure','Motor buses; 1936 fire','Motor buses; losses','Motor buses; costs of 9d against 5½d per mile','Still open'],
], left=(0,1,2,3,4))

# ---------- figures ----------
figures = {}
figures['fig1'] = fig_jersey
figures['map2'] = fig_gsy
figures['map3'] = fig_ald
figures['fig3'] = cols(3, 'Passengers on the Guernsey line', 'Thousands of passengers a year. The 1922 total is the highest in the published series; by 1932 traffic was a third below it.',
 [('1880', G[1880][0]/1000, '319'), ('1885', G[1885][0]/1000, '417'), ('1912', G[1912][0]/1000, '914'), ('1922', G[1922][0]/1000, '1,277'), ('1932', G[1932][0]/1000, '784')],
 'Reference 3. Figures as published; no series exists for the years between.')
figures['fig5'] = bars(5, 'Operating cost per mile', 'Pence per car-mile. The 1893 figure is for the new electric line; the 1930s figures come from the investigation that preceded closure.',
 [('Electric tram, 1893', 5.791, '5.8d'), ('Tram, early 1930s', 9, '9d'), ('Motor bus, early 1930s', 5.5, '5½d')],
 'Reference 3. A bus cost 3½d less per mile than a tram, 39% of the tram’s cost.')
figures['fig6'] = bars(6, 'Passengers per route-mile at the peak', 'Thousand passengers a year divided by route length. The short Guernsey line carried three times the density of the Jersey Railway.',
 [('Guernsey, 1922', round(g22/3000), f'{g22/3000:,.0f}k'), ('Guernsey, 1912', round(g12/3000), f'{g12/3000:,.0f}k'), ('Guernsey, 1932', round(g32/3000), f'{g32/3000:,.0f}k'), ('Jersey Railway, 1925', round(jr_pax/jr_len/1000), f'{jr_pax/jr_len/1000:,.0f}k')],
 'Derived from references 1 and 3. The Jersey figure uses 7¾ miles and is approximate.')
figures['fig7'] = bars(7, 'Years in service', 'Approximate years between opening and closure; the Alderney Railway is counted to 2026.',
 [('Alderney Railway', 179, '179+'), ('Jersey Railway', 66, '66'), ('Jersey Eastern', 56, '56'), ('Guernsey tramway', 55, '55'), ('Little Sark mine line', 12, '≤12'), ('Occupation lines', 5, '≈5')],
 'Dates from the tables above; the Sark and Occupation figures are upper bounds.')

# ---------- body ----------
body = '''<p>The <b>railways of the Channel Islands</b> were a small, scattered group of lines on four islands. Three of them carried the public: the Jersey Railway (1870–1936), the Jersey Eastern Railway (1873–1929) and the Guernsey tramway (1879–1934). A fourth, the Alderney Railway, was built in 1847 to carry stone for the Admiralty’s breakwater and is the only line still running.{{r:1,2,3,4}} Around them were harbour tramways, quarry and mine lines on Herm and Sark, and the military light railways laid during the German occupation of 1940–45.{{r:5,7,8}}</p>
<p>None of them was long. The longest, the Jersey Railway, was under eight miles, and every company was working in an island market of a few tens of thousands of people, with the bulk of its income from the summer visitor and the commuter into the island’s one town.{{r:1,2,3}} That economic fact shaped everything that followed: high fixed costs spread over short routes, repeated reconstructions, and defeat by the motor bus within a decade or two of its arrival.{{r:3,14}}</p>
{{table:t1}}

<h2>Economic geography</h2>
<p>The islands’ railways served four distinct purposes. In Jersey and Guernsey they were seaside commuter and excursion lines radiating from St Helier and St Peter Port. On Alderney, Herm and Sark they were quarry and mine lines. In the 1840s the British Government used a railway to build a naval harbour. In 1940–45 an occupying army used light railways to build fortifications.{{r:1,3,4,7,8}}</p>
<p>The ground dictated the routes. Both Jersey lines left St Helier along flat coastal plains, one west round St Aubin’s Bay and the other east to Gorey, and only the western line climbed, rising 200 feet in a mile and a half at up to 1 in 30 from St Aubin to the La Moye plateau, where the stone quarries lay.{{r:1,2}} Guernsey’s tramway stayed on the flat east shore for three miles between St Peter Port and the harbour town of St Sampson’s, where there were then extensive granite quarries, and made no attempt on the higher southern parishes.{{r:3,5}}</p>
<p>Although early potatoes and glasshouse tomatoes were already important to the islands’ export trade, no tonnage figures for them appear in the published railway histories, and the passenger lines were not conceived as freight carriers. Farms away from the coast could cart produce straight to the harbours, so the railways depended on passengers, with granite as the main freight on Alderney, at La Moye, Herm and Sark, and on the Occupation lines.{{r:1,2,8,10}}</p>

<h2>Law and governance</h2>
<p>The Channel Islands are Crown Dependencies, not part of the United Kingdom, and are made up of two bailiwicks, Jersey and Guernsey (which includes Alderney, Sark, Herm, Jethou and Lihou). Railway promoters therefore needed the approval of the island legislature, the States, and an Order in Council, and not an Act of Parliament; no published series of Board of Trade railway returns covering the islands has been found, which is one reason that revenue and traffic figures survive only patchily.{{r:5,10}}</p>
<p>In Jersey the process required a <i>Loi</i>, a law passed by the States and confirmed by the Crown. The States passed the first railway law in 1864 and approved the Eastern line on 16 March 1871, with confirmation by Order in Council on 19 March 1872.{{r:1,2}} The first scheme ran into the old Norman procedure of the <i>clameur de haro</i>, by which a landowner could halt work simply by raising the cry. Article 54 of the Eastern law, one of its 68 articles, therefore barred the <i>clameur</i> and sent compensation disputes to the Royal Court without stopping construction.{{r:2}}</p>
<p>In Guernsey the tramway was a concession. The States granted it on 2 May 1877 and the Crown confirmed it by Order in Council on 13 August 1877; the company was registered in London on 29 May 1878. A Board of Trade inspector, Major General Hutchinson, examined the line before it opened in 1879 and allowed it to run subject to two conditions about speed and watchmen on the early sections.{{r:3}} On Alderney the railway was a Government work from the start, held by successive departments rather than by a company.{{r:4}}</p>
<p>Road transport was regulated later, and more loosely. In Jersey, before the Motor Traffic Law, a simple licence to ply for hire allowed a bus to run anywhere, and fare wars followed; the law introduced route licences, annual fitness certificates and a fee per seat.{{r:14}}</p>

<h2>Jersey Railway</h2>
<p>The Jersey Railway was the island’s first public railway. It was a standard-gauge line of about 3¾ miles from St Helier to St Aubin, opened on 25 October 1870.{{r:1}} The company declared bankruptcy in 1874 and the railway passed through a succession of proprietors until 1883.{{r:1}}</p>
{{image:jr_staubin}}
<h3>The western extension</h3>
<p>A La Moye granite-quarry owner had meanwhile won a States law in June 1871 for a narrow-gauge line linking his quarry with St Aubin. The St Aubin and La Moye Railway began work on 11 August 1873, near General Don’s Farm, but in 1874 the States refused it an extension of time, the work stopped and 150 men lost their jobs. Construction trains ran between La Moye and Pont Marquet, but the company was bankrupt in 1878 before it opened.{{r:1}}</p>
<p>In 1883 the two undertakings were merged as the Jersey Railways Company Limited. The St Helier–St Aubin line was relaid to 3 ft 6 in gauge and reopened on 15 March 1884, at first as two separate sections until they were joined at St Aubin; the first through train ran on 31 August 1884.{{r:1}} The company entered voluntary liquidation in 1895 and in 1896 a new company, the Jersey Railways and Tramways Company Ltd, took over its assets. The last extension, to La Corbière Pavilion, opened in 1899.{{r:1}}</p>
{{figure:fig1}}
<h3>Route and stations</h3>
<p>The line was single throughout, with passing places at the termini, Millbrook, St Aubin and Don Bridge. From the Weighbridge terminus in St Helier, with its glass-roofed train shed, workshops and engine shed, it ran along the seafront between the beach and Victoria Avenue; Millbrook station was rebuilt on a new site in 1912 to make room for the extension of the promenade. West of St Aubin the line turned inland through a rock-lined tunnel and climbed past Don Bridge to the plateau before falling to the granite station at La Corbière above the lighthouse.{{r:1,13}} Because the workshops could undertake heavy repairs and even build carriages, the company was largely self-sufficient on the island.{{r:1}}</p>
{{table:t3}}
{{image:jr_loco4}}
<h3>Traffic, railcars and the peak</h3>
<p>The Jersey Railway was not a sleepy narrow-gauge line. In 1922 the company decided to introduce railcars to cut operating costs, and in 1923 Sentinel-Cammell steam railcars, seating 56 and driveable from either end, were tried on the line. They revived its fortunes, and 1925 was the best year for both traffic and profit, with 32 trains each way a day and almost 1.1 million passengers carried.{{r:1}} That was about 142,000 passengers for every route-mile. Revenue, wage and freight series have not survived in published sources, and neither have fares.{{r:1,9}}</p>
<h3>Decline and closure</h3>
<p>The railway was successful up to the First World War and carried on through it, but by 1917 traffic had fallen significantly.{{r:1}} The recovery of the 1920s was ended by the bus. By 1928 competition from buses and private cars was a threat and the decline was rapid; the winter service was withdrawn by 1932. In October 1936 a fire destroyed the roof of St Aubin station and 16 carriages. The line did not reopen for the 1937 season, the remaining locomotives and railcars were scrapped, and on 1 April 1937 the States bought the route from St Helier to La Corbière for £25,000, or about £3,200 a route-mile.{{r:1}} The rails were lifted and the smaller stations demolished.</p>

<h2>Jersey Eastern Railway</h2>
<p>The Eastern Railway was a standard-gauge line of between 6⅜ and 6¾ miles from St Helier to Gorey, opened on 6 August 1873 and closed on 21 June 1929.{{r:2,11,13}} Its chairman, Edward Mourant, had the first turf cut by his wife at a private ceremony on 17 September 1872, and the line opened with a train of six carriages taking members of the States and their wives to Grouville in 15 minutes.{{r:2}}</p>
<p>It had a more difficult start than the western line. To reach Snow Hill, the St Helier terminus below Fort Regent, the builders had to cut a deep rock trench, and the line reached Snow Hill only on 6 May 1874, after trains had begun from a temporary terminus near Green Street.{{r:13}} It was extended to Gorey Pier, with a ceremonial opening on 25 May 1891, to meet the steamers that ran from Gorey to Carteret in Normandy.{{r:2,13}} A half-mile seawall extension made the pier the starting point for the through route to Paris by way of Carteret.{{r:13}}</p>
{{image:jer_gorey}}
<h3>Finance</h3>
<p>The Eastern Railway was thinly capitalised and, by Jersey standards, steadily profitable. Contemporary press reports gave its initial capital as £40,000 in £5 shares, which is about £5,900 a route-mile on its 6¾ miles, though the true cost of the Fort Regent cutting and any loans are not recorded.{{r:15}} Later accounts record no ordinary dividend in 1877, a first dividend in 1884 and a regular 4% into the twentieth century, until postwar competition from buses brought a loss of £853 in 1926.{{r:13}}</p>
{{table:t4}}
<p>A return to Gorey, just over six miles each way, cost 9d first class and 6d second, which comes to about three-quarters of a penny and a half-penny a mile.{{r:2}} The company bought two Sentinel steam railcars, <i>Normandy</i> and <i>Brittany</i>, in 1927, and started a feeder bus service in 1926.{{r:2,14}} It was not enough. After talks with the Jersey Railway failed, all rail and bus services stopped on 21 June 1929, and the locomotives and track were sent to Poland for scrap.{{r:2,13}}</p>
<h3>Locomotives</h3>
<p>The line opened with Kitson 0-4-2 tank engines, <i>Caesarea</i> and <i>Calvados</i> (1872), later joined by <i>Mont Orgueil</i> (1886) and <i>Carteret</i> (1898). It also bought the Sharp Stewart 2-4-0T <i>North Western</i> second-hand from the Jersey Railway in 1878.{{r:2}}</p>

<h2>Guernsey Steam Tramway and Guernsey Railway</h2>
{{image:gsy_depot}}
<p>The Guernsey line was a single-track street tramway of about three miles, with passing loops and a steepest gradient of 1 in 32, running from St Peter Port to St Sampson’s. It opened on 6 June 1879 as the Guernsey Steam Tramway, with two Merryweather engines at the start and more to follow.{{r:3}} Its contractor, John Howard, built it for a little over £4,000 a mile.{{r:3}}</p>
{{figure:map2}}
<h3>Steam years</h3>
<p>Service was well received: 2,000 people rode on the first two days, and trains ran hourly between the harbours, taking 18 minutes, with a closed first-class car and an open second-class car at fares of 3d and 2d. Business rose from 319,033 passengers and £2,071 in 1880 to 416,970 and £2,941 in 1885, an increase of 31% in passengers and 42% in revenue.{{r:3}} Receipts per passenger of about 1.6–1.7d show how many travelled second class or for part of the route. By 1885 the company had six steam engines, two by Merryweather and four by Hughes of Loughborough, but it then began losing passengers to horse omnibuses, which were quieter and cleaner. Trams stopped on 22 January 1889 and ran again from 2 December after a reorganisation, with the company re-registered on 22 September 1889 as the Guernsey Railway Company.{{r:3}}</p>
{{table:t5}}
{{figure:fig3}}
<h3>Electrification</h3>
<p>The line was electrified by Siemens and began running electric cars on 20 February 1892; apart from an experimental line in Leeds, it was the first street tramway in the British Isles to take current from an overhead wire.{{r:3}} Power came from a 500-volt supply from the depot at Hougue à la Perre through a 9 mm copper trolley wire. Siemens leased the line until the company took over in October 1893, and in 1893 the company bought out the horse-omnibus competition for £3,000 plus £1,500 in shares. The last steam trams were sold in 1898.{{r:3}} The fleet reached 19 cars, including four bought second-hand from Cardiff Corporation Tramways in 1903.{{r:3}}</p>
<p>For the quarter ending 31 December 1893 the company recorded an average of eight cars a day, each covering 70 miles at 7.2 miles an hour, with an operating cost of 5.791d per car-mile and 7 passengers per car-mile.{{r:3}} Those averages imply about 51,500 car-miles and some 360,000 passengers for the quarter, for operating costs of about £1,243 and well under 1d a passenger. Cars ran every ten minutes on weekdays, an early workmen’s car left St Sampson’s at 6.20 a.m., and on holidays and match days every car and trailer was packed.{{r:3}}</p>
<h3>Peak and decline</h3>
<p>In the First World War 50 of the staff joined up and six were killed. Passengers rose from 914,222 in 1912 to a peak of 1,276,913 in 1922, and over the next decade fell to 783,647.{{r:3}} A financial investigation found that trams cost 9d a mile to run and buses 5½d, and the company had paid no dividend since 1923.{{r:3}} The last tram ran on 9 June 1934, and two days later the track was lifted.{{r:3}} The Guernsey Railway Company went on as a bus operator until 1980, when Guernseybus took over its work.{{r:3,12}}</p>

<h2>Alderney Railway</h2>
{{image:ald_train}}
<p>The Alderney Railway is the oldest railway in the Channel Islands and the only one still running. It was built by the British Government in the 1840s to bring stone from the east of the island to Braye Bay for a breakwater and a ring of forts, and opened in 1847.{{r:4}}</p>
{{figure:map3}}
<h3>The harbour of refuge</h3>
<p>A commission of 1842, prompted by French works at Cherbourg, led in 1845 to approval of two “harbours of refuge”, at St Catherine’s Bay in Jersey and at Alderney. After the railway from the quarry to the harbour had been built and two engines imported, the northern breakwater was started. It was built by Jackson and Bean to the designs of Walker and Burgess between 1847 and September 1864, when work stopped with the arm about 1,500 m long, and the cost had reached £1.6 million.{{r:6}} Thirteen forts, which cost £250,000, were built to defend it, but the changes in warships and the Franco-Prussian War of 1870–71 made the whole scheme obsolete.{{r:6}} Queen Victoria and Prince Albert rode a horse-drawn railway car under a striped canopy on 8 August 1854.{{r:4,6}}</p>
<h3>Operation</h3>
{{table:t6}}
<p>The line was about 2½ to 3 miles long in the stone-carrying years, going out along the breakwater past the forts, through the Braye area and east along the coast to Mannez Quarry and the lighthouse, with a branch to Fort Doyle.{{r:4,16}} It had 65 lb double-headed rail, and the Admiralty ran it until 1923, when it was leased with the quarry to the Channel Islands Granite Company.{{r:4,16}} During the German occupation the British engines <i>No. 2</i> and <i>Nitro</i> were taken, probably to Cherbourg in 1943 or 1944.{{r:4}} The Home Office restored standard gauge in 1947–49 for breakwater repairs, which are still necessary because storms and tides wash away the protecting stonework.{{r:4,6}}</p>
<p>The railway is run by volunteers and operates mainly on summer weekends and bank holidays, between Braye Road and Mannez Quarry, with two miles of operating track.{{r:4}} Its stock includes the Vulcan Drewry diesel <i>Elizabeth</i> and two former London Underground 1959 Stock cars, 1044 and 1045; the Underground cars of 1938 stock bought earlier were badly rusted by salt air and were sent back in 2000.{{r:4}} The Bagnall 0-4-0ST <i>J.T. Daly</i>, built in 1931, ran from 1982 until 1996, when it was sold to the Pallot Heritage Steam Museum on Jersey.{{r:4}} Engine sheds at Mannez were built in 1997 and 2008.{{r:4}}</p>

<h2>Herm, Sark and minor lines</h2>
{{table:t7}}
<h3>Herm</h3>
<p>Herm was an industrial island for much of the nineteenth century. An inn was founded in 1810, and during the Industrial Revolution a harbour, roads, a forge, a brewery, a bakery and a prison were built for the largest population the island had had since prehistory, most of them quarrymen working the new granite quarries.{{r:8}} Colonel John Lindsay held the lease from 1815, for £1,200, and a Herm Granite Company worked the quarries from 1830. Estimates put the workforce at about 400 at the peak, and stone was run to the harbour on tramways and loaded by a railway crane.{{r:8,19}} The quarrying had ended by 1889, when Prince Gebhard Blücher von Wahlstatt took the lease; Bréhon Tower in the Little Russel (1854–56) was built from Herm granite.{{r:8}}</p>
{{image:herm_harbour}}
<h3>Little Sark</h3>
<p>English miners arrived on Sark in 1835 to work silver and lead ore on Little Sark. There were shafts such as Le Pelley’s and Sark’s Hope, an engine house, dressing plant and a smelter at Port Gorey, and a narrow-gauge railway ran from the engine house down to the Port Gorey quayside.{{r:8,18}} The mine was financed on the Seigneur’s credit: in 1844, short of funds, Ernest Le Pelley mortgaged the fief of Sark to a Guernsey privateer, John Allaire, and when the mining company went bankrupt his son had to sell the fief in 1849 for £1,383. The working was closed in 1847, when the ore ran out and pumping costs rose.{{r:8,18}}</p>
{{image:sark_mine}}
<h3>Harbours and miniature lines</h3>
<p>Guernsey’s harbour and breakwater works are reported to have used a horse-drawn tramway as early as about 1825, and some beach-wall tram rails could still be seen on the east coast in 1926.{{r:10}} In Jersey, Ronez Quarry had its own tracks by 1914 and there were industrial lines at St Helier harbour.{{r:17}} The only passenger lines left on Guernsey and Alderney, apart from the Alderney Railway, are miniature railways of 7¼ in gauge: the quarter-mile loop at Sausmarez Manor, opened in 1985, which runs a home-built diesel-outline locomotive, <i>Remus</i>, and a summer line on Alderney.{{r:5}}</p>

<h2>Unbuilt and proposed schemes</h2>
<p>The Eastern Railway’s law of 1871 authorised an extension from Gorey to St Catherine’s Bay in St Martin, which was never started; the north-east of Jersey stayed reliant on roads.{{r:2}} Colonel Lindsay asked the Government on Herm for money to employ convicts on a breakwater of 1¼ miles on the east side of the island, without success.{{r:8,19}} A heritage tramway for Guernsey, using the restored cars, was planned in 2004 but not carried forward, and in 2012 a proposal was made to re-lay about 3½ miles of 2 ft gauge between St Aubin and La Corbière. In 2025 Jersey Western Railway Limited was working to restore the whole line between St Helier and La Corbière.{{r:1,3}}</p>

<h2>Competition from the road</h2>
<p>The islands’ lines lasted as long as there was no cheaper way to carry the same people along the same roads. Horse-drawn omnibuses took traffic from the Guernsey steam tramway in the 1880s, and the Guernsey company’s answer, electrification, then held the line for 40 years.{{r:3}} The motor bus was different. In Jersey the Jersey Motor Transport Company began services all over the island in 1923, with ten Bristol and two Thornycroft single-deckers, and fare wars followed.{{r:2,14}} The two railway companies each tried a response, with steam railcars (1923 on the western line, 1927 on the eastern) and feeder buses (1922 and 1926), but only the western company survived the 1920s.{{r:1,2,14}}</p>
<p>In Guernsey the investigation before closure fixed the gap in unit cost at 3½d a mile, or 39% of the tram’s 9d. A tram cost 9d a mile in the early 1930s, against 5.8d on the new electric line in 1893, and no dividend was paid after 1923.{{r:3}} Traffic fell too: carryings dropped from 1.28 million in 1922 to under 0.8 million in 1932 while car-miles had risen.{{r:3}} The first company to lose was the Jersey Eastern Railway in 1929, then Guernsey’s trams in 1934 and the Jersey Railway after the St Aubin fire in 1936.{{r:1,2,3}}</p>
{{figure:fig5}}

<h2>German Occupation lines</h2>
<p>German forces occupied the islands in 1940 and, from 1941, fortified them as part of the Atlantic Wall. The Organisation Todt, with army construction battalions and a great deal of imported and forced labour, needed crushed granite, cement, steel and ammunition on a very large scale, and built or relaid light railways on three of the islands.{{r:7}}</p>
{{table:t8}}
<p>On Jersey the first line opened in July 1942, in a ceremony that passive resistance by Jersey spectators disrupted.{{r:7}} It followed the closed Jersey Railway, which had been lifted after the sale in 1937, and was used for construction materials and never carried passengers.{{r:1}} Steam and diesel locomotives worked it until 1945, and after the liberation British troops took up the track.{{r:1,7}} On Alderney the Germans took over the existing line, and about 6,000 prisoners passed through four camps run by the Organisation Todt, where more than 700 died.{{r:7}} Guernsey’s line was lifted after the war.{{r:5}} No Occupation railway is recorded on Herm or Sark.{{r:8}}</p>

<h2>Comparing the lines</h2>
<p>Set side by side, the figures show how different the island companies were. Guernsey’s tramway had by far the heaviest traffic for its length, around 425,000 passengers a mile in 1922 against 142,000 for the Jersey Railway in 1925, partly because it ran through a continuous built-up strip between two harbour towns, with a cheap fare and a car every ten minutes.{{r:1,3}} Of the figures that survive, the Eastern Railway’s nominal capital per mile was the highest, and it was the first of the three to close.{{r:2,15}}</p>
{{table:t9}}
{{figure:fig6}}
{{figure:fig7}}
<p>Apart from the Alderney Railway, which never depended on fares, no line lasted longer than about 66 years. Each of them, unlike a mainland railway, had no long-distance coal, grain or mineral traffic to fall back on; once buses took the passengers, nothing remained.{{r:1,2,3}}</p>

<h2>What survives</h2>
<p>Most of the Jersey Railway formation from St Helier to La Corbière can be walked or cycled, as a promenade and rail trail. The 1901 terminus building at the Weighbridge, which housed Jersey Tourism until 2007, still stands beside Liberation station, though the train shed has gone; Millbrook station is now the Old Station Café; the St Aubin station and hotel building is the parish hall of St Brelade, and La Corbière station house was sold to the private sector in 2004 and converted in 2008. The tunnel beyond St Aubin was enlarged in the Second World War as a munitions store.{{r:1}} Locomotive nameplates are in the National Railway Museum in York; <i>La Moye</i> survives intact in South Africa; and a coach body is kept at the Pallot Heritage Steam Museum on Jersey.{{r:1}}</p>
<p>Of the Eastern Railway, the Terminus Hotel at Snow Hill is a listed building, the cobbled approach and platform wall survive in the Snow Hill car park, part of the route near Fauvic is a footpath, and Grouville station and the crossing cottage at Pontorson Lane are private houses.{{r:2,13}} The Guernsey company’s depot at Hougue à la Perre has left remains, and two of the tramcars are preserved in storage.{{r:3}} On Little Sark the Port Gorey smelter and mine buildings stand as ruins.{{r:8,18}}</p>

<h2>Disputed points</h2>
<ol>
<li><b>Jersey Railway length.</b> The final length is given as 7¾ miles by Wikipedia and some railway histories, 8 miles by <i>The Commercial Motor</i> in 1950, and 8½ miles by other sources.{{r:1,14}}</li>
<li><b>First through train.</b> Most accounts date it to 31 August 1884, but one gives 5 August 1885, and it is not clear whether the 1884 terminus was La Moye or La Corbière, since the extension to La Corbière Pavilion opened in 1899.{{r:1,13}}</li>
<li><b>Jersey Eastern Railway.</b> The States’ approval is dated 15, 16 or 31 March 1871 in different accounts; the length is 6⅜ or 6¾ miles; the engine <i>North Western</i> is listed as built in 1870 (works number 2047) in one account and in 1872 (2241) in another; the closure is given as 21 June 1929 or, in one chronology, 28 June, with liquidation in 1929 or 1932; and its financial figures come from a small number of secondary compilations.{{r:2,13}}</li>
<li><b>Guernsey opening stock.</b> Some accounts say the tramway opened with six locomotives; the better-documented account is of two engines at the opening, rising to six by 1885. The closure is given as 9 June 1934 or July 1934, and the company’s reorganisation as 1888 or 1889.{{r:3,5}}</li>
<li><b>Guernsey’s decline.</b> The company’s own history speaks of traffic falling from over a million to less than half; the published 1932 figure of 783,647 is a smaller fall, so the sharpest drop probably came in 1933–34.{{r:3}}</li>
<li><b>Alderney.</b> The length is 2½ miles in a 1974 account, 3 miles on Wikipedia; the German-era gauge is given as 600, 900 or 1,000 mm; and the “first official passengers” are dated to 1854 or 1857.{{r:4,5,7,16}}</li>
<li><b>Herm stone.</b> Claims that Herm granite paved London Bridge, the Embankment or the steps of St Paul’s recur for several islands and cannot be taken as established.{{r:19}}</li>
<li><b>Sark and other tramways.</b> No railway history confirms a Sark horse tramway or a nineteenth-century Jersey street tramway, and “Tramways” in the Jersey company’s 1896 title is corporate wording.{{r:14}}</li>
</ol>

{{gallery}}
'''

# ---------- metadata ----------
meta = {
 "id": ID, "title": "Railways of the Channel Islands", "shortDesc": "Jersey, Guernsey and Alderney lines since 1847",
 "kicker": "Channel Islands · Jersey, Guernsey and Alderney, 1847–present",
 "blurb": "Four public lines and a scatter of quarry, mine and military railways on islands of a few tens of thousands of people: how they were financed, how they paid, and why only Alderney’s survives.",
 "region": "Channel Islands", "era": "1847–present", "kind": "Regional history",
 "tags": ["channel islands","jersey","guernsey","alderney","sark","herm","narrow gauge","tramway","occupation","granite","breakwater"],
 "categories": ["Rail transport in the Channel Islands","Railway lines in the Channel Islands","Transport in Jersey","Transport in Guernsey","Transport in Alderney",
  "Heritage railways in the Channel Islands","Railway lines opened in 1847","Railway lines opened in 1870","Railway lines closed in 1929","Railway lines closed in 1936","Tram transport in the Channel Islands"],
 "coords": {"lat": 49.1830, "lon": -2.1105},
 "places": [
  {"name":"St Helier (Weighbridge terminus)","lat":49.1830,"lon":-2.1105,"section":"jersey-railway"},
  {"name":"Millbrook station","lat":49.1935,"lon":-2.1400,"section":"jersey-railway"},
  {"name":"St Aubin station","lat":49.1874,"lon":-2.1704,"section":"jersey-railway"},
  {"name":"La Corbière station","lat":49.1799,"lon":-2.2501,"section":"jersey-railway"},
  {"name":"Snow Hill terminus","lat":49.1830,"lon":-2.1036,"section":"jersey-eastern-railway"},
  {"name":"Gorey Pier","lat":49.1996,"lon":-2.0150,"section":"jersey-eastern-railway"},
  {"name":"St Catherine’s Bay","lat":49.2160,"lon":-2.0090,"section":"unbuilt-and-proposed-schemes"},
  {"name":"St Peter Port","lat":49.4555,"lon":-2.5368,"section":"guernsey-steam-tramway-and-guernsey-railway"},
  {"name":"St Sampson’s","lat":49.4800,"lon":-2.5200,"section":"guernsey-steam-tramway-and-guernsey-railway"},
  {"name":"Braye Road station","lat":49.722,"lon":-2.200,"section":"alderney-railway"},
  {"name":"Mannez Quarry station","lat":49.727,"lon":-2.167,"section":"alderney-railway"},
  {"name":"Herm Harbour","lat":49.4695,"lon":-2.4505,"section":"herm-sark-and-minor-lines"},
  {"name":"Port Gorey, Little Sark","lat":49.4195,"lon":-2.3600,"section":"herm-sark-and-minor-lines"},
  {"name":"Sausmarez Manor","lat":49.4356,"lon":-2.5472,"section":"herm-sark-and-minor-lines"},
  {"name":"Ronez Quarry","lat":49.2500,"lon":-2.1650,"section":"german-occupation-lines"},
  {"name":"L’Erée","lat":49.4730,"lon":-2.6190,"section":"german-occupation-lines"}],
 "leadImage": {"file":"lead.svg","caption":"The Channel Islands’ historic lines drawn on a schematic map: the two closed Jersey lines, the closed Guernsey tramway, the Alderney Railway (still running) and the Little Sark mine railway. Schematic: drawn through approximate coordinates.",
  "alt":"Schematic map of the Channel Islands. Short heavy lines mark the Jersey Railway and Jersey Eastern Railway on the south coast of Jersey, the Guernsey tramway on the east coast of Guernsey, the Alderney Railway on the north coast of Alderney and a mine railway on Little Sark."},
 "related": ["light-railways-england","great-western-railway"],
 "see_also": [
  {"id":"light-railways-england","title":"Light railways in England","note":"the mainland idea of the cheap local railway"},
  {"id":"great-western-railway","title":"Great Western Railway","note":"whose steamers served the islands"}],
 "ambox": [],
 "infobox": {"title":"Railways of the Channel Islands","sub":"Jersey, Guernsey, Alderney, 1847–present",
  "rows":[["Public lines","Jersey Railway, Jersey Eastern Railway, Guernsey tramway, Alderney Railway"],["Still running","Alderney Railway (volunteer-run, since 1980)"],
   ["Oldest","Alderney Railway, 1847"],["Longest","Jersey Railway, 7¾ mi"],["Busiest","Guernsey tramway, 1.28 million passengers (1922)"],
   ["Gauges","1,435 mm, 1,067 mm, 1,000, 900, 600 and 184 mm"],["Closure period","1929–1936"],["#","Peak figures"],
   ["Jersey Railway","1.1 million passengers, 1925"],["Guernsey","1,276,913 passengers, 1922"],["Route sold","£25,000, 1 Apr 1937"]]},
 "events": [
  {"date":"1854-08-08","text":"Queen Victoria and Prince Albert ride the Alderney Railway on a royal visit."},
  {"date":"1870-10-25","text":"The Jersey Railway opens between St Helier and St Aubin."},
  {"date":"1873-08-06","text":"The Jersey Eastern Railway opens its line from St Helier towards Gorey."},
  {"date":"1873-08-11","text":"Work begins on the St Aubin and La Moye Railway near General Don’s Farm, Jersey."},
  {"date":"1877-05-02","text":"The States of Guernsey grant the concession for the Guernsey Steam Tramway."},
  {"date":"1879-06-06","text":"The Guernsey Steam Tramway opens between St Peter Port and St Sampson’s."},
  {"date":"1884-03-15","text":"The Jersey Railway reopens to passengers as a 3 ft 6 in gauge line."},
  {"date":"1889-12-02","text":"Guernsey’s trams run again after the company is reorganised as the Guernsey Railway Company."},
  {"date":"1891-05-25","text":"The Jersey Eastern Railway’s line to Gorey Pier is officially opened."},
  {"date":"1892-02-20","text":"Guernsey’s tramway begins electric working, among the first street lines in the British Isles to use overhead wire."},
  {"date":"1929-06-21","text":"The Jersey Eastern Railway closes its rail and bus services."},
  {"date":"1934-06-09","text":"The last tram runs in Guernsey."},
  {"date":"1937-04-01","text":"The States of Jersey buy the route of the Jersey Railway for £25,000."}],
 "facts": ["the Alderney Railway, opened in 1847 to carry stone for a breakwater, is the only railway still running in the Channel Islands?",
           "Guernsey’s tramway, electrified in 1892, was among the first street lines in the British Isles to take current from an overhead wire?",
           "a fire at St Aubin station in October 1936 destroyed 16 carriages and ended the Jersey Railway?",
           "the cry of the <i>clameur de haro</i> was used to halt the building of Jersey’s first railway?"],
 "footer": "Figures are as recorded in the cited accounts; where sources differ, ranges are given."
}

refs = [
 {"n":1,"html":"Wikipedia, “Jersey Railway”. Type: Secondary."},
 {"n":2,"html":"Wikipedia, “Jersey Eastern Railway”. Type: Secondary."},
 {"n":3,"html":"Wikipedia, “Guernsey Railway”. Type: Secondary."},
 {"n":4,"html":"Wikipedia, “Alderney Railway”. Type: Secondary."},
 {"n":5,"html":"Wikipedia, “Rail transport in Guernsey” and “List of Channel Islands railways”. Type: Secondary."},
 {"n":6,"html":"Wikipedia, “Fortifications of Alderney” and “Braye Harbour”. Type: Secondary."},
 {"n":7,"html":"Wikipedia, “German occupation of the Channel Islands”. Type: Secondary."},
 {"n":8,"html":"Wikipedia, “Herm” and “Sark”. Type: Secondary."},
 {"n":9,"html":"Bonsor, N. R. P., <i>The Jersey Railway</i> and <i>The Jersey Eastern Railway and the German Occupation Lines in Jersey</i> (Oakwood Press, 1986). Type: Secondary."},
 {"n":10,"html":"Judge, C., <i>Railways of the Channel Islands: A Pictorial Survey</i> (Oakwood Press, 1992). Type: Secondary."},
 {"n":11,"html":"Paye, P., <i>The Jersey Eastern Railway</i> (Oakwood Press, 2007). Type: Secondary."},
 {"n":12,"html":"Carman, W. J., <i>100 Years of Public Transport: A Short History of the Guernsey Railway Co Ltd</i> (Guernsey Press, c. 1978). Type: Secondary."},
 {"n":13,"html":"Disused Stations, station pages for St Aubin, St Helier (Snow Hill), St Lukes and Gorey Pier (Jersey Eastern and Jersey Railways). Type: Secondary."},
 {"n":14,"html":"<i>The Commercial Motor</i>, “A Passenger Transport Paradise”, 17 February 1950. Type: Secondary."},
 {"n":15,"html":"<i>The Economist</i>, 22 June 1872, report on the Jersey Eastern Railway Company. Type: Primary."},
 {"n":16,"html":"Swift, M., “The Alderney Breakwater”, <i>Industrial Railway Record</i> 52 (February 1974). Type: Secondary."},
 {"n":17,"html":"Fenn, C. and Yeoman, <i>Quarrying in Guernsey, Alderney and Herm</i> (2008), and the States of Jersey landscape character guidance on Ronez Quarry. Type: Secondary."},
 {"n":18,"html":"Industrial Gwent, field survey of the Port Gorey silver-mine site, Little Sark. Type: Secondary."},
 {"n":19,"html":"Herm Island, “History of Herm” (herm.com). Type: Secondary."},
]
write(ID, meta, body, tables, figures, refs, lead)
print('written', ID)
