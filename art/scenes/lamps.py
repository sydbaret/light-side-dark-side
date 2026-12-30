# spaceport street + lamplighter robot. usage: lamps.py plate-light|plate-mid|plate-dark|plate-lit|bot-light|bot-mid|bot-dark|wheel-light|wheel-mid|wheel-dark
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
from lib import *
import sys
job=sys.argv[1]; kind,st=job.split('-'); SC=float(sys.argv[2]) if len(sys.argv)>2 else 1
i={'light':0,'mid':1,'dark':2,'lit':2}[st]; lit=st=='lit'; rng=np.random.default_rng(12); reset()
W3=lambda a,b,c:(a,b,c)[i]
if kind=='plate':
    page=W3((.70,.78,.72),(.34,.20,.26),(.012,.018,.032))
    housing(mat(page,.65,bump=.05,bscale=60),mat(W3((.86,.62,.36),(.6,.40,.34),(.24,.26,.34)),.26,1),mat((.04,.04,.045),.6),.5)
    sky=W3([(0,(1,.80,.55)),(.35,(.70,.80,.70)),(1,(.16,.48,.56))],[(0,(1,.36,.16)),(.35,(.62,.17,.26)),(1,(.09,.06,.20))],[(0,(.05,.09,.17)),(.4,(.014,.026,.07)),(1,(.003,.006,.02))])
    mesh([(-14,13,-6),(14,13,-6),(14,13,8),(-14,13,8)],[(0,1,2,3)],grad(sky,-.7,2.3,1),False)
    # ringed world low in the sky
    c=(2.55,12,.88); sph(c,.80,emis(W3((.40,.66,.68),(.80,.26,.30),(.20,.26,.42)),1) if i<2 else mat((.45,.40,.55),.8,noise=(.75,.55,.45),nscale=.9))
    n=160;v=[(r*np.cos(t),r*np.sin(t),0) for r in (1.08,1.55) for t in np.linspace(0,2*np.pi,n,endpoint=False)]
    o=mesh(v,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],emis(W3((.93,.90,.74),(1,.50,.34),(.36,.36,.50)),1),False); o.location=c; o.rotation_euler=(.24,.34,0)
    if i==2:
        for _ in range(230): sph((rng.uniform(-6.5,6.5),12.8,rng.uniform(-.3,1.9)),.008*rng.uniform(.6,2.1),emis((.85,.93,1),rng.uniform(1,7)),8)
    # hexagonal stacked towers with rows of windows
    G=-.80; walls=[mat(W3(a,b,d),.75,bump=.25,bscale=9) for a,b,d in [((.86,.66,.46),(.42,.20,.18),(.055,.06,.095)),((.78,.45,.30),(.34,.13,.14),(.05,.045,.08)),((.50,.62,.58),(.24,.15,.22),(.035,.06,.085)),((.92,.82,.66),(.50,.28,.24),(.07,.075,.11))]]
    win_off=mat(W3((.16,.24,.26),(.14,.07,.10),(.02,.025,.04)),.15,coat=1); win_on=[emis(q,k) for q,k in (((1,.62,.24),4.5),((1,.80,.48),4),((.40,.85,.95),3.2))]
    cloth=[mat(W3(a,b,d),.9) for a,b,d in [((.88,.28,.12),(.5,.10,.08),(.10,.03,.04)),((.10,.42,.46),(.08,.14,.22),(.02,.06,.09)),((.95,.72,.28),(.6,.30,.12),(.12,.08,.05))]]
    def hexa(cx,cy,z0,z1,r,m,r2=None):
        r2=r2 or r; a=np.linspace(0,2*np.pi,7)[:-1]+math.pi/6; b=.03
        rings=[(z0,r),(z1-b,r2),(z1,r2-b)]; v=[(cx+q*math.cos(t),cy+q*math.sin(t),z) for z,q in rings for t in a]
        f=[(k*6+j,k*6+(j+1)%6,k*6+6+(j+1)%6,k*6+6+j) for k in range(2) for j in range(6)]+[tuple(range(12,18))]; mesh(v,f,m,False)
    def tower(cx,cy,h,r,seed):
        q=np.random.default_rng(seed); z=G; k=0
        while z<G+h:
            hh=q.uniform(.34,.62); rr=r*q.uniform(.72,1.0); m=walls[q.integers(4)]; hexa(cx,cy,z,z+hh,rr,m); hexa(cx,cy,z+hh-.035,z+hh+.03,rr*1.12,walls[q.integers(4)])
            f=cy-rr*math.cos(math.pi/6)*1.0
            for a0 in (-1,0,1):
                an=a0*math.pi/3; nx,ny=math.sin(an),-math.cos(an); ap=rr*math.cos(math.pi/6); px,py=cx+nx*ap,cy+ny*ap; tx,ty=math.cos(an),math.sin(an)
                nw=max(1,int(rr/.17))
                for w in range(nw):
                    for zz in np.arange(z+.12,z+hh-.12,.15):
                        s=(w-(nw-1)/2)*rr*.78/nw; e=.035; x0,y0=px+tx*s+nx*.006,py+ty*s+ny*.006
                        on=q.random()<.62; col=win_on[q.choice(3,p=[.5,.33,.17])]
                        mesh([(x0-tx*e,y0-ty*e,zz-.045),(x0+tx*e,y0+ty*e,zz-.045),(x0+tx*e,y0+ty*e,zz+.045),(x0-tx*e,y0-ty*e,zz+.045)],[(0,1,2,3)],col if (lit and on) or (i==1 and on and q.random()<.25) else win_off,False)
            z+=hh+.03; k+=1
        rod((cx,cy,z),(cx,cy,z+q.uniform(.2,.6)),.012,walls[2])
    for q in [(-4.3,6.2,1.9,.55,1),(-3.1,7.5,1.25,.5,2),(-2.15,5.4,1.55,.42,3),(-.95,8.2,1.0,.55,4),(.15,6.6,1.35,.40,5),(1.25,8.6,.85,.5,6),(2.1,5.8,1.10,.44,7),(3.2,7.6,.75,.5,8),(4.4,5.6,1.65,.5,9),(-.1,9.8,1.5,.38,10)]: tower(*q)
    # low stalls with striped awnings in front of the towers
    for cx,w,k in [(-3.55,.85,0),(-1.35,.95,1),(.95,.8,2),(3.05,.95,0)]:
        hexa(cx,4.0,G,G+.34,w*.55,walls[(k+1)%4]); 
        for s in range(6):
            x0=cx-w/2+s*w/6; m=cloth[k] if s%2 else walls[3]; mesh([(x0,3.55,G+.50),(x0+w/6,3.55,G+.50),(x0+w/6,3.05,G+.36),(x0,3.05,G+.36)],[(0,1,2,3)],m,False)
        for a in (-.45,.45): rod((cx+a*w,3.08,G),(cx+a*w,3.08,G+.37),.012,walls[2])
    # paved deck
    deck=mat(W3((.80,.68,.54),(.36,.22,.21),(.045,.05,.075)),W3(.75,.5,.32),bump=.35,bscale=5); mesh([(-14,.03,G),(14,.03,G),(14,13,G),(-14,13,G)],[(0,1,2,3)],deck,False)
    mesh([(-14,.03,G-2),(14,.03,G-2),(14,.03,G),(-14,.03,G)],[(0,1,2,3)],deck,False)
    gl=mat(W3((.60,.48,.38),(.26,.15,.15),(.02,.024,.04)),.8)
    for xx in np.arange(-6,6.1,.75): mesh([(xx-.012,.05,G+.002),(xx+.012,.05,G+.002),(xx*1.0+.012,9,G+.002),(xx-.012,9,G+.002)],[(0,1,2,3)],gl,False)
    # row of street lamps
    pole=mat(W3((.22,.30,.32),(.14,.09,.13),(.03,.035,.055)),.35,.7)
    for k,xx in enumerate(np.linspace(-3.45,3.45,7)):
        y=2.1; rod((xx,y,G),(xx,y,G+1.02),.018,pole); rod((xx,y,G+1.0),(xx+.16,y,G+1.13),.014,pole); lathe([(-.02,0),(-.02,.085),(.02,.085),(.055,.03),(.06,0)],(0,0,0),pole).matrix_world=__import__('mathutils').Matrix.Translation((xx+.16,y,G+1.12))@__import__('mathutils').Matrix.Rotation(-math.pi/2,4,'Y')
        sph((xx+.16,y,G+1.04),.066,emis((1,.70,.34),10) if lit else mat(W3((.95,.93,.86),(.7,.45,.38),(.10,.12,.16)),.15,coat=1),32)
        if lit:
            d=bpy.data.lights.new('p','POINT'); d.energy=24; d.color=(1,.58,.24); d.shadow_soft_size=.07; o=bpy.data.objects.new('p',d); o.location=(xx+.16,y-.1,G+1.0); bpy.context.collection.objects.link(o)
    world(W3((1,.93,.82),(.8,.45,.5),(.35,.45,.8)),W3(.60,.36,.16))
    area((-6,-9,9),(0,0,0),5,W3((1,.92,.8),(1,.6,.5),(.6,.75,1)),W3(950,400,170))
    area((-9,1.5,6),(0,6,-.3),3,W3((1,.86,.66),(1,.40,.22),(.35,.5,1)),W3(1500,900,260))
    renderA(f'port-{job}',scale=SC,cam=(0,-26,1.4),transparent=False)
else:
    shell=mat(W3((.90,.84,.70),(.70,.55,.48),(.035,.045,.085)),.28,coat=.9,bump=.03,bscale=50); band=mat(W3((.90,.30,.08),(.72,.20,.08),(.42,.06,.03)),.3,coat=.8); metal=mat(W3((.52,.56,.58),(.45,.40,.42),(.22,.24,.30)),.25,1); rub=mat((.025,.026,.03),.7,bump=.5,bscale=30); brass=mat((.86,.56,.24),.22,1); glass=mat((.006,.009,.014),.04,coat=1)
    ZW=-.52
    if kind=='wheel':
        R0=.40
        lathe([(-.17,.27),(-.17,.35),(-.12,.40),(.12,.40),(.17,.35),(.17,.27)],(0,0,ZW),rub,'y'); lathe([(-.185,0),(-.185,.10),(-.15,.13),(-.13,.25),(-.175,.28),(-.17,.30)],(0,0,ZW),metal,'y'); lathe([(-.20,0),(-.20,.06),(-.17,.075)],(0,0,ZW),brass,'y')
        for k in range(18):
            t=k*math.pi/9; o=sdf(lambda X,Y,Z:np.maximum(np.maximum(np.abs(X)-.030,np.abs(Y)-.15),np.abs(Z)-.022)-.006,(-.06,-.2,-.05),(.06,.2,.05),.012,rub); o.location=(.405*math.sin(t),0,ZW+.405*math.cos(t)); o.rotation_euler=(0,t,0)
        for k in range(5): t=k*2*math.pi/5; sph((.185*math.sin(t),-.150,ZW+.185*math.cos(t)),.036,band if k else glass,24)
        crop=(800,330+.52*139,140,140); sc=2.5
    else:
        B=lambda X,Y,Z:(X,Y,Z)
        def body(X,Y,Z): # leaning seed-shaped shell with a wheel arch cut from it
            z=Z-.30; w=.56-.13*np.clip(z/.6,-1,1)-.05*np.clip(z/.6,-1,1)**2; d=np.sqrt((X/w)**2+(Y/(w*.92))**2+np.abs(z/.72)**2.6)-1; d=d*.5
            arch=np.sqrt(X**2+(Z-ZW)**2)-.475; d=smax(d,-arch,.03)
            for zz in (.02,.70): d=smax(d,-(np.hypot(np.abs(d)*1.0,Z-zz-.05*X)-.014),.01)
            return d
        sdf(body,(-.75,-.75,-.6),(.75,.75,1.15),.010,shell)
        sdf(lambda X,Y,Z:np.maximum(body(X,Y,Z)-.012,np.abs(Z-.77-.05*X)-.045),(-.75,-.75,.5),(.75,.75,1.1),.010,band)
        # fender rim, axle forks
        sdf(lambda X,Y,Z:np.maximum(np.hypot(np.hypot(X,Z-ZW)-.485,np.abs(Y)-.30)-.030,-(Z-ZW+.02)),(-.6,-.4,-.7),(.6,.4,.1),.010,metal)
        for s in (-1,): rod((-.0,s*.27,ZW),(.0,s*.33,ZW+.46),.030,metal); sph((0,-.27,ZW),.055,brass,32)
        # big eye housing (the light inside is drawn live on the page)
        def frontlathe(p,c,m): lathe(p,c,m,'y')
        ex,ez=.07,.36; EY=-.60
        frontlathe([(.30,.33),(-.02,.315),(-.05,.30),(-.06,.27),(-.035,.245),(0,.24)],(ex,EY,ez),brass); frontlathe([(-.03,.0),(-.03,.20),(-.0,.25)],(ex,EY,ez),glass)
        # ears, side tank, antenna
        for s in (-1,1): lathe([(s*.40,.0),(s*.40,.13),(s*.50,.14),(s*.56,.10),(s*.57,0)],(0,0,.36),metal); lathe([(s*.565,0),(s*.575,.06),(s*.56,.07)],(0,0,.36),band)
        P=[(-.14+.02*k-.012*k*k*.6,.0,.88+.066*k) for k in range(8)]
        for a,b in zip(P[:-1],P[1:]): rod(a,b,.016,metal)
        sph(P[-1],.055,emis(W3((1,.62,.22),(1,.50,.18),(1,.24,.08)),3),32)
        for k in range(4): rod((.30+.0*k,-.40+.012*k,-.02-.0*k+.0),(.301,-.40,-.02),.001,metal)
        for k in range(3): sdf(lambda X,Y,Z,k=k:np.maximum(np.abs(body(X,Y,Z)+.004)-.012,np.maximum(np.abs(X+.34)-.065,np.abs(Z-.06-.055*k)-.014)),(-.5,-.7,-.05),(-.2,0,.3),.008,rub)
        crop=(800,310,240,380); sc=2.2
    world(W3((1,.95,.88),(.85,.6,.6),(.45,.5,.8)),W3(.6,.42,.26))
    area((-5,-8,7),(0,0,0),3.5,W3((1,.94,.84),(1,.72,.58),(.75,.82,1)),W3(620,420,300)); area((4,-3,2),(0,0,.2),1.5,W3((.8,.95,1),(1,.35,.2),(1,.50,.22)),W3(70,150,150))
    renderA(f'port-{job}',crop=crop,scale=sc,cam=(0,-26,1.4))
