# 타이틀 256색 그림: [색 256][칸 8비트…][w u32][h u32][칸번호 u32(×2)] — 디스크 1·2 공통
import struct,sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np,gfx
from PIL import Image
def load(d,mo):
    P=gfx.rgb(np.frombuffer(d[:512],'>u2').astype(int)); e=np.frombuffer(d[mo:mo+88*56*4],'>u4').astype(int).reshape(56,88); return P,e
def render(d,mo,c0=512):
    P,e=load(d,mo); im=np.zeros((448,704),np.uint8)
    for y in range(56):
        for x in range(88):
            k=(e[y,x]&0xffff)//2; o=c0+k*64
            c=np.frombuffer(d[o:o+64],np.uint8).reshape(8,8); v=e[y,x]>>30; c=c[:,::-1] if v&1 else c; im[y*8:y*8+8,x*8:x*8+8]=c[::-1] if v&2 else c
    return P,im
if __name__=='__main__':
    for n in('TTL_N','TTL2_N'):
        d=open('work/d1/MAIN/%s.BIN'%n,'rb').read(); mo=len(d)-88*56*4; print(n,hex(mo),d[mo-16:mo+8].hex(' ',4),(mo-512)/64)
        P,e=load(d,mo); print(hex(e.max()),hex(e[e>0].min()),(e%2).sum(),np.unique(e>>16)); P,im=render(d,mo); Image.fromarray(P[im]).save('work/ko/%s.png'%n)
