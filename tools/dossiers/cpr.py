# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='canadian-pacific'
refs=parse_refs(ROOT/'docs/dossiers/CPR_sdossier.md')
st=[(45.5017,-73.5673),(45.4215,-75.6972),(46.2244,-79.3592),(46.4917,-80.9930),(48.5917,-85.2767),(48.3809,-89.2477),(49.7670,-94.4894),(49.8951,-97.1384),(49.8485,-99.9500),(50.4452,-104.6189),(50.3933,-105.5519),(50.2881,-107.7939),(50.0405,-110.6764),(51.0447,-114.0719),(51.1784,-115.5708),(51.3967,-116.4867),(51.2611,-117.4939),(50.9981,-118.1957),(50.9753,-118.7240),(50.6745,-120.3273),(49.2849,-122.8678)]
ext=[(49.2849,-122.8678),(49.2827,-123.1207)]
towns=[('Montreal',45.5017,-73.5673,'end',True,16),('Sudbury',46.4917,-80.9930,'start',False,16),('Thunder Bay',48.3809,-89.2477,'start',False,-10),('Winnipeg',49.8951,-97.1384,'start',True,-10),('Regina',50.4452,-104.6189,'start',False,14),('Calgary',51.0447,-114.0719,'start',True,-12),('Craigellachie',50.9753,-118.7240,'start',False,16),('Vancouver',49.2827,-123.1207,'start',True,14)]
lead=mkmap([(st,'sm-built lead-thick','Main line, Montreal to Port Moody, 2,893 miles'),(ext,'sm-new','Vancouver extension, opened 23 May 1887')],towns,
 [('sm-built lead-thick','Main line to Port Moody, 1886'),('sm-new','Vancouver extension, 1887')],'Schematic · north-south exaggerated',m=50,vs=3.4,kw=190)
meta={"id":ID,"title":"Canadian Pacific Railway (1881–1890s)","shortDesc":"Canada's first transcontinental railway, built 1881–85",
 "kicker":"Railway History · Canada",
 "blurb":"How a private syndicate built the 2,550-mile line from Callander to the Pacific on a $25 million subsidy and 25 million acres, and survived two financial crises before the last spike of 1885.",
 "region":"Canada","era":"1871–1897","kind":"Line history",
 "tags":["canada","transcontinental","prairies","rockies","subsidy","chinese-labour"],
 "categories":["Transcontinental railroads","Railways in Canada","Railway companies of Canada","Railway finance"],
 "coords":{"lat":51.2,"lon":-116.0},
 "places":[{"name":"Craigellachie","lat":50.9753,"lon":-118.7240,"section":"case-study-the-1884-loan-and-the-1885-relief-act"},{"name":"Winnipeg","lat":49.8951,"lon":-97.1384,"section":"impact-on-towns-and-industries"},{"name":"Calgary","lat":51.0447,"lon":-114.0719,"section":"network"},{"name":"Vancouver","lat":49.2827,"lon":-123.1207,"section":"case-study-vancouver-the-railway-terminus"},{"name":"Montreal","lat":45.5017,"lon":-73.5673,"section":"network"}],
 "leadImage":{"file":"lead.svg","caption":"The Canadian Pacific main line from Montreal to Port Moody (2,893 miles in 1886), extended to Vancouver in 1887. Schematic, drawn from the dossier's divisional-point coordinates, with the north-south scale exaggerated.",
 "alt":"Schematic map of Canada's transcontinental line running west from Montreal through Sudbury, Thunder Bay, Winnipeg, Regina, Calgary and Craigellachie to Vancouver, with a short red extension at the Pacific end."},
 "related":["central-pacific","gotthardbahn"],
 "see_also":[{"id":"central-pacific","title":"Central Pacific Railroad","note":"the American mountain crossing built sixteen years earlier"},{"id":"gotthardbahn","title":"Gotthard Railway","note":"another subsidised crossing of a mountain range with a cost crisis"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Only 1885–87 have fuller traffic figures; other years were not found, and several 1887–88 numbers differ between OCR copies of the same contemporary periodical. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Canadian Pacific Railway","sub":"Company incorporated 1881",
  "rows":[["Locale","Quebec, Ontario, Manitoba, North-West Territories and British Columbia"],["Charter","Royal Assent 15 February 1881 {{R}}"],["Charter main line","Callander to Port Moody, about 2,550 mi {{R}}"],["System operated","4,464 mi (1886); 4,960 mi (1888) {{R}}"],["Gauge","4 ft 8½ in {{R}}"],["Last spike","7 November 1885, Craigellachie, B.C. {{R}}"],["Subsidy","$25,000,000 cash and 25,000,000 acres {{R}}"],["Gross earnings","$10,081,804 (1886); $20,209,282 (1891) {{R}}"],["Chinese labourers","about 15,000 in B.C.; more than 600 deaths documented {{S}}"],["#","Traffic, 1887"],["Passengers","2,057,089; 174.7 million passenger-miles {{R}}"],["Freight","2,144,327 tons; 687.8 million ton-miles {{R}}"]]},
 "events":[{"date":"1871-07-20","text":"British Columbia joins Confederation on a promise of a Pacific railway within ten years."},{"date":"1881-02-15","text":"Royal Assent to the Act respecting the Canadian Pacific Railway."},{"date":"1881-05-02","text":"Construction begins west of Winnipeg and at Bonfield and Callander."},{"date":"1882-01-01","text":"William Cornelius Van Horne becomes general manager."},{"date":"1883-08-15","text":"Track-laying reaches Calgary."},{"date":"1884-03-05","text":"Parliament authorises a $22,500,000 loan to the company."},{"date":"1885-03-26","text":"The North-West Rebellion begins; troops are moved west over the unfinished line."},{"date":"1885-07-20","text":"The CPR Relief Act reorganises the company's debt."},{"date":"1885-11-07","text":"Donald A. Smith drives the last spike at Craigellachie, British Columbia."},{"date":"1886-06-28","text":"The first scheduled transcontinental passenger train leaves Montreal."},{"date":"1886-07-04","text":"The first through train reaches Port Moody after 139 hours."},{"date":"1887-05-23","text":"The line opens from Port Moody to Vancouver."},{"date":"1897-09-06","text":"The Crow's Nest Pass Agreement is signed."}],
 "facts":["the first scheduled transcontinental train, in 1886, took 139 hours to cover the 2,893 miles from Montreal to Port Moody?","the CPR moved more than 3,000 militia troops west in nine days in 1885, over unfinished gaps in the Lake Superior line?","rock cuts on the north shore of Lake Superior cost $500,000 to $700,000 a mile?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['20 Jul 1871','British Columbia joins Confederation; railway to begin within 2 years and finish within 10.{{r:3}}'],
 ['1872–73','Pacific Scandal brings down Macdonald\'s government over charter campaign contributions.{{r:3}}'],
 ['1874–78','Mackenzie government builds sections as public works.{{r:3}}'],
 ['21 Oct 1880','Contract signed with George Stephen\'s syndicate.{{r:1}}'],
 ['15–16 Feb 1881','Royal Assent (44 Vict., c. 1); letters patent with $100,000,000 authorised capital.{{r:1,5}}'],
 ['2 May 1881','Prairie track-laying begins; company takes government-built Manitoba lines.{{r:3}}'],
 ['9 Jun 1881','Acquires Canada Central Railway (Brockville–Pembroke–Callander).{{r:3}}'],
 ['1 Jan 1882','Van Horne appointed general manager.{{r:3}}'],
 ['23 Aug 1882','Track reaches Pile of Bones Creek, renamed Regina.{{r:12}}'],
 ['15 Aug 1883','Track reaches Calgary.{{r:12}}'],
 ['10 Nov 1883','Dominion guarantees a 3% dividend for 10 years on $65,000,000 of stock against a $15,942,645 deposit.{{r:3,4}}'],
 ['5 Mar 1884','Loan Act: $22,500,000 at 5%.{{r:3,8}}'],
 ['26 Mar 1885','North-West Rebellion; 3,000 militia moved west in 9 days.{{r:3,12}}'],
 ['20 Jul 1885','Relief Act: $35,000,000 first-mortgage bonds and a $5,000,000 temporary loan.{{r:3,9}}'],
 ['7 Nov 1885','Last spike at Craigellachie.{{r:11,12}}'],
 ['28 Jun–4 Jul 1886','First transcontinental passenger train, Montreal to Port Moody in 139 hours.{{r:13}}'],
 ['15 Jul 1886','Government loans repaid.{{r:3}}'],
 ['23 May 1887','Vancouver extension opens.{{r:3,12}}'],
 ['14 Jun 1887','Steamship <i>Abyssinia</i> arrives from Yokohama; trans-Pacific service begins.{{r:3}}'],
 ['18 Apr 1888','Monopoly Clause repealed against a guarantee on $15,000,000 of 3.5% bonds.{{r:3}}'],
 ['3 Jun 1889','Short Line across Maine opens.{{r:3}}'],
 ['17 Aug 1893','Dividend guarantee expires.{{r:3,4}}'],
 ['6 Sep 1897','Crow\'s Nest Pass Agreement: $3,404,720 subsidy for permanent grain-rate cuts.{{r:12}}']])
T['t2']=tbl(['Component','Amount','Date','Tag'],[
 ['Cash subsidy','$25,000,000','1881','{{R}}{{r:1,10}}'],
 ['Land grant','25,000,000 acres in alternate odd sections along a 24-mile belt','1881','{{R}}{{r:1,3}}'],
 ['Completed government lines transferred','about 713 miles, valued at about $37,785,320','1881–86','{{R}}{{S}}{{r:1,3}}'],
 ['Syndicate security deposit','$1,000,000','1881','{{R}}{{r:1}}'],
 ['Tax and tariff exemptions','Duty-free rails and fastenings; 20 years of tax exemption','1881','{{R}}{{r:1}}'],
 ['Monopoly Clause (clause 15)','No competing line south of the main line within 15 miles of the US border for 20 years; repealed 1888','1881–88','{{R}}{{r:1,3}}'],
 ['Authorised common stock','$100,000,000; $65,000,000 issued by 1885','1881–85','{{R}}{{r:4,5}}'],
 ['Dividend-guarantee deposit','$15,942,645','1883','{{R}}{{r:3,4}}'],
 ['1884 loan','$22,500,000 at 5%, due 1 May 1891','1884','{{R}}{{r:3,8}}'],
 ['1885 Relief Act','$35,000,000 first-mortgage 5% bonds ($15,000,000 sold, $20,000,000 held by government) and $5,000,000 temporary loan','1885','{{R}}{{r:3,9}}'],
 ['1886 settlement','6,793,014 acres at $1.50 = $10,189,521 credit plus $19,150,700 cash; 18,206,986 acres retained {{D}}','15 Jul 1886','{{R}}{{r:3}}'],
 ['1888 guarantee','$15,000,000, 3.5%, 50-year land-grant bonds','1888','{{R}}{{r:3}}']])
T['t3']=tbl(['Segment','Cost per mile','Notes'],[
 ['Whole line, original company estimate','about $60–65 million','{{E}}{{r:3}}'],
 ['Prairie','about $10,000–$15,000','3–6 miles of track a day {{S}}{{r:3}}'],
 ['Canadian Shield, Lake Superior (650 mi)','about $60,000–$100,000; rock cuts $500,000–$700,000','Three dynamite factories and trestles over muskeg {{S}}{{r:3,14}}'],
 ['Rockies and Selkirks','about $60,000–$150,000 or more','Rocky Mountain section over $60 million; Kicking Horse "Big Hill" at 4.5% for 4.4 mi; 31 snowsheds of about 4 mi at Rogers Pass; Stoney Creek bridge 296 ft high {{S}}{{r:3,12}}']])
T['t4']=tbl(['Metric','1885','1886','1887','1889','1890','1891'],[
 ['Miles operated (year end)','not found','4,464','4,660','not found','not found','not found'],
 ['Passengers','1,661,719','1,899,319','2,057,089','not found','not found','not found'],
 ['Passenger-miles','116,702,980','150,466,149','174,687,802','253,905,182','not found','not found'],
 ['Passenger revenue','not found','not found','$3,453,818','not found','not found','not found'],
 ['Freight tons','1,996,355','2,046,195','2,144,327','not found','not found','not found'],
 ['Freight ton-miles','not found','555,438,159','687,786,049','not found','not found','not found'],
 ['Freight revenue','not found','not found','$6,924,130','not found','not found','not found'],
 ['Other revenue {{D}}','not found','not found','$1,228,465','not found','not found','not found'],
 ['Gross earnings','not found','$10,081,804','$11,606,413','$15,964,448','$17,032,816','$20,209,282'],
 ['Working expenses {{D}}','not found','$6,856,587','not found','not found','not found','not found'],
 ['Net earnings','not found','$3,225,217','not found','not found','not found','not found'],
 ['Cents per passenger-mile','2.45','2.10','1.98','not found','not found','not found'],
 ['Cents per ton-mile','not found','1.10','1.006','0.913','0.84','not found']])
T['t5']=tbl(['Derived metric','Year','Result'],[
 ['Average passenger trip','1885 / 1886 / 1887','70.23 / 79.22 / 84.92 miles'],
 ['Average freight haul','1886 / 1887','271.45 / 320.75 miles'],
 ['Revenue per passenger','1887','$1.679'],
 ['Revenue per passenger-mile','1887','1.9771 cents'],
 ['Revenue per ton-mile','1887','1.0067 cents'],
 ['Operating ratio','1886','68.01%'],
 ['Passenger / freight / other share of revenue','1887','29.76% / 59.66% / 10.58%'],
 ['Return on $65,000,000 paid-up stock','1886','4.96% (3.23% on $100 million authorised)']])
T['t6']=tbl(['Town','1871','1881','1891','1901'],[
 ['Winnipeg','241','7,985','25,642','42,340'],['Brandon','–','about 0 (founded 1881)','3,778','5,620'],['Regina','–','–','about 1,681','2,249'],['Moose Jaw','–','–','about 1,200','1,558'],['Medicine Hat','–','–','about 1,000','1,570'],['Calgary','–','about 100','3,876','4,392'],['Vancouver','–','–','13,685','26,133'],['Fort William','–','690','2,176','3,633'],['Manitoba','25,228','62,260','152,506','255,211'],['North-West Territories','18,000','25,515','66,799','158,940'],['British Columbia','36,247','49,459','98,173','178,657']])
T['t7']=tbl(['Station','Miles from Montreal','Stage'],[
 ['Montreal','0','Acquired 1881–82'],['Ottawa','120','Canada Central, 1881'],['Callander (Bonfield)','344','1881 charter terminus'],['Sudbury','440','1883'],['White River','751','May 1885'],['Port Arthur / Fort William','993','1882–83'],['Kenora (Rat Portage)','1,291','1882'],['Winnipeg','1,424','1881'],['Brandon','1,557','1881'],['Regina','1,781','Aug 1882'],['Moose Jaw','1,823','Autumn 1882'],['Swift Current','1,933','Autumn 1882'],['Medicine Hat','2,082','Jun 1883'],['Calgary','2,262','Aug 1883'],['Banff','2,344','Late 1883'],['Field','2,399','1884'],['Donald / Glacier','2,479','1885'],['Revelstoke','2,524','1885'],['Craigellachie','2,552','7 Nov 1885'],['Kamloops','2,653','1884–85'],['Port Moody','2,893','Through service 4 Jul 1886'],['Vancouver','2,905','23 May 1887']])
F={}
F['fig1']=bars(1,'Public aid to the company','Principal items of public money and land, in millions of Canadian dollars (acres valued at the 1886 settlement price of $1.50).',[('Cash subsidy',25,'$25.0m'),('1884 loan',22.5,'$22.5m'),('Govt lines',37.8,'$37.8m')],'1881 contract, 1884 Act, Innis.{{r:1,3}}')
F['fig2']=cols(2,'Gross earnings','Gross earnings in millions of Canadian dollars; years with no figure are left out.',[('1886',10.08,'$10.1m'),('1887',11.61,'$11.6m'),('1889',15.96,'$16.0m'),('1890',17.03,'$17.0m'),('1891',20.21,'$20.2m')],'CPR annual reports via the Commercial and Financial Chronicle.{{r:5,6}}')
body='''<p>The <b>Canadian Pacific Railway</b> (CPR) is a Canadian railway company created by the Act of 15 February 1881 to build and run a line from Callander, Ontario, to the Pacific coast, about 2,550 miles.{{r:1}} A syndicate led by George Stephen undertook the work for a $25 million cash subsidy, 25 million acres of land, about 713 miles of government-built line and a 20-year ban on competing lines south of its route.{{r:1,3}} The last spike was driven by the director Donald A. Smith at Craigellachie, British Columbia, on 7 November 1885, and the first scheduled transcontinental train ran from Montreal to Port Moody in 139 hours in June and July 1886.{{r:11,13}}</p>
<p>This article covers the years from the 1871 promise to British Columbia to the Crow's Nest Pass Agreement of 1897. The company survived two cash crises, in 1884 and 1885, with government loans, and reported gross earnings of $10,081,804 in 1886 and $20,209,282 in 1891.{{r:3,5,6}}</p>

<h2>History</h2>
<h3>Politics and the contract</h3>
<p>British Columbia joined Confederation on 20 July 1871 on a pledge of a railway in ten years. The Pacific Scandal of 1872–73 brought down the first Macdonald government, and Alexander Mackenzie's government built sections as public works in 1874–78.{{r:3}} Macdonald's government signed the contract with the syndicate on 21 October 1880, and the Act and letters patent followed in February 1881.{{r:1,3}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
{{table:t2}}
{{figure:fig1}}
{{table:t3}}
<p>The Chinese labour force in British Columbia is put at about 15,000 men in 1881–85, paid $1.00 a day and finding their own board and gear, against $1.50 to $2.50 for white workers, with more than 600 documented deaths {{S}}.{{r:12}} William Cornelius Van Horne became general manager on 1 January 1882, and the line reached Regina on 23 August 1882, Calgary on 15 August 1883 and the Kicking Horse in 1884.{{r:3,12}}</p>

<h3>Case study: the 1884 loan and the 1885 Relief Act</h3>
<p>By early 1884 the company had run out of cash on the Lake Superior and Rocky Mountain work. Parliament passed the Loan Act on 5 March 1884, lending $22,500,000 at 5%, secured by a first lien and floated partly through a £5,000,000 London loan.{{r:3,8}} In March 1885 the North-West Rebellion began and Van Horne moved more than 3,000 militia west in nine days over unfinished gaps, which won political support.{{r:3,12}} By then the company had more than $7,000,000 of floating debt and unpaid wages {{S}}. The Relief Act of 20 July 1885 authorised $35,000,000 of 5% first-mortgage bonds, of which the government held $20,000,000 as security and the company sold $15,000,000 through Baring Brothers, plus a $5,000,000 temporary advance.{{r:3,9}}</p>
<p>On 15 July 1886 the company repaid both loans with $19,150,700 in cash and the surrender of 6,793,014 acres at $1.50 an acre ($10,189,521), keeping 18,206,986 acres {{D}}.{{r:3}} The sums do not match the $27.5 million principal exactly and the dossier does not explain the difference.</p>

<h3>Opening and expansion</h3>
<p>The Pacific Express left Montreal on 28 June 1886 and reached Port Moody on 4 July, 139 hours over 2,893 miles; the line to Vancouver opened on 23 May 1887 and the steamship <i>Abyssinia</i> brought the first Yokohama traffic on 14 June.{{r:3,13}} The company leased the Ontario and Quebec and St. Lawrence and Ottawa railways (999 years, 1884), the New Brunswick Railway (990 years, 1890) and took control of the Soo Line and the Duluth, South Shore and Atlantic in 1888–90.{{r:2,3}} The Short Line across Maine opened on 3 June 1889.{{r:3}}</p>

<h2>Network</h2>
<p>The charter line ran from Callander to Port Moody. By the end of 1886 the company operated 4,464 miles, by 1887 4,660 and by 1888 4,960.{{r:2,4,5}}</p>
{{table:t7}}
<ul>
<li><b>Passes and bridges.</b> Kicking Horse Pass (5,339 ft) with a temporary 4.5% grade over 4.4 miles until the 1909 spiral tunnels; Rogers Pass (4,363 ft) with 31 snowsheds; the Cisco cantilever bridge (1884, 525 ft long, 315 ft main span); the Lachine bridge (1887, 3,535 ft).{{r:3,12}}</li>
<li><b>Branches.</b> Pembina Branch (about 65 miles, 1878–80); Sudbury–Sault Ste. Marie (182 miles, 1887–88); Calgary and Edmonton (leased 1891, about 295 miles); Crow's Nest Pass line (309.5 miles, 1897–98).{{r:3,12}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
{{table:t4}}
{{figure:fig2}}
{{table:t5}}
<p>One-off figures: grain carried in the year to 30 June 1882 was 3,937,166 bushels; Fort William elevator capacity built in 1885–86 was 1,500,000 bushels; Sessional Papers record 27,911,287 bushels of wheat in a later year.{{r:2,3}} Freight density was 93,781 ton-miles a mile in 1885 and 217,112 in 1890.{{r:3}} Cattle and freight cars tripled in 1883 and nearly doubled in 1885, and more than 1,000 colonist cars were built.{{r:3,12}}</p>
<h3>Dividends and debt</h3>
<p>The government guaranteed 3% a year on $65,000,000 of stock from 1883 to 17 August 1893, funded from the company's $15,942,645 deposit; the company reached a total of 5% in 1890–93, paid 2.5% in 1894, nothing in the first half of 1895 and 1.5% from late 1895 {{S}}.{{r:3,4,6}} Funded debt included $25,000,000 of 5% land-grant bonds authorised in 1881 ($10,000,000 first issued), the 1885 first-mortgage bonds (£7,191,500), the 1888 land-grant bonds and 4% consolidated debenture stock authorised in 1889.{{r:3,4}} Eastern and short-line subsidies were $3,200 to $6,000 a mile, and the Crow's Nest line received $3,404,720 ($11,000 a mile for 309.5 miles).{{r:3,12}}</p>
<h3>Fares and rates</h3>
<p>Average passenger revenue fell from 2.45 cents a passenger-mile in 1885 to 2.10 in 1886 and 1.98 in 1887, and freight from 1.10 cents a ton-mile in 1886 to 0.84 in 1890.{{r:4,5,6}} Colonist tickets from Halifax, Quebec or Montreal to Winnipeg cost about $12–$15 in the mid-1880s {{S}}.{{r:3,12}} Western rates were set higher than eastern until 1897. Overland freight from St Paul to Winnipeg cost $60–$100 a ton before 1881; rail cut Winnipeg to the lakehead to about 15–20 cents a bushel ($5.00–$6.67 a ton); canal grain tolls fell from 20 cents to 2 cents a ton in 1885–92.{{r:3,7}}</p>

<h2>Impact on towns and industries</h2>
{{table:t6}}
<p>Winnipeg grew 221.1% between 1881 and 1891 {{D}}, Fort William 215.4% {{D}}, Manitoba 144.9% {{D}}, the North-West Territories 161.8% {{D}} and British Columbia 98.5% {{D}}.{{r:15,16,17}}</p>
<h3>Case study: Vancouver, the railway terminus</h3>
<p>The terminus moved 12 miles from Port Moody to Coal Harbour and English Bay in 1884–87, with about 6,000 acres granted by British Columbia; Vancouver was incorporated in April 1886, was hit by the Great Fire of 13 June 1886, and received its first through train on 23 May 1887.{{r:3,12}} It grew to 13,685 people by 1891 (13,709 adjusted to 1941 boundaries) and 26,133 by 1901.{{r:15,16}}</p>
<h3>Case study: the prairie towns and the grain trade</h3>
<p>Brandon (May 1881), Regina and Moose Jaw (1882), Medicine Hat (1883) and Calgary (August 1883) were founded or grew as divisional points. The company priced prairie land at $2.50 an acre and up.{{r:12,17}} Canada received 903,000 immigrants in 1881–91 but net migration was −205,000; only Manitoba, the North-West and British Columbia gained.{{r:15}}</p>
<h3>Industries</h3>
<ul>
<li><b>Coal.</b> Banff and Canmore, Lethbridge and later the Crow's Nest Pass supplied locomotive fuel and prairie heating.{{r:3}}</li>
<li><b>Lumber and salmon.</b> Rail opened eastern and prairie markets to British Columbia lumber and canned salmon.{{r:12}}</li>
<li><b>Silk and tea.</b> Chartered steamers (1887) and the three <i>Empress</i> liners (1891) gave a Yokohama–Vancouver–Montreal–London route about 10–14 days faster than Suez {{S}}.{{r:3}}</li>
<li><b>Travel time.</b> Before 1885 the journey from Montreal to British Columbia went via the US lines and coastal steamer and took about 14–21 days.{{r:13}}</li>
</ul>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Incorporation date.</b> 15 February 1881 (Royal Assent),{{r:1}} 16 February (letters patent){{r:12}} and 18 February (as printed in 1888).{{r:5}}</li>
<li><b>1887 passenger rate.</b> 1.98 cents, which matches $3,453,818 ÷ 174,687,802, against 1.93 in another OCR copy, likely a misread.{{r:4,5}}</li>
<li><b>1887 other revenue.</b> $1,228,465 derived against $1,223,465 printed in OCR text, a $5,000 difference.{{r:5}}</li>
<li><b>1886 freight rate.</b> 1.10 cents in one issue and 1.20 in another.{{r:5}}</li>
<li><b>1891 populations.</b> Winnipeg 25,642 or 25,639 and Vancouver 13,685 or 13,709, contemporaneous against adjusted to 1941 boundaries.{{r:15,16}}</li>
<li><b>Arrival of the first train.</b> 4 July 1886 in the standard record; some summaries say 3 July.{{r:13}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Annual traffic and earnings for 1888–95, commodity tonnage and revenue by class, employee numbers, payroll and rolling stock were not found; the dossier points to the CPR annual reports of 1883–95 and the Sessional Papers.{{r:2}}</li>
<li>The total cost of road and equipment was not found; the dossier gives only that capital outlay exceeded $130 million by the late 1880s {{S}}.{{r:2,3}}</li>
<li>Several sources are secondary or Wikimedia-hosted copies of periodicals, and a 1903 report is cited for a figure from the late 1880s or 1890s.{{r:2,9}}</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
