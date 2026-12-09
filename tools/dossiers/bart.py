# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='bart'
refs=parse_refs(ROOT/'docs/dossiers/bart_dossier.md')
SF=[(37.7061,-122.4691),(37.7216,-122.4475),(37.7331,-122.4338),(37.7525,-122.4181),(37.7651,-122.4197),(37.7797,-122.4141),(37.7845,-122.4079),(37.7894,-122.4011)]
TUBE=[(37.7894,-122.4011),(37.7960,-122.3800),(37.8049,-122.2951)]
TR=[(37.8049,-122.2951),(37.8038,-122.2714),(37.8084,-122.2686),(37.8291,-122.2670)]
RI=[(37.8291,-122.2670),(37.8528,-122.2701),(37.8701,-122.2681),(37.8740,-122.2835),(37.9026,-122.2989),(37.9251,-122.3168),(37.9369,-122.3531)]
CO=[(37.8291,-122.2670),(37.8447,-122.2514),(37.8784,-122.1838),(37.8932,-122.1246),(37.9055,-122.0675),(37.9285,-122.0560),(37.9737,-122.0291)]
FR=[(37.8038,-122.2714),(37.7970,-122.2652),(37.7748,-122.2242),(37.7537,-122.1969),(37.7219,-122.1608),(37.6969,-122.1265),(37.6697,-122.0870),(37.6344,-122.0572),(37.5906,-122.0174),(37.5575,-121.9766)]
towns=[('Daly City',37.7061,-122.4691,'start',True),('San Francisco',37.7894,-122.4011,'end',True,-10),('Oakland 12th St.',37.8038,-122.2714,'start',True,18),('MacArthur',37.8291,-122.2670,'end',False,-6),('Richmond',37.9369,-122.3531,'start',True),('Berkeley',37.8701,-122.2681,'end',False),('Walnut Creek',37.9055,-122.0675,'end',False,-6),('Concord',37.9737,-122.0291,'end',True,-6),('Fremont',37.5575,-121.9766,'end',True,14)]
lead=mkmap([(SF,'sm-new','San Francisco line, 1973'),(TUBE,'sm-new','Transbay Tube, 1974'),(TR,'sm-built',''),(RI,'sm-built',''),(CO,'sm-built',''),(FR,'sm-built','')],towns,
 [('sm-built','East Bay stages, 1972–73'),('sm-new','San Francisco line and Tube, 1973–74')],'Schematic · tracks simplified',m=50,kw=200,labels=[('San Francisco Bay',37.745,-122.33,True)])
P=lambda n,la,lo,s:{"name":n,"lat":la,"lon":lo,"section":s}
meta={"id":ID,"title":"Bay Area Rapid Transit, 1972 to 1976","shortDesc":"San Francisco Bay Area's first rapid transit years, 1972–76",
 "kicker":"Railway History · San Francisco Bay Area",
 "blurb":"How BART went from a 1962 bond vote to a 71.5-mile, 33-station system by 1974, at about $1.6 billion and with ridership well under its forecast.",
 "region":"San Francisco Bay Area","era":"1951–1976","kind":"Rapid transit",
 "tags":["bart","rapid-transit","transbay-tube","oakland","san-francisco","contra-costa"],
 "categories":["Rapid transit in California","Railways in the San Francisco Bay Area","Railway lines opened in 1972","Broad gauge railways in the United States"],
 "coords":{"lat":37.80,"lon":-122.27},
 "places":[P("Transbay Tube (Embarcadero to West Oakland)",37.7960,-122.3800,"history"),P("12th Street Oakland City Center",37.8038,-122.2714,"network"),P("Montgomery Street, San Francisco",37.7894,-122.4011,"network"),P("Walnut Creek",37.9055,-122.0675,"case-study-walnut-creek-and-the-central-contra-costa-corridor"),P("Fremont",37.5575,-121.9766,"network"),P("Daly City",37.7061,-122.4691,"network"),P("Richmond",37.9369,-122.3531,"network"),P("Concord",37.9737,-122.0291,"network"),P("Diablo test track, Concord",37.9650,-122.0500,"history")],
 "leadImage":{"file":"lead.svg","caption":"BART as opened between 1972 and 1974: the four branches from Oakland and the San Francisco line joined by the Transbay Tube. Station positions are approximate and the tracks are simplified.",
  "alt":"Schematic map of the Bay Area with lines from Daly City and San Francisco under the bay to Oakland, then branching to Richmond, Concord and Fremont."},
 "related":["key-system","sf-street-railway"],
 "see_also":[{"id":"key-system","title":"Key System","note":"the East Bay transbay trains BART replaced"},{"id":"sf-street-railway","title":"San Francisco street railways, 1927","note":"the older rail network of the city"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier covering 1951 to 1976. Annual figures are rounded in the dossier and several come from one 1976 evaluation by Melvin Webber, so they are tagged secondary or derived. Station coordinates are approximate, and exact annual-report totals were not found."}],
 "infobox":{"title":"Bay Area Rapid Transit","sub":"San Francisco Bay Area Rapid Transit District (SFBARTD)",
  "rows":[["Locale","Alameda, Contra Costa and San Francisco counties"],["District created","11 September 1957 {{R}}"],["Bond vote","6 November 1962, 61.2% yes {{R}}"],["First service","11 September 1972 (Fremont–MacArthur) {{R}}"],["Transbay Tube opened","16 September 1974 {{R}}"],["Length","71.5 miles, 33 stations in 1974 {{R}}"],["Gauge and power","5 ft 6 in; 1,000 V DC third rail {{R}}"],["Fleet","450 Rohr cars (176 A, 274 B) {{R}}"],["Capital cost","about $1.6 billion against a $996 million estimate {{S}}"],["Freight","none"]]},
 "events":[{"date":"1957-09-11","text":"The San Francisco Bay Area Rapid Transit District Act takes effect."},{"date":"1961-12-12","text":"San Mateo County supervisors vote 4–1 to leave the BART district."},{"date":"1962-11-06","text":"Voters in three counties approve the $792 million Proposition A bond."},{"date":"1964-06-19","text":"President Johnson presides at BART's groundbreaking in Concord."},{"date":"1969-04-03","text":"The last section of the Transbay Tube is lowered into place."},{"date":"1969-04-08","text":"A half-cent sales tax is signed to raise $150 million for the capital shortfall."},{"date":"1972-09-11","text":"BART opens between Fremont and MacArthur."},{"date":"1972-10-02","text":"A train overruns the end of the track at Fremont."},{"date":"1973-01-29","text":"Service opens to Richmond."},{"date":"1973-05-21","text":"Service opens to Concord."},{"date":"1973-11-05","text":"The San Francisco line opens from Montgomery Street to Daly City."},{"date":"1974-09-16","text":"The Transbay Tube opens and the four lines join."},{"date":"1975-11-03","text":"BART raises fares for the first time."}],
 "facts":["BART's builders planned for 258,496 weekday trips in 1975, but the system carried about 131,400 a day in spring 1976?","BART was built to a 5 ft 6 in gauge, which the dossier calls Indian gauge?","Berkeley voters approved a $20.5 million bond in 1966, with 82.2% in favour, to put BART underground through the city?","the Transbay Tube was assembled from 57 sections laid in a dredged trench up to 135 ft below the bay?","a BART train overran the end of the line at Fremont on 2 October 1972, injuring five people?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['1951','Legislature creates the Bay Area Rapid Transit Commission.{{r:5,6}}'],
 ['11 Sep 1957','District Act takes effect for five counties.{{r:5}}'],
 ['1959','Law allows Bay Bridge toll surplus to fund the Transbay Tube.{{r:5,7}}'],
 ['12 Dec 1961','San Mateo County votes 4–1 to withdraw.{{r:1,8}}'],
 ['May 1962','Marin County withdraws.{{r:1,2,8}}'],
 ['24 May 1962','Composite Report proposes a 75.0-mile system at $996 million.{{r:7}}'],
 ['6 Nov 1962','Proposition A passes with 61.2% (60% needed).{{r:1,2,8}}'],
 ['Nov 1963','Taxpayers\' suit resolved for BART after a seven-month freeze.{{r:1,8}}'],
 ['19 Jun 1964','Groundbreaking at the Diablo test track, Concord.{{r:1,8}}'],
 ['1966','Bids run 25% to 40% over estimate; Berkeley approves a $20.5 million bond on 4 October.{{r:1,2,8,9}}'],
 ['3 Apr 1969','Last Transbay Tube section placed.{{r:1}}'],
 ['8 Apr 1969','Senate Bill 2 sets a half-cent sales tax for $150 million of bonds.{{r:1,5,8}}'],
 ['11 Sep 1972','Fremont–MacArthur opens, 28.0 miles and 12 stations.{{r:1,8}}'],
 ['29 Jan 1973','MacArthur–Richmond opens, 11.0 miles and 6 stations.{{r:1}}'],
 ['21 May 1973','Concord branch opens, 17.0 miles and 7 stations.{{r:1}}'],
 ['5 Nov 1973','Montgomery Street–Daly City opens, 7.5 miles and 8 stations.{{r:1}}'],
 ['24 May 1974','General manager B. R. Stokes resigns.{{r:1,8}}'],
 ['16 Sep 1974','Transbay Tube opens; 71.5 miles and 33 stations in one network.{{r:1,8}}'],
 ['5 Nov 1974','First elected nine-member board.{{r:1}}'],
 ['3 Nov 1975','First fare increase.{{r:1,8}}'],
 ['27 May 1976','Embarcadero station opens as the 34th.{{r:1}}']])
T['t2']=tbl(['Item','1962 estimate','Actual to 1975–76','Change'],[
 ['Basic system','$792,000,000 {{E}}','about $1,260,000,000 {{S}}','+$468,000,000 (+59.1%) {{D}}'],
 ['Transbay Tube and approaches','$133,000,000 {{E}}','$180,000,000 {{R}}','+$47,000,000 (+35.3%) {{D}}'],
 ['Rolling stock (450 cars)','$71,000,000 {{E}}','about $160,000,000 {{S}}','+$89,000,000 (+125.4%) {{D}}'],
 ['Total','$996,000,000 {{E}}','about $1,600,000,000 {{S}}','+$604,000,000 (+60.6%) {{D}}'],
 ['Route length','75.0 miles {{E}}','71.5 miles {{R}}','−3.5 miles {{D}}'],
 ['Cost per route-mile','$13,280,000 {{D}}','$22,377,622 {{D}}','+68.5% {{D}}']])
T['t3']=tbl(['Source of funds','Amount','Share of $1.6B'],[
 ['1962 general obligation bonds (Prop. A)','$792,000,000 {{R}}','49.5% {{D}}'],
 ['Federal grants (HHFA, HUD, UMTA)','about $315,000,000 {{S}}','19.7% {{D}}'],
 ['Bay Bridge toll revenue (Tube)','$180,000,000 {{R}}','11.3% {{D}}'],
 ['1969 sales tax revenue bonds (SB 2)','$150,000,000 {{R}}','9.4% {{D}}'],
 ['Interest, Berkeley bonds, local and state','about $163,000,000 {{S}}','10.2% {{D}}'],
 ['Share capital; federal land grants','none','0%']])
T['t4']=tbl(['Measure','FY 1972–73','FY 1973–74','FY 1974–75','FY 1975–76'],[
 ['Passengers','about 4.6m {{S}}','about 13.5m {{S}}','about 27.9m {{S}}','about 32.9m {{S}}'],
 ['Average weekday riders','20,000–25,000 {{S}}','about 65,000 {{S}}','about 118,000 {{S}}','131,400 (spring 1976) {{S}}'],
 ['Fare revenue','$2.7m','$8.1m','$19.1m','$23.1m'],
 ['Operating and maintenance cost','$24.5m','$41.2m','$53.8m','$60.5m'],
 ['Shortfall before debt service {{D}}','−$21.8m','−$33.1m','−$34.7m','−$37.4m'],
 ['Employees','about 1,100','about 1,550','about 1,850','about 1,950'],
 ['Cars delivered','about 150','about 250','about 375','450']])
T['t5']=tbl(['Fare','1962 proposal','Sep 1972','Nov 1975'],[
 ['Minimum','$0.25 {{E}}','$0.30 {{R}}','$0.35 {{R}}'],
 ['Maximum (about 40 miles)','$1.00 {{E}}','$1.25 {{R}}','$1.45 {{R}}'],
 ['12th St. Oakland to Montgomery St.','$0.35 {{E}}','$0.60','$0.70'],
 ['Walnut Creek to Montgomery St.','$0.65 {{E}}','$0.85','$1.00'],
 ['Fremont to Montgomery St.','$0.85 {{E}}','$1.10','$1.25']])
T['t6']=tbl(['Place','1960','1970','1980','Note'],[
 ['San Francisco','740,316','715,674','678,974','Over 18m sq ft of new offices near Market St., 1965–75 {{S}}'],
 ['Oakland','367,548','361,561','339,337','12th St. to Montgomery St. in 9 minutes {{S}}'],
 ['Walnut Creek','9,903','39,844','53,643','32 minutes to Montgomery St. {{S}}'],
 ['Concord','36,208','85,164','103,255','38 minutes to Montgomery St. {{S}}'],
 ['Fremont','43,790','100,869','131,945','43 minutes to Montgomery St. {{S}}'],
 ['Daly City','44,791','66,922','78,519','13 minutes to Montgomery St. {{S}}']],left=(0,4))
T['t7']=tbl(['Stage','Opened','Section','Stations'],[
 ['1','11 Sep 1972','Fremont–MacArthur via Lake Merritt and 12th St.','12'],
 ['2','29 Jan 1973','MacArthur–Richmond (Ashby, Berkeley, El Cerrito)','6'],
 ['3','21 May 1973','MacArthur–Concord (Rockridge to Pleasant Hill)','7'],
 ['4a','5 Nov 1973','Montgomery St.–Daly City (Market and Mission subways)','8'],
 ['4b','16 Sep 1974','Transbay Tube and West Oakland','1 (West Oakland)'],
 ['Infill','27 May 1976','Embarcadero','1']],left=(0,1,2))
F={}
F['fig1']=bars(1,'Weekday riders against the 1962 forecast','Average weekday trips.',[('1962 forecast for 1975',258496,'258,496'),('Spring 1976',131400,'131,400'),('FY 1974–75',118000,'about 118,000'),('FY 1973–74',65000,'about 65,000')],'Dossier; Webber 1976.{{r:2,7}}')
F['fig2']=bars(2,'Operating shortfall before debt service','Fare revenue minus operating cost, $ millions (derived).',[('FY 1972–73',21.8,'−$21.8m'),('FY 1973–74',33.1,'−$33.1m'),('FY 1974–75',34.7,'−$34.7m'),('FY 1975–76',37.4,'−$37.4m')],'Derived from annual-report figures.{{r:1,2}}')
body='''<p>The <b>Bay Area Rapid Transit</b> system (BART) was the electric rapid transit network built by the San Francisco Bay Area Rapid Transit District between 1964 and 1974. It opened in four stages from 11 September 1972 and reached 71.5 route miles and 33 stations when the Transbay Tube opened on 16 September 1974.{{r:1}} This article covers planning and the opening years to 1976.</p>
<p>It was planned in 1962 at $996,000,000 for 75.0 miles in three counties and cost about $1,600,000,000, or $22.4 million a mile.{{r:2,7}} It carried about 32,900,000 riders in 1975–76, and about 131,400 on a weekday in spring 1976 against a forecast of 258,496.{{r:2,7}} Fares covered 38.18% of operating cost that year.{{r:1,2}}</p>

<h2>History</h2>
<h3>From commission to bond vote</h3>
<p>The state created a regional commission in 1951 and the district followed on 11 September 1957, covering Alameda, Contra Costa, Marin, San Francisco and San Mateo counties.{{r:5,6}} The 1956 engineers' plan was a 123-mile first stage.{{r:6}} San Mateo County left on 12 December 1961 and Marin in May 1962, so the Composite Report of 24 May 1962 described a 75.0-mile system for three counties.{{r:1,7,8}} The required bond majority had been lowered from two-thirds to 60% in 1961, and Proposition A passed on 6 November 1962 with 61.2%.{{r:2,5}}</p>
{{table:t1}}
<h3>Construction and overruns</h3>
<p>A taxpayers' suit froze the bond funds for seven months in 1963, and construction began with a groundbreaking at the Diablo test track in Concord on 19 June 1964.{{r:1,8}} In 1966 bids on the Oakland and Berkeley subways came in 25% to 40% over estimate, leaving a shortfall of $144 million to $150 million.{{r:1,2,9}} Berkeley voters approved a $20.5 million bond to put the line underground.{{r:1,8}} The shortfall was met by Senate Bill 2, which set a half-cent sales tax in the three counties to back $150 million of bonds.{{r:1,5}}</p>
<p>The dossier lists three main causes of the $604 million overrun: inflation and a delay of about three years against a 1971 target; added scope such as the Berkeley undergrounding and the Embarcadero shell; and custom engineering, including broad gauge, 1,000 V traction and automatic train control.{{r:1,2,10}}</p>
{{table:t2}}
{{table:t3}}
<h3>Opening and the first crisis years</h3>
<p>Revenue service began on 11 September 1972 between Fremont and MacArthur. On 2 October a train overran the end of the track at Fremont because of an automatic train control fault, injuring five and bringing operating limits from the state regulator.{{r:2,8}} General manager B. R. Stokes resigned on 24 May 1974.{{r:1,8}} A September 1974 law extended the sales tax to cover operating deficits of about $35 million to $37 million a year.{{r:1,5}} The first elected board took office after the vote of 5 November 1974.{{r:1}}</p>
<h3>Case study: the three-county contraction and the 1969 rescue</h3>
<p>Two county exits shrank the tax base for the 1962 vote, and the bond passed by 1.2 points over the 60% line.{{r:1,2,7}} The same district then needed a second tax six years later. BART was never bankrupt, but the dossier counts three acute funding crises: the 1966–69 capital gap, the 1974–75 operating gap, and the later reliance on sales tax and federal operating aid.{{r:1,5}}</p>

<h2>Network</h2>
<p>The network was 71.5 miles of double track, roughly 20 miles in subway or tunnel, 24 miles on aerial structure and 27.5 miles at grade or in freeway medians.{{r:1}} It ran at 1,000 V DC on a third rail, on 5 ft 6 in gauge.{{r:7,10}}</p>
{{table:t7}}
<ul>
<li><b>Transbay Tube:</b> 3.6 miles, 57 immersed sections in a trench up to 135 ft below the bay.{{r:1,10}}</li>
<li><b>Berkeley Hills Tunnel:</b> 3.1 miles between Rockridge and Orinda, under the Hayward Fault.{{r:1,10}}</li>
<li><b>Market and Mission subways:</b> about 6.7 miles from Embarcadero to Balboa Park.{{r:1}}</li>
<li><b>Oakland Wye:</b> a three-level junction joining the Transbay, Richmond, Concord and Fremont lines without crossings at grade.{{r:1}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>BART carried passengers only. Fiscal years run July to June, and the first full year of unified service was 1975–76.{{r:1}}</p>
{{table:t4}}
{{figure:fig1}}
{{figure:fig2}}
<p>In 1975–76 fare revenue per passenger was 70.2 cents and per passenger-mile 5.32 cents, and the average trip was 13.2 miles.{{r:1,2}} Operating cost was 2.62 times fare revenue.{{r:1}} Webber counted capital charges of about $140 million a year and put the full yearly shortfall near $177 million.{{r:2}}</p>
<h3>Fares</h3>
<p>BART used distance-based fares. The first systemwide increase took effect on 3 November 1975. Discounts of 75% applied to children, seniors and disabled riders at opening.{{r:1,8}}</p>
{{table:t5}}
<p>AC Transit transbay buses cost $0.50 to $0.60 and Muni local fares were $0.25, so BART was dearer for many trips but much faster.{{r:2,4}}</p>

<h2>Impact on towns and industries</h2>
{{table:t6}}
<h3>Case study: Walnut Creek and the central Contra Costa corridor</h3>
<p>Walnut Creek grew from 9,903 people in 1960 to 39,844 in 1970 and 53,643 in 1980 and became a suburban office centre with a 32-minute trip to San Francisco.{{r:4,11}} Parking lots filled before 8:00 a.m., and zoning kept dense housing out of the station area.{{r:2,4}}</p>
<h3>Case study: downtown San Francisco offices</h3>
<p>The dossier credits the Market Street subway with part of over 18 million square feet of office space built or committed from 1965 to 1975 and about 40,000 new downtown jobs.{{r:1,2,4}} Land values near downtown stations rose faster than control areas, while residential premiums near suburban stations were about 0% to 5%.{{r:4}}</p>
<h3>Access and mode shift</h3>
<p>BART built about 17,500 to 18,000 free parking spaces across 23 stations. In 1975–76 over half of suburban riders arrived by car, 20% to 25% walked and 20% to 25% used a feeder bus.{{r:1,2,4}} Prior modes were about 35% to 40% each for bus and car, and 15% to 25% new trips. Transbay BART carried 50,000 to 55,000 trips a day and cut Bay Bridge auto crossings by 5% to 8% at first, but peak traffic refilled within months.{{r:2,4}} Daly City became the peninsula's only terminus after San Mateo left.{{r:2}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>1962 estimate.</b> $996 million in the Composite Report, but about $994 million or $1.0 billion elsewhere.{{r:2,7}}</li>
<li><b>Route length.</b> 75.0 miles planned, 71.5 built, and 71.0 in one 1976 summary.{{r:1,2,7}}</li>
<li><b>Final cost.</b> $1.6 billion in Webber, or $1.58 to $1.64 billion depending on year and on whether Berkeley's bond and San Francisco's Market Street funds are counted.{{r:1,2}}</li>
<li><b>Forecast basis.</b> 258,496 weekday trips, or 75.0 to 77.5 million a year depending on a 290- or 300-day multiplier.{{r:2,4,7}}</li>
<li><b>Webber's title.</b> <i>The BART Experience—What Have We Learned?</i> is sometimes cited under other names.{{r:2,4}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Exact annual passenger counts, partial-year passenger-miles, payroll and non-fare revenue for 1972–74 were not found; they sit in the annual reports.{{r:1,4}}</li>
<li>The funding table sums to the $1.6 billion total by construction: the "basic system" actual and the $163 million residual are inferred, so treat the split as approximate.{{r:1,2}}</li>
<li>Most ridership, modal-split and land-value findings come from Webber's 1976 review and the MTC impact studies, not from BART's own audits.{{r:2,4}}</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
