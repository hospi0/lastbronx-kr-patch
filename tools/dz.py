# LB.EXE / 01EXEC.EXE 디스어셈 도우미: python tools/dz.py ref 주소 | fn 주소 [줄] | hex 주소 길이   (앞에 2 를 주면 디스크 2)
import sys,struct;sys.path[:0]=['tools'];sys.stdout.reconfigure(encoding='utf-8')
import sh2dis
A=sys.argv[1:]; F=('work/d2/01EXEC.EXE' if A[0]=='2' else 'work/d1/LB.EXE'); A=A[1:] if A[0]=='2' else A
import os; B=0x600d300; d=open(F,'rb').read()
def ref(v): return [B+i for i in range(0,len(d)-3,4) if d[i:i+4]==struct.pack('>I',v)]
if __name__=='__main__':
    if A[0]=='ref':
        for a in A[1:]:
            v=int(a,16); print(a,[hex(x) for x in ref(v)])
            for x in ref(v): # 그 풀을 읽는 명령
                for i in range(max(0,x-B-1024),x-B,2):
                    w=struct.unpack_from('>H',d,i)[0]
                    if w>>12==0xd and ((B+i+4)&~3)+(w&255)*4==x: print('   읽는 곳 %08x'%(B+i))
    elif A[0]=='fn': print('\n'.join(sh2dis.dis(d,B,int(A[1],16),int(A[2]) if len(A)>2 else 80)))
    else:
        o=int(A[1],16)-B; 
        for i in range(o,o+int(A[2],16),16): print('%08x'%(B+i),d[i:i+16].hex(' ',4),''.join(chr(c) if 32<=c<127 else '.' for c in d[i:i+16]))
