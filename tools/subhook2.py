# -*- coding: utf-8 -*-
"""음성 자막 엔진 2판(디스크 1·2 공용, 여러 쪽·압축). build(1|2) → (실행 파일 새 바이트, 상주 자료, 정보). 디스크는 안 건드림.
 상주 0x060F0000~0x060FB800 (두 디스크 SGL 작업 구역 0x060EFFC4 끝 ~ Zbuffer 0x060FB800 사이 빈 곳, 디스크 1 은 0x060F7000 부터 18 KB)
 자료: 음성 = 파일 이름 해시(h=h*33+c, 16비트, '.' 앞까지. 디스크 1 은 fold=0xDF 로 대소문자 구분 없음 — 새턴 모드는 sr_*.bin 소문자 이름을 씀) → 문장 흐름 [쪽 시작(8프레임 단위)][토큰…][0]… 다음 [0]=다음 음성 시작
 토큰 = 1/2바이트(BPE) → 글자 번호(0 줄바꿈, 1~NH 반칸). 글꼴 = 줄 반복 표시 24비트 + 줄 번호 1/2바이트, 테두리는 그릴 때 만든다."""
import struct,sys,os,csv,re,json,collections
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sh2asm import assemble
import subhook as S1, vtext as V
HALF=S1.HALF; GH=26; MAGIC=0x4C424B32; PRI=0x060FFDB2; VR=0x25C00000
BUF=0x9000; LINESZ=320//2*GH; BUFSZ=2*LINESZ; LUT=BUF+2*BUFSZ; CMD=LUT+0x40; CMDSZ=0xC0; PITCH=28; RES_END=0x060FB800
CFG={1:dict(exe='work/d1/LB.EXE',base=0x600D300,S=0x060934D4,ORIG=0x0602B242,RES=0x060F7000,Y1=392,FR=(0x0602BDC0,0x0602BDF2),frlit=0x600D56C,endlit=0x60B2628,endval=0x860B260E,
            WAIT=0x0602131E,waitlit=0x600DCE4,LD=(0x0602C2B6,0x0602C308),BUFP=0x0606BA98,nrule=60,fold=0xDF),
     2:dict(exe='work/d2/01EXEC.EXE',base=0x6004000,S=0x0608C7F0,ORIG=0x06020F32,RES=0x060F0000,Y1=408,FR=(0x06021F84,0x06021FD4),frlit=0x6007398,endlit=0x60AE068,endval=0x860AE04E,
            LOAD=0x06022248,loadlit=0x600522C,LD=(0x06020AD0,0x06020B60),FILE='YAMA_TMP.BIN',nrule=1000)}
ASM=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'subhook2.s'),encoding='utf-8').read()
def hsh(n,m=255):
    h=0
    for c in n.split('.')[0].encode(): h=(h*33+(c&m))&0xffff
    return h
def lines(disc):
    """{음성 이름: [(시작 프레임/8, [줄…])…]}"""
    R={}
    for l in open('work/voice_d2.jsonl',encoding='utf-8'):
        r=json.loads(l); R.setdefault(r['f'],[]).append(r)
    out={}
    if disc==1:
        for r in S1.rows(): out[r['파일']]=[(round(float(r['시작초'])*7.5),V.norm(r['번역']).split('|'))]
        T=V.load(['trans/v1_intro.txt']); pick=-1
    else: T=V.load(['trans/v2_%s.txt'%c for c in 'abc']); pick=0
    for k,t in T.items():
        P=V.pages(t); tm=V.times(P,R[k][pick]); q=[round(x*7.5) for x in tm]; assert q[0]==0 and all(a<b for a,b in zip(q,q[1:])) and q[-1]<256,(k,q); out[k]=list(zip(q,P))
    return out
def fold(g):
    """글꼴 2비트: 0 없음 2 회색 3 흰색 → 줄마다 32비트(반칸은 위 16비트)"""
    k=np.where(g>=2,g,0); w=k.shape[1]; return [sum(int(v)<<(30-2*i) for i,v in enumerate(r)) for r in k]
def bpe(seq,n0,nr):
    rules=[];nx=n0
    while len(rules)<nr:
        c=collections.Counter()
        for s in seq:
            pv=None
            for a,b in zip(s,s[1:]):
                if (a,b)==pv: pv=None; continue
                c[a,b]+=1; pv=(a,b)
        p,n=c.most_common(1)[0]
        if n<4: break
        rules.append(p)
        for i,s in enumerate(seq):
            o=[];j=0
            while j<len(s):
                if j+1<len(s) and (s[j],s[j+1])==p: o.append(nx); j+=2
                else: o.append(s[j]); j+=1
            seq[i]=o
        nx+=1
    return seq,rules
def data(disc):
    L=lines(disc); cs={c for P in L.values() for _,p in P for l in p for c in l}
    hf=[c for c in HALF if c in cs]; ful=sorted(cs-set(hf)); ch=['|']+hf+ful; ix={c:i for i,c in enumerate(ch)}
    for P in L.values():
        for _,p in P: assert len(p)<=2 and all(0<V.width(l)<=320 for l in p) and sum(map(len,p))<=62,p
    vs={}; order=[]
    for k,P in L.items():
        key=tuple((t,'|'.join(p)) for t,p in P)
        if key not in vs: vs[key]=len(order); order.append(key)
    flat=[[ix[c] for c in s] for key in order for _,s in key]; flat,rules=bpe(flat,len(ch),CFG[disc]['nrule'])
    f=collections.Counter(x for s in flat for x in s); nt=len(ch)+len(rules); hi=(nt+255)//256; b1=256-hi; one=[t for t,_ in f.most_common(b1-1)]; m1={t:i+1 for i,t in enumerate(one)}
    enc=lambda s:b''.join(bytes([m1[t]]) if t in m1 else bytes([b1+(t>>8),t&255]) for t in s)
    st=bytearray(b'\1'); off=[]; it=iter(flat)
    for key in order:
        off.append(len(st))
        for t,_ in key: st+=bytes([t])+enc(next(it))+b'\0'
    st+=b'\0\0'; assert len(st)<65536
    H=collections.defaultdict(list)
    for k,P in L.items(): H[hsh(k,CFG[disc].get('fold',255))].append(k)
    assert all(len(v)==1 for v in H.values()),[v for v in H.values() if len(v)>1]
    ent=b''.join(struct.pack('>HH',h,off[vs[tuple((t,'|'.join(p)) for t,p in L[v[0]])]]) for h,v in sorted(H.items()))
    # 글꼴
    G=[fold(S1.glyph(c)) for c in ch[1:]]; assert all(g[0]==g[1]==g[25]==0 for g in G); U=collections.Counter(); D=[]
    for g in G:
        pv=0;m=0;r=[]
        for y in range(2,25):
            m<<=1
            if g[y]!=pv: m|=1; r.append(g[y]); U[g[y]]+=1
            pv=g[y]
        D.append((m,r))
    rw=[x for x,_ in U.most_common()]; rb=min(range(1,255),key=lambda b:1e9 if b+(256-b)*256<len(rw) else sum(1 if i<b else 2 for x in U for i in[0])*0+sum(n*(1 if i<b else 2) for i,(x,n) in enumerate(U.most_common()))); ri={x:i for i,x in enumerate(rw)}
    gs=bytearray(); go=[]
    for m,r in D:
        go.append(len(gs)); gs+=m.to_bytes(3,'big')
        for x in r: i=ri[x]; gs+=bytes([i]) if i<rb else bytes([rb+((i-rb)>>8),(i-rb)&255])
    al=lambda b:b+bytes(-len(b)%4)
    return dict(L=L,ch=ch,NH=len(hf),NG=len(ch),B1=b1,RB=rb,st=al(bytes(st)),ent=al(ent),nent=len(H),tok1=al(struct.pack('>%dH'%b1,0,*(one+[0]*(b1-1-len(one))))),rules=b''.join(struct.pack('>HH',*r) for r in rules),
        rowt=struct.pack('>%dI'%len(rw),*rw),gofs=al(struct.pack('>%dH'%len(go),*go)),gs=al(bytes(gs)))
def expand(): return b''.join(struct.pack('>H',sum((0,1,3,7)[b>>s&3]<<2*s for s in(6,4,2,0))) for b in range(256))
def build(disc,quiet=False):
    c=CFG[disc]; B=c['base']; d0=open(c['exe'],'rb').read(); d=bytearray(d0); g=lambda a:struct.unpack_from('>I',d0,a-B)[0]
    D=data(disc); L=[0]*16; L[1]=0x7FF4; L[3]=0x7FF2; L[7]=0x7FFD; RES=c['RES']; TPL=c['FR'][0]; code0=RES+0x20
    blobs=[('lutdata',struct.pack('>16H',*L)),('expand',expand())]+[(k,D[k]) for k in('ent','tok1','rules','rowt','gofs','gs','st')]
    par=dict(ORIG=c['ORIG'],S=c['S'],SLOT=0x14,TPL=TPL,PRI=PRI,BUF=BUF,CMD=CMD,BUFSZ=BUFSZ,CMDSZ=CMDSZ,LUTV=VR+LUT,V=VR,LUT8=LUT//8,LINESZ=LINESZ,Y1=c['Y1'],NENT=D['nent'],NG=D['NG'],NH=D['NH'],B1=D['B1'],RB=D['RB'],
             shown=RES+8,bufno=RES+12,prsave=RES+16,lasth=RES+20,curv=RES+24,tot0=RES+28)
    def lay(n):
        q=code0+(n+3&~3); o={}
        for k,b in blobs: o[k]=q; q+=len(b)
        o['tokbuf']=q; q+=132; o['rowbuf']=q; q+=4*30; o['end']=q; return o
    def asm(o):
        v={**par,**o}; t=re.sub(r'\{(\w+)\}',lambda m:hex(v[m.group(1)]),ASM.replace('{FOLD}',' and #0x%x,r0'%c['fold'] if 'fold' in c else '')); return assemble(t,code0)
    n=len(asm(lay(0x800))); o=lay(n); code=asm(o); assert len(code)==n
    res=bytearray(o['end']-RES); struct.pack_into('>IIIIIII',res,0,MAGIC,code0,0,0,0,0xFFFFFFFF,0); res[0x20:0x20+n]=code
    for k,b in blobs: res[o[k]-RES:o[k]-RES+len(b)]=b
    assert RES+len(res)<=RES_END,('상주 넘침',len(res),RES_END-RES)
    fr0=TPL+4; fr=struct.pack('>HH',0x8000,0)+assemble(f'''
 mov.l #{RES|0x20000000},r1
 mov.l @r1,r0
 mov.l #{MAGIC},r2
 cmp/eq r2,r0
 bf org
 mov.l @(4,r1),r1
 jmp @r1
 nop
org:
 mov.l #{c['ORIG']},r1
 jmp @r1
 nop
''',fr0); assert TPL+len(fr)<=c['FR'][1],len(fr)
    A,E=c['LD']
    if disc==1:
        ld=assemble(f'''
 sts.l pr,@-r15
 mov.l #{c['WAIT']},r1
 jsr @r1
 nop
 tst r0,r0
 bt out
 mov.l #{c['BUFP']},r1
 mov.l @r1,r1
 mov.l #{0x20000000+S1.OFF},r3
 add r3,r1
 mov.l #{RES|0x20000000},r2
 mov.l #{MAGIC},r4
 mov.l @r1,r3
 cmp/eq r4,r3
 bf out
 mov.l #{(len(res)+3)//4},r5
cp:
 mov.l @r1+,r3
 mov.l r3,@r2
 dt r5
 bf/s cp
 add #4,r2
out:
 lds.l @r15+,pr
 rts
 nop
''',A); lits=[(c['waitlit'],c['WAIT'])]
    else:
        nm=E-14&~1
        ld=assemble(f'''
 mov.l r4,@-r15
 mov.l r5,@-r15
 sts.l pr,@-r15
 mov.l #{RES|0x20000000},r5
 mov.l @r5,r0
 mov.l #{MAGIC},r1
 cmp/eq r1,r0
 bt skip
 mov.l #{RES},r5
 mov.l #{nm},r4
 mov.l #{c['LOAD']},r1
 jsr @r1
 nop
skip:
 lds.l @r15+,pr
 mov.l @r15+,r5
 mov.l @r15+,r4
 mov.l #{c['LOAD']},r1
 jmp @r1
 nop
''',A); assert A+len(ld)<=nm; ld=ld.ljust(nm-A,b'\0')+(c['FILE'].encode()+b'\0').ljust(E-nm,b'\0'); lits=[(c['loadlit'],c['LOAD'])]
    assert A+len(ld)<=E,len(ld)
    for at,b in((A,ld),(TPL,fr)): d[at-B:at-B+len(b)]=b
    for a,old in lits:
        assert g(a)==old,hex(g(a)); struct.pack_into('>I',d,a-B,A)
    assert g(c['frlit'])==c['ORIG'] and g(c['endlit'])==c['endval'],hex(g(c['endlit'])); struct.pack_into('>I',d,c['frlit']-B,fr0); struct.pack_into('>I',d,c['endlit']-B,0x80000000|TPL)
    if not quiet: print('디스크',disc,'상주 %d/%d B · 코드 %d · 글자 %d · 음성 %d · '%(len(res),RES_END-RES,n,len(D['ch'])-1,D['nent']),{k:len(b) for k,b in blobs})
    return bytes(d),bytes(res),dict(o=o,D=D,par=par)
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.stdout.reconfigure(encoding='utf-8')
    for k in(1,2):
        d,r,_=build(k); os.makedirs('build/e%d'%k,exist_ok=True); open('build/e%d/exe.bin'%k,'wb').write(d); open('build/e%d/res.bin'%k,'wb').write(r)
