# blade v2
from lib import *
import sys
st=sys.argv[1]; sc=float(sys.argv[2]); spp=int(sys.argv[3]); rng=np.random.default_rng(8)
reset(); i=['light','mid','dark'].index(st); u=i/2
GOLD=(1,.40,.04); VIO=(.36,.05,1)
page=[(.80,.76,.68),(.13,.11,.14),(.012,.010,.022)][i]
housing(mat(page,.6,bump=.05,bscale=60),mat([(.70,.56,.38),(.45,.38,.38),(.25,.21,.30)][i],.22,1),mat((.03,.028,.035),.3,.6,coat=.5),.9)
cap(.9,mat((.018,.017,.022),.38,.6,bump=.15,bscale=40))
x=-2.3+4.6*u; y=-.62
steel=mat((.62,.62,.65),.24,1,bump=.04,bscale=120); black=mat((.018,.018,.022),.42,.3,coat=.3,bump=.25,bscale=60); brass=mat((.88,.55,.20),.2,1); 
mix=tuple(np.array(GOLD)*(1-u)+np.array(VIO)*u); glow=emis(mix,5)
def cyl(a,b,r,m,ch=.018): lathe([(a,0),(a,r-ch),(a+ch,r),(b-ch,r),(b,r-ch),(b,0)],(x,y,0),m)
# core and twisted leather-dark grip with steel fins
cyl(-1.0,1.0,.30,black)
def fins(X,Y,Z):
    q=np.sqrt(Y*Y+Z*Z); a=np.arctan2(Z,Y); s=np.abs(((a-X*1.5)/(2*np.pi/7)+.5)%1-.5)*(2*np.pi/7)*q-.085
    r=.40-.05*np.cos(X*np.pi/.62)*0+.035*(X/.6)**2
    return smax(smax(q-r,s,.03),np.abs(X)-.60,.04)
o=sdf(fins,(-.7,-.55,-.55),(.7,.55,.55),.010,steel); o.location=(x,y,0)
for a in (-.30,0,.30): lathe([(a-.018,.30),(a-.018,.425),(a+.018,.425),(a+.018,.30)],(x,y,0),brass)
for s in (-1,1):
    f=lambda a,b,r,m,ch=.018: cyl(*(sorted((s*a,s*b))),r,m,ch)
    f(.62,.70,.47,brass); f(.72,.78,.36,glow); f(.80,1.02,.45,steel); f(.86,.90,.475,black); f(.94,.965,.47,brass); f(1.03,1.09,.35,black)
    # crown of six swept prongs holding the blade
    def crown(X,Y,Z):
        q=np.sqrt(Y*Y+Z*Z); a=np.arctan2(Z,Y); t=(X-1.02)/.50; r=.40+.13*np.sin(np.clip(t,0,1)*2.6)-.13*np.clip(t,0,1)
        w=np.abs((a/(np.pi/3)+.5)%1-.5)*(np.pi/3)*q-.115*np.clip(1.08-t,0,1)
        d=smax(np.abs(q-r)-.035,w,.02); d=smax(d,-(X-.98),.02); return smax(d,X-1.54,.02)
    o=sdf(crown,(.95,-.7,-.7),(1.6,.7,.7),.010,steel); o.location=(x,y,0); 
    if s<0: o.rotation_euler=(0,0,math.pi)
# studs
for a in (-.91+.0,.91): 
    for t in np.linspace(0,2*np.pi,9)[:-1]: sph((x+a*.985,y+.452*math.cos(t),.452*math.sin(t)),.022,brass,16)
def noisy(n,s,seed): 
    q=gaussian_filter(np.random.default_rng(seed).standard_normal(n),s,mode='wrap'); return q/q.std()
def tube(P,r,m):
    P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; U=np.cross(T,[0,1,0]); U/=np.linalg.norm(U,axis=1)[:,None]; W=np.cross(T,U); N=8; v=[]
    for p,a,b,q in zip(P,U,W,np.broadcast_to(r,len(P))): v+=[p+q*(a*math.cos(t)+b*math.sin(t)) for t in np.linspace(0,2*np.pi,N,endpoint=False)]
    mesh(v,[(k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j) for k in range(len(P)-1) for j in range(N)],m)
def blade(a,b,c,seed):
    s=np.sign(b-a); n=240; X=np.linspace(a,b,n); t=np.linspace(0,1,n)
    taper=np.sqrt(np.clip((1-t)/.05,0,1)); w=.115*taper*(1+.05*noisy(n,7,seed))+.001
    tube(np.c_[X,np.full(n,y),np.zeros(n)],w,emis(tuple(.80*np.array(c)+.20),11))
    # plasma filaments licking round the core
    for k in range(7):
        ph=rng.uniform(0,6.3); fr=rng.uniform(5,11); am=(.15+.05*noisy(n,6,seed+k+9)+.035*noisy(n,2.2,seed+k+40))*np.clip(t*12,0,1)*np.clip((1-t)*9,.1,1)
        an=ph+fr*t*abs(b-a)/3+.5*noisy(n,12,seed+k+70)
        tube(np.c_[X,y-.10-.05*np.cos(an),am*1.35*np.sin(an)],.0075*(.5+np.abs(noisy(n,9,seed+k))),emis(tuple(.85*np.array(c)+.15),7))
    d=bpy.data.lights.new('b','AREA'); d.shape='RECTANGLE'; d.size=abs(b-a); d.size_y=.2; d.color=c; d.energy=62; q=bpy.data.objects.new('b',d); q.location=((a+b)/2,y-.3,0); q.rotation_euler=(math.pi/2,0,0); bpy.context.collection.objects.link(q); q.visible_camera=False; q.visible_glossy=False
if i<2: blade(x+1.12,4.35 if i==0 else 4.35,GOLD,3)
if i>0: blade(x-1.12,-4.35,VIO,5)
if i==1:
    for s,c in ((1,GOLD),(-1,VIO)):
        for _ in range(90):
            p=np.array([x+s*1.45,y-.1,0]); v=np.array([s*abs(rng.normal(.45,.5)),-abs(rng.normal(.3,.3)),rng.normal(0,.8)]); l=rng.uniform(.03,.22); d=rng.uniform(.25,1.5); p=p+v*d+np.array([0,0,-.10*d*d]); v/=np.linalg.norm(v)
            rod(p,p+v*l,rng.uniform(.004,.012),emis(tuple(np.array(c)*.7+.3),14))
        for k in range(5): # arcs jumping back over the handle
            n=60; t=np.linspace(0,1,n); e=np.sin(np.pi*t); a0=x+s*1.35; a1=x+s*rng.uniform(.1,.7); h=rng.choice([-1,1])*rng.uniform(.5,.78)
            tube(np.c_[a0+(a1-a0)*t+.03*noisy(n,1.5,k+90)*e,y-.25*np.ones(n)-.2*e,h*(.35+.65*e)*np.clip(t*4,0.2,1)+.05*noisy(n,1.6,k+130+s)*e],.0065,emis(tuple(np.array(c)*.75+.25),10))
world([(1,.97,.92),(.7,.65,.85),(.4,.35,.7)][i],[.6,.32,.16][i])
area((-6,-9,9),(0,0,0),4,(1,.95,.88),[950,420,240][i]); area((7,-6,-3),(0,0,0),3,(.8,.8,1),[120,140,110][i])
area((x,-6,5),(x,y,0),1.2,(1,1,1),[80,90,90][i])
render(os.path.join(LAYERS,f'preview-blade-{st}'),sc,spp,bloom=.13)
