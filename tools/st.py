import sys,os,pickle;sys.path.insert(0,'tools')
import rzip,dump_state as D
def load(p):
    s=rzip.unpack(p)[0]; H=D.find_vars(s); used=set(); R={}
    for w,t,sw in D.WANT:
        for k,(i,n,o,z) in enumerate(H):
            if n==w and k not in used: used.add(k); b=s[o:o+z]; R[t]=D.swap16(b) if sw else b; break
    R['H']=H; R['snap']=s; return R
