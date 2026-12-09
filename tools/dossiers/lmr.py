# ONE-SHOT (2026-12-09): this script produced the first draft of the article. content/<id>/ has since been
# rewritten by hand (no dossier meta-text, images + Gallery added) and is now the source of truth.
# Re-running overwrites those edits, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content was rewritten by hand; see docs/ARTICLE-RULES.md (set REGEN=1 to override)")
import sys; sys.path.insert(0,'/home/user/work')
from lib import *
ID='liverpool-manchester'
refs=parse_refs(ROOT/'docs/dossiers/lmr.md')
main=[(53.4076,-2.9773),(53.4027,-2.9461),(53.4011,-2.8972),(53.4098,-2.8458),(53.4162,-2.7641),(53.4231,-2.6948),(53.4439,-2.6375),(53.4558,-2.5961),(53.4622,-2.5435),(53.4712,-2.4480),(53.4828,-2.3621),(53.4852,-2.3375),(53.4825,-2.2712),(53.4773,-2.2571)]
wap=[(53.3976,-2.9875),(53.4027,-2.9461)]
hunt=[(53.4825,-2.2712),(53.4875,-2.2422)]
towns=[('Liverpool',53.4076,-2.9773,'end',True),('Rainhill',53.4162,-2.7641,'start',True),('Earlestown',53.4439,-2.6375,'start',False),('Manchester',53.4773,-2.2571,'end',True),('Victoria',53.4875,-2.2422,'start',False)]
lead=mkmap([(wap,'sm-closed','Wapping goods tunnel, 1830'),(main,'sm-built lead-thick','Main line, opened 15 September 1830'),(hunt,'sm-new','Hunt\'s Bank extension to Victoria, 1844')],towns,
 [('sm-built lead-thick','Main line, 1830 (about 31 mi)'),('sm-new','Hunt\'s Bank extension, 1844'),('sm-closed','Wapping goods tunnel')],'Schematic · Lancashire',m=62,labels=[('Chat Moss',53.4750,-2.5200,True)])
meta={"id":ID,"title":"Liverpool and Manchester Railway","shortDesc":"First inter-city railway, run by steam, 1830",
 "kicker":"Railway History · Lancashire, England",
 "blurb":"The 31-mile line between Liverpool and Manchester that opened in 1830 after the Rainhill Trials, and was merged into the Grand Junction in 1845.",
 "region":"United Kingdom","era":"1826–1845","kind":"Line history",
 "tags":["england","lancashire","1830","rocket","inter-city","cotton"],
 "categories":["Early railways","Railways in England","Railway companies of the United Kingdom","Rainhill Trials"],
 "coords":{"lat":53.44,"lon":-2.60},
 "places":[{"name":"Liverpool Lime Street","lat":53.4076,"lon":-2.9773,"section":"network"},{"name":"Rainhill","lat":53.4162,"lon":-2.7641,"section":"case-study-rainhill-and-the-choice-of-steam"},{"name":"Chat Moss","lat":53.4620,"lon":-2.5200,"section":"construction-and-finance"},{"name":"Earlestown","lat":53.4439,"lon":-2.6375,"section":"case-study-newton-le-willows-and-earlestown"},{"name":"Manchester Liverpool Road","lat":53.4773,"lon":-2.2571,"section":"network"}],
 "leadImage":{"file":"lead.svg","caption":"The Liverpool and Manchester Railway, about 31 miles: Liverpool (Lime Street from 1836) to Manchester (Liverpool Road, with the 1844 Hunt's Bank extension to Victoria). Schematic, from the dossier's station coordinates.",
 "alt":"Schematic map of the line from Liverpool east through Edge Hill, Rainhill, Earlestown and Eccles to Manchester, with a short red extension to Victoria station and a dashed goods tunnel at Wapping."},
 "related":["stockton-darlington","metropolitan-railway"],
 "see_also":[{"id":"stockton-darlington","title":"Stockton and Darlington Railway","note":"the earlier coal line that used locomotives only in part"},{"id":"metropolitan-railway","title":"Metropolitan Railway","note":"a later company that also grew by extensions and joined a larger system"}],
 "ambox":[{"title":"About the figures","html":"This article is built from a research dossier compiled from the sources listed under References. The 1831–35 operating series and dividends are attributed in the dossier to Porter and Donaghy and were not re-checked against those books. Source links are omitted. See <a href=\"#conflicts-and-open-points\">Conflicts and open points</a>."}],
 "infobox":{"title":"Liverpool and Manchester Railway","sub":"Company 1826–1845",
  "rows":[["Locale","Lancashire, England"],["Opened","15 September 1830 {{R}}"],["Merged","8 August 1845, into the Grand Junction Railway {{R}}"],["Length","30.825 mi (1830); 31.30 mi (1836); 31.75 mi (1844) {{R}}"],["Gauge","4 ft 8½ in, double track {{R}}"],["Capital","£510,000 authorised (1826); £1,774,331 incl. debt by 1845 {{R}}"],["Cost to 31 May 1830","£739,165 {{R}}"],["Traction","Steam locomotives; stationary engines on two inclines {{R}}"],["#","Results"],["1835","473,849 passengers; 346,875 tons {{R}}"],["Gross revenue","£155,704 (1831); £217,390 (1835) {{R}}"],["Dividend","9–10% in most years 1831–44 {{R}}"],["Bankruptcy","None {{R}}"]]},
 "events":[{"date":"1824-10-29","text":"First prospectus issued, proposing £400,000 of capital."},{"date":"1826-05-05","text":"Royal Assent for the Liverpool and Manchester Railway Act."},{"date":"1829-10-06","text":"The Rainhill Trials begin; Rocket wins the £500 prize."},{"date":"1830-09-15","text":"Opening day; William Huskisson MP is fatally injured at Parkside."},{"date":"1830-09-16","text":"Regular passenger service begins."},{"date":"1830-12-04","text":"Regular merchandise service begins, first train hauled by Planet."},{"date":"1836-08-15","text":"Lime Street station and tunnel open in Liverpool."},{"date":"1837-07-04","text":"The Grand Junction Railway opens, joining the line at Newton Junction."},{"date":"1844-05-04","text":"Hunt's Bank extension opens to Manchester Victoria."},{"date":"1845-08-08","text":"Amalgamation Act merges the company into the Grand Junction Railway."}],
 "facts":["Chat Moss, a 4.75-mile peat bog up to 34 ft deep, was crossed on a bed of hurdles, heather and ballast?","the Marquess of Stafford, owner of the rival Bridgewater Canal, took 1,000 shares in the Liverpool and Manchester worth £100,000?","the Liverpool and Manchester cut passenger journey time between the two cities from 4 to 4.5 hours to 1.5 to 2 hours?"],
 "footer":"Converted from a research dossier, Dec 2026. Figures are tagged reported, derived, secondary or estimated; source numbers match the dossier."}
T={}
T['t1']=tbl(['Date','Event'],[
 ['1821','William James surveys a Liverpool–Manchester tramroad for Joseph Sandars.{{r:1}}'],
 ['20 May 1824','Liverpool committee resolves to form a company; George Stephenson to survey.{{r:1}}'],
 ['29 Oct 1824','First prospectus: £400,000 in 4,000 shares of £100.{{r:1}}'],
 ['11 Feb 1825','First Bill introduced in the Commons.{{r:1}}'],
 ['1 Jun 1825','Bill withdrawn after errors in Stephenson\'s levels and estimates are exposed.{{r:1}}'],
 ['26 Dec 1825','Second prospectus on a southern route surveyed by George and John Rennie with Charles Vignoles; capital £510,000.{{r:1}}'],
 ['5 May 1826','Royal Assent, 7 Geo. 4 c. xlix.{{r:1,2}}'],
 ['29 May 1826','Directors elected; Stephenson principal engineer. Work begins in June on Chat Moss.{{r:1}}'],
 ['May 1827','£100,000 Exchequer Bill loan at 4%.{{r:1,4}}'],
 ['6–14 Oct 1829','Rainhill Trials; Rocket wins £500.{{r:1}}'],
 ['15 Sep 1830','Public opening; Huskisson fatally injured at Parkside.{{r:1}}'],
 ['4 Dec 1830','Regular freight begins (Planet, 18 wagons, about 75 tons).{{r:5,7}}'],
 ['23 May 1832','Act for the Lime Street tunnel and terminus.{{r:7}}'],
 ['15 Aug 1836','Lime Street opens; Crown Street becomes a goods and coal depot.{{r:7,8}}'],
 ['4 Jul 1837','Grand Junction Railway opens to Birmingham via Newton Junction.{{r:8}}'],
 ['4 May 1844','Hunt\'s Bank extension links to the Manchester and Leeds at Victoria.{{r:7,8}}'],
 ['8 Aug 1845','Amalgamation Act (8 &amp; 9 Vict. c. cxcviii).{{r:3,8}}']])
T['t2']=tbl(['Milestone','Amount','Per mile','Tag'],[
 ['1824 prospectus estimate','£400,000','£12,903','{{R}}{{D}}{{r:1}}'],
 ['1826 Parliamentary estimate','£510,000','£16,452','{{R}}{{D}}{{r:1}}'],
 ['Spent to 31 May 1830','£739,165 5s','£23,844','{{R}}{{D}}{{r:1}}'],
 ['Estimated cost to complete, May 1830','£820,000','£26,452','{{E}}{{D}}{{r:1}}'],
 ['Capital account, 31 Dec 1830','£881,691','£28,442','{{R}}{{D}}{{r:6,7}}'],
 ['Capital account, 31 Dec 1835','£1,195,156','£38,184','{{R}}{{D}}{{r:6,7}}'],
 ['At amalgamation, 1845','£1,774,331','£55,884','{{S}}{{D}}{{r:7,8}}']])
T['t3']=tbl(['Head of expenditure to 31 May 1830','Amount'],[
 ['Land purchase','£95,305 8s 8d'],['Chat Moss works','£27,719 11s 10d'],['Cuttings and embankments','£199,763 8s'],['Bridges and masonry (63 bridges)','£99,065 11s 9d'],['Wapping and Crown Street tunnels','£34,791 4s 9d'],['Wrought-iron rails, chairs, keys and pins (35 lb/yd)','£67,912 2d'],['Stone blocks and sleepers','£20,520 14s 5d'],['Laying track, fencing, ballast','£36,645 9s 1d'],['Carrying department','£57,178 15s 5d'],['Parliamentary, legal, survey, engineering, office','£100,263 11d'],['<b>Total</b>','<b>£739,165 5s</b> {{R}}{{r:1}}']])
T['t4']=tbl(['Metric','1831','1832','1833','1834','1835'],[
 ['Passengers','445,047','356,945','386,492','436,637','473,849'],
 ['Passenger revenue','£101,829','£83,165','£98,427','£110,858','£120,334'],
 ['Merchandise tons','108,337','159,443','194,704','210,736','230,629'],
 ['Coal tons','11,285','69,396','91,388','99,337','116,246'],
 ['Total freight tons {{D}}','119,622','228,839','286,092','310,073','346,875'],
 ['Merchandise revenue','£51,370','£66,307','£79,635','£83,701','£88,434'],
 ['Coal revenue','£2,505','£6,133','£7,418','£7,438','£8,622'],
 ['Freight revenue {{D}}','£53,875','£72,440','£87,053','£91,139','£97,056'],
 ['Gross revenue','£155,704','£155,605','£185,480','£201,997','£217,390'],
 ['Operating expenses','£84,405','£94,937','£109,250','£115,386','£122,945'],
 ['Net operating income','£71,299','£60,668','£76,230','£86,611','£94,445'],
 ['Locomotives (year end)','24','28','30','32','34']])
T['t5']=tbl(['Derived metric','1831','1832','1833','1834','1835'],[
 ['Revenue per passenger','4s 6.9d','4s 7.9d','5s 1.1d','5s 0.9d','5s 0.9d'],
 ['Revenue per freight ton','9s 0.1d','6s 4.0d','6s 1.0d','5s 10.5d','5s 7.2d'],
 ['Operating ratio','54.21%','61.01%','58.90%','57.12%','56.55%'],
 ['Passenger share of revenue','65.40%','53.45%','53.07%','54.88%','55.35%'],
 ['Freight share of revenue','34.60%','46.55%','46.93%','45.12%','44.65%'],
 ['Return on capital','8.09% (end-1830 capital)','n/a','n/a','n/a','7.90% (end-1835 capital)']])
T['t6']=tbl(['Year','Net income','Dividend','Per £100 share'],[
 ['1830 (15 Sep–31 Dec)','£14,432','2.0% for 3.5 months','£2'],['1831','£71,299','9.0%','£9'],['1832','£60,668','8.2%','£8 4s'],['1833','£76,230','8.7%','£8 14s'],['1834','£86,611','9.0%','£9'],['1835','£94,445','9.5%','£9 10s'],
 ['1836','£105,361','10.0%','£10'],['1837','£106,072','10.0%','£10'],['1838','£122,953','9.5%','£9 10s'],['1839','£127,315','9.5%','£9 10s'],['1840','£124,782','9.5%','£9 10s'],['1841','£128,608','10.0%','£10'],['1842','£121,940','10.0%','£10'],['1843','£124,812','10.0%','£10'],['1844','£144,619','9.5%','£9 10s'],['1845 (first half)','not found','5.0%','£5']])
T['t7']=tbl(['Mode or class','Fare','Time','Period'],[
 ['Stagecoach, inside','10s–12s','4–4.5 h','1824–30 {{R}}'],['Stagecoach, outside','5s–6s','4–4.5 h','1824–30 {{R}}'],
 ['L&amp;MR first class','7s (6s–6s 6d by 1833)','1 h 30 min–1 h 45 min','1830–35 {{R}}'],['L&amp;MR second class','4s (4s 6d–5s by 1833)','2 h','1830–35 {{R}}'],['L&amp;MR third class','3s','about 2 h 30 min','1844–45 {{R}}']])
T['t8']=tbl(['Carrier and commodity','Rate per ton','Time','Period'],[
 ['Bridgewater Canal and Mersey and Irwell Navigation, general goods','15s (up to 20s in winter)','18–36 h','1824–30 {{R}}'],
 ['Same, after the competitive cut','10s','18–36 h','1831–35 {{R}}'],
 ['L&amp;MR statutory maximum','8s–14s by class','2–3 h','1826 Act {{R}}'],
 ['L&amp;MR actual, cotton, yarn, goods','10s–11s (average about 10s 6d)','2–3 h','1831–35 {{R}}'],
 ['L&amp;MR actual, coal (St Helens, Huyton)','1s 3d–2s 6d (1835 average 1s 5.8d)','1–2 h','1831–35 {{R}}']])
T['t9']=tbl(['Place','1821','1831','1841'],[
 ['Liverpool','118,972','165,175 (+38.8%)','223,003 (+35.0%)'],['Manchester','108,016','142,026 (+31.5%)','163,856 (+15.4%)'],['Newton-in-Makerfield','1,643','2,139 (+30.2%)','3,126 (+46.1%)']])
T['t10']=tbl(['Station','Miles from Liverpool','Opened'],[
 ['Liverpool Wapping (goods)','0.00','15 Sep 1830'],['Liverpool Crown Street (passengers)','0.00','15 Sep 1830; passengers to 14 Aug 1836'],['Liverpool Lime Street','0.00','15 Aug 1836'],['Edge Hill','1.25','15 Sep 1830'],['Broad Green','3.50','15 Sep 1830'],['Roby','5.25','15 Sep 1830'],['Huyton','5.75','15 Sep 1830'],['Rainhill','9.00','15 Sep 1830'],['St Helens Junction','12.00','1833'],['Collins Green','13.50','15 Sep 1830'],['Earlestown (Newton Junction)','14.75','4 Jul 1837'],['Newton-le-Willows','15.75','15 Sep 1830'],['Parkside','16.50','15 Sep 1830; Wigan Branch junction 1832'],['Kenyon Junction','18.75','1831, Bolton and Leigh'],['Bury Lane (Glazebury)','20.50','15 Sep 1830'],['Astley','22.75','15 Sep 1830'],['Barton Moss','24.50','15 Sep 1830'],['Patricroft','26.50','15 Sep 1830'],['Eccles','27.50','15 Sep 1830'],['Ordsall Lane','30.25','1830s; Hunt\'s Bank junction 1844'],['Manchester Liverpool Road','30.83','15 Sep 1830; passengers to 4 May 1844'],['Manchester Victoria (Hunt\'s Bank)','31.75','4 May 1844']])
F={}
F['fig1']=bars(1,'Cost against estimate','Sterling spent or estimated for the line, in thousands of pounds.',[('1824 estimate',400,'£400k'),('1826 estimate',510,'£510k'),('To May 1830',739,'£739k'),('End 1830',882,'£882k'),('End 1835',1195,'£1.20m'),('1845',1774,'£1.77m')],'Booth (1830); Porter (1847); Donaghy (1972).{{r:1,6,7}}')
F['fig2']=cols(2,'Gross revenue, 1831–35','Passenger and freight receipts in pounds. 1832 was the weakest year.',[('1831',155704,'£156k'),('1832',155605,'£156k'),('1833',185480,'£185k'),('1834',201997,'£202k'),('1835',217390,'£217k')],'Porter (1847); Donaghy (1972).{{r:6,7}}')
body='''<p>The <b>Liverpool and Manchester Railway</b> (L&amp;MR) was a 31-mile double-track railway in Lancashire that opened on 15 September 1830 between the port of Liverpool and the cotton city of Manchester.{{r:1}} It was run by steam locomotives on the main line, with stationary engines only on two short inclines near Liverpool, and carried both passengers and freight from the start.{{r:1,7}} It was authorised by Act of 5 May 1826, never needed a government grant, and was merged into the Grand Junction Railway on 8 August 1845.{{r:2,3}}</p>
<p>The line cost £739,165 to 31 May 1830 against a 1826 estimate of £510,000 {{R}}, and £1,195,156 by the end of 1835 {{R}}.{{r:1,6}} It paid dividends of about 9% to 10% in most years from 1831.{{r:6,7}}</p>

<h2>History</h2>
<h3>Promotion and Parliament</h3>
<p>The scheme began with William James's survey of a tramroad in 1821 for the Liverpool corn merchant Joseph Sandars. A Liverpool committee appointed George Stephenson to survey a new line in May 1824, and the first prospectus (29 October 1824) asked for £400,000.{{r:1}} The first Bill failed in committee in June 1825 when opponents exposed errors in Stephenson's levels and estimates; a second prospectus followed on a southern route surveyed by George and John Rennie with Charles Vignoles, raising capital to £510,000.{{r:1}} The Act received Royal Assent on 5 May 1826.{{r:1,2}}</p>
{{table:t1}}

<h3>Construction and finance</h3>
<p>Work began in June 1826 with drainage trenches on Chat Moss, a 4.75-mile peat bog up to 34 ft deep, which the line crossed on a floating bed of hurdles, heather and ballast.{{r:1}} Booth's official account puts the Chat Moss works at £27,719 11s 10d, though later histories give £38,000 to £39,000 once ballasting and ironwork are added.{{r:1,7,8}}</p>
{{table:t2}}
{{figure:fig1}}
{{table:t3}}
<p>The Act set share capital at £510,000 in 5,100 shares of £100. The second Marquess of Stafford, owner of the rival Bridgewater Canal, took 1,000 shares (£100,000, 19.6% of the initial equity) in late 1825 in return for dropping opposition and nominating three of fifteen directors.{{r:1,2}} The Liverpool banker John Moss arranged interim credit and the £100,000 Exchequer Bill loan of 1827 at 4%.{{r:1,4,7}} Later Acts authorised quarter-shares of £25 in 1829 (£127,500) and 1831 (£159,375), the latter to repay the Exchequer loan, and further issues in 1832–42 for the Lime Street Tunnel (£150,000 or more), heavier rails and the Hunt's Bank extension.{{r:1,6,7}} Debt reached £435,550 by 1844 {{S}}.{{r:7}} The company received no subsidy or land grant.{{r:1}}</p>
<p>Shares traded at a discount of £5 to £10 per £100 from late 1826 to early 1828, rose to £135–£140 after the Rainhill Trials, reached £200–£210 at the opening, ranged from £180 to £215 in 1831–35 and stood at £215–£230 in 1844–45 {{S}}.{{r:6,7,8}}</p>

<h3>Case study: Rainhill and the choice of steam</h3>
<p>On 25 April 1829 the directors offered a £500 prize for an improved locomotive meeting strict weight and smoke conditions. The Rainhill Trials ran from 6 to 14 October 1829 on a 1.5-mile level section, and Robert Stephenson and Company's <i>Rocket</i> won.{{r:1}} <i>Rocket</i> crossed Chat Moss with a passenger carriage on 1 January 1830, and the first merchandise train, hauled by <i>Planet</i>, carried 18 wagons of about 75 tons on 4 December 1830.{{r:1,5,7}} Share prices rose from the £90–£95 range to £135–£140 after the trials, so the market treated them as the decisive test.{{r:7}}</p>

<h3>Opening and later extensions</h3>
<p>The official opening on 15 September 1830 was overshadowed when William Huskisson MP was fatally injured at Parkside; regular passenger service began the next day.{{r:1}} Lime Street station and its 2,000-yard tunnel opened on 15 August 1836, and the Grand Junction Railway reached Newton Junction on 4 July 1837, making the first trunk link towards Birmingham and London.{{r:7,8}} The Hunt's Bank extension of 4 May 1844 joined the line to the Manchester and Leeds Railway at Victoria.{{r:7,8}}</p>

<h2>Network</h2>
<p>The 1830 line ran 30 miles 66 chains (30.825 miles) from Wapping or Crown Street in Liverpool to Liverpool Road in Manchester.{{r:1}} Two inclines worked by stationary engines lifted trains from Liverpool: Wapping to Edge Hill at 1 in 48, and from 1836 Lime Street to Edge Hill at 1 in 97.{{r:1,7}}</p>
{{table:t10}}
<ul>
<li><b>Tunnels.</b> Wapping Tunnel, 2,250 yd; Crown Street Tunnel, 291 yd; Lime Street Tunnel, 2,000 yd.{{r:1,7}}</li>
<li><b>Olive Mount Cutting</b> about 2 miles long and up to 70 ft deep, with 480,000 cubic yards excavated.{{r:1}}</li>
<li><b>Sankey Viaduct</b> nine arches of 50 ft, 70 ft above the Sankey Canal; the <b>Irwell Bridge</b> two 65 ft arches 30 ft above the river.{{r:1}}</li>
<li><b>Whiston and Sutton inclines</b> each 1.5 miles at 1 in 96, flanking the 1.5-mile Rainhill Level.{{r:1}}</li>
<li><b>Junctions.</b> Kenyon (Bolton and Leigh, 1831), Parkside (Wigan Branch, 1832), St Helens Junction (St Helens and Runcorn Gap, 1833), Newton (Grand Junction, 1837) and Ordsall Lane (Hunt's Bank, 1844).{{r:7,8}}</li>
</ul>

<h2>Operations and finances</h2>
<h3>Operating statistics</h3>
<p>The figures below are the company's half-yearly reports summed to calendar years.{{r:6,7}} Passenger-miles, ton-miles, wages and staff numbers are not available as annual series.</p>
{{table:t4}}
{{figure:fig2}}
{{table:t5}}

<h3>Dividends and finances</h3>
<p>The 1826 Act capped dividends at 10% of paid-up capital unless charges were cut by 5% for each further 1%.{{r:2}}</p>
{{table:t6}}
<p>The company was continuously profitable from opening to amalgamation and never entered receivership.{{r:6}} On amalgamation, L&amp;MR stock converted at par into Grand Junction stock, with proportional allotments of new £25 shares at par; paid-up capital of £1,338,781 plus £435,550 of debt, £1,774,331 in total, joined the enlarged company.{{r:3,7,8}}</p>

<h3>Fares and rates</h3>
{{table:t7}}
{{table:t8}}
<p>The company's rate for cotton and similar goods averaged about 10s 6d a ton against the canals' 15s before 1830, and the canals cut to 10s after the railway opened.{{r:1,4,7}}</p>

<h2>Impact on towns and industries</h2>
<h3>Journey times</h3>
<p>The passenger journey fell from 4–4.5 hours by stagecoach to 1.5–2 hours by rail, a 55% to 67% reduction {{D}}, and freight from 18–36 hours by canal to 2–3 hours, an 83% to 92% reduction {{D}}.{{r:1,4}}</p>
<h3>Case study: Newton-le-Willows and Earlestown</h3>
<p>The township of Newton-in-Makerfield grew from 1,643 people in 1821 to 3,126 in 1841.{{r:9}} Its station became the junction with the Grand Junction Railway in 1837 and the new town of Earlestown, named for the L&amp;MR director Hardman Earle, grew beside it around wagon and repair shops.{{r:7}} Vulcan Foundry, founded in 1830–32 by Charles Tayleur and Robert Stephenson, employed over 300 people by 1840 {{S}}.{{r:7}}</p>
{{table:t9}}
<h3>Case study: the canal duopoly</h3>
<p>Before 1830 the Bridgewater Canal and the Mersey and Irwell Navigation charged 15s a ton and took 18 to 36 hours, longer in frost or low water. The railway's 10s 6d rate forced an immediate cut to 10s while total traffic in the corridor grew.{{r:1,4,7}} Manchester spinners who had held several weeks of raw cotton in stock could buy in Liverpool daily; imports at Liverpool rose from 793,605 bales in 1830 to 1,091,853 in 1835.{{r:4,6}} Coal hauled from St Helens and Huyton grew from 11,285 tons in 1831 to 116,246 tons in 1835 (+930%), cutting household coal prices at Liverpool by about 2s to 3s a ton.{{r:6,7}}</p>
<h3>Chat Moss</h3>
<p>More than 2,000 acres of peat bog were drained for market gardening using town manure and lime carried by the railway, and rents rose from about 1s–2s to 30s–40s an acre {{S}}.{{r:4,7}}</p>

<h2>Conflicts and open points</h2>
<h3>Where sources disagree</h3>
<ul>
<li><b>Length.</b> 30.825 miles (often rounded to 31) is Booth's 1830 figure;{{r:1}} 31.75 miles appears in later returns and includes the Lime Street and Hunt's Bank extensions.{{r:7,8}}</li>
<li><b>Cost.</b> £739,165 to May 1830 and £820,000 estimated to complete;{{r:1}} later figures of £881,691, £1,195,156 and £1,774,331 include tunnels, heavier rails and rolling stock charged to the capital account.{{r:6,7}}</li>
<li><b>Chat Moss.</b> £27,719 in Booth's account against £38,000–£39,000 in later histories that include later ballasting and ironwork.{{r:1,7,8}}</li>
<li><b>First-year traffic.</b> 445,047 passengers in calendar 1831;{{r:6}} about 460,000 for the first 12 months from 16 September 1830 in some summaries.{{r:8}}</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>Passenger-miles, ton-miles, a commodity breakdown of merchandise (cotton, yarn, grain, livestock), annual wages and staff, and a full share-price series were not found; the dossier points to the company records at the National Archives (RAIL 371), the Museum of Science and Industry archives and contemporary share lists.{{r:10}}</li>
<li>Station dates marked "1830s" and distances for minor halts (Wavertree Lane, Huyton Quarry, Whiston, Lea Green, Weaste, Cross Lane) rest on a single secondary source.{{r:8}}</li>
<li>The 1845 first-half net income was not found.</li>
</ul>
'''
write(ID,meta,body,T,F,refs,lead); print('ok')
