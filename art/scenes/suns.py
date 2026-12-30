from lib import *
import sys
st=sys.argv[1]; sc=float(sys.argv[2]); spp=int(sys.argv[3]); rng=np.random.default_rng(11)
reset(); i=['light','mid','dark'].index(st); D=7.
page=[(.80,.68,.54),(.30,.15,.17),(.012,.018,.03)][i]
housing(mat(page,.7,bump=.05,bscale=60),mat([(.86,.62,.42),(.6,.36,.3),(.2,.24,.3)][i],.28,1),mat((.05,.04,.04),.6),.5)
Z0=-.42 # water line
sky=[[(0,(1,.66,.40)),(.3,(.92,.70,.55)),(.75,(.20,.52,.58)),(1,(.10,.36,.46))],[(0,(1,.30,.12)),(.3,(.75,.16,.20)),(1,(.10,.05,.17))],[(0,(.045,.12,.15)),(.4,(.012,.03,.06)),(1,(.003,.006,.016))]][i]
mesh([(-14,D+3,-6),(14,D+3,-6),(14,D+3,6),(-14,D+3,6)],[(0,1,2,3)],grad(sky,Z0-.3,2.2,[1.0,.9,1][i]),False)
# still brine pan
mesh([(-14,.05,Z0),(14,.05,Z0),(14,D+3,Z0),(-14,D+3,Z0)],[(0,1,2,3)],mat([(.80,.82,.80),(.75,.6,.6),(.45,.55,.6)][i],.04,.85,bump=.02,bscale=5),False)
rock=mat([(.62,.27,.15),(.30,.10,.08),(.05,.055,.075)][i],.85,noise=[(.80,.42,.25),(.42,.16,.11),(.075,.08,.10)][i],nscale=2.5,bump=.5,bscale=9)
salt=mat([(.93,.86,.78),(.62,.38,.34),(.16,.20,.24)][i],.7,bump=.6,bscale=14)
def nf(sh,s,seed): 
    q=gaussian_filter(np.random.default_rng(seed).standard_normal(sh).astype('f4'),s,mode='wrap'); return q/q.std()
def arch(cx,cy,w,h,seed):  # wind-cut stone arch, stepped strata
    def f(X,Y,Z):
        zz=Z-Z0; n=nf(X.shape,9,seed)*.030+nf(X.shape,3,seed+1)*.007+.010*np.sin(zz*30+1.2*nf(X.shape,22,seed+2))
        st_=.05*np.sin(zz*20)*.5
        out=np.sqrt((X/w)**2+(np.maximum(zz,0)/h)**2)-1; out=out*min(w,h)
        inn=np.sqrt(((X-.08*w)/(w*.62))**2+(np.maximum(zz,0)/(h*.70))**2)-1; inn=inn*min(w,h)*.62
        return smax(smax(out,-inn,.05),np.abs(Y)-.16-.10*np.clip(1-zz/h,0,1),.08)+n+st_*.4
    o=sdf(f,(-w-.2,-.5,Z0-.1),(w+.2,.5,Z0+h+.25),.016,rock); o.location=(cx,cy,0)
arch(0,3.0,1.12,1.22,3)
def spire(cx,cy,h,r,seed):
    def f(X,Y,Z):
        zz=Z-Z0; t=np.clip(zz/h,0,1); rr=r*(1-.62*t)+.03*np.sin(zz*17); return smax(np.sqrt(X*X+Y*Y)-rr,zz-h,.06)+nf(X.shape,4,seed)*.02
    o=sdf(f,(-r-.15,-r-.15,Z0-.1),(r+.15,r+.15,Z0+h+.15),.022,rock); o.location=(cx,cy,0)
for a in [(-4.35,4.4,.95,.30,1),(-3.85,5.4,.42,.20,2),(1.75,5.0,.55,.17,5),(4.6,4.9,.9,.26,6),(1.42,5.6,.30,.13,7)]: spire(*a)
# salt shore in front
nx,ny=420,110; xs=np.linspace(-4.4,4.4,nx); ys=np.linspace(.03,2.6,ny)
Xg,Yg=np.meshgrid(xs,ys,indexing='ij')
hh=Z0-.02+.30*np.clip((1.75-Yg)/1.75,-.35,1)*(.35+.65*np.cos(Xg*.95)**2)*-.25+nf((nx,ny),14,21)*.026+nf((nx,ny),3,22)*.010+.20*np.exp(-(Yg/.75)**2)
hh=hh+.17*np.exp(-((Xg+2.9)/1.3)**2-((Yg-.5)/.8)**2)+.13*np.exp(-((Xg-2.3)/1.1)**2-((Yg-.6)/.7)**2)-.10*np.exp(-(Xg/1.1)**2)
V=[(xs[p],ys[q],hh[p,q]) for p in range(nx) for q in range(ny)]; F=[(p*ny+q,(p+1)*ny+q,(p+1)*ny+q+1,p*ny+q+1) for p in range(nx-1) for q in range(ny-1)]
b0=len(V); V+=[(xx,.03,-1.6) for xx in xs]; F+=[(b0+p,b0+p+1,(p+1)*ny,p*ny) for p in range(nx-1)]
mesh(V,F,salt)
yb=D+1.5
if st!='dark':
    x1,z1,x2,z2=[(-2.72,.36,-1.80,.60),(-.13,.17,.19,.10)][i]
    r1,r2=(.50,.27) if i==0 else (.46,.30)
    k=yb/26+1; CZ=.6; zz=lambda q:CZ+(q-CZ)*k
    A=emis([(1,.36,.15),(1,.20,.05)][i],[1.35,3][i]); B=emis([(.80,1,.92),(1,.62,.25)][i],[1.5,5][i])
    sph((x1*k,yb,zz(z1)),r1*k,A); sph((x2*k,yb-1.3,zz(z2)),r2*k,B)
    area((x1*k,yb-1.7,zz(z1)),(0,0,0),2,(1,.6,.35) if i else (1,.82,.62),[260,300][i]).visible_glossy=False
else:
    k=yb/26+1; CZ=.6; c=(2.62*k,yb,CZ+(.34-CZ)*k); r=.55*k
    m=mat((.02,.022,.028),.75,bump=1,bscale=2.2); nt=m.node_tree; p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
    # ember cracks: thin voronoi edges
    tc=nt.nodes.new('ShaderNodeTexCoord'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=2.3
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2; add=nt.nodes.new('ShaderNodeVectorMath'); add.operation='MULTIPLY_ADD'; add.inputs[1].default_value=(.5,)*3
    nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[1],add.inputs[0]); nt.links.new(tc.outputs['Object'],add.inputs[2]); nt.links.new(add.outputs[0],v.inputs['Vector'])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.0; mr.inputs[2].default_value=.035; mr.inputs[3].default_value=5; mr.inputs[4].default_value=0
    nt.links.new(v.outputs[0],mr.inputs[0]); nt.links.new(mr.outputs[0],p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=(1,.30,.07,1)
    sph(c,r,m)
    # corona + tilted ring of shards
    o=sph((c[0],c[1]+.5,c[2]),r*1.045,emis((.35,.9,1),2.5))
    sh=mat((.5,.6,.65),.5,em=(.35,.8,.9),k=.35)
    for _ in range(420):
        a=rng.uniform(0,2*np.pi); q=r*rng.normal(1.62,.10); p=np.array([q*np.cos(a),q*np.sin(a)*.9,q*np.sin(a)*.20]); t=.36; p=np.array([p[0]*np.cos(t)-p[2]*np.sin(t),p[1],p[0]*np.sin(t)+p[2]*np.cos(t)])+np.array(c)
        if p[1]>yb+1.2: continue
        d=rng.normal(size=3); d/=np.linalg.norm(d); rod(p,p+d*rng.uniform(.015,.06),rng.uniform(.006,.018),sh)
    for _ in range(170): sph((rng.uniform(-7,7),D+2.8,rng.uniform(Z0+.1,2)),.007*rng.uniform(.6,2.2),emis((.8,.95,1),rng.uniform(1,7)),8)
    area((c[0]-2,yb-2,1.5),(0,3,-.4),2,(.4,.85,1),160).visible_glossy=False
world([(1,.86,.74),(.8,.45,.5),(.3,.5,.7)][i],[.55,.35,.12][i])
area((-6,-9,9),(0,0,0),5,[(1,.92,.8),(1,.6,.5),(.6,.8,1)][i],[900,380,130][i])
render(os.path.join(LAYERS,f'preview-suns-{st}'),sc,spp,bloom=[.05,.08,.12][i],cam=(0,-26,.6))
