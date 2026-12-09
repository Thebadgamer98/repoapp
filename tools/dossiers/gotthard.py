# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='gotthardbahn'
refs=parse_refs(ROOT/'docs/dossiers/Gottahard_railway_dossier.md')
st=[(47.0956,8.4586),(47.0492,8.5494),(47.0264,8.6347),(46.9997,8.6047),(46.9019,8.6242),(46.8806,8.6344),(46.8203,8.6514),(46.7689,8.6708),(46.7378,8.6319),(46.7075,8.6008),(46.6661,8.5864)]
st2=[(46.5275,8.6086),(46.5064,8.6939),(46.4892,8.7453),(46.4778,8.7989),(46.4400,8.8394),(46.4017,8.8758),(46.3783,8.9114),(46.3519,8.9739),(46.1956,9.0294),(46.1258,8.9239),(46.0056,8.9472),(45.9539,8.9469),(45.8692,8.9839),(45.8322,9.0314)]
tun=[(46.6661,8.5864),(46.5275,8.6086)]
towns=[('Immensee',47.0956,8.4586,'start',False),('Arth-Goldau',47.0492,8.5494,'start',False),('Flüelen',46.9019,8.6242,'end',False),('Erstfeld',46.8203,8.6514,'start',False),('Wassen',46.7075,8.6008,'end',False),('Göschenen',46.6661,8.5864,'end',True),('Airolo',46.5275,8.6086,'end',True),('Biasca',46.3519,8.9739,'start',False),('Bellinzona',46.1956,9.0294,'start',True),('Lugano',46.0056,8.9472,'end',True),('Chiasso',45.8322,9.0314,'start',True)]
lead=mkmap([(st,'sm-built lead-thick','Main line north of the tunnel'),(st2,'sm-built lead-thick','Main line south of the tunnel'),(tun,'sm-new','Gotthard Tunnel, 14,998 m')],towns,
 [('sm-built lead-thick','Main line, 206 km'),('sm-new','Gotthard Tunnel, 15 km')],'Schematic · Switzerland',shift=(35,0),kw=150)
meta={"id":ID,"title":"Gotthard Railway","shortDesc":"Swiss Alpine railway through the Gotthard Tunnel, 1882",
 "kicker":"Railway History · Switzerland and Italy",
 "blurb":"The international Alpine line from Immensee to Chiasso, built by a private company on Swiss, Italian and German subsidies, opened through the 15 km Gotthard Tunnel in 1882 and nationalised in 1909.",
 "region":"Switzerland","era":"1863–1909","kind":"Line history",
 "tags":["switzerland","alps","tunnel","transit","subsidy"],
 "categories":["Mountain railways","Railways in Switzerland","International railways","Railway tunnels"],
 "coords":{"lat":46.65,"lon":8.60},
 "places":[{"name":"Göschenen","lat":46.6661,"lon":8.5864,"section":"case-study-the-1876-cost-crisis"},{"name":"Airolo","lat":46.5275,"lon":8.6086,"section":"network"},{"name":"Wassen","lat":46.7075,"lon":8.6008,"section":"network"},{"name":"Bellinzona","lat":46.1956,"lon":9.0294,"section":"impact-on-towns-and-industries"},{"name":"Chiasso","lat":45.8322,"lon":9.0314,"section":"network"},{"name":"Lucerne","lat":47.0502,"lon":8.3093,"section":"impact-on-towns-and-industries"}],
 "leadImage":{"file":"lead.svg","caption":"The Gotthard Railway main line from Immensee to Chiasso (206 km), with the 15 km Gotthard Tunnel between Göschenen and Airolo. Schematic, drawn from the dossier's station coordinates.",
 "alt":"Schematic map of Switzerland's Gotthard line running south from Immensee near Lucerne through Flüelen, Erstfeld, Wassen, Göschenen, a red tunnel to Airolo, then Biasca, Bellinzona, Lugano and Chiasso on the Italian border."},
 "related":["liverpool-manchester","stockton-darlington"],
 "see_also":[{"id":"liverpool-manchester","title":"Liverpool and Manchester Railway","note":"a private line built with far less public money"},{"id":"stockton-darlington","title":"Stockton and Darlington Railway","note":"an early line also built mostly by private capital"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Operating figures are mostly available for 1883 only; commodity, staff and wage series were not found. Stage costs and death counts differ between sources. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Gotthard Railway","sub":"Gotthardbahn-Gesellschaft 1871–1909",
  "rows":[["Locale","Cantons of Lucerne, Zug, Schwyz, Uri and Ticino, Switzerland; border at Chiasso"],["Main line","Immensee–Chiasso, 206 km {{S}}"],["Network","263 km conceded; 240 km open in 1882 {{S}}"],["Tunnel","Göschenen–Airolo, 14,998 m {{R}}"],["Gauge","1,435 mm {{R}}"],["Opened","1874 (Ticino sections); 1 January 1882 (tunnel); 1 June 1882 (through service) {{R}}"],["Traction","Steam to 1920; 15 kV 16⅔ Hz AC from 1920–22 {{R}}"],["Cost to 1882","CHF 238 million (1869 estimate 187 million) {{S}}"],["Subsidies","CHF 113 million from Italy, Germany and Switzerland {{R}}"],["Nationalised","1 May 1909, into SBB/CFF/FFS {{R}}"],["Tunnel deaths","177 in the tunnel; 199 with access ramps {{R}}"]]},
 "events":[{"date":"1863-08-07","text":"The Gotthard Association is formed in Lucerne to promote an Alpine rail crossing."},{"date":"1869-10-15","text":"Switzerland and Italy sign the Gotthard State Treaty in Bern."},{"date":"1871-12-06","text":"The Gotthardbahn-Gesellschaft is constituted in Lucerne with Alfred Escher as president."},{"date":"1872-09-13","text":"Excavation of the Gotthard Tunnel begins at Airolo."},{"date":"1874-12-20","text":"The Lugano–Chiasso section opens."},{"date":"1875-07-27","text":"Italian tunnel miners strike at Göschenen; four workers are killed when the militia intervenes."},{"date":"1878-03-12","text":"Supplementary treaty adds CHF 28 million in subsidies."},{"date":"1879-07-19","text":"Contractor Louis Favre dies inside the Gotthard Tunnel."},{"date":"1880-02-29","text":"The Gotthard Tunnel breakthrough is achieved at 11:15."},{"date":"1882-01-01","text":"The Gotthard Tunnel opens for regular service."},{"date":"1882-06-01","text":"Through traffic begins on the Immensee–Chiasso main line."},{"date":"1909-05-01","text":"The Swiss Confederation takes the Gotthardbahn into the SBB."}],
 "facts":["the Gotthard Tunnel was 14,998 m long and cost CHF 66.7 million, against a contract cap of CHF 50 million?","a Gotthard Tunnel survey estimate of CHF 187 million grew to CHF 238 million by the 1882 opening?","crossing the Gotthard fell from 14 to 16 hours by stagecoach to about 2.5 hours by train?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['7 Aug 1863','Fifteen cantons and two railway companies form the Gotthard Association in Lucerne.{{r:3}}'],
 ['15 Sep–13 Oct 1869','International Gotthard Conference in Bern.{{r:1,6}}'],
 ['15 Oct 1869','Swiss–Italian treaty fixes a CHF 85 million subvention package.{{r:1}}'],
 ['28 Oct 1871','German Empire accedes, taking CHF 20 million.{{r:1}}'],
 ['6 Dec 1871','Company constituted in Lucerne; Alfred Escher president.{{r:2,6}}'],
 ['7 Aug 1872','Tunnel contract awarded to Louis Favre of Geneva.{{r:2,6}}'],
 ['13 Sep and 24 Oct 1872','Excavation starts at Airolo and Göschenen.{{r:2,6}}'],
 ['6 and 20 Dec 1874','Biasca–Bellinzona–Locarno and Lugano–Chiasso open.{{r:2,3}}'],
 ['27–28 Jul 1875','Miners\' strike at Göschenen; four killed.{{r:3,8}}'],
 ['Feb–Mar 1876','Revised estimates reveal a CHF 102 million shortfall.{{r:2,6}}'],
 ['4–12 Jun 1877','Second International Conference in Lucerne.{{r:5,6}}'],
 ['12 Mar 1878','Supplementary treaty adds CHF 28 million.{{r:5}}'],
 ['2 Jul 1878','Escher resigns as president.{{r:3,6}}'],
 ['19 Jul 1879','Favre dies in the tunnel.{{r:2,6}}'],
 ['29 Feb 1880','Tunnel breakthrough, 11:15.{{r:2,6}}'],
 ['1 Jan 1882','Tunnel opens for regular service.{{r:2,3}}'],
 ['10 Apr 1882','Monte Ceneri line and Cadenazzo–Pino open.{{r:2,3}}'],
 ['1 Jun 1882','Through service on Immensee–Chiasso.{{r:2,3}}'],
 ['1 Jun 1897','Lucerne–Immensee and Zug–Arth-Goldau feeders open.{{r:2,3}}'],
 ['1 May 1909','Nationalised into SBB/CFF/FFS.{{r:3,7}}']])
T['t2']=tbl(['Item','Amount (CHF)','Date','Tag'],[
 ['Conference estimate, 263 km network','187,000,000','Oct 1869','{{R}}{{r:1,6}}'],
 ['Hellwag revised estimate','289,000,000','Feb 1876','{{R}}{{r:2,6}}'],
 ['Reduced budget, Lucerne Conference','227,000,000','Jun 1877','{{R}}{{r:5,6}}'],
 ['Actual cost to 1882 opening','about 238,000,000','1882','{{S}}{{r:3,4}}'],
 ['Gotthard Tunnel contract cap','50,000,000','7 Aug 1872','{{R}}{{r:2,6}}'],
 ['Gotthard Tunnel actual cost','66,700,000','1882','{{S}}{{r:3,9}}'],
 ['Cost per km, 1882 network (240 km)','991,667','1882','{{D}}'],
 ['Cost per km, tunnel (14.998 km)','4,447,260','1882','{{D}}']])
T['t3']=tbl(['Source','Amount (CHF)','Terms'],[
 ['1869 treaty subsidies, total','85,000,000','Non-repayable; share in dividends above 7% {{R}}{{r:1}}'],
 ['Italy (1869)','45,000,000','52.94% {{D}}'],
 ['Swiss cantons and railway companies (1869)','20,000,000','23.53% {{D}}; nothing from the Confederation'],
 ['German Empire (1871)','20,000,000','23.53% {{D}}'],
 ['Share capital (1871)','34,000,000','68,000 shares at CHF 500 {{R}}{{r:2,6}}'],
 ['Mortgage bonds (1871)','68,000,000','5%, placed by a German–Swiss–Italian bank consortium {{R}}{{r:2,6}}'],
 ['1878 supplementary subsidies, total','28,000,000','Treaty of 12 March 1878 {{R}}{{r:5}}'],
 ['Italy (1878)','10,000,000','35.71% {{D}}'],
 ['Germany (1878)','10,000,000','35.71% {{D}}'],
 ['Switzerland (1878)','8,000,000','Confederation 4.5m, cantons 2.0m, SCB and NOB 1.5m'],
 ['All subsidies, 1869 and 1878','113,000,000','Italy 55m, Germany 30m, Switzerland 28m {{D}}'],
 ['Extra private capital (1879)','12,000,000','Rescue plan {{S}}{{r:6}}']])
T['t4']=tbl(['Metric','1882 (Jun–Dec)','1883','1884','1885'],[
 ['Route length operated','240 km','240 km','240 km','240 km'],
 ['Passengers','about 631,000','1,039,000','not found','not found'],
 ['Passenger revenue','not found','about CHF 4,600,000','not found','not found'],
 ['Freight (tonnes)','about 246,000','485,000','not found','not found'],
 ['Freight revenue','not found','about CHF 5,500,000','not found','not found'],
 ['Total operating revenue','CHF 5,650,000','CHF 10,690,000','CHF 10,330,000','CHF 10,630,000'],
 ['Operating expenses','not found','CHF 5,090,000','not found','not found'],
 ['Net operating income {{D}}','not found','CHF 5,600,000','not found','not found'],
 ['Locomotives','about 81 steam locomotives in the initial 1882 fleet','','','']])
T['t5']=tbl(['Derived metric (1883)','Result'],[
 ['Operating ratio','47.61% (5.09m / 10.69m)'],['Passenger and freight revenue share','45.54% / 54.46%, excluding miscellaneous revenue'],['Return on total construction capital','2.35% (5.6m / 238m)'],['Return on private capital only','4.91% (5.6m / 114m, before bond interest)']])
T['t6']=tbl(['Place','1870','1880','1888','1900'],[
 ['Lucerne','14,524','17,850','20,314','29,255'],['Altdorf','2,724','2,901','2,542','3,117'],['Göschenen','377','2,992','762','773'],['Andermatt','685','739','745','818'],['Airolo','1,624','3,674','1,648','1,628'],['Bellinzona','2,501','2,436','3,290','4,949'],['Lugano','6,024','6,129','7,121','9,394'],['Chiasso','1,561','1,687','2,135','3,700']])
T['t7']=tbl(['Station','km from Immensee','Opened'],[
 ['Immensee','0','1 Jun 1882'],['Arth-Goldau','9','1 Jun 1882'],['Schwyz (Seewen)','17','1 Jun 1882'],['Brunnen','21','1 Jun 1882'],['Flüelen','33','1 Jun 1882'],['Altdorf','36','1 Jun 1882'],['Erstfeld','43','1 Jun 1882'],['Amsteg-Silenen','48','1 Jun 1882'],['Gurtnellen','56','1 Jun 1882'],['Wassen','64','1 Jun 1882'],['Göschenen','72','1 Jan 1882'],['Airolo','88','1 Jan 1882'],['Ambrì-Piotta','95','1 Jun 1882'],['Rodi-Fiesso','100','1 Jun 1882'],['Faido','108','1 Jun 1882'],['Lavorgo','115','1 Jun 1882'],['Giornico','123','1 Jun 1882'],['Bodio','127','1 Jun 1882'],['Biasca','133','6 Dec 1874'],['Bellinzona','152','6 Dec 1874'],['Giubiasco','155','6 Dec 1874'],['Rivera-Bironico','167','10 Apr 1882'],['Lugano','181','20 Dec 1874'],['Melide','188','20 Dec 1874'],['Mendrisio','199','20 Dec 1874'],['Chiasso','206','20 Dec 1874']])
F={}
F['fig1']=bars(1,'Subsidies by country','Total government subsidies of CHF 113 million, 1869 and 1878, in millions of francs.',[('Italy',55,'CHF 55m'),('Germany',30,'CHF 30m'),('Switzerland',28,'CHF 28m')],'1869 and 1878 treaties.{{r:1,5}}')
F['fig2']=cols(2,'Population of Göschenen','The north portal town swelled during tunnel works and shrank after opening.',[('1870',377,'377'),('1880',2992,'2,992'),('1888',762,'762'),('1900',773,'773')],'Federal census.{{r:12}}')
body='''<p>The <b>Gotthard Railway</b> (German <i>Gotthardbahn</i>) was an Alpine standard-gauge railway from Immensee in the canton of Schwyz to Chiasso on the Italian border, built and run from 1871 to 1909 by the private Gotthardbahn-Gesellschaft.{{r:2,3}} Its core is the 14,998 m Gotthard Tunnel between Göschenen and Airolo, which opened on 1 January 1882, and the 206 km main line carried through traffic from 1 June 1882.{{r:2,3}}</p>
<p>It was financed by CHF 113 million of subsidies from Italy, Germany and Switzerland on top of private shares and bonds {{R}}.{{r:1,5}} Costs ran far over the 1869 estimate of CHF 187 million, to about CHF 238 million by the opening {{S}}, and the company was rescued without bankruptcy in 1878.{{r:3,4,5}} The Swiss Confederation took it over on 1 May 1909.{{r:3,7}}</p>

<h2>History</h2>
<h3>Treaties and company</h3>
<p>Fifteen cantons and two railway companies formed the Gotthard Association in Lucerne on 7 August 1863. An international conference in Bern in September and October 1869 led to the Swiss–Italian treaty of 15 October 1869, which fixed CHF 85 million of subsidies; Germany acceded on 28 October 1871 and took CHF 20 million.{{r:1,3,6}} The company was constituted in Lucerne on 6 December 1871 under Alfred Escher, with 68,000 shares of CHF 500 and CHF 68 million of 5% bonds.{{r:2,6}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
{{table:t2}}
{{table:t3}}
{{figure:fig1}}
<p>The tunnel contract went to the Geneva contractor Louis Favre on 7 August 1872 with a cost cap of CHF 50 million; the actual cost was CHF 66.7 million with geological overruns and the settlement of Favre's estate.{{r:2,3,6,9}} Water inflows of 230 to 348 litres a second at the Airolo heading and a high-pressure fault zone about 2.8 km from the north portal crushed timbering and granite lining; air temperatures in the heading reached 30.8 to 34 °C at near 100% humidity, and miners suffered widely from hookworm anaemia.{{r:2,9,10}} Official counts record 177 deaths in the tunnel in 1872–81 and 22 more on the access ramps, 199 in all {{D}}; modern labour histories put total deaths at about 200 to 310 when disease deaths among repatriated workers are included {{S}}.{{r:2,3,8,9}}</p>

<h3>Case study: the 1876 cost crisis</h3>
<p>In February 1876 the engineer Konrad Wilhelm Hellwag, successor to Robert Gerwig (resigned 1875), submitted revised estimates of CHF 289 million, a CHF 102 million shortfall against 1869 {{D}}.{{r:2,6}} Costs had risen with the tunnel geology, design changes to the spiral tunnels on the Wassen and Biaschina ramps, and inflation after the Franco-Prussian War; shares of CHF 500 fell below CHF 200 in 1876–77.{{r:3,6}} A second conference in Lucerne in June 1877 cut the budget to CHF 227 million by deferring the Lucerne–Immensee, Zug–Arth-Goldau and Giubiasco–Lugano lines, and the supplementary treaty of 12 March 1878 added CHF 28 million of subsidies.{{r:5,6}} Escher resigned on 2 July 1878; the plan also deferred about CHF 34 million of work and raised CHF 12 million of fresh private capital in 1879.{{r:5,6}}</p>
<p>Earlier, on 27–28 July 1875, Italian miners at Göschenen struck over wages, deductions and air quality; the cantonal militia suppressed the strike and four workers were killed.{{r:3,8}}</p>

<h3>Opening</h3>
<p>The tunnel breakthrough came at 11:15 on 29 February 1880, seven months after Favre died inside the tunnel on 19 July 1879.{{r:2,6}} Regular service through the tunnel began on 1 January 1882, the Monte Ceneri line on 10 April and through traffic on 1 June, with inaugural festivities in Lucerne and Milan on 22–25 May.{{r:2,3,6}}</p>

<h2>Network</h2>
<p>The main line runs 206 km from Immensee to Chiasso, with Ticino branches from Giubiasco to Locarno (21 km, 1874) and from Cadenazzo to Pino (16 km, 1882).{{r:2,3}} The northern ramp from Erstfeld climbs at 26–27‰ with helper locomotives.{{r:2}}</p>
{{table:t7}}
<ul>
<li><b>Gotthard Tunnel</b>, 14,998 m, double track, summit 1,151 m above sea level; later geodetic measurement gives 15,003 m.{{r:2,3,9}}</li>
<li><b>Seven spiral tunnels:</b> Pfaffensprung (1,476 m), Wattinger (1,084 m) and Leggistein (1,090 m) in the north; Freggio (1,568 m), Prato (1,560 m), Pianotondo (1,508 m) and Travi (1,547 m) in the south.{{r:2,9}}</li>
<li><b>Monte Ceneri Tunnel</b>, 1,675 m. <b>Bridges:</b> Kerstelenbach near Amsteg (128 m long, 53 m high), Middle Meienreuss near Wassen (71 m high) and the 817 m Melide causeway across Lake Lugano.{{r:2,9}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>Only a few years are available. Rows not found in the sources used are marked, not estimated.</p>
{{table:t4}}
{{table:t5}}
<h3>Dividends and nationalisation</h3>
<p>Dividends were 2.5% for part of 1882, 2.5% to 3.5% in 1883–84, and 6% to 7% by the 1890s, at which point the 1869 treaty gave the subsidy states half of surplus profits above 7%.{{r:1,3}} The Federal Buyback Act of 15 October 1897 was approved by referendum on 20 February 1898 and took effect on 1 May 1909; the Confederation assumed bonded debt of about CHF 117 million and paid shareholders compensation settled by the Federal Supreme Court (final sum not found).{{r:7}} Germany and Italy signed a new Gotthard Convention on 13 October 1909 waiving their CHF 113 million subsidy claims in return for permanent most-favoured transit tariffs.{{r:3,7}} Electrification at 15 kV 16⅔ Hz AC came in 1920–22.{{r:3}}</p>
<h3>Fares and rates</h3>
<ul>
<li><b>Treaty maximum fares per passenger-km (1869):</b> first class 10 centimes, second 7, third 5, with a mountain surcharge of up to 50% on gradients of 15‰ or more.{{r:1}}</li>
<li><b>Treaty maximum freight per tonne-km:</b> express 45 centimes, ordinary 14.5 down to 5 for coal, ore, stone and timber; the surcharge fell to 35% in 1913 and was phased out in 1920 under the 1909 convention.{{r:1,3}}</li>
<li><b>Against the Gotthardpost coach</b> (Flüelen–Como, 22–26 hours in summer, about CHF 35–42): express trains took about 6.5–7.5 hours Lucerne–Chiasso at about CHF 22–25 second class {{S}}.{{r:3,11}}</li>
</ul>

<h2>Impact on towns and industries</h2>
<p>Travel between Flüelen and Bellinzona fell from 14–16 hours over the 2,106 m pass to about 2.5 hours by train {{S}}.{{r:3,11}}</p>
{{table:t6}}
<h3>Case study: the portal towns, Göschenen and Airolo</h3>
<p>Göschenen grew from 377 people in 1870 to 2,992 in 1880, up 693.6% {{D}}, then fell to 762 by 1888; Airolo rose from 1,624 to 3,674 (+126.2% {{D}}) and fell back to 1,648. Italian migrants made up the majority of the 1880 population.{{r:9,12}}</p>
{{figure:fig2}}
<h3>Case study: tourism against the pass</h3>
<p>Lucerne's arrivals grew from about 100,000 in 1880 to over 250,000 by 1900 {{S}} and its population from 17,850 to 29,255; Lugano became a lake resort. Andermatt and the Urseren valley, bypassed by the tunnel, saw the carriage trade collapse in 1882–90.{{r:3,11,12}}</p>
<h3>Industry</h3>
<p>German coal imports into Italy via Chiasso and Pino exceeded 500,000 tonnes a year by the late 1880s {{S}}.{{r:3}} The Bellinzona repair workshops (1889) became Ticino's largest industrial employer and Bellinzona grew from 2,436 to 4,949 people in 1880–1900.{{r:3,12}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Tunnel length.</b> 14,912 m (1869–72 survey),{{r:1}} 14,998 m (company reports after breakthrough){{r:2}} and 15,003 m (later SBB re-measurement).{{r:3}}</li>
<li><b>Deaths.</b> 177 in the tunnel,{{r:2}} 199 with the access ramps,{{r:3,9}} and 200 to 310 in modern estimates that include disease.{{r:8}}</li>
<li><b>Total cost.</b> CHF 227 million (1877 budget),{{r:5}} CHF 238 million (to 1882),{{r:3,4}} and about CHF 271 to 290 million by 1897–1908 after the feeder lines and double-tracking.{{r:3,4}}</li>
<li><b>Network length.</b> 263 km conceded, 240 km open in 1882 and 206 km for the Immensee–Chiasso main line.{{r:3,4}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Commodity tonnages, transit flows, passenger-kilometres, ton-kilometres, staff numbers, wages, the annual dividend series for 1882–1908, decimal station distances and the 1882 passenger tariff were not found. The dossier points to the Gotthardbahn annual reports, the Swiss railway statistics, SBB Historic and the Bundesblatt of 1909–11.{{r:2,4,7}}</li>
<li>Passenger revenue, freight revenue and expenses are given for 1883 only and come from secondary summaries.</li>
<li>The 1913 and 1920 surcharge changes and the pre-1882 coach fares rest on secondary sources.</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
