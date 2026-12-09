# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='uganda-railway'
refs=parse_refs(ROOT/'docs/dossiers/uganda.md')
A=[(-4.0500,39.6667),(-4.0250,39.6250),(-3.9667,39.5500),(-3.8667,39.4667),(-3.7667,39.2833),(-3.7333,39.0500),(-3.3961,38.5561),(-2.9833,38.4667),(-2.6833,38.1667),(-2.4167,37.9667),(-2.2750,37.8250),(-2.0167,37.3667),(-1.9000,37.1333),(-1.7333,37.1167),(-1.4500,36.9833),(-1.2921,36.8219)]
B=[(-1.2921,36.8219),(-1.2467,36.6633),(-1.1069,36.6428),(-0.9333,36.5833),(-0.7167,36.4333),(-0.5000,36.3167),(-0.2833,36.0667),(-0.3333,35.9333),(-0.2500,35.7333),(-0.1667,35.6833),(-0.1667,35.6000),(-0.2000,35.4667),(-0.2000,35.3333),(-0.1500,35.2000),(-0.0667,35.0500),(-0.0667,34.8167),(-0.1000,34.7500)]
towns=[('Mombasa',-4.05,39.6667,'end',True,14),('Voi',-3.3961,38.5561,'end',False,-6),('Tsavo',-2.9833,38.4667,'start',False,-8),('Nairobi',-1.2921,36.8219,'start',True,14),('Naivasha',-0.7167,36.4333,'end',False,-6),('Nakuru',-0.2833,36.0667,'start',False,-10),('Mau Summit',-0.1667,35.6833,'end',False,-10),('Kisumu',-0.1,34.75,'end',True,14)]
lead=mkmap([(A,'sm-built','Mombasa–Nairobi, 1896–99'),(B,'sm-new','Nairobi–Lake Victoria, 1899–1901')],towns,
 [('sm-built','To Nairobi, 1896–99'),('sm-new','To Lake Victoria, 1899–1901')],'Schematic · tracks simplified',m=50,kw=210,kpos='tr',labels=[('Indian Ocean',-3.0,39.9,True),('Lake Victoria',-1.0,34.6,True)])
P=lambda n,la,lo,s:{"name":n,"lat":la,"lon":lo,"section":s}
meta={"id":ID,"title":"Uganda Railway","shortDesc":"Mombasa to Lake Victoria, built 1896–1901",
 "kicker":"Railway History · East Africa",
 "blurb":"The 584-mile British state railway from Mombasa to Kisumu, built with about 32,000 Indian labourers at a cost of £5.5 million, and the cause of Nairobi's founding.",
 "region":"East Africa","era":"1896–1926","kind":"Main line railway",
 "tags":["kenya","uganda","mombasa","nairobi","kisumu","indian-labour","british-empire"],
 "categories":["Railway lines opened in 1901","Metre gauge railways in Kenya","Rail transport in Kenya","History of Kenya"],
 "coords":{"lat":-1.29,"lon":36.82},
 "places":[P("Mombasa and Kilindini",-4.05,39.6667,"network"),P("Tsavo River bridge",-2.9833,38.4667,"case-study-the-tsavo-lions-and-the-labour-force"),P("Nairobi",-1.2921,36.8219,"case-study-nairobi-1899-to-1914"),P("Mau Summit",-0.1667,35.6833,"network"),P("Nakuru",-0.2833,36.0667,"network"),P("Kisumu (Port Florence)",-0.1,34.75,"history")],
 "leadImage":{"file":"lead.svg","caption":"The Uganda Railway as built from 1896 to 1901: Mombasa to Nairobi by 1899, then up the Kikuyu and Mau escarpments to Port Florence (Kisumu) on Lake Victoria. Positions are approximate.",
  "alt":"Schematic map of Kenya with a black line from Mombasa on the coast to Nairobi, then a red line climbing to Nakuru and ending at Kisumu on Lake Victoria."},
 "related":["gotthardbahn","great-indian-peninsula"],
 "see_also":[{"id":"great-indian-peninsula","title":"Great Indian Peninsula Railway","note":"the Indian railway whose labour and metre-gauge stock served East Africa"},{"id":"canadian-pacific","title":"Canadian Pacific Railway (1881–1890s)","note":"another imperial railway built to hold a territory"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Money is in nominal pounds sterling; the railway's own accounts were kept in rupees at 15 to the pound. Annual traffic figures were found only for a few years, and station dates and distances in the middle of the line are secondary."}],
 "infobox":{"title":"Uganda Railway","sub":"later Kenya and Uganda Railway",
  "rows":[["Act","14 August 1896 {{R}}"],["Route","Mombasa to Port Florence (Kisumu), 584 miles {{R}}"],["Gauge","Metre (1,000 mm) {{R}}"],["Railhead at Lake Victoria","19–20 December 1901 {{R}}"],["Final cost","£5,502,592 {{R}}"],["Indian labourers","31,983 imported; 2,493 died {{R}}"],["Highest point","Mau Summit, 8,322 ft {{R}}"],["Debt cleared","November 1925; £7,909,295 paid in all {{R}}"],["Owner","British Treasury; Protectorate from 1 Oct 1903 {{R}}"]]},
 "events":[{"date":"1896-01-24","text":"The first 350 Indian labourers land at Mombasa."},{"date":"1896-05-30","text":"The first rail is laid at Kilindini, Mombasa."},{"date":"1896-08-14","text":"The Uganda Railway Act receives Royal Assent with £3,000,000 authorised."},{"date":"1897-12-15","text":"Changamwe, the first mainland station, opens."},{"date":"1898-12-09","text":"Lieutenant-Colonel Patterson shoots the first of the Tsavo man-eating lions."},{"date":"1899-05-30","text":"The railhead reaches Nairobi."},{"date":"1900-06-25","text":"A second Act lifts the grant to £4,930,000."},{"date":"1901-12-20","text":"The last key is driven at Port Florence (Kisumu) on Lake Victoria."},{"date":"1902-12-18","text":"A third Act raises the ceiling to £5,550,000."},{"date":"1903-10-01","text":"The line passes to the East Africa Protectorate administration."},{"date":"1912-01-01","text":"The Busoga Railway opens in Uganda."},{"date":"1925-11-01","text":"The last Treasury annuity payment clears the construction debt."}],
 "facts":["the Uganda Railway cost £5,502,592, 83.4% over the £3,000,000 first authorised in 1896?","31,983 Indian labourers were brought to build the Uganda Railway, and 2,493 of them died?","Nairobi was an empty grazing swamp before the railway made it a depot in 1899?","Mau Summit, at 8,322 ft, was the highest point on the British Empire's railways when the line opened?","27 steel viaducts on the Mau descent were made in the United States because of British engineering strikes?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['1891–92','Macdonald survey: 657 miles, estimated £2,240,000.{{r:2,12}}'],
 ['Aug 1895','Government decides to build a state railway.{{r:10,12}}'],
 ['11 Dec 1895','Chief engineer George Whitehouse arrives at Mombasa.{{r:10,11}}'],
 ['24 Jan 1896','First 350 Indian labourers land.{{r:11}}'],
 ['30 May 1896','First rail laid at Kilindini.{{r:10,11}}'],
 ['14 Aug 1896','Uganda Railway Act 1896, £3,000,000.{{r:1}}'],
 ['15 Dec 1897','Changamwe opens; railhead near Voi.{{r:11}}'],
 ['Feb 1898','Public service Mombasa–Voi.{{r:11}}'],
 ['Mar–Dec 1898','Tsavo lions halt work; shot 9 and 29 Dec.{{r:10,11}}'],
 ['30 May 1899','Railhead reaches Nairobi.{{r:10,11}}'],
 ['25 Jun 1900','Act raises grant to £4,930,000.{{r:3,10}}'],
 ['19–20 Dec 1901','Railhead reaches Port Florence (Kisumu).{{r:4,11}}'],
 ['18 Dec 1902','Act raises grant to £5,550,000.{{r:3,10}}'],
 ['1 Oct 1903','Committee hands the line to the East Africa Protectorate.{{r:4,10}}'],
 ['1904–05','First net working profit, £2,639.{{r:10}}'],
 ['1 Jan 1912','Busoga Railway opens, 61 miles.{{r:10}}'],
 ['Oct 1913','Thika branch, 32 miles.{{r:10}}'],
 ['1915','Magadi Railway, 91 miles.{{r:10}}'],
 ['Nov 1925','Last Treasury annuity paid.{{r:3,10}}']])
T['t2']=tbl(['Item','£, nominal','Date'],[
 ['Survey grant','20,000 {{R}}','1891'],
 ['Cabinet working estimate','1,750,000 {{E}}','1895'],
 ['Macdonald survey estimate','2,240,000 {{E}}','1892'],
 ['First Act','3,000,000 {{R}}','1896'],
 ['Second Act','4,930,000 {{R}}','1900'],
 ['Third Act','5,550,000 {{R}}','1902'],
 ['Final capital cost','5,502,592 {{R}}','1903–04'],
 ['Overrun on 1896 Act','+2,502,592 (+83.42%) {{D}}','—'],
 ['Cost per mile (584 miles)','9,422 {{D}}','—'],
 ['Annual Treasury annuity','319,112 {{R}}','1896–1925'],
 ['Total paid by taxpayers','7,909,295 {{R}}','Nov 1925']],left=(0,))
T['t3']=tbl(['Category','Workers','Share'],[
 ['Indian workers imported, 1896–1902','31,983 {{R}}','100%'],
 ['Died in East Africa','2,493 {{R}}','7.79% {{D}}'],
 ['Invalided to India','6,454 {{R}}','20.18% {{D}}'],
 ['Repatriated or dismissed','16,312 {{R}}','51.00% {{D}}'],
 ['Stayed in East Africa','6,724 {{R}}','21.02% {{D}}']])
T['t4']=tbl(['Station','Miles from Mombasa','Reached','Elevation / note'],[
 ['Mombasa / Kilindini','0','May 1896','deepwater port'],
 ['Changamwe','6','15 Dec 1897','after Salisbury Viaduct'],
 ['Voi','100','Dec 1897','engine depot'],
 ['Tsavo','132','1898','bridge; lions'],
 ['Makindu','207','1898','3,280 ft, yard'],
 ['Nairobi','326','30 May 1899','5,452 ft, HQ and workshops'],
 ['Limuru','352','late 1899','7,340 ft, Kikuyu summit'],
 ['Kijabe','371','1900','foot of Rift Valley descent'],
 ['Nakuru','449','1900','6,070 ft, divisional hub'],
 ['Mau Summit','491','1901','8,322 ft, highest point'],
 ['Port Florence (Kisumu)','584','19–20 Dec 1901','3,726 ft, lake terminus']],left=(0,2,3))
T['t5']=tbl(['Year','Gross receipts','Working expenses','Net','Ratio {{D}}'],[
 ['1903–04','£131,567','£191,668','−£60,101','145.68%'],
 ['1904–05','£153,794','£151,155','+£2,639','98.28%'],
 ['1905–06','£204,929','£148,251','+£56,678','72.34%'],
 ['1906–07','£241,212','£164,449','+£76,763','68.18%'],
 ['1907–08','£261,248','£196,535','+£64,713','75.23%'],
 ['1908–09','£229,284','£164,446','+£64,838','71.72%'],
 ['1910–11','£300,116','£201,597','+£98,519','67.17%'],
 ['1911–12','£360,224','£228,851','+£131,373','63.53%'],
 ['1912–13','£489,231','£280,185','+£209,046','57.27%'],
 ['1913–14','£546,345','£332,861','+£213,484','60.93%']])
T['t6']=tbl(['Town','Before the railway','After','Note'],[
 ['Nairobi','empty Maasai grazing swamp','11,512 (1906); about 14,000 (1911); 29,864 (1928) {{S}}','founded 1899 as depot and workshops'],
 ['Mombasa','about 15,000 (c. 1896–1901)','about 30,000 (c. 1911) {{S}}','port moved to Kilindini'],
 ['Kisumu','Luo fishing settlement, under 2,000','1906 and 1911 counts not found','founded 1901 as rail and steamer port'],
 ['Nakuru','no urban residents','1911 count not found','founded 1900 as depot']],left=(0,1,3))
F={}
F['fig1']=bars(1,'Capital cost against authority','Pounds sterling.',[('Macdonald estimate, 1892',2240000,'£2.24m'),('Act of 1896',3000000,'£3.0m'),('Act of 1900',4930000,'£4.93m'),('Act of 1902',5550000,'£5.55m'),('Final cost',5502592,'£5.50m')],'Dossier.{{r:1,3,4}}')
F['fig2']=bars(2,'Net working profit','Pounds sterling a year.',[('1904–05',2639,'£2,639'),('1907–08',64713,'£64,713'),('1911–12',131373,'£131,373'),('1913–14',213484,'£213,484'),('Annual annuity',319112,'£319,112')],'Dossier.{{r:3,10}}')
body='''<p>The <b>Uganda Railway</b> was the British state-owned metre-gauge line from Mombasa on the Indian Ocean to Port Florence (Kisumu) on Lake Victoria, 584 miles in all. It was authorised on 14 August 1896 and reached the lake on 19–20 December 1901.{{r:1,4}} It crossed what is now Kenya and not Uganda, which it served by lake steamer.{{r:1,10}}</p>
<p>It was built with 31,983 Indian indentured labourers, of whom 2,493 died, and cost £5,502,592, which was 83.4% more than the £3,000,000 first authorised.{{r:3,4,10}} The British Treasury funded it through annuities that ran to November 1925, and taxpayers paid £7,909,295 in all.{{r:3,10}} It made its first net profit in 1904–05.{{r:10}}</p>

<h2>History</h2>
<h3>Survey and decision</h3>
<p>Captain J. R. L. Macdonald surveyed the route in 1891–92 for 657 miles at a cost of £2,240,000, for a lighter 3 ft 6 in line.{{r:2,12}} After the Imperial British East Africa Company's territory passed to the Crown on 1 July 1895, the government chose to build the railway itself. The gauge was changed to metre with 50 lb rails, to suit Indian rolling stock.{{r:2,10,12}}</p>
{{table:t1}}
<h3>Construction and finance</h3>
<p>The Treasury paid for the railway by terminable annuities of £319,112 a year, not from the Protectorate's own budget.{{r:1,3,10}} Sir Michael Hicks Beach arranged the Acts of 1896, 1900 and 1902, and Whitehouse directed the work in the field.{{r:2,3,4}}</p>
{{table:t2}}
{{figure:fig1}}
<p>The dossier names six causes of the overrun: the upgrade from the Macdonald specification; the waterless Taru Desert, where water was hauled by train; Mombasa Island's creek crossing and the tsetse belt that killed draught animals; disease and the Tsavo lions; the Rift Valley escarpments, with four temporary wire-rope inclines and 27 steel viaducts on the Mau descent, built in the United States because of British engineering strikes; and the 1897–98 Uganda mutiny and Indian famine.{{r:4,10,13}}</p>
<h3>Case study: the Tsavo lions and the labour force</h3>
<p>Work at Tsavo, mile 132, halted in 1898 when two man-eating lions attacked camps until Lt.-Col. J. H. Patterson shot them in December.{{r:10,11}} The official count was 28 Indian workers killed. Patterson's 1907 book gave 135 including African porters and villagers.{{r:11}}</p>
{{table:t3}}
<p>Of the 6,724 who stayed, about 2,000 were kept in railway service and about 4,724 went into trade, craft and clerical work, opening <i>dukas</i> at stations from Voi to Kisumu.{{r:4,10,11}} The number of African wage labourers was not tallied.{{r:10}}</p>
<h3>Case study: the capital overruns and the 0.5 anna rate</h3>
<p>The railway's net profit in its best pre-war year, £213,484 in 1913–14, never reached the £319,112 annuity.{{r:3,10}} The dossier argues that the gap pushed the Protectorate towards settler land policy, with the Crown Lands Ordinance of 1902, and towards a rate of 0.5 anna per ton-mile for bulky produce against an average haulage cost of 2.24 annas.{{r:8,10,12}}</p>

<h2>Network</h2>
<p>The line climbed from the coast through the Taru Desert to Voi, crossed the Athi plains to Nairobi, climbed to 7,340 ft at Limuru, fell about 1,500 ft into the Rift Valley, and rose again to Mau Summit at 8,322 ft before descending to the Kano plains and the lake.{{r:4,10}} The Salisbury Viaduct joined Mombasa Island to the mainland.{{r:11,13}}</p>
{{table:t4}}
<ul>
<li><b>Mau viaducts:</b> 27 steel viaducts between roughly miles 495 and 535, built in 1901.{{r:4,10}}</li>
<li><b>Busoga Railway:</b> 61 miles from Jinja to Namasagali in Uganda, opened on 1 January 1912.{{r:10}}</li>
<li><b>Thika and Magadi branches:</b> 32 miles from Nairobi, 1913, and 91 miles from Konza, 1915.{{r:10}}</li>
<li><b>Lake steamers:</b> <i>William Mackinnon</i> of 110 tons, then <i>Winifred</i> and <i>Sybil</i> of 700 tons each in 1903, linked Kisumu to Entebbe, Port Bell and Jinja.{{r:5,10}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating results</h3>
<p>Annual accounts were kept in rupees at 15 to the pound.{{r:6,7}} Passenger and tonnage series are patchy: 71,680 passengers in 1904–05 and 442,479 in 1911–12, and 115,767 long tons of goods in 1911–12 against 172,694 in 1912–13.{{r:6}}</p>
{{table:t5}}
{{figure:fig2}}
<p>Return on capital before debt service rose from 0.05% in 1904–05 to 3.88% in 1913–14.{{r:10}} Working surpluses went to Protectorate revenue, and Imperial grants-in-aid to the Protectorate totalled £2,843,383 over the early colonial years.{{r:10}} The railway never had shareholders or dividends.{{r:1}}</p>
<h3>Fares and rates</h3>
<p>Third class cost 3 cents a mile (0.48d.), with group rates for labourers. First and second class rates were not found.{{r:8}} Average goods haulage cost 86.93 pies (2.24d.) per ton-mile in 1905, and bulky country produce paid 0.5 anna.{{r:8}} Head porterage before 1901 cost about £60 a ton, took 60 to 90 days and was replaced by a journey of about 48 hours, a cost cut of over 97% for produce.{{r:9,10,13}}</p>

<h2>Impact on towns and industries</h2>
{{table:t6}}
<h3>Case study: Nairobi, 1899 to 1914</h3>
<p>Nairobi was a railway depot chosen for its water supply and its position before the Kikuyu escarpment.{{r:10,12}} The railway moved its headquarters and workshops there in July 1899, and it became the Protectorate's capital.{{r:10,11}} Its official population was 11,512 in 1906.{{r:14}}</p>
<h3>Case study: Uganda cotton and the lake steamers</h3>
<p>Uganda exported 43 tons of cotton in 1905–06 and 645 tons of ginned cotton in 1907–08, carried by lake steamers and the railway, and later the Busoga line.{{r:7,10}} Kenyan maize, coffee and hides became viable exports after the 1905 rate cuts, and the European settler population rose from a few dozen in 1901 to over 3,000 by 1914.{{r:6,8,10}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Length.</b> 657 miles surveyed, 584 built, 572 after realignment in some sources, and 660 in popular summaries.{{r:2,4,9,10,11}}</li>
<li><b>Cost.</b> £5,502,592 certified, £5,550,000 authorised, £5,331,000 in the 1911 <i>Britannica</i> from interim figures.{{r:3,4,10,13}}</li>
<li><b>Completion.</b> The railhead reached the lake on 19–20 December 1901; the formal handover was 1 October 1903.{{r:4,10,11}}</li>
<li><b>Tsavo deaths.</b> 28 in official records, 135 in Patterson.{{r:11}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Annual commodity tonnage and revenue, passenger-miles, staff and payroll, 1911 township counts for Kisumu and Nakuru, and first and second class fares were not found.{{r:6,7,8}}</li>
<li>Most station dates and distances between Mombasa and Nairobi are secondary and approximate.{{r:10,11}}</li>
<li>The settler policy argument is the dossier's interpretation of motive and not a documented decision.</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
