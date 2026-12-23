# -*- coding: utf-8 -*-
"""그림 글자 한글화: python tools/ko_gfx.py [파일…] → build/gfx/<파일>.BIN + work/ko/<파일>_{전,후}.png. 번역 지정은 이 파일 아래 표 + trans/moves_ko.txt"""
import sys,os,struct;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np
from PIL import Image
import gfx
from scr import maps as smaps
from repack import *
u16=lambda d,o,n:np.frombuffer(d[o:o+2*n],'>u2').astype(int)
W_=(255,255,255); BK=(0,0,0)
def scr(n,c,cnt,pal,mask=0xfff,flip=False,idx=None,at=0):
    d=gfx.read(n); m,_=smaps(d); m=m if idx is None else [m[i] for i in idx]; return Pic(d,c,cnt,m,u16(d,pal,256) if isinstance(pal,int) else pal,0,flip,mask,12,banks=0)
def d2(n,bi=0):
    d=gfx.read(n); b=gfx.blocks(n,d)[bi]; p,k=b['pal']; return Pic(d,b['c'],b['n'],b['maps'],u16(d,p,k),gfx.base(d,b))
def bg(P,i):
    c=P.open(i); return c
def dark(P,i):
    u=P.used(i); t=sum(n for n,_ in u); k=[(sum(c),c,n) for n,c in u]; m=min(k); return m[1] if m[2]>.06*t else None
def bright(P,i): u=P.used(i); M=max(sum(c) for _,c in u); return max((n,c) for n,c in u if sum(c)>=.93*M)[1]
def one(P,i,t,adv=24,H=21,y=None,x=None,r=(2,2),align='l',fill=None,line='auto',f='b',box=None,maxw=None,gap=19,**k):
    """창 전체(또는 box)를 비우고 한두 줄. 색·자리는 원본 잉크에서"""
    c=P.open(i); b=P.ink(i,box); fill=fill or bright(P,i); line=dark(P,i) if line=='auto' else line; clear(c,box or None); L=t.split('|'); W=c[0].shape[1]; ry=r[1] if line else 0; rx=r[0] if line else 0
    lim=(box[2]-box[0] if box else W)-2*rx-(0 if box else 1)
    for j,s in enumerate(L):
        yy=(y if y is not None else round((b[1]+b[3])/2-(H+gap*0)/2) if len(L)==1 else b[1]+ry)+j*gap
        X=(x if x is not None else (b[0]+b[2])/2 if align=='c' else max(b[0]+rx,rx))
        put(c,s,X,yy,adv,H,fill,line,r,f,min(maxw or 999,lim-(X-rx-(box[0] if box else 0)) if align=='l' else lim),align,**k)
def bands(P,i):
    T=~P.can[i][3]; r=T.any(1); L=[];s=None
    for y in range(len(r)+1):
        v=y<len(r) and r[y]
        if v and s is None: s=y
        if not v and s is not None: L.append((s,y)); s=None
    out=[]
    for a,b in L:
        c=np.where(T[a:b].any(0))[0]; g=[[c[0],c[0]]]
        for x in c:
            if x-g[-1][1]>36: g.append([x,x])
            g[-1][1]=x
        out.append((a,b,[(p,q+1) for p,q in g]))
    return out
J={}
def job(f): J[f.__name__]=f; return f
def moves(n):
    T=[];k=None
    for l in open('trans/moves_ko.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if l[:1]=='@': k=l[1:]
        elif l and k==n: T+=l.split('/')
    P=d2(n); assert len(T)==len(P.maps)
    for i,t in enumerate(T): grid(P,i,t)
    return P.close(0)
SM=set(' ·.,!()')
def grid(P,i,t,cw=24,H=21):
    """8점 눈금에 맞춰 한 글자씩(같은 글자 = 같은 칸). 폭이 모자라면 줄 전체를 고르게 좁힘"""
    c=P.open(i); W=c[0].shape[1]; fill=bright(P,i); clear(c); t=norm(t); g=lambda ch:8 if ch in SM else 24 if ch in 'W~&' else 16 if ord(ch)<128 else cw; w=sum(map(g,t))
    if w>W: put(c,t,0,1,min(23,(W-1)/sum(.45 if ch==' ' else .5 if ch in SM else .7 if ord(ch)<128 else 1 for ch in t)),H,fill,None,maxw=W-1); return
    x=0
    for ch in t:
        k=g(ch)
        if ch!=' ':
            a=G1.setdefault((ch,k),raster(ch,22.5,H,'b',sx=None)); q=a[0].shape[1]/K; m=k-1
            z=x+(k-q)/2 if ch not in ',.' else x+1
            put(c,ch,z if q<=m else x+.5,1,22.5,H,fill,None,maxw=m)
        x+=k
G1={}
for _n in 'YOK_W JOE_W NAG_W YUS_W TOM_W LIS_W ZAI_W RED_W KUR_W'.split(): J[_n]=(lambda n:lambda:moves(n))(_n)
@job
def SCR_MNU():
    P=scr('SCR_MNU',0x312c,0x36c,0x2f28)
    for i,t in enumerate('아케이드 모드/무비/옵션/새턴 모드/서바이벌 모드/타임 어택 모드/VS 모드/워치 모드/라스브로 도장 ~실전편~/자기소개 코너/라스브로 교실 ~지식편~'.split('/')): 
        c=P.open(i); fl,ln=bright(P,i),dark(P,i); W=c[0].shape[1]; clear(c); gput(c,t,max(0,(W-gwid(t))//16*8),9,24,20,fl,ln)
    return P.close(0)
def ram(P,i,L):
    c=P.open(i); B=bands(P,i); L=[x.split('¦') for x in L]
    # 줄이 붙어 한 띠가 된 것은 32점 간격으로 나눔
    R=[]
    for a,b,g in B:
        n=max(1,round((b-a+7)/32)); 
        for j in range(n): R.append((a+j*32,g if n==1 else [(min(p for p,_ in g),max(q for _,q in g))]))
    assert len(R)>=len(L),(i,len(R),len(L),B); clear(c); fill,line=bright(P,i),dark(P,i); R=R if len(R)==len(L) else R[:len(L)-1]+R[-1:]
    for (y,g),s in zip(R,L):
        for j,t in enumerate(s): x0,x1=g[j] if j<len(g) else g[0]; put(c,t,x0+2,y+2,23,21,fill,line,(2,2),maxw=(x1-x0-4 if len(s)>1 else 604-x0))
@job
def SCR_RAM():
    P=scr('SCR_RAM',0xda40,0xb6b,0xd83c); O='본체 RAM¦카트리지 RAM'; Y='예¦아니오'
    M=['L버튼 또는 R버튼을 누른 채 리셋','버튼을 누르면 세가 새턴 본체의 저장 데이터','관리 화면으로 넘어갑니다.']; N=['이대로 게임을 시작하면 기록을','저장할 수 없습니다.']; G='게임을 시작하시겠습니까?'; A=['세가 새턴 본체의 저장 데이터 관리 화면에서','모든 기록을 지워 주십시오','(초기화해 주십시오).']; E=['기록을 올바르게 읽어 들이지','못했습니다.']
    ram(P,0,['본체 RAM과 카트리지 RAM 양쪽에','기록이 있습니다.','어느 쪽 기록을 사용하시겠습니까?',O]); ram(P,1,['본체 RAM과 카트리지 RAM 중','어느 쪽에 기록을 만드시겠습니까?',O])
    ram(P,2,['이 게임의 기록을 저장하려면','20의 빈 용량이 필요합니다.']+M+N+[G,Y]); ram(P,3,['본체 RAM의 백업 준비가 아직 되어','있지 않습니다(초기화되지 않았습니다).']+A+M); ram(P,4,['카트리지 RAM의 백업 준비가 아직','되어 있지 않습니다(초기화되지 않았습니다).']+A+M)
    ram(P,5,E+N+[G,Y]); ram(P,6,E+['초기화하시겠습니까?',G,Y]); return P.close(0)
def mov(n,c,pal):
    P=scr(n,c,0x43e,pal,idx=range(13))
    for i,t in enumerate('어느 것을 보시겠습니까?/엔딩/이나가키 조 (JOE)/쿠로사와 토오루 (KUROSAWA)/쿠사나미 리사 (LISA)/호죠 나기 (NAGI)/오프닝//타이틀 화면으로/토미이에 히로시 (TOMMY)/코노 요코 (YOKO)/쿠도 유사쿠 (YUSAKU)/자이모쿠 사부로 (ZAIMOKU)'.split('/')):
        if t: one(P,i,t,24,20,y=9)
    return P.close(0)
@job
def SCR_MOV(): return mov('SCR_MOV',0x357c,0x3178)
@job
def SCR_MOV2(): return mov('SCR_MOV2',0x5de0,u16(gfx.read('SCR_MOV'),0x3178,256))
def opty(P,i,t):
    c=P.open(i); b=P.ink(i); h=c[0].shape[0]; return min(max(3,(b[1]+b[3]-18)//2),h-21) if '|' not in t else 3
def opt(n):
    P=scr(n,0x2e80,0x468,0x2a7c,idx=range(48))
    for i,t in {7:'효과음',10:'오디오',11:'모노',12:'스테레오',15:'모든 설정을|처음으로',16:'난이도',17:'쉬움',18:'어려움',19:'보통',20:'아케이드',21:'폭',22:'경',23:'도',24:'투',25:'투',26:'상단',27:'중단',28:'하단',29:'라이프',35:'패드 설정으로',36:'라운드 수',37:'간이 셀렉트',38:'노멀 셀렉트',39:'셀렉트 모드',40:'시합 시간',41:'30초',42:'45초',43:'60초',44:'무제한',45:'타이틀 화면으로',46:'보이스',47:'랭킹 보기'}.items(): one(P,i,t,18,18,gap=23,r=(1.6,2),y=opty(P,i,t))
    one(P,32,'많음',18,18,y=3,box=(16,0,56,24),r=(1.6,2)); one(P,33,'적음',18,18,y=3,box=(0,0,56,24),r=(1.6,2)); d=P.close(0)
    m,_=smaps(d); Q=Pic(d,0xbb84,0x371,m[48:77],u16(d,0x2e80-516,256),0,True,0x3ff,12,banks=0)
    return d,Q
def opt2(n):
    d,P=opt(n); o=lambda i,t,x0,x1,y=3,H=18,adv=18,**k:obox(P,i-48,t,x0,x1,y,H,adv,**k)
    o(50,'가드',34,96); o(51,'킥',34,96); o(53,'펀치',34,96)
    o(58,'옵션 화면으로',0,200)
    for j in range(4): o(59+j,'에디트 %d'%(j+1),0,112)
    for i in(63,64,65): o(i,'시작 버튼으로|에디트 종료',10,112,y=2,H=12,adv=13)
    o(67,'패드 타입',0,112)
    for j in range(3): o(69+j,'스틱 %d'%(j+1),0,112)
    o(72,'안 씀',14,94); return P.close(0)
def obox(P,i,t,x0,x1,y,H,adv):
    """밝은 글자·검은 테두리만 지우고(바탕·틀 유지) 그 자리에"""
    c=P.open(i); R,T=c[0],c[1]; h,w=T.shape; x1=min(x1,w); g=np.ptp(R,axis=-1)<=12; frm=~T&~g
    A=np.zeros((h,w),bool); A[:,x0:x1]=1; lum=R.sum(-1); br=~T&g&(lum>200)&A
    near=br.copy()
    for dy in range(-3,4):
        for dx in range(-3,4): near|=np.roll(np.roll(br,dy,0),dx,1)
    era=near&A&~frm; S=~near&~frm; S[:3]=S[-3:]=False; S[:,:10]=S[:,-3:]=False   # 남은 바탕 표본
    for py in range(2):                              # 2점 격자무늬(검정/투명) 그대로 메움
        for px in range(2):
            m=np.zeros((h,w),bool); m[py::2,px::2]=1; e=era&m; q=S&m; on=q.any() and T[q].mean()<.5; T[e]=not on; R[e]=0
    L=t.split('|'); ys=np.where(br.any(1))[0]; xs=np.where(br.any(0))[0]
    for j,s in enumerate(L): put(c,s,(xs[0]+xs[-1]+1)/2 if len(L)>1 or i==24 else max(xs[0],x0+2),y+j*14,adv,H,bright(P,i),BK,(1.6,2) if H>14 else (1,1),maxw=x1-x0-4,align='c' if len(L)>1 or i==24 else 'l')
for _s in ['']+list('123456789'): J['SCR_OPT'+_s]=(lambda n:lambda:opt2(n))('SCR_OPT'+_s)

def multi(n,TT):
    """묶음이 여럿인 파일: {묶음:{창:(글, 옵션)}}"""
    d=gfx.read(n); B=gfx.blocks(n,d)
    for bi,W in TT.items():
        b=B[bi]; p,k=b['pal']; P=Pic(d,b['c'],b['n'],b['maps'],u16(d,p,k),gfx.base(gfx.read(n),b))
        for i,(t,k) in W.items():
            if 'w' in k: c=P.open(i); fl,ln=bright(P,i),dark(P,i); clear(c); x=wput(c,t,0,k['y'],k['w'],k['H'],fl,ln,k['r']); assert x-8<=c[0].shape[1],(t,x)
            elif 'g' in k:
                c=P.open(i); fl,ln=bright(P,i),dark(P,i); w=c[0].shape[1]; clear(c); g=k['g']; z=gwid(t,g); assert z<=w,(t,z,w); gput(c,t,(w-z)//16*8 if k.get('c') else 0,k['y'],g,k['H'],fl,ln if k.get('line',1) else None,k.get('r',(2,2)))
            else: one(P,i,t,**k)
        d=P.close(0)
    return d
def tab(t,start=0,**k): return {start+i:(x,k) for i,x in enumerate(t.split('/')) if x}
PM='하단/하단 가드/상단/상단 가드/레벨 선택/PAUSE 해제/링 중앙/링 끝/상대 스타일/기술표/1P PAUSE/2P PAUSE/캐릭터 선택/PAUSE 해제/타이틀 화면'
PO=dict(w=17.5,H=20,y=10,r=(1.6,2))
@job
def SBG1():
    L=['/공격이란?/방어란?/상중하단이란?','고유 기술이란?/던지기란?/다운 공격이란?','다운 상태란?/일어나기란?','일어나며 공격이란?/어택 캔슬이란?','경직 시간이란?/파고들기란?/공중 콤보란?','페인트란?']
    return multi('SBG1',{b:tab(t,g=24,H=20,y=2,c=1,r=(1.5,1.5)) for b,t in enumerate(L)})
@job
def SBG2():
    T=tab('/모든 설명 듣기/공격이란?/방어란?/고유 기술이란?/던지기란?/다운 공격이란?/일어나기란?/어택 캔슬이란?/파고들기란?/공중 콤보란?/타이틀 화면으로',adv=22,H=20,y=2); T[41]=('해보자!',dict(adv=22,H=20,y=2)); return multi('SBG2',{0:T})
@job
def PMENU():
    T={0:('카운터',PO)}; T.update(tab(PM,1,**PO)); return multi('PMENU',{0:T})
@job
def SENSEI():
    T=tab('처음 한 번만/매번 보기/없음',adv=24,H=21,y=10); T[3]=('사범의 시범',dict(adv=32,H=26,y=8,r=(3,3),align='c',f='x')); return multi('SENSEI',{0:T})
@job
def WAZAM(): return multi('WAZAM',{0:{5:('연습할 기술을 고르십시오',dict(adv=32,H=26,y=8,r=(3,3),align='c',f='x'))}})
@job
def DT_BNSCR():
    o=dict(adv=22,H=20,y=2); T=tab('하단/가드하게 만든 뒤/상단,/공격/던지기/인 척하고/중단',**o); T.update({19:('이전 페이지로',o),20:('다음 페이지로',o),23:('연습할 기술을 고르십시오',dict(adv=32,H=26,y=6,r=(3,3),align='c',f='x')),38:('일어서는 중',dict(adv=20,H=20,y=2)),39:('벽 근처',dict(adv=22,H=20,y=2))})
    return multi('DT_BNSCR',{0:T})
@job
def DOJYOLVL():
    B=dict(adv=26,H=24,y=8,r=(2.5,2.5),f='x'); S=dict(adv=20,H=17,y=3); return multi('DOJYOLVL',{0:{0:('프리 모드',B),1:('자유 연습',S),2:('상급 레벨',B),3:('고유 기술 연습',S),4:('연습 레벨을 고르십시오',dict(adv=32,H=26,y=8,r=(3,3),align='c',f='x')),5:('어택 캔슬 연습',S),6:('공중 콤보 연습',S),7:('초급 레벨',B),8:('중급 레벨',B)}})
@job
def LOWRAM():
    G=dict(adv=46,H=38,y=17,r=(5,5),align='c',f='x'); return multi('LOWRAM',{2:{0:('사범의 시범',G)},3:{0:('해보자!',G)},4:tab(PM,0,**PO)})

def bgp(n): d=gfx.read(n); b=gfx.blocks(n,d)[0]; p,k=b['pal']; return Pic(d,b['c'],b['n'],b['maps'],u16(d,p,k),gfx.base(d,b),opaque=True)
def wipe(c,*boxes):
    """상자 안을 그 상자에서 가장 많은 색으로(=바탕)"""
    for x0,y0,x1,y1 in boxes: q=c[0][y0:y1,x0:x1].reshape(-1,3); u,k=np.unique(q,axis=0,return_counts=True); c[0][y0:y1,x0:x1]=u[k.argmax()]
def chalk(seed):
    def f(h,w): r=np.random.RandomState(seed); a=r.rand(h,w); b=(a+np.roll(a,1,1)+np.roll(a,1,0)*.6)/2.6; return np.clip(.35+1.1*b,0,1)
    return f
def gold(h,w): t=np.clip((np.arange(h)-8)/(h-18),0,1)[:,None]; k=np.array([[255,255,220],[255,240,40],[190,140,0]],float); a=np.where(t<.45,k[0]+(k[1]-k[0])*t/.45,k[1]+(k[2]-k[1])*(t-.45)/.55); return np.repeat(a[:,None],w,1)
@job
def SBG0():
    P=bgp('SBG0'); c=P.open(0); wipe(c,(262,17,442,55),(300,14,432,18)); put(c,'라스브로 교실',353,21,26,29,gold,None,shadow=(BK,1.4,1.4,(1.4,1.4)),f='x',align='c')
    wipe(c,(97,178,119,190)); put(c,'금연',97,179,10.5,10,BK,None,f='x')
    for i,t in((1,'불가'),(2,'가능')):
        c=P.open(i); u=[k for _,k in P.used(i)]; col=(248,0,0) if i==1 else (0,248,0); c[0][4:57,4:70]=0
        for j,z in enumerate(('조작',t)): put(c,z,37,6+j*26,28,23,col,None,f='x',align='c')
    return P.close(0)
@job
def SBG3():
    P=bgp('SBG3'); c=P.open(0); wipe(c,(204,13,500,53)); put(c,'자기소개 코너',352,18,38,30,BK,None,f='x',align='c'); return P.close(0)
@job
def SELBG0():
    P=bgp('SELBG0'); c=P.open(0); wipe(c,(207,14,496,74)); put(c,'자기소개 코너',352,18,38,29,BK,None,f='x',align='c'); put(c,'누구에 대해 알고 싶어?',352,54,18,17,BK,None,f='x',align='c'); return P.close(0)
@job
def SELBG5():
    P=bgp('SELBG5'); c=P.open(0); wipe(c,(182,42,518,136)); [put(c,t,x,51,44,40,(240,244,240),None,f=f,align='c',tex=chalk(1)) for t,x,f in(('「',192,'x'),('라스브로 교실',350,'jua'),('」',504,'x'))]; [put(c,t,x,107,a,27,(216,96,96),None,f='jua',align=l,tex=chalk(2)) for t,x,a,l in(('선생님',250,20.5,'c'),('골라 봐.',296,28,'l'))]
    pur=(72,64,120); wipe(c,(34,101,142,138),(27,105,149,167)); put(c,'이달의 목표',88,107,21,26,pur,None,f='jua',align='c'); put(c,'싸움 안 하기',93,143,18,20,pur,None,f='jua',align='c'); put(c,'·',34,143,18,20,pur,pur,(1.5,1.5),f='x')
    ink=(48,48,48); wipe(c,(562,34,614,143),(552,43,623,134),(642,34,694,143),(632,43,703,134))
    for j,t in enumerate('신칸센'): put(c,t,597,36+j*34,46,42,ink,ink,(1,1),f='brush',align='c')
    for j,t in enumerate('유사쿠'): put(c,t,563,86+j*15,15,17,ink,ink,(.5,.5),f='brush',align='c')
    for j,t in enumerate('집에서'): put(c,t,683,36+j*31,34,35,ink,ink,(.8,.8),f='brush',align='c')
    for j,t in enumerate('일해라'): put(c,t,651,48+j*31,34,35,ink,ink,(.8,.8),f='brush',align='c')
    return P.close(0)
@job
def SELBG6():
    P=bgp('SELBG6'); c=P.open(0); wt=(248,248,248)
    for b in((218,26,474,95),(474,26,487,78),(277,117,428,151)): c[0][b[1]:b[3],b[0]:b[2]]=wt
    put(c,'라스브로 도장',344,26,46,78,BK,BK,(1.3,1.3),f='brush',align='c'); put(c,'사범',312,121,31,27,BK,None,f='x',align='c'); put(c,'선택.',350,121,31,27,BK,None,f='x')
    N=[['유사쿠','조','나기','쿠로|사와'],['리사','토미','자이|모쿠','요코']]
    for r in range(2):
        for k in range(4):
            x=542+24*k; y=167+40*r; wipe(c,(x,y-1,x+13,y+23)); t=N[r][k]
            if '|' in t:
                for j,z in enumerate(t.split('|')): put(c,z,x+6.5,y+3+j*10,6.6,8,(24,16,8),None,f='b',align='c')
            else:
                n=len(t); H=7 if n==3 else 10
                for j,z in enumerate(t): put(c,z,x+6.5,y+(12-n*(H+1)/2)+j*(H+1),9 if n==3 else 11,H,(24,16,8),None,f='b',align='c')
    return P.close(0)
import json,spr
SPAL=json.load(open('trans/sprite_pal.json'))
class Spr:
    """4비트 선형 그림: 투명(0)=바탕색 pal[0] 위에 그린 뒤 되돌림"""
    def __init__(s,n): s.n=n; s.d=bytearray(gfx.read(n)); s.L=spr.parse(bytes(s.d))
    def open(s,i,paper=None):
        s.a=spr.get(bytes(s.d),s.L[i]).copy(); s.i=i; s.p=gfx.rgb(np.array(SPAL['%s.%d'%(s.n,i)])).astype(float); s.b=np.array(paper,float) if paper is not None else s.p[0]
        R=s.p[s.a].copy(); R[s.a==0]=s.b; s.c=[R,np.zeros(s.a.shape,bool)]; s.R0=R.copy(); return s.c
    def wipe(s,*B):
        for x0,y0,x1,y1 in B: s.c[0][y0:y1,x0:x1]=s.b
    def done(s,n=16,z0=0):
        """z0 = 바탕색의 색 번호(0번이 투명이 아니라 흰색으로 찍히는 그림은 실제 바탕 번호를 줄 것)"""
        R=s.c[0]; ch=(R!=s.R0).any(-1); q=s.p[1:n]; k=((R[:,:,None]-q[None,None])**2).sum(-1); g=k.argmin(-1)+1; z=((R-s.b)**2).sum(-1); g[z<=k.min(-1)]=z0
        a=np.where(ch,g,s.a).astype(np.uint8); o,w,h=s.L[s.i]; f=a.reshape(-1,2); s.d[o:o+w*h//2]=(f[:,0]<<4|f[:,1]).astype(np.uint8).tobytes()
def dots(S,i,L,white=15,black=1):
    """번짐 없는 흰 도트 글자(갈무리11 보통) + 1점 검은 테두리"""
    from PIL import ImageFont,ImageDraw
    ft=ImageFont.truetype('C:/claude/utils/font/Galmuri-v2.40.3/Galmuri11.ttf',12); o,w,h=S.L[i]; im=Image.new('1',(w,h)); g=ImageDraw.Draw(im); g.fontmode='1'
    for j,t in enumerate(L): b=g.textbbox((0,0),t,font=ft); assert 3+b[2]-b[0]<w; g.text((3-b[0],2+j*15-b[1]),t,font=ft,fill=1)
    m=np.asarray(im).astype(bool); p=np.pad(m,1); e=np.zeros((h,w),bool)
    for dy in range(3):
        for dx in range(3): e|=p[dy:dy+h,dx:dx+w]
    assert not m[[0,-1]].any() and not m[:,[0,-1]].any(); a=np.where(m,white,np.where(e,black,0)).astype(np.uint8); f=a.reshape(-1,2); S.d[o:o+w*h//2]=(f[:,0]<<4|f[:,1]).tobytes()
INK=(56,56,56)
@job
def SELBG3():
    S=Spr('SELBG3')
    for i,t,adv,H in((1,'옥수수',62,92),(2,'하리센',52,62),(4,'흔들흔들',50,53),(5,'청소',60,66),(6,'형님',60,82),(7,'신칸센',46,36)):
        c=S.open(i); h,w=S.a.shape; S.wipe((0,0,w-1,h-1)); st=(h-H-(4 if i!=4 else 12))/max(1,len(t)-1); y0=5 if i==4 else 1
        for j,ch in enumerate(t): put(c,ch,35,int(y0+j*st),adv,H,INK,INK,(1.3,1.3),f='brush',align='c',maxw=66)
        S.done(12)
    return bytes(S.d)
@job
def SELBG3_2():
    S=Spr('SELBG3_2'); c=S.open(0); S.wipe((4,30,124,53),(28,53,100,76),(97,53,106,74)); g=c[0]; g[30:78][(g[30:78,:,2]>g[30:78,:,0]*.62)|(g[30:78,:,1]>g[30:78,:,0]*.62)]=S.b; co=[(56,56,224),(240,72,80),(240,120,48),(64,176,224),(200,56,224),(104,168,56),(56,176,120)]
    def near(q): return tuple(S.p[1:15][((S.p[1:15]-np.array(q))**2).sum(-1).argmin()])
    for j,ch in enumerate('생일을'): put(c,ch,44+j*20,34,20,18,near(co[j]),near(co[j]),(.4,.4),f='jua',align='c')
    for j,ch in enumerate('축하해요'): put(c,ch,37+j*18,55,18,18,near(co[j+3]),near(co[j+3]),(.4,.4),f='jua',align='c')
    S.done(15)
    for i,t in enumerate('조 군/쿠로사와 군/리사 양/나기 양/켄 군/토미이에 군/요코 양/유사쿠 군/자이모쿠 군'.split('/'),1):
        c=S.open(i); S.wipe((0,0,128,32)); q=near((72,56,216)); put(c,t,64,9,17,18,q,q,(.4,.4),f='jua',align='c'); S.done(14)
    for i,t in enumerate(('청소 도구로|놀지 않기','음식을|가져오지 않기','위험한 곳에|가지 않기','말투에|신경 쓰기'),10):
        c=S.open(i); S.wipe((10,4,118,77),(1,10,127,70)); q=near((80,72,128)); put(c,'이달의 목표',64,9,21,26,q,q,(.35,.35),f='jua',align='c'); L=t.split('|'); put(c,L[0],30,42,14.5,15,q,q,(.35,.35),f='jua'); put(c,L[1],30,59,14.5,15,q,q,(.35,.35),f='jua'); put(c,'·',18,42,14,15,q,q,(1.5,1.5),f='x'); S.done(14)
    dots(S,14,('캐릭터 조합에 따라서는','공격이 맞지 않는 경우도 있습니다.')); return bytes(S.d)
def stamp(S,i):
    """도장: 테두리와 글자 사이 빈 띠(기울인 좌표 u·v)를 경계로 안쪽만 비운 뒤 주황 글자 + 1점 검은 테두리. 색 번호로 직접 그림"""
    from PIL import ImageDraw
    import cv2
    o,w,h=S.L[i]; a=spr.get(bytes(S.d),S.L[i]).copy(); p=gfx.rgb(np.array(SPAL['%s.%d'%(S.n,i)])).astype(float); 
    an=np.radians(13.6); yy,xx=np.mgrid[0:h,0:w]; X,Y=xx-36.5,yy-27; u=X*np.cos(an)-Y*np.sin(an); v=X*np.sin(an)+Y*np.cos(an); a[(u>-25.3)&(u<23.4)&(v>-12.4)&(v<13.4)]=0
    ft=font('x',24*8); m=Image.new('L',(w*8,h*8),0); ImageDraw.Draw(m).text((35.6*8,27.7*8),'결정',font=ft,fill=255,anchor='mm'); m=np.asarray(m.rotate(13.6,Image.BICUBIC,center=(35.6*8,27.7*8)).resize((w,h),Image.BOX))/255.
    use=np.unique(spr.get(bytes(S.d),S.L[i])); use=use[use>0]; q=p[use]; k=cv2.dilate(m,np.ones((3,3)))>.5; hot=q[(q[:,0]+q[:,1]-q[:,2]).argmax()]; R=hot*np.clip(m*1.25,0,1)[...,None]; n=use[((R[:,:,None]-q)**2).sum(-1).argmin(-1)]
    a[k]=n[k]; f=a.reshape(-1,2).astype(np.uint8); S.d[o:o+w*h//2]=(f[:,0]<<4|f[:,1]).tobytes()
@job
def SELBG2(): S=Spr('SELBG2'); stamp(S,4); return bytes(S.d)
@job
def SELBG4():
    S=Spr('SELBG4'); stamp(S,20)
    c=S.open(18,gfx.rgb(np.array(SPAL['SELBG4.18'][11]))); S.wipe((0,0,64,32)); put(c,'조수',32,2,29,27,(216,96,96),None,f='jua',align='c',tex=chalk(3)); S.done(z0=11)
    c=S.open(19); S.wipe((0,0,64,32)); put(c,'상대',32,2,31,27,BK,None,f='x',align='c'); S.done()
    import struct; q=0x584; assert S.d[q:q+32]==struct.pack('>16H',*SPAL['SELBG3_2.14']); S.d[q+2:q+4]=b'\x80\x00'   # 안내 글 색표의 안 쓰는 1번 = 검은 테두리(dots)
    return bytes(S.d)
@job
def TTL2_N():
    """타이틀 «すぺしゃるでぃすく» → 분사 글씨 «스페셜 디스크». 바탕은 글씨 없는 TTL_N 에서 가져옴"""
    from PIL import ImageDraw,ImageFilter
    import ttl
    d=bytearray(gfx.read('TTL2_N')); a=gfx.read('TTL_N'); mo=len(d)-88*56*4; P,im=ttl.render(bytes(d),mo); P0,i0=ttl.render(a,len(a)-88*56*4); R=P[im].astype(float); O=im.copy(); x0,y0,x1,y1=424,264,664,392; R[y0:y1,x0:x1]=P0[i0][y0:y1,x0:x1]
    Z=6; w,h=x1-x0,y1-y0; m=Image.new('L',(w*Z,h*Z),0); g=ImageDraw.Draw(m); ft=font('hi',62*Z)
    g.text((92*Z,52*Z),'스페셜',font=ft,fill=255,anchor='mm',stroke_width=int(1.6*Z)); g.text((150*Z,106*Z),'디스크',font=ft,fill=255,anchor='mm',stroke_width=int(1.6*Z)); m=m.rotate(11,Image.BICUBIC,center=(w*Z/2,h*Z/2))
    A=np.asarray(m.resize((w,h),Image.BOX)).astype(float)/255; B=np.asarray(m.filter(ImageFilter.GaussianBlur(2*Z)).resize((w,h),Image.BOX)).astype(float)/255; r=np.random.RandomState(7); n=r.rand(h,w); al=np.clip(A*(.85+.3*n),0,1); al=np.maximum(al,np.where(n>.72,np.clip(B*1.1,0,.75),0))
    q=R[y0:y1,x0:x1]; col=np.array([236,216,24.])*(.8+.25*r.rand(h,w))[...,None]; R[y0:y1,x0:x1]=q*(1-al[...,None])+np.minimum(col,255)*al[...,None]
    ch=(np.abs(R-P[O])>0).any(-1); im[ch]=((R[ch][:,None]-P[None].astype(float))**2).sum(-1).argmin(-1)
    e=np.frombuffer(bytes(d[mo:]),'>u4').astype(np.int64).reshape(56,88).copy(); C=[bytes(d[512+64*k:576+64*k]) for k in range((mo-512)//64)]; todo=[(y,x) for y in range(56) for x in range(88) if ch[y*8:y*8+8,x*8:x*8+8].any()]; ts=set(todo)
    use={int(e[y,x]&0xffff)//2 for y in range(56) for x in range(88) if (y,x) not in ts}; ref={int(v&0xffff)//2 for v in e.flat}; free=sorted(ref-use); have={C[k]:k for k in sorted(use)}; k0=len(free)
    for y,x in todo:
        t=im[y*8:y*8+8,x*8:x*8+8].tobytes()
        if t not in have: k=free.pop(0); have[t]=k; d[512+64*k:576+64*k]=t
        e[y,x]=have[t]*2
    d[mo:]=e.astype('>u4').tobytes(); print('  칸',k0,'중 남음',len(free)); P,z=ttl.render(bytes(d),mo); assert (z==im).all(); Image.fromarray(P[z]).save('work/ko/TTL2_N_ko.png'); return bytes(d)
def before_after(n,new):
    old=gfx.read(n)
    return old,new
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); os.makedirs('build/gfx',exist_ok=True); os.makedirs('work/ko',exist_ok=True)
    for n in sys.argv[1:] or list(J):
        print(n); d=J[n](); o=gfx.read(n); assert len(d)==len(o); open('build/gfx/%s.BIN'%n,'wb').write(d); print('  바뀐 바이트',sum(a!=b for a,b in zip(d,o)))
