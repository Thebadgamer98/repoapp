# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='central-pacific'
refs=parse_refs(ROOT/'docs/dossiers/central_pacific_dossier.md')
main=[(38.5816,-121.5050),(38.7521,-121.2880),(38.8743,-121.1333),(38.8966,-121.0769),(39.1007,-120.9533),(39.2060,-120.8380),(39.3027,-120.5469),(39.3168,-120.3266),(39.3280,-120.1833),(39.5296,-119.8138),(39.6335,-119.2853),(40.9730,-117.7357),(40.8324,-115.7631),(41.1116,-114.9642),(41.5236,-113.4894),(41.6186,-112.5475)]
ogd=[(41.6186,-112.5475),(41.2230,-111.9738)]
wp=[(38.5816,-121.5050),(37.9500,-121.2900),(37.5800,-121.9700),(37.8044,-122.2712)]
towns=[('Sacramento',38.5816,-121.5050,'end',True),('Oakland',37.8044,-122.2712,'start',False),('Donner Summit',39.3168,-120.3266,'end',False,-12),('Reno',39.5296,-119.8138,'end',False),('Winnemucca',40.9730,-117.7357,'end',False,-10),('Elko',40.8324,-115.7631,'start',False,14),('Promontory',41.6186,-112.5475,'end',True),('Ogden',41.2230,-111.9738,'start',True)]
lead=mkmap([(wp,'sm-built','Western Pacific link to San Francisco Bay, 1869–70'),(ogd,'sm-built','Promontory–Ogden, 1869–70'),(main,'sm-new','Sacramento–Promontory, 690 miles, completed 10 May 1869')],towns,
 [('sm-new','Sacramento–Promontory, 1869'),('sm-built','Bay and Ogden links, 1869–70')],'Schematic · 1869 alignment',m=55,kpos='tl',kw=180)
meta={"id":ID,"title":"Central Pacific Railroad","shortDesc":"Western half of the first transcontinental railroad",
 "kicker":"Railway History · California, Nevada and Utah",
 "blurb":"The Sacramento to Promontory line that crossed the Sierra Nevada and met the Union Pacific on 10 May 1869, financed by federal bonds and the Big Four's construction company.",
 "region":"Western United States","era":"1861–1885","kind":"Line history",
 "tags":["california","nevada","utah","transcontinental","sierra","big-four"],
 "categories":["Transcontinental railroads","Railways in California","Railway companies of the United States","Pacific Railway Acts"],
 "coords":{"lat":39.3,"lon":-120.3},
 "places":[{"name":"Sacramento","lat":38.5816,"lon":-121.5050,"section":"history"},{"name":"Donner Summit","lat":39.3168,"lon":-120.3266,"section":"case-study-the-sierra-nevada-and-the-snowsheds"},{"name":"Reno","lat":39.5296,"lon":-119.8138,"section":"case-study-reno-a-railroad-town"},{"name":"Promontory Summit","lat":41.6186,"lon":-112.5475,"section":"network"},{"name":"Ogden","lat":41.2230,"lon":-111.9738,"section":"network"}],
 "leadImage":{"file":"lead.svg","caption":"The Central Pacific main line from Sacramento over the Sierra Nevada to Promontory Summit, with the Western Pacific link to the bay and the Promontory–Ogden segment. Schematic, drawn from the dossier's station coordinates.",
 "alt":"Schematic map of northern California, Nevada and Utah. A red line runs from Sacramento east through Donner Summit, Reno, Winnemucca and Elko to Promontory, with grey lines from Sacramento to Oakland and from Promontory to Ogden."},
 "related":["us-military-railroads","gotthardbahn","liverpool-manchester"],
 "see_also":[{"id":"us-military-railroads","title":"United States Military Railroads","note":"the other great Civil War era railway enterprise"},{"id":"gotthardbahn","title":"Gotthard Railway","note":"another mountain line built over its estimate with state subsidy"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Most figures come from company ledgers quoted in the 1887 Pacific Railway Commission, whose construction accounts were disputed, so the ledger cost and cash cost differ by about $11 million. Passenger, freight and wage series were largely not found. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Central Pacific Railroad","sub":"Company 1861–1885 (leased to Southern Pacific)",
  "rows":[["Locale","California, Nevada and Utah Territory"],["Incorporated","28 June 1861 {{R}}"],["Main line","Sacramento–Promontory, 690 mi (743 mi to Ogden) {{R}}"],["Gauge","4 ft 8½ in {{R}}"],["Completed","10 May 1869 at Promontory Summit {{R}}"],["Ledger cost","$46,989,320 main line; about $36 million cash {{R}}{{E}}"],["Federal bonds","$25,885,120 on the main line {{R}}"],["Gross earnings","$8,862,054 (1871); $25,662,757 (1882) {{R}}"],["Dividends","$34,308,055 paid, 1873–Jan 1884 {{R}}"],["Leased","1 April 1885, 99 years to Southern Pacific Co. {{R}}"],["Peak workforce","11,000–13,500, 80–90% Chinese {{R}}"]]},
 "events":[{"date":"1861-06-28","text":"The Central Pacific Rail Road Company of California is incorporated with $8,500,000 of capital stock."},{"date":"1862-07-01","text":"President Lincoln signs the Pacific Railway Act of 1862."},{"date":"1863-01-08","text":"Groundbreaking at the foot of K Street, Sacramento."},{"date":"1863-10-26","text":"First rail laid in Sacramento."},{"date":"1864-07-02","text":"Congress doubles the land grants in the Pacific Railway Act of 1864."},{"date":"1865-09-01","text":"Track opens to Colfax, 54 miles from Sacramento."},{"date":"1866-11-09","text":"Track reaches Cisco, 92 miles from Sacramento, as winter halts surface work."},{"date":"1867-11-30","text":"Track is laid through the 1,659 ft Summit Tunnel."},{"date":"1868-06-18","text":"The first construction train reaches Reno, Nevada."},{"date":"1869-04-28","text":"Crews lay 10 miles and 56 feet of track in one day west of Promontory."},{"date":"1869-05-10","text":"Central Pacific and Union Pacific rails join at Promontory Summit."},{"date":"1878-05-07","text":"The Thurman Act requires 25% of net earnings to go into a sinking fund."},{"date":"1885-04-01","text":"The Central Pacific is leased for 99 years to the Southern Pacific Company."}],
 "facts":["Central Pacific crews laid 10 miles and 56 feet of track in a single day on 28 April 1869?","about 37 miles of timber snowsheds, costing over $2 million, were built to keep the Sierra line open?","80% to 90% of the Central Pacific's peak construction workforce of 11,000 to 13,500 men were Chinese laborers?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['10 Nov 1860','Theodore Judah publishes <i>Central Pacific Railroad to California</i> after surveying the Dutch Flat–Donner route.{{r:1}}'],
 ['28 Jun 1861','Incorporation; Leland Stanford president, C. P. Huntington vice president, Mark Hopkins treasurer.{{r:1}}'],
 ['1 Jul 1862','Pacific Railway Act: $16,000, $32,000 or $48,000 a mile in 30-year 6% bonds plus 10 alternate sections a mile.{{r:9}}'],
 ['8 Jan 1863','Groundbreaking, Sacramento.{{r:1}}'],
 ['3 Mar 1863','Gauge fixed at 4 ft 8½ in.{{r:1}}'],
 ['26 Oct 1863','First rail laid. Judah dies on 2 Nov in New York of yellow fever.{{r:1}}'],
 ['4 Apr 1864','California pays 7% for 20 years on $1,500,000 of bonds.{{r:1}}'],
 ['2 Jul 1864','Pacific Railway Act of 1864: 20 alternate sections a mile; company first mortgage ranks ahead of US bonds.{{r:9}}'],
 ['Jan 1865','First trial crew of about 50 Chinese laborers hired.{{r:10}}'],
 ['1 Sep 1865','Track opens to Colfax (54 mi).{{r:5}}'],
 ['3 Jul 1866','Amendment removes the 150-mile eastern limit.{{r:9}}'],
 ['9 Nov 1866','Track reaches Cisco (92 mi).{{r:5,11}}'],
 ['Aug–30 Nov 1867','Summit Tunnel (1,659 ft) holed through; track laid through on 30 November.{{r:11,12}}'],
 ['Oct 1867','Contract and Finance Company ($5,000,000) replaces Charles Crocker &amp; Co. as contractor.{{r:1,2}}'],
 ['18 Jun 1868','First construction train reaches Reno (154 mi).{{r:11}}'],
 ['28 Apr 1869','10 miles and 56 feet of track laid in one day.{{r:10}}'],
 ['10 May 1869','Rails join at Promontory Summit (690 mi).{{r:5}}'],
 ['6 Sep 1869','Western Pacific completes the link to San Francisco Bay.{{r:2}}'],
 ['Nov 1869','Promontory–Ogden (53 mi) leased or bought from Union Pacific.{{r:6}}'],
 ['Jun–Aug 1870','Consolidation with Western Pacific and other lines into the Central Pacific Railroad Company.{{r:2}}'],
 ['7 May 1878','Thurman Act: 25% of net earnings to a Treasury sinking fund.{{r:8}}'],
 ['1 Apr 1885','99-year lease to Southern Pacific Company.{{r:3,4}}']])
T['t2']=tbl(['Measure','Value','Tag'],[
 ['Judah estimate, Sacramento to state line (about 115 mi)','$12,380,000 ($107,652 a mile)','{{E}}{{r:1}}'],
 ['Ledger cost, CPRR plus Western Pacific, to 1 Jan 1870','$50,344,740 ($52,034,080 with cash balance)','{{R}}{{r:1}}'],
 ['Ledger cost, main line alone','$46,989,320','{{D}}{{r:1}}'],
 ['Ledger cost per mile, 690 mi','$68,100','{{D}}'],
 ['Contract and Finance Co. cash cost (1887 Commission majority)','about $36,000,000','{{E}}{{r:2}}'],
 ['Sierra Nevada cost per mile','$100,000–$150,000 or more','{{E}}{{S}}{{r:1,11}}'],
 ['Snowsheds, about 37 miles','over $2,000,000 ($50,000–$54,054 a mile)','{{R}}{{r:12,13}}'],
 ['Summit Tunnel, 1,659 ft','not found separately; Sierra tunnel and engineering accounts total $6,971,688','{{R}}{{r:1}}']])
T['t3']=tbl(['Funding source','Amount','Tag'],[
 ['US bonds, main line (737.50 aided mi): 150.00 mountain mi at $48,000; 580.32 plateau mi at $32,000; 7.18 valley mi at $16,000','$25,885,120 par (about $20,735,000 cash)','{{R}}{{r:14,15}}'],
 ['US bonds, Western Pacific (123.16 mi at $16,000)','$1,970,560; combined $27,855,680','{{R}}{{r:14}}'],
 ['Company first-mortgage 6% gold bonds','$25,885,000 par','{{R}}{{r:1}}'],
 ['Federal land grants','about 7,997,600 to 11,000,000 acres; $10,039,120 of land-grant bonds','{{R}}{{r:1,9}}'],
 ['State of California, 7% interest for 20 years on $1,500,000','$2,100,000 interest','{{R}}{{r:1}}'],
 ['San Francisco ($400,000), Sacramento County ($300,000), Placer County ($250,000)','$950,000 par; about $640,000–$650,000 cash','{{R}}{{r:1}}'],
 ['Capital stock issued','$48,354,997 (1870); $54,275,500 paid up on $62,608,800 subscribed (1877)','{{R}}{{r:1,16}}']])
T['t4']=tbl(['Metric','1871','1872','1877','1882','1883'],[
 ['Miles operated','about 1,089','about 1,176','1,213.38','2,467 (with leased)','2,993 (1,215.17 owned)'],
 ['Gross earnings','$8,862,054','$11,963,641','$16,471,144','$25,662,757','$24,744,421'],
 ['Operating expenses','$3,840,803','$5,011,279','$7,774,418','$16,067,184','$15,570,601'],
 ['Net operating earnings','$5,021,251','$6,952,362','$8,696,726','$9,595,573','$9,173,820'],
 ['Freight revenue','not found','not found','not found','$14,391,115','not found'],
 ['Locomotives and cars','not found','not found','about 228 locomotives','not found','235 locomotives; 322 passenger and baggage cars; 4,689 freight cars'],
 ['Operating ratio {{D}}','43.34%','41.89%','47.20%','62.61%','62.93%']])
T['t5']=tbl(['Service','Fare or rate','Period'],[
 ['Omaha–Sacramento, first class (1,776 mi)','$150 (about $136–$140 in the 1870s)','May 1869 {{R}}{{r:17}}'],
 ['Omaha–Sacramento, emigrant','$70 (later $40–$65)','May 1869 {{R}}{{r:17}}'],
 ['Sacramento–Promontory (690 mi)','$50 first class; $25 second class','1869 {{R}}{{r:18}}'],
 ['Local passenger, average','2.83 cents per passenger-mile (statutory maximum 10 cents)','1882 {{R}}{{r:7}}'],
 ['Local freight, average','3.26 cents per ton-mile (statutory maximum 15 cents)','1882 {{R}}{{r:7}}'],
 ['New York–San Francisco first-class freight','$6–$8 per 100 lb in 1869; $3–$4 by the 1870s','{{S}}{{r:1}}'],
 ['Overland stagecoach','$175–$225; 17–21 days (rail 6–7 days)','1865–68 {{S}}{{r:17}}'],
 ['Panama steamship route','$100–$300; 21–28 days; Cape Horn clippers 4–6 months for heavy freight','1865–69 {{S}}{{r:1}}']])
T['t6']=tbl(['Town','1860','1870','1880'],[
 ['Sacramento','13,785','16,283','21,420 (+55.4% {{D}})'],['Reno','did not exist','1,035','1,302'],['San Francisco','56,802','149,473','233,959 (+311.9% {{D}})']])
T['t7']=tbl(['Station','Miles from Sacramento','Elevation (ft)','Opened'],[
 ['Sacramento','0.0','30','Groundbreaking 8 Jan 1863; service Feb 1864'],['Junction (Roseville)','18.2','163','Feb 1864'],['Newcastle','31.0','956','10 Jun 1864'],['Auburn','36.0','1,360','11 May 1865'],['Colfax','54.2','2,422','1 Sep 1865'],['Dutch Flat','67.0','3,403','Jul 1866'],['Cisco','92.0','5,939','9 Nov 1866'],['Summit (Tunnel No. 6)','105.5','7,017','30 Nov 1867'],['Truckee','119.5','5,819','3 Apr 1868'],['Reno','154.0','4,497','18–19 Jun 1868'],['Wadsworth','189.0','4,077','22 Jul 1868'],['Winnemucca','324.0','4,332','1 Oct 1868'],['Elko','468.0','5,063','25 Jan 1869'],['Wells','525.0','5,629','Feb 1869'],['Terrace','619.0','4,548','Mar 1869'],['Promontory Summit','690.0','4,902','10 May 1869'],['Ogden','743.0','4,300','Nov 1869 (CPRR operation)']])
F={}
F['fig1']=bars(1,'Where the money came from','Principal public and private sources to 1870, in millions of dollars (par values).',[('US bonds',27.9,'$27.9m'),('Company bonds',25.9,'$25.9m'),('Land-grant bonds',10.0,'$10.0m'),('State interest',2.1,'$2.1m'),('Local aid',0.95,'$0.95m')],'Dossier, drawn from Daggett and the US Treasury.{{r:1,14}}')
F['fig2']=cols(2,'Net operating earnings','Net operating earnings in millions of dollars. Costs rose faster than earnings by 1882.',[('1871',5.02,'$5.0m'),('1872',6.95,'$7.0m'),('1877',8.70,'$8.7m'),('1882',9.60,'$9.6m'),('1883',9.17,'$9.2m')],'Daggett; Interior Report 1877; CPRR Annual Report 1883.{{r:1,8,16}}')
body='''<p>The <b>Central Pacific Railroad</b> (CPRR) was the California company that built the western half of the first transcontinental railroad, from Sacramento over the Sierra Nevada and across Nevada to Promontory Summit in Utah Territory, where its rails met the Union Pacific's on 10 May 1869.{{r:1,5}} It was incorporated on 28 June 1861 and controlled by four Sacramento merchants, Leland Stanford, Collis P. Huntington, Mark Hopkins and Charles Crocker, known as the Big Four.{{r:1,3}}</p>
<p>The 690-mile line cost $46,989,320 on the company's ledger {{D}} but about $36 million in cash according to the 1887 Pacific Railway Commission majority {{E}}, and was funded mainly by $25.9 million of federal bonds, a matching company mortgage and large land grants.{{r:1,2,14}} Workers were mostly Chinese, 80% to 90% of a peak force of 11,000 to 13,500 men.{{r:10,12}} On 1 April 1885 the company was leased for 99 years to the Southern Pacific Company.{{r:3,4}}</p>

<h2>History</h2>
<h3>Promotion and legislation</h3>
<p>The engineer Theodore Judah published his survey of the Dutch Flat–Donner Pass route in 1860 and died of yellow fever on 2 November 1863, a week after the first rail was laid.{{r:1}} The Pacific Railway Act of 1 July 1862 granted $16,000, $32,000 or $48,000 a mile in 30-year 6% bonds (valley, plateau and mountain) and ten alternate sections a mile; the 1864 Act doubled the land grant to twenty sections (12,800 acres) a mile and put a company first mortgage ahead of the federal lien.{{r:9}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
{{table:t2}}
{{table:t3}}
{{figure:fig1}}
<p>The Big Four's own cash was small: the statutory 10% deposit on 1,250 shares was $12,500, though Stanford later testified to $50,000–$100,000 of personal advances before federal bonds arrived.{{r:1,2}} San Francisco's $600,000 stock subscription was blocked by Mayor Coon and the city clerk despite two state Supreme Court writs, and was replaced in 1865 by an outright gift of $400,000.{{r:1}} Until bonds could be drawn the partners borrowed at 1.5% to 3.5% a month, or 18% to 42% a year.{{r:1}}</p>
<p>In October 1867 the Big Four formed the Contract and Finance Company ($5,000,000) to replace Charles Crocker and Company as general contractor; it was paid in company stock and bonds.{{r:1,2}} The company's books were destroyed or missing before the 1887 Commission audit, so costs rest on sworn statements.{{r:2}}</p>

<h3>Case study: the Sierra Nevada and the snowsheds</h3>
<p>The roadbed at Cape Horn (mile 57) was blasted 1,400 ft above the American River on a 2.2% grade.{{r:11}} Eleven tunnels were bored through granite at once, seven of them within two miles of Donner Summit, at 0.98 to 1.18 ft a day per heading with hand drills, black powder (up to 500 kegs of 25 lb a day) and experimental nitroglycerin; Tunnel No. 6 is 1,659 ft.{{r:11,12}} Winters of 1866–67 and 1867–68 brought drifts of 40 to 60 ft, which led to about 37 miles of timber snowsheds using about 65 million board feet of lumber, costing over $2 million.{{r:12,13}}</p>
<p>Crocker and the superintendent James H. Strobridge hired about 50 Chinese laborers as a trial in January 1865. Labor contractors supplied most of the peak force at $26–$35 a month, finding their own board, against $35–$40 and board for 1,000–2,000 white foremen, masons and tracklayers.{{r:10,12}} On 28 April 1869, west of Promontory, a crew laid 10 miles and 56 feet of track in one day.{{r:10}}</p>

<h3>Completion and consolidation</h3>
<p>Track reached Reno on 18 June 1868 and Promontory on 10 May 1869.{{r:5,11}} Western Pacific completed the link to the bay on 6 September 1869, and the company took over the 53 miles from Promontory to Ogden in November.{{r:2,6}} In 1870 it consolidated with Western Pacific, California and Oregon, San Francisco, Oakland and Alameda and San Joaquin Valley railroads.{{r:2}}</p>

<h2>Network</h2>
<p>The 1869 main line ran 690 miles from the foot of K Street in Sacramento to Promontory, and 743 miles to Ogden after 1869.{{r:5,6}} The system grew to about 1,089 miles in 1870–71 and 2,467 miles in 1882, including leased lines; in 1883 it owned 1,215.17 miles.{{r:1,7,8}} The 1904 Lucin Cutoff, 102.9 miles across Great Salt Lake, shortened the route by 43.8 miles, and the Promontory line was lifted in 1942.{{r:3}}</p>
{{table:t7}}
<ul>
<li><b>Tunnels.</b> 15 on the original line (13 in the Sierra, 2 in Nevada), 6,213 ft in all; Tunnel No. 6 is the longest and No. 9 (Red Spur) the shortest at 92 ft.{{r:11}}</li>
<li><b>Trestles.</b> Long Ravine (878 ft long, 113 ft high) and Secret Town (1,100 ft, 90 ft, later filled).{{r:11}}</li>
<li><b>Junctions.</b> Roseville (California and Oregon), Sacramento (Western Pacific to Oakland, 138 miles; San Joaquin Valley division to 1872), Reno (Virginia and Truckee, 1872).{{r:3,11}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>Annual reports of this period give earnings and expenses but the dossier found no passenger, freight, ton-mile, staff or wage series.{{r:1,7,8,16}} The 1877 passenger count of 202,648 refers to through and aided traffic; the system total including Oakland ferries was about 6.8 million.{{r:16}}</p>
{{table:t4}}
{{figure:fig2}}
<h3>Dividends, debt and lease</h3>
<p>Cash dividends began on 13 September 1873 at 6% a year, rose to 8% in 1875–77, were suspended in 1878–79 and resumed at 6% in 1880 to early 1884; $34,308,055 was paid from September 1873 to 15 January 1884 {{R}}.{{r:1,2}} In 1882 net earnings left a surplus of about $574,000 after fixed charges, sinking funds and the 6% dividend; in 1883 the balance of $3,129,912 fell $426,618 short of the $3,556,530 dividend, which was met from surplus.{{r:8}}</p>
<p>At the end of 1883 the funded mortgage debt was $53,625,000, federal bonds $27,855,680 (maturing about 1 July 1898) and total stock and debt including accrued interest $162,309,244; company sinking funds stood at $7,360,144.{{r:8,14}} There was no bankruptcy or receivership. Competition from the Atchison, Topeka and Santa Fe (1881) and the Southern Pacific's Sunset Route (1883) cut earnings, and the lease to the Southern Pacific Company (chartered in Kentucky on 17 March 1884) guaranteed a minimum rent of $1,200,000, up to $3,600,000 by net earnings.{{r:3,4}} The company settled $58,812,715 of principal and interest on the federal debt in February 1899 by 20 semi-annual 3% notes, paid by 1909.{{r:1}}</p>
<h3>Fares and rates</h3>
{{table:t5}}

<h2>Impact on towns and industries</h2>
{{table:t6}}
<h3>Case study: Reno, a railroad town</h3>
<p>Charles Crocker's company auctioned town lots at Lake's Crossing on 9 May 1868 and Reno replaced the Donner and Dutch Flat wagon roads as the transfer point for Virginia City and the Comstock Lode, connected by the Virginia and Truckee in 1872. Washoe County grew from 3,091 people in 1870 to 5,664 in 1880.{{r:11,20}} Other company towns of 1868–69 were Truckee, Wadsworth, Winnemucca, Carlin, Elko and Corinne.{{r:5,21}}</p>
<h3>Case study: Sacramento and the bay</h3>
<p>Sacramento's shops (established 1863–69) employed about 1,500 to 2,000 by 1880 and made the company its largest employer.{{r:1,19}} Travel from San Francisco to New York fell from 21–28 days by Panama steamer to about 7 days by rail.{{r:1}}</p>
<h3>Industries</h3>
<ul>
<li><b>Timber.</b> Snowshed demand and Comstock mining made Truckee a lumber centre shipping 50–70 million board feet a year by the mid-1870s.{{r:11,13}}</li>
<li><b>Mining.</b> Rail freight cut costs from Sacramento to Virginia City by more than half against $40–$80 a ton by wagon, supporting Nevada output of $35–$46 million a year in 1873–77.{{r:1,16}}</li>
<li><b>Agriculture.</b> Eastbound fresh fruit grew from 33 tons in 1869 to about 1,500–2,000 tons a year by the early 1880s.{{r:1}}</li>
<li><b>Coal.</b> The Big Four bought the Rocky Mountain Coal and Iron Company in Wyoming to fuel locomotives.{{r:2}}</li>
</ul>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Length.</b> 690 miles in company guides; 689.5 or 690.3 in ICC and Commissioner of Railroads tables depending on survey points. US-aided mileage was 737.50.{{r:3,5,14}}</li>
<li><b>Cost.</b> $46,989,320 ledger cost, in securities at face value,{{r:1}} against about $36 million cash.{{r:2}} The difference reflects bonds sold at 70–75 cents on the dollar and contractor profit paid in stock.{{r:1}} Daggett divides by about 734 miles to give $64,000 a mile.{{r:1}}</li>
<li><b>Summit Tunnel.</b> 1,659 ft in CPRR profiles; 1,660 or 1,695 ft elsewhere, the latter possibly including portal timbering.{{r:11,12}}</li>
<li><b>Snowsheds.</b> 37 miles built by 1869; nearly 40 later.{{r:12,13}}</li>
<li><b>Big Four's cash.</b> $12,500 statutory deposit against $50,000 to $100,000 in Stanford's testimony.{{r:1,2}}</li>
<li><b>San Francisco aid.</b> $600,000 voted in 1863, $400,000 accepted in 1865.{{r:1}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Annual passenger-miles, ton-miles, commodity tonnage, employees and payroll for the 1870s and 1880s were not found; the dossier points to Poor's Manual, the California Railroad Commission reports and the CPRR annual reports at the California State Railroad Museum.{{r:4,8}}</li>
<li>The stand-alone cost of Summit Tunnel is not recorded.</li>
<li>Reported figures from the 1887 Commission are partisan; a company rebuttal exists.{{r:2,22}} Chinese worker pay rates come from Crocker's testimony and a newspaper report.{{r:10}}</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
