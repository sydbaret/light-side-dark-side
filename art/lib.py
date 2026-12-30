import bpy,numpy as np,math,os
LAYERS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'layers')
TMP=os.path.join(LAYERS,f'tmp-{os.getpid()}.exr')
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
L,R=3.0,1.0
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True
    return s
def world(c,k):
    b=[n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND'][0]
    b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=k
def mat(c=(.8,.8,.8),rough=.5,metal=0,em=None,k=0,coat=0,trans=0,ior=1.45,sss=0,bump=0,bscale=20,noise=None,nscale=3,sheen=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree
    p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; I=p.inputs
    I['Base Color'].default_value=(*c,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.05
    I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Sheen Weight'].default_value=sheen
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.12,.07,.04)
    if em: I['Emission Color'].default_value=(*em,1); I['Emission Strength'].default_value=k
    tc=nt.nodes.new('ShaderNodeTexCoord')
    def nz(s,d=6):
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']); return n
    if bump:
        b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02
        nt.links.new(nz(bscale).outputs[0],b.inputs['Height']); nt.links.new(b.outputs[0],I['Normal'])
    if noise:
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*noise,1)
        r.color_ramp.elements[0].position=.38; r.color_ramp.elements[1].position=.62
        nt.links.new(nz(nscale,8).outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],I['Base Color'])
    return m
def emis(c,k):
    m=bpy.data.materials.new('e'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=k; nt.links.new(e.outputs[0],o.inputs[0]); return m
def grad(stops,z0,z1,k=1):
    """emissive vertical gradient in world z"""
    m=emis((1,1,1),k); nt=m.node_tree; e=[n for n in nt.nodes if n.type=='EMISSION'][0]
    g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); r=nt.nodes.new('ShaderNodeValToRGB')
    mr.inputs[1].default_value=z0; mr.inputs[2].default_value=z1
    nt.links.new(g.outputs['Position'],s.inputs[0]); nt.links.new(s.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],e.inputs[0])
    el=r.color_ramp.elements
    while len(el)<len(stops): el.new(.5)
    for q,(p,c) in zip(el,stops): q.position=p; q.color=(*c,1)
    return m
def mesh(v,f,m,smooth=True):
    me=bpy.data.meshes.new('o'); me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o); me.materials.append(m); return o
def stad(r,y,n=64,l=L):
    a=np.linspace(-np.pi/2,np.pi/2,n); b=np.linspace(np.pi/2,3*np.pi/2,n)
    p=np.r_[np.c_[l+r*np.cos(a),r*np.sin(a)],np.c_[-l+r*np.cos(b),r*np.sin(b)]]
    return np.c_[p[:,0],np.full(len(p),y),p[:,1]]
def loft(rings,m,smooth=True,l=L):
    P=[stad(r,y,l=l) for r,y in rings]; n=len(P[0]); f=[]
    for i in range(len(P)-1):
        for j in range(n): k=(j+1)%n; f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    return mesh(np.vstack(P),f,m,smooth)
def housing(page,rim,inner,depth=1.2,w=.16,h=.14):
    loft([(R+w*.9,0),(60,0)],page,False)
    t=np.linspace(0,np.pi,24); loft([(R+w/2+w/2*np.cos(a),-h*np.sin(a)) for a in t],rim)
    loft([(R,0),(R,.02),(R,depth)],inner)
def cap(y,m): # stadium disc
    p=stad(R,y); return mesh(p,[tuple(range(len(p)))],m,False)
def sdf(fn,lo,hi,res,m,**k):
    ax=[np.arange(a,b+res,res,dtype=np.float32) for a,b in zip(lo,hi)]
    X,Y,Z=np.meshgrid(*ax,indexing='ij'); d=fn(X,Y,Z)
    v,f,_,_=marching_cubes(d,0,spacing=(res,)*3); return mesh(v+np.array(lo),f[:,::-1],m)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(X,Y,Z,c,r):
    x,y,z=(X-c[0])/r[0],(Y-c[1])/r[1],(Z-c[2])/r[2]; q=np.sqrt(x*x+y*y+z*z); return (q-1)*(min(r) if np.isscalar(r[0]) else r[1])
def sph(c,r,m,seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=r,location=c); o=bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def rod(a,b,r,m):
    a,b=np.array(a,float),np.array(b,float); d=b-a; n=np.linalg.norm(d); d/=n
    u=np.cross(d,[0,0,1]) if abs(d[2])<.9 else np.cross(d,[1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); v=[];f=[];N=20
    pr=[(-r,0.001)]+[(-r*math.cos(t),r*math.sin(t)) for t in np.linspace(.3,1.57,5)]
    pr=pr+[(n-x,q) for x,q in pr[::-1]]
    for x,q in pr:
        for t in np.linspace(0,2*np.pi,N,endpoint=False): v.append(a+d*x+q*(u*math.cos(t)+w*math.sin(t)))
    for i in range(len(pr)-1):
        for j in range(N): k=(j+1)%N; f.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
    return mesh(v,f,m)
def lathe(prof,c,m,axis='x',n=96):
    v=[];f=[]
    for x,q in prof:
        for t in np.linspace(0,2*np.pi,n,endpoint=False):
            v.append((c[0]+x,c[1]+q*math.cos(t),c[2]+q*math.sin(t)) if axis=='x' else (c[0]+q*math.cos(t),c[1]+x,c[2]+q*math.sin(t)))
    for i in range(len(prof)-1):
        for j in range(n): k=(j+1)%n; f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    return mesh(v,f,m)
def area(loc,to,size,c,k):
    d=bpy.data.lights.new('a','AREA'); d.size=size; d.color=c; d.energy=k; o=bpy.data.objects.new('a',d); o.location=loc
    from mathutils import Vector
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
def render(out,scale=.5,spp=48,bloom=.12,expo=1.0,W=1600,H=660,cam=(0,-26,2.2),fov=11.4,sat=1.0):
    from mathutils import Vector
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o
    c.lens_unit='FOV'; c.angle=math.radians(2*fov*1.09); o.location=cam; o.rotation_euler=(Vector((0,0,0))-Vector(cam)).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=int(W*scale); s.render.resolution_y=int(H*scale); s.cycles.samples=spp; s.cycles.use_denoising=True
    s.cycles.sample_clamp_indirect=6; s.cycles.caustics_reflective=False
    s.view_settings.view_transform='Raw'; s.render.image_settings.file_format='OPEN_EXR'; s.render.filepath=TMP
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(TMP,check_existing=False); w,h=im.size; a=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,-1)[::-1,:,:3]; np.save(out+'.npy',a)
    post(a,out,bloom,expo,sat)
def post(a,out,bloom,expo,sat=1.0):
    from PIL import Image
    a=np.maximum(a,0)*expo; w=a.shape[1]; hi=np.minimum(np.maximum(a-.9,0),14); g=0
    for s,k in ((.003,.5),(.01,.3),(.03,.22),(.08,.16)): g=g+k*np.stack([gaussian_filter(hi[...,i],w*s) for i in range(3)],-1)
    x=a+bloom*4*g; lum=x.max(-1,keepdims=True)
    # hue-keeping shoulder, bleeding to white when very bright
    t=np.where(lum<.7,lum,.7+.3*(1-np.exp(-(lum-.7)/.55))); y=x/np.maximum(lum,1e-6)*t
    y=y+(t-y)*np.clip((lum-1.4)/9,0,.92); l=y.mean(-1,keepdims=True); y=np.clip(l+(y-l)*sat,0,1)
    y=np.where(y<.0031308,12.92*y,1.055*y**(1/2.4)-.055)
    y=y+(np.random.default_rng(1).random(y.shape)-.5)/255
    Image.fromarray((np.clip(y,0,1)*255).round().astype('uint8')).save(out+'.png')
SPP=int(os.environ.get('SPP',32))
def renderA(out,crop=None,scale=1.0,cam=(0,-26,2.2),transparent=True,expo=1.0):
    """crop=(cx,cy,w,h) in 1600x660 plate pixels"""
    from mathutils import Vector
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o
    c.lens_unit='FOV'; c.angle=math.radians(2*11.4*1.09); o.location=cam; o.rotation_euler=(Vector((0,0,0))-Vector(cam)).to_track_quat('-Z','Y').to_euler()
    r=s.render; r.resolution_x=int(1600*scale); r.resolution_y=int(660*scale); r.film_transparent=transparent
    s.cycles.samples=SPP; s.cycles.use_denoising=True; s.cycles.sample_clamp_indirect=6; s.cycles.caustics_reflective=False
    if crop:
        cx,cy,w,h=crop; r.use_border=True; r.use_crop_to_border=True
        r.border_min_x=(cx-w/2)/1600; r.border_max_x=(cx+w/2)/1600; r.border_min_y=1-(cy+h/2)/660; r.border_max_y=1-(cy-h/2)/660
    s.view_settings.view_transform='Raw'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGBA'; r.filepath=os.path.join(LAYERS,out+'.exr')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(r.filepath); w,h=im.size; a=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1]
    A=np.clip(a[...,3:],0,1); x=np.maximum(a[...,:3]/np.maximum(A,1e-4),0)*expo; lum=x.max(-1,keepdims=True)
    t=np.where(lum<.7,lum,.7+.3*(1-np.exp(-(lum-.7)/.55))); y=x/np.maximum(lum,1e-6)*t; y=y+(t-y)*np.clip((lum-1.4)/9,0,.92)
    y=np.where(y<.0031308,12.92*y,1.055*np.maximum(y,1e-9)**(1/2.4)-.055)
    from PIL import Image
    Image.fromarray((np.clip(np.concatenate([y,A],-1),0,1)*255).round().astype('uint8')).save(os.path.join(LAYERS,out+'.png')); os.remove(r.filepath)
