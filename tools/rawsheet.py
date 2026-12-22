# 머리 없는 그림 훑기: 4비트로 펴고 세로 이웃 일치가 가장 높은 폭으로 그림
import sys,os;import numpy as np
from PIL import Image,ImageDraw
from concurrent.futures import ProcessPoolExecutor
D='work/d2/05MAIN/'
def one(n):
    d=np.frombuffer(open(D+n+'.BIN','rb').read()[:1<<18],np.uint8); a=np.stack([d>>4,d&15],-1).ravel(); best=(0,8)
    b=a[:1<<17]
    for w in range(16,712,8):
        x,y=b[:-w],b[w:]; k=(x>0)|(y>0); s=(x[k]==y[k]).mean() if k.any() else 0
        if s>best[0]+.004: best=(s,w)
    w=best[1]; h=len(a)//w; return n,w,round(float(best[0]),2),a[:w*h].reshape(h,w)
if __name__=='__main__':
    out=sys.argv[1]; names=sys.argv[2:]
    with ProcessPoolExecutor(8) as e: L=list(e.map(one,names))
    x=y=rh=0;P=[];W=1500;CH=700
    for n,w,s,a in L:
        for k in range(0,min(len(a),CH*6),CH):
            c=a[k:k+CH]
            if x+w>W: x=0;y+=rh;rh=0
            P.append((x,y,'%s w%d %.2f'%(n,w,s) if k==0 else '+',c)); x+=w+6; rh=max(rh,len(c)+14)
    im=Image.new('RGB',(W,y+rh),(60,0,60)); d=ImageDraw.Draw(im)
    for x,y,t,c in P: im.paste(Image.fromarray((c*17).astype(np.uint8)),(x,y+12)); d.text((x,y),t,fill=(255,255,0))
    im.save(out); print(out,im.size)
