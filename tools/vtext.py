# 디스크 2 음성 자막: 번역 읽기 → 쪽·줄 나눔(가로 320점, 2줄) → 쪽 시작 프레임
import json,re,os,glob
HALF=" .,!?'"
def norm(t): return re.sub(r'([,.!?…]) +',r'\1',t)
def width(t): return sum(8 if c in HALF else 16 for c in t)
MAXW=320
def load(files):
    T={}
    for f in files:
        for l in open(f,encoding='utf-8'):
            if l.strip(): k,t=l.rstrip('\n').split(' ',1); assert k not in T,k; T[k]=t
    return T
def pages(t):
    """문장 단위로 모아 쪽(최대 2줄)을 만든다. 줄은 띄어쓰기·부호 뒤에서만 끊고 두 줄 길이를 고르게."""
    s=norm(t); u=[x for x in re.findall(r'[^ ,.!?…]+[,.!?…]*|[ ]+|[,.!?…]+',s)]
    W=[]                                  # (낱말, 앞에 공백?)
    sp=False
    for x in u:
        if x.isspace(): sp=True
        else: W.append((x,sp)); sp=False
    n=len(W)
    def txt(i,j): return ''.join((' ' if k>i and W[k][1] else '')+W[k][0] for k in range(i,j))
    def lay(i,j):
        a=txt(i,j)
        if width(a)<=MAXW: return [a],0
        b=None
        for k in range(i+1,j):
            p,q=txt(i,k),txt(k,j)
            if width(p)<=MAXW and width(q)<=MAXW:
                c=abs(width(p)-width(q))+(0 if W[k-1][0][-1] in ',.!?…' else 220)+(40 if width(p)>width(q) else 0)
                if b is None or c<b[0]: b=(c,[p,q])
        return (b[1],b[0]) if b else (None,0)
    INF=10**9; best=[(0,None,None)]+[(INF,None,None)]*n
    for j in range(1,n+1):
        for i in range(max(0,j-22),j):
            if best[i][0]>=INF: continue
            L,c=lay(i,j)
            if L is None: continue
            w=width(txt(i,j)); e=W[j-1][0][-1]; c=c*.3+400+(0 if e in '.!?…' else 330 if e==',' else 900)+(max(0,200-w)*2 if n>4 else 0)
            if best[i][0]+c<best[j][0]: best[j]=(best[i][0]+c,i,L)
    out=[];j=n
    while j: out.append(best[j][2]); j=best[j][1]
    return out[::-1]
def times(P,rec):
    """쪽 시작 초. rec = 받아쓰기(낱말 시각) — 글자 비율로 대응시키고 문장 끝·쉼에 맞춘다"""
    if len(P)==1: return [0.0]
    w=[x for s in rec['h'] for x in s[4]]; 
    tot=sum(len(re.sub(r'[ ,.!?…]','',''.join(p))) for p in P); jl=[len(re.sub(r'[\s。、?!]','',x[1])) for x in w]; J=sum(jl) or 1
    out=[0.0];acc=0
    for p in P[:-1]:
        acc+=len(re.sub(r'[ ,.!?…]','',''.join(p))); f=acc/tot*J; c=0;best=None
        for i,x in enumerate(w[:-1]):
            c+=jl[i]; end=x[1].rstrip()[-1:]; gap=max(0,w[i+1][0]-x[0]-.3)
            sc=abs(c-f)-(7 if end in '。?!' else 4 if end=='、' else 0)-min(gap,1)*5
            if w[i+1][0]>out[-1]+.8 and (best is None or sc<best[0]): best=(sc,w[i+1][0])
        out.append(max(0,(best[1] if best else rec['len']*acc/tot)-.05))
    return out
