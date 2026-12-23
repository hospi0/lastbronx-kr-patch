import sys
_s=open(r'C:/claude/project/terra-kr-patch/tools/sh2_disasm.py',encoding='utf-8').read().split("if __name__")[0]; g={}; exec(_s,g)
d=open(sys.argv[1],'rb').read(); B=int(sys.argv[2],16)
for x in sys.argv[3:]:
    a,n=x.split(':'); a=int(a,16)
    for p,w,t in g['disasm_sh2'](d[a-B:a-B+int(n)*2],a,int(n)): print('%08X %04X %s'%(p,w,t))
    print('----')
