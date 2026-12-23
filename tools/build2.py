# -*- coding: utf-8 -*-
"""디스크 1·2 빌드(2판): python tools/build2.py 1|2 [--write]. 기본 = 점검만. 원본 D: 는 읽기만, 결과 = build/d1·d2 (트랙 1·2)
디스크 1: 실행 파일·SCR_TRY(자막 자료 붙임, LBA 37859 고정)·그림·STAGEALL 사본·엔딩 AVI(커짐 → 원래 구역에 다시 깔고 못 들어가는 것은 끝, 트랙 2 늘림)
디스크 2: 실행 파일·YAMA_TMP(자막 자료, 크기 줄임)·그림·STAGEALL·SIMM 사본"""
import sys,os,struct,shutil,hashlib,glob
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=['tools']; sys.stdout.reconfigure(encoding='utf-8')
import cdmode1 as c1, subhook, subhook2
from lbdisc import Disc,R,NAME
N=int(sys.argv[1]); D=Disc(N); new={}; ns=lambda z:(z+2047)//2048
def fix2(s): s[2072:2076]=struct.pack('<I',c1.edc(s[16:2072])); h=bytes(s[12:16]); s[12:16]=bytes(4); c1._ecc_block(s,86,24,2,86,2076); c1._ecc_block(s,52,43,86,88,2248); s[12:16]=h; return s
for l in(38 if N==1 else 62,200,25): r=bytearray(D.raw(l)); assert c1.fix(bytearray(r))==r
def raw(l): return new.get(l) or D.raw(l)
def sect(l): r=raw(l); return r[16:2064] if r[15]==1 else r[24:2072]
def files():
    pv=D.sector(16); L={}; q0=struct.unpack_from('<I',pv,158)[0],struct.unpack_from('<I',pv,166)[0]; todo=[(*q0,'')]
    while todo:
        l,z,p=todo.pop()
        for i in range(ns(z)):
            b=D.sector(l+i);q=0
            while q<2048 and b[q]:
                a,s=struct.unpack_from('<I',b,q+2)[0],struct.unpack_from('<I',b,q+10)[0]; m=b[q+33:q+33+b[q+32]]
                if b[q+25]&2:
                    if m not in(b'\0',b'\1'): todo.append((a,s,p+m.decode()+'/'))
                else: L[p+m.decode().split(';')[0]]=(a,s,l+i,q)
                q+=b[q]
    return L
F=files()
def bcd(x): return (x//10)<<4|x%10
def hdr(l): t=l+150; return b'\0'+b'\xff'*10+b'\0'+bytes([bcd(t//4500),bcd(t//75%60),bcd(t%75),2])
assert D.raw(D.nsec-1)[:16]==hdr(D.nsec-1)
def put1(l,dat):
    r=bytearray(raw(l)); assert r[15]==1
    if r[16:2064]!=dat: r[16:2064]=dat; new[l]=bytes(c1.fix(r))
def setdir(name,lba,size):
    a,s,l,q=F[name]; b=bytearray(sect(l)); b[q+2:q+18]=struct.pack('<I',lba)+struct.pack('>I',lba)+struct.pack('<I',size)+struct.pack('>I',size); put1(l,bytes(b)); F[name]=(lba,size,l,q)
def write(lba,dat,sub=None):
    """MODE2 form1 로 씀. sub=None 이면 제자리(머리 그대로, 바뀐 섹터만), 아니면 (보통, 마지막) 보조 머리"""
    n=ns(len(dat))
    for i in range(n):
        l=lba+i; d=dat[i*2048:i*2048+2048].ljust(2048,b'\0')
        if sub is None:
            r=bytearray(raw(l)); assert r[15]==2 and not r[18]&0x20
            if len(dat)-i*2048<2048: d=dat[i*2048:]+bytes(r[24+len(dat)-i*2048:2072])
            if r[24:2072]==d: continue
        else: r=bytearray(2352); r[:16]=hdr(l); r[16:24]=sub[i==n-1]
        r[24:2072]=d; new[l]=bytes(fix2(r))
def rdf(name): a,s,_,_=F[name]; return b''.join(sect(a+i) for i in range(ns(s)))[:s]
def subs(name): a,s,_,_=F[name]; return D.raw(a)[16:24],D.raw(a+ns(s)-1)[16:24]
# 실행 파일
exe,res,_=subhook2.build(N,quiet=True); EX={1:'LB.EXE',2:'01EXEC.EXE'}[N]; a,s,_,_=F[EX]; assert len(exe)==s
for i in range(ns(s)): o=bytearray(D.sector(a+i)); k=min(2048,s-i*2048); o[:k]=exe[i*2048:i*2048+k]; put1(a+i,bytes(o))
# 그림
M={1:'MAIN/',2:'05MAIN/'}[N]; arc={x:bytearray(rdf(M+x)) for x in(['STAGEALL.BIN'] if N==1 else ['STAGEALL.BIN','SIMM.BIN'])}; cnt={k:0 for k in arc}; done=0
G=sorted(glob.glob('build/gfx/*.BIN')); pairs=[]
for p in G:
    n=os.path.basename(p); 
    if M+n not in F: continue
    g=open(p,'rb').read(); o=rdf(M+n); assert len(g)==len(o),n; assert g!=o,n; write(F[M+n][0],g); done+=1; pairs.append((n,o,g))
for n,o,g in sorted(pairs,key=lambda t:-len(t[1])):     # 긴 것부터: 묶음 속 사본도 교체(짧은 파일이 긴 파일의 앞부분과 같을 수 있음)
    for k,A in arc.items():
        i=A.find(o)
        while i>=0: A[i:i+len(o)]=g; cnt[k]+=1; i=A.find(o,i+len(o))
for k,A in arc.items(): write(F[M+k][0],bytes(A))
print('그림 파일',done,'/',len(G),'묶음 속 사본',cnt)
end=D.nsec
if N==1:
    old=rdf('MAIN/SCR_TRY.BIN'); scr=old+bytes(subhook.OFF-len(old))+res; LB=37859; sb=subs('MAIN/SCR_TRY.BIN'); write(LB,scr,sb); setdir('MAIN/SCR_TRY.BIN',LB,len(scr)); cur=LB+ns(len(scr))
    AV={}
    for p in glob.glob('work/mv/out/ED*.AVI')+['work/mv/out/OP.AVI']: AV['MOVIE/'+os.path.basename(p)]=open(p,'rb').read()
    assert len(AV)==10; S0,S1=F['MOVIE/OP.AVI'][0],LB; sb=subs('MOVIE/EDJO.AVI'); order=sorted(AV,key=lambda k:F[k][0]); tot=sum(ns(len(v)) for v in AV.values()); out=[]
    # 원래 구역에 못 들어가는 만큼 작은 것부터 끝으로
    for k in sorted(order,key=lambda k:len(AV[k])):
        if tot<=S1-S0: break
        out.append(k); tot-=ns(len(AV[k]))
    p=S0; sbs={k:subs(k) for k in order}
    for k in order:
        if k in out: continue
        write(p,AV[k],sbs[k]); setdir(k,p,len(AV[k])); p+=ns(len(AV[k]))
    assert p<=S1
    for k in out: write(cur,AV[k],sbs[k]); setdir(k,cur,len(AV[k])); cur+=ns(len(AV[k]))
    print('끝으로 옮긴 영상',out,'자료 끝',cur,'원래 트랙 끝',D.nsec); end=max(D.nsec,cur+150)
    for l in range(max(cur,D.nsec),end): r=bytearray(D.raw(D.nsec-1)); r[:16]=hdr(l); new[l]=bytes(r)
    if end!=D.nsec: b=bytearray(sect(16)); v=struct.unpack_from('<I',b,80)[0]; print('볼륨 크기',v,'→',v+end-D.nsec); b[80:88]=struct.pack('<I',v+end-D.nsec)+struct.pack('>I',v+end-D.nsec); put1(16,bytes(b))
else:
    Y='05MAIN/YAMA_TMP.BIN'; a,s,_,_=F[Y]; assert len(res)<=0xB800 and ns(len(res))<=ns(s); sb=subs(Y); write(a,res,sb); setdir(Y,a,len(res))
# 검산: 새 디스크로 다시 읽기, 겹침 0
O=files(); L=sorted((v[0],v[1],k) for k,v in F.items()); 
for (a,s,k),(b,_,j) in zip(L,L[1:]): assert a+ns(s)<=b or a==b,(k,j)
class X: pass
b0=F; chk=0
def rd2(name): a,s,l,q=F[name]; b=sect(l); assert struct.unpack_from('<I',b,q+2)[0]==a and struct.unpack_from('>I',b,q+14)[0]==s; return b''.join(sect(a+i) for i in range(ns(s)))[:s]
assert rd2(EX)==exe
for n,o,g in pairs: assert rd2(M+n)==g
if N==1:
    assert rd2('MAIN/SCR_TRY.BIN')==scr
    for k,v in AV.items(): assert rd2(k)==v
else: assert rd2(Y)==res
chg={M+n for n,_,_ in pairs}|{EX,M+'STAGEALL.BIN'}|({'MAIN/SCR_TRY.BIN',*AV} if N==1 else {Y,M+'SIMM.BIN'})
for k in F:
    if k not in chg: a,s,_,_=O[k]; assert not any((a+i) in new for i in range(ns(s))),k; chk+=1
print('안 건드린 파일',chk,'· 바뀐 섹터',len(new),'✅ 점검 통과')
if '--write' in sys.argv:
    os.makedirs('build/d%d'%N,exist_ok=True)
    for t,lo,hi in((1,0,D.n1),(2,D.n1,end)):
        nm='%s (Track %02d).bin'%(NAME[N],t); src=R+NAME[N]+'/'+nm; dst='build/d%d/'%N+nm; a=open(src,'rb').read(); b=bytearray(a)+bytes((hi-lo)*2352-len(a))
        for l,x in new.items():
            if lo<=l<hi: b[(l-lo)*2352:(l-lo)*2352+2352]=x
        open(dst,'wb').write(b); print(nm,len(a),'→',len(b),'md5',hashlib.md5(b).hexdigest())
