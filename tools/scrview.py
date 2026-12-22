# SCR 창 전부 그려 보기: 칸 = 파일 끝쪽, 시작 = 끝 - (칸수)*32 를 후보로
import sys,os,struct
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scr import maps
def cells(d,b,e=None):
    a=np.frombuffer(d[b:b+(len(d)-b)//32*32],np.uint8); return np.stack([a>>4,a&15],-1).reshape(-1,8,8)
def draw(d,m,C,mask=0xfff,off=0):
    q,w,h=m; e=np.frombuffer(d[q+4:q+4+2*w*h],'>u2').astype(int); o=np.zeros((h*8,w*8),np.uint8)
    for i,x in enumerate(e):
        k=(x&mask)-off
        if 0<=k<len(C): o[i//w*8:i//w*8+8,i%w*8:i%w*8+8]=C[k]
    return o
def sheet(L,W=1400,sc=1):
    x=y=rh=0;P=[]
    for t,a in L:
        w,h=a.shape[1]*sc+6,a.shape[0]*sc+14
        if x+w>W: x=0;y+=rh;rh=0
        P.append((x,y,t,a)); x+=w; rh=max(rh,h)
    im=Image.new('RGB',(W,y+rh),(60,0,60)); d=ImageDraw.Draw(im)
    for x,y,t,a in P:
        im.paste(Image.fromarray((a*17).astype(np.uint8)).resize((a.shape[1]*sc,a.shape[0]*sc),0),(x,y+12)); d.text((x,y),t,fill=(255,255,0))
    return im
if __name__=='__main__':
    f,b=sys.argv[1],int(sys.argv[2],16); out=sys.argv[3]; d=open(f,'rb').read(); C=cells(d,b); m,p=maps(d); mask=int(sys.argv[4],16) if len(sys.argv)>4 else 0xfff
    sheet([(str(i),draw(d,x,C,mask)) for i,x in enumerate(m)]).save(out)
