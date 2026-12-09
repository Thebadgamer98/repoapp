# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='tokaido-shinkansen'
refs=parse_refs(ROOT/'docs/dossiers/shinkansen.md')
L=[(35.6812,139.7671),(35.5075,139.6176),(35.2564,139.1556),(35.1036,139.0777),(35.1264,138.9108),(34.9717,138.3889),(34.7039,137.7347),(34.7628,137.3819),(35.1709,136.8815),(35.3156,136.6856),(35.3147,136.2897),(34.9858,135.7588),(34.7335,135.5003)]
towns=[('Tōkyō',35.6812,139.7671,'end',True,-8),('Shin-Yokohama',35.5075,139.6176,'end',False,14),('Odawara',35.2564,139.1556,'end',False,14),('Shizuoka',34.9717,138.3889,'start',False,-10),('Hamamatsu',34.7039,137.7347,'start',False,14),('Nagoya',35.1709,136.8815,'start',True,-10),('Maibara',35.3147,136.2897,'end',False,-10),('Kyōto',34.9858,135.7588,'start',False,-10),('Shin-Ōsaka',34.7335,135.5003,'end',True,14)]
lead=mkmap([(L,'sm-built','Tōkaidō Shinkansen, 1964')],towns,[('sm-built','Tōkaidō Shinkansen, opened 1 October 1964')],'Schematic · north–south scale exaggerated',m=46,kw=230,kpos='tr',vs=2.2)
P=lambda n,la,lo,s:{"name":n,"lat":la,"lon":lo,"section":s}
meta={"id":ID,"title":"Tōkaidō Shinkansen","shortDesc":"Japan's first high-speed line and JNR's debts, 1958–87",
 "kicker":"Railway History · Japan",
 "blurb":"The 515-km line from Tokyo to Osaka that opened in 1964 at nearly twice its approved budget and became the model for high-speed rail, within the national railway's slide into debt.",
 "region":"Japan","era":"1958–1987","kind":"High-speed railway",
 "tags":["japan","shinkansen","jnr","high-speed","tokyo","osaka","world-bank"],
 "categories":["High-speed railway lines in Japan","Railway lines opened in 1964","Standard gauge railways in Japan","Japanese National Railways"],
 "coords":{"lat":35.1,"lon":137.6},
 "places":[P("Tōkyō Station",35.6812,139.7671,"network"),P("Shin-Yokohama",35.5075,139.6176,"case-study-shin-yokohama-and-k-hoku-ward"),P("New Tanna Tunnel",35.1036,139.0077,"network"),P("Nagoya",35.1709,136.8815,"network"),P("Gifu-Hashima",35.3156,136.6856,"network"),P("Kyōto",34.9858,135.7588,"network"),P("Shin-Ōsaka",34.7335,135.5003,"network")],
 "leadImage":{"file":"lead.svg","caption":"The Tōkaidō Shinkansen as opened on 1 October 1964, from Tōkyō to Shin-Ōsaka. The map is schematic and stretched north to south.",
  "alt":"Schematic map of central Honshu with a red line from Tōkyō through Shin-Yokohama, Shizuoka, Nagoya and Kyōto to Shin-Ōsaka."},
 "related":["gotthardbahn","central-pacific"],
 "see_also":[{"id":"gotthardbahn","title":"Gotthard Railway","note":"another line whose cost rose far above its estimate"},{"id":"central-pacific","title":"Central Pacific Railroad","note":"a pioneering line built with public help"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. Money is in nominal yen. The dossier found only benchmark years for ridership and for Japanese National Railways (JNR) finances, and JNR figures are system-wide, not for the Shinkansen alone."}],
 "infobox":{"title":"Tōkaidō Shinkansen","sub":"Japanese National Railways",
  "rows":[["Opened","1 October 1964 {{R}}"],["Length","515.4 km built; 552.6 km tariff distance {{R}}"],["Gauge and power","1,435 mm; 25 kV 60 Hz AC {{R}}"],["Stations at opening","12 (Mishima added 1969) {{R}}"],["Approved budget","¥194.8 billion, 1958 {{S}}"],["Final cost","about ¥380 billion {{S}}"],["World Bank loan","US$80 million, 1961 {{R}}"],["Tunnels","66, about 68–69 km {{S}}"],["Operator since 1987","JR Central {{R}}"]]},
 "events":[{"date":"1949-06-01","text":"Japanese National Railways is established as a public corporation."},{"date":"1958-12-01","text":"The Diet approves the New Tōkaidō Line and an initial ¥194.8 billion budget."},{"date":"1959-04-20","text":"Groundbreaking at the Atami portal of the New Tanna Tunnel."},{"date":"1961-05-02","text":"The World Bank signs an US$80 million loan with JNR."},{"date":"1963-03-30","text":"A prototype train reaches 256 km/h on the Kamonomiya test section."},{"date":"1964-10-01","text":"The Tōkaidō Shinkansen opens between Tokyo and Shin-Osaka."},{"date":"1965-11-01","text":"The Hikari journey is cut from four hours to 3 hours 10 minutes."},{"date":"1969-04-25","text":"Mishima station opens."},{"date":"1972-03-15","text":"The Sanyō Shinkansen opens as far as Okayama."},{"date":"1976-11-01","text":"JNR shelves ¥2.54 trillion of debt and fares rise about 50%."},{"date":"1987-04-01","text":"JNR is divided; JR Central takes over the Tōkaidō Shinkansen."}],
 "facts":["the Tōkaidō Shinkansen opened on 1 October 1964, nine days before the Tokyo Olympics?","the line cost about ¥380 billion, 95.1% more than the ¥194.8 billion the Diet approved?","a World Bank loan of US$80 million for the line, signed in 1961, was fully repaid in 1982?","the first Hikari trains took four hours between Tokyo and Shin-Osaka, cut to 3 hours 10 minutes in November 1965?","Japan's national railway recorded its first net loss in 1964, the year the Shinkansen opened?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['1 Jun 1949','JNR established as a public corporation.{{r:3,14}}'],
 ['May 1955','Shinji Sogō becomes JNR president; Hideo Shima chief engineer.{{r:10,15}}'],
 ['Dec 1958','Diet approves the plan and ¥194.8 billion.{{r:8,11}}'],
 ['20 Apr 1959','Groundbreaking at Atami.{{r:10}}'],
 ['2 May 1961','World Bank Loan 281-JA, US$80 million.{{r:1}}'],
 ['Jun 1962','Kamonomiya model section opens.{{r:10}}'],
 ['30 Mar 1963','Test train reaches 256 km/h.{{r:10}}'],
 ['May 1963','Sogō and Shima resign over the cost overrun.{{r:10,15}}'],
 ['1 Oct 1964','Commercial service opens, 12 stations.{{r:11,16,17}}'],
 ['1 Nov 1965','Hikari cut to 3 hours 10 minutes.{{r:10,18}}'],
 ['25 Apr 1969','Mishima opens.{{r:8,19}}'],
 ['18 May 1970','Nationwide Shinkansen Railway Development Act.{{r:11,20}}'],
 ['15 Mar 1972','Sanyō Shinkansen to Okayama.{{r:18}}'],
 ['10 Mar 1975','Sanyō Shinkansen to Hakata.{{r:18}}'],
 ['26 Nov–3 Dec 1975','Eight-day strike halts JNR.{{r:3,19}}'],
 ['Nov 1976','Debt shelved; fares rise about 50%.{{r:21,22}}'],
 ['Dec 1980','JNR Reconstruction Promotion Act.{{r:3,19}}'],
 ['30 Jul 1982','Rinchō recommends splitting JNR; loan 281-JA repaid.{{r:3,12}}'],
 ['28 Nov 1986','Eight JNR reform laws passed.{{r:3}}'],
 ['1 Apr 1987','JNR ends; JR Central takes the line.{{r:4,24}}']])
T['t2']=tbl(['Item','Value','Tag'],[
 ['Approved budget, Dec 1958','¥194.8 billion (¥197.2 billion with rolling stock and interest)','S'],
 ['Final cost','about ¥380 billion','S'],
 ['Overrun','+¥185.2 billion (+95.1%)','D'],
 ['Cost per route-km','¥737.29 million','D'],
 ['World Bank loan','US$80 million, about ¥28.8 billion at ¥360 to the dollar','R'],
 ['Domestic funding','about ¥351.2 billion','D']],left=(0,))
T['t3']=tbl(['Station','Km from Tōkyō','Opened'],[
 ['Tōkyō','0.0','1 Oct 1964'],['Shin-Yokohama','25.5','1 Oct 1964'],['Odawara','76.7','1 Oct 1964'],['Atami','95.4','1 Oct 1964'],['Mishima','111.3','25 Apr 1969'],['Shizuoka','167.4','1 Oct 1964'],['Hamamatsu','238.9','1 Oct 1964'],['Toyohashi','274.2','1 Oct 1964'],['Nagoya','342.0','1 Oct 1964'],['Gifu-Hashima','367.1','1 Oct 1964'],['Maibara','408.2','1 Oct 1964'],['Kyōto','476.3','1 Oct 1964'],['Shin-Ōsaka','515.4','1 Oct 1964']])
T['t4']=tbl(['Measure','FY1964','FY1970','FY1975','FY1985'],[
 ['Tōkaidō Shinkansen passengers','11.0m (six months)','84.6m','157.0m (with Sanyō to Hakata)','not found'],
 ['JNR net result','−¥30.0bn','not found (FY1971: −¥234bn)','−¥914.1bn (FY1976)','−¥1,850bn'],
 ['JNR long-term debt','not found','¥2,603.7bn','¥5,458.2bn (FY1976)','¥23.6 trillion'],
 ['JNR employees','not found','not found','not found','326,000 (Mar 1985)']])
T['t5']=tbl(['Service','Fare / time','Note'],[
 ['Hikari, 1964, Tokyo–Shin-Osaka','¥2,480; 4 h, then 3 h 10 min from Nov 1965','2nd class {{R}}'],
 ['Kodama, 1964','¥2,280; 5 h, then 4 h','{{S}}'],
 ['Conventional limited express, before 1964','6 h 30 min','fare not found'],
 ['JNR tariffs, Nov 1976','+50%','nationwide {{R}}']],left=(0,))
T['t6']=tbl(['Stage','Debt or liabilities'],[
 ['JR East, JR Central, JR West, JR Freight and Shinkansen Holding Corp.','¥11.6 trillion direct, about ¥14.5 trillion with Shinkansen leases {{R}}'],
 ['JR Hokkaido, JR Shikoku, JR Kyushu','none; given a ¥1.3 trillion stabilisation fund {{R}}'],
 ['JNR Settlement Corporation','¥25.5 trillion {{R}}']],left=(0,1))
F={}
F['fig1']=bars(1,'Budget and cost','Billions of yen, nominal.',[('Approved budget, 1958',194.8,'¥194.8bn'),('Final cost, 1964',380,'about ¥380bn'),('World Bank loan',28.8,'¥28.8bn')],'Dossier.{{r:1,8,10}}')
F['fig2']=bars(2,'JNR net loss','Billions of yen, nominal.',[('FY1964',30,'¥30.0bn'),('FY1971',234,'¥234bn'),('FY1976',914.1,'¥914.1bn'),('FY1985',1850,'¥1,850bn')],'Dossier.{{r:16,17,22}}')
body='''<p>The <b>Tōkaidō Shinkansen</b> is the high-speed line from Tokyo to Shin-Osaka built by Japanese National Railways (JNR) and opened on 1 October 1964, nine days before the Tokyo Olympics.{{r:11,16}} It is 515.4 km long on standard gauge, with 25 kV AC electrification and no level crossings.{{r:7,8,9}}</p>
<p>The Diet approved ¥194.8 billion in December 1958, and the line cost about ¥380 billion, 95.1% more.{{r:8,10}} A US$80 million World Bank loan helped to pay for it.{{r:1}} JNR recorded its first net loss in the year it opened and was split into six passenger companies and a freight company on 1 April 1987, when JR Central took over the line.{{r:4,16,24}}</p>

<h2>History</h2>
<h3>Planning and the opening</h3>
<p>JNR was set up on 1 June 1949.{{r:3,14}} A trunk line committee in 1956 studied the saturation of the narrow-gauge Tōkaidō Main Line, and in December 1958 the Diet approved a new standard-gauge line.{{r:8,10,11}} President Shinji Sogō and chief engineer Hideo Shima led the project.{{r:10,15}} A 32 km model section at Kamonomiya opened in 1962, and a test train reached 256 km/h on 30 March 1963.{{r:10}}</p>
{{table:t1}}
<h3>Construction and finance</h3>
<p>The dossier says the first budget was deliberately set low to win over the Ministry of Finance and road interests, and that true costs emerged in 1962–63.{{r:10,15}} Land prices rose fast along the Pacific belt. The line needed 66 tunnels, about 68 to 69 km in all, and over 3,000 bridges and viaducts, on a minimum curve radius of 2,500 m.{{r:8,10,25}} Soft ground near Sekigahara and the Nōbi plain settled in 1964–65, and trains kept a four-hour schedule until November 1965.{{r:10,18}}</p>
{{table:t2}}
{{figure:fig1}}
<p>Sogō and Shima resigned in May 1963 when the overrun became public.{{r:10,15}} The World Bank loan was signed on 2 May 1961 and paid off in 1982.{{r:1,12}}</p>
<h3>Case study: from the 1964 loss to the 1976 package</h3>
<p>JNR had profits from 1957 to FY1963 and held ¥160 billion in reserves, but it lost ¥30.0 billion in FY1964 and had spent the reserves by 1966.{{r:6,16,17}} In FY1971 it lost ¥234 billion before depreciation.{{r:16}} In November 1976 the Diet shelved ¥2,540,405 million of debt and granted about ¥59.1 billion in interest-free loans and ¥185.0 billion in interest subsidies, alongside an average 50% fare rise, yet JNR lost ¥914.1 billion that year.{{r:21,22}} The dossier cites several causes: the Diet had to legislate every fare rise until December 1977; new rural lines were forced on JNR; and unions struck for eight days in late 1975.{{r:3,19,22,23}}</p>
<h3>The 1987 division</h3>
<p>JNR's ¥37.1 trillion of liabilities were shared out on 1 April 1987.{{r:4,5,24}} The line passed to JR Central, with the track held by a Shinkansen holding company that leased it.{{r:5,6}}</p>
{{table:t6}}

<h2>Network</h2>
<p>The line ran from Tōkyō to Shin-Ōsaka with 12 stations at opening. Shin-Ōsaka sits 3.8 km north of Ōsaka station so that trains could later run on west.{{r:7,8}} Mishima was added in 1969; Shin-Fuji, Kakegawa and Mikawa-Anjō followed in 1988 and Shinagawa in 2003.{{r:9,13}}</p>
{{table:t3}}
<ul>
<li><b>New Tanna Tunnel:</b> 7,959 m between Atami and Mishima, the longest on the line, through faulted volcanic rock.{{r:8,25}}</li>
<li><b>Otowayama Tunnel:</b> 5,070 m between Maibara and Kyōto.{{r:8}}</li>
<li><b>Nihonzaka Tunnel:</b> 2,173 m near Shizuoka.{{r:8}}</li>
<li><b>Fuji River Bridge:</b> 1,373 m.{{r:8}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>The dossier found no standalone annual series for the Shinkansen, only benchmark years, and JNR accounts cover the whole national system.{{r:18,21}}</p>
{{table:t4}}
{{figure:fig2}}
<p>In FY1976 passengers made up 84.62% of JNR operating revenue and freight 15.38%.{{r:21}} JNR employed 421,000 in March 1980 and 326,000 in March 1985, a fall of 22.57%.{{r:19,22}}</p>
<h3>Fares and travel times</h3>
{{table:t5}}
<p>Air fares were roughly double the Shinkansen's in 1964–65, but jet airports grew from 6 in 1965 to 28 in 1980.{{r:18}} Rail's share of freight ton-kilometres fell from 31% in 1965 as expressways opened.{{r:23}}</p>

<h2>Impact on towns and industries</h2>
<p>The Tokyo–Osaka time fell from 6 h 30 min to 4 h in 1964, 3 h 10 min in 1965 and 2 h 56 min in 1986.{{r:10,18}}</p>
<h3>Case study: Shin-Yokohama and Kōhoku Ward</h3>
<p>Shin-Yokohama opened in rice paddies north of central Yokohama.{{r:28}} Yokohama's population rose from 1,375,710 in 1960 to 2,773,674 in 1980, and the ward became its most populous with the Kōhoku New Town of 2,500 ha and a planned 300,000 residents.{{r:28,29,30}} Ward-level census and land-price figures were not found.</p>
<h3>Other station towns</h3>
<p>Gifu-Hashima was a new station on farmland near Sekigahara, built for snow and gradient reasons and through the political influence of Banboku Ōno.{{r:10}} Kakegawa was a locally funded station opened in March 1988.{{r:13}}</p>
<h3>Industry and energy</h3>
<p>The line tied together the Keihin, Chūkyō and Hanshin industrial zones, drawing headquarters to Tokyo while factories and branches stayed in Osaka and Nagoya.{{r:12,13}} A JNR estimate puts the 1985 saving at about 360 million litres of oil and 15,000 tonnes of CO₂.{{r:13}} The Series 0 trains, ATC and CTC built up a Japanese rolling-stock industry.{{r:8,10}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Budget.</b> ¥194.8 billion, or ¥197.2 billion if rolling stock and interest are included.{{r:8,10,15}}</li>
<li><b>Final cost.</b> About ¥380 billion, or ¥380.7 to ¥400 billion if post-opening roadbed repairs count.{{r:8,10,34}}</li>
<li><b>Length.</b> 515.4 km built, 552.6 km tariff distance, often misquoted as the real length.{{r:7,9,18}}</li>
<li><b>New Tanna Tunnel.</b> 7,959 m or 7,905 m.{{r:8,10}}</li>
<li><b>JNR liabilities in 1987.</b> ¥37.1 trillion or ¥37.2 trillion.{{r:4,19,24}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Complete JNR accounts and traffic for 1964–86, standalone Shinkansen revenue each year, freight by commodity, and ward-level census and land prices were not found.{{r:17,22}}</li>
<li>The budget was called deliberately low in later accounts. That is a claim from secondary sources, not a proven finding.{{r:10,15}}</li>
<li>JNR losses are system-wide; the dossier does not say how the Shinkansen itself fared year by year.</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
