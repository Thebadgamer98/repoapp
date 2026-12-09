# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='great-indian-peninsula'
refs=parse_refs(ROOT/'docs/dossiers/Great_Indian_Peninsula_Railway_Company.md')
FIRST=[(18.9398,72.8355),(19.1860,72.9759),(19.2354,73.1305)]
NE=[(19.2354,73.1305),(19.6483,73.4744),(19.6967,73.5625),(20.2464,74.4375),(21.0455,75.7851),(21.8257,76.3526),(22.6114,77.7647),(23.1667,79.9501)]
NG=[(21.0455,75.7851),(20.7072,77.0029),(20.8644,77.7347),(21.1528,79.0882)]
SE=[(19.2354,73.1305),(18.8906,73.3214),(18.7557,73.3688),(18.5289,73.8744),(18.4631,74.5819),(17.6599,75.9064),(17.0494,76.9936),(16.2008,77.3556)]
towns=[('Bombay',18.9398,72.8355,'end',True,14),('Kalyan',19.2354,73.1305,'end',False,-6),('Igatpuri',19.6967,73.5625,'end',False,-8),('Bhusawal',21.0455,75.7851,'start',False,-10),('Nagpur',21.1528,79.0882,'start',True),('Jubbulpore',23.1667,79.9501,'start',True),('Poona',18.5289,73.8744,'start',False,8),('Sholapur',17.6599,75.9064,'start',False,8),('Raichur',16.2008,77.3556,'start',True,8)]
lead=mkmap([(FIRST,'sm-new','Bombay–Kalyan, 1853–54'),(NE,'sm-built',''),(NG,'sm-built',''),(SE,'sm-built','')],towns,
 [('sm-new','First section, 1853–54'),('sm-built','Main lines to 1871')],'Schematic · tracks simplified',m=50,kw=190,kpos='tr',labels=[('Arabian Sea',17.9,72.9,True)])
P=lambda n,la,lo,s:{"name":n,"lat":la,"lon":lo,"section":s}
meta={"id":ID,"title":"Great Indian Peninsula Railway","shortDesc":"Bombay's first railway and its trunk lines, 1849–1900",
 "kicker":"Railway History · India",
 "blurb":"The guaranteed railway that ran India's first passenger train in 1853, climbed the Western Ghats and linked Bombay to Calcutta and Madras by 1871, until the state bought it in 1900.",
 "region":"India","era":"1849–1951","kind":"Main line railway",
 "tags":["india","bombay","guaranteed-railway","ghat","cotton","british-india"],
 "categories":["Railway companies of British India","Railway lines opened in 1853","Broad gauge railways in India","Rail transport in Maharashtra"],
 "coords":{"lat":19.7,"lon":74.5},
 "places":[P("Bori Bunder, Bombay",18.9398,72.8355,"history"),P("Thane",19.1860,72.9759,"history"),P("Kalyan Junction",19.2354,73.1305,"network"),P("Bhor Ghat incline",18.7557,73.3688,"case-study-the-bhor-ghat"),P("Thal Ghat incline",19.6483,73.4744,"network"),P("Bhusawal Junction",21.0455,75.7851,"case-study-bhusawal-and-berar-cotton"),P("Jubbulpore",23.1667,79.9501,"network"),P("Nagpur",21.1528,79.0882,"network"),P("Raichur",16.2008,77.3556,"network")],
 "leadImage":{"file":"lead.svg","caption":"The GIPR's main lines as completed by 1871: from Bombay to Kalyan, then north-east to Jubbulpore and Nagpur and south-east to Raichur. Positions are approximate and tracks are simplified.",
  "alt":"Schematic map of western India with a red line from Bombay to Kalyan and black lines running to Jubbulpore, Nagpur and Raichur."},
 "related":["central-pacific","canadian-pacific"],
 "see_also":[{"id":"central-pacific","title":"Central Pacific Railroad","note":"another subsidised trunk railway of the same decade"},{"id":"canadian-pacific","title":"Canadian Pacific Railway (1881–1890s)","note":"an imperial railway with a state bargain"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Annual traffic tables for 1860 to 1900 were not found, so the only full year of finances is 1870, and the cost of construction is known only through the 1900 purchase price. Figures carry reported, derived or secondary tags."}],
 "infobox":{"title":"Great Indian Peninsula Railway","sub":"GIPR, Bombay",
  "rows":[["Incorporated","1 August 1849 {{R}}"],["First train","16 April 1853, Bombay–Thana, 21 miles {{R}}"],["Gauge","5 ft 6 in {{R}}"],["Guarantee","5% for 99 years; rupee fixed at 1s. 10d. {{R}}"],["Bombay–Calcutta link","7 March 1870 {{R}}"],["Bombay–Madras link","1 May 1871 {{R}}"],["State purchase","30 June 1900, £34,859,217 17s. 6d. {{R}}"],["Route length","about 1,562 miles at purchase {{S}}"],["Successor","Central Railway, 5 November 1951 {{R}}"]]},
 "events":[{"date":"1849-08-01","text":"The Great Indian Peninsula Railway Company is incorporated by Act of Parliament."},{"date":"1849-08-17","text":"The East India Company signs the 5% guarantee contract with the GIPR."},{"date":"1850-07-04","text":"Lord Dalhousie's Minute sets 5 ft 6 in as India's standard gauge."},{"date":"1853-04-16","text":"India's first passenger train runs from Bombay to Thane."},{"date":"1861-01-01","text":"The line opens from Kalyan to Kasara at the foot of the Thal Ghat."},{"date":"1863-04-01","text":"The Bhor Ghat incline opens to traffic."},{"date":"1865-01-01","text":"The Thal Ghat incline opens."},{"date":"1870-03-07","text":"The line reaches Jubbulpore, completing the first Bombay–Calcutta rail link."},{"date":"1871-05-01","text":"The line reaches Raichur, linking Bombay with Madras."},{"date":"1899-08-18","text":"The government serves notice to buy the GIPR."},{"date":"1900-06-30","text":"The state buys the GIPR for £34,859,217 17s. 6d."}],
 "facts":["India's first passenger train, on 16 April 1853, took 1 hour 15 minutes to cover 21 miles from Bombay to Thane?","the GIPR's guaranteed return was 5% a year for 99 years, with the rupee fixed at 1s. 10d.?","the Bhor Ghat incline had 25 tunnels and 8 viaducts on a ruling gradient of 1 in 37?","the GIPR's 1870 net revenue was £627,317, up 30.4% on 1869?","cotton from Berar that took about three months by bullock cart could reach Bombay in 24 hours by rail?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['1 Aug 1849','Company incorporated by Act of Parliament (12 & 13 Vict. c. lxxxiii).{{r:2}}'],
 ['17 Aug 1849','Guarantee contract with the East India Company.{{r:1,7}}'],
 ['4 Jul 1850','Dalhousie\'s Minute sets 5 ft 6 in gauge.{{r:1}}'],
 ['31 Oct 1850','Construction starts at Bombay.{{r:5}}'],
 ['16 Apr 1853','Bombay–Thana, 21 miles, first passenger train in India.{{r:3,5}}'],
 ['1 May 1854','Extended to Kalyan.{{r:3}}'],
 ['14 Jun 1858','Khandala–Poona opens above the Bhor Ghat.{{r:3}}'],
 ['1 Jan 1861','Kalyan–Kasara opens.{{r:3,9}}'],
 ['Apr 1863','Bhor Ghat incline opens.{{r:3,8}}'],
 ['1 Jan 1865','Thal Ghat incline opens.{{r:3,9}}'],
 ['1867','Nagpur branch completed.{{r:3,4}}'],
 ['7 Mar 1870','Jubbulpore reached; Bombay–Calcutta link.{{r:3,9}}'],
 ['1 May 1871','Raichur reached; Bombay–Madras link.{{r:3,9}}'],
 ['1876–78','Southern India famine; GIPR carries relief grain.{{r:11}}'],
 ['1878','Dhond–Manmad chord opens.{{r:3}}'],
 ['1888','Victoria Terminus completed.{{r:3}}'],
 ['18 Aug 1899','Notice of purchase served.{{r:10}}'],
 ['30 Jun 1900','State purchase executed.{{r:2,3}}'],
 ['1 Jan 1925','Taken under direct government management.{{r:3}}'],
 ['5 Nov 1951','Merged into Central Railway.{{r:3}}']])
T['t2']=tbl(['Term','Provision'],[
 ['Guaranteed return','5% a year in sterling for 99 years {{R}}'],
 ['Exchange rate','1s. 10d. to the rupee, fixed by contract {{R}}'],
 ['Surplus profit','Half of earnings above 5% repaid government advances, without interest {{R}}'],
 ['Land','Provided free by the government {{R}}'],
 ['Control','Government director on the London board; control of route, gauge, gradients, fares {{R}}'],
 ['Purchase','At the 25th or 50th year, at the three-year mean share price {{R}}']])
T['t3']=tbl(['Section','Length','Opened','Notes'],[
 ['Bombay–Thane','21 miles','16 Apr 1853','First line {{R}}'],
 ['Thane–Kalyan','12.5 miles','1 May 1854','{{S}}'],
 ['Kalyan–Poona (above Bhor Ghat)','—','14 Jun 1858','{{S}}'],
 ['Poona–Sholapur','164 miles','1858–60','{{S}}'],
 ['Kalyan–Kasara','42 miles','1 Jan 1861','{{S}}'],
 ['Bhor Ghat incline','13.75–15 miles','Apr 1863','1 in 37 {{R}}'],
 ['Thal Ghat incline','9–9.89 miles','1 Jan 1865','1 in 37 {{R}}'],
 ['Bhusawal–Nagpur','about 245 miles','1867','{{S}}'],
 ['To Jubbulpore','615 miles from Bombay','7 Mar 1870','{{R}}'],
 ['To Raichur','about 442.5 miles from Bombay','1 May 1871','{{R}}']],left=(0,3))
T['t4']=tbl(['Measure','1869','1870'],[
 ['Gross receipts','not found','£1,659,947 {{R}}'],
 ['Working expenses','not found','£1,032,630 {{R}}'],
 ['Net revenue','£481,016 {{R}}','£627,317 {{R}}'],
 ['Working ratio, printed','—','61.90% {{R}}'],
 ['Working ratio, computed {{D}}','—','62.21%'],
 ['Net margin {{D}}','—','37.79%'],
 ['Net revenue growth {{D}}','—','+30.42%']])
T['t5']=tbl(['Class','Fare per mile','Note'],[
 ['First','18 pies (1.5 annas) {{R}}','1850s–60s'],
 ['Second','6–9 pies {{R}}','1850s–60s'],
 ['Third','2.5–3 pies, about 0.34d. {{R}}','1850s–60s'],
 ['Third, long distance','2–2.5 pies {{R}}','1880s–90s'],
 ['Proposed fourth class','2–2.5 pies {{R}}','debated 1869']],left=(0,2))
F={}
F['fig1']=bars(1,'Open route length','Miles of broad-gauge line.',[('1853',21,'21'),('1854',33.5,'33.5'),('1858–63',248.5,'about 248.5'),('1870–71',1273,'about 1,273'),('1900',1562,'about 1,562')],'Dossier; FIBIS.{{r:3,6}}')
F['fig2']=bars(2,'GIPR finances, 1870','Pounds sterling.',[('Gross receipts',1659947,'£1,659,947'),('Working expenses',1032630,'£1,032,630'),('Net revenue',627317,'£627,317'),('1869 net revenue',481016,'£481,016')],'Report for 1870–71.{{r:6}}')
body='''<p>The <b>Great Indian Peninsula Railway</b> (GIPR) was the British-incorporated company that built India's first passenger railway, from Bombay to Thane on 16 April 1853, and then the trunk lines from Bombay over the Western Ghats to the Deccan.{{r:3,5}} It was incorporated on 1 August 1849 and bought by the state on 30 June 1900.{{r:2}}</p>
<p>Its investors were promised 5% a year for 99 years by the East India Company, with the rupee fixed at 1s. 10d., and the guarantee was met from the revenues of India.{{r:1,7}} By 1871 its lines reached Jubbulpore, joining the route to Calcutta, and Raichur, joining the Madras line.{{r:3,9}} The state paid £34,859,217 17s. 6d. for it.{{r:10}}</p>

<h2>History</h2>
<h3>The guarantee and the first line</h3>
<p>The company was organised in London in 1845 with Robert Stephenson as consulting engineer.{{r:3}} The Board of Control approved a 5% guarantee in March 1849, and the formal contract of 17 August settled it at 99 years.{{r:1,7}} Lord Dalhousie fixed 5 ft 6 in as the standard gauge on 4 July 1850.{{r:1}} Work started at Bombay on 31 October 1850, and three Vulcan Foundry locomotives, <i>Sahib</i>, <i>Sindh</i> and <i>Sultan</i>, hauled the first train to Thane in 1 hour 15 minutes.{{r:3,5}}</p>
{{table:t1}}
<h3>Construction and finance</h3>
<p>The first authorised capital was £500,000 for an experimental line to Kalyan.{{r:1}} The total spent by 1900 is known only as the purchase price of £34,859,217 17s. 6d., about £22,317 a route mile on a market-value basis.{{r:3,10}} The dossier did not find the original estimate or the cost per mile of the ghat contracts.</p>
{{table:t2}}
<p>The government could buy at the 25th or 50th year. In 1869–70 the Duke of Argyll gave up the 1874 option in return for permanent 50/50 profit sharing.{{r:1,10}} Contractor William Faviell left the Bhor Ghat contract after labour trouble and rising costs in 1858–59, and the work passed to Solomon Tredwell and, after his death in 1859, to his widow Alice.{{r:5,8}}</p>
<h3>Case study: the Bhor Ghat</h3>
<p>The Bhor Ghat incline from Palasdhari to Khandala rises to 2,027 ft on a ruling gradient of 1 in 37, with 25 tunnels, 8 masonry viaducts up to 163 ft high, 22 bridges and 81 culverts, and a reversing station.{{r:8}} James John Berkley was chief engineer.{{r:8}} The dossier cites secondary accounts of up to 24,000 to 25,000 worker deaths from cholera and disease, which it labels as a secondary figure and does not corroborate.{{r:3,5,8}} The incline opened in April 1863, and until then the 21 km gap was crossed by palanquin, pony and bullock cart.{{r:3}}</p>
<h3>Case study: the 1900 state purchase</h3>
<p>The government served notice on 18 August 1899 and completed the purchase on 30 June 1900 under the 1900 Purchase Act.{{r:2,10}} The price followed the three-year mean share price formula and came to about 74% above the £20,000,000 of nominal guaranteed stock, according to the dossier's reading.{{r:10}} It was paid in terminable annuities, Class A and Class B, running to 1948.{{r:10,16}} The reconstituted company kept a 3% guaranteed stake and one-twentieth of surplus earnings to run the combined GIPR and Indian Midland system.{{r:3,7}}</p>

<h2>Network</h2>
<p>The line forked at Kalyan, 33.5 miles from Bombay. The north-east main line climbed the Thal Ghat to Igatpuri and ran by Manmad, Bhusawal, Khandwa and Itarsi to Jubbulpore, 615 miles from Bombay. The south-east line climbed the Bhor Ghat to Poona, Sholapur and Raichur, 409 miles from Kalyan. A Nagpur branch left at Bhusawal.{{r:3}}</p>
{{table:t3}}
{{figure:fig1}}
<ul>
<li><b>Victoria Terminus:</b> completed in 1888 to a design by F. W. Stevens as the company's headquarters and terminal.{{r:3}}</li>
<li><b>Dhond–Manmad chord:</b> 78 miles, built by the government in 1878 and worked by the GIPR from 1880.{{r:3}}</li>
<li><b>Kistna viaduct:</b> the river bridge north of Raichur that allowed the May 1871 junction with the Madras Railway.{{r:3}}</li>
<li><b>Thane Creek viaducts:</b> masonry arches carrying the 1854 extension to Kalyan.{{r:3}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>Annual tables for passengers, tonnage, staff and wages were not found; only 1869 and 1870 are known.{{r:6}} The railway carried cotton, grain, coal and oilseeds, and third class provided most passengers.{{r:4,6}}</p>
{{table:t4}}
{{figure:fig2}}
<h3>Guarantee burden</h3>
<p>With over £20,000,000 of capital by 1870, the 5% guarantee needed more than £1,000,000 a year against net revenue of £627,317, so the Government of India made up the gap from Indian revenues.{{r:6,10}} The company never went bankrupt.{{r:1,7}}</p>
<h3>Fares and freight rates</h3>
{{table:t5}}
<p>Road carriage cost about 7.88 times as much per ton-mile as rail, river transport 3.82 times and coastal shipping 3.94 times, on all-India estimates.{{r:20}} In early 1870 18,334 of 45,640 bales of cotton moved by sea where carting to the railway exceeded 30 miles.{{r:6,13}}</p>

<h2>Impact on towns and industries</h2>
<p>Bombay became the commercial and cotton-export centre, with Victoria Terminus and dock sidings joining rail to shipping.{{r:3}} Bhusawal and Igatpuri grew into railway towns with locomotive works and colonies, and Akola, Amraoti and Khamgaon became cotton railheads after 1867.{{r:3,4}} Census populations were not found.</p>
<h3>Case study: Bhusawal and Berar cotton</h3>
<p>Bhusawal sat where the Jubbulpore line met the Nagpur branch.{{r:3}} Berar cotton that took about three months by bullock cart reached Bombay in 24 hours.{{r:4}} The American Civil War (1861–65) and the Thal Ghat and Nagpur openings pushed Indian raw cotton exports above 225 million lb a year, the 1850–60 average.{{r:4}} Full-pressed bales on western lines rose from 4% in 1869 to 15% in 1870.{{r:13}}</p>
<h3>Famine relief and coal</h3>
<p>In the 1876–78 famine the GIPR was asked to deliver 800 tons of grain a day into the Deccan and Madras.{{r:11}} It also carried imported British coal inland and Wardha Valley coal to Bombay's mills.{{r:3,12}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>First line.</b> 21 miles in company and railway histories; 20 miles in the Institution of Mechanical Engineers summary.{{r:3,5,8}}</li>
<li><b>Bhor Ghat length.</b> 13.75 miles in the 1860 contract measurement, 15 miles in secondary summaries, about 13.05 miles station to station.{{r:3,8}}</li>
<li><b>Thal Ghat length.</b> 9 miles or 9.89 miles.{{r:9}}</li>
<li><b>1870 working ratio.</b> 61.90% printed, 62.21% computed from the same totals.{{r:6}}</li>
<li><b>Guarantee cost.</b> Over Rx. 35,000,000 unpaid in a 1900 debate, against about 76 crores of rupees in later historiography, for different things.{{r:14,15}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Annual passengers, tonnage, revenue by class, staff counts, wages, town census figures and the original cost estimates were not found; they are in the annual railway reports and the Statistical Abstract.{{r:6}}</li>
<li>The worker death toll for the Bhor Ghat is secondary and unverified.</li>
<li>Several opening dates for intermediate stations are secondary and given as ranges.{{r:3}}</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
