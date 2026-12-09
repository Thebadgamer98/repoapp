#!/usr/bin/env python3
"""Spec for content/passenger-train-motor-age: review of Gregory L. Thompson, The Passenger Train in the Motor Age (1993).
Run from repo root: python3 tools/passenger/passenger.py   (then thumbs -> render <id> -> merge -> events -> check -> shot)"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / 'dossiers'))
from lib import tbl, write, mkmap, esc
import charts as C
import geo as G
from tables_a import *
from tables_b import *
ID = 'passenger-train-motor-age'
TOWNS = {'SF': ('San Francisco', G.SF), 'OAK': ('Oakland', G.OAK), 'FRES': ('Fresno', G.FRES), 'BAK': ('Bakersfield', G.BAK), 'LA': ('Los Angeles', G.LA),
         'SLO': ('San Luis Obispo', G.SLO), 'SB': ('Santa Barbara', G.SB), 'SJ': ('San Jose', G.SJ), 'MOJ': ('Mojave', G.MOJ), 'BARS': ('Barstow', G.BARS),
         'SAC': ('Sacramento', G.SAC), 'STK': ('Stockton', G.STK), 'RENO': ('Reno', G.RENO), 'YUMA': ('Yuma', G.YUMA), 'NEED': ('Needles', G.NEED), 'SD': ('San Diego', G.SD),
         'COLT': ('Colton', G.COLT), 'RED': ('Redding', G.RED), 'RICH': ('Richmond', G.RICH), 'MOD': ('Modesto', G.MOD), 'MER': ('Merced', G.MER), 'MAD': ('Madera', G.MAD),
         'TUL': ('Tulare', G.TUL), 'VIS': ('Visalia', G.VIS), 'EXE': ('Exeter', G.EXE), 'PORT': ('Porterville', G.PORT), 'HAN': ('Hanford', G.HAN), 'COR': ('Corcoran', G.COR),
         'DEL': ('Delano', G.DEL), 'SOL': ('Soledad', G.SOL), 'GIL': ('Gilroy', G.GIL), 'SAL': ('Salinas', G.SAL)}

# ---------- maps ----------
def corridor(size, lead=False):
    lines = [(G.COAST, 'sm-river', 'Coast (approximate)'), (G.SP_COAST, 'sm-built', 'Southern Pacific Coast Line, about 470 mi'),
             (G.SP_VALLEY, 'sm-built m-light', 'Southern Pacific San Joaquin line, about 484 mi'), (G.HWY99, 'sm-new', 'State highway via Ridge Route, about 411-425 mi')]
    if not lead:
        lines += [(G.ATSF, 'sm-closed', 'Santa Fe via Barstow, 284 mi LA-Bakersfield'), (G.SURVEY, 'sm-prop', 'Santa Fe 1922 survey, 128 mi LA-Bakersfield')]
    keys = ['SF', 'LA', 'FRES', 'BAK', 'SLO'] if lead else ['SF', 'OAK', 'SJ', 'FRES', 'BAK', 'LA', 'SLO', 'SB', 'MOJ', 'BARS']
    anch = {'SF': 'end', 'OAK': 'start', 'SJ': 'end', 'FRES': 'start', 'BAK': 'start', 'LA': 'end', 'SLO': 'end', 'SB': 'end', 'MOJ': 'start', 'BARS': 'start'}
    towns = [(TOWNS[k][0], *TOWNS[k][1], anch[k], k in ('SF', 'LA'), -9 if k == 'OAK' else 0) for k in keys]
    key = [('sm-built', 'Southern Pacific, Coast Line'), ('sm-built m-light', 'Southern Pacific, San Joaquin'), ('sm-new', 'State highway (US 99)')]
    if not lead: key += [('sm-closed', 'Santa Fe via Barstow'), ('sm-prop', 'Santa Fe 1922 survey')]
    return mkmap(lines, towns, key, 'Schematic · California', size=size, kw=188 if not lead else 160, kpos='tl' if lead else 'tr', m=44 if lead else 52, shift=(30, 0) if lead else (14, 0))

lead = corridor(330, lead=True)
fig_map = corridor(360).replace('translate(10,10)', 'translate(166,12)').replace('class="lead-svg"', 'class="map"').replace('__ALT__', 'Schematic map of California between San Francisco and Los Angeles showing the two Southern Pacific routes, the state highway through Tejon Pass, the Santa Fe route via Barstow and the 1922 Santa Fe survey')
LEAD_ALT = 'Schematic map of California from San Francisco to Los Angeles. Two thin dark rail lines wind through the Coast and San Joaquin routes, and a heavy red state-highway line cuts straight across the mountains between Bakersfield and Los Angeles.'

# ---------- figure order (numbers assigned in this order; body placeholders must follow it) ----------
ORDER = ['usage', 'svmap', 'locals', 'map1880', 'map1915', 'autos', 'roads', 'sants', 'cost', 'pctinc', 'fares', 'fareyield', 'turn', 'own', 'pgl', 'pglmoney', 'fairbus', 'trainmiles', 'ltd', 'lasd', 'map', 'tare', 'daylightcost', 'carmile', 'ops']
N = {k: i + 1 for i, k in enumerate(ORDER)}
F = {}
SRC = 'Thompson 1993 {{R}}'

F['map'] = (f'<figure><figcaption><b>Figure {N["map"]}. Rails against the highway between the Bay Area and Los Angeles</b>The book’s central infrastructure complaint, redrawn schematically. The state highway went over Tejon Pass; the Southern Pacific went the long way round through Tehachapi, and the Santa Fe the longer way through Barstow.</figcaption>'
            + fig_map + '<div class="fsrc">Route lengths from ch. 1, 3, 4 and 6 {{R}}; geometry approximate {{I}}. Santa Fe 1922 survey: Los Angeles–Bakersfield, 128 mi, never built.</div></figure>')

def netmap(lines, keys, anch, key, size=360, kw=170, tr=(166, 12)):
    towns = [(TOWNS[k][0], *TOWNS[k][1], anch.get(k, 'start'), k in ('SF', 'LA')) for k in keys]
    svg = mkmap(lines, towns, key, 'Schematic · California', size=size, kw=kw, kpos='tl', m=58, shift=(6, 0))
    return svg.replace('translate(10,10)', f'translate({tr[0]},{tr[1]})').replace('class="lead-svg"', 'class="map"')

def mapfig(name, title, cap, svg, src, alt):
    return (f'<figure><figcaption><b>Figure {N[name]}. {title}</b>{cap}</figcaption>' + svg.replace('__ALT__', alt) + f'<div class="fsrc">{src}</div></figure>')

_alt = 'Schematic map of California railroads, redrawn for this article; geometry approximate'
_m1880 = netmap([(G.COAST, 'sm-river', 'Coast (approximate)'), (G.N1880_SP_TRUNK, 'sm-built', 'Central Pacific / Southern Pacific trunk'), (G.N1880_VALLEY, 'sm-built', 'San Joaquin Valley line'),
    (G.N1880_SOUTH, 'sm-built', 'Los Angeles to Yuma'), (G.N1880_COAST, 'sm-closed', 'Coast line, partial')],
    ['SF', 'SJ', 'SAC', 'RENO', 'FRES', 'BAK', 'LA', 'YUMA', 'SOL'],
    {'SF': 'end', 'SJ': 'end', 'SOL': 'end', 'SAC': 'end', 'OAK': 'start', 'RENO': 'end', 'COLT': 'start', 'YUMA': 'end', 'LA': 'end', 'STK': 'start', 'FRES': 'start', 'BAK': 'start', 'MOJ': 'start'},
    [('sm-built', 'Main lines by 1880'), ('sm-closed', 'Coast line, San Jose to Soledad')], kw=190, tr=(10, 12))
_m1915 = netmap([(G.COAST, 'sm-river', 'Coast (approximate)'), (G.N1915_SP_COAST, 'sm-built', 'SP Coast Line'), (G.N1915_SP_TRUNK, 'sm-built', 'SP trunk'), (G.N1880_VALLEY, 'sm-built', 'SP San Joaquin line'),
    (G.N1915_SP_NORTH, 'sm-built', 'SP Shasta route'), (G.N1915_SP_SOUTH, 'sm-built', 'SP Sunset route'), (G.N1915_ATSF_MAIN, 'sm-new', 'Santa Fe main line'), (G.N1915_ATSF_SD, 'sm-new', 'Santa Fe to San Diego'),
    (G.N1915_ATSF_VALLEY, 'sm-new', 'Santa Fe San Joaquin line'), (G.N1915_ATSF_MOJ, 'sm-new', 'Santa Fe Barstow to Bakersfield')],
    ['SF', 'SAC', 'RED', 'FRES', 'BAK', 'LA', 'SD', 'BARS', 'NEED', 'YUMA'],
    {'SF': 'end', 'OAK': 'end', 'RICH': 'start', 'SAC': 'end', 'RED': 'start', 'STK': 'end', 'FRES': 'end', 'BAK': 'end', 'LA': 'end', 'SD': 'end', 'BARS': 'end', 'NEED': 'start', 'YUMA': 'end'},
    [('sm-built', 'Southern Pacific'), ('sm-new', 'Santa Fe')], kw=140, tr=(10, 12))
_svm = netmap([(G.SV_SP_MAIN, 'sm-built', 'SP main line'), (G.SV_SP_EAST, 'sm-built m-light', 'SP east-side branches'), (G.SV_SP_WEST, 'sm-built m-light', 'SP west-side branches'), (G.SV_ATSF, 'sm-new', 'Santa Fe')],
    ['STK', 'MOD', 'MER', 'MAD', 'FRES', 'EXE', 'PORT', 'HAN', 'TUL', 'DEL', 'BAK'],
    {'STK': 'end', 'MOD': 'end', 'MER': 'end', 'MAD': 'end', 'FRES': 'end', 'VIS': 'end', 'EXE': 'start', 'PORT': 'start', 'HAN': 'end', 'COR': 'end', 'TUL': 'start', 'DEL': 'start', 'BAK': 'end'},
    [('sm-built', 'SP main line'), ('sm-built m-light', 'SP secondary lines'), ('sm-new', 'Santa Fe')], kw=150)
F['map1880'] = mapfig('map1880', 'California’s main rail lines, about 1880', 'Redrawn from the book’s account, not copied from its map: the trunk routes of the Central and Southern Pacific that the 1880s boom would build on. The Santa Fe was not yet in the state.', _m1880, 'Ch. 1 {{R}}; geometry approximate {{I}}.', _alt)
F['map1915'] = mapfig('map1915', 'Southern Pacific and Santa Fe in California, about 1915', 'Redrawn: the two railroads’ main routes at the peak of passenger service. The Santa Fe had a long valley line of its own, but its main line ran through Barstow.', _m1915, 'Ch. 1 {{R}}; geometry approximate {{I}}.', _alt)
F['svmap'] = mapfig('svmap', 'Passenger service in the San Joaquin Valley, 1915', 'A schematic of the towns the book says were served by local and through trains. Lines show which towns were linked, not track alignments.', _svm, 'Fig. 1.1 of the book described in ch. 1 {{R}}; routes drawn from the text and approximate {{I}}.', _alt)
yrs5 = [r[0] for r in T5]
F['usage'] = C.line(N['usage'], 'Southern Pacific traffic, 1899–1941', 'Usage indices for the Pacific Lines, 1913–14 = 100. Freight kept climbing; passenger-miles peaked in 1910–14 and never came back.', yrs5,
    [('Ton-miles', '1', [r[1] for r in T5], False), ('Passenger-miles', 'hot', [r[2] for r in T5], False)], 'Table 5 of the appendix {{R}}. No data for 1905, 1936 and 1937.', 0, 400, [0, 100, 200, 300, 400], xticks=[1900, 1910, 1920, 1930, 1940], right=70)
F['locals'] = C.gcols(N['locals'], 'Local and through trains in 1911 (Southern Pacific)', 'Per train-mile, in dollars. Thompson’s reconstruction suggests both kinds of train covered their costs in 1911.', ['Through trains\n(11.5 cars)', 'Local trains\n(5.8 cars)'],
    [('Gross revenue', '1', [3.07, 1.76]), ('Cost', '2', [1.78, 0.97]), ('Net', '3', [1.29, 0.79])], 'Table 1 and notes {{E}}. Cost scaled from the 1916 Western District figure of $1.16 per train-mile, cut 14% for prices.', fmt='{:.2f}', unit=' $/train-mile')
F['autos'] = C.line(N['autos'], 'Autos per 1,000 Californians, 1906–1933', 'Registered autos per thousand people. They multiplied more than a hundredfold in a generation, then dipped in the Depression.', [r[0] for r in T3],
    [('Autos / 1,000', '2', [r[3] for r in T3], False)], 'Table 3 {{R}} (source: Santa Fe Case exhibit 40). 1932 is not printed.', 0, 400, [0, 100, 200, 300, 400], xticks=[1906, 1910, 1915, 1920, 1925, 1930], right=62, tipfmt='{:g}')
F['roads'] = C.line(N['roads'], 'State and county highway spending, 1914–1933', 'Millions of current dollars a year. County roads led until the late 1920s; the state overtook them as the trunk system was rebuilt.', [r[0] for r in T4],
    [('County', '3', [r[3] for r in T4], False), ('State', '1', [r[2] for r in T4], False)], 'Table 4 {{R}}.', 0, 45, [0, 15, 30, 45], xticks=[1915, 1920, 1925, 1930], right=52, ytitle='$ millions', tipfmt='${:g}m')
F['cost'] = C.hbars(N['cost'], 'What one passenger train-mile cost, by method', 'Southern Pacific, dollars per train-mile. The same train looked cheap or dear depending on the accounting.',
    [('Out-of-pocket, early 1920s', .5, '$0.33–0.50', '1'), ('Out-of-pocket, mid-1930s', 1.0, '≈$1.00', '1'), ('Weidel: new Santa Fe diesel', .97, '$0.97 (all-in)', '5'),
     ('Day’s rule (60%), 1937', 1.41, '$1.41', '2'), ('Day + interest and taxes', 1.66, '$1.66', '2'), ('ICC fully allocated, 1937', 2.35, '$2.35', 'hot')], 'Thompson, chs. 3 and 6 {{R}}; Day’s 1.41 and 1.66 are {{D}} from his 60% rule applied to $2.35. Weidel’s figure is for a proposed Santa Fe train, not an SP train. Nine-car train.', lab_w=140)
F['pctinc'] = C.line(N['pctinc'], 'Rail passenger revenue as a share of California income', 'Southern Pacific plus Santa Fe, percent of estimated state income. Intrastate trains collapsed first and furthest.', [r[0] for r in T20],
    [('Intrastate', 'hot', [r[5] for r in T20], False), ('Interstate', '1', [r[7] for r in T20], False)], 'Table 20 {{R}}. Income is a conservative estimate using national GNP per head, so shares are probably overstated by Thompson’s own note {{E}}. 1939–40 not reported.', 0, 1.8, [0, .6, 1.2, 1.8], yfmt='{:.1f}%', xticks=[1911, 1920, 1930, 1941], right=64, tipfmt='{:.2f}%')
fares = [('1898–1918 avg', 2.2, '2.2¢', 'ink'), ('1918 federal control', 3.0, '3.0¢', 'ink'), ('Aug 1920 national', 3.6, '3.6¢', 'hot'), ('Dec 1933 West coach', 2.0, '2.0¢', '1'),
         ('Dec 1933 South coach', 1.5, '1.5¢', '1'), ('1934 Santa Fe LA–SD', 1.0, '1.0¢', '3'), ('1938 Santa Fe CA', 1.5, '1.5¢', '3')]
F['fares'] = C.hbars(N['fares'], 'Rail fare per passenger-mile, 1898–1938', 'Cents per mile, base one-way fares. The 1920 increase to 3.6 cents is the pivot of the book’s argument about the 1920s.', fares,
    'Ch. 2–5 {{R}}. 1898–1918 is “hovered around 2.2 cents” for twenty years. The 1938 Santa Fe fare was 1.5¢ per highway mile on coordinated bus–train service.', lab_w=128, scale=3.6)
F['fareyield'] = C.line(N['fareyield'], 'Fare yield per passenger-mile by region, 1922–1934', 'Cents actually collected, commuters excluded. Discounting cut yields everywhere; California’s intrastate yield fell furthest, by half.', [r[0] for r in T24],
    [('PRR/NYC/NH', '1', [round(r[1]*100, 2) for r in T24], False), ('East', 'ink', [round(r[2]*100, 2) for r in T24], False), ('South', '3', [round(r[3]*100, 2) for r in T24], False), ('West', '2', [round(r[4]*100, 2) for r in T24], False), ('Intra-Calif.', 'hot', [round(r[5]*100, 2) for r in T24], False)], 'Table 24 {{R}}. Intra-California yield fell from 3.0¢ to 1.5¢; Group 1 is the Pennsylvania, New York Central and New Haven.', 1, 4, [1, 2, 3, 4], yfmt='{:g}¢', xticks=[1922, 1926, 1930, 1934], right=76, tipfmt='{:.2f}¢')
F['sants'] = C.line(N['sants'], 'Intrastate passenger-miles, Santa Fe and Southern Pacific', 'Millions of passenger-miles inside California. The Santa Fe grew to 1913–14, then left; the Southern Pacific inherited the field in 1918–19.', [r[0] for r in T6],
    [('Southern Pacific', '1', [r[3] for r in T6], False), ('Santa Fe', '2', [r[2] for r in T6], False)], 'Table 6 {{R}}.', 0, 600, [0, 200, 400, 600], xticks=[1911, 1913, 1915, 1917, 1919], right=84, tipfmt='{:g} million')
F['turn'] = C.hbars(N['turn'], 'Average daily passengers per train, Santa Cruz and Salinas, Aug 1927', 'Nineteen trains, one month before the Southern Pacific replaced them with buses. Only five carried more than twenty passengers a day.',
    [(f'{t} · {r.replace("Del Monte Jct","Del Monte J.").replace("Santa Cruz","S. Cruz").replace("Watsonville","Watsonv.").replace("Pacific Grove","Pac. Grove")}', v, f'{v:g}') for t, r, v in T19], 'Table 19 (source: 32 RCC 332) {{R}}.', lab_w=150, scale=55, color='var(--s1)')
F['pgl'] = C.line(N['pgl'], 'Pacific Greyhound: cost and revenue per bus-mile', 'Current dollars. Revenue per mile held up even as fares fell, because buses ran fuller; costs fell faster still.', [r[0] for r in T13],
    [('Revenue', '1', [r[2] for r in T13], False), ('Cost', '2', [r[1] for r in T13], False)], 'Table 13 {{R}}; 1930 not reported, 1927–28 are predecessor companies. Net per bus-mile rose from $0.016 (1931) to $0.080 (1935), about fivefold {{D}}.', 0.15, 0.35, [.15, .25, .35], yfmt='${:.2f}', xticks=[1927, 1929, 1931, 1933, 1935], right=60, tipfmt='${:.3f}')
top = sorted(T14 + [(a, b, c, d, e) for a, b, c, d, e in T14_inter], key=lambda r: -r[3])[:12]
F['pglmoney'] = C.hbars(N['pglmoney'], 'Where Pacific Greyhound made its money, mid-1936', 'Net earnings by route over the sampled months, dollars. The corridors that paralleled the Southern Pacific and Santa Fe were the richest.',
    [(r[0], r[3], f'${r[3]:,}', 'hot' if 'SF-LA' in r[0] or 'LA-SD' in r[0] or 'Sacramento-LA' in r[0] else '1') for r in top], 'Table 14 {{R}} (cost = bus-miles × 1936 average cost per mile {{E}}). Red = intrastate trunk routes parallel to rail.', lab_w=148)
F['fairbus'] = C.line(N['fairbus'], 'Fare per mile by trip length, 1933', 'Cents per mile actually paid, weighted by rail passengers. On the West Coast rail and bus were within a cent of each other; in the East rail cost far more.', [r[0] for r in T16[:7]],
    [('East rail', 'hot', [r[3] for r in T16[:7]], False), ('West rail', '2', [r[1] for r in T16[:7]], False), ('West bus', '1', [r[2] for r in T16[:7]], False), ('East bus', '3', [r[4] for r in T16[:7]], False)],
    'Tables 9, 10 and 16 {{R}} (distance bands in miles). Source data: Federal Coordinator’s Passenger Traffic Report, 1935.', 1.5, 4.5, [1.5, 2.5, 3.5, 4.5], yfmt='{:g}¢', right=60, tipfmt='{:g}¢')
F['ltd'] = C.line(N['ltd'], 'Revenue per train-mile, Los Angeles–San Francisco, 1934–41', 'Dollars. Streamlining roughly doubled the Daylight’s take overnight; the luxury-only Lark did not respond.', T25_years,
    [('Daylight', 'hot', T25['Daylight (SF-LA)'], False), ('Lark', '1', T25['Lark'], False), ('San Joaquin', '3', T25['San Joaquin (steam)'], False), ('Golden Gate', '2', T25['Golden Gate (Santa Fe)'], False)],
    'Table 25 {{R}}. Golden Gate is Santa Fe incremental revenue assuming San Joaquin Valley was 70% of the LA–San Diego figure {{E}}; no train before 1938.', 0, 6, [0, 2, 4, 6], yfmt='${:g}', xticks=[1934, 1936, 1938, 1940], right=68, tipfmt='${:.2f}')
F['lasd'] = C.gcols(N['lasd'], 'A cheap fast train versus a neglected one', 'Passengers per year on two short corridors, before and after the late-1930s changes.', ['Los Angeles–\nSan Diego\n(Santa Fe)', 'Oakland–\nSacramento\n(Southern Pacific)'],
    [('1933', '1', [75000, 300000]), ('1939–41', 'hot', [500000, 200000])], 'Ch. 6 {{R}}. LA–San Diego 1941; Oakland–Sacramento 1939; both “about”. LA–SD fare cut to 1.0¢ per mile in mid-1934.', fmt='{:,.0f}')
F['tare'] = C.hbars(N['tare'], 'Dead weight per seat', 'Tons of train per seat. The first streamliners got near a ton; the second-generation trains gave it back.',
    [('Typical 1930s coach train', 2.1, '≈2.1 t', 'muted'), ('First-gen streamliner', 1.0, '<1 t', '3'), ('Southern Pacific Daylight', 2.3, '≈2.3 t', 'hot'), ('Santa Fe Golden Gate', 2.5, '≈2.5 t', 'hot')],
    'Ch. 6 {{R}}. “Generally weighing less than one ton per seat” is plotted at 1.0. Second-generation trains cost about three times the old trains they replaced.', lab_w=150, scale=2.7)
F['daylightcost'] = C.gcols(N['daylightcost'], 'The 13-car Daylight, per train-mile, 1938', 'Dollars. The train covered its own books but sat on far more equipment than a profitable service needs.', ['Daylight\nJan–Jul 1938'],
    [('Cost (SP accounts)', '2', [2.77]), ('Fully allocated (ICC, 1937)', 'hot', [3.35]), ('Gross revenue', '1', [5.37])], 'Ch. 6 {{R}}. The $3.35 is the 1937 ICC fully allocated cost for a 13-car train.', fmt='{:.2f}')
tr = [r for r in T22]
F['carmile'] = C.line(N['carmile'], 'Cost versus revenue per passenger car-mile', 'Southern Pacific Pacific Lines, deflated dollars. Costs fell; revenue fell faster, and the lines cross in the 1930s.', [r[0] for r in tr],
    [('Cost', '2', [r[4] for r in tr], False), ('Revenue', '1', [r[5] for r in tr], False)], 'Table 22 {{R}} (deflated by Thompson’s operating-cost index, 1926 = 1.00). Years shown are those the table prints.', .18, .38, [.2, .3], yfmt='${:.2f}', xticks=[1927, 1929, 1933, 1937, 1941], right=52, tipfmt='${:.2f}')
tm = {r[0]: r[1] for r in T11}; tm.update({r[0]: r[1] for r in T22})
yy = sorted(tm)
F['trainmiles'] = C.line(N['trainmiles'], 'Southern Pacific passenger train-miles', 'Thousands of train-miles a year, Pacific Lines. Halved by 1933, then restored by streamliners and war traffic.', yy,
    [('Train-miles', '3', [tm[y] / 1000 for y in yy], False)], 'Tables 11 and 22 {{R}}. 1931–32, 1934, 1938 and 1940 are not printed; the line bridges them. Units: millions.', 10, 25, [10, 15, 20, 25], yfmt='{:g}m', xticks=[1920, 1925, 1930, 1935, 1941], right=40, tipfmt='{:.1f} million')
ys = T23_years
F['ops'] = C.line(N['ops'], 'Passenger operating ratio, 1932–1941', 'Expenses as a percent of passenger revenue, ICC method. Over 100 means a loss. Only the commuter-heavy eastern roads came close to breaking even.', ys,
    [('Santa Fe', '2', T23['Santa Fe'], False), ('Union Pacific', '4', T23['Union Pacific'], False), ('Southern Pacific', 'hot', T23['Southern Pacific'], False), ('Pennsylvania', '1', T23['Pennsylvania'], False), ('New Haven', '3', T23['New Haven'], False)],
    'Table 23 {{R}} (source: Smith’s 1943 letter citing ICC/AAR). Burlington, Northern Pacific, Great Northern, New York Central, Long Island are in the table below.', 60, 150, [60, 100, 150], xticks=[1932, 1934, 1936, 1938, 1940], right=76, ref=(100, 'Break-even'), tipfmt='{:g}')

# ---------- diagrams ----------
own = (f'<figure><figcaption><b>Figure {N["own"]}. Who owned Pacific Greyhound Lines</b>From a one-third split in 1930 to Greyhound control by 1936, with the Southern Pacific left holding 39 percent.</figcaption>'
 '<svg viewBox="0 0 360 214" role="img" aria-label="Ownership of Pacific Greyhound Lines: one third each to Greyhound, Pickwick and Southern Pacific in 1930; by 1936 Greyhound 61 percent and Southern Pacific 39 percent">'
 '<style>.ob{fill:var(--panel);stroke:var(--ink2);stroke-width:1.4}.oh{fill:var(--wiki);stroke:var(--ink2);stroke-width:1.4}</style>'
 '<text x="85" y="14" text-anchor="middle" class="axis" style="fill:var(--muted)">1930</text><text x="275" y="14" text-anchor="middle" class="axis" style="fill:var(--muted)">1936</text>'
 '<rect x="10" y="22" width="150" height="30" class="ob"/><text x="85" y="42" text-anchor="middle" class="lbl" style="font-size:12px">Greyhound Corp. · ⅓</text>'
 '<rect x="10" y="62" width="150" height="30" class="ob"/><text x="85" y="82" text-anchor="middle" class="lbl" style="font-size:12px">Pickwick Corp. · ⅓</text>'
 '<rect x="10" y="102" width="150" height="30" class="ob"/><text x="85" y="122" text-anchor="middle" class="lbl" style="font-size:12px">Southern Pacific · ⅓</text>'
 '<rect x="200" y="22" width="150" height="50" class="ob"/><text x="275" y="42" text-anchor="middle" class="lbl" style="font-size:12px">Greyhound Corp. · 61%</text>'
 '<rect x="200" y="102" width="150" height="30" class="ob"/><text x="275" y="122" text-anchor="middle" class="lbl" style="font-size:12px">Southern Pacific · 39%</text>'
 '<path d="M160 37 L200 47 M160 77 L200 55 M160 117 L200 117" stroke="var(--hot)" stroke-width="1.6" fill="none"/>'
 '<text x="180" y="156" text-anchor="middle" class="sm-sub">1932: Greyhound buys Pickwick’s share after Pickwick fails,</text><text x="180" y="170" text-anchor="middle" class="sm-sub">resells part to Southern Pacific. Travis president, 1933.</text>'
 '</svg>'
 '<div class="fsrc">Ch. 4 {{R}}. Santa Fe was invited in and declined.</div></figure>')
F['own'] = own

# ---------- tables ----------
def row(*a): return list(a)
t_chap = tbl(['Ch.', 'Title', 'What it does', 'Pages'], [
 ['—', 'Introduction', 'Sets the three claims to be tested (rational managers, regulation, conspiracy)', '1–8'],
 ['1', 'Passenger Service and the Seeds of Decline, 1856–1920', 'Growth machines, rail geography, highways, jitneys', '9–38'],
 ['2', 'Management and Its Ability to Change, 1910–1920', 'Structure, cost accounting, ICC cost separation, USRA', '39–62'],
 ['3', 'Troubles during Prosperity, 1920–1929', '3.6¢ fare, auto boom, SP buses, Santa Fe retreat', '63–90'],
 ['4', 'Pacific Greyhound Lines and the Southern Pacific, 1929–1936', 'Bus merger and the conspiracy test', '91–112'],
 ['5', 'Rising Deficits in a Rebounding Market, 1930–1941', 'Depression, fare cuts, the Santa Fe Case, streamliners', '113–134'],
 ['6', 'What Went Wrong', 'Costing, tare weight, load factor, alignments', '135–151'],
 ['7', 'Conclusion', 'Verdict, hindsight, wider reading', '152–162'],
 ['App.', 'Appendix, Tables 1–28', 'Source tables and cost method', '165–199']], left=(0, 1, 2, 3))
t_tenets = tbl(['Explanation tested', 'Who holds it', 'Thompson’s finding'], [
 ['Rational managers did their best; demand simply left', 'Chandler; Hilton on Amtrak; Meyer and Oster on streamliners', 'Rejected. Managers treated passenger trains as freight advertising and misjudged how costs behaved {{R}}'],
 ['Regulation tied managers’ hands', 'Albro Martin, <i>Enterprise Denied</i>', 'Largely rejected. The ICC wanted fares raised in 1920 and let them fall in the 1930s; the California commission approved train cuts without comment {{R}}'],
 ['Rail–bus–GM conspiracy drove trains off', 'Bradford Snell, early 1970s', 'Rejected. Buses carried a different, poorer market; fares and traffic data do not fit collusion {{R}}'],
 ['What fits instead', 'Cochran (irrational elements), Simmons (Victorian cost ignorance)', 'False cost paradigm plus hostile business culture, plus under-invested main routes {{R}}']], left=(0, 1, 2))
t_tl = tbl(['Date', 'Event', 'Why it matters in the book'], [
 ['1861', 'Central Pacific incorporated', 'Starts the monopoly the business community later fights'],
 ['1885–87', 'Santa Fe reaches Los Angeles', 'Breaks San Francisco’s rate system; 1887 boom'],
 ['1897–1900', 'San Francisco & San Joaquin built; Santa Fe to SF in 1900', 'Valley gets a second railroad'],
 ['1909–10', 'State Highway Act ($18m, 3,082 mi); Hiram Johnson elected', 'Roads and regulation, both anti-railroad'],
 ['1915', 'Ridge Route opens', '125 mi, 45 mi shorter than the rail route'],
 ['Dec 1917', 'USRA takes control of railroads', 'Santa Fe quits local service; fares rise to 3¢'],
 ['1 Mar 1920', 'Railroads returned to private control', 'Aug 1920: 3.6¢ fare and Pullman surcharge'],
 ['1927–28', 'SP Motor Transport formed; Santa Cruz decision (Oct 1928)', 'Rail starts replacing locals with buses'],
 ['1 Jan 1929', 'Pacific Greyhound agreement signed', 'Operating mid-1930; Santa Fe declines to join'],
 ['1 Dec 1933', 'Western coach fare cut to 2¢', 'First systematic fare reduction'],
 ['Oct 1935', 'Santa Fe files bus and fare applications', 'Triggers the Santa Fe Case'],
 ['Mar 1937', 'New streamlined Daylight on a 9¾-hour run', 'Revenue per train-mile jumps; costs jump too'],
 ['Apr 1938', 'Commission rules for the Santa Fe', 'Business groups side with the challenger'],
 ['Jul 1941', 'San Joaquin Daylight begins', 'Late response to Golden Gate'],
 ['1942', 'Shasta line relocation completed', 'Shows what modern alignments could do']], left=(0, 1, 2))
t_cost = tbl(['Term', 'Meaning in the book'], [
 ['Operating ratio', 'Operating expenses ÷ revenue. SP’s was 53 in 1910 and 63 by 1916; passenger-only ratios above 100 mean a loss {{R}}'],
 ['Out-of-pocket (direct) cost', 'What management thought a train-mile added: crew and fuel at first, later maintenance too; about $0.33–0.50 early, ≈$1.00 by mid-1930s {{R}}'],
 ['Fully allocated cost', 'ICC method (from 1915) dividing every expense between freight and passenger; $2.35 per SP passenger train-mile in 1937 {{R}}'],
 ['Cross subsidy', 'Freight earnings covering passenger losses. The ICC opposed it; managers defended it as a social duty {{R}}'],
 ['Traffic-rejecting fare', 'McGinnis’s term for a fare high enough to stop people riding {{R}}'],
 ['Tare weight', 'Weight of the train itself per seat; high tare weight raises cost per passenger-mile {{R}}'],
 ['Load factor', 'Share of seats actually sold; Pacific Greyhound ≈55–60%, SP Daylight 34% in 1933 and 1936 {{R}}'],
 ['Section 4 case', 'ICC rule on long-haul/short-haul rates that pushed railroads to find costs for freight rates {{R}}']], left=(0, 1))
t1911 = tbl(['', 'Through trains', 'Local trains'], [
 ['Average length (cars)', '11.5', '5.8'], ['Train-miles, millions', '6.0', '9.7'], ['Gross revenue per train-mile', '$3.07 {{E}}', '$1.76 {{E}}'],
 ['Cost per train-mile', '$1.78 {{E}}', '$0.97 {{E}}'], ['Net per train-mile', '$1.29 {{E}}', '$0.79 {{E}}'], ['Operating ratio', '58 {{E}}', '55 {{E}}'],
 ['Net revenue, $ millions', '≈7.7 {{E}}', 'almost the same {{E}}']], left=(0,))
t_ratio = tbl(['Region (FY1916)', 'Freight OR', 'Passenger OR', 'Revenue / train-mile', 'Expense / train-mile', 'Avg cars'],
              [[k, f'{v[0]}', f'{v[1]}', f'${v[2]:.2f}', f'${v[3]:.2f}', f'{v[4]}'] for k, v in T2.items()], left=(0,))
t_sfsp = tbl(['', 'Southern Pacific', 'Santa Fe'], [
 ['Position in California', 'Regulated near-monopoly with a “social contract”', 'Challenger from Chicago'],
 ['Local trains', 'Kept to 1927, then replaced by company buses', 'Cut by more than half in mid-1918; token daily gas-electric service later {{R}}'],
 ['Prestige trains', 'Daylight (1923), Lark, Overland, Sunset Limited', 'Saint and Angel (1911–1918), Chief (1926), California Limited'],
 ['Key 1920s investment', '$50m programme of 1923, some to block rivals; Carquinez bridge ($12m, 1930)', 'LA–Chicago main line; surveyed but did not build LA–Bakersfield'],
 ['Passenger revenue 1920→1929', '−55% total (−41% intrastate) {{R}}', '−45% total (−55% intrastate) {{R}}'],
 ['Passenger OR, 1933 → 1941', '110 → 105', '139 → 110'],
 ['1930s bet', 'Streamliner Daylight, Pullman, air conditioning', '1.0–1.5¢ fares, diesel Golden Gate and San Diegan, bus network']], left=(0, 1, 2))
t_fare = tbl(['Market (1933)', 'Air mi', 'Rail pax/day', 'Bus pax/day', 'Rail ¢/mi', 'Bus ¢/mi'], [[a, str(b), f'{c:,}', f'{d:,}', f'{e*100:.1f}', f'{f*100:.1f}'] for a, b, c, d, e, f in T9_mk + T10_mk], left=(0,))
t_17 = tbl(['West Coast market, 1933', 'Rail fare', 'Bus fare', 'Rail pax/day', 'Bus pax/day', 'Bus situation'], [[a, f'${d:.2f}', f'${e:.2f}', str(f), str(g), h] for a, b, c, d, e, f, g, h in T17], left=(0, 5))
t_pgl_sp = tbl(['', 'Pacific Greyhound', 'Southern Pacific'], [
 ['Load factor, 1936', '≈55–60% ({{R}}; 60% against Daylight)', '34% on the Daylight (1933, 1936) {{R}}'],
 ['Cost per vehicle-mile', '20.5¢ per bus-mile, 1935 (14.9¢ direct, 5.6¢ overhead) {{R}}', '$2.35 per train-mile (ICC, 1937) {{R}}'],
 ['Return on assets', '≈30% on $5,616,721 (1935) {{R}}', 'Passenger OR between 105 and 119 in every year 1932–41, a loss each year {{R}}'],
 ['Response to falling fares', 'Fill buses; cost per mile fell', 'Add cars; revenue per car-mile fell'],
 ['Cost data', 'Per-route monthly statistics', 'Net revenue kept for one streamliner in 1937 {{R}}'],
 ['Investment unit', 'Superbus $13,600 vs $11,400 old model {{R}}', '≈$2,800 per seat Daylight vs ≈$1,400 economy design {{R}}']], left=(0, 1, 2))
t_speed = tbl(['Segment', 'c.1921–23 mph (trains)', 'c.1930 mph (trains)', 'c.1940 mph (trains)'], [[a, f'{b} ({c})' if b else '—', (f'{d} ({e})' if d else '—'), (f'{f} ({g})' if f else '—')] for a, b, c, d, e, f, g in T12], left=(0,))
t_or = tbl(['Passenger OR'] + [str(y) for y in T23_years], [[k] + [str(v) for v in vs] for k, vs in T23.items()], left=(0,))
t_t8 = tbl(['US Class 1 steam railroads', '1920', '1929'], [
 ['Passengers, millions', '1,235', '780'], ['Intercity coach, millions', '749', '294'], ['Pullman and parlor, millions', '39', '29'], ['Commuter, millions', '447', '457'],
 ['Passenger-miles, millions', '46,800', '31,100'], ['Coach passenger-miles', '26,500', '10,100'], ['Pullman passenger-miles', '14,300', '14,100'],
 ['Avg Pullman trip (mi)', '367', '486'], ['Avg coach trip (mi)', '35', '34']], left=(0,))
t_sub = tbl(['Route replaced by buses', 'Date', 'Trains off', 'Buses on'], [[a, b, str(c), str(d)] for a, b, c, d in T18], left=(0, 1))
t_tr14 = tbl(['PGL route, part of 1936', 'Revenue', 'Cost', 'Net', 'Share of net'], [[a, f'${b:,}', f'${c:,}', f'${d:,}', f'{e}%'] for a, b, c, d, e in T14[:8] + T14_inter[:4]]
      + [[a, f'${b:,}', f'${c:,}', f'(${-d:,})', f'{e}%'] for a, b, c, d, e in T14_loss]
      + [['Intrastate subtotal', '$2,209,575', '$1,561,382', '$648,193', '58.59%'], ['Interstate subtotal', '$1,781,530', '$1,334,053', '$447,477', '40.45%'], ['Grand total (incl. other)', '$4,370,143', '$3,263,804', '$1,106,339', '100%']], left=(0,))
t_agency = tbl(['Agency', 'Sales 1924', 'Sales, last 12 months', 'Decline'], [[a, f'${b:,}', f'${c:,}', f'{d}%'] for a, b, c, d in T15] + [['Total', '$58,869', '$24,432', '58.5%']], left=(0,))
t_cs = tbl(['Case', 'Date', 'What happened', 'Lesson in the book'], [
 ['The Saint and the Angel', '1911–Jan 1918', 'Santa Fe overnight SF–LA trains, 17 hr against the Lark’s 14; 40–50 passengers each; killed 6 Jan 1918', 'Santa Fe judged an inferior route a lost cause'],
 ['Vallejo, Santa Rosa, Calistoga', '1922; 1929', '61 SP employees ($131,000 payroll) protested buses; the Vallejo network went to buses in 1929', 'Buses saved an operating centre’s cost, not just train-miles'],
 ['Santa Cruz certificate', 'Oct 1928', 'Commission let a railroad bus line compete with an established operator', 'Frightened Travis and Wren into the Greyhound merger'],
 ['LA–San Diego', '1931–41', '2.3¢ → 2.0¢ → 1.0¢; 75,000 → ≈500,000 passengers a year', 'Short intercity markets responded to fare and speed'],
 ['The Daylight', '1923–41', '12 hr (1923), 9¾ hr (1937); $4.71 → $3.87 → $4.88 per train-mile', 'Speed sold, but 13 cars and 2.3 t per seat cost more'],
 ['Texas streamliners', '1937', 'Houston–Dallas, ≈$1.50 per train-mile; cities ≈300,000 each', 'Prestige investment in a market too small'],
 ['The Lark', '1941', 'Ultra-luxury cars, same 12-hr schedule; no revenue gain; air competing', 'Luxury did not buy time'],
 ['Shasta Dam line', '1925–42', 'State-located 32-mi bypass, $17.5m, 5,100° of curvature removed (72%), 33 minutes saved', 'What modern alignments could do'],
 ['Santa Fe Trailways', '1938–', 'Took ≈half the bus traffic in its markets, cut PGL revenue up to 40%, lost money', 'Method mattered more than technology']], left=(0, 1, 2, 3))
t_cast = tbl(['Person', 'Role in the story'], [
 ['W. E. “Buck” Travis', 'Bus entrepreneur; California Transit; Pacific Greyhound president from 1933'],
 ['Carl Wickman', 'Founder of Greyhound; chairman of Pacific Greyhound’s board, 1930–32'],
 ['Charles Wren', 'Pickwick Stages; led the largest US bus system in 1926'],
 ['Felix S. McGinnis', 'SP passenger traffic manager (1925), vice president passenger traffic (1929)'],
 ['William Sproule / A. D. McDonald', 'SP presidents (1911–29 / 1930s–40s); the “social contract” and Santa Fe Case'],
 ['Lee D. Jones', 'SP superintendent of transportation; ran SP Motor Transport; Pacific Greyhound general manager'],
 ['Clarence Day', 'SP Bureau of Transportation Research; regression costing; the 60% rule'],
 ['Louis D. Brandeis', 'ICC special counsel, 1914 cost-accounting argument'],
 ['Max O. Lorenz', 'ICC economist: costs rise with traffic'],
 ['Allan Matthew', 'Santa Fe counsel in the Santa Fe Case'],
 ['E. P. Ripley', 'Santa Fe president; ended the Saint and Angel'],
 ['Charles E. Smith', 'New Haven vice president; 1943 letter warning the AAR']], left=(0, 1))
tables = {'t1': t_chap, 't2': t_tenets, 't3': t_tl, 't4': t_cost, 't5': t1911, 't6': t_ratio, 't7': t_sfsp, 't8': t_fare, 't9': t_17, 't10': t_pgl_sp, 't11': t_speed,
          't12': t_or, 't13': t_t8, 't14': t_sub, 't15': t_tr14, 't16': t_agency, 't17': t_cs, 't18': t_cast}
figures = {k: v for k, v in F.items() if v}
figures['own'] = own
import json

def fg(k): return '{{figure:%s}}' % k
def FN(k): return f'Figure {N[k]}'

refs = [
 {'n': 1, 'html': 'Thompson, Gregory Lee. <i>The Passenger Train in the Motor Age: California’s Rail and Bus Industries, 1910–1941</i>. Columbus: Ohio State University Press, 1993 (Historical Perspectives on Business Enterprise Series). Type: Primary for this review. Useful for: every number and claim attributed to the book; text file supplied by William, read in full including all 28 appendix tables; endnotes and index skimmed only.'},
 {'n': 2, 'html': 'Railroad Commission of California. <i>Santa Fe Case</i>, Applications 20710 et al. (1935–38), decision 41 RCC 239. 17,000 pages of transcript and 850 exhibits. Type: Primary (regulatory case file), as cited by Thompson. Useful for: Pacific Greyhound statistics, testimony of Travis, Jones, McGinnis, Day and Weidel, Tables 3, 4, 6, 13–15, 17, 20.'},
 {'n': 3, 'html': 'Interstate Commerce Commission. <i>Pullman and Parlor Car Surcharges</i> (1925), Docket 14785, 95 ICC 469. Type: Primary, as cited by Thompson. Useful for: the Santa Fe study showing about a third of Chicago–California revenue came from coach riders; the surcharge ruling.'},
 {'n': 4, 'html': 'Interstate Commerce Commission. <i>Passenger Fares and Surcharges</i> (1936), Docket 26550, 214 ICC 174. Type: Primary, as cited by Thompson. Useful for: Table 24 (fare yields) and the 1936 eastern fare reduction.'},
 {'n': 5, 'html': 'Interstate Commerce Commission. <i>Western Passenger Fares</i> (1915), I&S Docket 600, 37 ICC 1; and the <i>Five Percent Case</i> (1915), Docket 5860, 31 ICC 351. Type: Primary, as cited by Thompson. Useful for: the 1915 order to separate freight and passenger costs.'},
 {'n': 6, 'html': 'U.S. Office of the Federal Coordinator of Transportation. <i>Passenger Traffic Report</i>. Washington, 1935. Type: Primary (government), as cited by Thompson. Useful for: Tables 9, 10 and 16 (1933 bus and rail fares and traffic), coach load factors, and the southern fare experiments.'},
 {'n': 7, 'html': 'Coverdale & Colpitts. Study of streamlined train earnings, c. 1937–41. Type: Primary (consultant), as cited by Thompson. Useful for: the claim that the Daylight and Santa Fe San Diego and Golden Gate trains were highly profitable.'},
 {'n': 8, 'html': 'Smith, Charles E. Letter to R. V. Fletcher, 1 September 1943, in the Pennsylvania Railroad records, Hagley Museum and Library. Type: Primary, as cited by Thompson. Useful for: Table 23 and the wartime warning about passenger policy.'},
 {'n': 9, 'html': 'Meyer, John R., and others. Study of passenger burden for the Association of American Railroads, mid-1950s; Ladd, Dwight (Harvard Business School, c. 1956); Friedlaender, Keeler and Spady (1970s–80s). Type: Secondary, as cited by Thompson. Useful for: later checks of the ICC cost formula (ch. 6).'},
]

body = '''<p><b><i>The Passenger Train in the Motor Age: California’s Rail and Bus Industries, 1910–1941</i></b> is a 1993 business-history monograph by <b>Gregory L. Thompson</b> of Florida State University, published by the Ohio State University Press.{{r:1}} It asks why American passenger trains lost money long before airlines mattered, and answers from California, where the Southern Pacific, the Santa Fe and Pacific Greyhound Lines left unusually complete records in a single 17,000-page regulatory case.{{r:1,2}} Thompson’s verdict is that the railroads were not simply beaten by the car. They carried the wrong costs in their heads, treated passenger service as freight advertising, and left their trunk routes to rot while the state built highways beside them.{{r:1}}</p>

<h2>The book</h2>
<h3>Scope and sources</h3>
<p>The text covers 1856 to 1941, with weight on 1910–41. Its spine is the <b>Santa Fe Case</b>, heard by the California Railroad Commission from 1935 to 1938: the Santa Fe applied for a statewide bus network and promised streamliners to compete with the Southern Pacific, which owned 39 percent of Pacific Greyhound.{{r:1,2}} The case file ran to 17,000 pages of transcript and 850 exhibits, and Thompson supplemented it with Interstate Commerce Commission case files, railroad annual reports, employee magazines, timetables and private collections.{{r:1}}</p>
<h3>Structure</h3>
{{table:t1}}
<h3>Three explanations the book sets out to test</h3>
<p>Thompson challenges three standard accounts of why the passenger train declined.{{r:1}}</p>
{{table:t2}}
<p>His own account: after about 1910 California’s development interests, who wanted cheap and plentiful transport, got regulation, subsidised roads and steamships; managers answered with a siege mentality and a false view of costs; and the 3.6-cent fare of 1920 drove away everyone who did not have to ride.{{r:1}}</p>

<h2>California at the peak, 1897–1914</h2>
<h3>The passenger boom</h3>
<p>Between 1897 and 1910 California passenger traffic tripled and freight doubled; Southern Pacific passenger-miles tripled from 1899 to 1910 with a steady average trip of about 75 miles.{{r:1}} The state had 8,368 miles of steam and 2,382 miles of electric railway by 1914, and Californians spent more than $9.40 a head on Southern Pacific and Santa Fe intercity trains in 1911 against a national $7.02 for all intercity trains {{R}}.{{r:1}} Under E. H. Harriman the Southern Pacific poured $247 million into its plant between 1900 and 1912, more than half what had been spent on the whole 9,441-mile system up to 1900.{{r:1}}</p>
{{figure:usage}}
{{figure:svmap}}
<p>Passenger traffic was mostly local. About fifty steam locals ran for every luxury limited, and of about 20 million passenger train-miles a year across the Southern Pacific’s Portland–El Paso system, local trains made up 50 percent, Bay Area suburban trains 19 percent and mainline limiteds just 31 percent.{{r:1}} In the San Joaquin Valley some secondary lines carried more trains, and more passengers, than the main line, though trains ran at only 20 to 25 miles an hour.{{r:1}}</p>
<h3>Did locals lose money?</h3>
<p>Not in 1911, Thompson estimates. Using fully allocated costs from the 1916 ICC separation, adjusted for prices, he reconstructs the Southern Pacific’s train economics: through trains netted about $1.29 a mile and locals $0.79, and because locals ran 9.7 million train-miles to the through trains’ 6.0 million, each class contributed roughly $8 million.{{r:1}}</p>
{{figure:locals}}
{{table:t5}}
<h3>Why the railroads were hated</h3>
{{figure:map1880}}
{{figure:map1915}}
<p>The first chapter argues that hostility from California’s growth interests, more than the 1906 Hepburn and 1910 Mann-Elkins Acts, explains the post-1910 turn.{{r:1}} The Central Pacific’s rate structure favoured San Francisco; Los Angeles boosters felt the arrival of the main line in 1876 brought little growth; the Santa Fe’s direct line in 1885–87 broke the pattern and set off the “Pullman car migration” of 1887, when the Southern Pacific carried 120,000 people to Los Angeles and sixty new towns were platted in three years.{{r:1}} The lesson communities took was that prosperity needed rail competition and low rates.{{r:1}} Los Angeles built its harbour at San Pedro (1897) and its Owens Valley aqueduct, and by 1910 had more than 500,000 people in the county.{{r:1}}</p>
<p>In 1910 Hiram Johnson ran for governor on a single promise, to kick the Southern Pacific out of politics, campaigning in a red Locomobile; his insurgents created a strong five-member Railroad Commission in 1911 (in office March 1912).{{r:1}} The Union Pacific–Southern Pacific merger was broken up in 1912, and the Justice Department’s 1914 suit over the Central Pacific lasted until 1923.{{r:1}}</p>

<h2>Roads, autos and buses before 1920</h2>
<p>The State Highway Act of 1909 authorised $18 million for 3,082 miles, and in 1910 it only just passed, with southern California voting three to one against and the Bay Area for.{{r:1}} Thompson reads the vote as an urban, San Francisco-led project rather than a popular enthusiasm for cars.{{r:1}} But ownership soared, from 3 autos per thousand people in 1906 to 15 in 1910 and 150 by 1920, and voters approved $15 million more in 1916 (four to one) and $40 million in 1919.{{r:1}}</p>
{{figure:autos}}
{{figure:roads}}
<p>The Highway Commission’s policy was free roads laid as directly as possible between big cities, ignoring intermediate towns.{{r:1}} Its showpiece, the <b>Ridge Route</b> over Tejon Pass (1915), was 125 miles, 45 miles shorter than the rail route and 50 miles shorter than the old dirt road; the state engineer noted that stages beat the train between Los Angeles and Bakersfield even with a lunch stop.{{r:1}}</p>
<p>Buses grew from the “interurban jitney”. George Tatterson ran Ripon–Manteca–Stockton by 1910; the Railroad Commission counted about 500 interurban jitneys in 1915 and more than 1,700 in 1917.{{r:1}} The Auto Truck and Stage Act of 1917 put them under the commission, which then refused certificates that duplicated existing service, creating regional monopolies.{{r:1}} By 1920 seven regional bus systems existed, and buses carried about 117 million passenger-miles, a sixth of the intrastate rail volume.{{r:1}}</p>

<h2>How managers saw costs</h2>
<h3>The fixed-cost belief</h3>
<p>From the 1850s to the 1930s railroad managers counted about 75 percent of their costs as fixed overhead, so extra traffic at any rate above fuel and crew looked like profit.{{r:1}} The Southern Pacific’s management told itself the story with the <b>operating ratio</b> and gross revenue per train-mile, and until the 1920s it knew only crew and fuel costs for a given train, about a tenth of the cost of running the railroad.{{r:1}} Without net figures per train it could not tell whether a good train made money.{{r:1}}</p>
<h3>Evidence the managers ignored</h3>
<p>Albert Fink found in the 1870s that more than 60 percent of Louisville & Nashville costs varied with traffic; Max Lorenz (1907, and later for mainline densities) found nearly all costs variable; and Louis Brandeis in 1914 told the ICC that railroads “do not know the cost of any of the services which they furnish”.{{r:1}} In 1915 the ICC ordered the railroads to separate freight and passenger costs, and the first separation, for 1916, showed passenger operating ratios of 74 nationally and 77 in the Western District.{{r:1,5}}</p>
{{table:t6}}
<p>The railroads resisted, in part because they feared cost data in shippers’ hands; the commission quoted their argument that cost accounting would give “dangerous instruments to children”.{{r:1}} Pennsylvania Railroad lawyer George Stuart Patterson defended cross subsidy as a duty to less fortunate areas.{{r:1}}</p>
<h3>Passenger service as advertising</h3>
<p>The London <i>Times</i> reporter Edwin Pratt wrote in 1900 that leading trains were “little more than traveling advertisements”; John Droege wrote in 1916 that American carriers “made service their watchword instead of profits”.{{r:1}} At the 1916 peak passenger revenue was about a quarter of all US railroad revenue and 36 percent of the Southern Pacific’s.{{r:1}} Passenger trains were not mainly run for profit, and the Southern Pacific’s 1911 “social contract” with California’s elites under president William Sproule kept heavily used trains running whether or not they paid.{{r:1}}</p>
<p>The Santa Fe was less sentimental. It expanded intrastate service 45 percent in train-miles between 1911 and 1916, then cut it, and its failed overnight Saint and Angel (17 hours to the Lark’s 14, with 40–50 passengers each) died on 6 January 1918.{{r:1}}</p>
{{figure:sants}}

<h2>The 1920s: a decade of mistakes</h2>
<h3>War, fares and a 3.6-cent ceiling</h3>
<p>Federal control raised fares from about 2.2 cents to 3 cents a mile and wages by 62.5 percent over 1916.{{r:1}} The railroads came back on 1 March 1920 with a passenger operating ratio of 86 and freight at 98, so there was no profit to cross-subsidise with.{{r:1}} Under the Transportation Act of 1920, with ICC blessing, the fare went to 3.6 cents in August 1920, plus a Pullman surcharge of about half a cent a mile that the railroads kept.{{r:1,3}}</p>
{{figure:pctinc}}
{{figure:fares}}
<p>Revenue held up for a year and then fell. Between 1920 and 1929 Southern Pacific and Santa Fe passenger revenues fell 55 and 45 percent; US coach passengers fell 61 percent and US coach passenger-miles 62 percent in the same years, while the average coach trip stayed at 35 miles {{D}}.{{r:1}} Thompson reads this as price-sensitive riders of every distance leaving, not just short-haul locals, and the Santa Fe found that about a third of its Chicago–California revenue in 1921 came from coach passengers riding all 2,000 miles.{{r:1,3}}</p>
{{table:t13}}
{{figure:fareyield}}
<p>By the end of the decade only trains between big cities held up: in 1933 the busiest western route outside commuting was San Francisco–Sacramento (92 miles), as New York–Philadelphia (91 miles) was in the East.{{r:1}}</p>
<h3>Two railroads, two strategies</h3>
{{table:t7}}
<p>The Southern Pacific’s real commitment was not to profit. It kept trains for “presence”, attacked buses politically until 1923, then formed Southern Pacific Motor Transport in 1927 and replaced branch-line trains with its own buses.{{r:1}} It won its application against an established Santa Cruz bus operator in October 1928, which sent a shiver through the two big independents, Pickwick’s Charles Wren and California Transit’s Buck Travis.{{r:1}}</p>
<h3>Out-of-pocket costing and the abandoned local</h3>
<p>The trains management dropped were those whose gross fell below out-of-pocket cost. On one day in 1923 the overnight Lark weighed 710 tons, cost $0.39 a mile on management’s books and grossed $4.82; the San Francisco–San Luis Obispo local No. 24 weighed 156 tons, cost $0.33 and grossed $0.67; yet the ICC’s fully allocated cost was about $2.50 a train-mile.{{r:1}} Management’s estimate of out-of-pocket cost rose to about $1.00 by the late 1920s, and trains it abandoned grossed under $0.50, roughly ten passengers or fewer.{{r:1}}</p>
{{figure:cost}}
{{figure:turn}}
<p>The Santa Cruz and Salinas trains show how thin the bottom of the market was: of nineteen trains in August 1927 only five carried more than twenty passengers a day, and the commission passed the abandonments without controversy.{{r:1}} A related table in the appendix shows rural bus agencies in Fresno county losing 58.5 percent of their ticket sales by the time Greyhound dropped them.{{r:1}}</p>
{{table:t16}}
<h3>Investments in the wrong place</h3>
<p>In 1923 the Southern Pacific announced $50 million of new track after beating the Central Pacific suit, but some of it, such as the Phoenix line (about 150 miles after buying the El Paso & Southwestern in 1924) and the connection to Oregon, bought political goodwill and not traffic.{{r:1}} Between 1916 and 1935 it put only $7.7 million into the Coast Line and $8.3 million into the San Joaquin Line, the two routes between its biggest markets.{{r:1}} The Santa Fe surveyed a 128-mile Los Angeles–Bakersfield line in 1922 and bought land near Tejon Pass, a route about forty miles shorter than the Southern Pacific’s Coast Line, estimated by Thompson at $50–60 million. The Southern Pacific answered by double-tracking Tehachapi (about $8.8 million), and the Santa Fe dropped it.{{r:1}} Meanwhile 70 or so steel coaches for the Peninsula commuter run and eight Overland Limited train sets ($3 million, 1926) added expense.{{r:1}}</p>
<p>By 1929 the Southern Pacific’s passenger operating ratio had improved from 88 to 84, helped by the bus conversions, and McGinnis believed rail service had adjusted to the automobile.{{r:1}}</p>

<h2>Pacific Greyhound and the conspiracy test</h2>
<h3>How the merger happened</h3>
<p>The Santa Cruz decision pushed Travis to sell California Transit to the Chicago holding company that became the Greyhound Corporation (October 1928); he then proposed a single California bus company. On 1 January 1929 the Greyhound Corporation, Pickwick and the Southern Pacific agreed, and the Santa Fe declined; the operating company began in mid-1930, each partner owning a third.{{r:1}} Its management was largely ex-Southern Pacific, including president T. B. Wilson and general manager Lee Jones, who gave up twenty-two years of seniority.{{r:1}}</p>
{{figure:own}}
<p>Pacific Greyhound barely survived 1931; Pickwick went bankrupt in 1932, and General Motors loans saved the Greyhound Corporation.{{r:1}} Travis took over, putting his own people on top but keeping the railroad bureaucracy below, and “changed the spots” on the ex-railroad men: his ideal was relentless cost-consciousness, and the company ran full schedules all year even when it lost money for the first four months of every year.{{r:1}}</p>
<h3>Why the buses made money</h3>
<p>The results are striking: net earnings of $0.016 a bus-mile in 1931 became $0.080 in 1935, a return of about 30 percent on $5,616,721 of assets, even as average fares fell from 3.1 cents a mile in 1929 to 1.8 in 1936.{{r:1}} Load factor was kept near 55 to 60 percent, passengers per bus rose 60 percent between 1931 and 1935, and the 20.5 cents of cost per bus-mile (1935) split into 14.9 cents of direct cost and 5.6 cents of overhead.{{r:1}} The monthly statistics gave managers revenue by route and trip; superintendent T. Finkbohner turned buses round in 15 to 60 minutes and kept drivers earning their mileage pay.{{r:1}}</p>
{{figure:pgl}}
<p>The Superbus, designed by Dwight Austin and built by General Motors’ Yellow Coach, carried more people per ton for $13,600 against $11,400 for the old model; 50 entered Pacific Greyhound service in 1936.{{r:1}} Pacific Greyhound’s own passenger-miles (estimated from average fares) grew from about 203 million in 1931 to 455 million in 1936.{{r:1}}</p>
{{figure:pglmoney}}
<h3>Why it was not a conspiracy</h3>
<ul>
<li><b>Different passengers.</b> Pacific Greyhound’s own surveys show a typical 1936 San Joaquin Valley bus of eighteen people with only one on a hop of under fifty miles and four or five riding all the way between Los Angeles and San Francisco; many riders boarded at stops trains did not serve.{{r:1}}</li>
<li><b>Trains won head-to-head.</b> In the important corridors, more people rode the train than the bus even where the bus was faster or more frequent; between San Francisco and Sacramento, 857 rode rail daily in 1933 and 27 rode the bus.{{r:1,6}}</li>
<li><b>Fares do not fit collusion.</b> Bus fares matched or exceeded rail fares in important California markets, and Pacific Greyhound pegged its fares to rail’s.{{r:1}}</li>
<li><b>Growth, not substitution.</b> After the 1 July 1936 bus fare cut (San Francisco–Los Angeles from $8.00 to $6.25), the valley bus route’s gross rose 32.2 percent, yet Southern Pacific passenger revenue rose 13 percent against the same months of 1935.{{r:1}}</li>
<li><b>Few diverted riders.</b> Optional-routing agreements drew about fifty rail passengers a month on the Stockton route, and 0.3 percent of eligible Fresno–Los Angeles riders; the 77 daily substitute-bus schedules the railroad still paid for in 1936 carried an average of five passengers each.{{r:1}}</li>
<li><b>GM did not enforce exclusivity.</b> Pacific Greyhound bought 195 buses from January 1929 to 1933 and only 72 were Yellow Coaches; it bought all-Yellow Coach from 1934, when the Superbus programme began.{{r:1}}</li>
</ul>
{{table:t10}}
{{table:t9}}
{{figure:fairbus}}
<p>Thompson also describes wildcat sedan operators carrying 60–150 passengers a day against Pacific Greyhound’s 300–400 and the Southern Pacific’s 500–600 between San Francisco and Los Angeles; they undercut with a $4.00 fare after Pacific Greyhound’s $6.25 and survived until 1942.{{r:1}} Scrip books at 1.4 cents a mile, aimed at travelling salesmen in mid-1936, sold 180 in three months, proving that commercial travellers would not give up their cars.{{r:1}}</p>
<h3>Where the buses did replace trains</h3>
<p>Between 1927 and 1935 the Southern Pacific replaced rail service with buses on thirty-odd routes in California and Oregon, mostly through its own bus subsidiary and then Pacific Greyhound.{{r:1}}</p>
{{table:t14}}

<h2>The 1930s: fares, streamliners and the Santa Fe Case</h2>
<h3>Collapse</h3>
<p>Between 1929 and 1933 California business activity fell 56 percent; intrastate rail revenue fell 64 percent and interstate 68 percent, against a 60 percent national fall in rail revenue, while California auto registrations fell only 7 percent and intercity driving nationwide 11 percent.{{r:1}} Management read this as the Depression and waited for it to pass; Thompson reads it as people switching to cars they already owned.{{r:1}} The Southern Pacific cut train-miles, combined the West Coast and Owl, slowed the Daylight 45 minutes in 1931, and by 1935 had eliminated more than 40 percent of its 1929 train-miles.{{r:1}} Santa Fe’s traffic men even recommended abandoning every passenger train north of Barstow in 1933.{{r:1}}</p>
{{figure:trainmiles}}
<h3>Fare experiments</h3>
<p>On 1 December 1933 the western coach fare fell from 3.6 to 2.0 cents, and the Pullman surcharge ended.{{r:1}} The Southern Railway had found by 1932 that a fare of 1.5 cents on Winston-Salem–Goldsboro tripled passengers and raised gross revenue 68 percent; it cut systemwide to 1.5 cents (coach) in December 1933, and the federal coordinator found coach passenger-miles up 70 percent on southern roads and coach revenue up 8 percent in 1934 against 1931–33, while the East (high fares) saw revenue fall 18 percent and the West (2.0 cents) saw passenger-miles up only 4 percent and revenue down 26 percent.{{r:1,6}} The coordinator also found people believed driving cost about 1.2 cents a mile, which set a ceiling for coach fares.{{r:1,6}}</p>
<p>The Santa Fe tried it on its Los Angeles–San Diego line, cutting the fare from about 2.3 cents to 1.0 in mid-1934. Passenger-miles rose about 120 percent; after the 1935 San Diego exposition, passenger-miles settled at 2.8 times and revenue at about 40 percent above 1933, and the railroad paved its station gardens for parking.{{r:1}}</p>
<h3>The Santa Fe Case</h3>
<p>In October 1935 the Santa Fe filed with the commission for buses on a uniform 1.5 cents a mile of highway distance, plus two diesel streamliners each between Bakersfield and Oakland and between Los Angeles and San Diego; a through trip using bus, train and the new Bay Bridge would take nine and a half hours, three hours faster than the best Southern Pacific train.{{r:1,2}} The Southern Pacific and Pacific Greyhound felt betrayed: they had twice invited the Santa Fe to buy in, and they toured chambers of commerce arguing the plan would spread traffic thinner; every business group they approached backed the Santa Fe, including San Francisco’s Chamber of Commerce.{{r:1}} The commission ruled for the Santa Fe in April 1938.{{r:1}}</p>
<h3>Streamliners</h3>
<p>The Southern Pacific’s consultant had recommended lightweight motor trains in 1933, but it acted only after the Santa Fe’s filing. President A. D. McDonald rejected an economy design (about $1,400 a seat) in favour of a luxury steam-hauled train of about 500 seats; the new Daylight, which entered service in March 1937 on a nine-and-three-quarter-hour schedule, cost about $2,800 a seat against an estimated $2,300 for the Santa Fe’s proposal.{{r:1}} Revenue per train-mile jumped from $2.69 (old Daylight, 1936) to $4.88 (1938).{{r:1}}</p>
{{figure:ltd}}
<p>The Santa Fe’s Golden Gate and San Diegan service began in 1938. Intra-California revenue grew from $0.5 million in 1937 to $1.4 million in 1939 and $1.8 million in 1941, and the through fare from Los Angeles to San Francisco fell from $9.00 to $6.00 (1 July 1938).{{r:1}} Rail revenue per head in the Los Angeles–San Francisco area nearly doubled between 1934 and 1941, and Table 25 shows total train revenue indexed 195 against a population index of 117 and income at 212.{{r:1}}</p>
{{figure:lasd}}
<p>In 1938 the Southern Pacific’s own agents rode the Golden Gate, and McDonald concluded that it failed to cover costs but had scored a publicity coup that threatened Southern Pacific freight in the valley.{{r:1}} After the commission’s ruling the Southern Pacific began discontinuing losing services: local Pullman services and valley locals by the end of 1939, then its electric lines, after setting up the Interurban Electric Railway in January 1939 and applying to abandon it in March 1940; the last electric train ran in mid-1941, except for the Pacific Electric.{{r:1}} McDonald’s 1940 statement about “ending the policy of cross subsidy” stands in contrast to his 1937 testimony that interurban service was “indispensable”.{{r:1}}</p>
<p>The expected payoff did not arrive. The Southern Pacific’s passenger operating ratio ran 107 (1934), 112 (1936), 118 (1937), 119 (1938), 109 (1939), 117 (1940) and 105 (1941); the Santa Fe’s was 145 in 1935 and fell to 123 by 1940.{{r:1}} In 1940 the Southern Pacific lost more money on 60 percent more passenger volume than in 1933.{{r:1}}</p>
{{figure:ops}}
{{table:t12}}

<h2>What went wrong</h2>
<h3>Costs behaved the way the ICC said</h3>
<p>Some critics in the 1950s and 60s said the ICC’s fully allocated cost overstated the deficit because passenger trains cost almost nothing at the margin. Thompson tests this with the Southern Pacific’s own costing history.{{r:1}} The company’s Bureau of Transportation Research, founded in 1920 for Section 4 cases, produced Clarence Day, a civil engineer who used regression analysis. In 1937 Day said the variable cost of an average train-mile was about 60 percent of the ICC’s fully allocated cost, which implied $1.41 of the $2.35 for 1937, or $1.66 with interest and taxes, and an extra car added about 15 cents.{{r:1}} Later studies, from the Harvard group (mid-1950s) to Friedlaender and Spady, concluded the ICC formula understated the true burden of a mainline passenger train.{{r:1,9}}</p>
<p>But the Southern Pacific could not or would not use the method. Asked in the Santa Fe Case, McGinnis admitted the company computed net revenue for only one train, the City of San Francisco; Day had done no passenger studies.{{r:1,2}} The state’s Edwards study of rail marginal costs, which Day and Lorenz supported, was allegedly killed by the Southern Pacific because shippers might use the results to demand rate cuts.{{r:1}}</p>
<h3>Dead weight and empty seats</h3>
<p>Railroads rarely recorded coach load factors: the federal coordinator’s 1933 survey was the first, and it showed most leading trains below 30 percent and the Daylight at 34 percent.{{r:1,6}} Pacific Greyhound kept 60 percent on the buses competing with the Daylight; had the Southern Pacific matched that, Thompson thinks, it might have had no passenger deficit.{{r:1}} And streamliners were not designed for low weight per seat: a typical nine-car coach train weighed about 2.1 tons a seat, the first-generation streamliners less than a ton, the Daylight about 2.3 and the Golden Gate 2.5.{{r:1}}</p>
{{figure:tare}}
<p>Analysing the Daylight on its own books, the 13-car train cost $2.77 per train-mile against gross revenue of $5.37 over the first seven months of 1938, a healthy margin, yet far from the best that lighter equipment might have earned; Thompson’s Figure 6.1, April 1938 gross earnings of major Southern Pacific trains, shows most mainline trains below the roughly $2.30 cost of a nine-car train.{{r:1}}</p>
{{figure:daylightcost}}
<p>Table 22 shows what happened across the fleet. Deflated cost per car-mile fell from $0.31 in 1927 to $0.22 in 1941, but revenue per car-mile fell faster, from $0.35 to $0.21, and the “resources needed to earn a dollar of revenue” rose from $0.89 to $1.18 by 1937.{{r:1}} The Southern Pacific added cars when passengers returned, and new streamliner cars carried 45–55 seats against 70–90 in the old coaches, so tare weight per seat rose.{{r:1}}</p>
{{figure:carmile}}
<h3>The wrong markets, the neglected markets</h3>
<ul>
<li><b>Too small.</b> The Houston–Dallas streamliners grossed only about $1.50 a train-mile; each city had about 300,000 people.{{r:1}}</li>
<li><b>Luxury, not speed.</b> The Lark was re-equipped in 1941 on an unchanged 12-hour schedule, and revenue did not respond; by 1937 United Airlines flew eight nonstop trips a day San Francisco–Los Angeles in two hours, and in 1933 about 10,000 air passengers had been 5 percent of the public-mode market.{{r:1}}</li>
<li><b>Neglected.</b> Oakland–Sacramento, the Southern Pacific’s busiest corridor, lost traffic from about 300,000 passengers in 1933 to about 200,000 in 1939 and never got air-conditioned cars before the war.{{r:1}}</li>
</ul>
<h3>Rails that no longer made sense</h3>
<p>The old routes ran slowly and roundabout: about fifty wasted miles out of Los Angeles over Tehachapi, fifteen out of San Francisco, with curves restricting trains to 20 miles an hour.{{r:1}} The new Ridge Route of 1933 shortened the 111-mile Los Angeles–Bakersfield drive to under three hours, and Pacific Greyhound expresses did it in about three and a half hours while Southern Pacific trains took six to seven.{{r:1}} The Cuesta Grade, a ten-minute drive that took 45 minutes, took five after the four-lane 1938 road.{{r:1}}</p>
{{figure:map}}
{{table:t11}}
<p>The only large modern alignment was the Shasta Dam relocation: a 32-mile line the state had surveyed in 1925, built by the Bureau of Reclamation and finished in 1942 at $17.5 million, removing 5,100 degrees of curvature (72 percent), saving five miles, allowing 60 mph where curves had held trains to 20, and cutting 33 minutes between Redding and Delta.{{r:1}} Thompson argues that similar work over Tejon and Altamont passes, along the 1922 Santa Fe survey, would have cut fifty to sixty miles from Bay Area–Los Angeles routes and many hours from schedules.{{r:1}}</p>

<h2>Case studies and cast</h2>
{{table:t17}}
{{table:t3}}
{{table:t18}}
{{table:t4}}

<h2>Assessment</h2>
<h3>What the book does well</h3>
<ul>
<li>It treats a regulatory case file as a source for business history, and uses Pacific Greyhound’s data against the conspiracy thesis rather than relying on assertion.{{r:1}}</li>
<li>It makes the economics visible: costs per train-mile, tare weight per seat, load factors and car-mile revenue are all quantified, and the book shows the operating ratio trend side by side with a rival mode’s.{{r:1}}</li>
<li>The appendix prints its working, with source exhibits cited for each table.{{r:1}}</li>
</ul>
<h3>Limits worth keeping in mind</h3>
<ul>
<li>The evidence is California and two railroads, and the author concedes that other regions may differ, although he suggests the pattern was probably national.{{r:1}}</li>
<li>The 1911 train profitability and the Day-based cost argument depend on Thompson’s own reconstruction, which is why the numbers in this article are tagged E; they are plausible, not audited.{{r:1}}</li>
<li>The Santa Fe Case is adversarial testimony: Travis, McGinnis and Day were each defending a position when they gave the numbers.{{r:1}}</li>
<li>Pacific Greyhound’s ≈30 percent return rests on route-level costs estimated by multiplying bus-miles by a company-wide average cost per mile (Table 14), so route comparisons are indicative.{{r:1}}</li>
<li>Airlines are discussed lightly, in keeping with the 1941 cut-off.</li>
</ul>

<h2>Legacy</h2>
<p>Thompson’s conclusion is that a profitable niche remained for rail passenger service after the car market saturated about 1930, but the railroads’ culture and costing prevented them from finding it.{{r:1}} The book ends with Charles E. Smith, a New Haven vice president, who wrote in 1943 that railroad passenger thinking was “fallacious, shallow and emotional” and that “the investor in the railroads is usually the forgotten man”; the Association of American Railroads would not discuss it, and the industry went on to plan almost a billion dollars of streamliners.{{r:1,8}} Averell Harriman credited streamliners with changing the public’s attitude to railroads, which Thompson accepts as a real but costly benefit.{{r:1}}</p>

<h2>Conflicts and open points</h2>
<h3>Where the book disagrees with itself</h3>
<ul>
<li><b>When the Daylight’s fare fell.</b> Chapter 3 says the basic one-way fare was cut in 1929 (restoring $4.60 a train-mile); the conclusion says 1927.{{r:1}}</li>
<li><b>“55 percent”.</b> The Southern Pacific lost 55 percent of total passenger revenue 1920–29 and the Santa Fe lost 55 percent of its intrastate revenue; both appear in the same passage, so reading them together is easy to get wrong.{{r:1}}</li>
<li><b>1937 versus 1938 cost.</b> The 1937 ICC fully allocated cost is $2.35 for a nine-car train in chapter 6 text and $2.36 deflated in Table 22; 1938 is “about $2.30”.{{r:1}}</li>
</ul>
<h3>Checked against the page scans</h3>
<ul>
<li>The appendix tables behind the charts were checked against the scanned pages after the OCR text proved unreliable in places. Tables 3, 11, 18, 21 and 24 now match the printed pages; the earlier “lost leading digit” worries turned out to be OCR-only.</li>
<li>Printed blanks stay blank: Table 12 has no c.1930 speed for Saugus–Burbank Junction or Oakland–Sacramento, and Table 3 has no row for 1932.</li>
<li>Table 5 prints “na” for 1905, 1936 and 1937.</li>
<li>Table 18 in the scan lists Santa Cruz–Watsonville Junction as 4 trains replaced by 4 buses and ends with Los Angeles–Santa Paula (13 January 1935).</li>
</ul>
<h3>Gaps and cautions</h3>
<ul>
<li>The endnotes (about 30 pages) and index were skimmed, not read in full.</li>
<li>The book’s own maps, drawn figures and seventeen photograph plates are not reproduced. The maps here are original redrawings from the text, with approximate geometry; the charts are redrawn from the appendix tables.</li>
<li>Table 9’s FPC figure for San Francisco–Sacramento includes an estimated 100,000 trips on the Sacramento Northern; the Southern Pacific’s own count is 212,000 trips.{{r:1,6}}</li>
</ul>
'''

for k in N: body = body  # placeholders already literal
meta = {
 "id": ID, "title": "The Passenger Train in the Motor Age", "shortDesc": "Thompson's 1993 study of California's rail decline",
 "kicker": "Railway History · California, 1910–1941",
 "blurb": "A 1993 business history of why California's Southern Pacific and Santa Fe lost money on passenger trains while Pacific Greyhound earned 30 percent on buses. Blame falls on cost ignorance, tare weight and neglected main routes, not on regulation or a General Motors plot.",
 "region": "United States", "era": "1910–1941", "kind": "Book review",
 "tags": ["california", "southern pacific", "santa fe", "pacific greyhound", "greyhound", "1910-1941", "passenger trains", "buses", "streamliners", "daylight", "santa fe case", "thompson"],
 "categories": ["Rail transport in California", "Passenger rail transport in the United States", "Bus transport in the United States", "Southern Pacific Transportation Company", "Transport books"],
 "spatial": False, "coords": None, "places": [],
 "leadImage": {"file": "lead.svg",
   "caption": "The corridor at the heart of the book: two Southern Pacific rail routes (dark) and the state highway across Tejon Pass (red) between San Francisco and Los Angeles. Schematic.",
   "alt": LEAD_ALT},
 "related": ["central-pacific", "key-system", "san-jose-streetcars", "bart"],
 "see_also": [
  {"id": "central-pacific", "title": "Central Pacific Railroad", "note": "the 1861 company that became the Southern Pacific monopoly the book begins with"},
  {"id": "key-system", "title": "Key System", "note": "the East Bay rival to the Southern Pacific’s electric lines"},
  {"id": "san-jose-streetcars", "title": "San Jose streetcars", "note": "one of the street railways the Southern Pacific sold in 1940"}],
 "ambox": [{"title": "About the figures", "html": "Review of the book from the supplied text and page scans, including all 28 appendix tables; the endnotes and index were only skimmed. Tags: <b>R</b> printed in the book (including testimony), <b>E</b> Thompson’s own estimate, <b>D</b> arithmetic done for this article, <b>I</b> inference. Checks against the page scans are listed under <a href='#conflicts-and-open-points'>Conflicts and open points</a>."}],
 "infobox": {"title": "The Passenger Train in the Motor Age", "sub": "Book, 1993",
  "rows": [["Author", "Gregory L. Thompson"], ["Publisher", "Ohio State University Press, Columbus, 1993 {{R}}"], ["ISBN", "0-8142-0609-3 {{R}}"], ["Scope", "California, 1910–1941; roots from 1856"], ["Main case", "Santa Fe Case, 1935–38: 17,000 pages, 850 exhibits {{R}}"],
   ["Pacific Greyhound return", "≈30% on $5.6m (1935) {{R}}"], ["SP passenger OR", "105–119, 1932–41 {{R}}"], ["Fare, Aug 1920", "3.6¢ per mile {{R}}"], ["Autos / 1,000, 1910→1930", "15 → 340 {{R}}"]]},
 "events": [
  {"date": "1914-02-11", "text": "The Justice Department sues the Southern Pacific to separate it from the Central Pacific; it will not win its case against the suit until 1923."},
  {"date": "1918-01-06", "text": "The Santa Fe’s overnight Saint and Angel San Francisco–Los Angeles trains make their last run."},
  {"date": "1920-03-01", "text": "US railroads return to private control after federal operation."},
  {"date": "1927-05-29", "text": "The Southern Pacific first replaces rail service with buses, on the Santa Cruz–Felton and Felton–Boulder Creek branches."},
  {"date": "1929-01-01", "text": "Greyhound, Pickwick and the Southern Pacific formally agree to form Pacific Greyhound Lines."},
  {"date": "1933-12-01", "text": "The western coach fare falls from 3.6 to 2.0 cents a mile."},
  {"date": "1936-07-01", "text": "Pacific Greyhound cuts its San Francisco–Los Angeles bus fare from $8.00 to $6.25."},
  {"date": "1938-07-01", "text": "The Santa Fe starts coordinated bus and rail service between Los Angeles and San Francisco at 1.5 cents a mile."}],
 "facts": ["The Southern Pacific’s passenger operating ratio was above 100 in every year from 1932 to 1941?", "Pacific Greyhound earned a return of about 30 percent on its assets in 1935 while the railroads carrying the same passengers lost money?", "A typical 1930s coach train weighed about 2.1 tons per seat, and the Southern Pacific’s new Daylight about 2.3?"],
 "footer": "Built Dec 2026 from the supplied text of the 1993 book. Maps are redrawn schematics; charts redraw the book’s appendix tables."
}
write(ID, meta, body, tables, figures, refs, lead.replace('__ALT__', LEAD_ALT))
print('ok', len(body.split()), 'words')
