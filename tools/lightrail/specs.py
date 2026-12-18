# Coordinates: Wikipedia station articles (lat, lon); a few interpolated points are marked '~' in comments.
LT = 'sm-new'; PROP = 'sm-prop'; OLD = 'sm-built'
KEY_L = (LT, 'Light railway (this section)')
SPECS = {}

SPECS['lead'] = dict(bbox=(-7.0, 49.85, 2.1, 58.95), bm=dict(road_classes=(), simp=0.012, water_min=1.02e-3), nobase=True, fig=0,
  title='', cap='', alt='Outline map of Great Britain. Red markers show the case studies: Wick and Lybster and Dornoch in northern Scotland, Mid-Suffolk and Southwold in East Anglia, Buntingford in Hertfordshire, the Kent and East Sussex in the south-east, and Helston and the Lizard in Cornwall. Black markers show other Colonel Stephens lines and the Wisbech and Upwell Tramway.',
  lines=[], key=[], scale=200,
  stations=[('Wick &amp; Lybster', 58.3045, -3.2841, 'end', True, 0), ('Dornoch', 57.8825, -4.028, 'end', True, 0),
            ('Suffolk lines', 52.32, 1.55, 'end', True, 12, -2), ('Buntingford', 51.9418, -0.0163, 'end', True, 0),
            ('Kent &amp; East Sussex', 51.03, 0.66, 'end', True, 2), ('Helston · Lizard', 50.09, -5.27, 'start', True, 0),
            ('Tonbridge', 51.195, 0.2735, 'end', False, -2), ('Selsey', 50.73, -0.79, 'end', False, 8), ('Ashover', 53.16, -1.48, 'end', False, 0),
            ('Shropshire &amp; Montgomeryshire', 52.72, -3.05, 'start', False, 14, -4), ('Wisbech', 52.66, 0.16, 'end', False, -6)])

SPECS['wick'] = dict(bm=dict(road_classes=('trunk','primary','secondary'), simp=3e-4, minlen=0.02, rivlen=0.04), bbox=(-3.42, 58.27, -3.00, 58.47), fig=8, scale=5,
  title='The Wick and Lybster Light Railway', alt='Map of the Caithness coast from Wick south to Lybster. A heavy red line runs 13 miles from Wick station south through Thrumster, Ulbster, Mid Clyth and Occumster to Lybster, mostly inland of the A99 and the coast.',
  cap='The 13-mile line left the Far North line at Wick and climbed to a 328 ft summit before dropping to Lybster, which sat on high ground above the harbour. Stations are placed from Wikipedia coordinates and the track between them is approximate.',
  lines=[(LT, 'Wick and Lybster Light Railway, 1903–1944', [(58.4416,-3.0975),(58.3901,-3.1362),(58.3494,-3.167),(58.3275,-3.1987),(58.3078,-3.2565),(58.3045,-3.2841)])],
  stations=[('Wick', 58.4416, -3.0975, 'start', True, -8), ('Thrumster', 58.3901, -3.1362, 'end', False, 0), ('Ulbster', 58.3494, -3.167, 'end', False, 0),
            ('Mid Clyth', 58.3275, -3.1987, 'end', False, 0), ('Occumster', 58.3078, -3.2565, 'end', False, -10), ('Lybster', 58.3045, -3.2841, 'end', True, 6)],
  labels=[('Summit 328 ft', 58.3375, -3.185, 'start'), ('Far North line to Inverness', 58.4400, -3.2000, 'end')],
  ctx=[('Latheron', 58.293, -3.37, 'end', 0)], key=[KEY_L, ('sm-sub', 'Dashed: standard railway')], kw=200, kpos=(8, -8))

SPECS['dornoch'] = dict(bm=dict(road_classes=('trunk','primary','secondary'), simp=2e-4, minlen=0.01, rivlen=0.03), bbox=(-4.12, 57.86, -3.93, 57.99), fig=10, scale=2,
  title='The Dornoch Light Railway', alt='Map of the Dornoch Firth. A short red line runs south-east from The Mound on the Far North line through Skelbo and Embo to Dornoch, on the north shore of the firth.',
  cap='Dornoch lay seven miles by road from the main line at The Mound, which the Duke of Sutherland had routed round the head of the firth. The branch gave the town a 20 to 27 minute train to the junction. The track between stations is approximate.',
  lines=[(LT, 'Dornoch Light Railway, 1902–1960', [(57.9577,-4.0712),(57.9445,-4.0545),(57.9266,-4.0274),(57.9099,-4.0036),(57.8825,-4.028)])],
  stations=[('The Mound', 57.9577, -4.0712, 'end', True, -6), ('Cambusavie (platform)', 57.9445, -4.0545, 'end', False, 0), ('Skelbo', 57.9266, -4.0274, 'end', False, 0),
            ('Embo', 57.9099, -4.0036, 'start', False, 0), ('Dornoch', 57.8825, -4.028, 'end', True, 8)],
  ctx=[('Golspie', 57.9745, -3.9757, 'start', 0)], labels=[('Dornoch Firth', 57.868, -4.075), ('Loch Fleet', 57.94, -4.095)], key=[KEY_L, ('sm-sub', 'Dashed: Far North line')], kw=170, kpos=(8, 8))

SPECS['middy'] = dict(bm=dict(road_classes=('motorway','trunk','primary'), simp=5e-4, minlen=0.05, rivlen=0.08), bbox=(0.80, 52.02, 1.78, 52.40), fig=1, scale=10,
  title='The Mid-Suffolk Light Railway: planned and built', alt='Map of Suffolk. A red line runs 19 miles from Haughley on the Ipswich to Norwich main line east through Mendlesham, Aspall and Horham to Laxfield. Dotted lines show the unbuilt branches to Needham Market, to Westerfield near Ipswich and to Halesworth, and the 3 ft Southwold Railway is drawn from Halesworth to Southwold.',
  cap='Of a planned network of 50 miles, only the Haughley to Laxfield line (with a short extension to Cratfield, closed in 1912) was built. The refused 1907 link would have run east from Laxfield to the Southwold Railway&rsquo;s terminus at Halesworth. Track between stations is approximate and unbuilt routes are indicative.',
  lines=[(PROP, 'Needham Market link, dropped 1899', [(52.2216,0.9874),(52.1525,1.0555)]),
         (PROP, 'Westerfield leg (Ipswich), never built', [(52.2535,1.174),(52.2257,1.1713),(52.0804,1.1827)]),
         (PROP, 'Halesworth link, refused 1907', [(52.3024,1.3566),(52.3250,1.4300),(52.3465,1.5050)]),
         (OLD, 'Southwold Railway (3 ft), 1879–1929', [(52.347,1.5055),(52.3308,1.5576),(52.3227,1.5968),(52.3211,1.6531),(52.3314,1.6745)]),
         (LT, 'Mid-Suffolk Light Railway, goods 1904, passengers 1908', [(52.2216,0.9874),(52.2473,1.0787),(52.2501,1.1164),(52.2535,1.174),(52.2745,1.2065),(52.301,1.248),(52.3093,1.2706),(52.3104,1.301),(52.3024,1.3566)]),
         (LT, 'Cratfield extension, 1906–1912', [(52.3024,1.3566),(52.3030,1.4000)])],
  stations=[('Haughley', 52.2216, 0.9874, 'end', True, 10, -2), ('Mendlesham', 52.2473, 1.0787, 'start', False, 8), ('Aspall', 52.2535, 1.174, 'end', False, -10),
            ('Horham', 52.301, 1.248, 'end', False, -10), ('Stradbroke', 52.3093, 1.2706, 'start', False, -12), ('Laxfield', 52.3024, 1.3566, 'start', True, 8),
            ('Halesworth', 52.347, 1.506, 'end', True, -8), ('Southwold', 52.3314, 1.6745, 'end', True, 10)],
  ctx=[('Ipswich', 52.0567, 1.1482, 'start', 0), ('Stowmarket', 52.1888, 1.0001, 'end', 0), ('Needham Market', 52.1525, 1.0555, 'end', 4), ('Eye', 52.3185, 1.1445, 'end', 0),
       ('Framlingham', 52.2243, 1.3459, 'start', 0), ('Saxmundham', 52.2155, 1.49, 'start', 0), ('Westerfield', 52.0804, 1.1827, 'start', 0)],
  key=[(LT, 'Mid-Suffolk, built'), (PROP, 'Planned, never built'), (OLD, 'Southwold Railway (3 ft)'), ('sm-sub', 'Dashed: Great Eastern lines')], kw=180, kpos=(8, -8))

SPECS['southwold'] = dict(bm=dict(road_classes=('trunk','primary','secondary'), simp=2e-4, minlen=0.01, rivlen=0.03), bbox=(1.48, 52.30, 1.70, 52.37), fig=4, scale=2,
  title='The Southwold Railway', alt='Map of the Blyth estuary in Suffolk. A red line runs 8.75 miles from Halesworth east through Wenhaston and Blythburgh, along the south side of the River Blyth, to Walberswick and across a swing bridge to Southwold.',
  cap='The 3 ft gauge line followed the Blyth valley, staying on the south side of the river for most of the way and crossing it on a swing bridge at Southwold. At Halesworth a footbridge linked its single platform to the Great Eastern station, where goods were transhipped by hand. The track between stations is approximate.',
  lines=[(LT, 'Southwold Railway, 1879–1929', [(52.347,1.5055),(52.3308,1.5576),(52.3227,1.5968),(52.3211,1.6531),(52.3258,1.6635),(52.3314,1.6745)])],
  stations=[('Halesworth', 52.347, 1.5055, 'start', True, -10), ('Wenhaston', 52.3308, 1.5576, 'end', False, 8), ('Blythburgh', 52.3227, 1.5968, 'end', False, -12),
            ('Walberswick', 52.3211, 1.6531, 'end', False, 12), ('Southwold', 52.3314, 1.6745, 'end', True, -8)],
  labels=[('swing bridge', 52.3275, 1.6585, 'end')], ctx=[('Holton', 52.3555, 1.5405, 'start', 0)],
  key=[KEY_L, ('sm-sub', 'Dashed: East Suffolk line')], kw=190, kpos=(8, 8))

SPECS['kesr'] = dict(bm=dict(road_classes=('motorway','trunk','primary'), simp=5e-4, minlen=0.05, rivlen=0.08), bbox=(0.18, 50.80, 0.92, 51.27), fig=6, scale=10,
  title='The Kent and East Sussex Railway: built and planned', alt='Map of the Weald of Kent and East Sussex. A red line runs from Robertsbridge on the Tonbridge to Hastings line east through Bodiam and Northiam to Rolvenden and Tenterden, and north to Headcorn on the Ashford line. Dotted lines show unbuilt branches to Cranbrook, Pevensey, Rye, Appledore and Maidstone.',
  cap='The Rother Valley line (Robertsbridge to Tenterden, 1900 to 1903) was built under the 1896 Act; the Headcorn extension (1905) was built for the South Eastern &amp; Chatham Railway, which guaranteed its losses. Orders for five other lines were granted but never built. The track between stations is approximate.',
  lines=[(PROP, 'Cranbrook and Tenterden Light Railway, order 1899', [(51.0966,0.5385),(51.0629,0.59),(51.07,0.6849)]),
         (PROP, 'Robertsbridge and Pevensey Light Railway, order 1900', [(50.985,0.469),(50.9,0.42),(50.8159,0.33)]),
         (PROP, 'East Sussex Light Railway (Northiam to Rye), order 1901', [(51.0095,0.6147),(50.9505,0.7313)]),
         (PROP, 'Tenterden to Appledore, dropped', [(51.07,0.6849),(51.0332,0.7842)]),
         (PROP, 'Headcorn and Maidstone Junction Light Railway, order 1904', [(51.169,0.6292),(51.2046,0.5817),(51.2565,0.5035)]),
         (LT, 'Rother Valley Railway, 1900–1903', [(50.985,0.469),(50.9894,0.4919),(50.991,0.5231),(50.9959,0.5395),(51.0095,0.6147),(51.0272,0.6601),(51.0634,0.6588),(51.07,0.6849)]),
         (LT, 'Tenterden to Headcorn, 1905', [(51.07,0.6849),(51.1224,0.6457),(51.1371,0.6326),(51.169,0.6292)])],
  stations=[('Robertsbridge', 50.985, 0.469, 'end', True, 8), ('Bodiam', 50.9959, 0.5395, 'end', False, 12), ('Northiam', 51.0095, 0.6147, 'start', False, -8),
            ('Wittersham Road', 51.0272, 0.6601, 'end', False, 4), ('Rolvenden', 51.0634, 0.6588, 'end', False, 0), ('Tenterden Town', 51.07, 0.6849, 'start', True, -2),
            ('Headcorn', 51.169, 0.6292, 'start', True, 0)],
  ctx=[('Hastings', 50.8553, 0.5736, 'start', 0), ('Rye', 50.9505, 0.7313, 'start', 0), ('Pevensey', 50.8159, 0.33, 'end', -6), ('Cranbrook', 51.0966, 0.5385, 'end', 0),
       ('Appledore', 51.0332, 0.7842, 'start', 0), ('Ashford', 51.1437, 0.8749, 'end', 0), ('Tonbridge', 51.195, 0.2735, 'start', 0), ('Maidstone (Tovil)', 51.2565, 0.5035, 'end', 0),
       ('Battle', 50.9137, 0.4829, 'start', 0), ('Hawkhurst', 51.0455, 0.5115, 'end', 4)],
  key=[(LT, 'K&amp;ESR, built'), (PROP, 'Authorised, never built'), ('sm-sub', 'Dashed: South Eastern lines')], kw=185, kpos=(8, -8))

SPECS['bunt'] = dict(bm=dict(road_classes=('motorway','trunk','primary'), simp=4e-4, minlen=0.03, rivlen=0.05), bbox=(-0.12, 51.77, 0.20, 51.98), fig=7, scale=5,
  title='The Buntingford branch', alt='Map of east Hertfordshire. A red line runs north from St Margarets on the Hertford East branch through Mardock, Widford, Hadham, Standon and Braughing to Buntingford, close to the River Rib and the A10.',
  cap='The branch left the Hertford East line at St Margarets and ran 14 miles north up the valley of the River Rib. It was not a light railway, but its cost per mile and rescue by a main-line company make it a useful comparison. The track between stations is approximate.',
  lines=[(LT, 'Ware, Hadham and Buntingford Railway, 1863–1965', [(51.7943,0.0113),(51.8145,0.0194),(51.824,0.0416),(51.8434,0.0643),(51.8843,0.0255),(51.8988,0.0189),(51.9418,-0.0163)])],
  stations=[('St Margarets', 51.7943, 0.0113, 'end', True, 8), ('Mardock', 51.8145, 0.0194, 'start', False, 6), ('Widford', 51.824, 0.0416, 'start', False, 0), ('Hadham', 51.8434, 0.0643, 'start', False, 0),
            ('Standon', 51.8843, 0.0255, 'start', False, 6), ('Braughing', 51.8988, 0.0189, 'start', False, -4), ('Buntingford', 51.9418, -0.0163, 'start', True, 0)],
  ctx=[('Ware', 51.8109, -0.0292, 'end', 0), ('Hertford', 51.796, -0.078, 'end', 0), ("Bishop's Stortford", 51.8718, 0.162, 'end', 0)],
  key=[(LT, 'Buntingford branch'), ('sm-sub', 'x')], kw=170, kpos=(8, -8))

SPECS['helston'] = dict(bm=dict(road_classes=('motorway','trunk','primary'), simp=4e-4, minlen=0.04, rivlen=0.06), bbox=(-5.46, 49.93, -5.04, 50.26), fig=12, scale=5,
  title='The Helston branch and the Lizard', alt='Map of west Cornwall. A red line runs 8.5 miles from Gwinear Road on the Cornish main line south-east through Praze and Nancegollan to Helston. A dotted line continues south through Mullion to the Lizard, where a light railway was authorised in 1898 but never built.',
  cap='The Helston branch (1887) was a standard branch, but the Lizard Light Railway order of 1898 was meant to extend it 11 miles to the Lizard. It was never built; a GWR motor bus took its place in 1903. The Lizard route here is indicative only.',
  lines=[(PROP, 'Lizard Light Railway, order 1898 (never built; indicative)', [(50.107,-5.2713),(50.0187,-5.2532),(49.9585,-5.2075)]),
         (LT, 'Helston Railway, 1887–1964', [(50.1972,-5.3475),(50.171,-5.3094),(50.1426,-5.3053),(50.107,-5.2713)])],
  stations=[('Gwinear Road', 50.1972, -5.3475, 'end', True, -6), ('Praze', 50.171, -5.3094, 'end', False, 4), ('Nancegollan', 50.1426, -5.3053, 'end', False, 0), ('Helston', 50.107, -5.2713, 'start', True, 2),
            ('The Lizard', 49.9585, -5.2075, 'start', True, 4), ('Mullion', 50.0187, -5.2532, 'end', False, 0)],
  ctx=[('Camborne', 50.2126, -5.3053, 'end', 0), ('Redruth', 50.2335, -5.226, 'start', 0), ('Falmouth', 50.154, -5.07, 'end', 0), ('Porthleven', 50.0868, -5.318, 'end', 0), ('Hayle', 50.1859, -5.4195, 'start', 4)],
  key=[(LT, 'Helston branch, built'), (PROP, 'Lizard line, never built'), ('sm-sub', 'Dashed: Cornish main line')], kw=190, kpos=(8, -8))
