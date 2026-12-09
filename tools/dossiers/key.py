# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='key-system'
refs=parse_refs(ROOT/'docs/dossiers/Key_system_dossier.md')
br=[(37.7897,-122.3964),(37.7983,-122.3778),(37.8100,-122.3660),(37.8215,-122.3030)]
J=(37.8215,-122.3030)
A=[J,(37.8030,-122.2715)];B=[J,(37.8115,-122.2680)];C=[J,(37.8312,-122.2815),(37.8245,-122.2535)];E=[J,(37.8312,-122.2815),(37.8585,-122.2450)];F=[J,(37.8312,-122.2815),(37.8716,-122.2680)];H=[(37.8312,-122.2815),(37.8780,-122.2810)]
towns=[('SF Transbay Terminal',37.7897,-122.3964,'end',True,-8),('Oakland (12th St)',37.8030,-122.2715,'start',True,14),('Line B',37.8115,-122.2680,'start',False,10),('Piedmont',37.8245,-122.2535,'start',False,4),('Claremont',37.8585,-122.2450,'start',False),('Berkeley',37.8716,-122.2680,'end',True,-6),('Yerba Buena Is.',37.8100,-122.3660,'start',False,-8)]
lead=mkmap([(br,'sm-new','Bay Bridge lower-deck railway, 1939–1958'),(A,'sm-built',''),(B,'sm-built',''),(C,'sm-built',''),(E,'sm-built',''),(F,'sm-built',''),(H,'sm-closed','Line H, closed 1941')],towns,
 [('sm-new','Bay Bridge railway, 1939–58'),('sm-built','East Bay lines A, B, C, E, F'),('sm-closed','Line H, closed 1941')],'Schematic · lines drawn straight',m=50,kw=190,labels=[('San Francisco Bay',37.82,-122.35,True)])
meta={"id":ID,"title":"Key System","shortDesc":"East Bay transbay electric trains and buses, 1903–1960",
 "kicker":"Railway History · San Francisco Bay Area",
 "blurb":"The Oakland and Berkeley interurban built by Francis M. Smith, which ran ferries and then trains over the Bay Bridge until 1958 and buses until AC Transit took over in 1960.",
 "region":"San Francisco Bay Area","era":"1902–1960","kind":"Street railway",
 "tags":["oakland","berkeley","interurban","bay-bridge","ferry","transbay"],
 "categories":["Interurban railways","Street railways of California","Railways in the San Francisco Bay Area","Public transport in Oakland"],
 "coords":{"lat":37.82,"lon":-122.29},
 "places":[{"name":"Transbay Terminal, San Francisco","lat":37.7897,"lon":-122.3964,"section":"network"},{"name":"Yerba Buena Island tunnel","lat":37.8100,"lon":-122.3660,"section":"network"},{"name":"26th Street junction, Oakland","lat":37.8215,"lon":-122.3030,"section":"network"},{"name":"Claremont","lat":37.8585,"lon":-122.2450,"section":"case-study-claremont-and-the-realty-syndicate"},{"name":"Berkeley, Shattuck and Solano","lat":37.8716,"lon":-122.2680,"section":"network"}],
 "leadImage":{"file":"lead.svg","caption":"The Key System in its Bay Bridge era, 1939 to 1958: the lower-deck railway from the San Francisco Transbay Terminal to the East Bay junction near 26th Street, and the lines to Oakland, Piedmont, Claremont and Berkeley. Schematic; branches are drawn straight, from the dossier's stop coordinates.",
 "alt":"Schematic map of San Francisco Bay with a red line from the Transbay Terminal in San Francisco through Yerba Buena Island to an Oakland junction, and black lines fanning out to Oakland, Piedmont, Claremont and Berkeley."},
 "related":["san-jose-streetcars","sf-street-railway","bart"],
 "see_also":[{"id":"sf-street-railway","title":"San Francisco street railways, 1927","note":"the street railway system on the other side of the bay"},{"id":"san-jose-streetcars","title":"Street railways of San Jose","note":"another Bay Area electric railway story"},{"id":"bart","title":"Bay Area Rapid Transit","note":"the rapid transit system that later served the same transbay market"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. The dossier gives operating figures for only a few years (1907–1911 and 1915), and its 1911 combined revenue was back-calculated from a printed percentage and does not square with the 1915 figure. Several statements come from a 2026 news article and an encyclopedia entry. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Key System","sub":"San Francisco, Oakland and San Jose Railway and successors",
  "rows":[["Locale","Oakland, Berkeley, Piedmont, Alameda and San Francisco"],["Incorporated","13 June 1902 {{R}}"],["First transbay train","26 October 1903 {{S}}"],["Gauge and power","4 ft 8½ in; 600 V DC overhead {{R}}"],["Bay Bridge service","15 January 1939 to 20 April 1958 {{R}}"],["Rail track","Over 66 mi in the 1940s {{S}}"],["Fleet, 1948","88 Bridge Units; 137 streetcars; 425 buses {{S}}"],["Peak ridership","26,500,000 in 1945, about 102,000 a day {{R}}"],["Reorganised","1913 (trustees), 1923, 1930 {{R}}"],["Controlled","64% bought by National City Lines, May 1946 {{R}}"],["Succeeded","AC Transit, 1 October 1960 {{R}}"]]},
 "events":[{"date":"1902-06-13","text":"The San Francisco, Oakland and San Jose Railway is incorporated."},{"date":"1903-10-26","text":"The first transbay electric train and ferry service opens."},{"date":"1906-04-18","text":"The San Francisco earthquake and fire sends a surge of residents to the East Bay."},{"date":"1912-03-21","text":"San Francisco-Oakland Terminal Railways is incorporated."},{"date":"1913-05-07","text":"Trustees are appointed for United Properties Company of California."},{"date":"1933-05-01","text":"A fire and explosion destroy the Key System Pier ferry terminal."},{"date":"1939-01-14","text":"The Bay Bridge railway opens ceremonially; 30,000 people ride on opening morning."},{"date":"1939-01-15","text":"Regular transbay rail service across the Bay Bridge begins."},{"date":"1948-11-28","text":"The last local East Bay streetcar lines are replaced by buses."},{"date":"1958-04-20","text":"The last Key System trains cross the Bay Bridge."},{"date":"1960-10-01","text":"AC Transit takes over from Key System Transit Lines."}],
 "facts":["the Key System ran trains over the Bay Bridge's lower deck from 1939 to 1958, and the last month it took in over $1 million in fares was February 1953?","the Key System Pier reached about 3.25 to 3.6 miles into San Francisco Bay from Emeryville?","Key System ridership peaked at 26,500,000 passengers in 1945, about 102,000 a day?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['1893','Francis M. ("Borax") Smith and Frank C. Havens form The Realty Syndicate.{{r:18,19}}'],
 ['13 Jun 1902','San Francisco, Oakland and San Jose Railway incorporated.{{r:1}}'],
 ['26 Oct 1903','First transbay electric train and ferry service, Berkeley line.{{r:13}}'],
 ['1904–06','Piedmont, Claremont and Oakland (12th and 22nd Street) branches open.{{r:1}}'],
 ['6 Mar 1908','Consolidated as San Francisco, Oakland and San Jose Consolidated Railway.{{r:1}}'],
 ['1910–11','United Properties Company of California formed, capitalised at $200,000,000.{{r:19}}'],
 ['21 Mar 1912','San Francisco-Oakland Terminal Railways incorporated.{{r:1}}'],
 ['7 May 1913','Trustees appointed for United Properties.{{r:4}}'],
 ['30 Sep 1913','Railroad Commission valuation decision, Case No. 321 (published 1915).{{r:17}}'],
 ['31 May 1923','Turbo-electric ferry <i>Hayward</i> enters service.{{r:12}}'],
 ['1923','Foreclosure reorganisation creates Key System Transit Company.{{r:5}}'],
 ['1930','Reorganised under Railway Equipment and Realty Company.{{r:7}}'],
 ['May 1933','Fire and explosion destroy the Key System Pier terminal; rebuilt that year.{{r:12}}'],
 ['1937–38','88 articulated Bridge Units (nos. 100–187) delivered by Bethlehem Shipbuilding and St. Louis Car Co.{{r:14}}'],
 ['14–15 Jan 1939','Ceremonial opening and regular start of Bay Bridge service; commuter ferries end.{{r:10,13}}'],
 ['Jan–Jul 1941','Southern Pacific abandons its East Bay interurban; Key System extends lines A and F and replaces G and H with buses on 26 July.{{r:12}}'],
 ['1943–45','Shipyard Railway from Emeryville to the Kaiser Shipyards in Richmond.{{r:12}}'],
 ['May 1946','National City Lines buys 64% of the company.{{r:8,15}}'],
 ['28 Nov 1948','Last local streetcar lines converted to buses.{{r:12}}'],
 ['20 Apr 1958','Last transbay trains; lines A, B, C, E and F become bus routes.{{r:10,13}}'],
 ['30 Sep–1 Oct 1960','Key System bus service ends; AC Transit begins.{{r:16}}']])
T['t2']=tbl(['Metric','1907','1908','1909','1910','1911'],[
 ['Key Route gross revenue','$677,666','$687,207','$717,211','$750,131','$772,235'],
 ['Operating expenses','$231,991','$200,199','$187,508','$161,056','not found'],
 ['Net operating revenue','$445,675','$487,008','$529,703','$589,075 {{D}}','not found'],
 ['Operating ratio {{D}}','34.23%','29.13%','26.14%','21.47%','not found'],
 ['Passengers','not found','not found','not found','not found','11,464,696'],
 ['Car-miles / passengers per car-mile','','','','','2,279,998 / 5.03'],
 ['Revenue per passenger {{D}}','','','','','6.74 cents']])
T['t3']=tbl(['Item','Value','Tag'],[
 ['Combined San Francisco-Oakland Terminal Railways, 1911: operating expenses','$4,302,971 (54.57% of gross as printed)','{{R}}{{r:1}}'],
 ['Same: taxes','$404,000','{{R}}{{r:1}}'],
 ['Same: implied gross earnings','$7,885,232','{{D}}'],
 ['Same: operating income before / after taxes','$3,582,261 / $3,178,261','{{D}}'],
 ['Same: operating ratio including taxes','59.69%','{{D}}'],
 ['Fiscal year to 30 June 1915 operating revenue','$4,341,891','{{R}}{{r:3}}'],
 ['Operating expenses incl. taxes and depreciation, 1922 / 1923','$1,421,591 / $1,489,623','{{R}}{{r:5}}']])
T['t4']=tbl(['Date','Measure','Value'],[
 ['1939','Transbay Terminal design capacity','35,000,000 passengers a year; 17,000 per peak 20 minutes {{R}}{{r:9}}'],
 ['14 Jan 1939','Opening morning','30,000 passengers; 1,500 on the first dawn train {{S}}{{r:13}}'],
 ['1944–45','Transbay rail peak','26,000,000 passengers a year {{R}}{{r:9,10}}'],
 ['1945','Trains and buses combined','26,500,000 a year; about 102,000 a day {{R}}{{r:11}}'],
 ['12 Jan 1948','Fleet and mileage','88 Bridge Units; 137 streetcars; 425 buses; 85,000 vehicle-miles a day {{S}}{{r:12}}'],
 ['Feb 1953','Monthly fares','$1,037,000, the last million-dollar month {{R}}{{r:20}}'],
 ['Before Apr 1958','Transbay rail','4,000,000 to 5,000,000 passengers a year {{R}}{{r:9}}']])
T['t5']=tbl(['Service','Fare','Period'],[
 ['Local streetcar','5 cents','1903–1918 {{I}}'],
 ['Local fares, later','6, 7, 10, 11, 15 cents in steps; dates not found','1920s–1950s {{S}}{{r:12}}'],
 ['Transbay single trip','10 cents ($3 monthly book, 5 cents a ride)','1903–1918 {{I}}'],
 ['Transbay single trip','18 and 21 cents','1920s {{R}}{{r:17}}'],
 ['Transbay increases','Three rises in 1946–47; later 35 and 50 cents','1946–58 {{S}}{{r:12}}'],
 ['Bay Bridge car toll','65 cents (Nov 1936), 50 (Feb 1937), 40 (1939), 35 and 25 (1940–58)','{{S}}{{r:12}}'],
 ['Southern Pacific transbay','10 cents before WWI; 21 cents in the 1920s–30s','{{R}}{{r:17}}']])
T['t6']=tbl(['City','1900','1910','1920','1930','1940','1950','1960'],[
 ['Oakland','66,960','150,174','216,261','284,063','302,163','384,575','367,548'],['Berkeley','13,214','40,434','56,036','82,109','85,547','113,805','111,268'],['Alameda','16,464','23,383','28,806','35,033','36,256','64,430','63,855']])
T['t7']=tbl(['Stop','Line','Miles from terminal','Opened'],[
 ['San Francisco Transbay Terminal (1st and Mission)','All','0.0','1939'],['Yerba Buena Island tunnel and yard','All','2.5','1939'],['26th Street junction (bridge yard)','All','5.5','1939 (Key Pier 1903)'],['40th St and San Pablo Ave','C, E, F, H','7.0','1903'],['12th St and Broadway / Havenscourt','A','7.5–13.5','1906; extended 1941'],['22nd St and Broadway / Trestle Glen','B','7.8–11.5','1906'],['40th St and Piedmont Ave','C','8.8','1904'],['55th St / Claremont Hotel','E','9.8','1905'],['Adeline, Shattuck, University and Solano','F','9.5–12.2','1903; Northbrae 1941'],['Sacramento St and Hopkins','H','11.5','1903; closed 1941']])
F={}
F['fig1']=cols(1,'Key Route net operating revenue','Net operating revenue in thousands of dollars, 1907 to 1910.',[('1907',445.7,'$446k'),('1908',487.0,'$487k'),('1909',529.7,'$530k'),('1910',589.1,'$589k')],'Walker\'s Manual (1912).{{r:1}}')
F['fig2']=bars(2,'Transbay ridership','Passengers a year, in millions.',[('1945 (trains and buses)',26.5,'26.5m'),('1944–45 (rail)',26.0,'26.0m'),('Design capacity, 1939',35.0,'35.0m'),('Before 1958 (rail)',4.5,'4–5m')],'TJPA; Caltrans DEIS.{{r:9,11}}')
body='''<p>The <b>Key System</b> was the electric railway, ferry and later bus network of Oakland, Berkeley and neighbouring East Bay cities, with transbay service to San Francisco. It began as the San Francisco, Oakland and San Jose Railway, incorporated on 13 June 1902, opened its first transbay electric train and ferry service on 26 October 1903, and ran trains across the lower deck of the Bay Bridge from 15 January 1939 to 20 April 1958.{{r:1,10,13}} Buses continued until 30 September 1960, and the publicly owned AC Transit took over the next day.{{r:16}}</p>
<p>Its developer was Francis M. ("Borax") Smith, who paired transit with real estate through The Realty Syndicate. Ridership peaked at 26,500,000 in 1945, about 102,000 a day, and the company was reorganised in 1913, 1923 and 1930 before National City Lines bought control in May 1946.{{r:4,5,7,8,11,19}}</p>

<h2>History</h2>
<h3>Smith and the Realty Syndicate</h3>
<p>Smith and Frank C. Havens organised The Realty Syndicate in 1893 to buy East Bay land and consolidate local street railways. By 1911 it held about $10,000,000 of East Bay real estate and $8,000,000 of railway securities.{{r:18,19}} In 1910–11 Smith, Havens and R. G. Hanford formed United Properties Company of California, capitalised at $200,000,000, to hold railway, ferry, water and real-estate bonds.{{r:19}} Branches to Piedmont, Claremont and Oakland opened in 1904–06, and the 1906 earthquake and fire drove a surge of residents to the East Bay.{{r:1,19}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
<p>The original 1902–03 cost of the pier and first line was not found; the primary source is the California Railroad Commission valuation, Case No. 321.{{r:17}} The Key System Pier, a timber trestle and rock-fill causeway of about 3.25 to 3.6 miles, ran over shallow mudflats from Emeryville to deep water and was exposed to marine borers and tides. A fire and explosion destroyed the outer terminal in May 1933.{{r:12}}</p>
<p>The 1912 consolidation combined Oakland Traction, the San Francisco, Oakland and San Jose Consolidated, East Shore and Suburban and California railways. After Smith's United Properties defaulted on collateral notes, trustees were appointed on 7 May 1913.{{r:1,4}} A fixed 5-cent local fare against post-WWI wages and materials led to foreclosure and the Key System Transit Company in 1923, and a further reorganisation into Railway Equipment and Realty Company in 1930.{{r:5,7}} The 1923 company issued first-mortgage and refunding bonds and 7% prior preferred stock, which paid $1.75 a quarter in February 1927 and was suspended in 1929–30; the 1930 company issued 4% cumulative convertible preferred at $100 par and paid it in 1946.{{r:5,6,7}}</p>
<p>The Bay Bridge railway was built with public revenue bonds of the California Toll Bridge Authority. Key System deeded 19 articulated units to the Authority to pay for coded cab signals and speed control.{{r:14}} The 88 Bridge Units weighed 137,625 lb and had to climb 3% grades; the bridge used four-aspect cab signalling and no wayside signals.{{r:14}} The wartime Shipyard Railway was paid for by the US Maritime Commission.{{r:12}}</p>

<h3>Case study: the 1946 sale and conversion to buses</h3>
<p>In May 1946 National City Lines, through Pacific City Lines, bought 64% of Railway Equipment and Realty from management under Alfred J. Lundberg; a news article gives a price of $3,000,000, which the primary notice in the <i>Commercial and Financial Chronicle</i> does not confirm {{S}}.{{r:8,12,15}} Fares rose three times in 1946–47. The last streetcars were replaced on 28 November 1948, the company asked the Public Utilities Commission in 1955 to abandon all transbay rail, and the last trains ran on 20 April 1958; Southern Pacific had given up its own East Bay service in 1941 after losing about $1,000,000 a year following the bridge opening.{{r:12,13}}</p>

<h2>Network</h2>
<p>The 1903–39 service ran by ferry from the San Francisco Ferry Building to the Key System Pier. From 15 January 1939 trains ran from the Transbay Terminal on the south side of the bridge's lower deck through the Yerba Buena Island tunnel to the East Bay, with lines A (12th Street and Havenscourt), B (22nd Street and Trestle Glen), C (40th Street and Piedmont), E (55th Street and Claremont), F (Adeline, Shattuck and Solano, Berkeley), and G and H (closed 1941).{{r:9,10,14}} Track length is given as over 66 miles in the 1940s, against more than 200 single-track miles of consolidated system in 1912.{{r:1,12}} Standard gauge, 600 V DC overhead, and third rail on the bridge shared with the Southern Pacific and Sacramento Northern.{{r:10,14}}</p>
{{table:t7}}
<ul>
<li><b>Bay Bridge lower deck:</b> double standard-gauge track on the south side beside three truck lanes; removed in 1958–59.{{r:10}}</li>
<li><b>40th Street and San Pablo Avenue subway:</b> grade separation under the Southern Pacific main line.{{r:12}}</li>
<li><b>Northbrae Tunnel:</b> about 1,300 ft, built by Southern Pacific in 1911, used by F trains 1941–58.{{r:12}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>Annual figures were found only for 1907–1911 and 1915. Freight was negligible: the system carried passengers.{{r:1,3}}</p>
{{table:t2}}
{{figure:fig1}}
{{table:t3}}
<h3>Ridership and fleet</h3>
{{table:t4}}
{{figure:fig2}}
<h3>Fares</h3>
{{table:t5}}

<h2>Impact on towns and industries</h2>
{{table:t6}}
<h3>Case study: Claremont and the Realty Syndicate</h3>
<p>Smith timed Key Route extensions to lot sales in Claremont (with the Claremont Hotel, opened 1915), Rockridge, Piedmont (incorporated 1907), Trestle Glen, Thousand Oaks, Northbrae and Elmhurst.{{r:18,19}} Oakland grew from 66,960 in 1900 to 216,261 in 1920 and Berkeley from 13,214 to 56,036.{{r:21}} Travel time from Berkeley or Oakland to the Ferry Building fell from about 50–65 minutes to 35–42 by Key Route and ferry {{I}}, and to 28–35 to the Transbay Terminal from 1939.{{r:10}}</p>
<h3>Case study: wartime shipyards</h3>
<p>The Shipyard Railway (1943–45) and the transbay lines carried workers to Kaiser Shipyards in Richmond and Moore Dry Dock in Oakland; counts were not found.{{r:12}} Transbay rail carried about 26,000,000 passengers at the end of the war against a design capacity of 35,000,000.{{r:9}}</p>
<h3>Industry and the university</h3>
<p>Lines served Emeryville's factories, and lines F, H and K ran football-day specials to California Memorial Stadium in Berkeley.{{r:12}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>End of service.</b> Transbay rail ended on 20 April 1958; bus service ended 30 September 1960 and AC Transit started on 1 October 1960. The dossier notes a mistaken premise of a "1958 AC Transit takeover".{{r:10,13,16}}</li>
<li><b>Wartime ridership.</b> 26,000,000 on the terminal's rail system;{{r:9,10}} 26,500,000 in 1945 including buses.{{r:11}}</li>
<li><b>Track length.</b> Over 66 miles in the 1940s against more than 200 single-track miles in 1912.{{r:1,12}}</li>
<li><b>Opening date of the Bay Bridge railway.</b> 14 January 1939 (ceremonial, 30,000 riders) and 15 January (regular service, end of commuter ferries).{{r:13,14}}</li>
<li><b>1911 revenue.</b> The combined gross of $7,885,232 was back-calculated from a printed 54.57% ratio and is inconsistent with the $4,341,891 reported for the year to June 1915 and with a $7,890,625 figure from the tax ratio.{{r:1,3}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>A complete 1903–1958 series for passengers, car-miles, wages, staff and net income; the original construction cost; the 1946 and 1960 purchase prices; census counts for Emeryville, Piedmont, Albany and Richmond; and wartime Shipyard Railway ridership were not found. The dossier points to the Railroad and Public Utilities Commission reports and decisions, Case No. 321 and the Oakland History Center.{{r:17}}</li>
<li>Many facts about fleet, closures and fares rest on a 2026 news article and an encyclopedia entry.{{r:12}} Local fares of 5 cents before 1918 and transbay fares of 10 cents are inferred from standard practice, not a Key System tariff.</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
