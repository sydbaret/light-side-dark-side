# render separate layers. usage: render_layers.py <job>   e.g. blade-plate-light, blade-hilt-dark, suns-plate-mid, moon, jump-plate-dark, jump-bg-light, ship-4
import sys,re,os
from lib import *
HERE=os.path.dirname(os.path.abspath(__file__)); job=sys.argv[1]
def run(src,st,edits):
    for a,b in edits:
        n=re.subn(a,lambda m:b,src,flags=re.S); assert n[1],a; src=n[0]
    src=src.replace("from lib import *","").replace("import sys\n","")
    sys.argv=['x',st,'1','1']; G=dict(globals()); exec(compile(src,job,'exec'),G)
p=job.split('-')
if p[0]=='blade':
    s=open(os.path.join(HERE,'scenes','blade.py')).read()
    if p[1]=='plate': run(s,p[2],[(r"# core and twisted.*?(?=world\()",""),(r"area\(\(x,-6,5\)[^\n]*\n",""),(r"render\(os.*",f"renderA('{job}',transparent=False)")])
    else: run(s,p[2],[(r"housing\([^\n]*\n",""),(r"\ncap\([^\n]*",""),(r"x=-2.3\+4.6\*u","x=0"),(r"if i<2: blade.*?(?=world\()",""),(r"render\(os.*",f"renderA('{job}',crop=(800,330,480,240),scale=1.5)")])
elif p[0]=='suns':
    run(open(os.path.join(HERE,'scenes','suns.py')).read(),p[2],[(r"mesh\(\[\(-14,D\+3,-6\).*?False\)\n",""),(r"mesh\(\[\(-14,.05,Z0\).*?False\)\n",""),(r"    A=emis\(.*?(?=    area\(\(x1)",""),(r"    m=mat\(\(.02,.022.*?(?=    area\(\(c\[0\])",""),(r"render\(os.*",f"renderA('{job}',cam=(0,-26,.6))")])
elif p[0]=='moon':
    run(open(os.path.join(HERE,'scenes','suns.py')).read(),'dark',[(r"housing\([^\n]*\n",""),(r"mesh\(\[\(-14,D\+3,-6\).*?(?=yb=D)",""),(r"    for _ in range\(170\)[^\n]*\n",""),(r"c=\(2.62\*k,yb,CZ\+\(.34-CZ\)\*k\)","c=(0,yb,CZ-CZ*k)"),(r"render\(os.*","renderA('moon',crop=(800,330,330,230),scale=2,cam=(0,-26,.6))")])
elif p[0]=='jump':
    s=open(os.path.join(HERE,'scenes','jump.py')).read()
    if p[1]=='plate': run(s,p[2],[(r"if i==0:\n    def f.*?(?=world\()",""),(r"render\(os.*",f"renderA('{job}')")])
    else: run(s,p[2],[(r"housing\([^\n]*\n",""),(r"# ship: a broad.*?(?=world\()",""),(r"render\(os.*",f"renderA('{job}',crop=(800,330,1200,320),transparent=False)")])
elif p[0]=='ship':
    t=int(p[1])/8
    L=lambda a,b,c:"tuple(LP(a,b,c) for a,b,c in zip(%s,%s,%s))"%(a,b,c)
    run(open(os.path.join(HERE,'scenes','jump.py')).read(),'light',[(r"page=.*?housing\([^\n]*\n",f"T={t}\nLP=lambda a,b,c:(a+(b-a)*T*2 if T<.5 else b+(c-b)*(T*2-1))\n"),(r"if i==0:\n    def f.*?(?=# ship: a)",""),
      (r"\[\(.90,.88,.82\),\(.9,.9,.92\),\(.62,.66,.74\)\]\[i\]","tuple(LP(*q) for q in zip((.90,.88,.82),(.9,.9,.92),(.62,.66,.74)))"),
      (r"    if i!=0 or 1:.*?(?=em=bpy)",""),(r"\(\[-2.35,0,2.3\]\[i\],.85,\[.12,0,-.02\]\[i\]\)","(0,.85,0)"),
      (r"\[-9,0,-5\]\[i\]","LP(-9,0,-5)"),(r"\[14,6,14\]\[i\]","LP(14,6,14)"),(r"if i==1:\n    for _.*?(?=world\()",""),
      (r"\[.6,.7,.12\]\[i\]","LP(.6,.7,.12)"),(r"\[\(.85,.95,1\),\(.85,.92,1\),\(.35,.45,.8\)\]\[i\]","(.75,.85,1)"),(r"\[900,720,260\]\[i\]","LP(900,720,260)"),(r"\[60,160,90\]\[i\]","LP(60,160,90)"),
      (r"render\(os.*",f"renderA('{job}',crop=(800,330,384,300),scale=1.5)")])
