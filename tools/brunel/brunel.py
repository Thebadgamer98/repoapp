# ONE-SHOT (2026-12-09): first draft of the Isambard Kingdom Brunel article. After the first run content/<id>/ is
# edited by hand; re-running overwrites it, so it refuses unless REGEN=1 is set.
import os, sys
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content/isambard-kingdom-brunel is the source of truth (REGEN=1 to override)")
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import *
ID = 'isambard-kingdom-brunel'

# ---------- lead map ----------
gwr = [(51.5167,-0.1772),(51.5082,-0.3458),(51.5211,-0.7017),(51.4587,-0.9718),(51.611,-1.243),(51.565,-1.785),(51.4628,-2.1215),(51.4189,-2.2470),(51.3777,-2.357),(51.449,-2.58)]
west = [(51.449,-2.58),(51.128,-3.003),(51.0235,-3.1),(50.7293,-3.5436),(50.5805,-3.4647),(50.5302,-3.6075),(50.4343,-3.687),(50.3777,-4.1436),(50.4076,-4.2033),(50.4528,-4.4666),(50.3547,-4.7034),(50.2655,-5.0634),(50.1219,-5.5326)]
swr = [(51.8645,-2.238),(51.6414,-2.6745),(51.589,-2.993),(51.4757,-3.1789),(51.6249,-3.9411),(51.8567,-4.315),(51.7066,-4.949)]
cgw = [(51.565,-1.785),(51.745,-2.215),(51.8645,-2.238)]
towns = [('London',51.5167,-0.1772,'start',True,-4),('Swindon',51.565,-1.785,'start',False,-12),('Bristol',51.449,-2.58,'start',True,12),('Exeter',50.7293,-3.5436,'start',True),('Plymouth',50.3777,-4.1436,'start',True,8),('Truro',50.2655,-5.0634,'end',False,-8),('Penzance',50.1219,-5.5326,'end',True,12),('Gloucester',51.8645,-2.238,'start',False),('Swansea',51.6249,-3.9411,'start',False,-12),('Neyland',51.7066,-4.949,'end',False,-6),('Cardiff',51.4757,-3.1789,'end',False,14)]
lead = mkmap([(cgw,'sm-prop','Cheltenham and Great Western Union, Swindon–Gloucester'),(swr,'sm-closed','South Wales Railway, Gloucester–Neyland'),(west,'sm-new','Bristol and Exeter, South Devon and Cornwall railways'),(gwr,'sm-built lead-thick','Great Western main line, London–Bristol, 1838–41')],
  towns,[('sm-built lead-thick','Main line, 1838–41'),('sm-new','Bristol–Plymouth–Truro, 1844–59'),('sm-closed','South Wales Railway, 1850–56'),('sm-prop','Swindon–Gloucester, 1841–45')],
  'Schematic · Brunel’s broad-gauge lines',kw=190,kpos='tl',size=330,m=62,vs=1.35)

# ---------- tables ----------
tables = {}
tables['t1'] = tbl(['Line','Engineer’s role','Opened (principal dates)','Gauge','Notes'], [
 ['<b>Great Western Railway</b>, London–Bristol','Chief engineer (1833–59)','4 Jun 1838 – 30 Jun 1841','Broad','About 118 miles via Reading, Swindon and Bath; Box Tunnel last to open.{{r:2,3}}'],
 ['Cheltenham and Great Western Union','Engineer','Swindon–Cirencester 1841; Gloucester 1845','Broad','Branch from Swindon towards Gloucester and Cheltenham, later the “Golden Valley” line.{{r:2}}'],
 ['Bristol and Exeter Railway','Engineer','Bristol–Bridgwater 1841; Exeter 1 May 1844','Broad','Level, fast route across the Somerset Levels.{{r:10}}'],
 ['South Devon Railway','Engineer','Exeter–Newton Abbot 1846; Plymouth 1848–49','Broad','Dawlish sea wall; atmospheric traction on part, Sept 1847–Sept 1848.{{r:7}}'],
 ['Cornwall Railway','Engineer','Plymouth–Truro 4 May 1859','Broad','Royal Albert Bridge and timber viaducts.{{r:8}}'],
 ['West Cornwall Railway','Engineer for the extension','Truro–Penzance 1852','Standard (broad-gauge rail added 1866–67)','Built first as a standard-gauge line.{{r:8}}'],
 ['South Wales Railway','Engineer','Chepstow–Swansea 18 Jun 1850; Neyland 1856','Broad','Chepstow Bridge, Landore Viaduct, many timber viaducts.{{r:9}}'],
 ['Vale of Neath Railway','Engineer','Neath–Aberdare 1851; Merthyr 1853','Broad','Valley line serving the South Wales coalfield.{{r:17}}'],
 ['Oxford, Worcester and Wolverhampton','Engineer until 1851','Opened 1850–54','Mixed / standard','Brunel left after quarrels with the board over cost and delay.{{r:17}}'],
 ['Eastern Bengal Railway (India)','Consulting engineer, 1858','1862 (after his death)','Indian broad (5 ft 6 in)','Calcutta (Sealdah) to Kushtia.{{r:17}}'],
], left=(0,1,3,4))

tables['t2'] = tbl(['Date','Section opened','Main works'], [
 ['4 Jun 1838','Paddington (Bishop’s Road) – Maidenhead (Taplow)','Wharncliffe Viaduct; first public trains'],
 ['1 Jul 1839','Maidenhead – Twyford','Maidenhead Railway Bridge'],
 ['30 Mar 1840','Twyford – Reading','Sonning Cutting'],
 ['1 Jun 1840','Reading – Steventon','Gatehampton and Moulsford bridges across the Thames'],
 ['20 Jul 1840','Steventon – Faringdon Road','Open country across the Vale of the White Horse'],
 ['31 Aug 1840','Bristol – Bath','Temple Meads terminus; Twerton Tunnel; Bath station'],
 ['17 Dec 1840','Faringdon Road – Hay Lane (Wootton Bassett)','Swindon junction site established'],
 ['31 May 1841','Hay Lane – Chippenham','Chippenham Viaduct'],
 ['30 Jun 1841','Chippenham – Bath','<b>Box Tunnel</b>; the line is complete'],
], left=(0,1,2))

tables['t3'] = tbl(['Structure','Type','Built','Key dimension','Status'], [
 ['Wharncliffe Viaduct, Hanwell','Brick viaduct, 8 arches','1836–37','Arches 70 ft (21 m) span; about 65 ft high','Grade I, in use.{{r:5}}'],
 ['Maidenhead Railway Bridge','Brick arch bridge','1837–39','Two spans of 128 ft (39 m), rise 24 ft 3 in','Grade I, in use.{{r:4}}'],
 ['Box Tunnel','Railway tunnel','1836–41','3,212 yd (2,937 m), falling 1 in 100','Portals listed, in use.{{r:3}}'],
 ['Temple Meads (original station), Bristol','Terminus with timber roof','1839–40','Roof span 72 ft (22 m)','Grade I, preserved.{{r:12}}'],
 ['Paddington station','Iron and glass train shed','1852–54','Three spans, shed about 700 ft (213 m) long','Grade I, in use.{{r:11}}'],
 ['Chepstow Railway Bridge','Wrought-iron tubular truss','1850–52','Main span 300 ft (91 m)','Piers survive; deck replaced.{{r:6}}'],
 ['Landore Viaduct, Swansea','Timber viaduct, 37 spans','1847–50','Exactly one-third of a mile (1,760 ft)','Replaced; site in use.{{r:9}}'],
 ['Royal Albert Bridge, Saltash','Lenticular wrought-iron trusses','1854–59','Two spans of 455 ft (139 m), 100 ft above water; length 2,187 ft','Grade I, in use.{{r:8}}'],
 ['Starcross pumping house','Atmospheric railway engine house','1846–47','Italianate stone tower and engine house','Surviving relic, listed.{{r:7}}'],
], left=(0,1,3,4))

tables['t4'] = tbl(['Date','Event on the South Devon Railway'], [
 ['4 Jul 1844','Act of Parliament; capital £1,100,000.{{r:7}}'],
 ['19 Aug 1844','Directors resolve to use atmospheric traction.{{r:7}}'],
 ['30 May 1846','Exeter–Teignmouth opens with hired locomotives.{{r:7}}'],
 ['31 Dec 1846','Passenger service reaches Newton Abbot by locomotive.{{r:7}}'],
 ['8 Sep 1847','First public atmospheric trains run between Exeter and Teignmouth.{{r:7}}'],
 ['Jan 1848','Atmospheric working extended to Newton Abbot.{{r:7,17}}'],
 ['Sep 1848','Atmospheric working abandoned; locomotives take over.{{r:7,17}}'],
], left=(0,1))

# ---------- figures ----------
figures = {}
figures['fig1'] = bars(1, 'Longest single spans of Brunel’s bridges', 'Main-span length in feet. The Clifton Suspension Bridge was designed by Brunel but built after his death.',
 [('Maidenhead (brick arch)',128,'128 ft'),('Chepstow (tubular truss)',300,'300 ft'),('Royal Albert (lenticular)',455,'455 ft'),('Clifton (suspension)',702,'702 ft')],
 'Spans as in Table 3; Clifton from reference 14. {{R}}')
figures['fig2'] = bars(2, 'Track gauges compared', 'Distance between the rails in millimetres. Brunel’s Great Western gauge was nearly 50% wider than the standard gauge that eventually replaced it.',
 [('Brunel broad gauge',2140,'2,140 mm'),('Indian broad gauge',1676,'1,676 mm'),('Standard gauge',1435,'1,435 mm')],
 '7 ft 0¼ in, 5 ft 6 in and 4 ft 8½ in. Ratio 2,140 / 1,435 = 1.49 {{D}}', color='var(--accent)')

# ---------- body ----------
body = '''<p><b>Isambard Kingdom Brunel</b> (9 April 1806 – 15 September 1859) was an English civil engineer who designed the [[great-western-railway|Great Western Railway]] (GWR) from London to Bristol and, with its associated companies, a broad-gauge network that reached Exeter, Plymouth, Penzance and Milford Haven.{{r:1,2}} He also designed steamships and docks, but his reputation rests on railways: a main line laid out with unusually gentle gradients, the 7 ft 0&frac14; in broad gauge, the brick arches at Maidenhead, the two-mile Box Tunnel, the great iron bridges at Chepstow and Saltash, and the stations at Bristol and Paddington.{{r:1,3,4,6,8}}</p>
<p>Appointed engineer to the GWR at the age of 26, he directed it until his death in 1859.{{r:1}} The broad gauge he chose was eventually abandoned, and his atmospheric railway in Devon failed within a year, but most of his main-line works are still in daily use, and the route from Paddington to Bristol is still known as “Brunel’s billiard table”.{{r:1,2,7}} This article concentrates on his railway work; his ships and the Thames Tunnel are covered only briefly.</p>
{{table:t1}}

<h2>Early life and training</h2>
{{image:portrait}}
<p>Brunel was born at Portsea, Portsmouth, the son of the French-born engineer Marc Isambard Brunel and Sophia Kingdom. He was educated in England and, from 1820, in France, at Caen and at the Lycée Henri-IV in Paris, and then worked under the clockmaker Abraham-Louis Breguet before returning to London in 1822 to join his father’s office.{{r:1,18}}</p>
<p>His first major engineering post was on the Thames Tunnel, which his father was driving beneath the river from Rotherhithe to Wapping with a patented tunnelling shield. In January 1827 the 20-year-old became resident engineer. The tunnel flooded in May 1827 and again in January 1828, when six men died and Brunel himself was badly hurt; the works were then walled up for seven years.{{r:1,13}} After convalescing he entered competitions for a suspension bridge over the Avon Gorge at Clifton, and in 1831 his design was accepted, although the money ran out and the bridge was finished only after his death.{{r:1,14}} In 1832 he was also engaged on the Bristol docks.{{r:1}}</p>

<h2>Appointment to the Great Western Railway</h2>
<p>In March 1833 Bristol merchants who wanted a railway to London made Brunel their engineer, at a salary of £2,000 a year.{{r:1,18}} He spent the following months surveying the line, partly on horseback, choosing a route that kept close to the Thames valley and the Vale of the White Horse and crossed the Wiltshire downs through a single deep tunnel at Box, rather than following existing coaching roads.{{r:1,2}}</p>
<p>The first Bill passed the Commons but was thrown out by a Lords committee in July 1834, partly on opposition from landowners, Eton College and canal and turnpike interests. A second Bill, with Brunel’s evidence refined after a second survey, received Royal Assent on 31 August 1835 as the Great Western Railway Act, authorising £2.5 million in shares and £833,333 in loans.{{r:1,2,17}} Construction began in 1836, and Brunel took the work in hand with a small staff of assistants, among them William Glennie, who supervised Box Tunnel, and the 20-year-old Daniel Gooch, appointed locomotive superintendent in 1837.{{r:3,16,17}}</p>

<h2>The broad gauge</h2>
{{image:baulk}}
<p>Brunel’s most debated decision came in autumn 1835, when he proposed to his directors that the GWR should abandon the 4 ft 8&frac12; in gauge used by [[george-stephenson|George Stephenson]]’s railways in favour of one of 7 ft. His argument was that a wider gauge allowed larger wheels and boilers hung between them, a lower centre of gravity, smoother running at speed, and greater freight capacity. The directors adopted the proposal in 1835; the track was later laid at 7 ft 0&frac14; in (2,140 mm) to reduce binding, and the gauge became known simply as the broad gauge.{{r:1,2,17}}</p>
{{figure:fig2}}
<p>The track itself was also unorthodox. Instead of cross-sleepers, the rails were bridge-section iron laid on continuous longitudinal timbers (the “baulk road”), pinned to piles driven into the ground. The pile-and-baulk system proved difficult to keep level, and was replaced with conventional cross-sleepered track on much of the line within a few years; baulk road survives in places, notably at the Didcot Railway Centre.{{r:2,17}}</p>
<p>Brunel also insisted on gentle gradients and curves. The main line east of Swindon falls only 1 in 1,320 for long stretches; the steepest inclines (1 in 100) are at Wootton Bassett and through Box Tunnel. The route’s low, level profile earned it the nickname “Brunel’s billiard table”.{{r:1,2,3}}</p>

<h2>The London–Bristol main line</h2>
{{table:t2}}
<p>The line opened in sections as bridges, cuttings and tunnels were finished. The first public trains ran on 4 June 1838 between a temporary Paddington station at Bishop’s Road and Maidenhead (Taplow), after a private opening for directors on 31 May; the whole line to Bristol was complete when Box Tunnel opened on 30 June 1841.{{r:1,2,3}} The fastest trains of the early 1840s took around four hours between Paddington and Bristol, far quicker than any stagecoach.{{r:1,17}}</p>

<h3>Wharncliffe Viaduct</h3>
{{image:wharncliffe}}
<p>The Wharncliffe Viaduct, carrying the line over the Brent valley between Hanwell and Southall, was the first major structure designed by Brunel for the GWR and the first railway viaduct built with hollow piers. It has eight semi-elliptical brick arches of 70 ft span and was built in 1836–37 by Grissell and Peto at a cost of £40,000.{{r:5}} It was widened in 1877; it is Grade I listed, and colonies of bats now roost in the hollow piers.{{r:5}}</p>

<h3>Maidenhead Railway Bridge</h3>
{{image:maidenhead}}
<p>At Maidenhead the Thames had to be crossed with enough headroom for river traffic without forcing the line above its 1 in 1,320 gradient. Brunel’s answer was two elliptical brick arches of 128 ft span, each rising only 24 ft 3 in, by far the widest and flattest brick arches built up to that time. The bridge was completed in 1838 but opened to traffic on 1 July 1839.{{r:1,4}}</p>
<p>Critics predicted the arches would collapse as soon as the timber centring was removed. Brunel is said to have left the centring standing; it was blown away in a storm in 1839 and the arches stayed up, a story that Turner’s painting <i>Rain, Steam and Speed</i> (1844) turned into popular imagery.{{r:1,4}} The bridge was widened in the 1890s for four tracks by Sir John Fowler, and was upgraded to Grade I listing in 2012. The right-hand arch, the “Sounding Arch”, is known for its echo.{{r:4}}</p>

<h3>Sonning Cutting and the Thames bridges</h3>
<p>West of Twyford the line passes through Sonning Cutting, about two miles long and up to 60 ft deep, excavated by hand and horse-drawn waggon. On 24 December 1841 a landslip in the cutting derailed a mixed train; the dead were workmen travelling in open third-class trucks, an accident that fed the public argument for better conditions for third-class passengers.{{r:1,2,17}} Beyond Reading, Brunel took the line across the Thames twice more on skewed brick viaducts at Gatehampton (Goring) and Moulsford, completed in 1839–40 and now listed.{{r:2,17}}</p>

<h3>Box Tunnel</h3>
{{image:boxinside}}
<p>Box Tunnel, between Chippenham and Bath, was the engineering challenge of the line. At 3,212 yards (about 2 miles) it was the longest railway tunnel in the world when it opened, and it was driven on a continuous fall of 1 in 100 through the Great Oolite and Fuller’s Earth.{{r:3}} Brunel sank eight exploratory shafts in 1836–37; work began in December 1838, with the contractor George Burge responsible for about three-quarters of the length from the west and Lewis and Brewer for the remainder from the east, under the overall supervision of William Glennie.{{r:3}}</p>
<p>The tunnellers worked by candlelight, which used about a tonne of candles and a tonne of gunpowder every week, and blasting went on while the men were underground. Water ingress repeatedly halted work and some 100 navvies are traditionally said to have died. Over 30 million bricks were used for the lining. When the headings met in 1841 they lined up almost perfectly.{{r:3}} The tunnel opened on 30 June 1841 with little ceremony, completing the line.{{r:3}}</p>
<p>Its portals show Brunel’s taste for monumental treatment: the western portal at Box is a Grade II* classical design, and the eastern portal is listed Grade II. The track was lowered in the 2010s for electrification, but that scheme was suspended in 2016.{{r:3}} A persistent story holds that Brunel aligned the tunnel so that the rising sun shines through it on his birthday, 9 April; the sun does line up with the tunnel on or around that date, but there is no contemporary evidence that Brunel planned it.{{r:3}}</p>

<h2>Termini and stations</h2>
{{image:temple}}
<p>For the Bristol terminus, Temple Meads (opened 31 August 1840), Brunel designed a Tudor-Gothic frontage and a train shed with a timber roof of 72 ft clear span that imitated a hammer-beam roof, carried on cast-iron columns.{{r:12}} The Bristol and Exeter Railway later built its own station alongside, and the original terminus has since been absorbed into the larger modern station; it is now a preserved heritage building.{{r:12}} At Bath Spa station, also opened in 1840, he combined a Tudor-style stone building with a timber roof, and the viaducts at Bath and Twerton were treated in the same Gothic idiom.{{r:2,12}}</p>
<p>The first Paddington station, a temporary wooden terminus at Bishop’s Road, was replaced by a permanent one on a larger site, built between 1852 and 1854. Brunel designed it in iron and glass, influenced by the Crystal Palace, and enlisted the architect Matthew Digby Wyatt for the decorative ironwork. The train shed has three spans, crossed by two transepts, and is about 700 ft long; the station came into use in 1854.{{r:11}} The station is Grade I listed, and a bronze statue of Brunel stands on the concourse.{{r:11}}</p>

<h2>Locomotives, Swindon and speed</h2>
{{image:locomotive}}
<p>Brunel gave builders broad specifications for locomotives, and the results were uneven: several of the first engines were poor performers, and only a few, such as <i>North Star</i> from Robert Stephenson and Company ([[robert-stephenson|Robert Stephenson]]’s firm) and <i>Vulcan</i>, ran well.{{r:2,17}} The solution was Daniel Gooch, who developed the <i>Firefly</i> class of 2-2-2 locomotives, introduced from 1840, which were capable of 60 mph with passenger trains.{{r:2,17}} At Gooch’s suggestion the GWR chose Swindon, where the main line met the Cheltenham and Great Western Union branch, as the site of its central locomotive works, which opened in 1843 and later became one of the largest railway works in the country; Brunel was involved in the layout, and a railway village was built around it.{{r:2,16}}</p>

<h2>The gauge war</h2>
{{image:gloucester}}
<p>The weaknesses of two gauges showed at junctions, where passengers and goods had to be moved between trains. At Gloucester, where the broad-gauge Bristol and Gloucester Railway met the standard-gauge Birmingham and Gloucester line, the confusion became a public scandal in 1844.{{r:2,17}} The Railway Commissioners were appointed in 1845 to report on the gauge question. Trials were run between Paddington and Didcot (broad) and York and Darlington (standard); the broad-gauge locomotives were faster and smoother, but standard-gauge mileage was far greater.{{r:2,17,19}}</p>
<p>The commission reported in 1846 in favour of the standard gauge, and the Regulating the Gauge of Railways Act of 18 August 1846 made 4 ft 8&frac12; in the rule for new railways in Great Britain, with exceptions for the broad-gauge districts of the GWR and its associates.{{r:2,19}} In practice the GWR lost the argument: it laid mixed-gauge track from the 1850s (reaching Paddington in 1861) and converted the remaining broad gauge between Exeter and Penzance in a single weekend, 20–23 May 1892.{{r:2}} Brunel did not live to see this end, but the spread of standard gauge had by then undone the plan to carry the broad gauge across the country.</p>

<h2>Lines to the west</h2>
<h3>Bristol and Exeter Railway</h3>
<p>Brunel was engineer to the Bristol and Exeter Railway, which was authorised in 1836 and opened in stages from 1841, reaching Exeter on 1 May 1844. It is a level, fast route across the Somerset Levels that climbs only to a summit at Whiteball, near the Devon border. It was built as a continuation of the GWR on the broad gauge and was amalgamated with the GWR in 1876.{{r:10}}</p>

<h3>South Devon Railway and the atmospheric system</h3>
{{image:starcross}}
<p>The South Devon Railway was authorised in July 1844 to run from Exeter to Plymouth with Brunel as engineer. West of Newton Abbot the route had to climb the steep, curving edges of Dartmoor, and Brunel was attracted by atmospheric traction, in which a stationary steam engine pumped air from a pipe laid between the rails, and a piston under the leading carriage was drawn along the pipe by the vacuum behind it. The system had been shown on a short line at Dalkey in Ireland, and the directors adopted it on 19 August 1844; Brunel claimed it would be cheaper to build and run than conventional locomotives.{{r:7}}</p>
<p>Between Exeter and Teignmouth the railway was built with great engineering effort along the foot of the red sandstone cliffs, including the sea wall at Dawlish, and was opened with hired locomotives in May 1846. The atmospheric pipe was then laid and the first public atmospheric trains ran from 8 September 1847, extended to Newton Abbot in January 1848. In September 1848 Brunel recommended that the system be abandoned. The sealing valve, made of leather and sealed with grease, perished in the sun, wind and salt air, and the pumping engines were expensive to run; the company lost a large sum on the experiment.{{r:7,17}}</p>
{{table:t4}}
<p>The railway reached Plymouth in 1848–49, and its line along the coast at Dawlish is still one of the most scenic and weather-exposed stretches of railway in Britain. The Starcross pumping house, a stone engine house with its tower, and the chimney-like tower at Totnes survive as relics of the experiment.{{r:7}}</p>

<h3>Cornwall Railway and the Royal Albert Bridge</h3>
{{image:royalalbert}}
<p>The Cornwall Railway, authorised in 1846 and engineered by Brunel, was built across difficult country from Plymouth to Truro, and money was tight. Brunel designed dozens of timber trestle viaducts, much cheaper than masonry, which gave the line its distinctive profile, although they were expensive to maintain at about £10,000 a year, and all were replaced by 1904.{{r:8}}</p>
<p>The crossing of the Tamar at Saltash was the biggest obstacle. Brunel first proposed a bridge of several spans, but the Admiralty required enough headroom for warships, and he settled on two main spans of 455 ft carried 100 ft above high water by lenticular trusses, in which a curved iron tube in compression is tied to chains in tension. The first truss was floated out and lifted in 1857, an event watched by around 20,000 people, and the second followed in 1858.{{r:8,20}} The Royal Albert Bridge was opened by Prince Albert on 2 May 1859, two days before the railway opened to the public. Brunel, already seriously ill, was carried over the bridge on a couch on a railway truck, and died a few months later.{{r:1,8}}</p>

<h3>South Wales Railway and Chepstow Bridge</h3>
{{image:chepstow}}
<p>The South Wales Railway was engineered by Brunel as a broad-gauge extension of the GWR from Gloucester across the Wye at Chepstow to Swansea, Carmarthen and Neyland on Milford Haven, with the idea of a steamship link to Ireland. The Admiralty objected to a Severn bridge, so the line was authorised only west of Chepstow.{{r:9}} The first section from Chepstow to Swansea opened on 18 June 1850, and the Wye bridge was completed in July 1852, which made through trains from London to Swansea possible.{{r:9}}</p>
<p>The Chepstow bridge had to give a clear span of 300 ft with 50 ft of headroom, and the Monmouthshire side was low ground with no abutment strong enough to take the thrust of an arch or the pull of a chain. Brunel devised a self-supporting truss: a curved tubular wrought-iron girder, 9 ft across, from which the deck was hung, supported on cast-iron cylinder piers. It was far more economical than [[robert-stephenson|Robert Stephenson]]’s box girders at Conwy and Menai and was the prototype for Saltash. The deck was replaced in 1962 but the piers still carry it.{{r:6}} At Swansea, the timber Landore Viaduct was one-third of a mile long, with 37 spans of 40 to 100 ft.{{r:9}}</p>

<h3>Other lines</h3>
<p>Brunel was also engineer to the Cheltenham and Great Western Union, the Vale of Neath, the West Cornwall (for its extension), and the Oxford, Worcester and Wolverhampton, which he left in 1851 after disputes with the directors and which his contemporaries called “Old Worse and Worse”.{{r:2,17}} He designed the Windsor Railway Bridge (1849), an early wrought-iron bowstring girder bridge, and a swivel bridge for the Bristol docks.{{r:1}}</p>

<h2>Work abroad</h2>
<p>Brunel took on commissions beyond Britain. In the mid-1840s he advised Italian promoters on the Maria Antonia railway in Tuscany and surveyed a route for the railway from Genoa to Turin, which was completed after his involvement by Italian engineers, and in 1858 he was appointed consulting engineer to the Eastern Bengal Railway in India, which opened in 1862.{{r:1,17}}</p>

<h2>Ships, the Thames Tunnel and last years</h2>
{{image:chains}}
<p>Brunel’s steamships were meant to extend the railway across the Atlantic: in 1835 he is said to have remarked to the GWR board that the line should simply be continued to New York by steamship. The wooden paddle steamer <i>Great Western</i> sailed from Bristol in 1838, the iron screw steamer <i>Great Britain</i> followed in 1843 (she is preserved in Bristol), and the enormous <i>Great Eastern</i> was launched in 1858.{{r:1}} In 1859 he suffered a stroke on the deck of <i>Great Eastern</i> just before her maiden voyage and died ten days later, on 15 September, at his house in Duke Street, Westminster, aged 53. He was buried at Kensal Green Cemetery with his parents.{{r:1}}</p>
<p>The Thames Tunnel, which he had left in 1828, opened to pedestrians in 1843 after a long hiatus. The East London Railway bought it in 1865 and opened it to trains in 1869; it is still used by London Overground trains.{{r:13}} His Hungerford Suspension Bridge (1845) over the Thames at Charing Cross was replaced by a railway bridge in the 1860s, and its chains were reused in the Clifton Suspension Bridge, finally opened in 1864 as a memorial to him.{{r:14,15}}</p>
{{figure:fig1}}
{{table:t3}}

<h2>Legacy and what survives</h2>
<p>Much of Brunel’s work is still in service: the Great Western Main Line from Paddington to Bristol, the Wharncliffe, Maidenhead and Gatehampton structures, Box Tunnel, Paddington and Temple Meads stations, the Dawlish sea wall, and the Royal Albert Bridge. The broad gauge is preserved at the Didcot Railway Centre, where a <i>Firefly</i> replica runs on baulk road, and at the Museum of the Great Western Railway in Swindon.{{r:2,16}} In 2002 he was voted second in a BBC poll of the 100 Greatest Britons.{{r:1}}</p>
<p>His record is mixed. His main line, bridges and stations were remarkable for their time, and he influenced a generation of engineers, but the broad gauge and the atmospheric railway were costly failures, and several of his companies, notably the Cornwall and South Devon railways, were short of money for years. He worked at a pace that undermined his health, and the lasting verdict is of a creative, perfectionist engineer who consistently made things bigger and better than the cost allowed.{{r:1,17}}</p>

<h2>Disputed points</h2>
<ol>
<li><b>Why 7 ft?</b> Brunel gave technical reasons for the width, but critics have noted that he had no experience of railways when he chose it, and that Stephenson’s gauge had already been adopted on most lines. Historians differ on how much weight the rationale deserves.{{r:2,17}}</li>
<li><b>Deaths at Box Tunnel.</b> The usual estimate is about 100 navvies; there is no complete record, and some accounts give lower figures.{{r:3}}</li>
<li><b>Sunrise through Box Tunnel.</b> The alignment with the rising sun on 9 April is real, but whether Brunel intended it is unproven.{{r:3}}</li>
<li><b>Sonning Cutting casualties.</b> Accounts give eight or nine deaths from the landslip accident of 24 December 1841.{{r:1,2}}</li>
<li><b>Why the atmospheric railway failed.</b> The often-repeated story that rats ate the tallow-dressed leather is unsubstantiated; accounts attribute the failure to the leather valve drying and cracking, poor sealing and high pumping costs.{{r:7}}</li>
<li><b>Maidenhead’s centring.</b> Whether Brunel deliberately left the timber centring in place as a gesture to his critics, or whether it was simply left by the contractor until the storm of 1839 destroyed it, is told differently in different accounts.{{r:4}}</li>
<li><b>Cost of the GWR.</b> The original estimate was about £2.5 million in shares plus loans; the line to Bristol is usually said to have cost more than twice as much.{{r:17}}</li>
<li><b>Opening of Paddington.</b> The new station is variously dated to January or May 1854, depending on whether the first trains or the complete station is counted.{{r:11}}</li>
</ol>

{{gallery}}
'''

# ---------- metadata ----------
meta = {
 "id": ID, "title": "Isambard Kingdom Brunel", "shortDesc": "Engineer of the Great Western Railway and broad gauge",
 "kicker": "Railway History · Great Western Railway, England and Wales",
 "blurb": "The engineer of the Great Western Railway: broad gauge, Box Tunnel, Maidenhead and Saltash bridges, Paddington and Temple Meads, and the atmospheric railway that failed.",
 "region": "United Kingdom", "era": "1806–1859", "kind": "Biography",
 "tags": ["england","wales","brunel","great western","broad gauge","box tunnel","engineer","1830s","1850s"],
 "categories": ["1806 births","1859 deaths","English railway civil engineers","People of the Victorian era","Great Western Railway people","Burials at Kensal Green Cemetery","Fellows of the Royal Society"],
 "coords": {"lat": 51.449, "lon": -2.58},
 "places": [
  {"name":"Paddington station","lat":51.5167,"lon":-0.1772,"section":"termini-and-stations"},
  {"name":"Wharncliffe Viaduct","lat":51.5082,"lon":-0.3458,"section":"wharncliffe-viaduct"},
  {"name":"Maidenhead Railway Bridge","lat":51.5211,"lon":-0.7017,"section":"maidenhead-railway-bridge"},
  {"name":"Didcot Railway Centre","lat":51.6122,"lon":-1.2458,"section":"the-broad-gauge"},
  {"name":"Swindon Works","lat":51.5632,"lon":-1.7955,"section":"locomotives-swindon-and-speed"},
  {"name":"Box Tunnel","lat":51.4213,"lon":-2.226,"section":"box-tunnel"},
  {"name":"Bristol Temple Meads","lat":51.449,"lon":-2.58,"section":"termini-and-stations"},
  {"name":"Clifton Suspension Bridge","lat":51.4549,"lon":-2.6278,"section":"ships-the-thames-tunnel-and-last-years"},
  {"name":"Chepstow Railway Bridge","lat":51.6414,"lon":-2.6672,"section":"south-wales-railway-and-chepstow-bridge"},
  {"name":"Starcross pumping house","lat":50.6278,"lon":-3.4485,"section":"south-devon-railway-and-the-atmospheric-system"},
  {"name":"Royal Albert Bridge","lat":50.4076,"lon":-4.2033,"section":"cornwall-railway-and-the-royal-albert-bridge"},
  {"name":"Thames Tunnel (Brunel Museum)","lat":51.5015,"lon":-0.0528,"section":"ships-the-thames-tunnel-and-last-years"}],
 "leadImage": {"file":"lead.svg","caption":"The broad-gauge lines engineered by Brunel in England and Wales: the Great Western main line from London to Bristol, the Bristol and Exeter, South Devon and Cornwall railways to the west, and the South Wales Railway. Schematic: drawn through approximate station coordinates.",
  "alt":"Schematic map of southern England and South Wales. A heavy line runs west from London through Reading, Swindon and Bath to Bristol, a second line continues through Exeter and Plymouth to Truro and Penzance, a third runs from Gloucester through Cardiff and Swansea to Neyland, and a short branch joins Swindon to Gloucester."},
 "related": ["great-western-railway","robert-stephenson","george-stephenson","metropolitan-railway"],
 "see_also": [
  {"id":"great-western-railway","title":"Great Western Railway","note":"the company Brunel engineered"},
  {"id":"george-stephenson","title":"George Stephenson","note":"whose standard gauge replaced the broad gauge"},
  {"id":"robert-stephenson","title":"Robert Stephenson","note":"engineer of the rival tubular bridges and of North Star"},
  {"id":"metropolitan-railway","title":"Metropolitan Railway","note":"opened in 1863 with broad-gauge GWR trains"},
  {"id":"stockton-darlington","title":"Stockton and Darlington Railway","note":"where the 4 ft 8½ in gauge began"}],
 "ambox": [],
 "infobox": {"title":"Isambard Kingdom Brunel","sub":"Civil engineer, 1806–1859",
  "rows":[["Born","9 April 1806, Portsea, Hampshire {{R}}"],["Died","15 September 1859, Westminster, aged 53 {{R}}"],["Role","Engineer to the Great Western Railway, 1833–59"],
   ["Main line","London Paddington–Bristol, about 118 miles {{S}}"],["Broad gauge","7 ft 0¼ in (2,140 mm) {{R}}"],["GWR Act","31 August 1835 {{R}}"],["Box Tunnel","3,212 yd; opened 30 June 1841 {{R}}"],
   ["Royal Albert Bridge","Opened 2 May 1859 {{R}}"],["Last broad-gauge trains","20 May 1892 {{R}}"],["#","Works"],
   ["Maidenhead span","128 ft each, rise 24 ft 3 in {{R}}"],["Chepstow span","300 ft {{R}}"],["Saltash spans","2 × 455 ft {{R}}"]]},
 "events": [
  {"date":"1806-04-09","text":"Isambard Kingdom Brunel is born at Portsea, Portsmouth."},
  {"date":"1833-03-07","text":"Brunel is appointed engineer of the Great Western Railway."},
  {"date":"1835-08-31","text":"The Great Western Railway Act receives Royal Assent."},
  {"date":"1838-06-04","text":"The Great Western Railway opens from Paddington to Maidenhead."},
  {"date":"1839-07-01","text":"Maidenhead Railway Bridge opens to traffic."},
  {"date":"1840-08-31","text":"Bristol Temple Meads and the Bristol–Bath section of the GWR open."},
  {"date":"1841-06-30","text":"Box Tunnel opens, completing the Great Western Railway from London to Bristol."},
  {"date":"1844-05-01","text":"The Bristol and Exeter Railway opens throughout to Exeter."},
  {"date":"1846-08-18","text":"The Regulating the Gauge of Railways Act sets 4 ft 8½ in as the standard for new railways."},
  {"date":"1847-09-08","text":"The first public atmospheric trains run on the South Devon Railway."},
  {"date":"1850-06-18","text":"The South Wales Railway opens from Chepstow to Swansea."},
  {"date":"1852-07-19","text":"Chepstow Railway Bridge opens, linking the South Wales Railway with England."},
  {"date":"1854-01-16","text":"The new Paddington station opens."},
  {"date":"1859-05-02","text":"Prince Albert opens the Royal Albert Bridge at Saltash."},
  {"date":"1859-09-15","text":"Isambard Kingdom Brunel dies at his home in Westminster."},
  {"date":"1892-05-20","text":"The last broad-gauge trains run on the Great Western Railway."}],
 "facts": ["Brunel's Maidenhead Railway Bridge has the flattest brick arches ever built, spanning 128 ft with a rise of only 24 ft 3 in?",
           "Box Tunnel was the longest railway tunnel in the world when it opened in 1841?",
           "the whole Great Western broad gauge between Exeter and Penzance was converted to standard gauge in a single weekend in May 1892?"],
 "footer": "Figures are tagged reported, derived, secondary or estimated."
}

refs = [
 {"n":1,"html":"Wikipedia, “Isambard Kingdom Brunel”. Type: Secondary."},
 {"n":2,"html":"Wikipedia, “Great Western Railway”. Type: Secondary."},
 {"n":3,"html":"Wikipedia, “Box Tunnel”. Type: Secondary."},
 {"n":4,"html":"Wikipedia, “Maidenhead Railway Bridge”. Type: Secondary."},
 {"n":5,"html":"Wikipedia, “Wharncliffe Viaduct”. Type: Secondary."},
 {"n":6,"html":"Wikipedia, “Chepstow Railway Bridge”. Type: Secondary."},
 {"n":7,"html":"Wikipedia, “South Devon Railway Company”. Type: Secondary."},
 {"n":8,"html":"Wikipedia, “Cornwall Railway” and “Royal Albert Bridge”. Type: Secondary."},
 {"n":9,"html":"Wikipedia, “South Wales Railway”. Type: Secondary."},
 {"n":10,"html":"Wikipedia, “Bristol and Exeter Railway”. Type: Secondary."},
 {"n":11,"html":"Wikipedia, “London Paddington station”. Type: Secondary."},
 {"n":12,"html":"Wikipedia, “Bristol Temple Meads railway station”. Type: Secondary."},
 {"n":13,"html":"Wikipedia, “Thames Tunnel”. Type: Secondary."},
 {"n":14,"html":"Wikipedia, “Clifton Suspension Bridge”. Type: Secondary."},
 {"n":15,"html":"Wikipedia, “Hungerford Bridge and Golden Jubilee Bridges”. Type: Secondary."},
 {"n":16,"html":"Wikipedia, “Swindon Works”. Type: Secondary."},
 {"n":17,"html":"Rolt, L. T. C., <i>Isambard Kingdom Brunel</i> (Longmans, 1957). Type: Secondary."},
 {"n":18,"html":"Brunel, Isambard, <i>The Life of Isambard Kingdom Brunel, Civil Engineer</i> (Longmans, Green, 1870). Type: Secondary (by his son)."},
 {"n":19,"html":"<i>Regulating the Gauge of Railways Act 1846</i> (9 &amp; 10 Vict. c. 57), and the report of the Gauge Commissioners (1846). Type: Primary."},
 {"n":20,"html":"Wikipedia, “Royal Albert Bridge”. Type: Secondary."},
]
write(ID, meta, body, tables, figures, refs, lead)
print('written', ID)
