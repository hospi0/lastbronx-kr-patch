# 디스크 2(01EXEC.EXE, 0x06004000) 디스어셈 도우미: python tools/dz2.py ref 주소.. | fn 주소 [줄] | hex 주소 길이 | bl 주소(호출하는 곳)
import sys,struct;sys.path[:0]=['tools'];sys.stdout.reconfigure(encoding='utf-8')
import sh2dis
B=0x6004000; d=open('work/d2/01EXEC.EXE','rb').read(); A=sys.argv[1:]
def lit(a):
    w=struct.unpack_from('>H',d,a-B)[0]
    if w>>12==0xd: p=((a+4)&~3)+(w&255)*4; return struct.unpack_from('>I',d,p-B)[0]
def fn(a,n=80):
    for l in sh2dis.dis(d,B,a,n):
        x=int(l[:8],16); v=lit(x); print(l+(' ; =%08X'%v if v is not None else ''))
def ref(v): return [B+i for i in range(0,len(d)-3,4) if d[i:i+4]==struct.pack('>I',v)]
if __name__=='__main__':
    if A[0]=='fn': fn(int(A[1],16),int(A[2]) if len(A)>2 else 80)
    elif A[0]=='ref':
        for a in A[1:]:
            v=int(a,16); r=ref(v); print(a,[hex(x) for x in r])
            for x in r:
                for i in range(max(0,x-B-1024),x-B,2):
                    w=struct.unpack_from('>H',d,i)[0]
                    if w>>12==0xd and ((B+i+4)&~3)+(w&255)*4==x: print('   읽는 곳 %08x'%(B+i))
    elif A[0]=='bl':
        t=int(A[1],16)
        for i in range(0,len(d)-1,2):
            w=struct.unpack_from('>H',d,i)[0]
            if w>>12==0xb:
                s=w&0xfff; s-=0x1000 if s&0x800 else 0
                if B+i+4+2*s==t: print('bsr %08x'%(B+i))
    else:
        o=int(A[1],16)-B
        for i in range(o,o+int(A[2],16),16): print('%08x'%(B+i),d[i:i+16].hex(' ',4),''.join(chr(c) if 32<=c<127 else '.' for c in d[i:i+16]))
