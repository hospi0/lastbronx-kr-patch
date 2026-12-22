# 두 디스크의 파일을 work/d1 · work/d2 로 푼다(원본은 읽기만)
import sys,os,hashlib,collections;sys.stdout.reconfigure(encoding='utf-8')
import iso9660
T={}; from lbdisc import Disc
for n in(1,2):
    b=Disc(n); T[n]={}; F2=[]
    for x in b.walk():
        p,l,s=x[:3]
        if p.endswith('/'): continue
        if b.form2(l): F2.append(p); s=s//2048*2324      # 음성·영상 흘려 읽기 구역
        try: d=b.read(l,s)
        except Exception as e: print('못 읽음',n,p,l,s,repr(e)[:80]); T[n][p]=(l,s,None); continue
        o='work/d%d'%n+p; os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(d); T[n][p]=(l,s,hashlib.md5(d).hexdigest())
A,B=T[1],T[2]
print('파일 수',len(A),len(B),'같음',sum(p in B and A[p][2]==B[p][2] for p in A),'이름만 같음',[p for p in A if p in B and A[p][2]!=B[p][2]])
print('1에만',[(p,v[0],v[1]) for p,v in A.items() if p not in B]); print('2에만',[(p,v[0],v[1]) for p,v in B.items() if p not in A])

print('form2',F2)
