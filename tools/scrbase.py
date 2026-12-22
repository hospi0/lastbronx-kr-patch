# 창마다 칸 시작 위치 자동 추정: 이웃 칸 경계 불연속이 가장 작은 기준점
import sys,glob,os,struct;sys.path[:0]=['tools']
import numpy as np
from scr import maps
def score(d,m,b,mask):
    q,w,h=m; e=np.frombuffer(d[q+4:q+4+2*w*h],'>u2').astype(int).reshape(h,w)&mask
    if b+(e.max()+1)*32>len(d): return 9e9
    a=np.frombuffer(d,np.uint8,offset=b); a=a[:len(a)//32*32].reshape(-1,32); c=a[e]; c=np.stack([c>>4,c&15],-1).reshape(h,w,8,8).astype(int); on=(c>0)
    if on.mean()<.02 or on.all(): return 9e8
    img=on.transpose(0,2,1,3).reshape(h*8,w*8); dx=(img[:,1:]!=img[:,:-1]); dy=(img[1:]!=img[:-1])
    sx=dx[:,7::8].mean()/(dx.mean()+1e-9) if w>1 else 0; sy=dy[7::8].mean()/(dy.mean()+1e-9) if h>1 else 0
    return sx+sy
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for n in sys.argv[1:]:
        f='work/d1/MAIN/%s.BIN'%n; f=f if os.path.exists(f) else 'work/d2/05MAIN/%s.BIN'%n; d=open(f,'rb').read(); ms,p=maps(d); print(n,hex(p))
        for i,m in enumerate(ms):
            if m[1]*m[2]<12: continue
            r=min((score(d,m,b,mk),b,mk) for mk in(0xfff,0x3ff) for b in range(p,min(len(d)-64,p+0x14000),4))
            print(i,m[1:],hex(r[1]),hex(r[2]),round(r[0],2),end=' | ')
        print()
