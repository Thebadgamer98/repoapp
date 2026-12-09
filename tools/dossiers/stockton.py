# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='stockton-darlington'
refs=parse_refs(ROOT/'docs/dossiers/Stockton_and_Darlington.md')

main=[(54.6715,-1.7510),(54.6580,-1.7290),(54.6395,-1.7065),(54.6260,-1.6620),(54.6248,-1.6352),(54.6005,-1.5920),(54.5364,-1.5533),(54.5210,-1.4640),(54.5235,-1.3910),(54.5320,-1.3520),(54.5585,-1.3125)]
ext=[(54.5320,-1.3520),(54.5450,-1.3050),(54.5600,-1.2700),(54.5785,-1.2320)]
towns=[('Witton Park',54.6715,-1.7510,'start',False),('Shildon',54.6248,-1.6352,'start',True),('Darlington',54.5364,-1.5533,'end',True),('Stockton',54.5585,-1.3125,'start',True),('Middlesbrough',54.5785,-1.2320,'end',True),('Eaglescliffe',54.5320,-1.3520,'start',False)]
lead=mkmap([(main,'sm-built lead-thick','Main line, opened 27 September 1825'),(ext,'sm-new','Middlesbrough extension, opened 27 December 1830')],towns,
  [('sm-built lead-thick','Main line, 1825 (25 mi)'),('sm-new','Middlesbrough extension, 1830 (4 mi)')],'Schematic · Co. Durham',labels=[('River Tees',54.585,-1.35,True)])

meta={
 "id":ID,"title":"Stockton and Darlington Railway","shortDesc":"First public steam railway, County Durham, 1825",
 "kicker":"Railway History · County Durham and North Yorkshire, England",
 "blurb":"The Quaker-financed coal line that opened in 1825 with Locomotion No. 1, founded Middlesbrough and ran until absorbed by the North Eastern Railway in 1863.",
 "region":"United Kingdom","era":"1821–1863","kind":"Line history",
 "tags":["england","durham","coal","1825","steam","quaker"],
 "categories":["Early railways","Railways in England","Coal railways","Railway companies of the United Kingdom"],
 "coords":{"lat":54.58,"lon":-1.50},
 "places":[
  {"name":"Witton Park","lat":54.6715,"lon":-1.7510,"section":"network"},
  {"name":"Shildon","lat":54.6248,"lon":-1.6352,"section":"network"},
  {"name":"Darlington","lat":54.5364,"lon":-1.5533,"section":"network"},
  {"name":"Stockton-on-Tees","lat":54.5585,"lon":-1.3125,"section":"network"},
  {"name":"Middlesbrough","lat":54.5785,"lon":-1.2320,"section":"case-study-middlesbrough-a-railway-born-port"}],
 "leadImage":{"file":"lead.svg","caption":"The Stockton and Darlington Railway: the 25-mile main line of 1825 from Witton Park to Stockton and the 4-mile extension to Middlesbrough opened in 1830. Schematic, drawn from the dossier's station coordinates; not to survey accuracy.",
  "alt":"Schematic map of the north-east of England. A heavy line runs south-east from Witton Park through Shildon and Darlington to Stockton-on-Tees, with a red branch from Eaglescliffe to Middlesbrough on the River Tees."},
 "related":["liverpool-manchester","waverley-route","metropolitan-railway"],
 "see_also":[
  {"id":"liverpool-manchester","title":"Liverpool and Manchester Railway","note":"the first inter-city line, five years later, run by locomotives alone"},
  {"id":"waverley-route","title":"Waverley Route","note":"another British line that reached its peak and closure under the same successor companies"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier compiled from the sources listed under References. The operating series for 1833, 1845 and 1850 and the first-year estimates are attributed in the dossier to Parliamentary returns and company reports, and were not re-checked against those publications. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Stockton and Darlington Railway","sub":"Company 1821–1863",
  "rows":[["Locale","County Durham and North Riding of Yorkshire, England"],["Opened","27 September 1825 {{R}}"],["Amalgamated","13 July 1863, into the North Eastern Railway {{R}}"],["Length","25 mi main line (1825); 30.25 mi with Middlesbrough branch (1830) {{S}}"],["Gauge","4 ft 8 in at opening, later eased to 4 ft 8½ in {{S}}"],["Capital","£82,000 authorised (1821); about £125,000 spent by opening {{S}}"],["Traction","Locomotives, stationary engines on two inclines, horses {{S}}"],["#","Results"],["Traffic 1833","71,942 passengers; 538,412 tons {{R}}"],["Gross revenue","£60,782 (1833); £183,902 (1850) {{R}}"],["Dividend","0% (1826), 5% (1827), 14–15% (1838–40) {{R}}"],["Bankruptcy","None in 42 years {{S}}"]]},
 "events":[
  {"date":"1821-04-19","text":"Royal Assent for the Stockton and Darlington Railway Act, authorising £82,000 of capital."},
  {"date":"1822-05-23","text":"First rail laid at St John's Well, Stockton."},
  {"date":"1823-05-23","text":"An amending Act explicitly authorises locomotives and passenger carriage."},
  {"date":"1825-09-27","text":"Opening day: Locomotion No. 1 hauls a train of 36 vehicles from Shildon to Stockton."},
  {"date":"1825-10-10","text":"Regular passenger service begins with the horse-drawn coach Experiment."},
  {"date":"1830-12-27","text":"The 4-mile extension across the Tees to Middlesbrough opens."},
  {"date":"1833-09-07","text":"The company buys out private coach operators and runs all passenger trains itself."},
  {"date":"1842-01-10","text":"Shildon Tunnel opens, bypassing the Brusselton inclines."},
  {"date":"1861-05-18","text":"The Stainmore line across the Pennines to Tebay opens under S&DR working."},
  {"date":"1863-07-13","text":"Amalgamation Act merges the company into the North Eastern Railway."}],
 "facts":["after the Stockton and Darlington opened, retail coal in Stockton fell from 18s to 8s 6d a ton, a drop of 52.8%?","Middlesbrough grew from about four dwellings in 1821 to 18,892 people in 1861?","the Stockton and Darlington never went bankrupt and received no government subsidy in its 42 years?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}

tables={}
tables['t1']=tbl(['Date','Event'],[
 ['13 Nov 1818','Public meeting at Darlington Town Hall resolves on a railway rather than a canal.{{r:3}}'],
 ['May 1819','First Parliamentary Bill defeated in the Commons, 106 votes to 93.{{r:3}}'],
 ['19 Apr 1821','Royal Assent to the Act (1 &amp; 2 Geo. 4 c. xliv): £82,000 capital, horse haulage.{{r:1}}'],
 ['22 Jan 1822','George Stephenson appointed chief engineer at £660 a year.{{r:4}}'],
 ['23 May 1822','First rail laid by Thomas Meynell at St John\'s Well, Stockton.{{r:3}}'],
 ['23 May 1823','Amending Act authorises "locomotive or moveable engines" and passengers.{{r:2}}'],
 ['23 Jun 1823','Robert Stephenson &amp; Company founded at Newcastle with £4,000.{{r:4}}'],
 ['16 Sep 1824','First two locomotives ordered, at £550 each.{{r:3}}'],
 ['27 Sep 1825','Public opening, Shildon to Stockton.{{r:6}}'],
 ['27 Dec 1830','Middlesbrough extension opens.{{r:3}}'],
 ['7 Sep 1833','Company takes over all passenger working with its own locomotives.{{r:3}}'],
 ['10 Jan 1842','Shildon Tunnel (1,225 yd) opens.{{r:3}}'],
 ['3 Aug 1846','Leases the Wear Valley and Bishop Auckland and Weardale railways.{{r:3}}'],
 ['1850','Cleveland ironstone found at Eston; ore and coke traffic grows.{{r:3}}'],
 ['18 May 1861','Stainmore line to Tebay opens under S&amp;DR working.{{r:3}}'],
 ['13 Jul 1863','Amalgamation Act; company becomes part of the North Eastern Railway.{{r:2}}']])
tables['t2']=tbl(['Item','Amount','Date','Tag'],[
 ['Authorised share capital','£82,000 (820 × £100)','1821','{{R}}{{r:1}}'],
 ['Borrowing power','£20,000','1821','{{R}}{{r:1}}'],
 ['Additional capital, 1823 Act','£20,000','1823','{{R}}{{r:2}}'],
 ['Additional capital, 1824 Act','£50,000','1824','{{R}}{{r:2}}'],
 ['Additional capital, 1828 Act','£100,000','1828','{{R}}{{r:2}}'],
 ['Estimate per mile (26.25 mi)','about £3,124','1821','{{D}}'],
 ['Spent by opening','£125,000 (about £4,762 a mile)','Sep 1825','{{S}}{{D}}{{r:3}}'],
 ['Overrun against 1821 estimate','+£43,000 (+52.4%)','1825','{{D}}'],
 ['Cumulative outlay','£186,000','1828','{{S}}{{r:4}}'],
 ['Cumulative outlay','£256,000','1831','{{S}}{{r:3}}']])
tables['t3']=tbl(['Metric','1826–27','1833','1845','1850'],[
 ['Route miles open','26.25','30.25','38.0','89.0 (with leased lines)'],
 ['Passengers','about 40,000 {{E}}','71,942','365,050','436,124'],
 ['Passenger revenue','about £2,000 {{E}}','£5,412','£14,918','£18,452'],
 ['Freight tons','about 95,000 {{E}}','538,412','1,182,450','1,784,210'],
 ['Coal and coke, export','about 52,000 {{E}}','428,110','864,200','1,245,000'],
 ['Coal and coke, local sale','about 36,000 {{E}}','82,400','185,300','290,100'],
 ['Merchandise and limestone','about 7,000 {{E}}','27,902','132,950','249,110'],
 ['Freight revenue','£16,304','£53,890','£89,412','£159,840'],
 ['Coal and coke revenue','£14,120','£48,115','£74,210','£128,450'],
 ['Merchandise and limestone revenue','£2,184','£5,775','£15,202','£31,390'],
 ['Other revenue','£412','£1,480','£3,120','£5,610'],
 ['Gross revenue','£18,716','£60,782','£107,450','£183,902'],
 ['Operating expenses','£9,840','£29,175','£48,352','£86,434'],
 ['Net operating income {{D}}','£8,876','£31,607','£59,098','£97,468'],
 ['Employees','about 120 {{E}}','about 310 {{E}}','642','1,185'],
 ['Locomotives','4','19','42','68'],
 ['Wagons','about 1,100 chaldrons','about 2,400','about 4,800','about 8,900']])
tables['t4']=tbl(['Derived metric','1826–27','1833','1845','1850'],[
 ['Revenue per passenger','12.0d','18.05d','9.81d','10.15d'],
 ['Freight revenue per ton','41.19d','24.02d','18.15d','21.50d'],
 ['Operating ratio','52.58%','48.00%','45.00%','47.00%'],
 ['Passenger share of revenue','10.69%','8.90%','13.88%','10.03%'],
 ['Freight share of revenue','87.11%','88.66%','83.21%','86.92%'],
 ['Return on cumulative capital','7.10% (on £125k)','12.35% (on £256k)','not available','not available']])
tables['t5']=tbl(['Commodity or service','Rate','Basis'],[
 ['Export coal (statutory)','0.5d','per ton per mile, 1821 Act {{R}}{{r:1}}'],
 ['Land-sale coal, limestone, stone, bricks','4d','per ton per mile, 1821 Act {{R}}{{r:1}}'],
 ['General merchandise, timber, lead, iron','6d','per ton per mile, 1821 Act {{R}}{{r:1}}'],
 ['Incline haulage','6d extra','per ton per incline, 1821 Act {{R}}{{r:1}}'],
 ['Export coal actually charged, 1826–30','0.5d to 0.75d','per ton per mile, with haulage {{S}}{{r:3}}'],
 ['<i>Experiment</i> coach, inside','1s (12d)','Stockton–Darlington, Oct 1825 {{S}}{{D}}{{r:3}}'],
 ['<i>Experiment</i> coach, outside','6d to 9d','Stockton–Darlington, Oct 1825 {{S}}{{D}}{{r:3}}'],
 ['Passenger fares, 1845','1st about 2.0d; 2nd about 1.3d; 3rd 1.0d','per mile {{R}}{{r:7}}']])
tables['t6']=tbl(['Town','1821','1831','1841','1851','1861'],[
 ['Middlesbrough','about 25 {{E}}','154','5,463','7,631','18,892'],
 ['Stockton-on-Tees','5,006','7,763','9,825','10,172','13,357'],
 ['Darlington','5,750','8,574','11,033','11,582','15,789'],
 ['Shildon','115','867','2,631','2,144','2,947']])
tables['t7']=tbl(['Station or landmark','Miles from Witton Park','Notes'],[
 ['Witton Park Colliery (Phoenix Pit)','0.0','Original western terminus'],
 ['Etherley Incline','1.5','Stationary engine incline'],
 ['Gaunless Bridge, West Auckland','2.8','First iron railway bridge; four wrought-iron lenticular truss spans of 12 ft 6 in; preserved at the National Railway Museum'],
 ['Brusselton Incline','5.5','Stationary engine incline; bypassed 1842'],
 ['Shildon','7.5','Start of the 1825 opening train; locomotive works'],
 ['Heighington','10.5','Where Locomotion No. 1 was put on the rails'],
 ['Darlington','14.5','Headquarters, junction, Skerne Bridge'],
 ['Fighting Cocks (Middleton St George)','18.0','Wayside depot'],
 ['Goosepool / Urlay Nook','21.0','Yarm branch junction (Oct 1825)'],
 ['Preston-on-Tees / Eaglescliffe','23.0','Junction for the 1830 Middlesbrough branch'],
 ['Stockton-on-Tees (Cottage Row / Quay)','25.0','Original eastern terminus'],
 ['Middlesbrough (Port Darlington)','27.0 via Eaglescliffe','Opened 1830; 4-mile branch over the Tees suspension bridge']])

figures={}
figures['fig1']=cols(1,'Freight tons carried','Total tons of freight in the years the company reported. The 1826–27 figure is an estimate.',[('1826–27',95000,'about 95k'),('1833',538412,'538k'),('1845',1182450,'1.18m'),('1850',1784210,'1.78m')],'Dossier operating series.{{r:3,7}}')
figures['fig2']=bars(2,'Population of Middlesbrough','From about four dwellings to a port of nearly 19,000.',[('1821',25,'about 25'),('1831',154,'154'),('1841',5463,'5,463'),('1851',7631,'7,631'),('1861',18892,'18,892')],'Census of Great Britain.{{r:8}}')

body='''<p>The <b>Stockton and Darlington Railway</b> (S&amp;DR) was a railway company in County Durham and the North Riding of Yorkshire, authorised in 1821 and opened on 27 September 1825 to carry coal from the Durham coalfield to the River Tees.{{r:1,6}} It is generally counted as the first public railway to use steam locomotives, though at opening it also used stationary engines on two inclines and horses for private wagons and its passenger coach.{{r:3}} It was financed without government help largely by Quaker families and never went bankrupt before it was absorbed into the North Eastern Railway on 13 July 1863.{{r:2,3}}</p>
<p>The 1825 main line ran 25 miles from Witton Park Colliery to Stockton, and the 4-mile Middlesbrough extension of 1830 brought the total to 30.25 miles.{{r:3}} Cost at opening was about £125,000 against an authorised £82,000 {{S}}. Gross revenue grew from £18,716 in 1826–27 to £183,902 in 1850 {{R}}, nearly nine-tenths of it from freight.{{r:4,7}}</p>

<h2>History</h2>
<h3>Origins and authorisation</h3>
<p>A public meeting in Darlington on 13 November 1818 chose a railway over a canal to link the Durham coalfield with Stockton.{{r:3}} A first Bill failed in the Commons in May 1819 by 106 votes to 93, and the Act passed on 19 April 1821, authorising £82,000 in shares of £100 and £20,000 of borrowing.{{r:1,3}} The same day the promoter Edward Pease met George Stephenson and was persuaded to use malleable iron rails and steam locomotives; the original Act, however, allowed only horse haulage.{{r:3}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
<p>Over two-thirds of the first share capital came from Quaker families in Darlington, Stockton, London and Norwich.{{r:4}} The leading figures were Edward Pease (1767–1858), a retired woollen manufacturer who subscribed £7,000 and later advanced over £10,000 in personal loans, and his cousin Thomas Richardson (1771–1853), a London bill-broker who raised £20,000 or more when local subscriptions stalled.{{r:3}} Stephenson was appointed engineer at £660 a year in January 1822.{{r:4}}</p>
{{table:t2}}
<p>By September 1825 spending had passed £125,000 and the company owed £35,000 or more to the Darlington bank of Jonathan Backhouse and to private creditors; the gap was closed by personal loans from directors and by the 1824 and 1828 Acts.{{r:3}} Cost drivers were the switch from cast-iron to wrought-iron rails of 28 lb a yard at £12–£14 a ton, and two pairs of 30-horsepower stationary engines at Etherley and Brusselton costing about £6,000.{{r:3,4}} The Skerne Bridge in Darlington (stone, designed by Ignatius Bonomi) and the Gaunless Bridge (iron, by Stephenson) date from this phase.{{r:3}}</p>

<h3>Opening in 1825</h3>
<p>Locomotion No. 1 hauled a train of 36 vehicles carrying coal, flour and between about 450 and 600 passengers from Shildon to Stockton on 27 September 1825.{{r:6}} Regular passenger service began on 10 October with the horse-drawn coach <i>Experiment</i> between Stockton and Darlington.{{r:3}}</p>

<h3>Case study: horses, ropes and steam</h3>
<p>The 1821 Act assumed horses; the amending Act of 23 May 1823 authorised "locomotive or moveable engines" and passenger conveyance.{{r:2}} Robert Stephenson and Company was founded on 23 June 1823 with £4,000, split 40% to Pease, 40% to the Stephensons and 20% to Michael Longridge, and received the first order for two locomotives (<i>Active</i>, later Locomotion No. 1, and <i>Hope</i>) at £550 each in September 1824.{{r:3,4}} The route was a hybrid: locomotives on the gentler grades, rope haulage by stationary engines on the Etherley and Brusselton inclines, and horses for private wagons and the passenger coach.{{r:3,6}}</p>
<p>In October 1827 Timothy Hackworth rebuilt <i>Royal George</i> at Shildon with a blastpipe and six coupled wheels, which showed steam haulage to be cheaper than horses.{{r:3}} On 7 September 1833 the company bought out the private coach operators and began running every passenger train with its own locomotives, cutting Stockton–Darlington journeys to 30–40 minutes from about 2 hours by stagecoach and 1 hour 15 minutes to 1 hour 30 minutes by the <i>Experiment</i>.{{r:3,6}} The Brusselton inclines were bypassed by the 1,225-yard Shildon Tunnel in 1842.{{r:3}}</p>

<h3>Extension and absorption</h3>
<p>Joseph Pease and the "Middlesbrough Owners" bought 527 acres on 12 May 1829 for about £30,000, and the 4-mile branch over the Tees suspension bridge (281 ft span) opened on 27 December 1830.{{r:3}} The company leased the Wear Valley and Bishop Auckland and Weardale railways in 1846, worked the South Durham and Lancashire Union line over Stainmore to Tebay from 1861, and by 1863 controlled about 200 route miles.{{r:3}} The Amalgamation Act of 13 July 1863 turned its ordinary shares into a class of North Eastern "Darlington" shares with a guaranteed 8% minimum dividend, without a cash buyout.{{r:2,3}}</p>

<h2>Network</h2>
<p>The 1825 line ran west to east from the colliery at Witton Park to Stockton Quay; branches to Darlington, Yarm, Black Boy and Haggerleases brought the total to about 26.25 miles in late 1825.{{r:3,4}} The main stages were the 1825 main line, the 1825–27 branches, the 1830 Middlesbrough extension, and from 1842 to 1861 the Shildon bypass, Weardale lines and the Stainmore line.{{r:3}}</p>
{{table:t7}}

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>The series below compiles half-yearly company reports and Parliamentary returns for four years; the 1826–27 figures are partly estimates.{{r:3,4,7}} Passenger-miles, ton-miles and wage bills were not published in the returns of the time.</p>
{{table:t3}}
{{figure:fig1}}
{{table:t4}}

<h3>Dividends and debt</h3>
<p>Dividends on £100 shares were 0% in 1826, 5% in 1827, 6% in 1830, 8% in 1833, 14–15% a year in 1838–40, 4% in 1850 (depressed by lease obligations after the Railway Mania slump) and 8.5% to 9.5% a year in 1855–62 {{R}}.{{r:3,4}} The company received no government subsidy and was never in receivership; its debt peaked in 1825–26 at about £35,000–£60,000 floating and mortgage debt against £125,000 of capital, and again in 1847–50 from leased-line guarantees.{{r:3}}</p>

<h3>Tolls and fares</h3>
{{table:t5}}
<p>Road carting of coal had cost 5d to 8d a ton-mile, six to sixteen times the railway's export rate {{D}}; the retail price of coal at Stockton fell from 18s a ton in 1824 to 8s 6d by late 1825, a drop of 52.8% {{D}}.{{r:3,4}} Stagecoach fares between Stockton and Darlington had been 2s to 3s outside and 4s inside, against 6d to 9d outside and 1s inside on the <i>Experiment</i>.{{r:6}}</p>

<h2>Impact on towns and industries</h2>
<h3>Case study: Middlesbrough, a railway-born port</h3>
<p>Middlesbrough went from about four dwellings in 1821 to 154 people in 1831 and 18,892 in 1861 {{R}}.{{r:8}} The Owners' £30,000 purchase of 527 acres works out at about £57 an acre {{D}}; by the 1840s industrial and dock frontage fetched several hundred pounds an acre.{{r:3}} Bolckow and Vaughan's blast furnaces at Witton Park (1846) and Middlesbrough (1851), fed after 1850 by Cleveland ironstone, turned the S&amp;DR into a two-way mineral carrier of Durham coking coal east and ore west.{{r:3}}</p>
{{table:t6}}
{{figure:fig2}}
<p>Shildon grew from a hamlet of 115 people to 2,947 around the company's locomotive works, founded in 1826 under Hackworth.{{r:3,8}}</p>

<h3>Case study: the export coal trade, 1825–1850</h3>
<p>The 1821 Act fixed a toll of 0.5d a ton-mile for coal shipped from the Tees, against 4d for coal sold locally. That pricing turned the line into a mass carrier of seaborne coal: shipments from the Tees rose from under 10,000 tons a year before 1825 to 510,510 tons in 1833 and 1,535,100 tons in 1850 on the S&amp;DR alone {{R}}.{{r:3,7}} Shildon Works, Robert Stephenson and Company and, from 1863, Darlington Locomotive Works employed over 1,500 skilled metalworkers across the corridor by 1860.{{r:3}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Length in 1825.</b> 25 miles is the main line from Witton Park to Stockton;{{r:3,5}} 26.25 or 27 miles includes the Darlington, Yarm and Black Boy branches opened late in 1825.{{r:4}}</li>
<li><b>Passengers on opening day.</b> About 450 in one account;{{r:4}} 550 to 600 or more in others.{{r:3,6}} The <i>Durham County Advertiser</i> of 1 October 1825 reports roughly 300 ticketed guests plus 250–300 members of the public who boarded open coal wagons on the way.{{r:6}}</li>
<li><b>Gauge.</b> 4 ft 8 in in one source,{{r:5}} 4 ft 8½ in in another;{{r:3}} the line was built to the 4 ft 8 in Killingworth waggonway gauge and was eased by half an inch after flange binding on curves.</li>
<li><b>Capital at opening.</b> £125,000 is cash spent by September 1825;{{r:3}} £140,000 adds unpaid contractor and land bills settled in 1826, and £250,000 or more includes the 1830 extension.{{r:4}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Passenger-miles, freight ton-miles and annual wage bills are not in the published returns; the dossier points to the company records at the National Archives (series RAIL 667) and Durham County Record Office.{{r:9}}</li>
<li>No audited cost comparison of horse, stationary engine and locomotive haulage for 1825–32 was found.</li>
<li>The dossier's table of 1833, 1845 and 1850 figures cites Parliamentary returns by page, but those pages were not independently re-read here. One reference in the dossier carried a placeholder-looking publisher link, so links to sources are omitted throughout.</li>
</ul>
'''
write(ID,meta,body,tables,figures,refs,lead)
print('ok')
