"""Rebuild catalog.json from the legacy pages (one-off bootstrap).

Converted articles keep their rendered page and catalog fields (coords, related,
categories, leadImage, ...): run tools/render.py afterwards to refresh them.
"""
import json, os, shutil
from pathlib import Path
from manifest import M, D
OUT=str(Path(__file__).resolve().parent.parent/"app/src/main/assets")
_old={c["id"]:c for c in json.load(open(OUT+"/catalog.json"))} if os.path.exists(OUT+"/catalog.json") else {}
os.makedirs(OUT+"/articles",exist_ok=True)
# id: (title, blurb, region, era, kind, tags)
META={
"jamaica-railway":("Jamaica Railway","Wikipedia-style reference on Jamaica's railways, built chiefly on Due (1985): construction, finances, traffic and decline.","Caribbean","1845–present","Reference",["jamaica","colonial","bauxite"]),
"plymouth-railways":("Plymouth's Railways, 1823–1971","Two railway camps, one harbour: how GWR and LSWR rivalry built Plymouth's lines, the branches and the liner race, in six stage maps.","United Kingdom","1823–1971","Report",["devon","gwr","lswr","maps"]),
"cornwall-first-railways":("Cornwall's First Railways, 1809–1863","Tramroads built to haul copper, a steam railway nobody could afford to finish, and a main line the 1840s mania almost killed.","United Kingdom","1809–1863","Report",["cornwall","tramroads","mining","maps"]),
"tacoma-rail":("Tacoma Rail: a city-owned railroad","From a trolley over the 11th Street Bridge to Port of Tacoma container switching, and a 131-mile rural line the city bought and sold.","Pacific Northwest","1914–2024","Report",["washington","municipal","port"]),
"bay-area-terrain-map":("Bay Area Railways at Their Peak: Terrain Map","Zoomable terrain-shaded pixel map of every major Bay Area railway at its peak.","San Francisco Bay Area","1860–1950","Map",["map","terrain","zoomable"]),
"bay-area-pixel-map":("Bay Area Railways at Their Peak: Pixel Map","Schematic pixel map of the Bay Area's railways at their peak, system by system.","San Francisco Bay Area","1860–1950","Map",["map","schematic"]),
"astoria-corridor-map":("Astoria Rail Corridor Map","Track from OpenHistoricalMap over an OpenStreetMap base, with town circles sized by census population.","Pacific Northwest","1890s–present","Map",["oregon","osm","ohm","map"]),
"astoria-oregon":("Astoria, Oregon: Rise and Fall at the River's Mouth","A fur post, a salmon capital and a railroad terminus, told through its transport and the statistics that recorded it.","Pacific Northwest","1811–present","Report",["oregon","salmon","columbia river"]),
"loco-stat-blocks":("Locomotive and Railcar Stat Blocks","Steam, diesel, EMU, light rail and tram: specifications, modelled acceleration and stop spacing, and capital costs.","Reference","1830–present","Reference",["locomotives","specs","costs"]),
"bay-area-freight":("Bay Area Freight History","Goods by mode, 1769 to today: what the Bay grew, made and shipped, and where the handoffs happened.","San Francisco Bay Area","1769–present","Report",["freight","ports","intermodal"]),
"san-jose-streetcars":("San Jose's Street Railways, 1868–1938","From Bishop's horsecars to the last electric car on April 10, 1938, with depots, Greyhound and the feeding interurbans.","San Francisco Bay Area","1868–1938","Report",["streetcars","santa clara valley"]),
"cornwall-pixel-map":("Cornwall c. 1860: Pixel Map","Pixel map of the county after the Cornwall Railway reached Truro and Penzance, at the height of the copper and tin boom.","United Kingdom","c. 1860","Map",["cornwall","map"]),
"tirisfal-glades":("Tirisfal Glades Railways, 1783–1899","What if the Undercity's home zone were a late-Victorian English industrial county? Rail, light rail, tramways and navigations, with the money worked out.","Alt-history","1783–1899","Report",["warcraft","what-if","finance"]),
"petaluma-santa-rosa":("Petaluma & Santa Rosa Railway, 1903–1932","An electric interurban, an egg-and-apple freight economy, and seven years of falling ridership against stubborn costs.","San Francisco Bay Area","1903–1932","Report",["interurban","sonoma","freight"]),
"metropolitan-railway":("The Metropolitan Railway","An underground passenger line that was also a country main line: finance, freight, suburbs and the long retreat.","United Kingdom","1863–1933","Report",["london","underground","metroland"]),
"us-military-railroads":("United States Military Railroads","How a seven-mile line grew into a $42 million, 2,105-mile railroad run by 25,000 men, from McCallum's 1866 report.","United States","1861–1866","Report",["civil war","mccallum","finance"]),
"waverley-route":("The Waverley Route and the Borders Railway","A 98-mile main line built to beat a rival, closed in 1969 amid competing loss figures, and half-reopened in 2015 for £294 million.","United Kingdom","1862–2015","Report",["scotland","closure","reopening"]),
"iowa-traction":("Iowa Traction Railway","The last working interurban freight railroad in North America, and why it still runs on 600-volt overhead wire.","Midwest USA","1904–present","Report",["iowa","electric","freight"]),
"class-leader-histories":("Class Leader Histories","Short service histories of the British locomotive classes that lead each route-availability row, each with one real line story.","United Kingdom","1900s–present","Reference",["locomotives","route availability"]),
"british-ra-matrix":("British RA Locomotive Matrix","Locomotive classes against Route Availability RA1–RA10, with per-route leaders and rated kW per £ of annual running cost.","United Kingdom","present","Reference",["locomotives","costs","route availability"]),
"humboldt-bay-rails":("Humboldt Bay Rails","Streetcars, intercity passenger service and freight around Eureka, 1855 to 1998, with the money and traffic behind them.","Pacific Northwest","1855–1998","Report",["california","eureka","redwood"]),
"humboldt-bay-map":("Humboldt Bay Rail Map","Six-panel schematic map of railroads around Eureka and Humboldt Bay, 1885 to 2026, with segment dates and source conflicts.","Pacific Northwest","1885–2026","Map",["california","map"]),
"cuban-railroads":("Cuban Railroads, 1901","Carlson's 1901 report: 124 railroads, their history, traffic, finances and recommended outcomes.","Caribbean","1837–1901","Report",["cuba","carlson","finance"]),
"flint-corunna":("Flint–Corunna Interurban","Route choice, survey method, grades and a recomputed right-of-way land table from a 1916 thesis.","Midwest USA","1916","Report",["michigan","survey","interurban"]),
"sf-street-railway":("San Francisco's Street Railway Problem","In 1927 the city weighed 233 miles of private streetcar track, 28 staggered franchise expirations and a 5-cent fare.","San Francisco Bay Area","1927","Report",["muni","wilcox","franchises"]),
"john-stanley-of-mann":("Sir John Stanley of Mann","Offices, income, expenses and benefits of the first Stanley lord of the Isle of Man, c. 1350–1414.","United Kingdom","c. 1350–1414","Reference",["medieval","isle of man","finance"]),
"light-railways-cost":("Light Railways: Cost, Stories, Impact","Animated explainer on what light railways cost, the stories behind them and what they did for their districts.","United Kingdom","1890s–1930s","Explainer",["light railways","animated"]),
"light-railways-england":("Light Railways in England and Cornwall","Late-Victorian rural depression and the 1896 Light Railways Act: how cheap lines were meant to rescue the countryside.","United Kingdom","1890s–1930s","Report",["light railways","cornwall"]),
"peninsula-railroad":("The Railroad That Built the Peninsula","How a single line from San Francisco to San Jose shaped the towns of the Peninsula.","San Francisco Bay Area","1860–1900","Explainer",["peninsula","towns"]),
"sf-sj-railroad":("San Francisco & San Jose Railroad, 1860–1870","An explainer in motion: how the Peninsula's first railroad was financed, built, absorbed, and what it did for the region.","San Francisco Bay Area","1860–1870","Explainer",["peninsula","finance","animated"]),
}
cat=[]
for id,slug,b in M:
    if _old.get(id,{}).get("converted"):
        cat.append(_old[id]); continue
    src=D+b+".html"
    shutil.copy(src,f"{OUT}/articles/{id}.html")
    t,bl,r,e,k,tg=META[id]
    cat.append(dict(id=id,title=t,blurb=bl,region=r,era=e,kind=k,tags=tg,sizeKb=os.path.getsize(src)//1024,source=slug))
json.dump(cat,open(f"{OUT}/catalog.json","w"),indent=1,ensure_ascii=False)
print(len(cat),"articles", sum(c['sizeKb'] for c in cat),"KB")
