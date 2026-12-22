# -*- coding: utf-8 -*-
"""디스크 1 빌드: 바뀐 섹터만 만든다. 기본 = 점검만(아무 파일도 안 씀). --write → build/d1/ 에 트랙 1·2 새로 씀(원본 D: 는 읽기만)"""
import sys,os,struct,shutil,hashlib
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0]=['tools']; sys.stdout.reconfigure(encoding='utf-8')
import cdmode1 as c1, subhook
from lbdisc import Disc,R,NAME
def fix2(s):   # MODE2 form1: EDC 16~2071 → 2072, ECC 는 머리 4 B 를 0 으로
    s[2072:2076]=struct.pack('<I',c1.edc(s[16:2072])); h=bytes(s[12:16]); s[12:16]=bytes(4); c1._ecc_block(s,86,24,2,86,2076); c1._ecc_block(s,52,43,86,88,2248); s[12:16]=h; return s
D=Disc(1); new={}; NEWLBA=37859
for l in(38,200,375,25): r=bytearray(D.raw(l)); assert c1.fix(bytearray(r))==r,('트랙1 규약',l)
for l in(900,7372,7400,20000,37857): r=bytearray(D.raw(l)); assert fix2(bytearray(r))==r,('트랙2 규약',l)
exe,res,_=subhook.build(quiet=True); assert exe==open('build/LB.EXE','rb').read()
scr=open('build/SCR_TRY.BIN','rb').read(); old=open('work/d1/MAIN/SCR_TRY.BIN','rb').read(); assert scr[:len(old)]==old and scr[subhook.OFF:]==res
def put1(l,data):
    r=bytearray(D.raw(l)); assert r[15]==1
    if r[16:2064]!=data: r[16:2064]=data; new[l]=bytes(c1.fix(r))
e=exe+bytes(-len(exe)%2048)
for i in range(len(e)//2048):
    o=bytearray(D.sector(38+i)); k=min(2048,len(exe)-i*2048); o[:k]=exe[i*2048:i*2048+k]; put1(38+i,bytes(o))
s=bytearray(D.sector(25)); q=0x4c4; assert s[q+33:q+44]==b'SCR_TRY.BIN'
s[q+2:q+18]=struct.pack('<I',NEWLBA)+struct.pack('>I',NEWLBA)+struct.pack('<I',len(scr))+struct.pack('>I',len(scr)); put1(25,bytes(s))
n=(len(scr)+2047)//2048; assert NEWLBA+n<=D.nsec
for i in range(n):
    l=NEWLBA+i; r=bytearray(D.raw(l)); assert not any(r[16:]),('빈 섹터 아님',l)
    sub=D.raw(7372+(28 if i==n-1 else 0))[16:24]; r[16:24]=sub; r[24:2072]=scr[i*2048:i*2048+2048].ljust(2048,b'\0'); new[l]=bytes(fix2(r))
print('바뀐 섹터: 실행 파일',sum(38<=l<376 for l in new),'목록',25 in new,'새 자료',sum(l>=NEWLBA for l in new),'(LBA %d~%d, 트랙 끝 %d)'%(NEWLBA,NEWLBA+n-1,D.nsec-1),'끝 표시',new[NEWLBA+n-1][18:20].hex())
# 새 디스크로 다시 읽기: 다른 파일이 새 자리를 안 쓰는지 + 목록대로 읽으면 자료가 나오는지
class N(Disc):
    def raw(s,l): return new.get(l) or super().raw(l)
A,X=N(1),Disc(1); w=lambda d:{f[0]:f[1:] for f in d.walk()} if hasattr(d,'walk') else None
def rd(d,l,z): return b''.join(d.sector(l+i) for i in range((z+2047)//2048))[:z]
t=A.sector(25); L,Z=struct.unpack_from('<I',t,q+2)[0],struct.unpack_from('<I',t,q+10)[0]; assert rd(A,L,Z)==scr and rd(A,38,len(exe))==exe
over=0
for sec in range(16,38):
    b=X.sector(sec);p=0
    while p<2048 and b[p]:
        a,z=struct.unpack_from('<I',b,p+2)[0],struct.unpack_from('<I',b,p+10)[0]; over+=(sec>=20 and a<NEWLBA+n and a+(z+2047)//2048>NEWLBA and a<40000); p+=b[p]
print('새 자리와 겹치는 파일',over); assert not over; print('✅ 점검 통과')
if '--write' in sys.argv:
    os.makedirs('build/d1',exist_ok=True)
    for t,lo,hi in((1,0,D.n1),(2,D.n1,D.nsec)):
        nm='%s (Track %02d).bin'%(NAME[1],t); src=R+NAME[1]+'/'+nm; dst='build/d1/'+nm; shutil.copyfile(src,dst)
        with open(dst,'r+b') as f:
            for l,b in new.items():
                if lo<=l<hi: f.seek((l-lo)*2352); f.write(b)
        a,b=open(src,'rb').read(),open(dst,'rb').read(); assert len(a)==len(b); df={lo+i for i in range(len(a)//2352) if a[i*2352:i*2352+2352]!=b[i*2352:i*2352+2352]}; assert df=={l for l in new if lo<=l<hi}; print(nm,'다른 섹터',len(df),'md5',hashlib.md5(b).hexdigest())
