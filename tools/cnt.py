# 디스크 2 «칸 수» 형식: 읽기(뒤집기·색 반영)
import struct,sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from PIL import Image,ImageDraw
from cntview import parse
D='work/d2/05MAIN/'
def load(n,D=D):
    d=open(D+n+'.BIN','rb').read(); c,e,p,m=parse(d); a=np.frombuffer(d[4:e],np.uint8); C=np.stack([a>>4,a&15],-1).reshape(-1,8,8); pal=np.frombuffer(d[e:p],'>u2').astype(int); return d,C,pal,m,p
def base(C): return 0 if C[0].any() else 1   # 첫 칸이 빈칸이면 번호 1 = 칸 0
def rgb(v): v=np.asarray(v); return np.stack([(v&31)*8,(v>>5&31)*8,(v>>10&31)*8],-1).astype(np.uint8)
def idx(d,C,m):
    q,w,h=m; e=np.frombuffer(d[q+4:q+4+2*w*h],'>u2').astype(int); o=np.zeros((h*8,w*8),np.uint8); P=np.zeros((h,w),int)
    for i,x in enumerate(e):
        k=(x&0x3ff)-base(C); c=C[k] if x and 0<=k<len(C) else np.zeros((8,8),np.uint8)
        if x&0x400: c=c[:,::-1]
        if x&0x800: c=c[::-1]
        o[i//w*8:i//w*8+8,i%w*8:i%w*8+8]=c; P[i//w,i%w]=x>>12
    return o,P
def lum(d,C,pal,m,b=0):
    o,_=idx(d,C,m); pal=np.concatenate([pal,np.zeros(256,int)])[b:]; return rgb(pal)[o]
if __name__=='__main__':
    from scrview import sheet
    L=[]
    for n in sys.argv[2:]:
        d,C,pal,m,p=load(n)
        for i,x in enumerate(m): L.append(('%s %d'%(n,i),lum(d,C,pal,x)))
    x=y=rh=0;P=[];W=1500
    for t,a in L:
        w,h=a.shape[1]+6,a.shape[0]+13
        if x+w>W: x=0;y+=rh;rh=0
        P.append((x,y,t,a)); x+=w; rh=max(rh,h)
    im=Image.new('RGB',(W,y+rh),(60,0,60)); dr=ImageDraw.Draw(im)
    for x,y,t,a in P: im.paste(Image.fromarray(a),(x,y+11)); dr.text((x,y),t,fill=(255,255,0))
    im.save(sys.argv[1])
