# ONE-SHOT (2026-12-14): first draft of the alternate-history Roman railways article.
# After the first run content/roman-railways/ is edited by hand; re-running overwrites it, so it refuses unless REGEN=1.
import os, sys, math
if os.environ.get("REGEN") != "1":
    sys.exit("refusing to run: content/roman-railways is the source of truth (REGEN=1 to override)")
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / 'tools' / 'dossiers'))
import lib
lib.ROOT = REPO
from lib import tbl, bars, cols, esc
ID = 'roman-railways'

# ---------------------------------------------------------------- real coordinates (Barrington Atlas / Pleiades, rounded)
C = dict(
 portus_tr=(41.7789, 12.2661), portus_cl=(41.7825, 12.2550), salinae=(41.8050, 12.2850), galeria=(41.8167, 12.3450),
 magliana=(41.8389, 12.4111), transtib=(41.8830, 12.4700), emporium=(41.8783, 12.4750),
 ostia=(41.7558, 12.2917), acilia=(41.7847, 12.3536), vicus=(41.8550, 12.4730), pOstiensis=(41.8764, 12.4811),
 barco=(41.9514, 12.7319), lucano=(41.9539, 12.7625), settec=(41.9330, 12.6250), mammolo=(41.9211, 12.5667),
 maggiore=(41.8914, 12.5153), colosseum=(41.8902, 12.4922),
 capena=(41.8842, 12.4908), bovillae=(41.7667, 12.6083), lanuvium=(41.6744, 12.6975), trestab=(41.5889, 12.8306),
 forumappii=(41.4883, 12.9789), tarracina=(41.2903, 13.2489), fundi=(41.3583, 13.4283), minturnae=(41.2422, 13.7689), capua=(41.0844, 14.2500),
 milvius=(41.9356, 12.4669), fidenae=(41.9792, 12.5111), feroniae=(42.1294, 12.5950), ocriculum=(42.4125, 12.4733), narnia=(42.5183, 12.5150),
 tibur=(41.9631, 12.7978), puteoli=(40.8258, 14.1203), centum=(42.0928, 11.7897), testaccio=(41.8759, 12.4757), marmorata=(41.8814, 12.4775),
 forum=(41.8925, 12.4853), antium=(41.4483, 12.6283), aricia=(41.7214, 12.6719))

coast = [(42.09,11.79),(41.93,12.10),(41.78,12.23),(41.60,12.45),(41.45,12.63),(41.40,12.85),(41.29,13.24),(41.25,13.58),(41.22,13.80),(41.06,13.95),(40.92,14.05),(40.83,14.10)]
tiber = [(42.52,12.43),(42.42,12.46),(42.30,12.45),(42.15,12.52),(41.98,12.50),(41.935,12.465),(41.90,12.47),(41.875,12.478),(41.845,12.455),(41.80,12.34),(41.75,12.27),(41.73,12.23)]
anio = [(41.97,12.80),(41.95,12.76),(41.93,12.66),(41.92,12.57),(41.975,12.505)]
tiber_rome = [(41.905,12.462),(41.898,12.468),(41.888,12.479),(41.874,12.479),(41.860,12.468),(41.846,12.452),(41.835,12.425),(41.828,12.40)]

def mkmap(lines, towns, key, note, labels=(), under=(), sea=None, size=330, shift=(0,0), kw=190, kpos='bl', m=38, vs=1.0, cls='lead-svg', ext=None):
    allp = [p for l in lines for p in l[0]] + [(t[1], t[2]) for t in towns]
    la0 = min(p[0] for p in allp); la1 = max(p[0] for p in allp)
    lo0 = min(p[1] for p in allp); lo1 = max(p[1] for p in allp)
    cl = math.cos(math.radians((la0 + la1) / 2))
    w = (lo1 - lo0) * cl or 1e-6; h = (la1 - la0) or 1e-6
    sc = (size - 2 * m) / max(w, h)
    ox = (size - w * sc) / 2 + shift[0]; oy = (size - h * sc) / 2 - 12 + shift[1]
    def P(la, lo): return (ox + (lo - lo0) * cl * sc, oy + (la1 - la) * vs * sc)
    s = f'<svg class="{cls}" viewBox="0 0 {size} {size}" role="img" style="overflow:hidden" aria-label="__ALT__"><rect width="{size}" height="{size}" fill="var(--land)" stroke="var(--rule)"/>'
    if sea:
        pts = [P(*p) for p in sea]
        poly = ' '.join('%.1f,%.1f' % p for p in pts) + f' {pts[-1][0]:.1f},{size} 0,{size} 0,{pts[0][1]:.1f}'
        s += f'<polygon points="{poly}" class="sm-water"/>'
    for pts, c, title in under:
        pp = ' '.join('%.1f,%.1f' % P(*p) for p in pts)
        s += f'<polyline points="{pp}" class="{c}"><title>{esc(title)}</title></polyline>'
    for t, la, lo, it in labels:
        x, y = P(la, lo)
        s += f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" class="sm-sub"{" font-style=\"italic\"" if it else ""}>{esc(t)}</text>'
    for pts, c, title in lines:
        pp = ' '.join('%.1f,%.1f' % P(*p) for p in pts)
        s += f'<polyline points="{pp}" class="{c}"><title>{esc(title)}</title></polyline>'
    for tw in towns:
        name, la, lo, anc, bold = tw[:5]
        ddy = tw[5] if len(tw) > 5 else 0
        x, y = P(la, lo)
        dx = 7 if anc == 'start' else -7
        s += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" class="sm-town"/>'
              f'<text x="{x+dx:.1f}" y="{y+4+ddy:.1f}" text-anchor="{anc}" class="sm-name"{" style=\"font-weight:700\"" if bold else ""}>{esc(name)}</text>')
    kh = 20 * len(key) + 6
    ky = size - kh - 14 if kpos == 'bl' else 10
    if key: s += f'<g transform="translate(10,{ky})"><rect x="-4" y="-4" width="{kw}" height="{kh}" fill="var(--panel)" stroke="var(--rule)" opacity=".92"/>'
    for i, (c, lab) in enumerate(key if key else []):
        s += f'<line x1="0" x2="22" y1="{i*20+8}" y2="{i*20+8}" class="{c}"/><text x="28" y="{i*20+12}" class="sm-key">{esc(lab)}</text>'
 
    if key: s += '</g>'
    s += f'<text x="{size-8}" y="{size-5}" text-anchor="end" class="sm-sub">{esc(note)}</text></svg>'
    return s

RIV = 'sm-river'
R1, R2, R3, R4, R5 = 'sm-built lead-thick c1', 'sm-built c2', 'sm-built lead-thick c3', 'sm-built lead-thick c4', 'sm-built c5'
routes = {
 1: ('Via Ferrea Portuensis', [C['portus_tr'], C['portus_cl'], C['salinae'], C['galeria'], C['magliana'], C['transtib'], C['emporium']], R1),
 2: ('Via Ferrea Ostiensis', [C['ostia'], C['acilia'], C['vicus'], C['pOstiensis']], R2),
 3: ('Via Ferrea Tiburtina', [C['barco'], C['lucano'], C['settec'], C['mammolo'], C['maggiore'], C['colosseum']], R3),
 4: ('Via Ferrea Appia-Pomptina', [C['capena'], C['bovillae'], C['lanuvium'], C['trestab'], C['forumappii'], C['tarracina'], C['fundi'], C['minturnae'], C['capua']], R4),
 5: ('Via Ferrea Tiberina-Flaminia', [C['milvius'], C['fidenae'], C['feroniae'], C['ocriculum'], C['narnia']], R5),
}
rlines = [(pts, cls, name) for _, (name, pts, cls) in routes.items()]
rkey = [(R1, 'Portuensis, AD 52'), (R2, 'Ostiensis, c. AD 95'), (R3, 'Tiburtina, AD 75'), (R4, 'Appia-Pomptina, AD 109–116'), (R5, 'Tiberina-Flaminia, AD 145')]
rtowns = [('Rome', *C['forum'], 'end', True, -10), ('Portus', *C['portus_tr'], 'start', True, 14),
 ('Tibur', *C['barco'], 'start', True, -2), ('Tarracina', *C['tarracina'], 'end', True, 10), ('Capua', *C['capua'], 'end', True, 8),
 ('Narnia', *C['narnia'], 'start', True, 0), ('Minturnae', *C['minturnae'], 'end', False, 10)]
rlabels = [('Tyrrhenian Sea', 41.30, 12.50, True), ('Alban Hills', 41.80, 12.88, True), ('Pontine Marshes', 41.50, 13.30, True)]
rund = [(tiber, RIV, 'Tiber'), (anio, RIV, 'Anio')]
lead = mkmap(rlines, rtowns, [], 'Schematic · imagined network, real geography', labels=rlabels, under=rund, sea=coast, size=330, m=34, vs=1.0, shift=(0,6))
legend = '<div class="legend">' + ''.join(f'<span><svg viewBox="0 0 26 8" style="width:26px;height:8px;display:inline-block;vertical-align:middle;overflow:visible"><line x1="0" x2="26" y1="4" y2="4" class="{c}"/></svg> {esc(l)}</span>' for c, l in rkey) + '</div>'
fig1 = ('<figure><figcaption><b>Figure 1. The imagined Latium network, AD 52–145</b>Five lines radiate from Rome over real Roman roads and rivers. The red Portuensis line is the first, and the long southern line to Capua leaves the Via Appia to contour round the Alban Hills. Routes follow the waypoints of the narrative {{F}}; towns, rivers and coast are real {{R}}. Schematic.</figcaption>'
        + legend + lead.replace('class="lead-svg"', 'class="fig-map"') + '</figure>')

# ---- Rome terminals
rome_lines = [
 ([(41.8600,12.4330), (41.8700,12.4560), C['transtib']], R1, 'Portuensis, last miles'),
 ([C['transtib'], C['emporium']], 'sm-new', 'Bridge spur to the Emporium'),
 ([C['vicus'], C['pOstiensis']], R2, 'Ostiensis'),
 ([C['maggiore'], C['colosseum']], R3, 'Tiburtina construction spur'),
  ([C['capena'], (41.8750,12.5020), (41.8640,12.5180)], R4, 'Appia-Pomptina departure'),
]
rome_towns = [('Transtiberim yard', *C['transtib'], 'end', True, -8), ('Emporium, Monte Testaccio', *C['emporium'], 'start', True, 16),
 ('Porta Ostiensis', *C['pOstiensis'], 'start', False, 12), ('Colosseum', *C['colosseum'], 'end', True, -8), ('Porta Maggiore', *C['maggiore'], 'end', False, 16),
 ('Porta Capena', *C['capena'], 'start', False, 2)]
rome_key = [(R1, 'Portuensis'), ('sm-new', 'Emporium bridge spur'), (R3, 'Tiburtina spur'), (R2, 'Ostiensis')]
rome_map = mkmap(rome_lines, rome_towns, rome_key, 'Schematic · alignments imagined', under=[(tiber_rome, RIV, 'Tiber')],
                 labels=[('Tiber', 41.866, 12.4655, True), ('to Portus', 41.861, 12.4380, True)], size=330, m=44, vs=1.0, kw=170, kpos='bl', shift=(-8,-24))
fig2 = ('<figure><figcaption><b>Figure 5. Rome’s rail termini</b>The Portuensis ends on the right bank at Transtiberim and a bridge spur reaches the Emporium warehouses; the Ostiensis and Tiburtina lines end at the south and east gates. Real sites {{R}}, imagined track {{F}}. Schematic.</figcaption>'
        + rome_map.replace('class="lead-svg"', 'class="fig-map"').replace('__ALT__', 'Schematic map of Rome. A red line runs from Magliana along the right bank of the Tiber to the Transtiberim yard, with a short bridge spur across the river to the Emporium. A line from Vicus Alexandri reaches Porta Ostiensis and Monte Testaccio. A line from Porta Maggiore reaches the Colosseum. Lines to Porta Capena and Pons Milvius leave to the south-east and north.') + '</figure>')
lead_alt = ('Schematic map of central Italy from Narnia to Capua. A red line runs from Portus on the coast to Rome. A second line runs from Ostia to Rome, a third from the Tivoli quarries to Rome, '
            'a long line runs from Rome round the Alban Hills and the Pontine Marshes to Tarracina and Capua, and a fifth runs north along the Tiber to Narnia.')
fig1 = fig1.replace('__ALT__', lead_alt)
lead = lead.replace('__ALT__', lead_alt)

# ---- Fig 3: track cross-sections
def panel(y0, title, sub, kind):
    s = f'<text x="8" y="{y0+12}" class="t-disp" style="font-size:13px">{title}</text><text x="8" y="{y0+27}" class="t-soft">{sub}</text>'
    ty = y0 + 100  # top of track bed
    s += f'<rect x="20" y="{ty+18}" width="320" height="10" fill="var(--rule)"/>'
    if kind == 'a':
        s += f'<rect x="60" y="{ty}" width="240" height="18" fill="var(--s2)" opacity=".55"/>'
        for gx in (100, 260):
            s += f'<polygon points="{gx-9},{ty} {gx+9},{ty} {gx},{ty+10}" fill="var(--ink)"/>'
            s += f'<rect x="{gx-6}" y="{ty-30}" width="12" height="30" fill="var(--s1)" stroke="var(--ink)" stroke-width=".6"/>'
        s += f'<line x1="100" x2="260" y1="{ty-38}" y2="{ty-38}" stroke="var(--ink2)" stroke-width="1"/><text x="180" y="{ty-42}" text-anchor="middle" class="t-soft">1.57–1.67 m</text>'
        s += f'<text x="180" y="{ty+44}" text-anchor="middle" class="t-soft" style="fill:var(--ink)">dressed limestone, grooved</text>'
    else:
        for gx in (100, 260):
            s += f'<rect x="{gx-14}" y="{ty+4}" width="28" height="14" fill="var(--s2)" opacity=".7"/>'  # timber rail
            s += f'<rect x="{gx-14}" y="{ty}" width="28" height="4" fill="var(--ink2)"/>'  # iron strap
            if kind == 'c':
                s += f'<polygon points="{gx+14},{ty} {gx+14},{ty-8} {gx+10},{ty-8} {gx+10},{ty-4} {gx-14},{ty-4} {gx-14},{ty}" fill="var(--ink)" opacity=".0"/>'
                lx = gx - 14 if gx == 100 else gx + 14
                s += f'<rect x="{(gx+10) if gx==100 else (gx-14)}" y="{ty-10}" width="4" height="10" fill="var(--hot)"/>'
            wx = gx - 9 if kind == 'b' else gx - 9
            s += f'<rect x="{wx}" y="{ty-34}" width="18" height="34" fill="var(--s1)" stroke="var(--ink)" stroke-width=".6"/>'
            if kind == 'b':
                s += f'<rect x="{(gx+9) if gx==100 else (gx-13)}" y="{ty-40}" width="4" height="40" fill="var(--s1)" stroke="var(--ink)" stroke-width=".6"/>'
        s += f'<line x1="100" x2="260" y1="{ty-46}" y2="{ty-46}" stroke="var(--ink2)" stroke-width="1"/><text x="180" y="{ty-50}" text-anchor="middle" class="t-soft">{"about 1.45 m" if kind=="b" else "5 Roman feet, 1.48 m"}</text>'
        s += f'<text x="180" y="{ty+44}" text-anchor="middle" class="t-soft" style="fill:var(--ink)">{"oak rail, wrought-iron strap" if kind=="b" else "oak rail, iron strap, L-shaped guide plate (red)"}</text>'
    s += f'<line x1="20" x2="340" y1="{ty-34}" y2="{ty-34}" stroke="var(--ink2)" stroke-dasharray="2 3" stroke-width=".8"/>'
    return s
fig3 = ('<figure><figcaption><b>Figure 2. Three stages of Roman trackway, in cross-section</b>(a) The grooved stone way of the Diolkos and Roman quarry roads {{R}}; (b) the oak and iron rail of the Nero period {{F}}; (c) the standardised rail of the Domitianic gauge decree, with a guide plate that keeps the wheel on the track {{F}}. Schematic, not to scale; axles omitted.</figcaption>'
        '<svg class="chart" viewBox="0 0 360 450" role="img" aria-label="Three cross-sections of a wheel on a track: a flat wheel in a grooved stone slab, a wheel on an iron-capped oak rail, and a wheel on an iron-capped rail with a guide plate.">'
        + panel(0, '(a) Grooved stone way', 'Diolkos, c. 600 BC; via sulcata, AD 48', 'a')
        + panel(150, '(b) Oak rail with iron strap', 'Nero period, from AD 58', 'b')
        + panel(300, '(c) Standard Roman-gauge rail', 'Domitianic standard, AD 86', 'c')
        + '</svg><div class="fsrc">Track forms after Lewis (2001); stages (b) and (c) are imagined.{{r:1}}</div></figure>')

# ---- charts
fig4 = bars(3, 'Cost of moving a tonne one kilometre', 'Denarii per tonne-km on the price scale of the Edict of AD 301 {{E}}; the railway figure is derived {{F}}.',
 [('Open sea', 0.93, '0.9'), ('River, downstream', 3.38, '3.4'), ('Canal, towed', 4.5, '4.5'), ('River, upstream', 6.76, '6.8'), ('Railway, mule', 9.1, '9.1'), ('Pack mule', 28, '28'), ('Road wagon', 34.4, '34')],
 'Source: Diocletian’s Edict and ORBIS-style modelling for the real modes; railway derived from two mules on 0.02 rolling resistance.{{r:4,16}}', color='var(--s1)')
fig5 = bars(4, 'Steepest grade each mode can work', 'Per cent {{E}}; the rail alignments are designed to stay under the animal-and-brake ceiling {{F}}.',
 [('Ox cart, extra teams', 12, '8–12%'), ('Via Appia, Alban Hills', 8, '5–8%'), ('Newcastle waggonway', 2.5, '1.5–2.5%'), ('Rail design ceiling', 2.0, '2.0%'), ('Appia-Pomptina max', 1.4, '1.4%'), ('Tiburtina return', 0.8, '0.8%'), ('Ostiensis max', 0.5, '0.5%'), ('Portuensis ramp', 0.4, '0.4%')],
 'Real values from Lewis and Wikipedia’s account of the Appian Way; rail values are design figures of the narrative.{{r:1,24}}', color='var(--s3)')
fig6 = cols(6, 'Imagined network length in Italy', 'Cumulative route-km {{F}}; the Ostiensis opening date is an assumption of this article.',
 [('52', 30.5, '31'), ('75', 59, '59'), ('95', 84.8, '85'), ('109', 182.8, '183'), ('116', 298.8, '299'), ('145', 390.8, '391')],
 'Year = AD. Sums of the route lengths in the network table; provincial lines are not included.', color='var(--s4)')
fig7 = bars(7, 'Where Rome’s grain came from', 'Tonnes a year, first and second centuries AD {{E}}; the railway touches only the last 30 km of the 45% that came from Africa and the 30% from Egypt.',
 [('Africa', 90000, '90k'), ('Egypt', 60000, '60k'), ('Sicily and Sardinia', 25000, '25k'), ('Italy, Gaul, Spain', 25000, '25k')],
 'Midpoint of a 150,000–220,000 tonne range.{{r:5,6}}', color='var(--s2)')
fig8 = cols(8, 'Population of the city of Rome', 'Thousands of inhabitants, by year AD unless BC {{E}}; the imagined railway is built in the first century AD, at the point where the city passes 900,000.',
 [('300 BC', 150, '150'), ('130 BC', 375, '375'), ('28 BC', 800, '800'), ('50', 950, '950'), ('150', 1000, '1,000'), ('300', 800, '800'), ('450', 350, '350')],
 'Estimates vary widely; the Antonine figure is usually given as 800,000–1,200,000.{{r:3,5,6}}', color='var(--s1)')
fig9 = bars(9, 'Rome to Capua: days for freight and troops', 'Along 212 km {{E}}. Railway rows are derived from 4 km/h mule haulage and 12 km/h horse relays {{F}}.',
 [('Heavy ox wagon', 11.8, '11.8 d'), ('Legion on foot', 7.2, '7.2 d'), ('Rail freight, 1 shift', 6.6, '6.6 d'), ('Rail freight, 24 h', 2.4, '2.4 d'), ('Rail express relay', 0.74, '18 h')],
 'Wagon and march rates from Roth and Scheidel; railway figures by arithmetic on the narrative’s speeds.{{r:4,12}}', color='var(--s5)')
fig_map_alts = None

figures = {'fig1': fig1, 'fig2': fig2, 'fig3': fig3, 'fig4': fig4, 'fig5': fig5, 'fig6': fig6, 'fig7': fig7, 'fig8': fig8, 'fig9': fig9}

# ---------------------------------------------------------------- tables
T = {}
T['t1'] = tbl(['Measure', 'Real Rome', 'Imagined railway'], [
 ['Portus to Rome, 30 km', 'Two to three days by towed barge, or about 1½ days by road wagon {{E}}', 'About 8 hours, in flood or at low water {{F}}'],
 ['Cost per tonne-km, final leg', 'River upstream 6.8 denarii, road wagon 34 {{E}}', 'Rail 9.1 denarii, 3.7 times cheaper than road {{F}}'],
 ['Net load per mule-drawn unit', 'Road wagon 0.39 t (1,200 librae) {{R}}', 'Two-wagon train about 3.7 t {{D}}'],
 ['Rome to Capua', '11.8 days by heavy ox wagon {{E}}', '2.4 days of freight relay; 18 h by express relay {{F}}'],
 ['Praetorian cohort, Rome to Capua', 'About 7 days’ march {{E}}', 'About 18 hours by horse relay {{F}}'],
 ['Colosseum travertine', 'About 100,000 m³ hauled from Tivoli by road and river {{E}}', 'About 80,000 t a year on the gravity-assisted Tiburtina line, AD 79 {{F}}'],
 ['Track in Italy, AD 145', 'None; 80,000 km of paved road empire-wide {{E}}', 'About 390 route-km on five lines {{F}}'],
 ['State toll income', 'Customs and road tolls farmed out to publicani {{R}}', '15–25 million sestertii a year, about 2% of revenue {{F}}'],
 ['Power', 'Muscle, wind, water and gravity {{R}}', 'Unchanged: mules, horses, oxen and gravity {{F}}'],
], left=(0, 1, 2))

T['t2'] = tbl(['Precedent', 'Date', 'What it shows', 'Gauge or form'], [
 ['Diolkos, Isthmus of Corinth', 'c. 600 BC to the first century AD', 'A paved trackway of 6–8.5 km on which ships on wheeled cradles crossed the isthmus for a toll {{R}}', 'Grooves about 1.6 m apart {{R}}'],
 ['Pompeii street ruts', 'First century AD', 'Paving worn by iron-tyred carts, with raised stepping stones spaced to let axles pass {{R}}', 'Axle gauge about 1.35–1.45 m {{R}}'],
 ['Cart ruts at Misraħ Għar il-Kbir, Malta', 'Disputed: Bronze Age to Roman', 'Paired rock-cut channels, with crossings and junctions {{R}}', 'About 1.40–1.45 m {{R}}'],
 ['Alpine rutways (<i>Spurrillen</i>)', 'Roman', 'Chiselled grooves that stop heavy wagons skidding off steep passes {{R}}', 'V-section channels {{R}}'],
 ['Castromil and Tresminas gold mines, Portugal', 'Roman', 'Rock-cut adit with passing bays and wheel grooves {{R}}', 'About 1.20 m {{R}}'],
 ['Barbegal mills, near Arles', 'Early second century AD', 'Sixteen water wheels in two cascades, showing large-scale gearing and industrial layout {{R}}{{r:15}}', 'Not a trackway'],
 ['Treadwheel cranes', 'First and second centuries AD', 'Lifting machines for stone, shown on the Haterii tomb relief {{R}}', 'Not a trackway'],
], left=(0, 1, 2, 3))

T['t3'] = tbl(['Option', 'Date', 'What changes', 'Plausibility'], [
 ['A. The Appian Way', '312 BC', 'Appius Claudius cuts wheel grooves in the Pontine causeway for army wagons. Too early: Rome has neither the bulk demand nor iron tyres in quantity {{I}}', 'Low (2 of 5)'],
 ['B. Corinth annexed', '146 BC', 'Roman engineers adapt the Diolkos to bypass the Tiber mouth sandbar in the Gracchan grain crises {{I}}', 'Moderate (3 of 5)'],
 ['<b>C. Claudius’s harbour</b>', '<b>AD 42–54</b>', '<b>A famine pushes Claudius to build Portus and a grooved way to Transtiberim. The chosen divergence {{I}}</b>', '<b>High (5 of 5)</b>'],
 ['D. Vespasian’s columns', 'AD 69–79', 'Vespasian accepts the engineer he turned away and builds a quarry tramway from Tivoli {{I}}', 'Moderate to high (3.5 of 5)'],
 ['E. Trajan’s basin', 'AD 100–112', 'Apollodorus builds a double-track line into the new hexagonal basin {{I}}', 'High (4.5 of 5)'],
], left=(0, 1, 2, 3))

T['t4'] = tbl(['Mode', 'Rolling resistance', 'Net load', 'Speed, km/h', 'Day’s travel, km', 'Denarii per t-km'], [
 ['Paved road, wagon', '0.07–0.10', '0.39–0.49 t', '2.5–3.5', '15–25', '34 {{E}}'],
 ['River upstream, towed', 'water drag', '40–70 t', '1.0–1.5', '10–14', '6.8 {{E}}'],
 ['River downstream', 'water drag', '40–70 t', '4–6', '35–42', '3.4 {{E}}'],
 ['Open sea, freighter', 'hull drag', '100–400 t', '5.5–9', '100–160', '0.9 {{E}}'],
 ['<b>Roman railway, two mules</b>', '<b>0.015–0.025</b>', '<b>1.8–2.2 t a wagon</b>', '<b>3.5–4.5</b>', '<b>28–36</b>', '<b>9.1 {{F}}</b>'],
 ['17th-century Newcastle waggonway', '0.012–0.018', '2.7 t', '4–5', '30–40', '— {{R}}'],
 ['Late 18th-century iron plateway', '0.008–0.012', '3–5 t a train', '4.5–5.5', '35–45', '— {{R}}'],
], left=(0,))

T['t5'] = tbl(['Line', 'Length', 'Main load', 'Grade and terrain', 'Opened'], [
 ['<b>Portuensis</b>, Portus to Transtiberim', '30.5 km, plus 1.8 km bridge spur', 'Grain, oil, wine, marble', 'Rises 2 m to 14 m over 30 km, 0.04% average; timber causeway at Maccarese, stone viaduct over the Rio Galeria', 'AD 52 {{F}}'],
 ['<b>Ostiensis</b>, Ostia to Porta Ostiensis', '25.8 km', 'Goods from the river horrea', 'Flat Tiber terrace at 3–15 m, 0.5% maximum; flood embankment at Vicus Alexandri', 'c. AD 95 {{F}}'],
 ['<b>Tiburtina</b>, Tivoli quarries to Colosseum', '28.5 km', 'Travertine blocks of 4–6 t', 'Falls 43 m, a 0.15% downhill run; stone bridge over the Anio at Ponte Mammolo', 'AD 75 {{F}}'],
 ['<b>Appia-Pomptina</b>, Porta Capena to Tarracina and Capua', '98 km to Tarracina, 214 km to Capua', 'Campanian grain, wine, passengers, troops', 'Contours round the Alban Hills below 145 m at 1.4% maximum, then runs dead level beside the Pontine canal', 'AD 109 and 116 {{F}}'],
 ['<b>Tiberina-Flaminia</b>, Pons Milvius to Narnia', '92 km', 'Bricks, timber, troops', 'Tiber and Nera terraces rising 16 m to 95 m; retaining walls under Monte Soratte', 'AD 145 {{F}}'],
], left=(0, 1, 2, 3, 4))

T['t6'] = tbl(['Corridor', 'Distance', 'Historic freight', 'Legion on foot', 'Rail freight, 24 h', 'Rail express'], [
 ['Portus to Rome', '30 km', '24–36 h', '7.5 h', '7.5 h', '2.5 h'],
 ['Tivoli quarries to Rome', '29 km', '14–16 h', '7.2 h', '6.0 h', '2.4 h'],
 ['Rome to Tarracina', '98 km', '5.5 days', '3.3 days', '1.2 days', '8.2 h'],
 ['Rome to Narnia', '124 km', '6.9 days', '4.2 days', '1.4 days', '10.3 h'],
 ['Rome to Capua', '212 km', '11.8 days', '7.2 days', '2.4 days', '17.7 h'],
 ['Rome to Brundisium', '540 km', '30 days', '18.2 days', '6 days', '45 h'],
], left=(0,))

T['t7'] = tbl(['Year', 'Event', 'Status'], [
 ['AD 41–42', 'Famine in Rome; Claudius resolves to build a deep-water harbour north of Ostia.{{r:5,18}}', 'Real'],
 ['AD 42', 'The military surveyor Gaius Julius Proculus grades a level right-bank way to Transtiberim. {{F}}', 'Imagined'],
 ['AD 48', 'A 4 km test track of grooved limestone opens at the Campus Salinarum, carrying stone and timber in two-tonne wagons. {{F}}', 'Imagined'],
 ['AD 51', 'A hungry crowd pelts Claudius with crusts in the Forum.{{r:18,20}}', 'Real'],
 ['AD 52', 'The single-track Via Ferrea Portuensis opens over 30.5 km; the transit from Portus falls from three days to eight hours. {{F}}', 'Imagined'],
 ['AD 58', 'Under Nero, oak rails capped with iron straps replace stone grooves on the worn curves; a chartered guild of muleteers and track-smiths is founded. {{F}}', 'Imagined'],
 ['AD 62', 'A storm sinks about 200 ships at Portus; the railway runs a 24-hour mule relay to carry the surviving stocks inland.{{r:20}} {{F}}', 'Real storm, imagined relay'],
 ['AD 64', 'After the Great Fire, a spur carries rubble out to the marshes and Gabine stone and timber in. {{F}}', 'Real fire, imagined spur'],
 ['AD 69', 'In the Year of the Four Emperors the Pons Sublicius terminal is fortified; shuttle runs from the Portus granaries keep the city fed until the Flavians take Rome.{{r:20}} {{F}}', 'Real war, imagined role'],
 ['AD 75', 'Vespasian authorises the 28.5 km Via Ferrea Tiburtina from the Tivoli quarries to the site of the Flavian Amphitheatre. {{F}}', 'Imagined'],
 ['AD 79–80', 'About 80,000 t a year of travertine reach the site; the lower tiers are finished in time for Titus’s inauguration.{{r:10}} {{F}}', 'Real date, imagined cause'],
 ['AD 86', 'Domitian fixes the gauge at five Roman feet (1.48 m) by senatorial decree. {{F}}', 'Imagined'],
 ['AD 103', 'Apollodorus of Damascus doubles the Portuensis to two tracks and runs it onto the quays of Trajan’s new hexagonal basin.{{r:8}} {{F}}', 'Real basin, imagined rail'],
 ['AD 109', 'Trajan opens the Appia-Pomptina line to Tarracina alongside the Pontine drainage. {{F}}', 'Imagined'],
 ['AD 116', 'The southern line reaches Capua, 214 km from Rome. {{F}}', 'Imagined'],
 ['AD 124', 'Hadrian’s publicani build a 16 km flour-and-stone tramway from Barbegal to Arelate and re-lay the Diolkos with iron-shod rails. {{F}}', 'Imagined'],
 ['AD 132', 'Military engineers lay a 65 km supply tramway behind Hadrian’s Wall between Newcastle and Carlisle. {{F}}', 'Imagined'],
 ['AD 145', 'Antoninus Pius extends the Tiberina line to Narnia. {{F}}', 'Imagined'],
 ['AD 171', 'In the Marcomannic Wars, Marcus Aurelius builds an emergency 58 km portage line across the Julian Alps from Aquileia to Nauportus.{{r:12}} {{F}}', 'Real war, imagined line'],
 ['AD 190', 'Rioters march down the Portuensis embankment to seize the Portus depots after the prefect Cleander hoards grain. {{F}}', 'Real riot, imagined route'],
 ['AD 212', 'Caracalla’s baths take five years to build; bricks and pozzolana arrive on the Tiburtina and Ostiensis lines.{{r:10}} {{F}}', 'Real baths, imagined supply'],
 ['AD 271–275', 'Aurelian builds fortified rail gates into the new Wall.{{r:24}} {{F}}', 'Real wall, imagined gates'],
 ['AD 301', 'Diocletian’s Edict sets a ceiling for rail freight at about 3.7 times less than for wagons.{{r:16}} {{F}}', 'Real edict, imagined clause'],
 ['AD 330', 'Constantine builds a 45 km grain-and-stone railway into his new capital. {{F}}', 'Imagined'],
 ['AD 362', 'An imperial rescript restricts civilian use of the state lines and caps the axle load. {{F}}', 'Imagined'],
 ['AD 410', 'Alaric’s Goths seize Portus first and cut the Portuensis, and Rome surrenders within weeks.{{r:24}} {{F}}', 'Real siege, imagined cut'],
 ['AD 537', 'During the Gothic War the Goths blockade the Portus line and Belisarius relies on armed convoys.{{r:24}} {{F}}', 'Real war, imagined line'],
 ['AD 568', 'After the Lombard invasion the Appia and Tiberina lines are abandoned and stripped for iron; a short papal tramway from Portus survives into the seventh century. {{F}}', 'Imagined'],
], left=(0, 1, 2))

T['t8'] = tbl(['Hypothesis', 'Claim', 'Plausibility', 'Chief objection'], [
 ['E1 Economy', 'Bulk freight into Rome becomes cheaper and less seasonal', 'High (4.5 of 5)', 'Sea freight was already cheap, so the saving is confined to the last 30 km'],
 ['E2 Economy', 'The farming zone around Rome stretches from about 30 km to 150–215 km', 'High (4 of 5)', 'Coastal ships from Puteoli already carried bulk wine and grain'],
 ['E3 Economy', 'Iron, timber and stone demand grows', 'Moderate to high (3.5 of 5)', 'Local forests are cut, so timber must be imported'],
 ['S1 Society', 'Guilds are co-opted, not destroyed', 'High (4 of 5)', 'Casual unguilded labourers lose out'],
 ['S2 Society', 'A new class of equestrian railway procurators arises', 'Moderate to high (3.5 of 5)', 'Senators still disdain direct commerce'],
 ['P1 Politics', 'Famine riots in the capital become rarer, so dynasties are steadier', 'High (4.5 of 5)', 'Piracy, revolts and Nile failures are beyond rail’s reach'],
 ['P2 Politics', 'Provincial lines are financed by revived joint-stock societates', 'Moderate (3 of 5)', 'Emperors had curtailed the publicani'],
 ['M1 Military', 'Fast concentration of troops in Italy and on frontier portages', 'High (4 of 5)', 'A fixed line also helps a usurper who seizes the railhead'],
 ['T1 Technology', 'A standard gauge, iron-strapped rail and brakes appear within two generations', 'High (4.5 of 5)', 'Without cast iron, straps wear out every 5–8 years'],
], left=(0, 1, 2, 3))

T['t9'] = tbl(['Latin term', 'Meaning'], [
 ['<i>via ferrata</i>, <i>via lignea</i>, <i>via sulcata</i>', 'Iron-strapped trackway, timber trackway, grooved stone trackway {{I}}'],
 ['<i>regula ferrata</i>', 'Iron-shod wooden rail {{I}}'],
 ['<i>plaustrum ferratum</i>', 'A rail-guided freight wagon {{I}}'],
 ['<i>frenarius</i>, <i>sufflamen</i>', 'Brakeman and wheel-drag; <i>sufflamen</i> is attested in classical Latin as a brake {{R}}'],
 ['<i>mutatio ferrata</i>', 'Mule-relay station {{I}}'],
 ['<i>curator viarum ferratarum</i>', 'Imperial commissioner for the railways, modelled on the <i>curator aquarum</i> {{I}}'],
 ['<i>collegium mulionum et ferrariorum</i>', 'Guild of rail muleteers and track-smiths {{I}}'],
 ['<i>portorium ferratum</i>', 'Toll levied per wagon-axle or per <i>modius</i> {{I}}'],
], left=(0, 1))

T['t10'] = tbl(['Site', 'Role in the story', 'Latitude, longitude'], [
 ['Portus (Claudian basin)', 'Deep-water harbour begun AD 42; terminus of the Portuensis', '41.783 N, 12.255 E'],
 ['Portus (Trajan’s hexagon)', 'Inner basin of about AD 100–112', '41.779 N, 12.266 E'],
 ['Ostia Antica', 'The older river port and its warehouses', '41.756 N, 12.292 E'],
 ['Transtiberim', 'Right-bank terminus of the Portuensis', '41.883 N, 12.470 E'],
 ['Emporium and Monte Testaccio', 'River port, bonded warehouses and the oil-amphora mound', '41.878 N, 12.475 E'],
 ['Colosseum', 'Destination of the Tivoli travertine', '41.890 N, 12.492 E'],
 ['Porta Maggiore', 'Where eight aqueducts met; depot of the Tiburtina', '41.891 N, 12.515 E'],
 ['Aquae Albulae (Barco quarries)', 'The travertine quarries near Tivoli', '41.951 N, 12.732 E'],
 ['Porta Capena', 'Start of the Via Appia', '41.884 N, 12.491 E'],
 ['Forum Appii', 'North end of the Pontine canal', '41.488 N, 12.979 E'],
 ['Tarracina', 'Southern end of the Pontine plain', '41.290 N, 13.249 E'],
 ['Capua', 'Campanian terminus of the southern line', '41.084 N, 14.250 E'],
 ['Narnia', 'Northern terminus of the Tiberina line', '42.518 N, 12.515 E'],
 ['Centumcellae', 'Trajan’s northern port', '42.093 N, 11.790 E'],
], left=(0, 1, 2))

T['t11'] = tbl(['Question', 'Range of views', 'Why it matters here'], [
 ['Date and purpose of the Malta cart ruts', 'Bronze Age, Phoenician-Punic or Roman quarry use; cut deliberately or worn by sledges', 'The best surviving “junctions” cannot be taken as proof of Roman rail practice'],
 ['Roman mine “railways”', 'Rock-cut grooves with passing places are attested; raised wooden rails are not before the sixteenth-century Hungarian mines', 'The Roman precedent is a grooved way, not a raised rail'],
 ['Load limits of road wagons', '1,200 librae in the Edict of AD 301, 1,500 in the Theodosian Code of AD 357; quarry teams moved far heavier blocks', 'The 0.39 t road load is a legal norm, not the maximum'],
 ['Imperial iron output', 'About 82,500 t a year, against perhaps 30,000–50,000 t on lower British estimates', 'Changes how large a rail programme the metal supply could carry'],
 ['Size of the Roman economy', 'Per-head income of 166, 260 or 380 sestertii', 'Sets the scale of the toll income and the social saving'],
 ['Flour output at Barbegal', 'About 4.5 to 25 t a day', 'The mill is the model for large-scale mechanisation'],
 ['Cost of towing on the Tiber', 'The Edict gives only a 1:2 ratio of downstream to upstream freight; no tariff for the Portus–Rome haul survives', 'The river’s real cost advantage over rail is uncertain'],
 ['Size of Trajan’s basin', 'About 32 ha at 5 m deep in one account, about 39 ha at 7 m in another', 'Quay length for the rail terminus'],
], left=(0, 1, 2))

refs = [
 {"n": 1, "html": "Lewis, M. J. T., “Railways in the Greek and Roman world”, in A. Guy and J. Rees (eds), <i>Early Railways</i> (Newcomen Society, 2001), pp. 8–19. Type: Secondary."},
 {"n": 2, "html": "Werner, W., “The largest ship trackway in ancient times: the Diolkos of the Isthmus of Corinth”, <i>International Journal of Nautical Archaeology</i> 26 (1997). Type: Secondary."},
 {"n": 3, "html": "Scheidel, W. and Friesen, S. J., “The size of the economy and the distribution of income in the Roman Empire”, <i>Journal of Roman Studies</i> 99 (2009). Type: Secondary."},
 {"n": 4, "html": "Scheidel, W., “The shape of the Roman world: modelling imperial connectivity”, <i>Journal of Roman Archaeology</i> 27 (2014), and the ORBIS geospatial model. Type: Secondary."},
 {"n": 5, "html": "Rickman, G., <i>The Corn Supply of Ancient Rome</i> (Oxford, 1980). Type: Secondary."},
 {"n": 6, "html": "Erdkamp, P., <i>The Grain Market in the Roman Empire</i> (Cambridge, 2005). Type: Secondary."},
 {"n": 7, "html": "Duncan-Jones, R., <i>The Economy of the Roman Empire</i> (2nd ed., Cambridge, 1982), and <i>Money and Government in the Roman Empire</i> (1994). Type: Secondary."},
 {"n": 8, "html": "Keay, S., Millett, M., Paroli, L. and Strutt, K., <i>Portus: An Archaeological Survey of the Port of Imperial Rome</i> (British School at Rome, 2005). Type: Secondary."},
 {"n": 9, "html": "Meiggs, R., <i>Roman Ostia</i> (2nd ed., Oxford, 1973). Type: Secondary."},
 {"n": 10, "html": "DeLaine, J., <i>The Baths of Caracalla</i> (Journal of Roman Archaeology Supplement 25, 1997). Type: Secondary."},
 {"n": 11, "html": "Rodríguez Almeida, E., <i>Il Monte Testaccio: ambiente, storia, materiali</i> (Quasar, 1984). Type: Secondary."},
 {"n": 12, "html": "Roth, J. P., <i>The Logistics of the Roman Army at War</i> (Brill, 1999). Type: Secondary."},
 {"n": 13, "html": "Craddock, P. T., “Mining and metallurgy”, in J. P. Oleson (ed.), <i>The Oxford Handbook of Engineering and Technology in the Classical World</i> (2008); Healy, J. F., <i>Mining and Metallurgy in the Greek and Roman World</i> (1978). Type: Secondary."},
 {"n": 14, "html": "Wilson, A., “Machines, power and the ancient economy”, <i>Journal of Roman Studies</i> 92 (2002). Type: Secondary."},
 {"n": 15, "html": "Hodge, A. T., “A Roman factory”, <i>Scientific American</i> 263 (1990); Leveau, P., “The Barbegal water mill in its environment”, <i>Journal of Roman Archaeology</i> 9 (1996). Type: Secondary."},
 {"n": 16, "html": "Lauffer, S. (ed.), <i>Diokletians Preisedikt</i> (De Gruyter, 1971). Type: Primary."},
 {"n": 17, "html": "Pharr, C. (trans.), <i>The Theodosian Code</i> (Princeton, 1952). Type: Primary."},
 {"n": 18, "html": "Suetonius, <i>Divus Claudius</i> 18–20 and <i>Divus Vespasianus</i> 18. Type: Primary."},
 {"n": 19, "html": "Frontinus, <i>De Aquaeductu Urbis Romae</i>, 16, 125–128. Type: Primary."},
 {"n": 20, "html": "Tacitus, <i>Annals</i> 12.43 and 15.18; Cassius Dio, <i>Roman History</i> 60.11. Type: Primary."},
 {"n": 21, "html": "Badian, E., <i>Publicans and Sinners</i> (Cornell, 1972); Malmendier, U., “Law and finance ‘at the origin’”, <i>Journal of Economic Literature</i> 47 (2009). Type: Secondary."},
 {"n": 22, "html": "Lewis, M. J. T., <i>Early Wooden Railways</i> (Routledge, 1970). Type: Secondary."},
 {"n": 23, "html": "Finley, M. I., <i>The Ancient Economy</i> (1973); Greene, K., “Technological innovation and economic progress in the ancient world”, <i>Economic History Review</i> 53 (2000); Temin, P., <i>The Roman Market Economy</i> (Princeton, 2013). Type: Secondary."},
 {"n": 24, "html": "Wikipedia, “Portus”, “Diolkos”, “Monte Testaccio”, “Appian Way” and “Aurelian Walls”. Type: Secondary."},
 {"n": 25, "html": "Talbert, R. J. A. (ed.), <i>Barrington Atlas of the Greek and Roman World</i> (Princeton, 2000), and the Pleiades gazetteer. Type: Secondary."},
 {"n": 26, "html": "Fogel, R. W., <i>Railroads and American Economic Growth</i> (Johns Hopkins, 1964), for the “social saving” method; Ferguson, N. (ed.), <i>Virtual History</i> (Picador, 1997), for the rules of counterfactual argument. Type: Secondary."},
]

# ---------------------------------------------------------------- body
body = '''<p>The <b>railways of Rome</b> are an imagined system of animal-drawn and gravity-assisted railways in and around the city of Rome, in an alternate history where the Emperor Claudius answers the great famine of AD 41–42 by laying a grooved, then iron-strapped, wagonway from his new harbour at Portus to the city.{{r:18,20}} In real history Rome never built one: the Tiber carried its bulk freight, labour was cheap, and the Roman road was made for carts of any width.{{r:1,5}} This article describes the imagined line and its effects. Every date, length, cost and effect of the railway is invented {{F}}; the Roman baseline it is built on is real {{R}}.</p>
<p>The result is a regional success, not a revolution. Within about a century Italy has five lines and some 390 route-km of track {{F}}, a city that is harder to starve and a state that can move troops far faster than before. But the engines are still mules, and with no cast iron, no coal and no cylinder-boring, the empire stays in what historians call a high-level equilibrium: richer and better connected, but still short of fodder and metal.{{r:14,22}}</p>

<h2>Executive summary</h2>
<p>The idea is a single small change at the one place where the Roman supply system strained. Grain, oil and marble came to Rome cheaply by sea but then had to cover the last 30 km from the coast, either on a slow towed barge up the Tiber, which could take two to three days and stopped in floods, or by road wagon at about thirty-seven times the cost of sea freight.{{r:4,5,16}} A rail line on the flat right bank removes that bottleneck, and the effects spread outward from it.</p>
<ol>
<li><b>The technology is within Roman reach.</b> The Diolkos had run a grooved stone trackway for centuries, and Roman cart ruts, mine grooves and quarry rutways were common.{{r:1,2}} Two mules on a track with a rolling resistance of 0.02 can draw about 3.7 tonnes net, nine times the load of a road wagon {{D}}.</li>
<li><b>It is cheaper than the road and faster than the river.</b> At about 9 denarii per tonne-km the railway undercuts road wagons by a factor of 3.7 {{F}}, and it cuts the Portus–Rome trip to eight hours. It does not beat upstream towage on cost per tonne-km; it wins on speed, regularity and independence from floods.</li>
<li><b>The network stays regional.</b> Five lines in Latium and Campania reach about 390 route-km by AD 145 {{F}}, with a handful of provincial lines at Arelate, Corinth, Hadrian’s Wall, the Julian Alps and Constantinople.</li>
<li><b>The economy gains at the margin.</b> The farming zone around Rome widens from 25–30 km to 150–215 km, the Colosseum’s travertine arrives faster, and tolls bring the state 15–25 million sestertii a year, about 2% of its revenue {{F}}.</li>
<li><b>Society adapts rather than revolts.</b> The emperors fold the Ostian barge and stevedore guilds into rail guilds, and a new class of equestrian railway procurators appears. Casual labourers without a guild lose most.</li>
<li><b>Power shifts toward Rome, and toward whoever holds the line.</b> Famine riots become rarer, a Praetorian cohort can reach Capua in 18 hours instead of a week, and Aurelian builds rail gates into his Wall. But the same lines let a usurper seize the railhead, and when Alaric takes Portus in AD 410 he starves Rome in weeks {{F}}.</li>
<li><b>It does not start an industrial revolution.</b> The motive power stays animal, and the ceiling is set by fodder acreage, wrought-iron supply and the absence of a heat engine.</li>
</ol>
<div class="note"><b>How to read this article.</b> Facts about the real Roman world are tagged {{R}} reported, {{E}} estimate or {{D}} derived from real figures. Everything about the railway is {{F}} invented, or {{I}} inferred from what Romans could do. The final section sets out what is real and what is not.</div>

<h2>The railway at a glance</h2>
{{table:t1}}
{{figure:fig1}}

<h2>The real baseline</h2>
<h3>Why Rome never built a railway</h3>
<p>Rome was fed by sea. Two hundred thousand tonnes of grain a year, a quarter of a million tonnes of other bulk goods, and the marble and stone for an imperial city reached the mouth of the Tiber by ship at about a tenth of the cost of the same weight on a Roman road.{{r:4,5}} The river did the last leg, with barges hauled upstream by oxen or men on towpaths, taking two to three days over the 32 km by land, 38–42 km by river, from Ostia to the Emporium wharves.{{r:5,9}} Five features of the real world made a railway unattractive.</p>
<ul>
<li><b>The river was a substitute.</b> Upstream towage cost about one-fifth of road haulage.{{r:4,16}}</li>
<li><b>Labour was cheap.</b> A large urban poor and widespread slavery weakened the case for labour-saving machinery. Vespasian turned down an engineer who promised to haul great columns to the Capitol cheaply, saying: “You must allow me to feed my poor commoners.”{{r:18}}</li>
<li><b>There was no inland bottleneck.</b> Seventeenth-century Tyneside moved millions of tonnes of coal over short, muddy gaps to river staithes; Rome’s bulk goods came by sea and ended at river ports.{{r:22}}</li>
<li><b>Engineering was not joined up.</b> The Diolkos was a special portage; road builders preferred durable basalt paving that suited any cart, any gauge and marching infantry.{{r:1}}</li>
<li><b>No corporate form existed for a long-lived franchise.</b> Roman partnership law had no general limited liability and no perpetual corporate personality outside the tax-farming <i>societates publicanorum</i>.{{r:21}}</li>
</ul>
{{image:diolkos}}
<h3>Precedents</h3>
<p>The Greeks had a railway of a kind. The <b>Diolkos</b> was a paved trackway 6–8.5 km long across the Isthmus of Corinth, with parallel grooves about 1.6 m apart cut into limestone, along which ships on wheeled cradles were hauled for a toll from about 600 BC into the first century AD.{{r:2,24}} Elsewhere in the Roman world, wheel ruts at Pompeii show that carts ran in a narrow band of gauges, and the paving there is deliberately interrupted by stepping stones that carts could straddle.{{r:1}}</p>
{{image:ruts}}
{{table:t2}}
{{image:malta}}
<p>Roman technology also offered the pieces a railway needs. Wrought iron was made in quantity, with an empire-wide output of about 82,500 tonnes a year {{E}}, and used in clamps, tyres and nails: the Colosseum alone took about 300 tonnes of iron clamps, and the Inchtuthil legionary fort had a hoard of 875,000 nails.{{r:13}} Roman engineers set aqueduct gradients as low as 1 part in 2,000 to 5,000 with the <i>chorobates</i> and <i>dioptra</i>.{{r:19}} What they lacked was cast iron, which they knew only as a brittle by-product of the bloomery, and any machine that turned heat into motion beyond Hero’s toy steam sphere.{{r:13,14}}</p>

<h2>Point of divergence</h2>
<p>Five points of divergence are plausible.</p>
{{table:t3}}
<p>The article follows <b>Option C</b>, reinforced later by Option E, for four reasons.</p>
<ol>
<li><b>A real, urgent bottleneck.</b> Ostia had no deep-water harbour, so grain freighters of 300–400 tonnes lay offshore and unloaded into small boats in an open swell, and the towed barges stopped in winter floods and summer low water.{{r:8,9}}</li>
<li><b>A ruler with reason to act.</b> The famine of AD 41–42 pushed Claudius to build Portus against engineering advice, and in AD 51 a hungry crowd pelted him with stale bread in the Forum.{{r:18,20}}</li>
<li><b>Ideal ground.</b> The right-bank corridor from Portus to Transtiberim is virtually flat, with an average rise under 0.2% and no tunnels or deep cuts needed.{{r:8,25}}</li>
<li><b>An industrial multiplier.</b> Proved on the Portus corridor under Claudius and Nero, the system could be standardised and doubled under Trajan’s architect Apollodorus of Damascus.{{r:8}}</li>
</ol>
{{image:portus_plan}}
<h3>Portus</h3>
<p>Portus is real. Claudius began it in AD 42, excavating a great basin, walling it, letting in the sea and closing it with two curved moles and an island lighthouse; Nero’s coinage of about AD 64 shows it complete. Trajan added a hexagonal inner basin in the years after AD 100, linked to the Tiber by the Fossa Traiana.{{r:8,24}} A storm sank about 200 ships in the harbour in AD 62.{{r:20}} The imagined railway starts from these quays.</p>

<h2>Technology</h2>
<h3>Track and rolling stock</h3>
<p>In the story the first line, opened in AD 52, runs on dressed grooved limestone between the Campus Salinarum and Portus, as in the Diolkos and the quarry roads, and is called a <i>via sulcata</i>. Stone wears quickly under iron tyres, and from AD 58 the high-wear curves and then the whole line are laid with oak rails capped with straps of wrought iron, about 30–50 mm wide and 8–12 mm thick, spiked down with iron nails.{{r:13}} {{F}} By the 80s the gauge is fixed at five Roman feet, 1.48 m, close to the modern standard of 1,435 mm; it is one of the few coincidences in the story, since Roman carts already clustered around 1.35–1.45 m.{{r:1}} {{F}}</p>
{{image:crane}}
{{figure:fig3}}
<p>The wagons are oak-framed, with iron tyres and bronze-bushed axles lubricated with tallow, lard or olive lees. Fixed parallel axles, a handicap on a road, are an advantage on a guided track. Brakes are wooden shoes pressed on the wheel by a screw, and a brakeman, <i>frenarius</i>, rides the downhill wagons.{{r:14,17}} {{F}} The treadwheel crane, which could lift 6–8 tonnes, handles loading at the yards.{{r:14}}</p>
<h3>How much a mule can pull</h3>
<p>Roman writers do not give a single draught figure, but a mule or horse with Roman harness could keep up about 45–60 kgf for a working day.{{r:13,14}} Two mules therefore give about 100 kgf. On a paved road, with a rolling resistance of 0.07–0.10, that is a tractive limit of roughly a tonne; on a stone-or-oak track with greased bearings, at about 0.02 plus 0.002 for a 0.2% grade, the same pull moves 4.5 tonnes gross, or about 3.25 tonnes net after the wagons’ 1.3 tonnes tare.{{r:1}} {{D}} On level track the figure is 3.7 tonnes net. Dividing the road wagon’s cost by this nine-fold load, then adding two and a half times the overhead for track maintenance, gives 0.91 kg of wheat per tonne-km, or about 9 denarii at Edict prices {{D}}.</p>
{{table:t4}}
{{figure:fig4}}
<p>The comparison is the heart of the economic argument. The railway is not a rival to the sea, which is nine times cheaper still, and it is dearer than the river by tonne-km. What it removes is the delay and the risk, and it moves loads of a size that no road could.</p>
{{figure:fig5}}

<h2>The network</h2>
<p>Five lines are imagined, each tied to a real road and a real purpose. All lie in Latium and Campania, and all follow the Tiber, the Anio or the coastal plain.</p>
{{table:t5}}
<h3>Portuensis line</h3>
<p>The first and busiest line runs from Trajan’s basin and the Claudian quay at Portus, across the Campus Salinarum and the Rio Galeria at Ponte Galeria, through Magliana (Lucus Deae Diae) to a freight yard at Transtiberim, with a bridge spur to the Emporium.{{r:25}} {{F}} It needs a low timber-pile causeway over the lagoon near Maccarese and a masonry viaduct over the Rio Galeria. It follows the line of the old Via Campana at the foot of the hills, rather than the Via Portuensis over them.{{r:24}}</p>
<h3>Ostiensis and Tiburtina lines</h3>
<p>The south-bank Ostiensis branch avoids the hills crossed by the real Via Ostiensis at grades of 2.5–3.5%, hugging the alluvial terrace instead. The Tiburtina is the heavy stone line: it runs downhill from the Barco quarries near Tivoli, over a stone bridge at Ponte Mammolo, to Porta Maggiore and the site of the Flavian Amphitheatre, with four-to-six-tonne oak bogie wagons for travertine blocks.{{r:10,25}} {{F}}</p>
<h3>Appia-Pomptina and Tiberina lines</h3>
<p>The southern trunk is the one hard engineering problem. The real Via Appia “concedes nothing to the Alban Hills” and climbs by steep grades that no mule team could draw on rails.{{r:24}} The railway leaves the road at Bovillae and curves round the west and south flanks of the hills at under 145 m and a 1.4% maximum, then runs dead flat for about 60 km beside the Pontine canal to Tarracina, before crossing the coastal plain through Fundi and Minturnae to Capua.{{r:25}} {{F}} The northern Tiberina line follows the Tiber and Nera valleys through Fidenae and Lucus Feroniae to Narnia.</p>
{{figure:fig2}}
{{figure:fig6}}

<h2>Building and paying for it</h2>
<p>In the story the state builds and the private sector runs. Claudius funds the first line from the <i>fiscus</i> through his freedmen secretaries, and the work is done by military surveyors (<i>mensores</i>), legionary detachments, the imperial household slaves (<i>familia Caesaris</i>) and contractors; this is how the real aqueducts and harbours were built.{{r:7,8,19}} {{F}} Operating concessions go to chartered guilds and to <i>societates publicanorum</i>, the tax-farming partnerships that already held road, port and toll leases for five years at a time.{{r:21}}</p>
<p>Land is no obstacle. Roman emperors compelled landowners to sell corridors for aqueducts at an assessed price and kept a clear strip of 15 Roman feet on either side of a rural channel; Frontinus records both.{{r:19}} The same legal pattern serves a fenced right of way. Private spurs to villas and quarries use the ordinary servitudes of the right of way, <i>iter</i>, <i>actus</i> and <i>via</i>.{{r:19}}</p>
<p>The material bill is large but not impossible. About 350 km of double track, by the arithmetic of this article, needs about 1,400 km of rail bar, some 5,000–7,000 tonnes of wrought-iron straps and spikes, and about half a million oak sleepers, roughly 40,000 m³ of timber {{F}}. The iron is under a tenth of one year’s empire-wide output, but the timber means the state forests (<i>saltus</i>) are managed more tightly, and Latium is stripped enough to need Apennine and Corsican oak.{{r:13}}</p>

<h2>Economy</h2>
{{image:testaccio}}
<p>Rome’s demand was huge and steady. About 150,000–220,000 tonnes of grain, 20,000–30,000 tonnes of olive oil, 100,000–150,000 tonnes of wine, and many thousands of tonnes of building stone, marble, bricks and firewood reached the city every year.{{r:5,6,11}} The oil alone left 53 million discarded Dressel 20 amphorae in the mound of Monte Testaccio.{{r:11,24}}</p>
{{figure:fig7}}
{{figure:fig8}}
<h3>Freight and the price of bread</h3>
<p>For the railway, the freight that matters is the last leg of sea cargoes and the stone and brick of the building programme. The railway cuts delivered bulk costs between Portus and Rome by half to two-thirds relative to road cartage and, with three times faster turnaround, matches the river {{F}}. The strongest objection is that the sea part of the journey was already cheap, so the railway saves only a leg of the total.{{r:4}}</p>
<h3>A bigger suburbium</h3>
<p>Land use around Rome ran in concentric rings set by the cost of haulage, as von Thünen’s model predicts.{{r:23}} With the Tiburtina and Appia-Pomptina lines the radius within which perishable produce, timber and Campanian wine can reach Rome overland grows from 25–30 km to 150–215 km. Land within 5 km of a station rises in value and villa estates specialise.{{r:23}} {{F}} The counter-argument is that coastal ships from Puteoli and Neapolis already carried Campanian bulk goods to Portus.</p>
<h3>The Colosseum</h3>
<p>The Colosseum used about 100,000 m³ of Tivoli travertine, some 250,000 tonnes, hauled along the Via Tiburtina or floated down the Anio and Tiber.{{r:10,24}} In the story the gravity-assisted Tiburtina line, authorised in AD 75, carries about 80,000 tonnes a year, so that the lower three tiers are finished before Titus inaugurates the amphitheatre in AD 80 {{F}}. This reverses the real Vespasian’s answer to the mechanical engineer who offered cheaper hauling.{{r:18}}</p>
{{table:t6}}
{{figure:fig9}}

<h2>Society</h2>
<p>Rome’s carters, stevedores and bargemen belonged to guilds (<i>collegia</i>): the <i>codicarii</i> who owned Tiber barges, the <i>lenuncularii</i> who towed lighters at Ostia, the <i>saccarii</i> or sack-carriers with a protected monopoly at Portus, and the <i>muliones</i> and carpenters who made carts. From Claudius to Hadrian the emperors gave them immunities and contracts to secure the food chain.{{r:5,9}} This is the pattern the railway follows. In place of the factory riots of later centuries, the emperor gives the guilds hereditary operating monopolies over the rail yards and feeder cartage, and turns displaced bargemen into trackmen, brakemen and relay attendants.{{r:9}} {{F}}</p>
<p>The people who lose are the casual day-labourers outside the guilds, whose wages fall around the docks. Public building works partly offset this, as they had before.{{r:18}} The free grain dole, 5 <i>modii</i> a month to some 200,000 adult male citizens, still leaves milling, baking, oil, wine and rent to be paid in cash, so any shift in the labour market matters.{{r:5,6}}</p>
<p>The senate disdains trade, and the Claudian law of 218 BC still bars senators from owning large ships, but the new work attracts engineers who prize use over display; Frontinus wrote that the aqueducts were not idle like the pyramids.{{r:19,23}} In the story the chief engineers (<i>architecti</i>) and the equestrian railway procurators rank beside the prefect of the grain supply and the curator of the aqueducts.{{r:19}} {{F}}</p>

<h2>Politics and the military</h2>
<h3>A famine-proofed principate</h3>
<p>Almost every major riot in first-century Rome, in AD 19, 32, 51 and 68, followed a failure of the grain supply.{{r:5,20}} A railway that can discharge over a thousand tonnes a day from the Portus granaries into Rome within eight hours, in any weather, removes much of that risk. Dynastic regimes are steadier for it {{F}}. External dangers remain: pirates, a revolt in Africa, a failure of the Nile flood.</p>
<h3>Troops and frontiers</h3>
<p>A legion on the march needed some 26 tonnes a day of grain, fodder, meat and firewood, and about 1,200–1,400 pack animals; a standard march was 20 Roman miles, 29.6 km, a day.{{r:12}} A two-wagon train carries 3.7 tonnes, so one legion’s daily needs equal about seven trains {{D}}. With horse-relay carriages at 12 km/h, a Praetorian cohort of 500–1,000 men can go from Rome to Capua in 18 hours, instead of a week on the road {{F}}. On the frontiers the story adds a portage across the Julian Alps and a supply line behind Hadrian’s Wall, each cutting wagon traffic by about 70%.{{r:12}} {{F}}</p>
<h3>Crises that would have gone differently</h3>
<ul>
<li><b>AD 69.</b> Vitellius’s forces failed to hold the Apennine passes against Antonius Primus for want of quick supply from Rome.{{r:20}} A line north up the Tiber to Narnia would have let the Praetorians and artillery shuttle forward, and the same line would then have served Vespasian’s army.</li>
<li><b>AD 166–180.</b> The Marcomanni besieged Aquileia in AD 170, and Marcus Aurelius staged supplies over the Julian Alps. A portage railway from Aquileia to Nauportus triples winter throughput {{F}}.</li>
<li><b>AD 271–275.</b> After the Juthungi and Alamanni reached northern Italy, Aurelian walled Rome with 19 km of defences.{{r:24}} A rail loop through the gates would let a small field reserve cover the whole circuit and keep the city fed in a siege {{F}}.</li>
</ul>

<h2>Timeline</h2>
<p>The table runs from the real famine of the 40s AD to the end of the western lines. The right-hand column says whether each entry is a real event, an imagined one, or a real event with an imagined railway role.</p>
{{table:t7}}
<h2>Long-term trajectory</h2>
<ul>
<li><b>One century on, about AD 152.</b> The sum of the five Italian lines is about 390 km; with the provincial lines the named track is about 580 km, and counting the minor mine and portage lines the network is put at 1,200–1,800 km {{F}}. Italian urbanisation is 3–5 percentage points higher, and income per head in the core provinces is 8–12% higher {{F}}.</li>
<li><b>Three centuries on, about AD 352.</b> After the civil wars of the third century the civilian lines in Gaul and Britain are neglected, and what survives is state-run and strictly regulated, including an axle-load cap of 3,000 librae.{{r:17}} {{F}}</li>
<li><b>Five centuries on, about AD 552.</b> Belisarius and Totila fight over the Portus embankment. After the Lombard invasion of AD 568 the Italian lines are stripped for iron, while in Constantinople the tradition of the iron-strapped wagonway survives until the loss of Egyptian grain in AD 619 {{F}}.</li>
</ul>
<h3>Second-order effects</h3>
<p>Market towns grow up around the main depots at Magliana, Bovillae, Forum Appii and Ponte Mammolo, and brickworks, bakeries and tanneries move out of the congested centre. Tolls (<i>portoria ferrata</i>) yield 15–25 million sestertii a year, so the emperor falls back less often on confiscations in a fiscal crisis.{{r:7}} {{F}} Demand for oak sleepers and iron straps speeds the management of forests and the expansion of iron output on Elba and in Noricum.{{r:13}} {{F}}</p>

<h2>Why there is no industrial revolution</h2>
<ul>
<li><b>A metallurgical and thermodynamic ceiling.</b> Without coke-fired blast furnaces, precision cylinder boring and boilers that stand pressure, Hero’s aeolipile cannot be scaled up to a locomotive.{{r:13,14}}</li>
<li><b>No cheap fuel.</b> Italy had no accessible coalfields, and charcoal was too dear per unit of energy to run a mobile engine, so the railway stays tied to mules, horses, oxen and gravity.{{r:14,23}}</li>
<li><b>A high-equilibrium trap.</b> As in seventeenth-century Britain before Newcomen and Watt, a horse-and-gravity wagonway cuts bulk transport costs several-fold and raises regional growth but remains bounded by fodder acreage and animal strength.{{r:22,23}}</li>
</ul>
<p>The method used here is the one set out by Fogel for the American railroads, the “social saving” relative to the next best transport, and by Ferguson for counterfactuals generally: restrict the changes to options open to contemporaries and avoid anachronistic leaps.{{r:26}}</p>

<h2>Assessment of the hypotheses</h2>
<p>Each of the main effects can be rated for plausibility and set against its chief objection.</p>
{{table:t8}}

<h2>Terms</h2>
{{table:t9}}

<h2>Real places</h2>
<p>Every site on the imagined lines is a real place, and the coordinates are real {{R}}; the line between them is imagined {{F}}.</p>
{{table:t10}}

<h2>Conflicts and open points</h2>
<h3>What is real and what is not</h3>
<ul>
<li><b>Real:</b> the Roman economy, population, grain and oil figures, the Diolkos, the cart ruts, the harbour at Portus and its dates, the Colosseum, the Edict of AD 301, the quotations of Suetonius and Frontinus, the sites and the coordinates.</li>
<li><b>Imagined:</b> every railway, its date, length, cost, load, toll, guild and effect; the timeline between AD 42 and AD 620; the Latin railway vocabulary.</li>
<li><b>Derived:</b> speeds, loads and costs for the railway are arithmetic on real constants such as mule pull, rolling resistance and Edict prices, but the constants for a railway are guesses from later wooden and iron railways.</li>
</ul>
<h3>Disputed points</h3>
{{table:t11}}
<p>Two further cautions apply. First, the Edict of AD 301 gives maximum prices, not market prices, so the ratios between modes are better evidence than the absolute denarius figures. Second, on the reading of Roman iron and timber supply used here, the larger the network, the more it depends on cheap oak, and the model has no allowance for the felling of Latium’s woods.</p>

{{gallery}}
'''

meta = {
 "id": ID, "title": "Railways of Imperial Rome (alternate history)", "shortDesc": "Imagined Roman railway from Portus, AD 52–568",
 "kicker": "Railway History · Alternate history · Rome, AD 42–568",
 "blurb": "What if Claudius had answered the famine of AD 41–42 with a railway? An imagined Roman wagonway from Portus to Rome and four more lines, set against the real economy, law and army of the early empire.",
 "region": "Fictional / what-if", "era": "AD 42–568", "kind": "What-if",
 "tags": ["fictional", "what-if", "rome", "ancient", "portus", "diolkos", "wagonway", "animal power", "counterfactual"],
 "categories": ["Fictional / what-if", "Alternate history", "Fictional railways", "Rail transport in ancient Rome", "Ancient Roman engineering", "Railway economics"],
 "spatial": True, "coords": {"lat": 41.7789, "lon": 12.2661},
 "places": [
  {"name": "Portus, Trajan’s hexagonal basin", "lat": 41.7789, "lon": 12.2661, "section": "portuensis-line"},
  {"name": "Portus, Claudian basin", "lat": 41.7825, "lon": 12.2550, "section": "portus"},
  {"name": "Ostia Antica", "lat": 41.7558, "lon": 12.2917, "section": "ostiensis-and-tiburtina-lines"},
  {"name": "Transtiberim, Rome", "lat": 41.8830, "lon": 12.4700, "section": "portuensis-line"},
  {"name": "Emporium and Monte Testaccio", "lat": 41.8783, "lon": 12.4750, "section": "economy"},
  {"name": "Colosseum", "lat": 41.8902, "lon": 12.4922, "section": "the-colosseum"},
  {"name": "Porta Maggiore", "lat": 41.8914, "lon": 12.5153, "section": "ostiensis-and-tiburtina-lines"},
  {"name": "Tivoli travertine quarries (Aquae Albulae)", "lat": 41.9514, "lon": 12.7319, "section": "ostiensis-and-tiburtina-lines"},
  {"name": "Porta Capena, Rome", "lat": 41.8842, "lon": 12.4908, "section": "appia-pomptina-and-tiberina-lines"},
  {"name": "Tarracina (Terracina)", "lat": 41.2903, "lon": 13.2489, "section": "appia-pomptina-and-tiberina-lines"},
  {"name": "Capua (Santa Maria Capua Vetere)", "lat": 41.0844, "lon": 14.2500, "section": "appia-pomptina-and-tiberina-lines"},
  {"name": "Narnia (Narni)", "lat": 42.5183, "lon": 12.5150, "section": "appia-pomptina-and-tiberina-lines"},
  {"name": "Centumcellae (Civitavecchia)", "lat": 42.0928, "lon": 11.7897, "section": "real-places"}],
 "leadImage": {"file": "lead.svg",
  "caption": "The imagined Roman railways of Latium and Campania, AD 52–145, drawn over the real coast and rivers. Schematic; every line is invented.",
  "alt": lead_alt},
 "related": ["pre-steam-railways", "cornwall-first-railways", "tirisfal-glades"],
 "see_also": [
  {"id": "pre-steam-railways", "title": "Pre-steam railways", "note": "the real wooden and stone wagonways before the locomotive"},
  {"id": "cornwall-first-railways", "title": "Early railways of Cornwall", "note": "a real county’s tramroads and early lines"},
  {"id": "tirisfal-glades", "title": "Railways of Tirisfal Glades", "note": "another invented network, calibrated against real figures"}],
 "hatnote": "This article describes an invented railway. For the real history of rails before steam, see [[pre-steam-railways|Pre-steam railways]].",
 "ambox": [{"class": "fiction", "title": "Alternate history",
  "html": "This article describes an imagined railway in Rome, from the point of divergence of AD 42. Every date, length, cost and effect of the railway is invented {{F}}; the Roman economy, places and sources it is built on are real {{R}}. See <a href='#conflicts-and-open-points'>What is real and what is not</a>."}],
 "infobox": {"title": "Railways of Imperial Rome", "sub": "Imagined · alternate history, AD 42–568",
  "rows": [["Divergence", "Famine of AD 41–42; Claudius’s harbour at Portus"],
   ["First line", "Via Ferrea Portuensis, AD 52 {{F}}"],
   ["Track", "Grooved stone, then oak rail with iron strap {{F}}"],
   ["Gauge", "5 Roman feet, 1.48 m {{F}}"],
   ["Motive power", "Mules, horses, oxen and gravity {{F}}"],
   ["Lines", "Five in Italy: Portuensis, Ostiensis, Tiburtina, Appia-Pomptina, Tiberina-Flaminia"],
   ["#", "Network by AD 145"],
   ["Route length", "About 390 km in Italy {{F}}"],
   ["Portus to Rome", "8 hours, against 2–3 days by barge {{F}}"],
   ["Net load", "About 3.7 t per two-wagon train {{D}}"],
   ["Freight cost", "9.1 denarii per t-km; road wagon 34 {{F}}"],
   ["Toll income", "15–25 million sestertii a year {{F}}"],
   ["Ends", "Western lines abandoned after AD 568 {{F}}"]]},
 "events": [],
 "facts": ["the Diolkos, a grooved stone trackway across the Isthmus of Corinth, hauled ships overland for about six centuries?",
           "the emperor Vespasian turned down an engineer’s offer to haul columns cheaply, saying he must feed his poor commoners?",
           "the mound of Monte Testaccio in Rome is made of about 53 million broken olive-oil amphorae?",
           "in an imagined Rome, a railway from Portus lets a Praetorian cohort reach Capua in 18 hours instead of a week?"],
 "footer": "Imagined railway; real Roman baseline footnoted. Where sources differ, ranges are given."
}

# ---------------------------------------------------------------- write
d = REPO / 'content' / ID
extra = '''svg .sm-built.c1{stroke:var(--hot)} svg .sm-built.c2{stroke:var(--s2)} svg .sm-built.c3{stroke:var(--s1)} svg .sm-built.c4{stroke:var(--s4)} svg .sm-built.c5{stroke:var(--s3)}
'''
lib.write(ID, meta, body, T, figures, refs, lead)
(d / 'extra.css').write_text(extra)
print('written', ID)
