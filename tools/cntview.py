# [칸 수 u32][칸 4비트][색표][창…] 형식. 창 시작 = 파일 끝까지 딱 맞게 풀리는 자리. SBG/SELBG(머리 0) 도 뒤쪽 창+칸을 탐색
import sys,os,struct;sys.path[:0]=['tools']
import numpy as np
from scrview import cells,draw,sheet
D='work/d2/05MAIN/'
def seq(d,p,al):
    o=[]
    while p+4<=len(d):
        w,h=struct.unpack_from('>HH',d,p)
        if not(1<=w<=128 and 1<=h<=256) or p+4+2*w*h>len(d): break
        o.append((p,w,h)); p+=4+2*w*h
        if al: p=(p+3)&~3
    return o,p
def parse(d):
    n=struct.unpack_from('>I',d)[0]; e=4+n*32; best=None
    for p in range(e,min(e+0x400,len(d)-4),2):
        for al in(0,1):
            m,q=seq(d,p,al)
            if m and len(d)-q<4: return n,e,p,m
            if m and(best is None or q-p>best[0]): best=(q-p,p,m,q)
    return n,e,best[1],best[2]
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); L=[]
    for n in sys.argv[2:]:
        d=open(D+n+'.BIN','rb').read(); c,e,p,m=parse(d); C=cells(d[:e],4); print(n,'칸',c,'색표',(p-e)//2,'창',[(w,h) for _,w,h in m],'끝',m[-1][0]+4+2*m[-1][1]*m[-1][2],len(d))
        L+=[('%s:%d'%(n,i),draw(d,x,C,0x3ff)) for i,x in enumerate(m)]
    sheet(L).save(sys.argv[1])
