# packs the layers in art/layers into js/art.js, and builds dist/four-sliders.html (everything in one file)
import base64,io,os,sys,numpy as np
from PIL import Image
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); L=os.path.join(ROOT,'art','layers',''); out={}
def add(k,im,q=88,size=None):
    if size: im=im.resize(size,3)
    b=io.BytesIO(); im.save(b,'WEBP',quality=q,method=5); out[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(); print(k,im.size,len(b.getvalue())//1024,'KB')
o=lambda n:Image.open(L+n+'.png')
for a,b in (('b','blade'),('s','suns'),('j','jump')):
    for s in ('light','mid','dark'): im=o(f'{b}-plate-{s}'); add(f'{a}p{s[0]}',im.convert('RGB') if a=='b' else im)
for s in ('light','mid','dark'): add('bh'+s[0],o(f'blade-hilt-{s}'))
add('moon',o('moon')); add('jbl',o('jump-bg-light').convert('RGB')); add('jbd',o('jump-bg-dark').convert('RGB'))
at=None
for i in range(9):
    im=o(f'ship-{i}'); at=at or Image.new('RGBA',(im.width*3,im.height*3)); at.paste(im,(i%3*im.width,i//3*im.height))
add('ship',at)
for s,k in (('light','l'),('mid','m'),('dark','d'),('lit','n')): add('pp'+k,o('port-plate-'+s).convert('RGB'),86)
for s in ('light','mid','dark'): add('rb'+s[0],o('port-bot-'+s)); add('rw'+s[0],o('port-wheel-'+s),88,(300,300))
read=lambda f:open(os.path.join(ROOT,f)).read()
open(os.path.join(ROOT,'js','art.js'),'w').write('// picture layers for the four sliders, made by art/pack.py\nconst ART={\n'+',\n'.join(f'{k}:"{v}"' for k,v in out.items())+'\n};\n')
import re
h=read('index.html').replace('<link rel="stylesheet" href="css/style.css">','<style>\n'+read('css/style.css')+'</style>')
h=re.sub(r'<script src="(js/[^"]+)"></script>',lambda m:'<script>\n'+read(m[1])+'</script>',h)
os.makedirs(os.path.join(ROOT,'dist'),exist_ok=True); open(os.path.join(ROOT,'dist','four-sliders.html'),'w').write(h); print(len(h)//1024,'KB')
