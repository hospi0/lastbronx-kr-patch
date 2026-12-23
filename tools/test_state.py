# 받은 스테이트 값 그대로(이름·재생 위치 안 고침) 자막 훅을 한 번 돌려 자막이 뜨는지: python tools/test_state.py 스테이트.pkl… (디스크 1)
import sys,pickle,struct; sys.path[:0]=['tools']; sys.stdout.reconfigure(encoding='utf-8')
import subhook2 as h
from sh2sim import Mem,CPU
c=h.CFG[1]; exe,res,inf=h.build(1,quiet=True); D0=open(c['exe'],'rb').read()
for p in sys.argv[1:]:
    for new in(0,1):
        R=pickle.load(open(p,'rb')); H=bytearray(R['WorkRAMH']); ro=c['RES']-0x6000000
        if new:
            for i in range(len(exe)):
                if exe[i]!=D0[i]: H[c['base']-0x6000000+i]=exe[i]
            H[ro:ro+len(res)]=res
        m=Mem(); m.map(0x6000000,H); m.map(0x200000,bytearray(R['WorkRAML'])); V=bytearray(R['VDP1_VRAM'][:0x80000]); m.map(0x25C00000,V)
        for k in(0,1): b,a=m.regions[k]; m.regions.append((b+0x20000000,a))
        o=c['ORIG']; m.w16(o,0xE000); m.w16(o+2,0x000B); m.w16(o+4,9)   # 원래 음성 갱신 함수만 대역
        q=CPU(m,m.r32(c['frlit']),{i:0 for i in range(1,15)},0x060FFB00); q.pr=0x600C000; q.run(0x600C000)
        s=m.r32(m.r32(c['S']+0x14)+8); nm=''.join(chr(m.r8(s+i)) for i in range(16)).split('\0')[0]
        print(p,'새 엔진' if new else '설치판 ',nm,'자막 뜸' if m.r16(c['FR'][0])==0x5000 else '자막 없음','우선순위',m.r8(h.PRI))
