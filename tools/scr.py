# SCR_*.BIN = [폭 u16][높이 u16][칸 번호 u16 × 폭×높이] 가 이어지고, 그 뒤 8×8 칸 그림·색표
import struct,sys,os
import numpy as np
def maps(d):
    p=0;o=[]
    while p+4<=len(d):
        w,h=struct.unpack_from('>HH',d,p)
        if not(1<=w<=128 and 1<=h<=256) or p+4+2*w*h>len(d): break
        o.append((p,w,h)); p+=(4+2*w*h+3)&~3
    return o,p
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); import glob
    for f in sorted(glob.glob('work/d1/MAIN/SCR_*.BIN')):
        d=open(f,'rb').read(); m,p=maps(d); e=[struct.unpack_from('>%dH'%(w*h),d,q+4) for q,w,h in m]; mx=max(x&0xfff for a in e for x in a); at=sorted({x>>12 for a in e for x in a})
        print(os.path.basename(f),len(d),'맵',len(m),'끝',hex(p),'남음',len(d)-p,'최대 칸',mx,'=',(mx+1)*32,'윗자리',at,[(w,h) for q,w,h in m][:40])
        print('   끝 뒤',d[p:p+48].hex(' ',4))
