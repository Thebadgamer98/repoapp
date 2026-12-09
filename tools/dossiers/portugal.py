# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/repoapp/tools/dossiers')
from lib import *
ID='portugal-railways'
RAW=[
"CP – Comboios de Portugal, E.P.E. <i>Relatório e Contas 2025 / Record passenger numbers in 2025: over 208 million</i> (2026). Primary (state operator).",
"Pereira, Hugo Silveira, and Lopes, J. <i>Fifty Years of Passenger Railway Evolution in Portugal, 1971–2021</i> (ISEG Working Paper REM_WP_0410_2026, 2026). Academic.",
"Lisbon Economics. <i>Portugal's High-Speed-Rail Programme</i> (October 2025). Policy analysis.",
"Statbase / International Union of Railways (UIC). <i>Passenger Traffic of Railways, Portugal (1995–2021)</i>. Statistical aggregator.",
"Reis, Jaime. <i>An 'Art', Not a 'Science'? Central Bank Management in Portugal under the Gold Standard, 1863–87</i> (Economic History Review 60(4), 2007; Banco de Portugal WP 2002-06). Academic.",
"Pereira, Hugo Silveira. <i>Appropriation, Integration, and Nation Building: Portuguese Railways in the Second Half of the Nineteenth and Early Years of the Twentieth Century</i> (Social Science History 45(2), 2021); and Espinha da Silveira, Luís, et al., <i>Caminhos de ferro, população e desigualdades territoriais em Portugal, 1801–1930</i> (Ler História 61, 2011). Academic.",
"Henriques, Sofia Teives. <i>Energy Transitions, Economic Growth and Structural Change: Portugal in a Long-Run Comparative Perspective</i> (Lund University, 2011). Academic.",
"Metropolitano de Lisboa, E.P.E. <i>Relatório Consolidado 2022 / 2023 / 2025</i>. Primary (corporate accounts).",
"Metro do Porto, S.A. <i>Relatório de Sustentabilidade 2022–2024 and Relatório de Gestão 2024</i>. Primary (corporate reports).",
"CP – Comboios de Portugal / FCMAF. <i>Cronologia do Caminho de Ferro em Portugal</i>. Primary (institutional chronology).",
"Wikipedia, <i>Lisbon Metro</i>. Secondary; lead verification only.",
"Wikipedia, <i>Rail transport in Portugal</i> and <i>History of rail transport in Portugal</i>. Secondary; lead verification only.",
"Entidade do Tesouro e Finanças (ETF) / AMT / Wikipedia. <i>Metro do Porto Ficha Síntese 2023–2024</i>. Primary (Ministry of Finance oversight).",
"Autoridade da Mobilidade e dos Transportes (AMT). <i>Monitorização da Execução dos Investimentos na Infraestrutura Ferroviária 2024</i>. Primary (regulator).",
"Sociedade Portuguesa de Geotecnia (SPG). <i>Túneis em Portugal</i> (2022). Engineering.",
"AGIT / Diário da República. <i>Lei n.º 82/2023 (Incentiva+TP)</i> and <i>Passe Ferroviário Nacional</i>. Primary (legislation).",
"Instituto Nacional de Estatística (INE). <i>Estatísticas dos Transportes e Comunicações (2022–2024)</i>. Primary (statistical office).",
"ECO / RTP / 24 Notícias / Transportes Metropolitanos de Lisboa (TML). <i>2024–2025 financial and ridership press reports and TML Relatório e Contas 2024</i>. Primary (TML) and secondary (press).",
"Infraestruturas de Portugal (IP). <i>Dia Internacional dos Monumentos e Sítios 2025: Pontes Ferroviárias do Douro</i>. Primary.",
"AMT / Jornal Económico / Wikipedia. <i>Parecer 106/2026 and CP historical net results (2018–2025)</i>. Primary (AMT) and secondary.",
"TheGlobalEconomy / World Bank. <i>Portugal: Railway Transport of Goods (million ton-km)</i>. Secondary statistical database.",
"Wikimedia Commons. <i>Category:Porto São Bento train station</i> and <i>Category:Ponte de D. Maria Pia</i>. Media repository; not used for any image here."]
refs=[{'n':i+1,'html':t} for i,t in enumerate(RAW)]

NORTE=[(38.7139,-9.1225),(38.7678,-9.0992),(39.0186,-8.9669),(39.2336,-8.6744),(39.4628,-8.4728),(39.7764,-8.5442),(40.2244,-8.4408),(40.3358,-8.4264),(40.6436,-8.6406),(41.1328,-8.6186),(41.1489,-8.5856)]
towns=[('Lisboa',38.7139,-9.1225,'start',True,0),('Carregado',39.0186,-8.9669,'start',False,0),('Santarém',39.2336,-8.6744,'start',False,0),('Entroncamento',39.4628,-8.4728,'start',False,0),('Coimbra',40.2244,-8.4408,'start',True,0),('Aveiro',40.6436,-8.6406,'end',False,-4),('Porto',41.1489,-8.5856,'start',True,0)]
lead=mkmap([(NORTE,'sm-built','Linha do Norte, Lisbon to Porto, 336 km')],towns,[('sm-built','Linha do Norte, 336 km')],'Schematic · stations joined by straight lines',m=50,kw=170,kpos='tr',labels=[('Atlantic Ocean',40.0,-9.45,True),('Spain',39.6,-8.0,True)])
P=lambda n,la,lo,s:{"name":n,"lat":la,"lon":lo,"section":s}
meta={"id":ID,"title":"Railways of Portugal","shortDesc":"National network and Lisbon and Porto local rail",
 "kicker":"Railway History · Portugal",
 "blurb":"From the 36.5 km Lisbon–Carregado line of 1856 to the Linha do Norte, the Lisbon and Porto metros and the planned high-speed line: Portuguese rail told through its trunk route, two metropolitan systems and a decade of fare cuts.",
 "region":"Portugal","era":"1853–present","kind":"National network",
 "tags":["portugal","lisbon","porto","linha-do-norte","cp","metro","fares","high-speed"],
 "categories":["Rail transport in Portugal","Railway lines opened in 1856","Iberian gauge railways","Lisbon Metro","Metro do Porto","History of rail transport in Portugal"],
 "coords":{"lat":39.46,"lon":-8.47},
 "places":[P("Lisboa-Santa Apolónia",38.7139,-9.1225,"linha-do-norte"),P("Carregado",39.0186,-8.9669,"history"),P("Entroncamento",39.4628,-8.4728,"linha-do-norte"),P("Albergaria tunnel",39.7764,-8.5442,"construction-and-finance"),P("Coimbra-B",40.2244,-8.4408,"linha-do-norte"),P("Ponte D. Maria Pia and Vila Nova de Gaia",41.1328,-8.6186,"case-study-vila-nova-de-gaia-and-the-douro-crossings"),P("Porto-Campanhã",41.1489,-8.5856,"linha-do-norte")],
 "leadImage":{"file":"lead.svg","caption":"The Linha do Norte, Portugal's main trunk, joining Lisbon to Porto over 336 km. Station positions are from the dossier; the track between them is drawn straight and is not the real alignment.",
  "alt":"Schematic map of western Portugal with a black line running north from Lisbon through Carregado, Santarém, Entroncamento, Coimbra and Aveiro to Porto, with the Atlantic Ocean to the west."},
 "related":["metropolitan-railway","canadian-pacific"],
 "see_also":[{"id":"metropolitan-railway","title":"Metropolitan Railway","note":"another early urban underground and suburban network"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier. The 1949 peak length of about 3,592 km is inferred (tag I), not found in any source; see the open points. Many series have gaps, shown as NOT FOUND. Money is nominal; 19th-century sums are in réis. The Conflicts section keeps disagreeing figures side by side and does not choose between them."}],
 "infobox":{"title":"Railways of Portugal","sub":"CP, Infraestruturas de Portugal, Lisbon and Porto local rail",
  "rows":[["First line","Lisboa to Carregado, 36.5 km, 28 October 1856 {{R}}"],["National network","2,786 km in 2006: 2,603 km Iberian gauge, 183 km metre {{S}}"],["Peak length","about 3,592 km in 1949 {{I}}"],["Gauge","1,668 mm Iberian; 1,000 mm metre {{R}}"],["Main trunk","Linha do Norte, Lisbon to Porto, 336.079 km {{R}}"],["Nationalised","15 April 1975 {{R}}"],["Infrastructure manager","Infraestruturas de Portugal since 1 June 2015 {{R}}"],["CP passengers 2025","208.8 million {{R}}"],["Lisbon Metro","44.5 km, 56 stations; 176.73 million passengers in 2024 {{S}}"],["Metro do Porto","70 km, 85 stations; 94.54 million passengers in 2025 {{R}}"]]},
 "events":[{"date":"1853-09-17","text":"Construction begins on Portugal's first railway, from Lisbon to Carregado."},{"date":"1856-10-28","text":"The first 36.5 km of Portuguese railway opens between Lisbon and Carregado."},{"date":"1860-06-20","text":"A royal decree constitutes the Companhia Real dos Caminhos de Ferro Portugueses."},{"date":"1863-09-24","text":"The Linha do Leste reaches Badajoz, Portugal's first international rail link."},{"date":"1864-07-07","text":"The Linha do Norte reaches Vila Nova de Gaia, opposite Porto."},{"date":"1872-05-15","text":"The first horse tramway opens in Porto."},{"date":"1873-11-21","text":"The first horse tramway opens in Lisbon."},{"date":"1877-11-04","text":"Eiffel's Ponte D. Maria Pia opens, carrying the Linha do Norte into Porto-Campanhã."},{"date":"1895-09-12","text":"Porto opens the first electric tram line on the Iberian Peninsula."},{"date":"1901-08-31","text":"Lisbon opens its first electric tram line, Cais do Sodré to Algés."},{"date":"1926-08-15","text":"The Linha de Cascais completes electrification at 1,500 V DC."},{"date":"1959-12-29","text":"The Lisbon Metro opens with 11 stations."},{"date":"1975-04-15","text":"CP and the Lisbon Metro are nationalised."},{"date":"1998-05-19","text":"The Lisbon Metro Red Line opens for Expo '98."},{"date":"1999-07-29","text":"Fertagus starts suburban service across the 25 de Abril Bridge."},{"date":"2002-12-07","text":"Metro do Porto opens Line A."},{"date":"2019-04-01","text":"The PART programme cuts monthly transit pass prices in Lisbon and Porto."},{"date":"2023-08-01","text":"The national regional rail pass, Passe Ferroviário Nacional, starts at 49 euros a month."}],
 "facts":["Portugal's first railway, opened on 28 October 1856, was only 36.5 km long, from Lisbon to Carregado?","Gustave Eiffel's Ponte D. Maria Pia carried the main Lisbon–Porto line into Porto from 1877 until 24 June 1991?","Porto opened the Iberian Peninsula's first electric tram line on 12 September 1895?","CP carried 208.8 million passengers in 2025, a record year?","The Lisbon Metro opened in 1959 with 11 stations, and now has 56 stations on four lines?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary, inferred or estimated; source numbers match the dossier."}

T={}
T['t1']=tbl(['Date','Event'],[
 ['17 Sep 1853','Construction starts, Lisbon–Carregado.{{r:10}}'],
 ['28 Oct 1856','First 36.5 km opens, Lisbon to Carregado.{{r:10,12}}'],
 ['1857','Companhia Central e Peninsular collapses; State rescinds the concession.{{r:10}}'],
 ['20 Jun 1860','Companhia Real dos Caminhos de Ferro Portugueses constituted, backed by José de Salamanca.{{r:6,10}}'],
 ['24 Sep 1863','Linha do Leste reaches Badajoz; first international link.{{r:10}}'],
 ['7 Jul 1864','Linha do Norte reaches Vila Nova de Gaia.{{r:10}}'],
 ['15 May 1872','Horse tramway opens in Porto.{{r:17}}'],
 ['21 Nov 1873','Horse tramway opens in Lisbon (Carris).{{r:17}}'],
 ['4 Nov 1877','Ponte D. Maria Pia opens; Norte enters Porto-Campanhã.{{r:10,19}}'],
 ['11 Jun 1890','Rossio tunnel opens, 2,613 m.{{r:10}}'],
 ['1891–92','Companhia Real defaults on foreign bond coupons; State steps in.{{r:10}}'],
 ['12 Sep 1895','Porto: first electric tram on the Iberian Peninsula.{{r:17}}'],
 ['31 Aug 1901','Lisbon: first electric tram, Cais do Sodré–Algés.{{r:17}}'],
 ['5 Oct 1910','After the revolution, Companhia Real is renamed Companhia dos Caminhos de Ferro Portugueses (CP).{{r:10}}'],
 ['15 Aug 1926','Linha de Cascais electrified at 1,500 V DC.{{r:10}}'],
 ['11 Mar 1927','CP leases the State lines (Caminhos de Ferro do Estado).{{r:6,10}}'],
 ['1949','Network reaches its greatest extent, with the last section of the Linha do Tâmega.{{r:2}}'],
 ['28 Oct 1956','Centenary; 25 kV AC electrification inaugurated on Lisbon–Carregado and Sintra lines.{{r:10}}'],
 ['29 Dec 1959','Lisbon Metro opens, 11 stations.{{r:11}}'],
 ['15 Apr 1975','CP and the Lisbon Metro nationalised.{{r:10,12}}'],
 ['1988–1992','First rationalisation: 791 km closed.{{r:2}}'],
 ['1997','REFER created, separating infrastructure from operations.{{r:12}}'],
 ['19 May 1998','Lisbon Metro Red Line opens for Expo 98 and Gare do Oriente.{{r:11}}'],
 ['29 Jul 1999','Fertagus begins service across the 25 de Abril Bridge.{{r:18}}'],
 ['7 Dec 2002','Metro do Porto opens Line A.{{r:2,13}}'],
 ['2008–2013','Second rationalisation: 516 km closed.{{r:2}}'],
 ['1 Jun 2015','REFER and Estradas de Portugal merge into Infraestruturas de Portugal.{{r:12}}'],
 ['1 Apr 2019','PART fare programme starts.{{r:2}}'],
 ['1 Aug 2023','Passe Ferroviário Nacional at €49 a month.{{r:2,16}}'],
 ['Jul 2025','First €875 million tranche of a €3 billion EIB loan signed for the Lisbon–Porto high-speed line.{{r:1}}']],left=(0,1))
T['t2']=tbl(['Year','Network length','Basis'],[
 ['1856','36.5 km {{R}}','Lisbon–Carregado, opening'],
 ['1949','about 3,592 km {{I}}','Peak, inferred from the 1971–2021 contraction and the 2006 total'],
 ['1971','about equal to 1949 {{R}}','Start of the 1971–2021 study'],
 ['1988–92','−791 km {{R}}','Branch closures'],
 ['2006','2,786 km {{S}}','2,603 km Iberian (1,351 km electrified) and 183 km metre'],
 ['2008–13','−516 km {{R}}','Secondary line closures']],left=(0,1,2))
T['t3']=tbl(['Item','Cost','Note'],[
 ['Albergaria section, Linha do Norte','4,166,770,655 réis {{R}}','includes the 660.50 m tunnel at km 147.722; 1860s nominal'],
 ['Ponte D. Maria Pia','2,880,000,000 réis {{S}}','1877 nominal; amortised over 36 years'],
 ['Total 19th-century capital outlay','NOT FOUND','no aggregated series found'],
 ['Ferrovia 2020','about €2,000 million {{R}}','€466.2 million executed of €714.0 million budgeted in 2024 (65.3%)'],
 ['Algarve line electrification','€80 million for 140 km {{S}}','completed 2024'],
 ['CP rolling stock','over €1,200 million {{R}}','175 new urban and regional trains'],
 ['Lisbon–Porto high-speed line, Porto–Oiã','€34 million per km {{S}}','LusoLAV PPP'],
 ['High-speed line, weighted average','about €33 million per km {{S}}','about €9.57 billion over 290 km; Carregado–Lisbon about €62 million per km'],
 ['High-speed line, independent estimate','€11–17 billion {{E}}','bottom-up cumulative; €17–24 billion for the full TEN-T programme']],left=(0,2))
T['t4']=tbl(['Station','km from Santa Apolónia','Note'],[
 ['Lisboa-Santa Apolónia','0.000','terminus'],
 ['Lisboa-Oriente','6.5','junction with Linha de Cintura and Metro Red Line'],
 ['Carregado','36.5','1856 terminus'],
 ['Santarém','74.5',''],
 ['Entroncamento','106.4','junction with Linha do Leste and Linha da Beira Baixa'],
 ['Albergaria','147.7','660.50 m tunnel at km 147.722'],
 ['Coimbra-B','217.5','junction with the Coimbra branch'],
 ['Pampilhosa','231.5','junction with Linha da Beira Alta to Spain'],
 ['Aveiro','272.5','junction with metre-gauge Linha do Vouga'],
 ['Vila Nova de Gaia-Devesas','332.0','terminus 1864–1877'],
 ['Porto-Campanhã','336.079','junction with Linhas do Minho and Douro']],left=(0,2))
T['t5']=tbl(['Metric','2018','2019','2020','2021','2023','2024','2025'],[
 ['CP passengers (M)','NOT FOUND','145.0 est. {{R}} (175.5 total network {{D}})','NOT FOUND','NOT FOUND','172.6 {{R}}','188.8 {{D}}','208.8 {{R}}'],
 ['Passenger-km (M)','4,100 {{R}}','NOT FOUND','2,552 {{S}}','2,912 {{S}}','NOT FOUND','NOT FOUND','NOT FOUND'],
 ['Freight ton-km (M)','2,863 {{R}}','NOT FOUND','2,402 {{R}}','2,699 {{R}}','NOT FOUND','NOT FOUND','NOT FOUND'],
 ['CP traffic revenue (€M)','NOT FOUND','NOT FOUND','NOT FOUND','NOT FOUND','NOT FOUND','NOT FOUND','282.8 {{R}}'],
 ['CP net income (€M)','−190.4 {{R}}','−217.3 {{R}}','−202.0 {{R}}','−289.0 {{R}}','NOT FOUND','about 2.45 {{D}}','4.9 {{R}}']],left=(0,))
T['t6']=tbl(['System and metric','2019','2020','2021','2022','2023','2024','2025'],[
 ['Lisbon Metro passengers (M)','173.00','83.72','90.57','136.73','165.9 {{D}}','176.73','NOT FOUND'],
 ['Lisbon Metro net income (€M)','NF','NF','NF','NF','NF','−19.8','NF'],
 ['Metro do Porto passengers (M)','71.0','39.0','42.0','65.0','79.14','89.78','94.54'],
 ['Metro do Porto passenger-km (M)','376','204','217','348','425','NF','NF'],
 ['Metro do Porto train-km (M)','5.4','4.6','4.5','5.0','5.2','NF','NF'],
 ['Metro do Porto turnover (€M)','NF','NF','NF','NF','63.0','76.0 (op. revenue 79.5)','83.4 (op. revenue)'],
 ['Metro do Porto EBITDA (€M)','NF','NF','NF','NF','52.9','61.9','NF'],
 ['Metro do Porto net income (€M)','NF','NF','NF','NF','−45.5','−13.4 (see Conflicts)','−26.5'],
 ['Fertagus passengers (M)','NF','NF','NF','NF','NF','about 30.3 {{D}}','31.8']],left=(0,))
T['t7']=tbl(['Ratio','Inputs','Result'],[
 ['National average trip, 2018','4,100 M passenger-km ÷ 175.5 M passengers','23.36 km {{D}}'],
 ['Metro do Porto average trip, 2023','425 M ÷ 79.14 M','5.37 km {{D}}'],
 ['CP traffic revenue per passenger, 2025','€282.8 M ÷ 208.8 M','€1.35 {{D}}'],
 ['Metro do Porto operating revenue per passenger, 2024','€79.5 M ÷ 89.78 M','€0.89 {{D}}'],
 ['Metro do Porto EBITDA margin, 2024','€61.9 M ÷ €76.0 M','81.45% {{D}}'],
 ['Freight average haul, operating ratio, wage share, return on capital','—','NOT FOUND']],left=(0,1))
T['t8']=tbl(['System','Length','Stations','Gauge and power','Opened'],[
 ['Lisbon Metro','44.5 km, 4 lines {{S}}','56','1,435 mm; 750 V DC third rail','29 Dec 1959'],
 ['Carris trams, Lisbon','31 km, 6 lines {{S}}','—','900 mm; 600 V DC overhead','horse 1873; electric 31 Aug 1901'],
 ['Metro do Porto','70 km, 6 lines {{R}}{{S}}','85 (15 underground)','1,435 mm; 750 V DC overhead','7 Dec 2002'],
 ['STCP trams, Porto','3 heritage routes; 81 km on 30 routes in 1949 {{S}}','—','1,435 mm; 600 V DC overhead','horse 1872; electric 12 Sep 1895']],left=(0,1,3,4))
T['t9']=tbl(['Year','Lisbon Metro milestone'],[
 ['1959','Opens: 11 stations, Y-network, Sete Rios–Restauradores and Entre Campos–Restauradores'],
 ['1963','Rossio'],['1966','Anjos'],['1972','Alvalade'],['1988','Extension'],
 ['1995','Network split into Blue and Yellow lines'],
 ['1998','Green and Red lines open for Expo 98'],
 ['2004','Odivelas and Amadora Este'],['2007','Santa Apolónia'],
 ['2012','Aeroporto (17 July)'],['2016','Reboleira']],left=(0,1))
T['t10']=tbl(['Date','Metro do Porto milestone'],[
 ['7 Dec 2002','Line A, Senhor de Matosinhos–Trindade (to Estádio do Dragão in 2004)'],
 ['13 Mar 2005','Line B to Póvoa de Varzim (converted metre-gauge CP line)'],
 ['30 Jul 2005','Line C to ISMAI'],
 ['18 Sep 2005','Line D to Gaia'],
 ['27 May 2006','Line E to the Airport'],
 ['2 Jan 2011','Line F to Fânzeres']],left=(0,1))
T['t11']=tbl(['Case','Why the dossier flags it','Main sources'],[
 ['Vila Nova de Gaia and the Douro crossings, 1864–2025','160 years of rail-driven change: Norte terminus 1864–77, Maria Pia, São João bridge, Metro Line D on Ponte Luís I, a planned high-speed station at Santo Ovídio','{{r:1,10,13,19}}'],
 ['Douro Valley wine and the Linha do Douro, 1875–1887','Replaced barco rabelo river transport of port wine to Gaia; State-built, with construction expenditure and freight tonnage series','{{r:6,7}}'],
 ['The 2019 PART and 2023 PFN fare cuts','Natural experiment: cheaper passes against ridership and State compensation','{{r:1,2,13,18}}']],left=(0,1,2))
F={}
F['fig1']=cols(1,'CP passengers','Millions a year. 2024 is derived from the 2025 growth rate.',[('2019',145.0,'145'),('2023',172.6,'172.6'),('2024',188.8,'188.8'),('2025',208.8,'208.8')],'Dossier.{{r:1,20}}')
F['fig2']=bars(2,'Metro passengers, 2024','Millions. Metro do Porto 2025 was 94.54 million.',[('Lisbon Metro',176.73,'176.7'),('Metro do Porto',89.78,'89.8'),('Fertagus',30.3,'30.3 {{D}}')],'Dossier.{{r:9,13,18}}')
F['fig3']=cols(3,'CP net result','Millions of euros, nominal. 2022 and 2023 not found.',[('2018',190.4,'−190'),('2019',217.3,'−217'),('2020',202.0,'−202'),('2021',289.0,'−289'),('2025',4.9,'+4.9')],'Dossier.{{r:20}}',color='var(--warn,#a33)')
# linear route schematic
stops=[('Lisboa-Santa Apolónia','0'),('Lisboa-Oriente','6.5'),('Carregado','36.5'),('Santarém','74.5'),('Entroncamento','106.4'),('Albergaria','147.7'),('Coimbra-B','217.5'),('Pampilhosa','231.5'),('Aveiro','272.5'),('Vila Nova de Gaia-Devesas','332.0'),('Porto-Campanhã','336.1')]
g='<line x1="70" x2="70" y1="14" y2="%d" class="sm-built"/>'%(14+26*(len(stops)-1))
for i,(n,k) in enumerate(stops):
    y=14+26*i
    g+=f'<circle cx="70" cy="{y}" r="4" class="sm-town"/><text x="60" y="{y+4}" text-anchor="end" class="val">km {k}</text><text x="82" y="{y+4}" class="lbl">{esc(n)}</text>'
H=14+26*(len(stops)-1)+16
F['fig4']=(f'<figure><figcaption><b>Figure 4. Linha do Norte, stations by distance</b>Kilometres from Lisboa-Santa Apolónia. Spacing is even, not to scale.</figcaption><svg viewBox="0 0 360 {H}" role="img" aria-label="Station diagram of the Linha do Norte from Lisbon to Porto">{g}</svg><div class="fsrc">Dossier.{{{{r:10,15}}}}</div></figure>')
body='''<p>The <b>railways of Portugal</b> began with a 36.5 km line from Lisbon to Carregado, opened on 28 October 1856, and grew into a national network that the dossier infers peaked at about 3,592 km in 1949.{{r:2,10,12}} Today the national network is run by <b>Infraestruturas de Portugal</b> and its main passenger operator is <b>CP – Comboios de Portugal</b>, which carried a record 208.8 million passengers in 2025.{{r:1,12}} The Lisbon and Porto metropolitan areas also have their own metros, tram systems and, in Lisbon, the private Fertagus commuter service.{{r:11,13,18}}</p>
<p>This article covers the national heavy-rail network and the Lisbon and Porto local systems together. Several series are patchy, so gaps are shown as NOT FOUND, and where sources disagree both values are kept.</p>

<h2>Identity and operators</h2>
<h3>National network</h3>
<ul>
<li><b>Companhia Central e Peninsular dos Caminhos de Ferro em Portugal</b>, 1853–1859; concession rescinded in 1857.{{r:10}}</li>
<li><b>Companhia Real dos Caminhos de Ferro Portugueses</b>, constituted 20 June 1860, renamed after the October 1910 revolution.{{r:6,10}}</li>
<li><b>Companhia dos Caminhos de Ferro Portugueses (CP)</b>, 1910–1975, which leased the State lines from 11 March 1927.{{r:6,10}}</li>
<li><b>Caminhos de Ferro Portugueses, E.P.</b>, nationalised 15 April 1975; branded <b>CP – Comboios de Portugal, E.P.E.</b> from 2004, with the legal name updated in 2009.{{r:10,12}}</li>
<li><b>Infraestruturas de Portugal, S.A.</b> has managed the infrastructure since 1 June 2015, merging REFER (created 1997) and Estradas de Portugal.{{r:12}}</li>
<li>Other operators: <b>Fertagus</b>, a private concessionaire across the 25 de Abril Bridge since July 1999; <b>Medway</b>, formerly CP Carga, privatised 2016; and <b>Takargo Rail</b>.{{r:12,18}}</li>
</ul>
<h3>Gauge, traction and length</h3>
<p>The main network uses 1,668 mm Iberian broad gauge, adopted in the 1860s after early lines used 1,440 mm or 1,435 mm and were regauged to match Spain.{{r:10,12}} The northern branches were metre gauge (1,000 mm), mostly closed from 1988 to 2013 or converted to Metro do Porto.{{r:2,12}} Steam ran from 1856 into the 1970s, diesel from 1948; the Linha de Cascais (25 km) was electrified at 1,500 V DC in 1926, and the main network at 25 kV 50 Hz AC from 1956.{{r:10,12}}</p>
{{table:t2}}

<h2>History</h2>
{{table:t1}}
<h3>Origins</h3>
<p>Construction of the first line started on 17 September 1853 under the Fontes Pereira de Melo concessions.{{r:10}} The first company collapsed financially in 1857, and the State took over construction until the 1860 contract with José de Salamanca created the Companhia Real.{{r:6,10}} The Linha do Leste reached Badajoz on 24 September 1863, and the Linha do Norte reached Vila Nova de Gaia on 7 July 1864, opposite Porto.{{r:10}}</p>
<h3>Consolidation and nationalisation</h3>
<p>After the 1910 revolution the company became CP, and in 1927 it leased the State lines to unify operations.{{r:6,10}} The network reached its dossier-inferred maximum in 1949 with the last section of the Linha do Tâmega.{{r:2}} The 25 kV electrification came in 1956, the centenary year.{{r:10}} The revolutionary government nationalised CP and the Lisbon Metro on 15 April 1975.{{r:10,12}}</p>
<h3>Closures and reform</h3>
<p>Two waves of rationalisation closed 791 km (1988–1992) and 516 km (2008–2013, during the fiscal adjustment), and the Porto suburban metre-gauge lines were converted to metro.{{r:2}} In 1997 infrastructure was separated from operations, and the infrastructure body took its present form in 2015.{{r:12}}</p>

<h2>Construction and finance</h2>
{{table:t3}}
<h3>Funding and crises</h3>
<p>Early lines were funded by foreign share and bond capital, mainly French and Spanish syndicates led by Salamanca in 1860 and later Paris bondholders, together with State construction subsidies and a guaranteed minimum net revenue per km (<i>garantia de juro</i>).{{r:6,10}} The State-built lines (Minho, Douro, Sul e Sueste) were paid for directly from Portuguese sovereign debt, and railway capital outflows pushed the bank discount rate above 5% in September 1864.{{r:5}}</p>
<p>The Companhia Central collapsed in 1857, and the Companhia Real defaulted on its bond coupons in 1891–92 and was restructured under State supervision without liquidation.{{r:10}} In 2024 nearly €4 billion of Metro do Porto's construction debt was converted into equity, raising the State's holding to 99.9%.{{r:13}}</p>
<h3>Engineering</h3>
<p>The dossier gives three cost drivers. The Douro gorge at Porto needed Eiffel's 160 m arch at 61 m height (Ponte D. Maria Pia, 1877), then the Ponte de São João (1991), and the Linha do Douro has more than 20 tunnels.{{r:19}} In Lisbon the Rossio tunnel (2,613 m, opened 1890) and deep-bore Metro tunnelling passed through limestone, clay and Tagus silt.{{r:10,11}} The Tagus itself needed the 25 de Abril Bridge to be retrofitted for trains in 1999, and a third crossing is proposed for high-speed rail.{{r:3,18}}</p>
<h3>Case study: Vila Nova de Gaia and the Douro crossings</h3>
<p>Gaia was the end of the Linha do Norte from 1864 to 1877, when the Ponte D. Maria Pia (cost 2.88 billion réis) carried trains into Porto-Campanhã.{{r:10,19}} The Ponte de São João replaced it in 1991, Metro do Porto Line D crossed the Ponte Luís I from 2005 and was extended to Vila d'Este in 2024, and the planned high-speed line has an underground station at Santo Ovídio.{{r:1,13}}</p>
{{table:t11}}

<h2>Linha do Norte</h2>
<p>The <b>Linha do Norte</b> is the main trunk from Lisboa-Santa Apolónia to Porto-Campanhã, 336.079 km. A branch of 2.6 km through the São Bento tunnel reaches Porto-São Bento in the city centre.{{r:10,15}}</p>
{{table:t4}}
{{figure:fig4}}
<h3>Opening in stages</h3>
<ul>
<li>28 October 1856: Lisbon to Carregado, 36.5 km.{{r:10,12}}</li>
<li>1857–1862: Carregado to Santarém and Entroncamento (km 106.4).{{r:6,10}}</li>
<li>1863 to 7 July 1864: Entroncamento to Coimbra-B, Aveiro and Vila Nova de Gaia (km 332.0).{{r:10}}</li>
<li>4 November 1877: Gaia to Porto-Campanhã, 4.1 km, over the Ponte D. Maria Pia.{{r:10,19}}</li>
</ul>
<h3>Bridges and tunnels</h3>
<ul>
<li><b>Ponte D. Maria Pia:</b> wrought-iron arch over the Douro, 354.37 m long, 160 m main span, 61 m high, opened 4 November 1877 and closed to rail on 24 June 1991.{{r:19}}</li>
<li><b>Ponte de São João:</b> prestressed concrete frame bridge replacing it, 1,029 m long with a 250 m main span, opened 24 June 1991.{{r:19}}</li>
<li><b>Rossio tunnel:</b> 2,613 m from Rossio to Campolide, opened 11 June 1890.{{r:10}}</li>
<li><b>Albergaria tunnel:</b> 660.50 m at km 147.722.{{r:15}}</li>
</ul>
<h3>Journey times</h3>
<p>The tilting Alfa Pendular covers Santa Apolónia to Campanhã (336 km) in 2 hours 50 minutes.{{r:15}} The planned high-speed line targets about 1 hour 15 minutes non-stop to 3 hours, depending on stops and phases.{{r:1,3}}</p>

<h2>Lisbon and Porto local rail</h2>
{{table:t8}}
<h3>Lisbon Metro</h3>
<p>The Lisbon Metro was constituted in 1948 as a private company, opened on 29 December 1959 and was nationalised in 1975.{{r:11}} Carris, founded in 1872–73, ran horse trams from 1873 and electric trams from 31 August 1901.{{r:17}}</p>
{{table:t9}}
<p>The Red Line extension to the airport (17 July 2012) cut Saldanha to Airport to 16 minutes.{{r:11}} Fertagus links the Setúbal Peninsula to central Lisbon across the 25 de Abril Bridge and carried 31.8 million passengers in 2025.{{r:18}}</p>
<h3>Metro do Porto</h3>
<p>Metro do Porto is owned by the State and operated by the private concessionaire ViaPorto.{{r:13}} Lines B, C, D and E in 2005–2006 largely reused converted metre-gauge CP lines, linking Matosinhos, Maia, Vila do Conde, Póvoa de Varzim and Gaia into one network.{{r:2,13}} STCP's trams started as horse trams in 1872 and in 1895 became the first electric tramway on the Iberian Peninsula; the network peaked at 81 km on 30 routes in 1949 and now has 3 heritage routes.{{r:17}}</p>
{{table:t10}}
<p>The dossier does not give station lists or coordinates for the metro lines, so they are not mapped here.</p>

<h2>Operating statistics</h2>
{{table:t5}}
<p>Complete annual series from 1861 on, for passengers, passenger-km, tonnage by commodity, expenses, staff and fleets, exist in CP's <i>Relatório e Contas</i> and INE's yearly statistics but were not found as open text.{{r:2,7}}</p>
{{figure:fig1}}
<p>NF means NOT FOUND in the dossier.</p>
{{table:t6}}
{{figure:fig2}}
<h3>Derived ratios</h3>
{{table:t7}}

<h2>Financial results</h2>
<p>CP lost €190.4 million in 2018, €217.3 million in 2019, €202.0 million in 2020 and €289.0 million in 2021.{{r:20}} In 2024 its profit fell by half after a €15 million jump in staff costs, to about €2.45 million, and in 2025 it more than doubled to €4.9 million, helped by €282.8 million of traffic revenue and State public service compensation.{{r:1,20}} The Lisbon Metro lost €19.8 million in 2024.{{r:18}} Metro do Porto lost €45.5 million in 2023, about €13.4 million in 2024 (see Conflicts) and €26.5 million in 2025, with costs growing faster than the 4.9% rise in operating revenue.{{r:13}}</p>
{{figure:fig3}}
<p>CP Carga was sold to the Mediterranean Shipping Company in 2016 and rebranded Medway; the price was not found.{{r:12}} In 2024 the Fertagus concession was extended to March 2031 to restore its financial equilibrium after the pandemic, saving the State €5.5 million in direct compensation.{{r:18}}</p>

<h2>Fares</h2>
<ul>
<li><b>PART, April 2019</b> (replaced by Incentiva+TP under Law 82/2023) capped monthly metropolitan passes (Navegante in Lisbon, Andante in Porto) at €30 for municipal use and €40 for all metropolitan zones, down from zonal passes of €80–120 a month.{{r:2,16}}</li>
<li><b>Passe Ferroviário Nacional</b>, 1 August 2023: €49 a month on CP Regional trains.{{r:16}} A €20 monthly pass (Passe Ferroviário Verde) followed in late 2024 and extended to Intercidades with a reserved seat.{{r:2}}</li>
<li><b>Lisbon–Porto</b> (336 km): advance fares from €10.50 in 2026, €0.031 per km.{{r:15}}</li>
<li>Historical fares and freight rates were not found.</li>
</ul>

<h2>Impact</h2>
<h3>Towns and commuting</h3>
<p>A GIS and census study found that railways accelerated urban concentration in Lisbon, Porto and along the coastal Linha do Norte between the 1864 and 1930 censuses, while interior municipalities away from the trunk stagnated relatively.{{r:6}} Metro do Porto ran 355,000 train trips in 2023 and carried 94.54 million passengers in 2025.{{r:2,13}}</p>
<h3>Industry</h3>
<p>Rail carried domestic and imported coal and charcoal and pit-props from the pine and eucalyptus interior, and linked the ports of Leixões, Lisbon, Setúbal and Sines to the broad-gauge network, supporting cork, wine, textiles and paper.{{r:7,10}} In road freight, 128.5 million tonnes were carried (−7.4% on the year), against rail's 2,699 million ton-km in 2021.{{r:17,21}}</p>
<h3>Case study: the PART and PFN fare cuts</h3>
<p>The dossier presents the 2019 and 2023 fare cuts as a natural experiment: CP passengers rose from about 145 million in 2019 to 208.8 million in 2025, and Lisbon Metro passengers reached 176.73 million in 2024, while the State had to compensate for lower income per passenger.{{r:1,2,13,18}} See the open points: the figures do not all line up.</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Metro do Porto 2024 net result.</b> −€13.4 million in the Finance Ministry synthesis sheet and a shareholder report; −€46.8 million in ECO on 30 May 2025, possibly before restructuring or one-off adjustments.{{r:13}}</li>
<li><b>CP 2024 passengers.</b> About 186 million in provisional early-2025 press; 188.8 million derived from 208.8 million being 10.6% higher.{{r:1,20}}</li>
<li><b>High-speed line cost.</b> €6 billion in market summaries; about €33 million per km on 290 km (about €9.57 billion, segmented sum), and €11–17 billion in an independent estimate.{{r:1,3}}</li>
<li><b>High-speed journey time.</b> 3 hours in a market report, which matches today's Alfa Pendular, against 1 hour 15 minutes non-stop to 1 hour 30 minutes with stops from IP.{{r:1,3}}</li>
</ul>
<h3>Cautions on the figures</h3>
<ul>
<li>The <b>1949 peak of about 3,592 km</b> is inferred (tag I) from a roughly 31% contraction leaving about 70% and the 2006 total of 2,786 km. Those inputs do not reproduce each other cleanly (2,786 km is 78% of 3,592 km), so treat it as an estimate.{{r:2}}</li>
<li>The fare case study quotes Metro do Porto at 63 million passengers in 2018. The only 63.0 in the dossier's tables is the 2023 turnover in millions of euros, and no 2018 ridership figure is given, so that start point is unsupported.</li>
<li>The CP 2019 baseline is 145.0 million in one place and 175.5 million for the total network in another; the 2018 average trip length divides 2018 passenger-km by 2019 passengers.</li>
<li>The Albergaria section cost of 4,166,770,655 réis is larger than the whole Ponte D. Maria Pia (2.88 billion réis), and the unit and scope are not explained.{{r:15,19}}</li>
<li>The Lisbon Metro 2023 figure (165.9 million) and Fertagus 2024 (about 30.3 million) are derived without a stated method.</li>
</ul>
<h3>Gaps</h3>
<ul>
<li>19th-century cumulative construction capital and operating accounts (1856–1974); held in CP and National Library archives.</li>
<li>Freight tonnage and revenue by commodity.</li>
<li>CP 2024–2025 line items: staff, wage bill, energy, fleet.{{r:1}}</li>
<li>Lisbon Metro and Carris financial tables for 2019–2025.{{r:8}}</li>
<li>Metro line geometry, which is why only the Linha do Norte is mapped.</li>
</ul>
<p>The dossier's suggested lead photographs (Ponte D. Maria Pia, Porto São Bento, Alfa Pendular, the metros) could not be checked against Wikimedia Commons from this build, so the lead image is a schematic drawing.</p>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
