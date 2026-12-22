# 실제 스텁 바이트를 스테이트 램 위에서 돌려 검산 + 화면 합성 자료
import sys,os,pickle,struct,numpy as np;sys.path[:0]=['tools'];sys.stdout.reconfigure(encoding='utf-8')
from PIL import Image
import subhook as h
from sh2sim import Mem,CPU
exe=open('build/LB.EXE','rb').read(); scr=open('build/SCR_TRY.BIN','rb').read(); _,res,inf=h.build(quiet=True)
D0=open('work/d1/LB.EXE','rb').read(); P=[i for i in range(len(exe)) if exe[i]!=D0[i]]
def world(st):
    R=pickle.load(open(st,'rb')); H=bytearray(R['WorkRAMH'])
    for i in P: H[0xd300+i]=exe[i]
    lo=bytearray(R['WorkRAML']); lo[0x4000:0x4000+len(scr)]=scr
    m=Mem(); m.map(0x6000000,H); m.map(0x200000,lo); m.map(0x25C00000,R['VDP1_VRAM'][:0x80000])
    m.regions.append((0x20200000,m.regions[1][1])); return R,m        # 캐시 안 거치는 주소 = 같은 램
RTS=0x0600C000
def call(m,pc):
    rg={i:0xA0000000+i for i in range(1,15)}; c=CPU(m,pc,rg,0x060FFB00); c.pr=RTS; n=c.run(RTS); assert c.r[15]==0x060FFB00
    for i in range(8,15): assert c.r[i]==rg[i],('레지스터',i)
    return c,n
def stub(m,a,ret): m.w16(a,0xE000|ret); m.w16(a+2,0x000B); m.w16(a+4,9)   # 원래 함수 몸만 대역
def draw(m,fb):
    if m.r16(h.TPL)==0x8000: return 0
    assert m.r16(h.TPL)==0x5000; a=0x25C00000+m.r16(h.TPL+2)*8; lx=ly=k=0
    while True:
        c=[m.r16(a+2*i) for i in range(16)]
        if c[0]&0x8000: return k
        if c[0]==10: lx,ly=c[6],c[7]; assert (lx,ly)==(0,0)
        else:
            assert c[0]==0 and c[2]==0x88; w=(c[5]>>8)*8; hh=c[5]&255; src=0x25C00000+c[4]*8; lut=0x25C00000+c[3]*8
            assert h.BUF<=c[4]*8 and c[4]*8+w*hh//2<=h.LUT and c[6]+w<=352 and c[7]+hh<=448
            for y in range(hh):
                for x in range(w):
                    v=m.r8(src+(y*w+x)//2); v=v>>4 if x%2==0 else v&15
                    if v: assert m.r16(lut+2*v)>>13==3; fb[ly+c[7]+y,lx+c[6]+x]=m.r16(lut+2*v)
            k+=1
        a+=32
def C(R,fb):
    c=np.frombuffer(R['CRAM'],'<u2')[fb&0x3ff]; return np.stack([c&31,c>>5&31,c>>10&31],-1).astype(np.uint8)*8
s3,s4='work/s3.pkl','work/s4.pkl'
R,m=world(s3); stub(m,h.ORIG,5); c,_=call(m,m.r32(0x600D56C)); assert c.r[0]==5 and m.r16(h.TPL)==0x8000
m.w32(h.BUFP,0x204000); stub(m,h.WAIT,0); c,_=call(m,m.r32(0x600DCE4)); assert c.r[0]==0 and m.r32(h.RES)==0
stub(m,h.WAIT,1); c,n=call(m,m.r32(0x600DCE4)); assert c.r[0]==1; H=m.regions[0][1]; assert bytes(H[h.RES&0xffffff:][:len(res)])==res; print('복사 명령 수',n)
stub(m,h.ORIG,0); keep=bytes(H); V=m.regions[2][1]; v0=bytes(V); rows={r['파일']:r for r in h.rows()}; sheets=[]; m0=m.r32(h.PRI&~3); assert m0==0x06050505; mx=0; frames=0
for f,nm,ls in inf['info']:
    tot=os.path.getsize('work/d1/MAIN/%s.BIN'%f)*60//22050; sl=next(a for a in range(0x6053DF4,0x6054030,12) if m.r32(a+8)==nm); m.w32(h.S+0x14,sl)
    for el in range(-2,tot+3):
        st=1 if el<0 else 2 if el<tot-8 else 3 if el<=tot else 0
        H[(h.S&0xffffff)+1]=st; m.w16(h.S+10,tot); m.w16(h.S+12,max(0,tot-max(el,0))); was=m.r16(h.TPL)
        c,n=call(m,m.r32(0x600D56C)); mx=max(mx,n); frames+=1; vis=m.r16(h.TPL)==0x5000
        pr=m.r32(h.PRI&~3); assert pr==(m0&0xffff0000|0x0705 if vis else m0),hex(pr)
        want=st in(2,3) and el>=round(float(rows[f]['시작초'])*60); assert vis==want,(f,el,vis,want)
        if vis and was==0x8000: fb=np.zeros((448,352),int); assert draw(m,fb)==len(ls); sheets.append((f,fb))
ch=[i for i in range(0x80000) if V[i]!=v0[i]]; print('쓴 화면 메모리',hex(ch[0]),hex(ch[-1])); assert ch[0]>=0x9000 and ch[-1]<h.CMD+2*h.CMDSZ
s=h.S&0xffffff; A=sorted({hex(0x6000000+i) for i in range(len(H)) if H[i]!=keep[i] and not s<=i<s+0x28 and not 0xffa00<=i<0xffb00}); print('바뀐 램',A); assert len(sheets)==len(inf['info'])
print('대사',len(sheets),'· 프레임',frames,'· 한 프레임 최대 명령',mx)
W=Image.new('RGB',(1408,((len(sheets)+3)//4)*80),(70,90,120))
for i,(f,fb) in enumerate(sheets):
    r=(0,h.Y1-40,352,h.Y1+32); W.paste(Image.fromarray(C(R,fb)).crop(r),(i%4*352,i//4*80+4),Image.fromarray(((fb>0)*255).astype(np.uint8)).crop(r))
W.resize((2380,W.height),Image.BICUBIC).save('미리보기/승리대사_자막모음.png')
for st,shot in((s3,3),(s4,4)):
    R,m=world(st); stub(m,h.WAIT,1); m.w32(h.BUFP,0x204000); call(m,m.r32(0x600DCE4)); stub(m,h.ORIG,0); call(m,m.r32(0x600D56C)); fb=np.zeros((448,352),int); k=draw(m,fb)
    print('스테이트',shot,'값 그대로: 상태',m.r8(h.S+1),'줄',k); np.save('work/fb_%d.npy'%shot,np.concatenate([C(R,fb),((fb>0)*255)[...,None]],-1).astype(np.uint8))
print('✅ 검산 통과')
