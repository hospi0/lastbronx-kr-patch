# -*- coding: utf-8 -*-
"""승리/패배 대사 음성 자막 훅(디스크 1). build() → (LB.EXE 새 바이트, 상주 자료, 정보). 디스크는 안 건드림.
 LB.EXE: 0x0600D56C(매 프레임 음성 갱신) → FR, 0x0600DCE4(SCR_TRY 적재 기다림) → BT, 0x060B2628(SGL END 견본) → TPL
 상주 자료: SCR_TRY.BIN 뒤 +OFF 에 붙어 같이 적재 → BT 가 0x060F7000 으로 복사
 화면 352×448(격줄) · 점 가로:세로 = 1.7:1 → 글자 칸 16×26, 색 = CRAM 0x3F0 묶음(전 스테이트 불변) 검정 4·회색 2·흰색 13"""
import struct,sys,os,csv,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sh2asm import assemble
B=0x600D300; RES=0x060F7000; RES_END=0x060FB800; MAGIC=0x4C424B53; OFF=0xE800
S=0x060934D4; ORIG=0x0602B242; WAIT=0x0602131E; BUFP=0x0606BA98; PRI=0x060FFDB2   # VDP2 우선순위 사본 S3(게임은 S0·S1 만 씀) — 자막 켜진 동안 7(UI 글자 앞), 꺼지면 원래 값
BT_AT,BT_END=0x0602C2B6,0x0602C308; FR_AT,FR_END=0x0602BDC0,0x0602BDF2; TPL=0x0602BDC0
V=0x25C00000; BUF=0x9000; LINESZ=320//2*26; BUFSZ=2*LINESZ; LUT=BUF+2*BUFSZ; CMD=LUT+0x40; CMDSZ=0xC0
GH=26; FONT='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf'; Y1=392; PITCH=28
HALF=" .,!?'"
def norm(t): return re.sub(r'([,.!?…]) +',r'\1',t)
def glyph(ch):
    """칸 16(반칸 8)×26, 값 0 투명 1 검정 2 회색 3 흰색"""
    w=8 if ch in HALF else 16; K=8
    f=ImageFont.truetype(FONT,int(13.6*K)); W0=w*K if w==8 else int(w*K/1.12); im=Image.new('L',(W0,int(GH/1.7*K)+1),0); d=ImageDraw.Draw(im); a=f.getlength(ch); t,b=f.getbbox('뷁')[1],f.getbbox('뷁')[3]; d.text(((W0-a)/2,(im.height-b-t)/2),ch,font=f,fill=255)
    g=np.asarray(im.resize((w,GH),Image.BOX)).astype(int); g=g.copy(); hi,lo=(215,130) if ch in '빠뻐뽀뿌삐쁘빨뺄뽑빵뻔' else (165,70); ink=(g>=lo); 
    assert not(ink[:,0].any() and w==16) , ('왼쪽 끝',ch)
    o=np.zeros_like(ink); P=np.pad(ink,2)
    for dy in(-2,-1,0,1,2):
        for dx in(-1,0,1):
            if abs(dy)==2 and dx: continue
            o|=P[2+dy:2+dy+GH,2+dx:2+dx+w]
    r=np.where(g>=hi,3,np.where(g>=lo,2,np.where(o,1,0))); assert not ink[0].any() and not ink[-1].any(),('위아래',ch)
    return r
def pack(r):
    r=r.reshape(-1,4); return bytes((r[:,0]<<6|r[:,1]<<4|r[:,2]<<2|r[:,3]).astype(np.uint8))
def rows():
    L=list(csv.DictReader(open('trans/sr_ko.tsv',encoding='utf-8'),delimiter='\t')); return [r for r in L if r['번역']]
ASM='''
hook:
 sts.l pr,@-r15
 mov.l #{ORIG},r1
 jsr @r1
 nop
 mov.l r0,@-r15
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r11,@-r15
 mov.l r12,@-r15
 mov.l r13,@-r15
 mov.l r14,@-r15
 mov #0,r8
 mov.l #{S},r4
 mov.b @(1,r4),r0
 cmp/eq #2,r0
 bt play
 cmp/eq #3,r0
 bf decided
play:
 mov.l @({SLOT},r4),r1
 mov.l @(8,r1),r1
 mov.w @(12,r4),r0
 mov r0,r3
 mov.w @(10,r4),r0
 sub r3,r0
 mov r0,r3
 mov.l #entries,r2
find:
 mov.l @r2+,r0
 tst r0,r0
 bt decided
 cmp/eq r1,r0
 bt/s found
 mov.l @r2+,r5
 bra find
 nop
found:
 mov.w @r5,r0
 cmp/ge r0,r3
 bf decided
 mov r5,r8
decided:
 mov.l #shown,r1
 mov.l @r1,r0
 cmp/eq r8,r0
 bf change
 bra done
 nop
change:
 mov.l r8,@r1
 tst r8,r8
 bf draw
 mov.l #{TPL},r1
 mov.l #0x8000,r0
 mov.w r0,@r1
 mov.l #prsave,r1
 mov.l @r1,r0
 mov.l #{PRI},r1
 mov.b r0,@r1
 bra done
 nop
.pool
draw:
 mov.l #{PRI},r1
 mov.b @r1,r0
 cmp/eq #7,r0
 bt keep
 mov.l #prsave,r1
 mov.l r0,@r1
keep:
 mov.l #bufno,r1
 mov.l @r1,r0
 mov #1,r2
 xor r2,r0
 mov.l r0,@r1
 mov.l #{BUF},r10
 mov.l #{CMD},r9
 tst r0,r0
 bt lut
 mov.l #{BUFSZ},r1
 add r1,r10
 mov.l #{CMDSZ},r1
 add r1,r9
lut:
 mov.l #lutdata,r1
 mov.l #{LUTV},r2
 mov #8,r3
lutl:
 mov.l @r1+,r0
 mov.l r0,@r2
 dt r3
 bf/s lutl
 add #4,r2
 mov r9,r2
 mov.l #{V},r0
 add r0,r2
 mov #10,r0
 mov.w r0,@r2
 mov #0,r0
 mov.w r0,@(2,r2)
 mov.w r0,@(12,r2)
 mov.w r0,@(14,r2)
 add #32,r2
 mov.w @(2,r8),r0
 mov r0,r13
 add #4,r8
line:
 mov #0,r0
 mov.w r0,@r2
 mov.w r0,@(2,r2)
 mov.l #0x88,r0
 mov.w r0,@(4,r2)
 mov.l #{LUT8},r0
 mov.w r0,@(6,r2)
 mov r10,r0
 shlr2 r0
 shlr r0
 mov.w r0,@(8,r2)
 mov.w @r8+,r0
 mov.w r0,@(10,r2)
 mov r0,r11
 shlr8 r11
 shll2 r11
 mov.w @r8+,r0
 mov.w r0,@(12,r2)
 mov.w @r8+,r0
 mov.w r0,@(14,r2)
 add #32,r2
 mov.w @r8+,r14
 mov r10,r1
 mov.l #{V},r0
 add r0,r1
 mov.l #expand,r12
chr:
 mov.w @r8+,r4
 mov r1,r5
 mov #{GH},r6
 mov.l #glyphs,r7
 mov r4,r0
 and #1,r0
 tst r0,r0
 bf half
 add r7,r4
frow:
{F0}{F1}{F2}{F3}
 dt r6
 bf/s frow
 add r11,r5
 bra next
 add #8,r1
half:
 add #-1,r4
 add r7,r4
hrow:
{F0}{F1}
 dt r6
 bf/s hrow
 add r11,r5
 add #4,r1
next:
 dt r14
 bf chr
 mov.l #{LINESZ},r0
 add r0,r10
 dt r13
 bt lend
 bra line
 nop
lend:
 mov.l #0x8000,r0
 mov.w r0,@r2
 mov r9,r0
 shlr2 r0
 shlr r0
 mov.l #{TPL},r1
 mov.w r0,@(2,r1)
 mov.l #0x5000,r0
 mov.w r0,@r1
done:
 tst r8,r8
 bt quit
 mov.l #{PRI},r1
 mov #7,r0
 mov.b r0,@r1
quit:
 mov.l @r15+,r14
 mov.l @r15+,r13
 mov.l @r15+,r12
 mov.l @r15+,r11
 mov.l @r15+,r10
 mov.l @r15+,r9
 mov.l @r15+,r8
 mov.l @r15+,r0
 lds.l @r15+,pr
 rts
 nop
'''
def fx(k): return ' mov.b @r4+,r0\n extu.b r0,r0\n shll r0\n mov.w @(r0,r12),r0\n mov.w r0,@(%d,r5)\n'%(2*k)
def build(exe=None,quiet=False):
    d0=open('work/d1/LB.EXE','rb').read(); d=bytearray(d0); g=lambda a:struct.unpack_from('>I',d0,a-B)[0]
    R=rows(); chars=sorted({c for r in R for c in norm(r['번역']) if c!='|'},key=lambda c:(c in HALF,c))
    G=b'';pos={}
    for c in chars: pos[c]=len(G)|(c in HALF); G+=pack(glyph(c))
    exp=b''.join(struct.pack('>H',sum((0,1,3,7)[b>>s&3]<<2*s for s in(6,4,2,0))) for b in range(256))
    L=[0]*16; L[1]=0x7FF4; L[3]=0x7FF2; L[7]=0x7FFD; lut=struct.pack('>16H',*L)
    names={}
    for a in range(0x6053DF4,0x6054030,12):
        p=g(a+8)
        if p: names[d0[p-B:d0.index(b'\0',p-B)].decode().upper()[:-4]]=p
    ent=b'';pages=b''; info=[]
    for r in R:
        ls=norm(r['번역']).split('|'); assert len(ls)<=2
        pg=struct.pack('>HH',round(float(r['시작초'])*60),len(ls))
        for i,t in enumerate(ls):
            w=sum(8 if c in HALF else 16 for c in t); w8=(w+7)//8*8; assert w8<=320,(t,w8)
            pg+=struct.pack('>HHHH',(w8//8)<<8|GH,(352-w8)//2,Y1+(i-len(ls)+1)*PITCH,len(t))+b''.join(struct.pack('>H',pos[c]) for c in t)
        info.append((r['파일'],names[r['파일']],ls)); ent+=struct.pack('>I',names[r['파일']])+struct.pack('>I',len(pages)); pages+=pg
    assert len(G)<0x8000
    par=dict(PRI=hex(PRI),ORIG=hex(ORIG),S=hex(S),SLOT=0x14,TPL=hex(TPL),BUF=hex(BUF),CMD=hex(CMD),BUFSZ=hex(BUFSZ),CMDSZ=hex(CMDSZ),LUTV=hex(V+LUT),V=hex(V),LUT8=hex(LUT//8),GH=GH,LINESZ=hex(LINESZ),F0=fx(0),F1=fx(1),F2=fx(2),F3=fx(3))
    src=ASM.format(**par); H=0x20; code0=RES+H
    def lay(n):
        q=code0+(n+3&~3); o={'lutdata':q}; q+=32; o['expand']=q; q+=512; o['entries']=q; q+=len(ent)+4; o['pages']=q; q+=len(pages)+3&~3; o['glyphs']=q; q+=len(G); o['end']=q+3&~3; o['shown']=RES+8; o['bufno']=RES+12; o['prsave']=RES+16; return o
    def asm(o): 
        t=src
        for k in('lutdata','expand','entries','glyphs','shown','bufno','prsave'): t=t.replace('#'+k,'#'+hex(o[k]))
        return assemble(t,code0)
    n=len(asm(lay(0x400))); o=lay(n); code=asm(o); assert len(code)==n
    e2=b''.join(ent[i:i+4]+struct.pack('>I',o['pages']+struct.unpack_from('>I',ent,i+4)[0]) for i in range(0,len(ent),8))+bytes(4)
    res=bytearray(o['end']-RES); 
    def put(a,b): assert not any(res[a-RES:a-RES+len(b)]); res[a-RES:a-RES+len(b)]=b
    put(RES,struct.pack('>IIII',MAGIC,code0,0,0)); put(code0,code); put(o['lutdata'],lut); put(o['expand'],exp); put(o['entries'],e2); put(o['pages'],pages); put(o['glyphs'],G)
    assert RES+len(res)<=RES_END,hex(len(res))
    # 실행 파일 쪽
    bt=assemble(f'''
 sts.l pr,@-r15
 mov.l #{WAIT},r1
 jsr @r1
 nop
 tst r0,r0
 bt out
 mov.l #{BUFP},r1
 mov.l @r1,r1
 mov.l #{0x20000000+OFF},r3
 add r3,r1
 mov.l #{RES},r2
 mov.l #{MAGIC},r4
 mov.l @r1,r3
 cmp/eq r4,r3
 bf out
 mov.l #{len(res)//4},r5
cp:
 mov.l @r1+,r3
 mov.l r3,@r2
 dt r5
 bf/s cp
 add #4,r2
out:
 lds.l @r15+,pr
 rts
 nop
''',BT_AT); assert BT_AT+len(bt)<=BT_END,len(bt)
    fr=struct.pack('>HH',0x8000,0)+assemble(f'''
 mov.l #{RES},r1
 mov.l @r1,r0
 mov.l #{MAGIC},r2
 cmp/eq r2,r0
 bf org
 mov.l @(4,r1),r1
 jmp @r1
 nop
org:
 mov.l #{ORIG},r1
 jmp @r1
 nop
''',FR_AT+4); assert FR_AT+len(fr)<=FR_END,len(fr)
    for at,b in((BT_AT,bt),(FR_AT,fr)): d[at-B:at-B+len(b)]=b
    for a,old,new in((0x600D56C,ORIG,FR_AT+4),(0x600DCE4,WAIT,BT_AT),(0x60B2628,0x860B260E,0x80000000|TPL)):
        assert g(a)==old; struct.pack_into('>I',d,a-B,new)
    if not quiet: print('상주 %d/%d B · 코드 %d · 글자 %d · 줄 %d · 스텁 %d/%d %d/%d'%(len(res),RES_END-RES,len(code),len(chars),len(R),len(bt),BT_END-BT_AT,len(fr),FR_END-FR_AT))
    return bytes(d),bytes(res),dict(info=info,o=o)
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.stdout.reconfigure(encoding='utf-8')
    d,r,_=build(); open('build/LB.EXE','wb').write(d); t=open('work/d1/MAIN/SCR_TRY.BIN','rb').read(); assert len(t)<=OFF; open('build/SCR_TRY.BIN','wb').write(t+bytes(OFF-len(t))+r)
