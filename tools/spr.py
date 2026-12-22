# SELBG* 스프라이트 묶음: [w u32][h u32][4비트 점] 이 이어짐 → [(자리,w,h)]
import struct,sys;import numpy as np
from PIL import Image
D='work/d2/05MAIN/'
def parse(d):
    o=4;L=[]
    while o+8<=len(d):
        w,h=struct.unpack_from('>II',d,o)
        if 8<=w<=504 and w%8==0 and 8<=h<=256 and o+8+w*h//2<=len(d): L.append((o+8,w,h)); o+=8+w*h//2
        else: o+=2
    return L
def get(d,s): o,w,h=s; a=np.frombuffer(d[o:o+w*h//2],np.uint8); return np.stack([a>>4,a&15],-1).reshape(h,w)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for n in sys.argv[1:]:
        d=open(D+n+'.BIN','rb').read(); L=parse(d); print(n,len(L),[(i,hex(o),w,h) for i,(o,w,h) in enumerate(L)]); x=y=r=0; im=Image.new('L',(1500,1100),60)
        for i,s in enumerate(L):
            if x+s[1]>1500: x=0;y+=r;r=0
            im.paste(Image.fromarray(get(d,s)*17),(x,y)); x+=s[1]+4; r=max(r,s[2]+4)
        im.crop((0,0,1500,y+r)).save('work/shots/sp_%s.png'%n)
