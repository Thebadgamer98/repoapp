# ONE-SHOT (2026-12-10): first draft of the William Longespée article. After the first run content/<id>/ is
# edited by hand; re-running overwrites it, so it refuses unless REGEN=1 is set.
import os, sys, math
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content/william-longespee is the source of truth (REGEN=1 to override)")
sys.path.insert(0, '/home/user/repoapp/tools/dossiers')
from lib import *
ID = 'william-longespee'

# ---------- coordinates ----------
C = dict(
 salisbury=(51.0688,-1.7945), oldsarum=(51.0928,-1.8033), lacock=(51.4155,-2.1185), trowbridge=(51.3200,-2.2086),
 bradenstoke=(51.5136,-1.9856), chitterne=(51.2020,-1.9890), amesbury=(51.1721,-1.7829), winchester=(51.0632,-1.3081),
 southampton=(50.9040,-1.4043), portsmouth=(50.8198,-1.0880), london=(51.5072,-0.1276), dover=(51.1279,1.3134),
 eye=(52.3192,1.1470), appleby=(53.6226,-0.5460), lincoln=(53.2307,-0.5406), bouvines=(50.5767,3.1897),
 damme=(51.2500,3.2833), re=(46.2000,-1.3667), bordeaux=(44.8378,-0.5792), clarendon=(51.0780,-1.7050),
 wilton=(51.0814,-1.8606), teffont=(51.0864,-2.0054), sandwich=(51.2749,1.3380))

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*C[a], *C[b]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*6371*math.asin(math.sqrt(h))

# ---------- lead map ----------
sal = C['salisbury']
lines = [
 ([sal, C['winchester'], (51.25,-0.75), C['london']], 'sm-new', 'Salisbury towards London by Winchester'),
 ([sal, C['clarendon'], C['southampton'], C['portsmouth']], 'sm-built lead-thick', 'Salisbury to the Channel ports, Southampton and Portsmouth'),
 ([sal, C['wilton'], C['teffont']], 'sm-closed', 'Salisbury west to Teffont stone'),
 ([C['lacock'], C['trowbridge'], C['chitterne'], sal], 'sm-prop', 'Wiltshire estates linked to Salisbury'),
]
towns = [('Salisbury',*C['salisbury'],'start',True,6),('Old Sarum',*C['oldsarum'],'end',False,-10),('Lacock',*C['lacock'],'start',True),
 ('Trowbridge',*C['trowbridge'],'end',False,-2),('Bradenstoke',*C['bradenstoke'],'start',False),('Chitterne',*C['chitterne'],'end',False,2),
 ('Winchester',*C['winchester'],'start',False,-8),('Southampton',*C['southampton'],'start',True,6),('Portsmouth',*C['portsmouth'],'start',False,6),
 ('London',*C['london'],'start',True),('Amesbury',*C['amesbury'],'start',False,-4)]
lead = mkmap(lines, towns, [('sm-built lead-thick','Road and river route to the ports'),('sm-new','Route to London'),('sm-prop','Wiltshire estates'),('sm-closed','Stone from Teffont')],
  'Schematic · Longespée’s Wiltshire and the Channel ports', kw=200, kpos='tl', size=330, m=58, vs=1.5, shift=(8,46))

def fig_map(n, title, cap, lines, towns, key, note, size=330, vs=1.0, m=48, alt=''):
    s = mkmap(lines, towns, key, note, kw=200, kpos='tl', size=size, m=m, vs=vs).replace('__ALT__', alt)
    s = s.replace('class="lead-svg"', 'class="fig-map"')
    return f'<figure><figcaption><b>Figure {n}. {title}</b>{cap}</figcaption>{s}</figure>'

# ---------- tables ----------
tables = {}
tables['t1'] = tbl(['Date','Event','Place'], [
 ['c. 1167–76','Born, an illegitimate son of Henry II; mother probably Ida de Tosny.{{r:1,3}}','England or Normandy'],
 ['1188','Recognised by Henry II and granted the honour of Appleby.{{r:2,3}}','Lincolnshire'],
 ['1196 (or 1198)','Marries Ela, heiress of the earldom, and becomes Earl of Salisbury in her right.{{r:2,4}}','Wiltshire'],
 ['1199–1202','First term as sheriff of Wiltshire; later terms 1203–07 and 1213–26.{{r:2}}','Salisbury'],
 ['1202–06','Lieutenant of Gascony; then custody of Dover and the Cinque Ports (1204–06).{{r:2}}','Gascony; Dover'],
 ['1205','Takes the honour of Eye and its castle.{{r:2}}','Suffolk'],
 ['1213','Leads the fleet that destroys much of the French invasion fleet at Damme.{{r:9}}','Flanders'],
 ['27 Jul 1214','Commands the English wing at Bouvines; captured.{{r:9}}','Bouvines'],
 ['Early 1215','Exchanged for Robert of Dreux and returns to England.{{r:2,11}}','England'],
 ['1216–17','Deserts John for Louis of France, then returns to the royalists; fights at Lincoln (20 May) and Sandwich (24 Aug) in 1217.{{r:2,9}}','Lincoln; Sandwich'],
 ['28 Apr 1220','With Ela, lays foundation stones of the new cathedral at Salisbury.{{r:8}}','Salisbury'],
 ['1225','Serves in Gascony; shipwrecked off Brittany on the return and shelters on the Île de Ré.{{r:3,4}}','Atlantic coast'],
 ['7 Mar 1226','Dies at Salisbury Castle; first burial in the new cathedral.{{r:1,8}}','Salisbury'],
], left=(0,1,2))

tables['t2'] = tbl(['Holding or right','County','How acquired','Evidence and notes'], [
 ['Honour of Appleby','Lincolnshire','Grant from Henry II, 1188','Early grant to the king’s acknowledged son.{{r:2,3}}'],
 ['Earldom of Salisbury and its lands','Wiltshire and neighbouring counties','Marriage to Ela, 1196–98','A barony of 56 knights’ fees, with custody of the royal castle at Old Sarum; modest beside other earldoms.{{r:7,12}}'],
 ['Chitterne, Amesbury and the Evreux–Salisbury estates','Wiltshire','Ela’s inheritance','Bradenstoke Priory, founded by Ela’s ancestors, stayed in the family’s patronage.{{r:3,4}}'],
 ['Trowbridge (castle and lordship)','Wiltshire','Forfeited by Henry de Bohun, 1213–14','Manor restored to Bohun in 1215 but the castle kept by Salisbury, with royal demesne lands given in compensation; the rest bought by Ela in 1229.{{r:5,12}}'],
 ['Honour of Eye','Suffolk','Royal grant, c. 1205','Held under John; a castle and a large group of manors in East Anglia.{{r:2}}'],
 ['Church lands in royal hands (Ely, Canterbury)','Cambridgeshire, Kent','Royal custody, 1205 and 1212','Administered for the Crown during the dispute with Innocent III; revenues went to the king, not to Longespée’s own estate.{{r:12}}'],
 ['Castles: Old Sarum, Dover, Lincoln','Wiltshire, Kent, Lincolnshire','Office','Held as sheriff, constable or governor, not as property.{{r:2,3,7}}'],
 ['Lacock','Wiltshire','Salisbury estate','Site of the abbey founded by Ela in 1232, endowed with farmland that gave a sizeable wool income.{{r:13}}'],
], left=(0,1,2,3))

tables['t3'] = tbl(['Office','Years','Notes'], [
 ['Sheriff of Wiltshire','1199–1202, 1203–07, 1213–26','Three terms; the last for life.{{r:2,3}}'],
 ['Lieutenant of Gascony','1202–04','Diplomacy as well as command.{{r:2,12}}'],
 ['Warden of the Cinque Ports; custody of Dover','1204–06','The ports that supplied the king’s fleet.{{r:2}}'],
 ['Warden of the Welsh Marches','1208','Military command.{{r:2,3}}'],
 ['Sheriff of Cambridgeshire and Huntingdonshire','c. 1212–16','Dates differ between accounts.{{r:2,3}}'],
 ['Sheriff of Somerset, Lincolnshire, Devon','from 1217','Plus governor of Lincoln Castle.{{r:3}}'],
 ['Sheriff of Staffordshire and Shropshire','1224','Late offices under Henry III.{{r:3}}'],
], left=(0,1,2))

tables['t4'] = tbl(['Quantity','Figure','Source type'], [
 ['Knights’ fees owed by the Salisbury barony','56','Feudal returns, summarised in modern studies{{r:1,12}}'],
 ['English royal fleet, annual cost, 1212','over £3,500, perhaps a quarter of royal revenue','Exchequer accounts, modern estimate{{r:9}}'],
 ['French ships taken at Damme, 1213','about 300 captured, more than 100 burned','Chronicles; numbers uncertain{{r:9}}'],
 ['Knights killed on the allied side at Bouvines','169, with 25 barons and over 100 knights captured','Chronicles; numbers uncertain{{r:9}}'],
 ['Market of the Trowbridge manor, 1311','£2 10s a year','Extent (survey){{r:5}}'],
 ['Burgage plots at New Salisbury, c. 1225','about 7 by 3 perches each','Bishop’s grant, in VCH{{r:6}}'],
 ['Ayleswade (Harnham) bridge','built 1244','Episcopal record{{r:6}}'],
], left=(0,1,2))

tables['t5'] = tbl(['Child','Notes'], [
 ['William II Longespée (c. 1209/12–1250)','Styled earl but died before his mother; killed at Mansurah on crusade.{{r:3,4}}'],
 ['Stephen Longespée (d. 1260)','Seneschal of Gascony and Justiciar of Ireland.{{r:3}}'],
 ['Nicholas Longespée (d. 1297)','Bishop of Salisbury.{{r:3}}'],
 ['Richard Longespée','Canon of Salisbury.{{r:3}}'],
 ['Isabel (d. before 1244)','Married William de Vescy, c. 1226.{{r:3,4}}'],
 ['Ela, Ida, Mary, Pernel and others','Marriages into the Warwick, Beauchamp and Somery families.{{r:3,4}}'],
], left=(0,1))

# ---------- figures ----------
figures = {}
figures['fig1'] = bars(1, 'Years in major local offices', 'Approximate years held, from the dated terms in Table 3. Wiltshire is the sum of three terms (3 + 4 + 13).',
 [('Sheriff of Wiltshire',20,'about 20 yr'),('Sheriff of Cambs and Hunts',4,'about 4 yr'),('Warden of the Cinque Ports',2,'about 2 yr')],
 'Dates from reference 2; the range for Cambridgeshire varies by source.')
dist = [('Winchester',km('salisbury','winchester')),('Southampton',km('salisbury','southampton')),('Lacock',km('salisbury','lacock')),('Portsmouth',km('salisbury','portsmouth')),('London',km('salisbury','london')),('Dover',km('salisbury','dover'))]
figures['fig2'] = bars(2, 'Straight-line distance from Salisbury', 'Kilometres by great circle, not by road; medieval journeys were longer. Southampton and Portsmouth were the nearest ports.',
 [(n, round(d), f'{round(d)} km') for n,d in dist], 'Computed from modern coordinates.')
figures['fig3'] = cols(3, 'Years from foundation to completion', 'Salisbury Cathedral: foundation stones laid in 1220 (nave, transepts and choir done by 1258; spire by 1330).',
 [('Choir and nave',38,'38'),('Cloisters',20,'20'),('Chapter house',43,'43'),('Spire',110,'110')],
 'Years after 1220: 1258, 1240, 1263, 1330. Reference 8.')
voy_lines = [
 ([C['portsmouth'], (51.1,1.0), C['damme']], 'sm-closed', 'Fleet to Damme, 1213'),
 ([C['damme'], C['bouvines']], 'sm-prop', 'Campaign to Bouvines, 1214'),
 ([C['portsmouth'], (47.8,-4.5), C['bordeaux']], 'sm-new', 'Voyage to Gascony, 1225'),
 ([C['bordeaux'], C['re'], (47.5,-3.5), C['portsmouth']], 'sm-built lead-thick', 'Return, shipwreck and refuge on the Île de Ré'),
]
voy_towns = [('Portsmouth',*C['portsmouth'],'start',True),('Damme',*C['damme'],'end',False,-6),('Bouvines',*C['bouvines'],'end',False,12),
  ('Île de Ré',*C['re'],'start',True),('Bordeaux',*C['bordeaux'],'start',True,8),('Salisbury',*C['salisbury'],'end',True,-8)]
figures['map2'] = fig_map(4, 'Voyages and campaigns', 'Schematic routes of the 1213 Flanders fleet, the Bouvines campaign (1214) and the 1225 Gascony voyage with its shipwreck.',
 voy_lines, voy_towns, [('sm-closed','Damme, 1213'),('sm-prop','Bouvines, 1214'),('sm-new','To Gascony, 1225'),('sm-built lead-thick','Return, 1225–26')],
 'Schematic · sea lanes approximate', size=330, vs=1.05, m=38, alt='Schematic map of the Channel and Bay of Biscay with routes from Portsmouth to Damme and Bouvines in Flanders, and from Portsmouth to Bordeaux, returning by the Île de Ré.')

# ---------- body ----------
body = '''<p><b>William Longespée</b> (also Longespee; Latin <i>de Longa Spatha</i>, “Long Sword”), 3rd Earl of Salisbury (born between about 1167 and the mid-1170s; died 7 March 1226) was an Anglo-Norman magnate and soldier, an illegitimate son of Henry II and half-brother of Richard I and John.{{r:1,3}} He became an earl through marriage to the heiress Ela of Salisbury, and for thirty years he was among the few great men whom John could trust.{{r:1,2,4}}</p>
<p>His career is usually told through battles: the destruction of the French fleet at Damme in 1213, the capture at Bouvines in 1214, the brief desertion to Louis of France, and the relief of Lincoln in 1217.{{r:2,9}} It is also a story of land, office and money. The earldom brought a barony of 56 knights’ fees centred on Wiltshire, to which the Crown added castles, sheriffdoms, escheated lordships and the custody of vacant church estates, and a good part of his time went to getting men, horses and ships across the Channel.{{r:1,7,12}}</p>
<p>Together with Ela he laid foundation stones of the new Salisbury Cathedral on 28 April 1220, and the town that grew beside it replaced Old Sarum as the centre of the county.{{r:8}} His tomb, the first burial in the new church, is among the earliest surviving knightly effigies in England.{{r:8}}</p>
{{table:t1}}

<h2>Early life and parentage</h2>
{{image:arms}}
<p>The year of his birth is uncertain: scholars have placed it between about 1167 and the mid-1170s, and an early date is supported by the fact that Henry II acknowledged him and granted him the honour of Appleby in Lincolnshire in 1188.{{r:2,3}} For a long time his mother was thought to be Rosamund Clifford; a charter of William’s own that names “Countess Ida, my mother” points instead to Ida de Tosny, who married Roger Bigod, 2nd Earl of Norfolk, in 1181.{{r:2,3}} The arms on his tomb, <i>azure, six lions rampant or</i>, derive from the enamel monument of his grandfather Geoffrey of Anjou at Le Mans.{{r:3}}</p>

<h2>Marriage and the earldom</h2>
<p>Ela was the only child of William FitzPatrick, 2nd Earl of Salisbury, who died in 1196. She was a royal ward, and Richard I arranged her marriage to his half-brother in 1196; some accounts place it in 1198.{{r:2,4}} Ela, born at Amesbury about 1187, was roughly thirteen years younger than William, and the title passed to him by right of marriage (<i>jure uxoris</i>), while Ela remained countess in her own right.{{r:4}}</p>

<h2>Service under Richard and John</h2>
<p>Charter witness lists show William at Richard’s court and in Normandy in the 1190s. Under John he held a succession of commands: lieutenant of Gascony from 1202, custody of Dover and the Cinque Ports from 1204, the honour of Eye from 1205 and wardenship of the Welsh Marches in 1208, and in 1209 he travelled to Germany to win support for his nephew, Otto IV.{{r:2,3,10}} He witnessed at least 33 of John’s charters, including grants to Reading, St Albans and Crowland and to the men of La Réole and Oléron.{{r:10}}</p>

<h2>Damme, Bouvines and captivity</h2>
{{image:damme}}
<p>In May 1213 an English fleet under Longespée came upon the French invasion fleet anchored at Damme, the port of Bruges. The French crews were ashore; about 300 ships were taken and more than a hundred burned, ending the threat of invasion that year.{{r:9}} A year later he commanded the English wing at the Battle of Bouvines on 27 July 1214. The allied army, defeated, broke up, and Longespée was unhorsed and taken by Philip of Dreux, Bishop of Beauvais.{{r:9}}</p>
{{image:capture}}
<p>He was held for about a year, and was exchanged in early 1215 for Robert of Dreux, who had been captured at Nantes.{{r:2,11}} No cash ransom figure is known: he was freed by exchange rather than bought out for coin.{{r:11}}</p>

<h2>Magna Carta and the civil war</h2>
<p>Back in England by the spring of 1215 he inspected royal castles and fought rebels in the south-west, and in August 1215 John gave him royal demesne lands as compensation for losing the manor of Trowbridge.{{r:2,12}} When Louis of France landed in May 1216, Longespée went over to the rebels; John ordered his lands seized in August.{{r:2,12}} By March 1217, after John’s death in October 1216 and the reissue of Magna Carta in the name of Henry III, he had returned to the royalists, and with William Marshal he relieved Lincoln on 20 May 1217, fought at the sea battle off Sandwich on 24 August, and witnessed the Treaty of Lambeth in September.{{r:2,9}} He was rewarded with the sheriffdoms of Lincolnshire, Somerset and Devon and the governorship of Lincoln Castle.{{r:3}}</p>

<h2>Loyalty to Henry III and Gascony</h2>
<p>During the minority of Henry III he sat among the regents’ council and served against the Welsh in 1223.{{r:2}} In 1224 he added the sheriffdoms of Staffordshire and Shropshire to his list of offices.{{r:3}} In 1225 he went to Gascony with the force sent to defend the remaining continental possessions, a mission financed by a new tax grant in return for the reissue of Magna Carta.{{r:3}}</p>

<h2>Shipwreck and death</h2>
<p>On the voyage home in 1225 his ship was driven onto the coast of Brittany and nearly lost; reports that he had drowned reached England, and he is said to have sheltered for some months at a monastery on the Île de Ré before returning.{{r:3,4}} He reached Salisbury early in 1226 and died at Salisbury Castle on 7 March, only days after arriving.{{r:1,4}} The chronicle story, told by Matthew Paris, that Hubert de Burgh had him poisoned is, in the words of his ODNB biographer, “undoubtedly false”.{{r:1,3}}</p>
{{image:tomb}}

<h2>Holdings and fiefs</h2>
<p>The core of his wealth lay in Wiltshire. The earldom brought the lordship of Salisbury and the royal castle at Old Sarum, with further estates beyond the county; modern accounts put the barony at 56 knights’ fees, which makes it modest in comparison with the greater English earldoms.{{r:7,12}} Ela’s inheritance also carried estates around Amesbury, Chitterne and Lacock and the patronage of Bradenstoke Priory, which the family’s ancestors had founded.{{r:3,4}} Trowbridge was added in 1213–14, when its lord Henry de Bohun joined the rebels, and Longespée kept the castle after the manor itself was restored to Bohun’s heirs in 1215.{{r:5,12}}</p>
{{image:oldsarum}}
{{table:t2}}
<p>Outside Wiltshire he held the honour of Appleby in Lincolnshire from 1188 and the honour of Eye in Suffolk from about 1205.{{r:2,3}} Several of his other responsibilities, notably the custody of the vacant sees of Ely and Canterbury, were royal agencies. They made him an administrator of other people’s revenue and added to his influence, but they did not make the income his own.{{r:12}}</p>

<h2>Grants and honours</h2>
<p>Most of his offices are listed in Table 3. The most lasting was the shrievalty of Wiltshire, held for about twenty years in three terms and for life from 1213; it let him control the county farm, the hundreds and the main castles of the shire, and he and his family probably enjoyed continuous custody of Old Sarum.{{r:2,7}} The Crown also paid him in gifts of wine and a regular pension, and from Henry III he received further lands in return for supporting the regency.{{r:12}}</p>
{{table:t3}}
{{figure:fig1}}

<h2>Income and expenses</h2>
<p>No complete account of his income survives. What can be said rests on three kinds of evidence: the feudal returns, which give the number of knights’ fees; the pipe rolls and fine rolls, which record debts and payments to the Crown; and the chronicles, which describe the expenses of war.{{r:1,11,12}} Revenue came from the rents and demesne farming of his manors, the profits of the shrievalty, fees from the courts, and the revenues of the lands he administered for the king.{{r:7,12}}</p>
<p>His main expense was war. Equipping a retinue for Damme, Bouvines and Gascony, and the costs of the royal navy, were large in comparison with his estates: in 1212 the royal fleet alone cost over £3,500 a year, perhaps a quarter of the king’s revenue.{{r:9}} The captivity after Bouvines probably cost him less than it might have, because he was exchanged for a prisoner rather than ransomed for coin.{{r:2,11}} His pious foundations, the cathedral stones of 1220 and the later Lacock Abbey, were completed by Ela, whose gifts of farmland to Lacock gave it a sizeable income from wool.{{r:8,13}}</p>
{{table:t4}}
<p>After his death Ela held the earldom and served as sheriff of Wiltshire for two years.{{r:4}} The scale of the sums is shown by comparison with later manors: the Trowbridge market, for instance, was valued at only £2 10s a year in 1311.{{r:5}}</p>

<h2>Economy and transport</h2>
{{image:aerial}}
<p>The Wiltshire downland was sheep country, and wool was the staple of the county’s trade. Lacock’s abbey estates later produced a sizeable wool income, and in the later thirteenth century Salisbury merchants exported wool through Southampton and Lymington.{{r:6,13}} Cloth-making followed, with weavers, fullers and dyers in the new city and fulling and weaving at Trowbridge by the later Middle Ages.{{r:5,6}}</p>
<p>Old Sarum stood where Roman roads met, but the hill site was cramped, short of water and dominated by the castle. The cathedral chapter complained in 1218 that water was costly and sometimes withheld by the castellans, that there was too little housing, and that the soldiers restricted access to the precinct; the papal legate Gualo investigated and the move to the valley was approved.{{r:8}} Bishop Richard Poore laid out the new city on his own land at Myrifield, near the confluence of the Nadder and the Avon, and the foundation stones were laid on 28 April 1220, two of them by Longespée and his countess.{{r:6,8}}</p>
{{image:newsarum}}
<p>The streets of the new town were laid out in a grid of rectangular “chequers”, which survive today, and by 1225 the bishop’s free tenants held plots of about 7 by 3 perches for a money rent.{{r:6}} A royal charter followed in 1227, and markets have been held since.{{r:6,8}} The city sat on the route from Southampton towards Bristol, and overseas trade passed through Southampton; Ayleswade Bridge at Harnham, built in 1244, drew southern traffic to the new city and away from Wilton.{{r:6}} The cathedral’s freestone came from the Teffont Evias quarry.{{r:8}} Wilton and Old Salisbury complained in 1240, 1275 and 1281 that the new markets were taking their trade.{{r:6}}</p>
{{image:harnham}}
{{figure:fig2}}
<p>For longer journeys he depended on the sea. In 1213 the fleet crossed to Flanders; in 1214 the English force went to Flanders again and the campaign ended at Bouvines; in 1225 he sailed to Gascony and, on the return, was wrecked off Brittany.{{r:2,3,9}} Bordeaux, the Île de Ré and the south-coast ports bound his world together, and the Crown relied on ports such as Portsmouth and Southampton for ships, men and money.{{r:2,9}}</p>
{{figure:map2}}

<h2>Cathedral foundation and the new city</h2>
{{image:poore}}
<p>By 1258 the nave, transepts and choir of the cathedral were complete; the cloisters followed in 1240, the chapter house in 1263 and the tower and spire by about 1330.{{r:8}} Construction was paid for by donations, chiefly the fixed annual sums asked of canons and vicars in south-east England, and the church was built in only 38 years, which explains its unusual stylistic unity.{{r:8}}</p>
{{figure:fig3}}

<h2>Family and succession</h2>
{{image:lacock}}
<p>William and Ela had at least eight children, and perhaps nine or more. Their eldest son, William II Longespée, never held the earldom because he died in 1250 at Mansurah, before his mother; Ela kept the title for the rest of her life, was sheriff of Wiltshire for two years after William’s death, and refused to remarry.{{r:3,4}} She founded Lacock Abbey in 1232, laying its first stone on 16 April, entered it in 1238 and became abbess in 1240.{{r:4,13}} Her granddaughter Margaret Longespée married Henry de Lacy, Earl of Lincoln, so that the Salisbury inheritance passed to the Lacys; Trowbridge descended the same way.{{r:4,5}}</p>
{{table:t5}}

<h2>Legacy and tomb</h2>
{{image:nave}}
<p>The tomb of William Longespée, with its effigy in a mail coat and shield bearing the six lions, is in the nave of Salisbury Cathedral. He was the first person buried in the new church.{{r:8}} When the tomb was opened in 1791 the remains of a rat were found inside it; popular accounts place the animal in the skull, and the find was later retold as evidence of the poison story that historians reject.{{r:3,14}} A terracotta statue of 1756 stands in the Great Hall of Lacock Abbey, and Thomas Leland’s novel <i>Longsword</i> (1762) and the play <i>The Countess of Salisbury</i> (1767) kept his name before the public.{{r:3}} Cornelia Funke’s <i>Ghost Knight</i> (2012) revived him for younger readers.{{r:2}}</p>

<h2>Disputed points</h2>
<ol>
<li><b>Birth.</b> Estimates run from before 1167 to the mid-1170s; the older date fits the 1188 grant, while Ela’s birth in about 1187 and the statement that he was about thirteen years her senior support a date in the mid-1170s.{{r:2,4}}</li>
<li><b>Marriage.</b> 1196 is more usual, but some accounts give 1198.{{r:2,4}}</li>
<li><b>Mother.</b> Rosamund Clifford is a legend; the charter evidence points to Ida de Tosny.{{r:3}}</li>
<li><b>Trowbridge.</b> Sources give 1213 or 1214 for the annexation of the lordship.{{r:5,12}}</li>
<li><b>Offices.</b> Dates for the Cinque Ports, Dover and the Cambridgeshire shrievalty differ between accounts, and some lists add titles such as Marshal of England that other accounts do not.{{r:2,12}}</li>
<li><b>Honour of Eye.</b> Accounts date the grant to 1205 or to about 1210.{{r:2,3}}</li>
<li><b>Poison.</b> The accusation against Hubert de Burgh comes from Matthew Paris and is rejected by modern historians.{{r:1}}</li>
</ol>

{{gallery}}
'''

# ---------- metadata ----------
meta = {
 "id": ID, "title": "William Longespée, 3rd Earl of Salisbury", "shortDesc": "Earl of Salisbury, half-brother of King John",
 "kicker": "Medieval England · Salisbury, Wiltshire, Channel and Gascony",
 "blurb": "Illegitimate son of Henry II and Earl of Salisbury by marriage, seen through the land he held, the offices he farmed, the sums he spent and the roads, bridges and sea lanes he used.",
 "region": "United Kingdom", "era": "c. 1170–1226", "kind": "Biography",
 "tags": ["england","wiltshire","salisbury","longespee","medieval","earl","king john","bouvines","gascony","1220s"],
 "categories": ["1226 deaths","12th-century English nobility","13th-century English nobility","Earls of Salisbury","High sheriffs of Wiltshire","Illegitimate children of Henry II of England","Burials at Salisbury Cathedral","People of the Anglo-French War (1213–1214)","Medieval English landowners"],
 "coords": {"lat": 51.0688, "lon": -1.7945},
 "places": [
  {"name":"Salisbury","lat":51.0688,"lon":-1.7945,"section":"cathedral-foundation-and-the-new-city"},
  {"name":"Old Sarum","lat":51.0928,"lon":-1.8033,"section":"holdings-and-fiefs"},
  {"name":"Lacock Abbey","lat":51.4155,"lon":-2.1185,"section":"family-and-succession"},
  {"name":"Trowbridge Castle site","lat":51.3200,"lon":-2.2086,"section":"holdings-and-fiefs"},
  {"name":"Bradenstoke Priory","lat":51.5136,"lon":-1.9856,"section":"holdings-and-fiefs"},
  {"name":"Chitterne","lat":51.2020,"lon":-1.9890,"section":"holdings-and-fiefs"},
  {"name":"Amesbury","lat":51.1721,"lon":-1.7829,"section":"marriage-and-the-earldom"},
  {"name":"Southampton","lat":50.9040,"lon":-1.4043,"section":"economy-and-transport"},
  {"name":"Portsmouth","lat":50.8198,"lon":-1.0880,"section":"economy-and-transport"},
  {"name":"Ayleswade (Harnham) Bridge","lat":51.0585,"lon":-1.8000,"section":"economy-and-transport"},
  {"name":"Teffont Evias quarry area","lat":51.0864,"lon":-2.0054,"section":"economy-and-transport"},
  {"name":"Honour of Eye","lat":52.3192,"lon":1.1470,"section":"holdings-and-fiefs"},
  {"name":"Appleby, Lincolnshire","lat":53.6226,"lon":-0.5460,"section":"holdings-and-fiefs"},
  {"name":"Lincoln","lat":53.2307,"lon":-0.5406,"section":"magna-carta-and-the-civil-war"},
  {"name":"Damme","lat":51.2500,"lon":3.2833,"section":"damme-bouvines-and-captivity"},
  {"name":"Bouvines","lat":50.5767,"lon":3.1897,"section":"damme-bouvines-and-captivity"},
  {"name":"Île de Ré","lat":46.2000,"lon":-1.3667,"section":"shipwreck-and-death"},
  {"name":"Bordeaux","lat":44.8378,"lon":-0.5792,"section":"loyalty-to-henry-iii-and-gascony"}],
 "leadImage": {"file":"lead.svg","caption":"Longespée’s Wiltshire estates and the road to the Channel ports: the Salisbury–Southampton–Portsmouth route, the route to London by Winchester, and the Wiltshire estates around Lacock, Trowbridge and Chitterne. Schematic: drawn through approximate coordinates.",
  "alt":"Schematic map of southern England. Salisbury lies at the centre; a heavy line runs south-east through Clarendon to Southampton and Portsmouth, another runs north-east through Winchester to London, and a third links Lacock, Trowbridge and Chitterne in Wiltshire to Salisbury."},
 "related": ["great-western-railway"],
 "see_also": [{"id":"great-western-railway","title":"Great Western Railway","note":"the later railway through Wiltshire"}],
 "ambox": [],
 "infobox": {"title":"William Longespée","sub":"3rd Earl of Salisbury, c. 1170–1226",
  "rows":[["Born","between c. 1167 and the mid-1170s"],["Died","7 March 1226, Salisbury Castle"],["Parents","Henry II; Ida de Tosny (probably)"],["Spouse","Ela of Salisbury (m. 1196 or 1198)"],
   ["Earldom","Salisbury, by right of his wife; 56 knights’ fees"],["Burial","Salisbury Cathedral, nave"],["#","Campaigns"],["Damme","30–31 May 1213"],["Bouvines","27 July 1214; captured"],["Lincoln","20 May 1217"]]},
 "events": [
  {"date":"1188-01-01","text":"Henry II acknowledges William Longespée and grants him the honour of Appleby."},
  {"date":"1196-01-01","text":"William Longespée marries Ela of Salisbury and becomes Earl of Salisbury."},
  {"date":"1213-05-30","text":"An English fleet under Longespée destroys much of the French invasion fleet at Damme."},
  {"date":"1214-07-27","text":"Longespée is captured at the Battle of Bouvines."},
  {"date":"1217-05-20","text":"Longespée helps relieve Lincoln in the Battle of Lincoln."},
  {"date":"1220-04-28","text":"William and Ela, Earl and Countess of Salisbury, lay foundation stones of the new Salisbury Cathedral."},
  {"date":"1226-03-07","text":"William Longespée dies at Salisbury Castle."}],
 "facts": ["William Longespée, an illegitimate son of Henry II, laid a foundation stone of Salisbury Cathedral in 1220 and was the first person buried in it?",
           "a rat's remains were found in the tomb of William Longespée when it was opened in 1791?"],
 "footer": "Medieval figures are approximate; where accounts differ, ranges are given."
}

refs = [
 {"n":1,"html":"Strickland, M., “Longespée [Lungespée], William, third earl of Salisbury”, <i>Oxford Dictionary of National Biography</i> (doi:10.1093/ref:odnb/16983). Type: Secondary."},
 {"n":2,"html":"<i>Encyclopaedia Britannica</i>, “William Longsword, 3rd earl of Salisbury”. Type: Secondary."},
 {"n":3,"html":"Wikipedia, “William Longespée, 3rd Earl of Salisbury”. Type: Secondary."},
 {"n":4,"html":"Wikipedia, “Ela of Salisbury, 3rd Countess of Salisbury”. Type: Secondary."},
 {"n":5,"html":"<i>Victoria County History: Wiltshire</i>, vol. 8, “Parishes: Trowbridge”. Type: Secondary."},
 {"n":6,"html":"<i>Victoria County History: Wiltshire</i>, vol. 6, “New Salisbury: Introduction” and “Salisbury: Economic history to 1612”. Type: Secondary."},
 {"n":7,"html":"<i>Victoria County History: Wiltshire</i>, vol. 6, “Old Salisbury: The castle”. Type: Secondary."},
 {"n":8,"html":"Wikipedia, “Salisbury Cathedral”, “Old Sarum” and “Salisbury”. Type: Secondary."},
 {"n":9,"html":"Wikipedia, “Battle of Damme”, “Battle of Bouvines” and “Battle of Lincoln (1217)”. Type: Secondary."},
 {"n":10,"html":"Magna Carta Project (University of East Anglia), “William Longuespée, earl of Salisbury (c. 1167–1226)”. Type: Secondary."},
 {"n":11,"html":"Fine Rolls of Henry III project, “Fine of the Month, January 2009”. Type: Secondary, citing the Pipe Rolls."},
 {"n":12,"html":"Lloyd, S., “William Longespee II: the making of an English crusading hero”, <i>Nottingham Medieval Studies</i> 35 (1991); Carpenter, D., <i>The Minority of Henry III</i> (1990). Type: Secondary."},
 {"n":13,"html":"Wikipedia, “Lacock Abbey”. Type: Secondary."},
 {"n":14,"html":"The Salisbury Museum collections, photograph of the tomb remains (object SBYWM:2009R.11.173). Type: Secondary."},
]
write(ID, meta, body, tables, figures, refs, lead)
print('written', ID)
