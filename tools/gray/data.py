# gazetteer (lat, lon)
G = dict(
 london=(51.515,-0.13), kx=(51.532,-0.124), euston=(51.528,-0.134), padd=(51.515,-0.176), waterloo=(51.503,-0.113), liverpoolst=(51.518,-0.081), stp=(51.532,-0.126), charingx=(51.508,-0.124),
 peterborough=(52.575,-0.250), doncaster=(53.522,-1.139), york=(53.958,-1.093), darlington=(54.521,-1.548), durham=(54.779,-1.581), newcastle=(54.968,-1.617), berwick=(55.774,-2.0), edinburgh=(55.952,-3.190),
 glasgow=(55.859,-4.258), carlisle=(54.890,-2.933), preston=(53.757,-2.707), crewe=(53.089,-2.433), stafford=(52.803,-2.120), rugby=(52.379,-1.251), mk=(52.034,-0.774), watford=(51.663,-0.396),
 birmingham=(52.478,-1.899), wolverhampton=(52.588,-2.119), coventry=(52.4,-1.514), manchester=(53.477,-2.231), liverpool=(53.407,-2.978), warrington=(53.390,-2.597), lancaster=(54.049,-2.808), oxenholme=(54.305,-2.744), penrith=(54.662,-2.757), beattock=(55.33,-3.46), carstairs=(55.69,-3.68),
 leeds=(53.795,-1.548), sheffield=(53.378,-1.462), derby=(52.916,-1.464), nottingham=(52.947,-1.146), leicester=(52.632,-1.125), kettering=(52.397,-0.73), bedford=(52.135,-0.479), luton=(51.882,-0.41), hull=(53.744,-0.347), scarborough=(54.278,-0.404), selby=(53.784,-1.066), malton=(54.136,-0.797), huddersfield=(53.648,-1.785), chesterfield=(53.235,-1.42),
 skipton=(53.958,-2.02), settle=(54.068,-2.278), appleby=(54.58,-2.48), hawick=(55.42,-2.79), galashiels=(55.62,-2.81), tweedbank=(55.60,-2.73),
 bristol=(51.449,-2.581), parkway=(51.514,-2.54), swindon=(51.565,-1.785), reading=(51.459,-0.972), didcot=(51.611,-1.243), bath=(51.378,-2.357), taunton=(51.023,-3.103), exeter=(50.729,-3.543), plymouth=(50.378,-4.143), truro=(50.263,-5.054), penzance=(50.121,-5.532), falmouth=(50.147,-5.065), newtonabbot=(50.531,-3.600),
 cardiff=(51.476,-3.179), newport=(51.589,-2.999), swansea=(51.625,-3.941), gloucester=(51.865,-2.238), cheltenham=(51.898,-2.0), 
 holyhead=(53.31,-4.63), chester=(53.196,-2.88), rhyl=(53.319,-3.49), bangor=(53.222,-4.136), shrewsbury=(52.712,-2.75),
 norwich=(52.627,1.307), ipswich=(52.05,1.144), colchester=(51.9,0.89), chelmsford=(51.737,0.468), harwich=(51.945,1.255), manningtree=(51.945,1.05), cambridge=(52.194,0.137),
 dover=(51.126,1.305), ashford=(51.143,0.876), folkestone=(51.08,1.17), tonbridge=(51.19,0.27), ebbsfleet=(51.442,0.321),
 portsmouth=(50.797,-1.108), southampton=(50.907,-1.413), woking=(51.318,-0.557), basingstoke=(51.268,-1.087), guildford=(51.237,-0.574), haslemere=(51.088,-0.71), salisbury=(51.07,-1.806), bournemouth=(50.727,-1.864), brighton=(50.829,-0.141), gatwick=(51.156,-0.161), oxford=(51.753,-1.27),
 middlesbrough=(54.578,-1.234), aberdeen=(57.143,-2.098), dundee=(56.457,-2.97), inverness=(57.48,-4.224), perth=(56.39,-3.44), sunderland=(54.905,-1.38), stoke=(53.0,-2.18), bradford=(53.79,-1.75), stirling=(56.119,-3.936),
)
def P(*names): return [G[n] for n in names]

# Modern mainlines. gray = corridor id served (or None = not on Gray's plan)
MODERN = [
 dict(id='ecml', name='East Coast Main Line', opened='1844–50', gray='c1 c4', pts=P('kx','peterborough','doncaster','york','darlington','durham','newcastle','berwick','edinburgh')),
 dict(id='wcml', name='West Coast Main Line (Euston–Glasgow)', opened='1837–48', gray='c1 c2 c5', pts=P('euston','watford','mk','rugby','stafford','crewe','warrington','preston','lancaster','oxenholme','penrith','carlisle','beattock','carstairs','glasgow')),
 dict(id='wcml-bham', name='Rugby–Birmingham–Stafford', opened='1838–52', gray='c11a', pts=P('rugby','coventry','birmingham','wolverhampton','stafford')),
 dict(id='mml', name='Midland Main Line', opened='1840–70', gray='c8 c1', pts=P('stp','luton','bedford','kettering','leicester','derby','chesterfield','sheffield','leeds')),
 dict(id='mml-nott', name='Leicester–Nottingham', opened='1840', gray='c8', pts=P('leicester','nottingham')),
 dict(id='settle', name='Settle–Carlisle line', opened='1876', gray='c1', pts=P('leeds','skipton','settle','appleby','carlisle')),
 dict(id='waverley', name='Waverley Route (closed 1969; Borders Railway reopened Edinburgh–Tweedbank 2015)', opened='1862 / closed 1969', gray='c1', closed=True, pts=P('carlisle','hawick','galashiels','edinburgh')),
 dict(id='eg', name='Edinburgh–Glasgow', opened='1842', gray='c3', pts=P('edinburgh','glasgow')),
 dict(id='gwml', name='Great Western Main Line to Bristol', opened='1841', gray='c14', pts=P('padd','reading','didcot','swindon','bath','bristol')),
 dict(id='gw-west', name='Bristol–Exeter–Plymouth–Penzance (+ Falmouth branch)', opened='1844–67', gray='c15', pts=P('bristol','taunton','exeter','newtonabbot','plymouth','truro','penzance')),
 dict(id='falbr', name='Truro–Falmouth branch', opened='1863', gray='c15', pts=P('truro','falmouth')),
 dict(id='lswr', name='West of England Main Line (Waterloo–Exeter)', opened='1840–60', gray='c15', pts=P('waterloo','woking','basingstoke','salisbury','exeter')),
 dict(id='portsmouth', name='Portsmouth Direct Line', opened='1859', gray='c16', pts=P('waterloo','woking','guildford','haslemere','portsmouth')),
 dict(id='dover', name='South Eastern main line to Dover', opened='1844', gray='c17', pts=P('charingx','tonbridge','ashford','folkestone','dover')),
 dict(id='hs1', name='High Speed 1 (St Pancras–Ashford)', opened='2003–07', gray='c17', pts=P('stp','ebbsfleet','ashford')),
 dict(id='ger', name='Great Eastern Main Line to Norwich', opened='1843–49', gray='c18', pts=P('liverpoolst','chelmsford','colchester','ipswich','norwich')),
 dict(id='harwich', name='Manningtree–Harwich', opened='1854', gray='c18', pts=P('manningtree','harwich')),
 dict(id='lm', name='Liverpool & Manchester Railway', opened='1830', gray='c9', pts=P('liverpool','warrington','manchester')),
 dict(id='ml', name='Manchester–Huddersfield–Leeds', opened='1841–49', gray='c9', pts=P('manchester','huddersfield','leeds')),
 dict(id='holyhead', name='Chester & Holyhead Railway', opened='1848', gray='c9 c10', pts=P('crewe','chester','rhyl','bangor','holyhead')),
 dict(id='gjr', name='Grand Junction Railway (Birmingham–Liverpool)', opened='1837', gray='c12', pts=P('birmingham','wolverhampton','stafford','crewe','warrington','liverpool')),
 dict(id='bb', name='Birmingham–Gloucester–Bristol', opened='1840–44', gray='c13', pts=P('birmingham','cheltenham','gloucester','bristol')),
 dict(id='hull', name='Leeds–Selby–Hull', opened='1834–40', gray='c6', pts=P('leeds','selby','hull')),
 dict(id='scar', name='Leeds–York–Scarborough', opened='1839–45', gray='c7', pts=P('leeds','york','malton','scarborough')),
 # not on Gray's plan
 dict(id='swml', name='South Western Main Line (Southampton, Bournemouth)', opened='1838–47', gray=None, pts=P('waterloo','woking','basingstoke','southampton','bournemouth')),
 dict(id='bml', name='Brighton Main Line', opened='1841', gray=None, pts=P('london','gatwick','brighton')),
 dict(id='cambridge', name='Cambridge line', opened='1845', gray=None, pts=P('kx','cambridge')),
 dict(id='oxford', name='Oxford branch of the GWR', opened='1844', gray=None, pts=P('didcot','oxford')),
 dict(id='swml-wales', name='South Wales Main Line', opened='1850', gray=None, pts=P('bristol','newport','cardiff','swansea')),
 dict(id='ecml-north', name='Edinburgh–Dundee–Aberdeen', opened='1850', gray=None, pts=P('edinburgh','perth','dundee','aberdeen')),
 dict(id='highland', name='Highland Main Line (Perth–Inverness)', opened='1863', gray=None, pts=P('perth','inverness')),
 dict(id='teesside', name='Darlington–Middlesbrough / Sunderland', opened='1825–30s', gray=None, pts=P('darlington','middlesbrough')),
 dict(id='xc', name='Derby–Birmingham & Sheffield (Cross-Country)', opened='1840s', gray=None, pts=P('birmingham','derby','sheffield')),
 dict(id='shrew', name='Shrewsbury–Wolverhampton', opened='1849', gray='c10', pts=P('shrewsbury','wolverhampton')),
 dict(id='chiltern', name='Chiltern Main Line (second London–Birmingham route)', opened='1910', gray='c11a', pts=P('london','birmingham')),
]
CITIES_ON_GRAY = ['london','edinburgh','glasgow','carlisle','newcastle','durham','scarborough','leeds','hull','liverpool','manchester','holyhead','nottingham','leicester','birmingham','norwich','harwich','dover','bristol','portsmouth','plymouth','falmouth']
MISSED = ['sheffield','cardiff','swansea','southampton','brighton','cambridge','oxford','derby','stoke','preston','bradford','middlesbrough','sunderland','aberdeen','dundee','inverness','coventry','bournemouth','york','doncaster','chester','shrewsbury','reading','swindon','exeter','gloucester','ipswich','salisbury']
LABELS = dict(london='London',edinburgh='Edinburgh',glasgow='Glasgow',carlisle='Carlisle',newcastle='Newcastle',durham='Durham',scarborough='Scarborough',leeds='Leeds',hull='Hull',liverpool='Liverpool',manchester='Manchester',holyhead='Holyhead',nottingham='Nottingham',leicester='Leicester',birmingham='Birmingham',norwich='Norwich',harwich='Harwich',dover='Dover',bristol='Bristol',portsmouth='Portsmouth',plymouth='Plymouth',falmouth='Falmouth',sheffield='Sheffield',cardiff='Cardiff',southampton='Southampton',brighton='Brighton',cambridge='Cambridge',oxford='Oxford',york='York',preston='Preston',aberdeen='Aberdeen',inverness='Inverness',middlesbrough='Middlesbrough',derby='Derby',stoke='Stoke',doncaster='Doncaster',swansea='Swansea',exeter='Exeter',chester='Chester',reading='Reading',bournemouth='Bournemouth',sunderland='Sunderland',dundee='Dundee',coventry='Coventry',bradford='Bradford',shrewsbury='Shrewsbury',swindon='Swindon',gloucester='Gloucester',ipswich='Ipswich',salisbury='Salisbury')
