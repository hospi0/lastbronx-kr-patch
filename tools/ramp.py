import sys;sys.path[:0]=['tools']
import ko_gfx as K,gfx,numpy as np,glob
P=K.scr('SCR_OPT',0x2e80,0x468,0x2e80-516,idx=range(48))
def uf(x): return sum(np.roll(np.roll(x,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1))/9
L=np.full(16,.5);L[1]=1;L[15]=0;L[0]=0
I=[np.block([[P.cell(v) for v in r] for r in P.E[i]]) for i in(7,10,11,12,15,16,17,18,35,36,37,38,39,40,45,47)]
for _ in range(60):
    s=np.zeros(16);n=np.zeros(16)
    for a in I: g=uf(L[a]); np.add.at(s,a,g); np.add.at(n,a,1)
    m=s/np.maximum(n,1); m=(m-m[15])/(m[1]-m[15]); m[1]=1;m[15]=0;m[0]=0; L=.5*L+.5*m
print(np.round(L,2), 'st')
def lum(p): return ((p&31)+(p>>5&31)+(p>>10&31)).astype(float)
for f in glob.glob('work/d1/**/*.*',recursive=True)+['work/d2/01EXEC.EXE']:
    b=open(f,'rb').read(); b=b[:len(b)&~1]
    if len(b)<64 or len(b)>1e6: continue
    a=np.frombuffer(b,'>u2').astype(int); w=np.lib.stride_tricks.sliding_window_view(lum(a),16)[:,1:]; x=L[1:]
    wc=w-w.mean(1,keepdims=True); xc=x-x.mean(); c=np.abs((wc@xc)/(np.sqrt((wc**2).sum(1)*(xc**2).sum())+1e-9))
    for o in np.where(c>.93)[0][:8]: print(f[-20:],hex(o*2),round(float(c[o]),3),[hex(v) for v in a[o:o+16]])
