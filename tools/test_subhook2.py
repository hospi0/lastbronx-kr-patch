# 실제 바이트를 스테이트 램 위에서 돌려 검산: python tools/test_subhook2.py 디스크 [나눔 i/n]
import sys,os,pickle,struct,glob,numpy as np;sys.path[:0]=['tools'];sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
import subhook2 as h, subhook as S1, vtext as V
from sh2sim import Mem,CPU
DISC=int(sys.argv[1]); pi,pn=map(int,(sys.argv[2] if len(sys.argv)>2 else '0/1').split('/')); c=h.CFG[DISC]; B=c['base']
exe,res,inf=h.build(DISC,quiet=pi>0); D0=open(c['exe'],'rb').read(); P=[i for i in range(len(exe)) if exe[i]!=D0[i]]; L=inf['D']['L']; RES=c['RES']; TPL=c['FR'][0]; RTS=0x0600C000
LOW='low' in sys.argv   # 디스크 1 새턴 모드: 소문자 이름 + 새턴 모드 스테이트
ST=('work/sm.pkl' if LOW else 'work/s3.pkl') if DISC==1 else 'work/st2_10자막훅.pkl'
def world(st):
    R=pickle.load(open(st,'rb')); H=bytearray(R['WorkRAMH'])
    for i in P: assert DISC==2 or 1; H[B-0x6000000+i]=exe[i]
    m=Mem(); m.map(0x6000000,H); m.map(0x200000,bytearray(R['WorkRAML'])); m.map(0x25C00000,bytearray(R['VDP1_VRAM'][:0x80000]))
    for k in(0,1): b,a=m.regions[k]; m.regions.append((b+0x20000000,a))
    return R,m
def call(m,pc,r4=None,r5=None):
    rg={i:0xA0000000+i for i in range(1,15)}
    if r4 is not None: rg[4],rg[5]=r4,r5
    q=CPU(m,pc,rg,0x060FFB00); q.pr=RTS; n=q.run(RTS); assert q.r[15]==0x060FFB00
    for i in range(8,15): assert q.r[i]==rg[i],('레지스터',i)
    return q,n
def stub(m,a,ret): m.w16(a,0xE000|ret); m.w16(a+2,0x000B); m.w16(a+4,9)
def draw(m,fb):
    assert m.r16(TPL)==0x5000; a=0x25C00000+m.r16(TPL+2)*8; k=0
    while True:
        w=[m.r16(a+2*i) for i in range(16)]
        if w[0]&0x8000: return k
        if w[0]==10: assert (w[6],w[7])==(0,0)
        else:
            assert w[0]==0 and w[2]==0x88; W=(w[5]>>8)*8; hh=w[5]&255; src=w[4]*8; lut=0x25C00000+w[3]*8
            assert h.BUF<=src and src+W*hh//2<=h.LUT and 0<=w[6] and w[6]+W<=352 and w[7]+hh<=448
            g=np.frombuffer(bytes(VRAM[src:src+W*hh//2]),np.uint8); v=np.stack([g>>4,g&15],-1).reshape(hh,W); T=np.array([m.r16(lut+2*i) for i in range(16)]); assert set(np.unique(v))<={0,1,3,7}; fb[w[7]:w[7]+hh,w[6]:w[6]+W]=np.where(v>0,T[v],0); k+=1
        a+=32
GL={}
def ref(ls):
    fb=np.zeros((448,352),int); T=np.array([0,0x7FF4,0x7FF2,0x7FFD])
    for i,t in enumerate(ls):
        gs=[GL.setdefault(x,S1.glyph(x)) for x in t]; g=np.concatenate(gs,1); W=(g.shape[1]+7)//8*8; x=(352-W)//2//4*4; x=(44-W//8)*4; y=c['Y1']+(i-len(ls)+1)*28; fb[y:y+26,x:x+g.shape[1]]=T[g]
    return fb
R,m=world(ST); H=m.regions[0][1]; VRAM=m.regions[2][1]; ro=RES-0x6000000; assert not any(H[ro:h.RES_END-0x6000000][:len(res)]) or DISC==1
if DISC==1: H[ro:h.RES_END-0x6000000]=bytes(h.RES_END-RES)
stub(m,c['ORIG'],5); q,_=call(m,m.r32(c['frlit'])); assert q.r[0]==5 and m.r16(TPL)==0x8000
if DISC==1:
    m.w32(c['BUFP'],0x204000); lo=m.regions[1][1]; lo[0x4000+S1.OFF:0x4000+S1.OFF+len(res)]=res
    stub(m,c['WAIT'],0); q,_=call(m,m.r32(c['waitlit'])); assert q.r[0]==0 and m.r32(RES)==0; stub(m,c['WAIT'],1); q,n=call(m,m.r32(c['waitlit'])); assert q.r[0]==1
else:
    # 불러오기 대역: 이름을 확인하고 자료를 놓는다
    calls=[]
    from sh2asm import assemble
    def run_ld(r4,r5):
        rg={i:0xA0000000+i for i in range(1,15)}; rg[4],rg[5]=r4,r5; q=CPU(m,m.r32(c['loadlit']),rg,0x060FFB00); q.pr=RTS
        for _ in range(500):
            if q.pc==c['LOAD']:
                nm=''.join(chr(m.r8(q.r[4]+i)) for i in range(13)).split('\0')[0]; calls.append((nm,q.r[5]))
                if nm==c['FILE']: H[ro:ro+len(res)]=res
                q.r[0]=0x1234; q.r[4]=q.r[5]=q.r[1]=q.r[2]=q.r[3]=0xDEAD0000; q.pc=q.pr
                if q.pr==RTS: break
                continue
            if q.pc==RTS: break
            q.step()
        assert q.r[15]==0x060FFB00 and q.r[0]==0x1234
    run_ld(0x602FF64,0x6052E44); run_ld(0x602FFFC,0x6052E44); print(calls); assert calls==[(c['FILE'],RES),('INTRO.BIN',0x6052E44),('SSYOKO.BIN',0x6052E44)]
assert bytes(H[ro:ro+len(res)])==res
stub(m,c['ORIG'],0); keep=bytes(H); v0=bytes(VRAM); m0=m.r32(h.PRI&~3); mx=0; pages=0; shots=[]
sl=0x060642C8 if DISC==2 else 0x6053DF4; NMP=0x060642B8 if DISC==2 else 0x6053E60
def setname(s):
    b=((s+'.BIN').lower() if LOW else s+'.BIN').encode()+b'\0'*4
    for i,x in enumerate(b): m.w8(NMP+i,x)
m.w32(c['S']+0x14,sl); m.w32(sl+8,NMP); sz={}
for f in glob.glob('work/d2/V_*/*.BIN' if DISC==2 else 'work/d1/MAIN/*.BIN'): sz[os.path.basename(f)[:-4]]=os.path.getsize(f)
keys=sorted(sz) if DISC==2 else sorted(L)+['SR_SAIW1','SR_HAMW1']; keys=keys[pi::pn]; S=c['S']
def tick(st,tot,el):
    global mx
    H[(S&0xffffff)+1]=st; m.w16(S+10,tot); m.w16(S+12,max(0,tot-max(el,0))&0xffff); q,n=call(m,m.r32(c['frlit'])); assert q.r[0]==0; mx=max(mx,n); vis=m.r16(TPL)==0x5000; pr=m.r32(h.PRI&~3); assert pr==(m0&0xffff00ff|0x0700 if vis else m0),hex(pr); return vis
assert h.PRI&3==2
for k in keys:
    tot=sz[k]*60//22050; setname(k); P_=L.get(k,[]); els=sorted({0,1,tot//2,tot-1,tot}|{t*8+d for t,_ in P_ for d in(-1,0)}); cur=None; tick(1,tot,0)
    for el in els:
        if el<0 or el>tot: continue
        want=None
        for t,ls in P_:
            if el>=t*8: want=ls
        vis=tick(2,tot,el); assert vis==(want is not None),(k,el)
        if want and want is not cur:
            fb=np.zeros((448,352),int); assert draw(m,fb)==len(want); r=ref(want); assert (fb==r).all(),(k,want,np.argwhere(fb!=r)[:4]); pages+=1; cur=want
            if len(want)==2 and len(shots)<12: shots.append(fb.copy())
    if P_: assert cur==P_[-1][1],(k,'마지막 쪽이 안 뜸',P_[-1][0]*8,tot)
    # 실제 게임의 끝부분을 한 프레임씩: 남은 시간(+0xC)은 계속 1씩 줄고, 상태 3·4 에서는 전체 칸(+0xA)이 마지막 조각 길이(11)로 바뀐다
    tick(0,tot,tot); setname('ZZ_NONE'); tick(2,tot,0); setname(k)
    if P_:
        N=min(tot,40); a3=min(N,16); seq=[]
        for rem in range(N,-1,-1):
            st=2 if rem>a3 else 3 if rem>5 else 4
            if N==tot and rem==N: st=2
            H[(S&0xffffff)+1]=st; m.w16(S+10,tot if st==2 else 11); m.w16(S+12,rem); q,n=call(m,m.r32(c['frlit'])); mx=max(mx,n)
            want=any(tot-rem>=t*8 for t,_ in P_); vis=m.r16(TPL)==0x5000; assert vis==want,(k,'끝부분',st,rem,vis); seq.append(m.r32(RES+8) if vis else 0)
        run=[x for x,y in zip(seq,[None]+seq) if x!=y]; assert len(run)==len(set(run)) and run[-1],(k,'깜빡임',run)
    assert not tick(0,tot,tot)
ch=np.flatnonzero(np.frombuffer(bytes(VRAM),np.uint8)!=np.frombuffer(v0,np.uint8)); assert ch[0]>=0x9000 and ch[-1]<h.CMD+2*h.CMDSZ
a=np.flatnonzero(np.frombuffer(bytes(H),np.uint8)!=np.frombuffer(keep,np.uint8))+0x6000000; o=inf['o']
bad=[hex(x) for x in a if not(S<=x<S+0x28 or sl<=x<sl+12 or NMP<=x<NMP+16 or RES+8<=x<RES+32 or o['tokbuf']<=x<o['end'] or 0x60FFA00<=x<0x60FFB00 or TPL<=x<TPL+4)]; assert not bad,bad[:9]
print('✅ 디스크',DISC,'음성',len(keys),'쪽',pages,'한 프레임 최대 명령',mx,'VRAM',hex(ch[0]),hex(ch[-1]))
if pi==0:
    os.makedirs('미리보기',exist_ok=True); st=R; C=np.frombuffer(bytes(R['CRAM']),'<u2'); W=Image.new('RGB',(352*3,4*70),(70,90,120))
    for i,fb in enumerate(shots):
        cc=C[fb&0x3ff]; im=np.stack([cc&31,cc>>5&31,cc>>10&31],-1).astype(np.uint8)*8; bx=(0,c['Y1']-32,352,c['Y1']+30); W.paste(Image.fromarray(im).crop(bx),(i%3*352,i//3*70+4),Image.fromarray(((fb>0)*255).astype(np.uint8)).crop(bx))
    W.resize((1584,476),Image.BICUBIC).save('미리보기/자막엔진2_디스크%d.png'%DISC)
