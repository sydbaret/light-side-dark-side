from lib import *
import sys
st=sys.argv[1]; sc=float(sys.argv[2]); spp=int(sys.argv[3]); rng=np.random.default_rng(5)
reset(); i=['light','mid','dark'].index(st)
page=[(.72,.80,.84),(.62,.70,.82),(.010,.014,.032)][i]
housing(mat(page,.6,bump=.05,bscale=60),mat([(.80,.84,.88),(.8,.84,.9),(.22,.25,.34)][i],.2,1),mat((.03,.035,.05),.5),.5)
def nodeimg(fn,k=1): # emissive picture plane from numpy image at y=9
    w,h=1100,380; X,Z=np.meshgrid(np.linspace(-5.6,5.6,w),np.linspace(-1.95,1.95,h)); a=np.ones((h,w,4),'f4'); a[...,:3]=fn(X,Z)
    im=bpy.data.images.new('p',w,h,float_buffer=True); im.colorspace_settings.name='Non-Color'; im.pixels=a.ravel()
    m=emis((1,1,1),k); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.links.new(t.outputs[0],[n for n in nt.nodes if n.type=='EMISSION'][0].inputs[0])
    o=mesh([(-5.6,9,-1.95),(5.6,9,-1.95),(5.6,9,1.95),(-5.6,9,1.95)],[(0,1,2,3)],m,False); u=o.data.uv_layers.new()
    for l,c in zip(u.data,[(0,0),(1,0),(1,1),(0,1)]): l.uv=c
def fbm(shape,seed,s0=90):
    r=np.random.default_rng(seed); o=0; k=1; s=s0
    while s>1: q=gaussian_filter(r.standard_normal(shape),s); o=o+q/q.std()*k; s/=2; k*=.55
    return o/1.2
L3=lambda a,b,t:np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]
if i==0:
    def f(X,Z):
        d=np.clip((Z+.9)/2.6,0,1)**.7; g=np.exp(-np.clip(np.hypot(X-1.235,(Z+9.79)/1.04)-9.1,0,9)/.33); return L3((.40,.70,.84),(.06,.24,.48),d)*(1-g[...,None]*.9)+np.array((.85,1.05,1.12))*g[...,None]*.9
    nodeimg(f)
    # bright cloud world below
    m=mat((.10,.42,.55),.35,noise=(.95,.97,.97),nscale=.75,coat=.4); 
    c=[n for n in m.node_tree.nodes if n.type=='TEX_NOISE'][0]; c.inputs['Distortion'].default_value=1.6; c.inputs['Detail'].default_value=12
    o=sph((1.2,8,-9.45),8.75,m,256); o.rotation_euler=(.5,.3,1)
    area((-9,2,9),(1,8,-1),4,(1,.95,.85),3800)
elif i==1:
    def f(X,Z):
        r=np.sqrt((X/5.6)**2*.8+(Z/1.6)**2); return L3((.22,.42,.95),(.02,.05,.24),np.clip(r,0,1)**.8)
    nodeimg(f)
else:
    def f(X,Z):
        n=fbm(X.shape,3); n2=fbm(X.shape,9,60); band=np.exp(-((Z-.16*X-.1+.22*n2)/.55)**2)
        c=np.array((.004,.007,.02))+band[...,None]*(L3((.02,.08,.20),(.42,.07,.26),np.clip(.5+.35*n,0,1))*np.clip(.55+.5*n,0,2)[...,None]*.9)
        return c*(1-.75*np.clip(n2-.5,0,1)[...,None])
    nodeimg(f)
    for _ in range(260): sph((rng.uniform(-5.3,5.3),8.8,rng.uniform(-1.5,1.5)),.007*rng.uniform(.6,2.4),emis([(1,.9,.8),(.75,.88,1)][rng.integers(2)],rng.uniform(1,9)),8)
    m=mat((.55,.24,.16),.7,noise=(.80,.50,.32),nscale=1.2); sph((-2.75,7.5,-.42),.62,m)
    v=[];f_=[];n=160
    for r in (.86,1.28):
        for t in np.linspace(0,2*np.pi,n,endpoint=False): v.append((r*np.cos(t),r*np.sin(t),0))
    f_=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]; o=mesh(v,f_,mat((.85,.68,.5),.8),False); o.location=(-2.75,7.5,-.42); o.rotation_euler=(.28,.32,0)
    area((-9,3,3),(-2.75,7.5,-.4),2,(1,.85,.7),900)
# ship: a broad leaf-winged glider, nose to +x
wh=mat([(.90,.88,.82),(.9,.9,.92),(.62,.66,.74)][i],.28,coat=.8); or_=mat((.85,.20,.06),.35,coat=.6); dk=mat((.03,.035,.05),.12,.4,coat=1)
s=1.0
def hull(X,Y,Z): # X forward, Y span, Z up
    b=ell(X,Y,Z,(0,0,.02),(1.0,.21,.17))
    ay=np.abs(Y); sweep=X+.55*ay**1.5*1.0+.12
    ch=.46*np.sqrt(np.clip(1-(ay/1.12)**2,0,1))+.001
    wing=np.maximum(np.abs(sweep)-ch, np.abs(Z-.16*ay**2)-(.055*np.sqrt(np.clip(1-(sweep/ch)**2,0,1))+.006))
    wing=np.maximum(wing,ay-1.1)
    slit=np.maximum(np.abs(ay-.44)-.05,np.maximum(np.abs(sweep)-.24,0-.2))
    fin=np.maximum(np.maximum(np.abs(Y)-.018,np.abs(X+.72+.55*(Z-.1))-.17),np.maximum(Z-.50,-Z))
    return smax(smin(smin(b,wing,.09),fin,.05),-slit,.02)
parts=[sdf(hull,(-1.3,-1.25,-.3),(1.15,1.25,.62),.012,wh)]
parts.append(sdf(lambda X,Y,Z:ell(X,Y,Z,(.34,0,.105),(.33,.125,.115)),(-.1,-.2,-.1),(.8,.2,.3),.01,dk))
for sg in (-1,1):
    parts.append(sdf(lambda X,Y,Z:ell(X,Y,Z,(-.66,sg*.20,.03),(.34,.095,.095)),(-1.1,sg*.2-.15,-.15),(-.2,sg*.2+.15,.2),.01,or_))
    parts.append(lathe([(0,.0),(0,.07),(-.05,.075)],(-.96,sg*.20,.03),emis([(1,.6,.25),(.6,.85,1),(.35,.75,1)][i],12)))
    if i!=0 or 1:
        ln=[.5,1.6,.8][i]; col=[(1,.55,.2),(.6,.85,1),(.3,.7,1)][i]
        parts.append(lathe([(0,.06),(-ln*.4,.045),(-ln,.002)],(-.98,sg*.20,.03),emis(col,[5,9,7][i])))
em=bpy.data.objects.new('ship',None); bpy.context.collection.objects.link(em)
for o in parts: o.parent=em
em.location=([-2.35,0,2.3][i],.85,[.12,0,-.02][i]); em.rotation_mode='XYZ'
em.rotation_euler=(math.radians(52),math.radians([-9,0,-5][i]),math.radians([14,6,14][i])); em.scale=(.92,)*3
if i==1:
    for _ in range(330):
        z=rng.uniform(-1.25,1.25); y=rng.uniform(2.1,8.5); 
        if abs(z)<.12 and rng.random()<.6: continue
        x=rng.uniform(-6,6); l=rng.uniform(.6,4.2); rod((x-l/2,y,z),(x+l/2,y,z),rng.uniform(.002,.010),emis([(1,1,1),(.45,.75,1),(.25,.45,1),(1,.8,.6)][rng.choice(4,p=[.4,.3,.22,.08])],rng.uniform(1.5,8)))
world([(.85,.95,1),(.85,.92,1),(.35,.45,.8)][i],[.6,.7,.12][i])
area((-6,-9,9),(0,0,0),5,[(1,.96,.9),(.95,.97,1),(.75,.85,1)][i],[900,720,260][i]); area((5,-4,-4),(0,0,0),3,(.5,.7,1),[60,160,90][i])
render(os.path.join(LAYERS,f'preview-jump-{st}'),sc,spp,bloom=[.05,.10,.10][i])
