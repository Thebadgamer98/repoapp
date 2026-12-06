#!/usr/bin/env python3
"""One-off: add short "Did you know" facts (each taken from text already in the article) to article.json."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
F = {
"astoria-oregon": ["the Astoria & Columbia River Railroad was sold in 1907 for $5.0M, for a road that cost under $2.5M to build?", "the Astoria–Megler Bridge was begun on 5 November 1962 and cost $24 million?"],
"bay-area-peak": ["the Northwestern Pacific's third-rail trains out of Sausalito, from 21 August 1903, were the first third-rail electrification in California?"],
"bay-area-freight": ["the Richmond refinery started operating on 3 July 1902 at 10,000 barrels a day and reached 65,000 barrels a day by 1914?"],
"british-ra-matrix": ["on 26 September 1991 a Class 91 ran King's Cross to Edinburgh in 3 hours 29 minutes, averaging 112.5 mph?", "the Wisbech & Upwell Tramway was the first line in Britain worked wholly by diesel?"],
"cornwall-first-railways": ["it took 12 years 9 months from the Cornwall Railway Act (3 August 1846) to trains from Plymouth (4 May 1859)?"],
"cuban-railroads": ["Cuba's 1901 railroad survey began when Governor Leonard Wood told William H. Carlson on 8 October 1900 to inspect every railroad?"],
"humboldt-bay-rails": ["Eureka voters ended the streetcar system 4,933 to 2,597 in November 1939, and the last regular run was on 20 February 1940?"],
"iowa-traction": ["the Iowa line from Mason City to Clear Lake is the last working interurban freight railroad in North America, still running on 600-volt DC overhead wire?"],
"john-stanley-of-mann": ["in 1406 the Isle of Man was re-granted to John Stanley and his heirs on payment of 1,300 marks, for two falcons to each king?"],
"metropolitan-railway": ["the Metropolitan Railway opened on 10 January 1863 using gas-lit wooden carriages?", "going fully electric on 24 September 1905 cut the Inner Circle's journey from 70 to 50 minutes?"],
"petaluma-santa-rosa": ["the Petaluma and Santa Rosa Railway was formed in 1903 from four street railways?"],
"plymouth-railways": ["from 26 September 1823 to 5 July 1825 the Johnsons paid £1,093 on the Plymouth and Dartmoor Railway and all other customers together paid £29?", "the LSWR's Stonehouse Pool liner station opened on 9 April 1904 with a first ocean special at 5.03 am?"],
"san-jose-streetcars": ["San Jose's street railways ran for 70 years, from the first horsecar on 1 November 1868 to the last electric car on 10 April 1938?", "the Alum Rock line used steam dummies built to look like streetcars, so horses would not shy?"],
"sf-sj-railroad": ["the San Francisco and San Jose Railroad ran 49.5 miles and opened throughout on 16 January 1864?"],
"sf-street-railway": ["from 28 December 1912 San Francisco's Muni carried upwards of 700,000,000 passengers at a nickel?"],
"tacoma-rail": ["on 1 January 1919 the City of Tacoma became owner and operator of the trolleys and the freight switching?"],
"us-military-railroads": ["in 1865 the Army sold locomotives to southern railroads, and 164 of its 419 engines went that way?"],
"waverley-route": ["the northern 30 miles of the Waverley Route reopened on 6 September 2015 as the Borders Railway, with seven new stations?"],
}
for aid, fs in F.items():
    p = root/"content"/aid/"article.json"
    a = json.loads(p.read_text()); a["facts"] = fs
    p.write_text(json.dumps(a, ensure_ascii=False, indent=1)+"\n")
