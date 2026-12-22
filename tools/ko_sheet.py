# 만든 그림 시트: python tools/ko_sheet.py 출력.png 파일… (build/gfx 것을 원래 형식으로 다시 읽어 그림)
import sys,os;sys.path[:0]=['tools'];sys.stdout.reconfigure(encoding='utf-8')
import gfx,numpy as np
from PIL import Image,ImageDraw
from scr import maps as smaps
from repack import Pic
import ko_gfx as K
def pics(n,d):
    S={'SCR_MNU':[(0x312c,0x36c,0x2f28,range(13))],'SCR_RAM':[(0xda40,0xb6b,0xd83c,range(7))],'SCR_MOV':[(0x357c,0x43e,0x3178,range(13))],'SCR_MOV2':[(0x5de0,0x43e,None,range(13))]}
    if n in S:
        for c,k,p,ix in S[n]: m,_=smaps(d); yield Pic(d,c,k,[m[i] for i in ix],K.u16(d,p,256) if p else K.u16(gfx.read('SCR_MOV'),0x3178,256),0,False,0xfff,12,banks=0)
    elif n.startswith('SCR_OPT'):
        m,_=smaps(d); yield Pic(d,0x2e80,0x468,m[:48],K.u16(d,0x2a7c,256),0,False,0xfff,12,banks=0); yield Pic(d,0xbb84,0x371,m[48:77],K.u16(d,0x2e80-516,256),0,True,0x3ff,12,banks=0)
    else:
        o=gfx.read(n)
        for b in gfx.blocks(n,o): p,k=b['pal']; yield Pic(d,b['c'],b['n'],b['maps'],K.u16(d,p,k),gfx.base(o,b))
def sheet(out,names,new=True,W=1500,sc=1):
    x=y=rh=0;L=[]
    for n in names:
        d=open('build/gfx/%s.BIN'%n,'rb').read() if new else gfx.read(n)
        for bi,P in enumerate(pics(n,d)):
            for i in range(len(P.maps)):
                R,T,_,_=P.open(i); a=R.copy(); a[T]=(70,90,140); a=np.repeat(np.repeat(a,sc,0),sc,1).astype(np.uint8); w,h=a.shape[1]+6,a.shape[0]+13
                if x+w>W: x=0;y+=rh;rh=0
                L.append((x,y,'%s %d.%d'%(n,bi,i),a)); x+=w; rh=max(rh,h)
    im=Image.new('RGB',(W,y+rh),(60,0,60)); dr=ImageDraw.Draw(im)
    for x,y,t,a in L: im.paste(Image.fromarray(a),(x,y+11)); dr.text((x,y),t,fill=(255,255,0))
    im.save(out); print(out,im.size)
if __name__=='__main__': 
    a=sys.argv[1:]; old='-o' in a; sc=2 if '-2' in a else 1; a=[x for x in a if x[0]!='-']; sheet(a[0],a[1:],not old,sc=sc)
