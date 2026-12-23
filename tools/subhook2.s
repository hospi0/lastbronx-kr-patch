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
 bt play
 cmp/eq #4,r0
 bf decided
play:
 mov.l @({SLOT},r4),r1
 mov.l @(8,r1),r1
 mov #0,r2
hl:
 mov.b @r1+,r0
 cmp/eq #46,r0
 bt hend
 tst r0,r0
 bt hend
{FOLD}
 mov r2,r3
 shll2 r3
 shll2 r3
 shll r3
 add r3,r2
 add r0,r2
 bra hl
 extu.w r2,r2
hend:
 mov.l #{lasth},r1
 mov.l @r1,r0
 cmp/eq r2,r0
 bt known
 mov.l r2,@r1
 mov.w @(10,r4),r0
 mov.l #{tot0},r1
 mov.l r0,@r1
 mov.l #{ent},r1
 mov.l #{NENT},r3
 mov #0,r5
look:
 mov.w @r1+,r0
 extu.w r0,r0
 cmp/eq r2,r0
 bt hit
 dt r3
 bf/s look
 add #2,r1
 bra setv
 nop
hit:
 mov.w @r1,r0
 extu.w r0,r5
 mov.l #{st},r0
 add r0,r5
setv:
 mov.l #{curv},r1
 mov.l r5,@r1
known:
 mov.l #{curv},r1
 mov.l @r1,r5
 tst r5,r5
 bt decided
 mov.b @(1,r4),r0
 mov.l #{tot0},r1
 cmp/eq #2,r0
 bf tkeep
 mov.w @(10,r4),r0
 mov.l r0,@r1
tkeep:
 mov.w @(12,r4),r0
 mov r0,r3
 mov.l @r1,r0
 sub r3,r0
 mov r0,r3
 mov.l #{B1},r6
page:
 mov.b @r5+,r0
 extu.b r0,r0
 shll2 r0
 shll r0
 cmp/ge r0,r3
 bf decided
 mov r5,r8
scan:
 mov.b @r5+,r0
 extu.b r0,r0
 tst r0,r0
 bt pend
 cmp/ge r6,r0
 bf scan
 bra scan
 add #1,r5
pend:
 mov.b @r5,r0
 tst r0,r0
 bf page
decided:
 mov.l #{shown},r1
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
 mov.l #{prsave},r1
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
 mov.l #{prsave},r1
 mov.l r0,@r1
keep:
 mov.l #{bufno},r1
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
 mov.l #{lutdata},r1
 mov.l #{LUTV},r2
 mov #8,r3
lutl:
 mov.l @r1+,r0
 mov.l r0,@r2
 dt r3
 bf/s lutl
 add #4,r2
 mov.l #{tokbuf},r7
 mov.l #{B1},r6
 mov.l #{NG},r5
 mov.l #{rules},r3
tok:
 mov.b @r8+,r0
 extu.b r0,r0
 tst r0,r0
 bt tokend
 cmp/ge r6,r0
 bt two
 shll r0
 mov.l #{tok1},r1
 mov.w @(r0,r1),r0
 bra emitc
 nop
two:
 sub r6,r0
 shll8 r0
 mov r0,r1
 mov.b @r8+,r0
 extu.b r0,r0
 or r1,r0
emitc:
 bsr emit
 nop
 bra tok
 nop
emit:
 cmp/ge r5,r0
 bt rule
 mov.w r0,@r7
 rts
 add #2,r7
rule:
 sts.l pr,@-r15
 sub r5,r0
 shll2 r0
 mov.l @(r0,r3),r0
 mov.l r0,@-r15
 shlr16 r0
 bsr emit
 nop
 mov.l @r15+,r0
 bsr emit
 extu.w r0,r0
 lds.l @r15+,pr
 rts
 nop
.pool
tokend:
 mov.l #0xFFFF,r0
 mov.w r0,@r7
 mov.l #{tokbuf},r8
 mov #1,r13
 mov r8,r1
cnt:
 mov.w @r1+,r0
 cmp/eq #-1,r0
 bt cntend
 tst r0,r0
 bf cnt
 bra cnt
 add #1,r13
cntend:
 mov.l #{Y1},r14
 mov r13,r0
 cmp/eq #1,r0
 bt sysc
 add #-28,r14
sysc:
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
line:
 mov r8,r1
 mov #0,r3
 mov #{NH},r4
wid:
 mov.w @r1+,r0
 cmp/pl r0
 bf wend
 cmp/gt r4,r0
 bf wid
 bra wid
 add #1,r3
wend:
 mov r1,r0
 sub r8,r0
 shlr r0
 add #-1,r0
 add r0,r3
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
 mov r3,r0
 shll8 r0
 add #26,r0
 mov.w r0,@(10,r2)
 mov #44,r0
 sub r3,r0
 shll2 r0
 mov.w r0,@(12,r2)
 mov r14,r0
 mov.w r0,@(14,r2)
 add #28,r14
 add #32,r2
 mov r3,r11
 shll2 r11
 mov.l r2,@-r15
 mov r10,r12
 mov.l #{V},r0
 add r0,r12
chr:
 mov.w @r8+,r4
 cmp/pl r4
 bf lineend
 bsr glyph
 nop
 mov.l #{rowbuf},r6
 add #8,r6
 mov.l #{expand},r7
 mov r12,r5
 mov #26,r3
 mov #{NH},r0
 cmp/gt r0,r4
 bt full
hrow:
 mov.l @r6+,r1
 shlr16 r1
 extu.b r1,r2
 shlr8 r1
 mov r1,r0
 shll r0
 mov.w @(r0,r7),r0
 mov.w r0,@r5
 mov r2,r0
 shll r0
 mov.w @(r0,r7),r0
 mov.w r0,@(2,r5)
 dt r3
 bf/s hrow
 add r11,r5
 bra chr
 add #4,r12
full:
 mov.l @r6+,r1
 mov r1,r2
 shlr16 r2
 extu.b r2,r0
 shlr8 r2
 shll r0
 mov.w @(r0,r7),r0
 mov.w r0,@(2,r5)
 mov r2,r0
 shll r0
 mov.w @(r0,r7),r0
 mov.w r0,@r5
 extu.b r1,r0
 shlr8 r1
 extu.b r1,r1
 shll r0
 mov.w @(r0,r7),r0
 mov.w r0,@(6,r5)
 mov r1,r0
 shll r0
 mov.w @(r0,r7),r0
 mov.w r0,@(4,r5)
 dt r3
 bf/s full
 add r11,r5
 bra chr
 add #8,r12
.pool
lineend:
 mov.l @r15+,r2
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
 mov.l #{shown},r1
 mov.l @r1,r0
 tst r0,r0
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
.pool
glyph:
 mov.l r8,@-r15
 mov.l r9,@-r15
 mov.l r10,@-r15
 mov.l r13,@-r15
 mov r4,r0
 add #-1,r0
 shll r0
 mov.l #{gofs},r1
 mov.w @(r0,r1),r0
 extu.w r0,r0
 mov.l #{gs},r1
 add r0,r1
 mov.b @r1+,r0
 extu.b r0,r2
 shll8 r2
 mov.b @r1+,r0
 extu.b r0,r0
 or r0,r2
 shll8 r2
 mov.b @r1+,r0
 extu.b r0,r0
 or r0,r2
 shll8 r2
 shll r2
 mov.l #{rowbuf},r6
 mov #0,r0
 mov.l r0,@r6
 mov.l r0,@(4,r6)
 mov.l r0,@(8,r6)
 mov.l r0,@(12,r6)
 add #16,r6
 mov #23,r3
 mov #0,r5
 mov.l #{rowt},r7
 mov #0,r8
 mov.l #{RB},r8
grow:
 shll r2
 bf same
 mov.b @r1+,r0
 extu.b r0,r0
 cmp/ge r8,r0
 bf ronly
 sub r8,r0
 shll8 r0
 mov r0,r5
 mov.b @r1+,r0
 extu.b r0,r0
 add r5,r0
 add r8,r0
ronly:
 shll2 r0
 mov.l @(r0,r7),r5
same:
 mov.l r5,@r6
 dt r3
 bf/s grow
 add #4,r6
 mov #0,r0
 mov.l r0,@r6
 mov.l r0,@(4,r6)
 mov.l r0,@(8,r6)
 mov.l #{rowbuf},r6
 mov.l #0x55555555,r7
 mov #0,r8
 mov #0,r9
 mov.l @(8,r6),r10
 mov.l @(12,r6),r13
 shlr r10
 and r7,r10
 shlr r13
 and r7,r13
 mov #26,r3
out:
 mov.l @(16,r6),r5
 shlr r5
 and r7,r5
 mov r9,r0
 or r10,r0
 or r13,r0
 mov r0,r1
 shll2 r1
 or r0,r1
 shlr2 r0
 or r0,r1
 or r8,r1
 or r5,r1
 not r10,r0
 and r0,r1
 and r7,r1
 mov.l @(8,r6),r0
 or r1,r0
 mov.l r0,@(8,r6)
 mov r9,r8
 mov r10,r9
 mov r13,r10
 mov r5,r13
 dt r3
 bf/s out
 add #4,r6
 mov.l @r15+,r13
 mov.l @r15+,r10
 mov.l @r15+,r9
 rts
 mov.l @r15+,r8
