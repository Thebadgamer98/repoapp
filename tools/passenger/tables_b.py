# Table 11 SP Pacific Lines 1920-30: year, passenger train miles (1000s), revenue per train mile $, avg trip length mi
# OCR NOTE: printed rev/train-mile for 1925-1928 lost its leading "1" in the scan (".88 .89 .84 .84"); read as 1.88,1.89,1.84,1.84 -- flagged
T11 = [(1920,22542,2.44,39.4),(1921,21294,2.26,33.9),(1922,20662,2.15,36.1),(1923,21762,2.15,37.8),(1924,21099,2.01,38.6),
(1925,22682,1.88,39.6),(1926,22127,1.89,40.4),(1927,22156,1.84,42.7),(1928,21065,1.84,43.7),(1929,20846,1.88,45.5),(1930,20089,1.71,44.1)]
T11_ocr = (1925,1926,1927,1928)
# Table 12/21 SP average speeds mph and number of trains: segment: (c1921-23 mph, n, c1930 mph, n, c1940 mph, n)  None = lost in OCR / not printed
T12 = [
('Oakland-Port Costa/Martinez',28.5,18,31.6,24,None,None),
('Port Costa/Martinez-Tracy',32.8,6,34.8,6,43.4,4),
('Tracy/Lathrop-Fresno',30.5,6,35.8,5,40.4,4),
('Fresno-Bakersfield',34.8,4,39.0,4,44.8,4),
('Bakersfield-Mojave',24.4,7,26.4,6,30.6,6),
('Mojave-Saugus',26.3,5,27.3,4,33.1,4),
('Saugus-Burbank Jct',30.2,7,None,None,28.4,4),
('San Francisco-San Jose (limited)',39.7,5,44.4,5,48.0,6),
('San Francisco-San Jose (local)',28.0,13,33.1,30,33.4,12),
('San Jose-Watsonville Jct',33.7,7,36.9,9,47.7,8),
('Watsonville-San Ardo/King City',36.1,5,42.8,6,47.6,7),
('San Ardo/King City-San Luis Obispo',30.4,5,31.9,6,41.9,6),
('Santa Barbara-Burbank Jct',31.5,6,35.3,7,38.6,4),
('Oakland-Sacramento',31.2,15,None,None,41.7,14)]
# Table 13 PGL per bus mile current $: year, opex, rev, net  (1930 blank in source)
T13 = [(1927,.286,.330,.044),(1928,.283,.320,.037),(1929,.284,.318,.034),(1931,.260,.276,.016),(1932,.231,.254,.023),
(1933,.215,.243,.028),(1934,.206,.271,.065),(1935,.196,.276,.080)]
T13_const = [(1927,.304,.351,.047),(1928,.305,.344,.039),(1929,.310,.347,.037),(1931,.347,.368,.021),(1932,.329,.362,.033),
(1933,.302,.342,.040),(1934,.263,.346,.083),(1935,.257,.354,.097)]
# Table 14 PGL profitability by route, part of 1936: (route, revenue $, cost $, net $, % of total net)
T14 = [('SF-LA (coast)',502718,322122,180596,16.32),('SF-LA (valley)',448329,287133,161196,14.57),('Sacramento-LA (valley)',216380,131934,84446,7.63),
('LA-San Diego (total)',240344,180467,59877,5.41),('LA-San Diego via Long Beach',193166,140822,52344,4.73),('SF-Ukiah',87730,60046,27684,2.50),
('Oakland-Vallejo-Napa',45981,28365,17616,1.59),('SF-Stockton',55740,41472,14268,1.29),('SF-Sacramento',39692,28384,11308,1.02),
('Sacramento-Modesto',39549,28351,11198,1.01),('SF-Santa Rosa-Monte Rio',28902,18818,10084,0.91),('SF-Reno',29764,19737,10027,0.91),
('SF-Santa Cruz',31147,21633,9514,0.86),('LA-San Diego via Santa Ana',47177,39646,7531,0.68)]
T14_loss = [('Selma-Dinuba-Visalia',2223,5927,-3704,-0.33),('San Jose-Hollister',4569,8442,-3873,-0.35),('Sacramento-Redding',6347,12818,-6471,-0.58),('Oakland-Martinez-Stockton',5877,14968,-9091,-0.82)]
T14_inter = [('SF-Portland',480127,334425,145702,13.17),('LA-El Paso',492284,366275,126009,11.39),('SF-Salt Lake',268696,209360,59336,5.36),
('SF-Portland (Redwood Hwy)',211306,152505,58801,5.31),('LA-Albuquerque',267925,214071,53854,4.87)]
T14_tot = dict(intra=(2209575,1561382,648193,58.59),inter=(1781530,1334053,447477,40.45),other=(379038,368369,10669,0.96),total=(4370143,3263804,1106339,100.0))
# Table 15 rural agency sales: agency, 1924 $, 12 months before abandonment $, % decline
T15 = [('Fowler',6313,1644,74.0),('Parlier',1753,298,83.0),('Reedley',4815,952,80.2),('Dinuba',6532,2379,63.6),('Visalia',21989,11069,49.7),
('Exeter',3822,1551,59.4),('Lindsay',5232,2022,61.4),('Porterville',8413,4518,46.3)]
T15_tot = (58869,24432,58.5)
# Table 16 fare cents/mile by distance band, West Coast rail/bus, East Coast rail/bus
T16 = [('17-49',1.8,2.1,3.0,3.0),('50-99',1.8,2.5,3.0,2.4),('100-149',2.0,1.8,2.7,2.1),('150-199',2.0,2.2,3.4,1.9),('200-249',2.3,2.2,2.6,2.1),
('250-299',2.5,2.1,4.0,1.8),('300-399',2.5,2.5,3.5,2.1),('400-499',2.3,1.7,None,None),('500-599',2.3,1.6,None,None),('600-799',2.7,1.5,None,None),('800-850',2.2,2.3,None,None)]
# Table 17 West Coast markets 1933: market, rail mi, bus mi, rail fare $, bus fare $, rail daily pax, bus daily pax, status
T17 = [('San Francisco-Stockton',91,80,1.26,1.42,140,64,'PGL monopoly'),('San Francisco-Sacramento',92,101,1.23,1.82,857,27,'PGL monopoly'),
('Los Angeles-Bakersfield',171,122,3.12,2.87,12,28,'PGL monopoly'),('Los Angeles-Santa Barbara',104,99,1.82,1.78,56,37,'PGL monopoly'),
('Los Angeles-San Diego',128,129,2.35,2.13,213,146,'PGL monopoly (rail: Santa Fe)'),('San Francisco-Fresno',206,184,2.93,3.23,93,21,'PGL monopoly'),
('Los Angeles-Fresno',278,229,4.78,4.72,26,17,'PGL monopoly'),('San Francisco-Bakersfield',313,289,5.34,5.13,17,3,'PGL monopoly'),
('Los Angeles-San Francisco',471,447,8.43,9.36,434,116,'PGL monopoly'),('Los Angeles-Sacramento',448,389,8.79,6.80,37,11,'PGL monopoly'),
('San Francisco-Reno',243,244,4.81,5.16,72,7,'railroad-owned bus competitor'),('Los Angeles-Portland',1130,1056,18.88,22.08,37,13,'unclear'),
('Los Angeles-Phoenix',426,481,8.34,4.56,38,53,'cut-rate bus'),('San Francisco-Portland',771,728,12.21,8.35,80,29,'cut-rate bus'),('San Francisco-Seattle',954,909,18.33,9.50,33,33,'cut-rate bus')]
# Table 18 SP rail service replaced by buses 1927-35: route, date, trains off, buses on, operator   (selected; full list 35 rows)
T18 = [('Santa Cruz-Felton','1927-05-29',2,6),('Felton-Boulder Creek','1927-05-29',8,10),('Portland-Roseburg','1927-09-20',0,2),('Portland-Eugene','1927-09-20',2,6),
('Portland-Salem','1927-09-20',0,4),('Portland-McMinnville','1927-09-20',2,3),('Portland-Forest Grove','1927-09-20',4,4),('Portland-Hillsboro','1927-09-20',2,4),
('Portland-Corvallis','1927-09-20',2,2),('Portland-Cook','1927-09-20',10,10),('Truckee-Tahoe','1928-05-01',6,6),('Roseburg-Marshfield','1928-07-22',2,2),
('Marshfield-Powers','1928-07-22',2,4),('Dallas-Derry','1928-07-22',10,20),('Albany-Newport','1928-08-21',2,6),('Albany-Lebanon','1928-08-21',12,10),
('Santa Rosa-Napa','1928-12-06',4,6),('Santa Cruz-Watsonville Jct','1929-01-15',4,6),('Santa Cruz-Davenport','1929-01-15',2,2),('Pacific Grove-Del Monte Jct','1929-01-15',6,8),
('Del Monte Jct-Salinas','1929-01-15',5,5),('Gilroy-Tres Pinos','1929-03-28',4,6),('Alamogordo-Cloudcroft','1929-06-01',4,4),('Vallejo-Crockett','1929-06-16',12,12),
('Vallejo-Calistoga','1929-07-14',2,2),('Vallejo-Suisun/Fairfield','1929-07-14',4,4),('Surf-Lompoc','1929-07-17',6,6),('Tracy-Los Banos','1929-12-15',2,2),
('Exeter-Coalinga','1929-12-15',6,6),('Benicia-Crockett','1930-10-15',0,12),('Benicia-Martinez','1932-01-04',0,12),('Manor-Point Reyes','1933-02-01',8,10),
('San Francisco-Palo Alto','1933-02-01',1,1),('Sausalito-Belvedere-Tiburon','1934-02-01',30,30)]
# NOTE: Table 18 trains/buses columns are two separate OCR runs; row alignment of the numbers is best-effort -> do NOT chart; show only routes+dates.
# Table 19 Santa Cruz/Salinas Aug 1927 avg daily pax per train
T19 = [(29,'Del Monte-Salinas',0.8),(30,'Del Monte-Salinas',2.0),(31,'Del Monte-Salinas',14.5),(32,'Del Monte-Salinas',1.5),(106,'Del Monte-Salinas',12.3),
(401,'Santa Cruz-Davenport',28.2),(406,'Santa Cruz-Davenport',19.6),(207,'Del Monte Jct-Pacific Grove',7.1),(209,'Del Monte Jct-Pacific Grove',19.8),
(210,'Del Monte Jct-Pacific Grove',50.4),(212,'Del Monte Jct-Pacific Grove',18.1),(213,'Del Monte Jct-Pacific Grove',37.7),(214,'Del Monte Jct-Pacific Grove',16.7),
(121,'Santa Cruz-Watsonville',29.0),(122,'Santa Cruz-Watsonville',11.0),(124,'Santa Cruz-Watsonville',16.1),(125,'Santa Cruz-Watsonville',10.7),
(126,'Santa Cruz-Watsonville',15.8),(127,'Santa Cruz-Watsonville',9.3)]
# Table 20 CA rail passenger revenue (SP + ATSF): year, GNP/capita $, CA pop m, est CA income $m, intrastate rev $m, % income, interstate rev $m, % income
T20 = [(1911,382,2.5,955,15.3,1.58,8.6,0.89),(1912,413,2.7,1115,15.8,1.43,8.5,0.77),(1913,407,2.8,1140,16.5,1.44,8.9,0.78),(1914,389,2.9,1128,15.3,1.34,8.4,0.74),
(1915,398,3.0,1194,13.6,1.14,8.6,0.72),(1916,473,3.1,1466,14.1,0.97,11.0,0.76),(1917,585,3.2,1872,13.8,0.74,10.5,0.57),(1918,740,3.3,2442,15.5,0.64,12.9,0.53),
(1919,804,3.3,2653,16.9,0.63,14.7,0.55),(1920,860,3.6,3096,20.8,0.68,19.2,0.63),(1921,641,3.8,2436,18.3,0.75,16.7,0.69),(1922,673,4.0,2692,16.8,0.63,15.7,0.58),
(1923,760,4.3,3268,17.1,0.53,17.2,0.53),(1924,742,4.5,3339,15.1,0.45,15.5,0.46),(1925,804,4.7,3779,14.2,0.37,15.0,0.39),(1926,826,4.9,4047,13.6,0.33,14.7,0.36),
(1927,797,5.1,4065,13.0,0.32,14.7,0.36),(1928,805,5.3,4267,12.0,0.28,14.0,0.33),(1929,847,5.5,4659,11.8,0.25,14.4,0.31),(1930,734,5.7,4184,10.2,0.24,12.3,0.29),
(1931,611,5.8,3544,8.1,0.23,9.3,0.26),(1932,465,5.9,2744,5.4,0.20,6.0,0.22),(1933,442,5.9,2608,4.2,0.16,4.6,0.18),(1934,514,6.1,3135,4.3,0.14,5.0,0.16),
(1935,567,6.2,3515,4.7,0.13,6.1,0.17),(1936,643,6.3,4051,5.3,0.13,7.5,0.18),(1937,701,6.5,4557,5.7,0.12,8.8,0.19),(1938,651,6.7,4362,5.4,0.12,8.3,0.19),
(1941,934,7.2,6725,7.9,0.12,11.6,0.17)]
# Table 22 SP Pacific Lines productivity: year, train miles (1000s), cars per train, cost/train-mi (deflated), cost/car-mi (deflated), revenue/car-mi (deflated), resources per $ of revenue
T22 = [(1927,22156,7.5,2.31,0.31,0.35,0.89),(1929,20846,8.1,2.37,0.29,0.34,0.85),(1933,12462,7.8,2.62,0.34,0.30,1.10),(1935,13266,8.8,2.50,0.28,0.25,1.13),
(1936,16458,8.9,2.20,0.25,0.22,1.12),(1937,17540,9.1,2.36,0.26,0.22,1.18),(1939,14133,10.5,2.54,0.24,0.22,1.09),(1941,14898,11.4,2.54,0.22,0.21,1.05)]
# Table 23 passenger operating ratios as calculated by ICC (expenses/revenues x100) 1932..1941
T23 = {'Southern Pacific':[109,110,107,112,112,118,119,109,117,105],'Santa Fe':[124,139,143,145,136,138,129,128,123,110],
'Union Pacific':[116,107,115,126,129,128,126,132,128,128],'Burlington':[127,127,129,134,130,125,126,128,130,121],
'Northern Pacific':[183,196,191,189,155,164,170,172,167,146],'Great Northern':[159,147,151,147,144,135,144,146,151,151],
'Pennsylvania':[100,104,104,106,102,103,98,101,104,99],'New York Central':[84,85,93,100,95,95,96,98,105,106],
'New Haven':[77,84,85,87,80,82,86,82,85,84],'Long Island':[68,67,73,81,81,85,81,80,82,83]}
T23_years = list(range(1932,1942))
# Table 24 fare yield $/pass-mile, commuters excluded: year, Group1(PRR,NYC,NH), East, South, West, California intrastate
T24 = [(1922,.0355,.0349,.0347,.0334,.0300),(1923,.0355,.0348,.0349,.0330,.0290),(1924,.0355,.0347,.0347,.0325,.0280),(1925,.0358,.0346,.0344,.0315,.0280),
(1926,.0356,.0345,.0348,.0316,.0270),(1927,.0358,.0346,.0340,.0314,.0260),(1928,.0358,.0345,.0337,.0310,.0260),(1929,.0358,.0347,.0332,.0304,.0250),
(1930,.0359,.0346,.0329,.0296,.0240),(1931,.0346,.0331,.0308,.0270,.0200),(1932,.0317,.0297,.0243,.0238,.0180),(1933,.0286,.0265,.0192,.0206,.0170),(1934,.0280,.0257,.0176,.0178,.0150)]
# Table 25 revenue per train mile, LA-SF trains 1934-41 ($)  (nt = no train)
T25_years = list(range(1934,1942))
T25 = {'Daylight (SF-LA)':[1.97,2.34,2.69,4.61,4.88,5.40,3.80,3.98],'Lark':[3.31,3.51,3.52,3.27,3.52,3.76,3.22,3.44],
'San Joaquin (steam)':[1.39,1.56,1.67,1.52,1.40,1.33,1.48,2.54],'Golden Gate (Santa Fe)':[None,None,None,None,0.88,1.46,1.49,1.74]}
T25_1936_1938 = {'Nos. 77/78':(0.74,0.74),'Sunset Limited (LA-SF only)':(3.05,2.74),'Owl':(1.50,1.45)}
T25_idx = dict(total_index=[100,107,118,131,151,168,178,195],pop_m=[3.0,3.1,3.2,3.2,3.3,3.3,3.4,3.5],pop_idx=[100,103,107,107,110,110,113,117],
 income_bn=[1.5,1.8,2.1,2.2,2.1,2.3,2.6,3.3],income_idx=[100,114,133,145,139,148,166,212])
