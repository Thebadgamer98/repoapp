# ONE-SHOT (2026-12-14): first draft of the Connemara and Galway transport article. After the first run content/<id>/ is
# edited by hand; re-running overwrites it (images.json is left alone), so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content/connemara-galway-transport is the source of truth (REGEN=1 to override)")
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import *
ID = 'connemara-galway-transport'

C = dict(
 galway=(53.2736,-9.0469), viaduct=(53.2812,-9.0615), shantalla=(53.2800,-9.0735), moycullen=(53.3390,-9.1730), ross=(53.3830,-9.2480),
 oughterard=(53.4245,-9.3185), maam=(53.4580,-9.5390), hotelplat=(53.4648,-9.7180), recess=(53.4659,-9.7538), ballyn=(53.4553,-9.8669),
 clifden=(53.4885,-10.0177), derry=(53.4462,-10.0249), athenry=(53.3015,-8.7485), oranmore=(53.2690,-8.9295), rossaveel=(53.2665,-9.5585),
 salthill=(53.2605,-9.0760), eyre=(53.2745,-9.0489), claddagh=(53.2693,-9.0590), parkavera=(53.2770,-9.0600), docks=(53.2695,-9.0475),
 cong=(53.5400,-9.2850), leenane=(53.5960,-9.6945), roundstone=(53.3965,-9.9165), cleggan=(53.5565,-10.1110), ballyglunin=(53.4425,-8.8315))

# ---------- lead map ----------
lead_lines = [
 ([C['athenry'], C['oranmore'], C['galway']], 'sm-built lead-thick', 'Mainline from Athenry to Galway, open'),
 ([C['galway'], C['moycullen'], C['ross'], C['oughterard'], C['maam'], C['recess'], C['ballyn'], C['clifden']], 'sm-closed lead-thick', 'Galway to Clifden Railway, 1895-1935'),
 ([C['galway'], C['claddagh'], C['salthill']], 'sm-prop lead-thick', 'Galway and Salthill Tramway, 1879-1918'),
 ([C['ballyn'], (53.4560,-9.9300), (53.4750,-9.9800), C['clifden']], 'sm-new', 'Greenway sections'),
]
lead_towns = [('Galway',*C['galway'],'start',True,-4),('Oughterard',*C['oughterard'],'end',False,-6),('Maam Cross',*C['maam'],'start',False,-8),
              ('Recess',*C['recess'],'start',False,-8),('Clifden',*C['clifden'],'start',True,-12),('Athenry',*C['athenry'],'end',False,-8)]
lead = mkmap(lead_lines, lead_towns,
  [('sm-built lead-thick','Open mainline'),('sm-closed lead-thick','Clifden line, closed 1935'),('sm-prop lead-thick','Salthill tramway, closed 1918')],
  'Schematic · stations approximate', kw=215, kpos='bl', size=330, m=50, vs=1.45, shift=(10,6))

def fig_map(n, title, cap, lines, towns, key, note, size=330, vs=1.0, m=48, alt='', kpos='tl', kw=200, shift=(0,0)):
    s = mkmap(lines, towns, key, note, kw=kw, kpos=kpos, size=size, m=m, vs=vs, shift=shift).replace('__ALT__', alt)
    s = s.replace('class="lead-svg"', 'class="fig-map"')
    return f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>{s}</figure>'

line_pts = [C['galway'], C['viaduct'], C['moycullen'], C['ross'], C['oughterard'], (53.4400,-9.4200), C['maam'], (53.4600,-9.6400), C['hotelplat'], C['recess'], (53.4560,-9.8000), C['ballyn'], (53.4700,-9.9500), C['clifden']]
fig_line = fig_map(1, 'The Galway to Clifden line', 'The branch left the Galway mainline at the city, crossed the Corrib, followed Lough Corrib to Oughterard and then ran through the bog and lake country of central Connemara, passing Maam Cross, Recess and Ballynahinch. It stayed several miles from the coast. Schematic.',
 [(line_pts,'sm-closed lead-thick','Galway to Clifden Railway'), ([C['clifden'], C['derry']], 'sm-prop lead-thick', 'Marconi station railway'),
  ([C['recess'], C['leenane']], 'sm-new', 'Road to Leenane and Westport')],
 [('Galway',*C['galway'],'start',True,2),('Moycullen',*C['moycullen'],'start',False,0),('Ross',*C['ross'],'start',False,-4),('Oughterard',*C['oughterard'],'start',True,-4),
  ('Maam Cross',*C['maam'],'start',True,6),('Recess',*C['recess'],'start',True,8),('Ballynahinch',*C['ballyn'],'start',False,10),('Clifden',*C['clifden'],'end',True,-6),
  ('Marconi site',*C['derry'],'end',False,8),('Leenane',*C['leenane'],'start',False,0)],
 [('sm-closed lead-thick','Clifden line, 1895–1935'),('sm-prop lead-thick','Marconi station railway, 1907–22'),('sm-new','Road onward to Westport')],
 'Schematic · stations approximate', size=330, vs=1.7, m=44, kpos='bl', kw=215, shift=(0,0),
 alt='Schematic map of Connemara. A heavy line runs west from Galway through Moycullen, Oughterard, Maam Cross, Recess and Ballynahinch to Clifden on the Atlantic coast; a short line near Clifden marks the Marconi station railway; a thin line runs north from Recess towards Leenane.')

city_lines = [
 ([C['galway'], C['viaduct'], C['shantalla']], 'sm-closed lead-thick', 'Clifden line and Shantalla siding'),
 ([C['eyre'], (53.2723,-9.0535), C['claddagh'], (53.2650,-9.0680), C['salthill']], 'sm-prop lead-thick', 'Salthill tramway'),
 ([C['claddagh'], C['parkavera']], 'sm-new', 'Eglinton Canal'),
]
fig_city = fig_map(2, 'Galway: station, tramway and canal', 'The station sat at Eyre Square. The Clifden line left it to the north and crossed the Corrib on a three-span viaduct; the horse tramway ran south-west to Salthill; the Eglinton Canal connected the river with the harbour at the Claddagh. Schematic.',
 city_lines,
 [('Ceannt Station',*C['galway'],'start',True,-4),('Corrib viaduct',*C['viaduct'],'start',False,-2),('Shantalla',*C['shantalla'],'end',False,0),
  ('Claddagh Basin',*C['claddagh'],'end',False,8),('Salthill',*C['salthill'],'start',True,2),('Eyre Square',*C['eyre'],'end',False,-8)],
 [('sm-closed lead-thick','Clifden line, 1895–1935'),('sm-prop lead-thick','Salthill tramway, 1879–1918'),('sm-new','Eglinton Canal, 1852')],
 'Schematic · alignments approximate', size=330, vs=1.45, m=60, kpos='bl', kw=215, shift=(0,0),
 alt='Schematic map of Galway city. The station at Eyre Square lies at the top right; a heavy line leaves it north-west across the River Corrib to a siding at Shantalla; a second line runs south-west through the Claddagh to Salthill; a short line marks the Eglinton Canal between the river and the harbour.')

tables = {}
tables['t1'] = tbl(['Date','Event'], [
 ['1822','Alexander Nimmo surveys Connemara for the Government and begins the road and quay programme that opens the district to wheeled traffic.{{r:12,14}}'],
 ['1 Aug 1851','The Midland Great Western Railway reaches Galway.{{r:12}}'],
 ['28 Aug 1852','The Eglinton Canal, begun in 1848 as a Famine relief work, is formally opened.{{r:7}}'],
 ['1 Oct 1879','The Galway and Salthill Tramway opens.{{r:6}}'],
 ['30 Aug 1889','The Light Railways (Ireland) Act authorises direct Treasury grants for railways in the congested west.{{r:16}}'],
 ['1 Jan 1895','The Clifden line opens from Galway to Oughterard.{{r:1,2}}'],
 ['1 Jul 1895','The line opens throughout to Clifden.{{r:1,2}}'],
 ['1 Aug 1903','King Edward VII lunches at the MGWR hotel at Recess during his tour of the west.{{r:14}}'],
 ['17 Oct 1907','The Marconi station railway carries its first passengers near Clifden.{{r:8}}'],
 ['15 Jun 1919','Alcock and Brown land in Derrygimlagh Bog beside the Marconi station.{{r:8}}'],
 ['Jul–Dec 1922','Civil War damage halts trains on the Clifden line for about seven months; the Recess hotel is burned on 13 October.{{r:1,9}}'],
 ['1 Jan 1925','The MGWR becomes part of the Great Southern Railways.{{r:2,12}}'],
 ['27 Apr 1935','The last train leaves Clifden; the line is formally closed two days later.{{r:1,2}}'],
 ['Feb 2017','Volunteers gain access to Maam Cross station to begin the Connemara Railway project.{{r:10}}'],
 ['Jul 2025','The Connemara Railway opens its short narrow-gauge line to the public.{{r:10}}'],
], left=(0,1))

tables['t2'] = tbl(['Phase','Years','What changed','Emblem'], [
 ['Road and sea','to 1851','State-built roads and quays; coach cars; hookers on the coast','Nimmo’s road to Clifden'],
 ['Famine and the mainline','1845–1864','Relief works, the railway to Galway, a canal and lake steamers, a short-lived transatlantic packet','Eglinton Canal'],
 ['Local lines and light-railway policy','1865–1894','Horse tramway to Salthill; years of failed schemes; the 1889 Act','Salthill tramway'],
 ['The Clifden line','1890–1921','Built with a Treasury grant, run for tourists; wireless station and railway at Clifden','Recess Hotel'],
 ['War and amalgamation','1914–1934','Revolution and Civil War damage; merger into the Great Southern Railways; buses and lorries','Bridges blown, 1922'],
 ['Closure and afterlife','1935–present','Branch closed and lifted; road and sea take over; greenway and heritage railway','Last train, 1935'],
], left=(0,1,2,3))

tables['t3'] = tbl(['Service','Gauge','Years','Length','Fate'], [
 ['Dublin–Galway mainline (MGWR)','1,600 mm','1851–present','—','Open; now Iarnród Éireann'],
 ['Galway to Clifden Railway','1,600 mm','1895–1935','about 48½ miles','Closed and lifted; partly greenway'],
 ['Shantalla quarry siding','1,600 mm','1911–c. 1920','short','Lifted'],
 ['Galway and Salthill Tramway','3 ft (914 mm)','1879–1918','2.13 miles','Wound up in 1918'],
 ['Marconi station railway','2 ft (610 mm), see disputed points','1907–1922','about 1½ miles','Lifted after the 1922 burning'],
 ['Eglinton Canal navigation','—','1852–1954','—','Fixed bridges ended navigation'],
 ['Connemara Railway, Maam Cross','3 ft (914 mm) and 1,600 mm display track','2017–present','about 800 yards','Heritage railway, opened July 2025'],
], left=(0,1,2,3,4))

tables['t4'] = tbl(['Station','Distance from Galway','Facilities','Today'], [
 ['Galway','0','Terminus at Eyre Square; branch leaves to the north','Ceannt Station, open on the mainline'],
 ['Moycullen','about 8 miles','Two platforms and a passing loop','Private ownership'],
 ['Ross','about 12½ miles','Single platform','Site'],
 ['Oughterard','16¾ miles','Two platforms and a loop; the terminus from 1 January to 1 July 1895','Private ownership'],
 ['Maam Cross','about 27 miles','Two platforms and a loop; opened to the public after 1 July 1895','Connemara Railway heritage site'],
 ['Recess Hotel Platform','about 35 miles','Private halt for the MGWR hotel; closed 1920','Site'],
 ['Recess','about 37 miles','Two platforms and a loop; the hotel stood nearby','Site'],
 ['Ballynahinch','about 42½ miles','Single platform; opened to the public after 1 July 1895','Private dwelling beside the greenway'],
 ['Clifden','48½–49¼ miles','Terminus with turntable, goods shed and engine shed','Hotel, museum and theatre'],
], left=(0,1,2,3))

tables['t5'] = tbl(['Date','Episode'], [
 ['March 1891','The first strikes among the labourers employed on the line break out at Clifden.{{r:1}}'],
 ['Jul 1892','The MGWR takes the work from the defaulting contractor Braddock and gives it to T. H. Faulkner.{{r:1,2}}'],
 ['1 Jan 1895','Opening day to Oughterard. New Year’s Day was a church holiday and the dignitaries, led by the MGWR’s General Manager Joseph Tatlow, travelled with hardly an audience on the platforms.{{r:1}}'],
 ['3 May 1895','A directors’ inspection train reaches Clifden, two months before the public opening.{{r:10}}'],
 ['1 Aug 1903','King Edward VII’s visit to the hotel at Recess, escorted by Connemara ponies.{{r:14}}'],
 ['17 Oct 1907','First passengers on the Marconi station’s narrow-gauge railway.{{r:8}}'],
 ['1911','A siding is laid to a quarry at Shantalla in Galway.{{r:1}}'],
 ['1917','The British Army takes the Salthill tramway’s strongest horses; the company is wound up in 1918.{{r:6}}'],
 ['15 Jun 1919','Alcock and Brown crash-land in the bog and ride the Marconi railway’s Lancia railcar to the station buildings.{{r:8}}'],
 ['March 1921','Reprisals in Clifden follow an IRA ambush; Crown forces burn houses in the town.{{r:14}}'],
 ['13 Oct 1922','Republican forces burn the MGWR hotel at Recess and the nearby Glendalough House.{{r:9}}'],
 ['27 Apr 1935','The last train leaves Clifden with whistle blowing and detonators exploding at the level crossing.{{r:1,10}}'],
 ['1935–37','The rails and the steel bridge over the Corrib are removed and sold to a German scrap firm for a reported £10.{{r:1}}'],
 ['1951','John Ford rejects the lifted Maam Cross station for <i>The Quiet Man</i> and films at Ballyglunin on the Athenry–Tuam line.{{r:10}}'],
 ['24 Jan 2025','Storm Éowyn damages the Connemara Railway at Maam Cross; the new signal cabin is destroyed by fire in December.{{r:10}}'],
], left=(0,1))

tables['t6'] = tbl(['Item','Figure','Note'], [
 ['Treasury grant','£246,000 or £264,600','Sources give both; the first is used by Shepherd’s MGWR history, the second in accounts based on the 1890 agreement.{{r:2,3}}'],
 ['Cost per mile','about £9,000','Roughly double the usual narrow-gauge light railway, because of bog foundations and rock cuttings.{{r:2}}'],
 ['Gauge','1,600 mm','Broad gauge, so Dublin trains could run through without transhipment.{{r:1,2}}'],
 ['Local rate burden','none','Unlike the baronial-guarantee lines of the 1883 Act, the grant was not repaid by local ratepayers.{{r:16}}'],
 ['Construction workforce','up to about 1,500','Peak reported for November 1893.{{r:2}}'],
 ['Bridges and culverts','41','No true tunnel, but a short cut-and-cover section under Prospect Hill in Galway.{{r:1}}'],
 ['Sale of rails and steel bridge','£10','Reported price from a German scrap firm; probably a nominal figure.{{r:1}}'],
], left=(0,1,2))

tables['t7'] = tbl(['Belief','What the evidence shows'], [
 ['The Clifden line was a narrow-gauge light railway.','It was funded under the Light Railways Act but built to the full 1,600 mm gauge.{{r:1,2}}'],
 ['It was a Famine relief project of the 1840s.','The Famine works were the Eglinton Canal and the mainline; the Clifden line dates from 1890–95, though it was started in the winter of 1890–91 to give relief employment.{{r:1,7}}'],
 ['Connemara ratepayers paid for it for decades.','The Treasury grant was non-repayable; there was no baronial guarantee.{{r:16}}'],
 ['The rails went to Germany and returned as bombs.','The rails and the steel bridge were sold to a German scrap firm for a reported £10; the story of their return in wartime weapons has no documentary support.{{r:1}}'],
 ['<i>The Quiet Man</i> was filmed at Maam Cross.','Ford considered it but filmed the station scenes at Ballyglunin; the cottage at Maam was a location.{{r:10}}'],
], left=(0,1))

# ---------- charts ----------
figures = {}
figures['fig1'] = fig_line
figures['fig2'] = fig_city
figures['fig3'] = cols(3, 'Population of County Galway', 'Thousands of people at selected censuses. The county lost more than a quarter of its people in the Famine decade and kept losing them until 1961.',
 [('1841',440.198,'440'),('1851',321.684,'322'),('1881',242.005,'242'),('1911',182.224,'182'),('1936',168.198,'168'),('1961',149.887,'150'),('1981',172.018,'172'),('2002',209.077,'209'),('2022',276.451,'276')],
 'Census figures as reproduced in reference 11.')
figures['fig4'] = cols(4, 'Population of Galway city', 'Thousands of people at selected censuses. The city shrank until the 1900s and then grew steadily from the 1930s.',
 [('1841',17.275,'17'),('1891',13.8,'14'),('1911',13.255,'13'),('1936',18.294,'18'),('1961',23.7,'24'),('1981',41.861,'42'),('2002',66.163,'66'),('2022',85.91,'86')],
 'Census figures as reproduced in reference 11.')
figures['fig5'] = cols(5, 'Eglinton Canal tolls', 'Pounds collected in a year. Tolls rose to 1904 and then collapsed as the canal’s trade ended.',
 [('1880',370,'£370'),('1904',992,'£992'),('1905',35,'£35'),('1916',1,'£1')],
 'Reference 7. Figures as published.')
figures['fig6'] = bars(6, 'Years in service', 'Approximate years of operation of each Galway-area service; the mainline is counted to 2026.',
 [('Mainline to Galway',175,'175'),('Eglinton Canal',102,'102'),('Clifden line',40,'40'),('Salthill tramway',39,'39'),('Marconi railway',15,'15')],
 'Dates from table 3. The Eglinton Canal is counted to the end of navigation in 1954.')

body = '''<p>The <b>railways and transport of Connemara and Galway</b> cover about two centuries of attempts to connect a poor, wet and thinly peopled corner of the Atlantic coast to Dublin and the world. They run from the coach road built across the bogs in the 1820s, through the Famine-era canal and the mainline to Galway, to the state-subsidised Galway to Clifden Railway of 1895 and its closure in 1935, and on to the buses, ferries and greenway of today.{{r:1,2,12}} The Clifden branch is the centre of the story, but around it sit a horse tramway, a wireless-station railway, lake steamers and a transatlantic mail line.</p>

<h2>Executive summary</h2>
<ul>
<li><b>Roads came first.</b> Until the 1820s western Connemara had almost no wheeled roads. The engineer Alexander Nimmo’s coach road from Galway through Oughterard and Recess to Clifden, with a quay at Clifden, made mail cars possible, and horse-drawn day cars of the Bianconi type carried passengers between Galway and Clifden until the railway came.{{r:13,14}}</li>
<li><b>The Famine brought the mainline.</b> The Midland Great Western Railway reached Galway on 1 August 1851, and the Eglinton Canal, dug as a relief work from 1848, opened in 1852 to link Galway Bay with Lough Corrib. County Galway lost more than a quarter of its people in the decade, from 440,198 in 1841 to 321,684 in 1851.{{r:7,11,12}}</li>
<li><b>The state paid for the Clifden line.</b> After decades of failed schemes, Arthur Balfour’s Light Railways (Ireland) Act of 1889 allowed the Treasury to give non-repayable grants. The Galway to Clifden Railway, built in 1890–95 to the full 1,600 mm gauge, was started in winter as unemployment relief and cost about £9,000 a mile.{{r:1,2,16}}</li>
<li><b>It took the inland route.</b> The line ran through the bog and lake country rather than along the more populated coast, which suited tourists and anglers but left the fishing villages with a long cart journey to the railway.{{r:1,2}}</li>
<li><b>Tourism, not freight, was the product.</b> The MGWR marketed Connemara to anglers and sightseers, ran summer expresses, and built a hotel at Recess. Marconi’s wireless station and the landing of Alcock and Brown in 1919 gave the line its brief international fame.{{r:1,8,9}}</li>
<li><b>Revolution broke it.</b> The Civil War of 1922 saw bridges blown up, services suspended for about seven months, and the Recess hotel burned.{{r:1,9}}</li>
<li><b>Buses and lorries finished it.</b> After the Great Southern Railways took over in 1925 the branch earned little, the Road Transport Acts of 1932–33 let the railway buy road operators, and the last train left Clifden on 27 April 1935.{{r:1,2}}</li>
<li><b>The afterlife is on the road, the sea and the trackbed.</b> The N59 follows Nimmo’s road, ferries leave from Rossaveel for the Aran Islands, sections of the trackbed are a greenway, Clifden station is a hotel and museum, and volunteers run a short narrow-gauge line at Maam Cross.{{r:10}}</li>
<li><b>Why it matters.</b> Connemara shows in one district the pattern of the Irish west: relief-driven state works, broad gauge chosen for through running, a tourist economy, revolutionary damage, road competition and a closure two decades before the main Irish retrenchment.{{r:2}}</li>
</ul>

<h2>The story in six phases</h2>
<p>The region’s history divides into six phases, each tied to a shift in policy or technology rather than to a date on the calendar.</p>
{{table:t2}}
{{table:t1}}

<h2>Before the railway</h2>
<p>Connemara was reached by sea and by bridle path. Turf, kelp, fish and cattle moved along the indented coast in sailing hookers and small schooners, and landlords such as the D’Arcys of Clifden pressed the Government for roads and quays.{{r:14}} In 1822 Alexander Nimmo, a Scottish engineer working for the Government, surveyed the district; his road from Galway by Moycullen, Oughterard and Maam Cross to Clifden, finished in the early 1830s, is the line of today’s N59, and his quay at Clifden gave the town a harbour.{{r:14}}</p>
<p>On Nimmo’s road ran the mail and day cars. Local heritage accounts place the first Bianconi-style service on the Galway to Clifden road in the 1830s and give a journey of about ten hours for some fifty miles in the 1880s, in open cars where travellers were drenched and chilled.{{r:13}} County Galway’s population then peaked at 440,198 in 1841; the Famine cut it to 321,684 by 1851, and relief works in the Clifden union absorbed most of the surviving population.{{r:11,14}}</p>
{{figure:fig3}}

<h2>Water routes and the mainline</h2>
<p>The MGWR, authorised in 1845, reached Galway on 1 August 1851 over a line built with Famine-era government loans, and the Railway Hotel on Eyre Square, today the Hardiman, was built to receive its passengers.{{r:12}} The same decade saw the Eglinton Canal. Nimmo had proposed a canal from the Corrib to the sea in 1822; work began in March 1848 as a relief project, water first entered it on 15 September 1851, and the Earl of Eglinton, the Lord Lieutenant, opened it on 28 August 1852.{{r:7}} It had two locks, at Parkavera and the Claddagh Basin, and five swing bridges, and it let steamers on Lough Corrib reach the harbour.{{r:7}} Toll receipts show the canal’s fortunes: £370 in 1880, £992 in 1904, and £35 in 1905, once the railways and roads had taken the trade; the last boat passed in 1954 as the swing bridges were replaced by fixed spans.{{r:7}}</p>
{{image:canal}}
{{figure:fig5}}
<p>The mainline gave Galway a rival ambition. John Orrell Lever’s Galway Line began transatlantic mail sailings from the port in 1858, but a fire and sinking of the paddle steamer <i>Connaught</i> off Boston in 1860 and the loss of the government subsidy ended the venture by 1864, leaving Galway as a railhead rather than a packet station.{{r:12}} Lines to the south and east followed, among them the Athenry and Ennis Junction Railway, so that by the end of the century Galway was the hub of a small network.{{r:12}}</p>

<h2>Building the Clifden line</h2>
<p>Calls for a Connemara railway are recorded from the 1880s; a meeting in 1885 called it “a matter of national importance”, and the 1883 baronial-guarantee scheme failed to attract Connemara ratepayers.{{r:1,17}} The Light Railways (Ireland) Act 1889 changed the terms, replacing local guarantees with direct Treasury grants for lines in the congested western districts; the MGWR gained two lines under it, Galway to Clifden and Westport to Achill, and later marketed them together.{{r:1,16}} The grant is reported as £246,000 in Shepherd’s history and £264,600 in accounts of the 1890 agreement.{{r:2,3}}</p>
<h3>Route and contractors</h3>
<p>Engineers J. H. Ryan and Edward Townsend of Queen’s College, Galway, laid out the line. A coastal route from Oughterard, passing the more populous villages, was favoured at first, but a more direct inland route was chosen for reasons that are not fully established; the likeliest is that the owner of Ballynahinch Castle offered land free of charge.{{r:1,2,5}} The inland line was shorter and cheaper, but it ran through country with few people and required heavy substructure in places over the bog.{{r:1}}</p>
<p>The first work started in the winter of 1890–91 as relief employment, and every applicant was taken on. Strikes broke out in March 1891 and recurred as the contractor Braddock fell behind with wages. In July 1892 the MGWR removed Braddock and gave the contract to T. H. Faulkner, who finished the line, although later than planned.{{r:1,2}} The workforce is reported to have reached about 1,500 in November 1893.{{r:2}}</p>
{{table:t6}}
{{figure:fig1}}

<h2>The line and its stations</h2>
<p>The line opened from Galway to Oughterard on 1 January 1895 and throughout to Clifden on 1 July 1895; the stations at Maam Cross and Ballynahinch were not thought ready and opened to the public somewhat later.{{r:1}} The railway was single-track broad gauge, leaving Galway by a short cut-and-cover tunnel under Prospect Hill and crossing the River Corrib on a three-span steel viaduct before heading north-west along Lough Corrib. In all it had 41 bridges and culverts.{{r:1,5}} Moycullen, Oughterard, Maam Cross and Recess were crossing stations with two platforms; Clifden had a single platform, a yard, a turntable, a goods shed and a locomotive shed.{{r:1,4}}</p>
{{image:express}}
{{table:t4}}
<p>The line was worked by standard MGWR types. Photographs of the line show Class L 0-6-0s such as No. 589 at Clifden, carrying its Great Southern number, and former MGWR 2-4-0 passenger engines such as No. 652.{{r:3}}</p>
{{image:loco589}}

<h2>Heyday: tourists, hotels and Marconi</h2>
<p>Freight never reached the hoped-for level because the line kept far from the coast, but it opened Connemara to cattle fairs at Maam Cross and Oughterard, fish traffic from the western piers and tourist traffic to the lakes.{{r:1}} The MGWR leaned on tourism: from 1903 it ran summer through trains with dining cars from Dublin to Clifden, built a hotel at Recess, and arranged motor connections from Clifden to Westport.{{r:1}} A halt for hotel guests, Recess Hotel Platform, was open from the late 1890s until 1920.{{r:9}}</p>
{{image:recess_plat}}
<p>In the summer of 1903 King Edward VII toured the west. He lunched at the Recess hotel on 1 August and, according to local accounts, returned by rail to Galway.{{r:14}}</p>
<h3>Marconi and Alcock and Brown</h3>
<p>Guglielmo Marconi opened a high-power transatlantic wireless station on Derrygimlagh Bog, south of Clifden, in 1907. A narrow-gauge railway about 1½ miles long, with a steam engine built by Dick, Kerr and Company, carried construction material, peat for the power station, staff and visitors; its first passengers rode on 17 October 1907.{{r:8}}</p>
{{image:marconi_loco}}
<p>On 15 June 1919 John Alcock and Arthur Whitten Brown, completing the first non-stop transatlantic flight in under sixteen hours, crash-landed their Vickers Vimy in the bog near the station at about 8:40 a.m. They rode the station’s Lancia railcar to the buildings, where they sent their news, and next day left Clifden for Galway and Dublin.{{r:8,14}}</p>
{{image:alcock}}
<h3>The Salthill tramway</h3>
<p>Galway also had its own horse tramway. The Galway and Salthill Tramway Company, incorporated in 1877, opened a 3 ft gauge single track of 2.13 miles from Forster Street, near the station, to Salthill on 1 October 1879. It had eight passing loops and six double-deck Starbuck cars, each drawn by two horses, and cost about £13,000. It depended on summer trade and on the steamers carrying excursions to the Aran Islands; the British Army bought its best horses in 1917 and the company was wound up in 1918.{{r:6}}</p>
{{image:tram}}
{{figure:fig2}}

<h2>War and revolution</h2>
<p>The First World War cut tourism, and the War of Independence turned the line into a political problem. Railwaymen in the county took part in the 1920 Munitions Strike by refusing to move military traffic; in March 1921, after an IRA ambush at Clifden that killed two constables, Crown forces arrived and burned houses in the town.{{r:14}}</p>
<p>In the Civil War of 1922 anti-Treaty forces cut the railway in many places and blew up bridges, stopping trains for about seven months until National Army troops secured the district at the end of the year. On 13 October 1922 they burned the Recess hotel and Glendalough House to stop them being used as billets, and the Marconi station and its railway were burned in the same period.{{r:1,8,9}} The hotel, the line’s main tourist anchor, was never rebuilt.</p>

<h2>Road competition and closure</h2>
<p>The Irish railways were merged into the Great Southern Railways on 1 January 1925. The Clifden branch emerged from the Civil War with worn track and damaged bridges, and the motor was already competing on Nimmo’s road: motor charabancs ran to Connemara tourist spots from 1904, and after the war ex-military lorries and small buses ran direct from Eyre Square to the coastal villages that the railway had bypassed.{{r:1,12,14}} The Road Transport Acts of 1932 and 1933 licensed road services and let the railway take over competitors, so the GSR could now carry Connemara’s passengers and goods by road under its own control.{{r:15}}</p>
<p>Closure followed. The last train left Clifden on the afternoon of Saturday 27 April 1935, with its whistle blowing and detonators exploding on the level crossing; formal closure came on 29 April, and a bus and lorry service took over on the paved road.{{r:1,2,10}} The rails and the steel Corrib bridge were removed over the next two years and sold to a German scrap firm for a reported £10; Clifden’s iron footbridge was reportedly moved to Ballyglunin.{{r:1}} Local traders and the county council had protested, arguing that lorries could not handle fair-day cattle or winter turf and coal. How much blame the GSR deserves for starving the branch is disputed.{{r:2,14}}</p>
{{image:standing}}
{{table:t5}}

<h2>The sea and the road since 1935</h2>
<p>Road transport has been Connemara’s main link ever since. In the Emergency of 1939–45, petrol and coal rationing hit the district hard; after the war, CIÉ (formed on 1 January 1945) ran the road services and later Bus Éireann and private operators took over, while the mainline from Dublin to Galway was dieselised.{{r:12}} On the water, the Galway Bay steamers gave way to the CIÉ vessel <i>Naomh Éanna</i> from 1958, and today the Aran Islands are served from Rossaveel (Ros an Mhíl), west of Galway.{{r:14}}</p>
<p>The population shows what followed: County Galway’s population fell until 1961 and then rose, with Galway city growing from 23,700 in 1961 to 85,910 in 2022.{{r:11}}</p>
{{figure:fig4}}
{{figure:fig6}}

<h2>What survives</h2>
<p>The line’s remains are scattered and quiet. The masonry piers and abutments of the Corrib viaduct stand in Galway and the cut-and-cover tunnel under Prospect Hill survives; beyond the city many bridges and culverts can be seen in the landscape, and some of the trackbed serves as farm lanes.{{r:1}}</p>
{{image:corrib}}
<p>At Clifden the station is a hotel; the engine shed is a museum and the goods shed a theatre.{{r:1}} Sections of the trackbed near Ballynahinch and Clifden are open as the Connemara Greenway, with further sections planned, though extending it has met resistance from landowners.{{r:1,10}}</p>
{{image:stationhouse}}
<p>At Maam Cross the volunteer-run Connemara Railway gained access to the station on 14 February 2017 and opened to the public in July 2025 with a short 3 ft gauge line, two former Bord na Móna locomotives, and a collection of 1,600 mm vehicles including the only preserved Irish Rail 2700 Class railcar. Storm Éowyn damaged the site in January 2025 and a fire destroyed the new signal cabin in December 2025.{{r:10}}</p>

<h2>Myths and the verified account</h2>
{{table:t7}}

<h2>Disputed points</h2>
<ol>
<li><b>Length.</b> The line is given as 49¼ miles from Galway terminus to Clifden buffers in official sources and as about 48½ miles from the junction at the Corrib viaduct in the engineer’s account.{{r:1,5}}</li>
<li><b>Treasury grant.</b> £246,000 in Shepherd’s history, £264,600 in other accounts; a larger figure quoted in the Commons in 1891 refers to several western works together.{{r:2,3,16}}</li>
<li><b>Closing day.</b> 27 April 1935 was the last train; 29 April is given as the formal closure in railway notices.{{r:1,2}}</li>
<li><b>Marconi railway gauge.</b> Wikipedia gives 2 ft; other accounts say 3 ft. The 3 ft figure is used for the Maam Cross heritage line, not for Marconi’s.{{r:8,10}}</li>
<li><b>Inland route.</b> Whether the choice reflected cost, tourism, the offer of free land, or politics, and whether it doomed the freight traffic, is argued by Villiers-Tuthill and others.{{r:2,14}}</li>
<li><b>Why it closed.</b> Managers pointed to heavy renewal costs, the hotel’s loss and road competition; local historians argue that the GSR starved the branch in favour of its own road services.{{r:2,14,15}}</li>
<li><b>Station count.</b> Seven stations beyond Galway, or eight if Recess Hotel Platform is counted.{{r:1,9}}</li>
</ol>

{{gallery}}
'''

meta = {
 "id": ID, "title": "Railways and transport of Connemara and Galway", "shortDesc": "Galway, Clifden and the west, 1822–today",
 "kicker": "Connemara and Galway · Ireland, 1822–present",
 "blurb": "How a bog-and-lake district was reached by coach road, canal, a Treasury-funded broad-gauge branch and the motor bus, and why the Clifden line closed in 1935.",
 "region": "Ireland", "era": "1822–present", "kind": "Regional history",
 "tags": ["ireland","connemara","galway","clifden","midland great western","light railways","marconi","greenway","tramway","closure"],
 "categories": ["Rail transport in County Galway","Closed railways in Ireland","Transport in Connemara","Midland Great Western Railway","Railway lines opened in 1895","Railway lines closed in 1935","Tram transport in Ireland","Canals in Ireland","History of Galway"],
 "coords": {"lat": 53.4885, "lon": -10.0177},
 "places": [
  {"name":"Ceannt Station, Galway","lat":53.2736,"lon":-9.0469,"section":"building-the-clifden-line"},
  {"name":"Corrib viaduct piers","lat":53.2812,"lon":-9.0615,"section":"what-survives"},
  {"name":"Eglinton Canal, Claddagh Basin","lat":53.2693,"lon":-9.0590,"section":"water-routes-and-the-mainline"},
  {"name":"Salthill terminus of the tramway","lat":53.2605,"lon":-9.0760,"section":"heyday-tourists-hotels-and-marconi"},
  {"name":"Moycullen station","lat":53.3390,"lon":-9.1730,"section":"the-line-and-its-stations"},
  {"name":"Oughterard station","lat":53.4245,"lon":-9.3185,"section":"the-line-and-its-stations"},
  {"name":"Maam Cross (Connemara Railway)","lat":53.4580,"lon":-9.5390,"section":"what-survives"},
  {"name":"Recess station and hotel site","lat":53.4659,"lon":-9.7538,"section":"war-and-revolution"},
  {"name":"Ballynahinch station","lat":53.4553,"lon":-9.8669,"section":"what-survives"},
  {"name":"Clifden station","lat":53.4885,"lon":-10.0177,"section":"road-competition-and-closure"},
  {"name":"Marconi station and Alcock and Brown landing","lat":53.4462,"lon":-10.0249,"section":"heyday-tourists-hotels-and-marconi"},
  {"name":"Ballyglunin station","lat":53.4425,"lon":-8.8315,"section":"myths-and-the-verified-account"},
  {"name":"Rossaveel ferry port","lat":53.2665,"lon":-9.5585,"section":"the-sea-and-the-road-since-1935"}],
 "leadImage": {"file":"lead.svg","caption":"The Galway to Clifden Railway (closed 1935), the Galway mainline and the Salthill tramway drawn on a schematic map, with the greenway sections on the old trackbed. Schematic: drawn through approximate coordinates.",
  "alt":"Schematic map of Galway and Connemara. A heavy line runs west from Galway through Oughterard, Maam Cross and Recess to Clifden; the open mainline runs east from Galway to Athenry; a short line runs south-west from Galway to Salthill."},
 "related": ["irish-railways","light-railways-england","channel-islands-railways"],
 "see_also": [
  {"id":"irish-railways","title":"Railway history of Ireland","note":"the national story this region illustrates"},
  {"id":"light-railways-england","title":"Light railways in England","note":"the mainland idea of the cheap local railway"},
  {"id":"channel-islands-railways","title":"Railways of the Channel Islands","note":"another small-island case of buses ending the railway"}],
 "ambox": [],
 "infobox": {"title":"Galway to Clifden Railway","sub":"Connemara, County Galway, 1895–1935",
  "rows":[["Company","Midland Great Western Railway; Great Southern Railways from 1925"],["Opened","1 Jan 1895 to Oughterard; 1 Jul 1895 to Clifden"],["Closed","27 Apr 1935 (last train); 29 Apr 1935 (formal)"],
   ["Gauge","1,600 mm (5 ft 3 in)"],["Length","about 48½ miles (78 km)"],["Funding","Treasury grant under the Light Railways (Ireland) Act 1889"],
   ["Bridges and culverts","41"],["Heritage","Connemara Railway at Maam Cross; Connemara Greenway"]]},
 "events": [
  {"date":"1851-08-01","text":"The Midland Great Western Railway reaches Galway."},
  {"date":"1852-08-28","text":"The Earl of Eglinton opens the Eglinton Canal in Galway."},
  {"date":"1879-10-01","text":"The Galway and Salthill Tramway opens."},
  {"date":"1889-08-30","text":"The Light Railways (Ireland) Act receives Royal Assent."},
  {"date":"1895-01-01","text":"The Galway to Clifden Railway opens as far as Oughterard."},
  {"date":"1895-07-01","text":"The Galway to Clifden Railway opens throughout to Clifden."},
  {"date":"1903-08-01","text":"King Edward VII lunches at the MGWR hotel at Recess."},
  {"date":"1907-10-17","text":"The Marconi station railway near Clifden carries its first passengers."},
  {"date":"1919-06-15","text":"Alcock and Brown land in Derrygimlagh Bog near Clifden."},
  {"date":"1922-10-13","text":"Republican forces burn the railway hotel at Recess."},
  {"date":"1935-04-27","text":"The last train leaves Clifden."}],
 "facts": ["the Galway to Clifden line was built to the full 1,600 mm gauge although it was paid for under the Light Railways Act?",
           "Alcock and Brown rode a railcar on Marconi’s narrow-gauge railway after landing in a bog near Clifden in 1919?",
           "the rails and steel Corrib bridge of the Clifden line were reportedly sold to a German scrap firm for £10?",
           "the station scenes in The Quiet Man were filmed at Ballyglunin, not Maam Cross?"],
 "footer": "Figures are as recorded in the cited accounts; where sources differ, both values are given."
}

refs = [
 {"n":1,"html":"Wikipedia, “Galway to Clifden Railway”. Type: Secondary."},
 {"n":2,"html":"Villiers-Tuthill, K., “The Connemara Railway 1895–1935”, <i>History Ireland</i> 4(3), 1995. Type: Secondary."},
 {"n":3,"html":"Shepherd, W. E., <i>The Midland Great Western Railway of Ireland: An Illustrated History</i> (Midland Publishing, 1994). Type: Secondary."},
 {"n":4,"html":"Beaumont, J., <i>Rails through Connemara: the Galway–Clifden Railway</i> (Oakwood Press, 2021). Type: Secondary."},
 {"n":5,"html":"Ryan, J. H., “The Galway to Clifden Railway”, <i>Transactions of the Institution of Civil Engineers of Ireland</i> 28, 1902. Type: Primary."},
 {"n":6,"html":"Wikipedia, “Galway and Salthill Tramway”. Type: Secondary."},
 {"n":7,"html":"Wikipedia, “Eglinton Canal”. Type: Secondary."},
 {"n":8,"html":"Wikipedia, “Marconi Railway” and “Transatlantic flight of Alcock and Brown”. Type: Secondary."},
 {"n":9,"html":"Wikipedia, “Recess, County Galway”. Type: Secondary."},
 {"n":10,"html":"Wikipedia, “Connemara Railway” and “Clifden railway station”. Type: Secondary."},
 {"n":11,"html":"Wikipedia, “County Galway” and “Galway”, citing Central Statistics Office censuses. Type: Secondary."},
 {"n":12,"html":"Wikipedia, “Midland Great Western Railway”, “Galway railway station” and “Great Southern Railways”. Type: Secondary."},
 {"n":13,"html":"Oughterard Heritage, “19th Century Coach Travel – Bianconi – Galway–Oughterard–Clifden”. Type: Secondary."},
 {"n":14,"html":"Villiers-Tuthill, K., <i>Beyond the Twelve Bens: A History of Clifden and District 1860–1923</i> (Connemara Girl Publications, 2006). Type: Secondary."},
 {"n":15,"html":"Baker, M. H. C., <i>Irish Railways since 1916</i> (Ian Allan, 1972). Type: Secondary."},
 {"n":16,"html":"Light Railways (Ireland) Act 1889 (52 &amp; 53 Vict. c. 66) and House of Commons debates, 1890–91. Type: Primary."},
 {"n":17,"html":"<i>Galway Express</i>, “Clifden Railway”, 4 April 1885. Type: Primary."},
]
write(ID, meta, body, tables, figures, refs, lead)
print('written', ID)
