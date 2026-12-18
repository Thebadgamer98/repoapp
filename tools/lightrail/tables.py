"""Tables for content/light-railways-england (run from repo root)."""
import sys
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import tbl
from pathlib import Path
OUT = Path('/home/user/repoapp/content/light-railways-england/tables')
def w(n, h, rows, left=(0, 1)): (OUT / f'{n}.html').write_text(tbl(h, rows, left=left))

w('t-summary', ['Question', 'Short answer'], [
 ['What was a light railway?', 'A line authorised by a Light Railway Order under the 1896 Act, built cheaply and run under speed and axle-weight limits'],
 ['Why build them?', 'Agricultural depression; feeder lines for farms and fishing harbours without the cost of a private Act'],
 ['What did they cost?', 'About £4,000–4,700 a mile when built frugally; £10,000 or more with heavy structures; a main line £44,000'],
 ['Who paid?', 'Landowners, county and burgh councils, Treasury grants and main-line companies, more than private shareholders'],
 ['What did they carry?', 'Cattle, grain, coal, hops and hop-pickers, fish (hoped for more than carried), holidaymakers'],
 ['How fast?', 'Capped at 25 mph, often 15–16 mph; timetables averaged roughly 17–24 mph'],
 ['What earned money?', 'Very little: Wick and Lybster dividends never above 1.5%; Mid-Suffolk took £990 in 1930'],
 ['Why did they close?', 'Buses, lorries and better roads from the 1920s; main-line owners and guarantors with no reason to keep them'],
 ['Scotland', 'Wick and Lybster (1903–1944) and Dornoch (1902–1960), both Treasury- and landowner-funded and worked by the Highland Railway']])

w('t-act', ['Waived or relaxed', 'Cost effect'], [
 ['Private Act of Parliament', 'A Light Railway Order from the Commissioners instead: cheaper and quicker'],
 ['Manned level-crossing gates', 'Cattle grids at public crossings: no crossing-keeper wages, no heavy gates'],
 ['Interlocked signalling', 'Simple signalling, often one engine in steam'],
 ['Standard engineering', 'Light rail and simple bridges, balanced by speed and axle-weight limits (25 mph from the 1868 Act)'],
 ['State aid', 'Treasury grants and loans for lines aiding agriculture or fishing harbours'],
 ['Rates', 'About 75% lower than for a tramway'],
 ['Gauge', 'Standard gauge allowed; narrow gauge (2 ft 6 in, 3 ft) cut earthworks but forced transhipment at the junction']])

w('t-middy', ['Date', 'Event'], [
 ['Oct 1898', 'Engineer solicits parish councils; 296 subscribers raise nearly £1,000'],
 ['5 Apr 1900', 'Order made: 42 miles, £225,000 capital'],
 ['3 May 1902', 'First sod at Westerfield; 600 guests'],
 ['Apr 1904', '£25,000 Treasury offer; county council refuses to match'],
 ['20 Sep 1904', 'Goods open, Haughley–Laxfield, 19 miles'],
 ['Jan 1905', 'About 1,500 tons of goods, 30 trucks of cattle, 500 parcels in the month'],
 ['2 Jul 1905', 'Board of Trade inspector refuses passengers'],
 ['Jun 1906', 'Cratfield extension opens'],
 ['6 Oct 1906', 'Receiver appointed'],
 ['Feb 1907', 'Link to the Southwold Railway refused after GER objection'],
 ['29 Sep 1908', 'Passenger service starts'],
 ['Feb 1912', 'Cratfield extension closed'],
 ['1924', 'LNER takes over; debt £89,794 cut to £29,960'],
 ['1925 / 1928', 'Branch-station bookings 3,296 / 2,162'],
 ['1930', 'Whole line takes £990'],
 ['28 Jul 1952', 'Closed']])

w('t-swold', ['Item', 'Southwold Railway'], [
 ['Act', '24 July 1876; £40,000 shares, £13,000 debentures'],
 ['Length and gauge', '8 mi 63½ ch; 3 ft'],
 ['Stations', 'Halesworth, Wenhaston, Blythburgh, Walberswick, Southwold'],
 ['Cost', '£90,000; about £10,285 a mile'],
 ['Speed', '16 mph maximum (light railway status, 11 March 1880)'],
 ['Working', 'One engine in steam; Annett’s key for the swing bridge; passing loop at Blythburgh from 1908'],
 ['Locomotives', 'Three Sharp Stewart 2-4-0Ts (1879), a 2-4-2T (1893), a Manning Wardle (1914)'],
 ['Passengers', 'About 76,000 journeys a year in the 1880s; 100,000 by 1900'],
 ['Freight', 'Goods doubled to about 9,000 tons in the first decade; by 1900, 9,000 tons of minerals and 6,000 tons of parcels'],
 ['Closed', '11 April 1929; replaced by an LNER bus; track lifted 1941']])

w('t-kesr', ['Date', 'Event'], [
 ['26 Mar / 2 Apr 1900', 'Freight / passenger opening, Robertsbridge–Rolvenden'],
 ['15 Apr 1903', 'Tenterden Town station opens'],
 ['1904', 'Renamed Kent and East Sussex Light Railway'],
 ['15 May 1905', 'Tenterden–Headcorn opens, SE&amp;CR guaranteeing losses'],
 ['1914–1921', 'Government control; £1,487 compensation'],
 ['1923', 'Not grouped; stays independent'],
 ['1931 / 1932', 'Stephens dies / Austen becomes receiver'],
 ['1939', 'Whole line relaid with 60 lb rail'],
 ['1 Jan 1948', 'Southern Region of British Railways'],
 ['2 Jan 1954', 'Last regular passenger train'],
 ['12 Jun 1961', 'Closed, except a mill siding at Robertsbridge (to 1970)'],
 ['1974–2011', 'Reopened in stages as a heritage line, Tenterden to Bodiam']])

w('t-sr', ['Date', 'Southern Railway and the K&amp;ESR'], [
 ['1905', 'SE&amp;CR agrees to make up Headcorn operating losses for a 21-year purchase option (never used)'],
 ['1923', 'SE&amp;CR absorbed into the Southern; the liability passes to it, the line does not'],
 ['1924', 'Headcorn section running at a loss'],
 ['1928–1933', 'Through coach from Cannon Street detached at Robertsbridge for Tenterden'],
 ['1930', 'Walker: no chance of profit; freight alone doubtful to cover costs. Headcorn junction remodelled'],
 ['1932–1936', 'Receiver disposes of worn stock with the Southern; Southern engines hired from 1936'],
 ['1947', 'Southern refuses to let K&amp;ESR carriages run to Lydd, citing safety'],
 ['1948', 'Line becomes part of the Southern Region']])

w('t-bunt', ['Item', 'Buntingford branch'], [
 ['Promoter’s estimate, 1856', '£100,000 (£70,000 track, £30,000 land and stations); receipts £10,083 a year'],
 ['Authorised capital, 1858', '£50,000; construction tender £44,000'],
 ['Raised by 1865', '£106,871 subscribed; £50,000 liabilities; £29,403 debentures'],
 ['Extra capital, 1863', '£40,000 after the failed inspection'],
 ['Length', '13.8 miles; gradients to 1 in 63'],
 ['First quarter income, 1863', '£1,221 (£359 goods)'],
 ['Working', 'Eastern Counties / Great Eastern for 50% of receipts; absorbed 1868'],
 ['Block signalling, 1888–1893', '£15,277'],
 ['Service', '4 trains (1863), 7 (1900), 11 each way (1915)'],
 ['Closed', 'Passengers 1964; goods 1965']])

w('t-wl', ['Item', 'Wick and Lybster Light Railway'], [
 ['Order', '27 November 1899; capital £30,000'],
 ['Public money', 'Treasury £25,000 grant + £5,000 loan; Caithness CC £15,000; Wick £15,000; Pulteneytown £1,000'],
 ['Private money', 'Duke of Portland £15,000; Highland Railway £1,000'],
 ['Board of Trade fees', '£1,311'],
 ['Built', '1 April 1901 – 1 July 1903; William Kennedy, contractor; William Roberts, engineer'],
 ['Length', '13 miles, single, no passing places'],
 ['Gradients', 'Ruling 1 in 50; summit 328 ft; Wick 38 ft, Lybster 214 ft'],
 ['Service', '3 trains each way, weekdays, 40 minutes'],
 ['Speed', '25 mph maximum; average about 19.5 mph'],
 ['Returns', 'Dividend never above 1.5%; valued at £42,515 in 1923'],
 ['Closed', 'April 1944; formally 1951']])

w('t-dornoch', ['Item', 'Dornoch Light Railway'], [
 ['Order', '1898'],
 ['Promoters', 'Duke of Sutherland £5,000 and land; subscriptions £9,501; Sutherland CC £1,000; Dornoch £500; Treasury asked for £9,000'],
 ['Contract', 'Chisholm £11,573 (bankrupt 1900); finished by Roderick Fraser'],
 ['Cost', '£28,000'],
 ['Opened', '2 June 1902'],
 ['Stations', 'The Mound, Cambusavie, Skelbo, Embo, Dornoch'],
 ['Service', '3 trains each way (4 on Tuesdays); 20–27 minutes'],
 ['1921', 'Earnings £4,868; costs £5,612'],
 ['Closed', '13 June 1960']])

w('t-corn', ['Line or record', 'What is known'], [
 ['Helston Railway', 'Act 1880; 8½ miles, standard gauge, Gwinear Road to Helston; opened 1887; capital £70,000; GWR from 1898; passengers to 1962, goods to 1964'],
 ['Lizard Light Railway', 'Order 1898; land reference book November 1900; notice for electric working May 1901; not built'],
 ['GWR motor bus', 'Helston to the Lizard from 1903'],
 ['Hingston Down Light Railway', 'Draft order, 1924; not built'],
 ['Cornwall Record Office QSPDR/26', '"Light railways in Cornwall", 1879–1924, 61 files']])

w('t-compare', ['Line', 'Gauge', 'Miles', 'Opened', 'Closed', 'Cost or capital'], [
 ['Southwold', '3 ft', '8¾', '1879', '1929', '£90,000'],
 ['Helston', 'Std', '8½', '1887', '1962 / 1964', '£70,000 capital'],
 ['K&amp;ESR', 'Std', 'about 21', '1900', '1954 / 1961', 'about £100,000'],
 ['Dornoch', 'Std', 'about 7', '1902', '1960', '£28,000'],
 ['Wick &amp; Lybster', 'Std', '13', '1903', '1944', '—'],
 ['Mid-Suffolk', 'Std', '19', '1904 / 1908', '1952', '£225,000 authorised'],
 ['Buntingford', 'Std', '13.8', '1863', '1964 / 1965', '£106,871 subscribed']], left=(0,))

w('t-ops', ['Line', 'Speed limit', 'Service', 'Worked by', 'Main traffic'], [
 ['Southwold', '16 mph', 'Mixed trains, about 30 min', 'Own company', 'Holidaymakers, minerals, parcels'],
 ['Mid-Suffolk', '—', '4 a day (1905 plan); 2 from 1939', 'Own company, then LNER', 'Cattle, farm goods'],
 ['K&amp;ESR', '15, then 25 mph', 'Two sections; mixed trains', 'Own company', 'Hops, hop-pickers, farm goods'],
 ['Wick &amp; Lybster', '25 mph', '3 a day, 40 min', 'Highland Railway', 'Fish (hoped), passengers'],
 ['Dornoch', '—', '3 a day, 20–27 min', 'Highland Railway', 'Passengers, hotel and golf visitors'],
 ['Buntingford', '—', '4 to 11 a day', 'GER for 50% of receipts', 'Commuters, farm goods']], left=(0,))

w('t-arith', ['Worked arithmetic', 'Result'], [
 ['85 mi × £44,000', '≈ £3.74M for Chester &amp; Holyhead'],
 ['£44,000 ÷ £4,651', 'one main-line mile ≈ 9.5 K&amp;ESR miles'],
 ['£10,285 ÷ £4,651', 'Southwold ≈ 2.2× K&amp;ESR'],
 ['£225,000 ÷ 50 mi', '£4,500 a mile (Mid-Suffolk target)'],
 ['£106,871 ÷ 13.8 mi', '≈ £7,744 a mile (Buntingford capital)'],
 ['13 mi in 40 min', '≈ 19.5 mph (Wick and Lybster)'],
 ['13.8 mi in 35 min', '≈ 24 mph (Buntingford, 1900)']])
print('tables ok')
