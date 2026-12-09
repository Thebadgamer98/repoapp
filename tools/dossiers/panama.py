# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='panama-railroad'
refs=parse_refs(ROOT/'docs/dossiers/Panama_dossier.md')
st=[(9.359,-79.901),(9.266,-79.921),(9.225,-79.895),(9.165,-79.848),(9.175,-79.798),(9.132,-79.761),(9.112,-79.704),(9.115,-79.688),(9.098,-79.675),(9.058,-79.658),(9.035,-79.642),(9.022,-79.622),(8.998,-79.592),(8.958,-79.541)]
towns=[('Aspinwall (Colón)',9.359,-79.901,'start',True),('Gatun',9.266,-79.921,'end',False),('Barbacoas',9.132,-79.761,'end',False,-8),('Gorgona',9.112,-79.704,'end',False,14),('Culebra summit',9.035,-79.642,'end',False,-6),('Panama City',8.958,-79.541,'start',True)]
lead=mkmap([(st,'sm-new','Panama Rail Road, 1855 alignment, 47.57 miles')],towns,[('sm-new','Panama Rail Road, 1855 alignment (47.57 mi)')],'Schematic · Isthmus of Panama',labels=[('Caribbean Sea',9.40,-79.72,True),('Pacific Ocean',8.90,-79.62,True)],kw=235,m=48)
meta={"id":ID,"title":"Panama Railroad","shortDesc":"47-mile railroad across the Isthmus of Panama, 1855",
 "kicker":"Railway History · Isthmus of Panama",
 "blurb":"The Atlantic-to-Pacific line that carried California gold-rush traffic from 1855, cost $8 million to build, paid a 44% dividend in 1868 and was sold to the French canal company in 1881.",
 "region":"Caribbean","era":"1849–1912","kind":"Line history",
 "tags":["panama","gold-rush","isthmus","steamship","canal"],
 "categories":["Railways in Panama","Gold Rush","Railway companies of the United States","Panama Canal"],
 "coords":{"lat":9.15,"lon":-79.72},
 "places":[{"name":"Colón (Aspinwall)","lat":9.359,"lon":-79.901,"section":"case-study-aspinwall-and-col-n"},{"name":"Barbacoas bridge","lat":9.132,"lon":-79.761,"section":"construction-and-finance"},{"name":"Culebra summit","lat":9.035,"lon":-79.642,"section":"network"},{"name":"Panama City","lat":8.958,"lon":-79.541,"section":"network"}],
 "leadImage":{"file":"lead.svg","caption":"The Panama Rail Road in its 1855 alignment, 47.57 miles from Aspinwall (Colón) on the Caribbean to Panama City on the Pacific. Schematic, drawn from the dossier's station coordinates; the stations between Gatun and Frijoles were later submerged by Gatun Lake.",
 "alt":"Schematic map of the Isthmus of Panama with a red line running from Aspinwall on the Caribbean coast south and east along the Chagres valley past Barbacoas, Gorgona and Culebra summit to Panama City on the Pacific."},
 "related":["cuban-railroads","central-pacific"],
 "see_also":[{"id":"central-pacific","title":"Central Pacific Railroad","note":"the overland railroad that took its passengers in 1869"},{"id":"cuban-railroads","title":"Cuban railroads, 1901","note":"another Caribbean railway study"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Year-by-year operating figures for 1855–1880 were not found; the early series is cumulative to 1859 and the detailed series covers 1908–1910. Worker death counts differ by a factor of ten between sources. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Panama Railroad","sub":"Panama Rail Road Company, 1849 onward",
  "rows":[["Locale","Isthmus of Panama (then New Granada)"],["Chartered","7 April 1849, New York {{R}}"],["Opened","28 January 1855, ocean to ocean {{R}}"],["Length","47.57 mi (47 mi 3,020 ft) {{R}}"],["Gauge","5 ft; 4 ft 8½ in from 2000 {{S}}"],["Construction cost","$6,564,553 at opening; $8,000,000 at closing in 1859 {{R}}"],["Estimate (1849)","$1,000,000 {{R}}"],["Dividends","10% (1852), 12% (1855–60), 44% (1868) {{R}}"],["Fare 1855–75","$25 first class; $10 second {{R}}"],["Sold","June 1881 to the French canal company; 1904 to the US {{R}}"],["Workforce","about 5,000–7,000 at peak {{R}}{{E}}"],["Deaths","293 white employees; 835 on hospital rolls; 5,000–12,000 estimated {{R}}{{E}}"]]},
 "events":[{"date":"1848-12-28","text":"Isthmian transit concession signed in Bogotá with Aspinwall, Stephens and Chauncey."},{"date":"1849-04-07","text":"The New York legislature incorporates the Panama Rail Road Company with $1,000,000 of capital."},{"date":"1850-04-15","text":"New Granada ratifies a 49-year concession with a grant of 250,000 acres."},{"date":"1851-10-01","text":"The first 7 miles open from Aspinwall to Gatun."},{"date":"1852-10-10","text":"Company president John Lloyd Stephens dies in New York."},{"date":"1855-01-27","text":"The last rail is laid near Culebra summit."},{"date":"1855-01-28","text":"The first train runs from ocean to ocean."},{"date":"1856-04-15","text":"The Watermelon War riot in Panama City kills 15 to 17 US citizens."},{"date":"1867-08-16","text":"A new concession extends the monopoly for 99 years."},{"date":"1869-05-10","text":"The first transcontinental railroad is completed in Utah, diverting California traffic."},{"date":"1904-05-04","text":"The US government acquires 68,887 of 70,000 shares."}],
 "facts":["the Panama Railroad opened in 1855 with a cost of $6.56 million, 6.5 times its first $1 million estimate?","the Panama Railroad paid a 44% dividend in 1868 on $7 million of stock?","the Panama Railroad carried over $300 million in gold and silver between 1855 and 1860 without losing any?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['25 May 1836','New Granada grants Col. Charles Biddle a railroad or canal privilege; it lapses for lack of capital.{{r:1}}'],
 ['12 Apr 1848','Pacific Mail Steamship Company incorporated by William Henry Aspinwall.{{r:1,9}}'],
 ['28 Dec 1848','Transit concession signed in Bogotá with Aspinwall, John Lloyd Stephens and Henry Chauncey.{{r:1}}'],
 ['7 Apr 1849','Incorporation in New York with $1,000,000.{{r:1,6}}'],
 ['12 Oct 1849','Contract to engineers George M. Totten and John C. Trautwine.{{r:1,6}}'],
 ['15 Apr 1850','49-year concession ratified; 250,000 acres.{{r:1}}'],
 ['May 1850','Clearing starts on Manzanillo Island.{{r:1}}'],
 ['1 Oct 1851','First 7 miles open to Gatun; over 1,000 California-bound passengers pay $7,000 in November.{{r:1,6}}'],
 ['2 Feb 1852','Atlantic terminus founded; the company names it Aspinwall, New Granada decrees Colón.{{r:1,7}}'],
 ['Jul 1852','Track reaches Barbacoas (23 mi); a wooden trestle is washed away by a 40 ft flood.{{r:1,6}}'],
 ['10 Oct 1852','Stephens dies in New York.{{r:1}}'],
 ['Nov 1853','Totten completes the 625 ft iron bridge over the Chagres.{{r:1,11}}'],
 ['Jan 1854','Track reaches Culebra Summit (37 mi).{{r:1,6}}'],
 ['27–28 Jan 1855','Last rail laid; first through train.{{r:1}}'],
 ['15 Apr 1856','Watermelon War riot in Panama City: 15–17 US citizens and 2 locals killed.{{r:7,10}}'],
 ['Jan 1859','Construction account closed at $8,000,000.{{r:1}}'],
 ['1865','Capital raised from $5,000,000 to $7,000,000.{{r:8}}'],
 ['16 Aug 1867','New concession for 99 years for $1,000,000 down and $250,000 a year.{{r:3,8}}'],
 ['1868','Peak dividend of 44%.{{r:8}}'],
 ['10 May 1869','Transcontinental railroad completed.{{r:8,9}}'],
 ['Jun 1881','French Compagnie Universelle buys 68,534 of 70,000 shares at $250.{{r:8,12}}'],
 ['4 May 1904','US acquires 68,887 of 70,000 shares.{{r:3,12}}'],
 ['1912','Relocated line opens around Gatun Lake.{{r:6,12}}']])
T['t2']=tbl(['Measure','Value','Tag'],[
 ['Survey estimate, 1849','$1,000,000','{{R}}{{E}}{{r:1,6}}'],
 ['Spent on first 8 miles to Oct 1851','over $1,000,000','{{R}}{{r:1,6}}'],
 ['Cost at opening, Jan 1855','$6,564,552.95 ($137,998 a mile)','{{R}}{{D}}{{r:6}}'],
 ['Improvements 1855–59','$1,435,447','{{D}}'],
 ['Closed construction account, Jan 1859','$8,000,000 ($168,173 a mile; $104,493 a km)','{{R}}{{D}}{{r:1,8}}'],
 ['Overrun against 1849 estimate','+$7,000,000 (+700%)','{{D}}']])
T['t3']=tbl(['Period','Metric','Value'],[
 ['1852–Jan 1859 (7 years)','Gross receipts','$8,146,605 {{R}}{{r:1}}'],
 ['','Operating expenses and depreciation','$2,174,876.51 {{R}}{{r:1}}'],
 ['','Net earnings','$5,971,728.66 {{R}}{{r:1}}'],
 ['','Operating ratio {{D}}','26.70%'],
 ['1855–59','Passengers','over 196,000 {{R}}{{r:1}}'],
 ['1855–60 / 1855–67','Gold and silver carried','over $300,000,000 / over $700,000,000, none lost {{R}}{{r:1,6}}'],
 ['1858 / 1860','Freight originating South and Central America','90% / 93.3% of value, California 10% / 6.7% {{R}}{{r:1}}'],
 ['1877','Revenue / expenses / net','$1,284,000 / $998,000 / $286,000; operating ratio 77.73% {{S}}{{r:6}}']])
T['t4']=tbl(['Railroad division','FY1908','FY1909','FY1910'],[
 ['Passengers','1,385,645','1,884,298','2,227,569'],
 ['Passenger revenue','$526,846.86','$669,933.54','$739,757.58'],
 ['Revenue freight (tons)','1,144,919','1,120,181','1,238,381'],
 ['Freight revenue','$2,842,840.98','$2,571,157.99','$2,372,571.94'],
 ['Southbound / northbound share of tons','74.31% / 25.69%','72.29% / 27.71%','77.96% / 22.04%'],
 ['Total ton-miles','45,936,204','not found','not found'],
 ['Total railroad operating revenue','$4,541,437.77','$4,267,162.18','$4,224,062.61'],
 ['Revenue, railroad and steamship combined','$5,999,992.07','$5,715,517.16','$6,100,788.83'],
 ['Operating expenses, railroad and steamship','$3,610,874.30','$3,040,930.28','$3,699,678.60'],
 ['Net income, combined','$2,389,117.77 (before fixed charges)','$2,674,586.88 (operating)','$1,742,361.91 (after fixed charges)'],
 ['Revenue per passenger {{D}}','$0.3802','$0.3555','$0.3321'],
 ['Revenue per revenue ton {{D}}','$2.4830','not given','$1.9159'],
 ['Operating ratio, combined {{D}}','60.18%','53.20%','60.64%']])
T['t5']=tbl(['Class','Rate, 1855–75 (gold)'],[
 ['First-class passenger','$25 (children under 12 $6.25)'],['Second-class passenger','$10 (later local $5)'],['Baggage over 50 lb','5 to 10 cents a lb'],['Mails','22 cents a lb'],['Gold and jewelry','0.25% of declared value'],['Silver','0.5% of declared value'],['Express freight','$1.80 a cubic foot'],['First-class freight','50 cents a cubic foot'],['Second-class freight','1.5 cents a lb ($30 a ton {{D}})'],['Third-class freight','1 cent a lb ($20 a ton {{D}})'],['Coal','$5 a ton of 2,240 lb'],['Mules, cattle, horses','$20 a head'],['Sheep / hogs','$12 / $2 a head']])
T['t6']=tbl(['Station','Miles from Aspinwall','Notes'],[
 ['Aspinwall (Colón)','0.0','Atlantic terminus on Manzanillo Island'],['Gatun','7.0','First terminus, 1851; submerged by Gatun Lake'],['Lion Hill','10.0','Edge of the Black Swamp'],['Ahorca Lagarto','12.5','Siding'],['Bohio Soldado','15.5','Ballast quarry'],['Frijoles','19.0','Relocated 1912'],['Barbacoas','23.0','625 ft iron bridge over the Chagres'],['San Pablo','24.0',''],['Mamei','26.5',''],['Gorgona','28.5','Former river-boat transfer town'],['Matachin','30.0','Passing siding and engine house'],['Obispo','31.0','Chagres–Obispo confluence'],['Empire','35.0','Approach to the divide'],['Culebra (summit)','37.0','263.5 ft above Atlantic mean tide; 40 ft cut'],['Paraiso','39.5','Pacific slope, max grade 60 ft a mile'],['Pedro Miguel','41.0','Later lock site'],['Miraflores','42.5','Later lock site'],['Rio Grande','44.5',''],['Panama City','47.57','Pacific terminus; 450 ft iron wharf']])
F={}
F['fig1']=bars(1,'Construction cost against estimate','Dollars in millions.',[('1849 estimate',1.0,'$1.0m'),('At opening 1855',6.56,'$6.56m'),('Closed 1859',8.0,'$8.0m')],'Otis (1861); Panama Canal Railway history.{{r:1,6}}')
F['fig2']=cols(2,'Passengers carried','Passengers a year on the railroad division.',[('FY1908',1385645,'1.39m'),('FY1909',1884298,'1.88m'),('FY1910',2227569,'2.23m')],'59th and 61st annual reports.{{r:3,4}}')
body='''<p>The <b>Panama Railroad</b> (Panama Rail Road Company) was a 47.57-mile railroad across the Isthmus of Panama, from Aspinwall (Colón) on the Caribbean to Panama City on the Pacific, built by a New York company between 1850 and 1855.{{r:1,6}} It was chartered on 7 April 1849 and carried California gold-rush passengers, mail and bullion between steamship lines on each coast, cutting a crossing of two to five days by river boat and mule trail to three or four hours.{{r:1}}</p>
<p>Its construction account closed at $8,000,000 in January 1859, seven times the $1,000,000 estimate of 1849 {{D}}.{{r:1,6}} It paid dividends of 12% a year in 1855–60 and 44% in 1868, was sold to the French canal company in June 1881 and to the United States on 4 May 1904.{{r:1,3,8}} This article concentrates on 1849–1881, with operating data for 1908–10.</p>

<h2>History</h2>
<h3>Concession and promotion</h3>
<p>A Colombian privilege of 1836 lapsed for lack of capital. William Henry Aspinwall, who founded the Pacific Mail Steamship Company in April 1848, took a transit concession with John Lloyd Stephens and Henry Chauncey on 28 December 1848; the amended 49-year concession of 15 April 1850 granted 250,000 acres, tax exemptions and a monopoly in return for a $120,000 performance deposit.{{r:1,9}} No US government construction subsidy was given, though the connecting steamship lines had mail subsidies of $290,000 a year (Atlantic) and $199,000 (Pacific).{{r:1,9}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
<p>Capital was $1,000,000 in 1849, $5,000,000 during construction and $7,000,000 (70,000 shares of $100) from 1865.{{r:1,3,8}} The first $1,000,000 was spent on 8 miles into the Black Swamp in 1851, and the stock fell on Wall Street until more than 1,000 stranded steamship passengers rode flatcars to Gatun in November, restoring credit.{{r:1,6}} Segments in operation produced $2,125,232 of receipts to January 1855, which funded further work; the company also issued 7% bonds and by 1859 had a sinking fund of $153,396 and no floating debt.{{r:1}}</p>
{{table:t2}}
{{figure:fig1}}
<p>Thirteen miles crossed tidal mangrove and peat swamp needing stone embankments up to 100 ft deep, with 170 or more bridges and culverts, a 625 ft iron bridge across the Chagres (which rose 40 to 45 ft in single storms) and a 40 ft cut at Culebra.{{r:1,6,11}} Food, timber, tools and rails were imported, and sleepers of <i>lignum vitae</i> came from Cartagena because pine rotted within months.{{r:1}} Contractor M. C. Story failed on the Barbacoas bridge and southern section in 1852–53, and the company took over the labor itself.{{r:1}}</p>

<h3>Case study: the workforce and the deaths</h3>
<p>The peak workforce of about 5,000 to 7,000 men {{E}} came from Jamaica and the Caribbean (the largest and most durable group), New Granada, Ireland (heavy losses to malaria and yellow fever), and about 800 to 1,000 Chinese contract workers imported in 1854, who were decimated within weeks; about 200 survivors were deported to Jamaica.{{r:1,2,10,13}} The company's 1861 history counts 293 deaths among white employees and 835 deaths of all races on hospital rolls {{R}}, while newspapers and later histories estimate 5,000 to 12,000 {{E}}.{{r:1,10,12}} The company's count covers only employees who died in its hospitals.</p>

<h3>Opening and aftermath</h3>
<p>The last rail was laid at midnight on 27 January 1855 in heavy rain near Culebra, and the first train ran ocean to ocean the next day.{{r:1}} In 1856 the company started a coastal steamer line to Guatemala, and a riot at Panama City on 15 April killed 15 to 17 US citizens.{{r:7,8,10}} After the transcontinental railroad opened in May 1869, shares fell from $369 in 1874 to under $52 in 1877, and in June 1881 the French <i>Compagnie Universelle</i> bought 68,534 of 70,000 shares at $250.{{r:6,8,12}} Gatun Lake submerged much of the original alignment, and a relocated line opened in 1912; the line passed to the Government of Panama in 1979 and was converted to standard gauge in 1998–2001.{{r:6,12}}</p>

<h2>Network</h2>
<p>The 1855 line ran 47.57 miles, with 35 locomotives, 30 passenger cars and 900 freight cars in 1904; twenty locomotives were built by the Portland Company of Maine in 1852–73. Rails were 40 lb a yard at first and 56 to 65 lb later.{{r:1,12}}</p>
{{table:t6}}

<h2>Operations and finances</h2>
<h3>Early results</h3>
{{table:t3}}
<h3>Operating statistics, 1908–1910</h3>
{{table:t4}}
{{figure:fig2}}
<p>Average freight haul in FY1908 was 38.78 miles {{D}} and revenue per ton-mile 6.19 cents {{D}}; the 1852–59 return on the $8,000,000 account averaged 10.66% a year {{D}} and the FY1910 net income was 24.89% of $7,000,000 par {{D}}.{{r:3,4}}</p>
<h3>Dividends, debt and ownership</h3>
<p>Dividends were 10% in 1852, 7% in 1853 and 1854, 12% a year in 1855–60, 44% in 1868, 52% as a distribution at the 1881 sale and 2% in 1885, averaging 16% a year in 1852–81.{{r:1,8}} The 1867 contract bought a 99-year monopoly for $1,000,000 and $250,000 a year, later served by $3,000,000 of 6% sinking-fund subsidy bonds, retired by 30 June 1910.{{r:3,8}} US advances were $4,185,047 in FY1910, reduced by repayment to $3,347,332.{{r:3,4}} The company was never bankrupt; the French parent collapsed in February 1889.{{r:8,12}} The 1881 sale was $17,133,500 for the shares {{D}} and about $20 to $25.5 million with cash and surplus.{{r:8,12}}</p>
<h3>Fares and rates</h3>
<p>The 1855 tariff stayed almost unchanged for twenty years and was payable in gold.{{r:1,8}}</p>
{{table:t5}}
<p>Against this, the river and mule route cost $15–$50 plus $10–$25 for the mule; Vanderbilt's Nicaragua line cut through fares to $150–$300 first class until 1856; and from 1869 the transcontinental railroad cut New York–San Francisco to 7 days from 21–28 via Panama.{{r:1,8,9}}</p>

<h2>Impact on towns and industries</h2>
<h3>Case study: Aspinwall and Colón</h3>
<p>Manzanillo Island, about a mile by three-quarters, was uninhabited in 1849; by 1861 the port town had 1,500–2,000 residents, brick warehouses, machine shops, wharves and hotels.{{r:1}} The company called it Aspinwall and New Granada Colón; Colón had more than 10,000 people in the 1880s and about 17,748 in 1911.{{r:7,10}} Panama City grew from about 6,000–8,000 in 1848 to about 10,000–12,000 in 1861, and the river village of Chagres collapsed after 1852.{{r:1,10}}</p>
<h3>Case study: from the gold rush to Latin American freight</h3>
<p>By 1858 freight originating in South and Central America exceeded California freight value nine to one, and by 1860 93.3% of freight was direct trade with South and Central America (oils, cinchona, cocoa, coffee, silver and tin ore, pearl shells).{{r:1}} In 1868 the board refused to renew a through-billing agreement with the Pacific Steam Navigation Company, which rerouted 54 steamers via Magellan and moved its yard from Taboga to Callao, eroding Isthmian freight.{{r:8}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Deaths.</b> 293 white and 835 total on hospital rolls, against 5,000 to 12,000 in newspapers and later histories.{{r:1,10,12}}</li>
<li><b>Cost.</b> $6,564,552.95 at the 1855 opening and $8,000,000 at the 1859 close, both official.{{r:1,6,8}}</li>
<li><b>Length.</b> 47.57 miles (47 miles 3,020 ft) against 47.65 miles in Canal Zone summaries.{{r:1,6,12}}</li>
<li><b>Barbacoas bridge.</b> 625 ft for the permanent iron bridge of 1853; 300 ft for the earlier failed wooden one.{{r:1,11,12}}</li>
<li><b>1881 sale price.</b> $17,133,500 for shares, against $20 to $25.5 million total.{{r:8,12,14}}</li>
<li><b>Baggage rate.</b> 5 cents a pound on regular trains, 10 cents on special steamer trains.{{r:1,6}}</li>
<li><b>1874 peak share price.</b> $369 or $295.{{r:6,14}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Single-year operating figures for 1855–1880, annual mail and specie volumes, staff and payroll, and Colombian census figures for Colón and Panama City were not found; the dossier points to the annual reports (1852–1951), postal reports and the 1870 Colombian census.{{r:5}}</li>
<li>Some points rest on a corporate history, an independent website and an encyclopedia entry used for cross-checking.{{r:6,11,12}}</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
