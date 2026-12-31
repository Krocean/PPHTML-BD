"""crops.py out.jpg "file:x,y,w,h[:label]" ... --cell 760 --cols 3 : 화면 좌표(1280x720)로 잘라 크게 나란히"""
import sys; from PIL import Image, ImageDraw, ImageFont
Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; a=sys.argv[1:]; cell=760; cols=3
for k in ('--cell','--cols'):
    if k in a: i=a.index(k); v=int(a[i+1]); del a[i:i+2]; cell,cols=(v,cols) if k=='--cell' else (cell,v)
out=a.pop(0); ims=[]
for s in a:
    f,b,*l=s.split(':'); im=Image.open(f if f.startswith('/') else Y+'/'+f).convert('RGB'); k=im.width/1280; x,y,w,h=map(float,b.split(',')); c=im.crop(tuple(int(v*k) for v in (x,y,x+w,y+h))); c=c.resize((cell,int(cell*h/w)),Image.LANCZOS); ims.append((c,(l or [f.split('/')[-1]])[0]))
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]; H=sum(max(c.height for c,_ in r)+24 for r in rows); W=cell*cols+8*(cols-1); S=Image.new('RGB',(W,H),(20,20,20)); d=ImageDraw.Draw(S); y=0
for r in rows:
    for i,(c,l) in enumerate(r): S.paste(c,(i*(cell+8),y+22)); d.text((i*(cell+8)+4,y+4),l,fill=(255,255,255))
    y+=max(c.height for c,_ in r)+24
S.save(out if out.startswith('/') else Y+'/'+out,quality=90); print(S.size)
