#!/usr/bin/env python3
"""Writes lead.svg, figures/ and tables/ for content/pre-steam-railways (body.html, article.json, refs.json are hand-edited).
Run from repo root: python3 tools/presteam/figs.py"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'dossiers'))
import lib
from lib import tbl, bars, mkmap, esc
D = ROOT / 'content' / 'pre-steam-railways'

def w(rel, s):
    p = D / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)

# ---- lead map (schematic, Britain) ----
act = [([(53.768, -1.545), (53.790, -1.553)], 'sm-built lead-thick', 'Middleton Railway, 1758 Act'),
       ([(51.4596, -0.1939), (51.3742, -0.1065)], 'sm-built lead-thick', 'Surrey Iron Railway, 1801 Act'),
       ([(55.598, -4.50), (55.547, -4.6775)], 'sm-built lead-thick', 'Kilmarnock and Troon Railway, 1808 Act')]
other = [([(52.953, -1.22), (52.95, -1.26)], 'sm-new', 'Wollaton Wagonway, 1604'),
         ([(54.88, -1.70), (54.93, -1.62)], 'sm-new', 'Tanfield Wagonway, 1725-26'),
         ([(51.76, -3.38), (51.644, -3.326)], 'sm-new', 'Penydarren Tramroad, 1802-04'),
         ([(51.62, -3.94), (51.57, -3.98)], 'sm-new', 'Oystermouth Railway, 1804-07'),
         ([(55.95, -2.92), (55.97, -2.97)], 'sm-new', 'Tranent-Cockenzie Waggonway, 1722')]
towns = [('Middleton, Leeds', 53.77, -1.545, 'end', True),
         ('Surrey Iron Railway', 51.42, -0.15, 'end', True, 0),
         ('Kilmarnock & Troon', 55.57, -4.60, 'end', True),
         ('Wollaton', 52.95, -1.24, 'start', False),
         ('Tanfield', 54.905, -1.66, 'start', False),
         ('Penydarren', 51.70, -3.35, 'end', False),
         ('Tranent', 55.96, -2.95, 'start', False)]
lead = mkmap(act + other, towns,
             [('sm-built lead-thick', 'Railways authorised by Act'), ('sm-new', 'Other early wagonways and tramroads')],
             'Schematic · Britain', kw=178, kpos='bl', m=58, shift=(18, 0), vs=1.0)
w('lead.svg', lead)

# ---- figures ----
f1 = bars(1, 'What one horse could haul', 'Approximate load in tons, by type of road.',
          [('Unmade road', 1, '≈ 1 t'), ('Wooden wagonway', 2.65, '≈ 2.7 t (1 chaldron)'), ('Iron plateway or edge rail', 10, '8–10 t')],
          'Figures are rounded estimates and vary with gradient and wagon design.{{r:1,24}}')
w('figures/fig1.html', f1)
G = [('Boston Beacon Hill (1795)', 610), ('Alloa (1766)', 991), ('Lake Lock (1798)', 1035), ('Little Eaton (1795)', 1067), ('Budweis–Linz (1825)', 1106),
     ('Combe Down, Bath (1730)', 1143), ('Kilmarnock & Troon (1808)', 1219), ('Wollaton (1604)', 1245), ('Surrey Iron Railway (1801)', 1270),
     ('Penydarren (1802)', 1321), ('Killingworth (1814)', 1422), ('Stockton & Darlington (1825)', 1435), ('Wylam (c. 1748)', 1524)]
f2 = bars(2, 'No standard gauge before the 1820s', 'Track gauge in millimetres for some early lines.',
          [(n, v, f'{v:,} mm') for n, v in G], 'Gauges are as usually reported; early wooden lines were laid by eye and varied along their length.{{r:1,10,12,14,21}}')
w('figures/fig2.html', f2)
f3 = bars(3, 'Surrey Iron Railway tolls, 1803', 'Statutory toll in pence per ton per mile.',
          [('Chalk, bricks, lime, manure', 2, '2d'), ('Coal, stone, corn, timber', 3, '3d'), ('General merchandise', 6, '6d')],
          'Tolls were set in the company\'s Act and paid by independent carriers.{{r:12,13}}')
w('figures/fig3.html', f3)

# ---- tables ----
t1 = tbl(['Date', 'Event'], [
 ['c. 3807 BC', 'Sweet Track built across the Somerset Levels.{{r:4,5}}'],
 ['c. 600 BC', 'Diolkos paved ship trackway built at Corinth.{{r:2,3}}'],
 ['1515', 'Hohensalzburg\'s Reisszug first documented.{{r:7}}'],
 ['1556', 'Agricola\'s <i>De re metallica</i> illustrates the guided mine wagon.{{r:6}}'],
 ['1 Oct 1604', 'Agreement for the Wollaton Wagonway, Nottinghamshire.{{r:8}}'],
 ['1725–26', 'Tanfield Wagonway and Causey Arch, County Durham.{{r:9}}'],
 ['9 Jun 1758', 'Royal Assent to the Middleton Railway Act.{{r:10,11}}'],
 ['1767', 'First cast-iron rails laid at Coalbrookdale.{{r:1}}'],
 ['1798', 'Lake Lock Rail Road opens near Wakefield.{{r:16}}'],
 ['21 May 1801', 'Surrey Railways Act passed.{{r:12,13}}'],
 ['26 Jul 1803', 'Surrey Iron Railway opens to Croydon.{{r:12}}'],
 ['21 Feb 1804', 'Trevithick\'s locomotive runs at Penydarren.{{r:1,25}}'],
 ['25 Mar 1807', 'Fare-paying passengers begin on the Oystermouth Railway.{{r:17}}'],
 ['27 May 1808', 'Kilmarnock and Troon Railway Act passed.{{r:14,15}}'],
 ['1812', '<i>Salamanca</i> enters service at Middleton.{{r:10,26}}'],
 ['27 Sep 1825', 'Stockton and Darlington Railway opens.{{r:27}}'],
], left=(0, 1))
w('tables/t1.html', t1)
t2 = tbl(['Claim', 'Strongest claimant', 'Qualification'], [
 ['First railway in Britain', 'Wollaton Wagonway (1604)', 'The earliest documented overland wooden railway in Britain; guided mine wagons and ancient stone trackways came earlier elsewhere.{{r:1,8}}'],
 ['First railway authorised by an Act of Parliament', 'Middleton Railway (1758)', 'Authorised in its own private Act, but it remained a colliery line rather than a public carrier.{{r:10,11}}'],
 ['First public railway', 'Lake Lock Rail Road (1798)', 'Open to any carrier on payment of a toll; its powers came from an inclosure Act. The Surrey Iron Railway followed in 1803.{{r:12,16}}'],
 ['First public railway company incorporated by its own Act', 'Surrey Iron Railway (1801)', 'A toll railway for independent carriers, built under a dedicated Act and never intended for passengers.{{r:12,13}}'],
 ['First railway Act in Scotland', 'Kilmarnock and Troon (1808)', 'Scotland\'s first railway authorised by Parliament; the Tranent–Cockenzie line of 1722 was earlier but unauthorised.{{r:14,15,21}}'],
 ['First fare-paying passengers', 'Oystermouth Railway (1807)', 'Horse-drawn carriages under a rental agreement with the proprietors.{{r:17}}'],
 ['First steam locomotive run', 'Penydarren (1804)', 'A single successful trial that broke the plates; Middleton (1812) was the first regular, commercial steam service.{{r:1,10,25}}'],
], left=(0, 1, 2))
w('tables/t2.html', t2)
t3 = tbl(['', 'Middleton Railway', 'Surrey Iron Railway', 'Kilmarnock and Troon'], [
 ['Act', '31 Geo. 2 c. 22 Pr.; Royal Assent 9 Jun 1758', '41 Geo. 3 c. xxxiii; 21 May 1801', '48 Geo. 3 c. xlvi; 27 May 1808'],
 ['Promoter', 'Charles Brandling', 'Company of subscribers', 'Marquess of Titchfield (later 4th Duke of Portland)'],
 ['Engineer', 'Richard Humble (wagonway)', 'William Jessop; resident engineer George Leather', 'William Jessop'],
 ['Route', 'Middleton colliery to Casson Close, Leeds', 'Wandsworth (Thames) to Croydon, with a Hackbridge branch', 'Kilmarnock to Troon harbour'],
 ['Length', 'about 3½ mi', '8¼ mi main line', '9¾ mi'],
 ['Track', 'Wooden rails; iron edge rails from c. 1799', 'Cast-iron L-section plates on stone blocks', 'Cast-iron L-section plates on stone blocks'],
 ['Gauge', '4 ft 1 in', '4 ft 2 in', '4 ft'],
 ['Opened', '1758', '26 Jul 1803', '1811–12'],
 ['Character', 'Private colliery line', 'Public toll railway', 'Colliery line carrying other traffic and passengers'],
 ['Later', 'Steam from 1812; now a heritage railway', 'Closed 31 Aug 1846', 'Converted to edge rails in the 1840s'],
], left=(0,))
w('tables/t3.html', t3)
t4 = tbl(['Track type', 'Period', 'Description'], [
 ['Grooved stone', 'c. 600 BC', 'Parallel wheel grooves cut in paved limestone (Diolkos).'],
 ['Mine plankway', 'c. 1500–1700s', 'Twin planks with a central slot; an iron guide pin under the wagon kept it on course.'],
 ['Wooden wagonway', '1604–c. 1800', 'Oak or beech rails on cross sleepers, with flanged wheels; a replaceable wearing rail was often laid on top.'],
 ['Iron-plated wood', '1767 onwards', 'Cast-iron strips fixed to the top of wooden rails to resist wear.'],
 ['L-section plateway', '1790s–1830s', 'Cast-iron plates with an upstand, carrying plain wheels; used by Outram and Jessop on stone blocks.'],
 ['Cast-iron edge rail', '1789 onwards', 'Fishbelly-profile bars carrying flanged wheels, seated in chairs on stone blocks.'],
 ['Rack rail', '1812–1830s', 'Edge rail cast with teeth for Blenkinsop\'s locomotive pinion.'],
 ['Wrought-iron rail', '1820 onwards', 'Rolled rails patented by John Birkinshaw; far less brittle than cast iron.'],
 ['Granite rail', '1820', 'Cut stone with a rebate for the wheel (Haytor Granite Tramway).'],
], left=(0, 1, 2))
w('tables/t4.html', t4)
t5 = tbl(['Locomotive', 'Date', 'Line', 'Notes'], [
 ['Penydarren', '1804', 'Penydarren Tramroad', 'Trevithick; hauled iron and men about 9¾ miles; broke the plates.{{r:25}}'],
 ['<i>Catch Me Who Can</i>', '1808', 'Euston Square circuit', 'Trevithick\'s public demonstration; derailed when a rail broke.{{r:25}}'],
 ['<i>Salamanca</i>', '1812', 'Middleton Railway', 'Matthew Murray to John Blenkinsop\'s rack design; two cylinders; commercial service.{{r:10,26}}'],
 ['<i>Puffing Billy</i>', '1813–14', 'Wylam Waggonway', 'William Hedley; smooth-wheel adhesion; now at the Science Museum.{{r:28}}'],
 ['<i>Blücher</i>', '1814', 'Killingworth Wagonway', 'George Stephenson\'s first locomotive.{{r:27}}'],
 ['<i>The Duke</i>', 'c. 1817', 'Kilmarnock and Troon', 'Stephenson design; first steam locomotive in Scotland; plates broke.{{r:14,18}}'],
 ['<i>Locomotion No. 1</i>', '1825', 'Stockton and Darlington', 'Robert Stephenson and Company.{{r:27}}'],
], left=(0, 1, 2, 3))
w('tables/t5.html', t5)
print('ok')
