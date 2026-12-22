# -*- coding: utf-8 -*-
"""칸 그림 고쳐 그리기 공통 엔진: Pic(파일 자료, 묶음) → 창마다 RGB 화폭·투명 표시 → 글자 그리기 → 칸 재포장(원래 칸 수 안, 안 바뀐 칸은 번호 그대로)"""
import struct,sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import gfx
F='C:/claude/utils/font/'
FONTS=dict(b=F+'nanum-gothic/NanumGothicBold.ttf',x=F+'nanum-gothic/NanumGothicExtraBold.ttf',r=F+'nanum-gothic/NanumGothic.ttf',jua=F+'jua/Jua-Regular.ttf',brush=F+'nanumbrushscript/NanumBrushScript-Regular.ttf',pen=F+'nanum-pen/NanumPenScript-Regular.ttf',dok=F+'eastseadokdo/EastSeaDokdo-Regular.ttf',bh=F+'blackhansans/BlackHanSans-Regular.ttf',do=F+'dohyeon/DoHyeon-Regular.ttf',gae=F+'gaegu/Gaegu-Regular.ttf',hi=F+'himelody/HiMelody-Regular.ttf')
import re
def norm(t): return re.sub(r'([,.!?…]) +',r'\1',t)
class Pic:
    def __init__(s,d,c,n,maps,pal,base=0,flip=True,mask=0x3ff,shift=12,banks=None,opaque=False):
        s.op=opaque
        s.d=bytearray(d); s.o=bytes(d); s.c,s.n,s.maps,s.base,s.flip,s.mask,s.shift=c,n,maps,base,flip,mask,shift
        s.pal=np.zeros((16,16),int); p=np.asarray(pal)[:256]; s.pal.reshape(-1)[:len(p)]=p; s.nb=max(1,(len(p)+15)//16); s.plen=len(p)
        a=np.frombuffer(s.o[c:c+n*32],np.uint8); s.C=np.stack([a>>4,a&15],-1).reshape(-1,8,8); s.E={}; s.can={}
        for i,(q,w,h) in enumerate(maps): s.E[i]=np.frombuffer(s.o[q+4:q+4+2*w*h],'>u2').astype(int).reshape(h,w)
        lo=[int((e[(e&mask)>0]>>shift).min()) for e in s.E.values() if ((e&mask)>0).any()]; s.lo=min(lo) if lo else 0
        if banks is not None: s.lo=banks
    def cell(s,v):
        k=(v&s.mask)-s.base
        if v==0 or not 0<=k<s.n: return np.zeros((8,8),np.uint8)
        c=s.C[k]
        if s.flip: c=c[:,::-1] if v&0x400 else c; c=c[::-1] if v&0x800 else c
        return c
    def open(s,i):
        """→ (RGB float 화폭, 투명 표시)"""
        e=s.E[i]; h,w=e.shape; ix=np.zeros((h*8,w*8),int); bk=np.zeros((h*8,w*8),int)
        for y in range(h):
            for x in range(w): ix[y*8:y*8+8,x*8:x*8+8]=s.cell(e[y,x]); bk[y*8:y*8+8,x*8:x*8+8]=max(0,(e[y,x]>>s.shift)-s.lo)&15
        R=gfx.rgb(s.pal[bk,ix]).astype(float); z=(ix==0)&(not s.op); s.can[i]=[R.copy(),z.copy(),R.copy(),z.copy()]; return s.can[i]
    def used(s,i):
        """창에서 쓰는 색(투명 빼고) → [(수,rgb)]"""
        R,T=s.can[i][2],s.can[i][3]; u,c=np.unique(R[~T],axis=0,return_counts=True); k=np.argsort(-c); return [(int(c[j]),tuple(u[j])) for j in k]
    def ink(s,i,box=None):
        T=~s.can[i][3]; 
        if box: m=np.zeros_like(T); x0,y0,x1,y1=box; m[y0:y1,x0:x1]=1; T=T&m
        ys,xs=np.where(T); return (xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(ys) else None
    def close(s,quiet=True):
        """고친 창 → 칸·창 쓰기"""
        blank=None; new={}; ent={}
        PR=[gfx.rgb(s.pal[b]).astype(float) for b in range(s.nb)]
        for i,(R,T,R0,T0) in s.can.items():
            e=s.E[i]; h,w=e.shape; ch=((R!=R0).any(-1)|(T!=T0)); blk=[v for v in np.unique(e) if not s.cell(v).any()]
            bl=max(blk,key=lambda v:(e==v).sum()) if blk else None
            out=e.copy()
            for y in range(h):
                for x in range(w):
                    q=(slice(y*8,y*8+8),slice(x*8,x*8+8))
                    if not ch[q].any(): continue
                    t=T[q]; r=R[q]
                    if t.all() and bl is not None: out[y,x]=bl; continue
                    b0=max(0,(e[y,x]>>s.shift)-s.lo)&15; best=None
                    for b in [b0]+[k for k in range(s.nb) if k!=b0]:
                        D=((r[:,:,None]-PR[b][None,None])**2).sum(-1); D[:,:,0]=D[:,:,0] if s.op else 1e9
                        if (b+1)*16>s.plen: D[:,:,s.plen-b*16:]=1e9
                        g=D.argmin(-1); er=np.where(t,0,D.min(-1)).sum()+(0 if b==b0 else 1500)
                        if best is None or er<best[0]: best=(er,b,np.where(t,0,g).astype(np.uint8))
                        if b==b0 and er<400: break
                    ent[i,y,x]=(best[1],best[2])
            new[i]=out
        use=np.zeros(s.n,bool)          # 그대로 남는 칸
        for i,e in s.E.items():
            for y in range(e.shape[0]):
                for x in range(e.shape[1]):
                    if (i,y,x) in ent: continue
                    v=(new[i] if i in new else e)[y,x]; k=(v&s.mask)-s.base
                    if 0<=k<s.n: use[k]=1
        ref=np.zeros(s.n,bool)
        for e in s.E.values():
            k=(e&s.mask)-s.base; k=k[(k>=0)&(k<s.n)]; ref[k]=1
        free=[k for k in range(s.n) if ref[k] and not use[k] and (k or s.base)]; keep={}
        def forms(c): return [(c,0)]+([(c[:,::-1],0x400),(c[::-1],0x800),(c[::-1,::-1],0xc00)] if s.flip else [])
        for k in range(s.n):
            if use[k] and (k or s.base):
                for c,f in forms(s.C[k]): keep.setdefault(c.tobytes(),(k,f))
        U={}                              # 새 칸
        for key,(b,c) in ent.items():
            t=c.tobytes()
            if t in keep or t in U: continue
            hit=None
            for g,f in forms(c):
                if g.tobytes() in U: hit=(U[g.tobytes()][0],f^U[g.tobytes()][1])
            if hit: U[t]=(hit[0],hit[1]); continue
            U[t]=(len({v[0] for v in U.values()}),0)
        P={v[0]:np.frombuffer(t,np.uint8).reshape(8,8) for t,v in U.items() if v[1]==0}; need=len(P); alias={}
        if need>len(free):                # 넘치면 가장 비슷한 칸끼리 합침(밝기 차 최소)
            L=gfx.rgb(s.pal[0]).astype(float).sum(-1); ids=list(P); V=np.stack([L[P[j]] for j in ids]).reshape(len(ids),-1); M=np.stack([(P[j]==0) for j in ids]).reshape(len(ids),-1)*400.; X=np.concatenate([V,M],1); D=((X[:,None]-X[None])**2).sum(-1); np.fill_diagonal(D,1e18); cnt={}
            live=set(range(len(ids))); worst=0
            for _ in range(need-len(free)):
                a,b=divmod(int(D.argmin()),len(ids)); worst=max(worst,D[a,b]); alias[ids[b]]=ids[a]; D[b,:]=1e18; D[:,b]=1e18
            print('    칸 합침',need-len(free),'최대 차 %.0f'%(worst**.5))
        def res(j):
            while j in alias: j=alias[j]
            return j
        num={}; it=iter(free)
        for j in P:
            if res(j)==j: num[j]=next(it)
        s.C=s.C.copy()
        for j,k in num.items(): s.C[k]=P[j]
        for (i,y,x),(b,c) in ent.items():
            t=c.tobytes()
            if t in keep: k,f=keep[t]
            else: j,f=U[t]; k=num[res(j)]
            v=(k+s.base)|f|((b+s.lo)<<s.shift); assert (k+s.base)&~s.mask==0; new[i][y,x]=v
        a=s.C.reshape(-1,2); s.d[s.c:s.c+s.n*32]=(a[:,0]<<4|a[:,1]).astype(np.uint8).tobytes()
        for i,e in new.items(): q,w,h=s.maps[i]; s.d[q+4:q+4+2*w*h]=e.astype('>u2').tobytes(); s.E[i]=e
        if not quiet: print('    새 칸 %d / 빈 칸 %d'%(need,len(free)))
        # 되읽기 검산: 합친 칸 말고는 투명 자리가 화폭과 같아야 하고, 안 고친 창은 그대로
        bad=0
        for i,(R,T,R0,T0) in s.can.items():
            e=s.E[i]; t=np.block([[s.cell(v)==0 for v in r] for r in e]); bad+=sum(bool((t[y:y+8,x:x+8]!=T[y:y+8,x:x+8]).any()) for y in range(0,T.shape[0],8) for x in range(0,T.shape[1],8))
        assert alias or s.op or bad==0,bad
        assert len(s.d)==len(s.o); return bytes(s.d)
_fc={}
def font(k,z): return _fc.setdefault((k,z),ImageFont.truetype(FONTS[k],z))
K=8
def raster(t,adv,H,f='b',sx=None,track=0,vert=False):
    """글 한 줄 → 덮임(0~1) 큰 그림(K배), 한글 한 글자 폭 = adv 점, 한글 잉크 높이 = H 점. (배열, 폭, 높이) 잉크 상자에 딱 맞춤"""
    ft=font(f,200); b=ft.getbbox('뷁훨'); a=ft.getlength('가'); sy=H*K/(b[3]-b[1]); sx=(adv-track)*K/a if sx is None else sx*K
    x=0;P=[]
    for ch in t: P.append((ch,x)); x+=(ft.getlength(ch)*(.8 if ch==' ' else 1))+track*K/sx
    W=int(x)+80; im=Image.new('L',(W,340),0); d=ImageDraw.Draw(im)
    for ch,q in P: d.text((40+q,40-b[1]),ch,font=ft,fill=255)
    im=im.resize((max(1,round(W*sx)),max(1,round(340*sy))),Image.BOX if sx<1 else Image.BICUBIC); g=np.asarray(im).astype(float)/255
    c=np.where((g>.3).any(0))[0]; y0=round(40*sy); y1=round((40+b[3]-b[1])*sy); m=round(12*sy); g=g[max(0,y0-m):y1+m,c[0]:c[-1]+1]; return g,y0-max(0,y0-m)
def dilate(g,rx,ry):
    r=g.copy(); X,Y=int(rx*K),int(ry*K)
    for dy in range(-Y,Y+1,2):
        w=int(X*(1-(dy/max(1,Y))**2)**.5)
        for dx in sorted({-w,-w//2,0,w//2,w}):
            s=np.roll(np.roll(g,dy,0),dx,1); r=np.maximum(r,s)
    return r
def put(c,t,x,y,adv=24,H=21,fill=(248,248,248),line=None,r=(2,2),f='b',maxw=None,align='l',shadow=None,track=0,slant=0,tex=None,sx=None):
    """화폭 c=[RGB,투명…] 에 글. (x,y)=잉크 왼쪽·위(한글 기준). align l/c/r, maxw 넘으면 가로로 좁힘. 테두리 없는 투명 자리는 가림 0.5 에서 끊음"""
    t=norm(t); g,oy=raster(t,adv,H,f,track=track,sx=sx); w=g.shape[1]/K
    if maxw and w>maxw:
        k=maxw/w; g,oy=raster(t,adv*k,H,f,track=track*k); q=0
        while g.shape[1]/K>maxw+.01 and q<9: q+=1; k*=.985; g,oy=raster(t,adv*k,H,f,track=track*k)
        w=g.shape[1]/K
        if k<.78 and len(t)>1: print('    ! 많이 좁힘 %.2f'%k,t)
    x=x-w/2 if align=='c' else x-w if align=='r' else x
    if callable(fill): pass
    p=int(8*K); fx,fy=int(round((x-int(np.floor(x)))*K)),0; X0=int(np.floor(x))-8; Y0=int(y)-8-0
    R,T=c[0],c[1]; hh=(g.shape[0]+2*p+K-1)//K; ww=(g.shape[1]+fx+2*p+K-1)//K; G=np.zeros((hh*K,ww*K)); G[p-oy:p-oy+g.shape[0],p+fx:p+fx+g.shape[1]]=g
    if slant: 
        for yy in range(G.shape[0]): G[yy]=np.roll(G[yy],int(round((G.shape[0]/2-yy)*slant)))
    down=lambda a:a.reshape(hh,K,ww,K).mean((1,3))
    lay=[]
    if shadow: sc,dx,dy,rr=shadow; lay.append((down(np.roll(np.roll(dilate(G,*rr),int(dy*K),0),int(dx*K),1)),sc))
    if line is not None: lay.append((down(dilate(G,*r)),line))
    A=down(G)
    if tex is not None: A=A*tex(hh,ww)
    lay.append((A,fill))
    ya,yb,xa,xb=max(0,Y0),min(R.shape[0],Y0+hh),max(0,X0),min(R.shape[1],X0+ww); sl=(slice(ya-Y0,yb-Y0),slice(xa-X0,xb-X0)); q=(slice(ya,yb),slice(xa,xb))
    cut=np.zeros((hh,ww),bool); cut[sl]=1; assert not (np.max([l[0] for l in lay],0)>.5)[~cut].any(),('화폭 밖',t)
    for i,(al,col) in enumerate(lay):
        a=al[sl]; tr=T[q]; col=np.asarray(col(hh,ww)[sl] if callable(col) else col,float)*np.ones(a.shape+(3,))
        # 투명 자리: 절반 넘게 덮일 때만 칠함. 첫 층은 온색, 글자 층은 바로 아래 층 색 위에 섞음
        base=R[q]; solid=(a>=(.5 if len(lay)>1 else .12))&tr; soft=~tr
        n=base.copy(); n[soft]=(base*(1-a[...,None])+col*a[...,None])[soft]; 
        if len(lay)==1: n[solid]=(col*a[...,None])[solid]
        else: n[solid]=col[solid]
        if i==0: o=solid|soft; nb=np.zeros_like(o); nb[1:]|=o[:-1]; nb[:-1]|=o[1:]; nb[:,1:]|=o[:,:-1]; nb[:,:-1]|=o[:,1:]; solid&=nb
        R[q]=n; T[q]=tr&~solid
    return x,w
def gwid(t,cw=24): return sum(8 if ch in ' ·.,!()' else cw if ord(ch)>255 or ch in 'W~&M' else 16 for ch in norm(t))
def gput(c,t,x,y,cw=24,H=20,fill=(248,248,248),line=(0,0,0),r=(2,2),f='b'):
    """8점 눈금 글: 글자마다 따로 그려 같은 글자 = 같은 칸. x 는 8의 배수"""
    assert x%8==0; rx=r[0] if line is not None else .5
    for ch in norm(t):
        k=gwid(ch,cw)
        if ch!=' ':
            g=raster(ch,cw-2*rx+.6,H,f)[0].shape[1]/K; m=k-2*rx; sub=[np.zeros((c[0].shape[0],k,3)),np.ones((c[0].shape[0],k),bool)]
            put(sub,ch,x*0+(rx if g>=m or ch in '.,' else (k-g)/2),y,cw-2*rx+.6,H,fill,line,r,f,maxw=max(2,m))
            q=(slice(None),slice(x,x+k)); on=~sub[1]; c[0][q][on]=sub[0][on]; c[1][q][on]=False
        x+=k
    return x
def wput(c,t,x,y,adv=17.5,H=20,fill=(248,248,248),line=(0,0,0),r=(1.6,2),f='b'):
    """낱말 단위로 8점 눈금에 맞춤(같은 낱말 = 같은 칸)"""
    for w in norm(t).split(' '):
        g=raster(w,adv,H,f)[0].shape[1]/K; k=int(np.ceil((g+2*r[0]-1.6)/8))*8; sub=[np.zeros((c[0].shape[0],k,3)),np.ones((c[0].shape[0],k),bool)]; put(sub,w,r[0],y,adv,H,fill,line,r,f,maxw=k-2*r[0])
        q=(slice(None),slice(x,x+k)); on=~sub[1]; c[0][q][on]=sub[0][on]; c[1][q][on]=False; x+=k+(8 if k-g-2*r[0]<4 else 0)
    return x
def clear(c,box=None,rgb=None):
    x0,y0,x1,y1=box or (0,0,c[0].shape[1],c[0].shape[0])
    if rgb is None: c[1][y0:y1,x0:x1]=True
    else: c[0][y0:y1,x0:x1]=rgb; c[1][y0:y1,x0:x1]=False
