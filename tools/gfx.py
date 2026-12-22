# 라스트 브롱크스 칸 그림 전부 공통 읽기: blocks(이름, 자료) → [dict(c=칸 시작, n=칸 수, maps=[(위치,w,h)], pal=색표 위치·수, base)]
import struct,sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from PIL import Image,ImageDraw
D1='work/d1/MAIN/';D2='work/d2/05MAIN/'
def read(n): p=D2+n+'.BIN'; return open(p if os.path.exists(p) else D1+n+'.BIN','rb').read()
u32=lambda d,o:struct.unpack_from('>I',d,o)[0]
def seq(d,o,n):
    m=[]
    while o+4<=len(d):
        w,h=struct.unpack_from('>HH',d,o)
        if not(1<=w<=96 and 1<=h<=70) or o+4+2*w*h>len(d): break
        e=np.frombuffer(d[o+4:o+4+2*w*h],'>u2')&0x3ff
        if e.max()>n+1: break
        m.append((o,w,h)); o=(o+4+2*w*h+3)&~3
    return m,o
def blocks(n,d):
    B=[]
    if n in('SBG0','SBG2','SBG3','SELBG0','SELBG5','SELBG6'):
        o={'SBG0':0x104,'SBG2':0xc4,'SBG3':0xb4,'SELBG0':0x44,'SELBG5':0xe4,'SELBG6':0x64}[n]; ps,c=u32(d,o),u32(d,o+4); e=o+8+c*32
        m,q=seq(d,e,c); B.append(dict(c=o+8,n=c,maps=m,pal=(4,ps//2),end=q)); return B
    o,pal=0,(0,0)
    if u32(d,0)==0: pal=(4,15); o=0x20 if n=='SBG1' else 4
    while o+8<len(d):
        c=u32(d,o)
        if not 0<c<=1200: 
            if len(d)-o>8: print('!',n,'끊김',hex(o),d[o:o+16].hex())
            break
        e=o+4+c*32; best=None
        for k in range(0,130):
            m,q=seq(d,e+2*k,c)
            if m and(best is None or q>best[2]): best=(k,m,q)
            if m and k in(0,8,13,14,15,16,48) and q-e>40: best=(k,m,q); break
        k,m,q=best; p2=(e,k) if k else pal; B.append(dict(c=o+4,n=c,maps=m,pal=p2,end=q)); o=q
        if n=='SBG1' and o<len(d): pal=(o,13); o=(o+29)&~3
        while o+4<=len(d) and u32(d,o)>1200 and struct.unpack_from('>H',d,o)[0]==0: o+=2
    return B
def base(d,b): mx=max((np.frombuffer(d[o+4:o+4+2*w*h],'>u2')&0x3ff).max() for o,w,h in b['maps']); return 1 if mx==b['n'] else 0
def cells(d,b): a=np.frombuffer(d[b['c']:b['c']+b['n']*32],np.uint8); return np.stack([a>>4,a&15],-1).reshape(-1,8,8)
def idx(d,b,i,C=None,bs=None):
    C=cells(d,b) if C is None else C; bs=base(d,b) if bs is None else bs; q,w,h=b['maps'][i]; e=np.frombuffer(d[q+4:q+4+2*w*h],'>u2').astype(int).reshape(h,w); o=np.zeros((h*8,w*8),np.uint8)
    for y in range(h):
        for x in range(w):
            v=e[y,x]; k=(v&0x3ff)-bs
            if v and 0<=k<len(C):
                c=C[k]; c=c[:,::-1] if v&0x400 else c; c=c[::-1] if v&0x800 else c; o[y*8:y*8+8,x*8:x*8+8]=c
    return o,e
def rgb(v): v=np.asarray(v); return np.stack([(v&31)*8,(v>>5&31)*8,(v>>10&31)*8],-1).astype(np.uint8)
def color(d,b,i,**k):
    o,e=idx(d,b,i,**k); p,n=b['pal']; pal=np.zeros(4096,int); v=np.frombuffer(d[p:p+2*n],'>u2'); pal[:n]=v
    at=np.unique(e[e>0]>>12); lo=at.min() if len(at) else 0; pn=np.repeat(np.repeat(np.maximum((e>>12)-lo,0),8,0),8,1); return rgb(pal[pn*16+o])
def show(names,out,W=1500):
    x=y=rh=0;P=[]
    for n in names:
        d=read(n)
        for bi,b in enumerate(blocks(n,d)):
            C=cells(d,b); print(n,bi,'칸',hex(b['c']),b['n'],'색',b['pal'],'기준',base(d,b),'창',[(w,h) for _,w,h in b['maps']],'끝',hex(b['end']),hex(len(d)))
            for i in range(len(b['maps'])):
                a=color(d,b,i,C=C); w,h=a.shape[1]+6,a.shape[0]+13
                if x+w>W: x=0;y+=rh;rh=0
                P.append((x,y,'%s %d.%d'%(n,bi,i),a)); x+=w; rh=max(rh,h)
    im=Image.new('RGB',(W,y+rh),(60,0,60)); dr=ImageDraw.Draw(im)
    for x,y,t,a in P: im.paste(Image.fromarray(a),(x,y+11)); dr.text((x,y),t,fill=(255,255,0))
    im.save(out); print(out,im.size)
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); show(sys.argv[2:],sys.argv[1])
