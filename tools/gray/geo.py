import json, math, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from data import *
LON0,LON1,LAT0,LAT1=-7.0,2.3,49.7,58.9
S=100; K=0.6
def proj(lat,lon): return ((lon-LON0)*K*S, (LAT1-lat)*S)
W=(LON1-LON0)*K*S; H=(LAT1-LAT0)*S
def f(v): return f"{v:.1f}"
def path(pts, close=False):
    d="M"+" L".join(f"{f(x)},{f(y)}" for x,y in (proj(*p) for p in pts))
    return d+("Z" if close else "")
def dp(pts,eps):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1]; dmax=0;idx=0
    for i in range(1,len(pts)-1):
        p=pts[i]; num=abs((b[0]-a[0])*(a[1]-p[1])-(a[0]-p[0])*(b[1]-a[1])); den=math.hypot(b[0]-a[0],b[1]-a[1]) or 1e-9
        d=num/den
        if d>dmax: dmax=d;idx=i
    if dmax>eps: return dp(pts[:idx+1],eps)[:-1]+dp(pts[idx:],eps)
    return [a,b]
def hav(a,b):
    R=3958.8; la1,lo1,la2,lo2=map(math.radians,(a[0],a[1],b[0],b[1]))
    h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h))
# coast (pre-simplified Natural Earth 50m, tools/gray/coast.json)
import os
D=os.path.dirname(os.path.abspath(__file__))
coast=[('x',p) for p in json.load(open(os.path.join(D,'coast.json')))]
# Gray's plan, geo version
def foot(a,b,p):
    # fraction along a->b (planar in lon*K,lat) of projection of p
    ax,ay=a[1]*K,a[0]; bx,by=b[1]*K,b[0]; px,py=p[1]*K,p[0]
    t=((px-ax)*(bx-ax)+(py-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2)
    return t
def along(a,b,t): return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
L,E,Gl=G['london'],G['edinburgh'],G['glasgow']
def tr(t): return along(L,E,t)
# pixel fractions along trunk (620 -> 107)
def pf(y): return (620-y)/513
J={'glasgow':tr(pf(210)),'carlisle':tr(pf(230)),'newcastle':tr(pf(336)),'leicester':tr(foot(L,E,G['leicester'])),'nottingham':tr(foot(L,E,G['nottingham'])),'leeds':tr(foot(L,E,G['leeds']))}
Hw=G['harwich']; J['norwich']=along(L,Hw,0.40)
GRAY=[ # id, name, corridor, points
 ('c1','London – Edinburgh trunk',[L,E]),
 ('c2','Trunk – Glasgow',[J['glasgow'],Gl]),
 ('c3','Edinburgh – Glasgow',[E,Gl]),
 ('c4','Branch to Durham & Newcastle',[J['newcastle'],G['durham'],G['newcastle']]),
 ('c5','Carlisle spur',[J['carlisle'],G['carlisle']]),
 ('c6','Leeds – Hull',[J['leeds'],G['hull']]),
 ('c7','Leeds – Scarborough',[J['leeds'],G['scarborough']]),
 ('c8','Nottingham & Leicester spurs',[J['nottingham'],G['nottingham']]),
 ('c8','Nottingham & Leicester spurs',[J['leicester'],G['leicester']]),
 ('c9','Holyhead – Liverpool – Manchester – Leeds',[G['holyhead'],G['liverpool'],G['manchester'],J['leeds']]),
 ('c10','Holyhead – Birmingham',[G['holyhead'],G['birmingham']]),
 ('c11a','Birmingham – London',[G['birmingham'],L]),
 ('c12','Liverpool – Birmingham',[G['liverpool'],G['birmingham']]),
 ('c13','Birmingham – Bristol',[G['birmingham'],G['bristol']]),
 ('c14','Bristol – London',[G['bristol'],L]),
 ('c15','London – Plymouth – Falmouth',[L,G['plymouth'],G['falmouth']]),
 ('c16','London – Portsmouth',[L,G['portsmouth']]),
 ('c17','London – Dover',[L,G['dover']]),
 ('c18','London – Harwich',[L,Hw]),
 ('c18','Norwich branch',[J['norwich'],G['norwich']]),
]
tot=sum(hav(p[i],p[i+1]) for _,_,p in GRAY for i in range(len(p)-1))
# as-drawn pixel map
PX=dict(london=(417,620),edinburgh=(205,107),glasgow=(122,124),carlisle=(222,230),newcastle=(320,217),durham=(315,247),scarborough=(395,306),leeds=(316,358),hull=(398,368),liverpool=(219,396),manchester=(257,390),holyhead=(102,411),nottingham=(342,452),leicester=(345,486),birmingham=(287,511),norwich=(511,488),harwich=(513,573),dover=(520,662),bristol=(241,625),portsmouth=(350,707),plymouth=(122,738),falmouth=(47,778))
LON=PX['london']
def tp(y):
    return (417+(205-417)*(620-y)/513, y)
PXL=[
 [PX['london'],PX['edinburgh']],
 [tp(210),PX['glasgow']],[PX['edinburgh'],PX['glasgow']],
 [tp(336),PX['durham'],PX['newcastle']],[tp(230),PX['carlisle']],
 [PX['leeds'],PX['hull']],[PX['leeds'],PX['scarborough']],
 [tp(452),PX['nottingham']],[tp(486),PX['leicester']],
 [PX['holyhead'],PX['liverpool'],PX['manchester'],PX['leeds']],
 [PX['holyhead'],PX['birmingham'],PX['london']],
 [PX['liverpool'],PX['birmingham']],[PX['birmingham'],PX['bristol'],PX['london']],
 [PX['london'],PX['plymouth'],PX['falmouth']],[PX['london'],PX['portsmouth']],[PX['london'],PX['dover']],
 [PX['london'],PX['harwich']],[(455,603),PX['norwich']],
]
IRL=dict(dublin=(443,485),londonderry=(347,115),belfast=(521,217),downpatrick=(538,280),donegal=(247,184),sligo=(193,265),galway=(104,484),limerick=(137,617),carlow=(352,598),waterford=(309,730),cork=(125,786),kinsale=(124,842))
IRLL=[[IRL['dublin'],(421,400),(400,314),IRL['londonderry']],[(400,314),IRL['donegal']],[(421,400),IRL['sligo']],[(400,314),IRL['belfast']],[(435,289),IRL['downpatrick']],[IRL['dublin'],IRL['galway']],[IRL['dublin'],IRL['kinsale']],[(327,617),IRL['limerick']],[(327,617),IRL['waterford']],[(125,786),(137,818)]]
if __name__=='__main__':
    print(W,H,len(coast),sum(len(c[1]) for c in coast),'plan miles',round(tot))
    for k,v in J.items(): print(k,[round(x,2) for x in v])
