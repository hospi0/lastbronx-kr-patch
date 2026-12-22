import os,glob,re,struct,hashlib,collections,sys
sys.stdout.reconfigure(encoding='utf-8')
print('[음성 폴더]'); 
for v in sorted(glob.glob('d2/V_*')):
    f=sorted(glob.glob(v+'/*')); print(v,len(f),sum(map(os.path.getsize,f)),[os.path.basename(x) for x in f[:4]],open(f[0],'rb').read(24).hex())
for f in('d1/MAIN/SR_BOKL.BIN','d1/MAIN/Y_01.BIN','d1/MAIN/N_123.BIN','d1/MAIN/JOE.SND','d1/MAIN/SCR_MNU.BIN','d1/MAIN/SCR_OPT.BIN','d2/05MAIN/PMENU.BIN','d2/05MAIN/DUMP.BIN','d2/05MAIN/SENSEI.BIN','d2/05MAIN/SPCHARA.BIN','d2/05MAIN/SELBG3.BIN','d2/05MAIN/LOWRAM.BIN','d2/05MAIN/SIMM.BIN','d2/05MAIN/INTRO.BIN'):
    d=open(f,'rb').read(); print(f,len(d),d[:48].hex())
print('[동영상]')
for f in sorted(glob.glob('d1/MOVIE/*.AVI')):
    d=open(f,'rb').read(400); i=d.find(b'vids'); j=d.find(b'strf',i); print(f,d[:4],struct.unpack_from('<I',d,32)[0],'us', struct.unpack_from('<I',d,48)[0],'장',struct.unpack_from('<2I',d,64),d[i:i+8],d[j+24:j+28] if j>0 else '')
h={os.path.basename(f):hashlib.md5(open(f,'rb').read()).digest() for f in glob.glob('d1/MAIN/*')}
g={os.path.basename(f):hashlib.md5(open(f,'rb').read()).digest() for f in glob.glob('d2/05MAIN/*')}
print('디스크1 MAIN',len(h),'· 디스크2 와 같음',sum(g.get(k)==v for k,v in h.items()),'· 다름',[k for k in h if g.get(k)!=h[k]]); print('디스크2 전용',len([k for k in g if k not in h]))
S=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){3,}')
print('[시프트JIS 후보]'); c=collections.Counter(); ex={}
for f in glob.glob('d1/**/*',recursive=True)+glob.glob('d2/*')+glob.glob('d2/05MAIN/*'):
    if not os.path.isfile(f) or f.endswith(('.AVI','.SND')): continue
    for m in S.finditer(open(f,'rb').read()):
        try: t=m[0].decode('cp932')
        except: continue
        if sum('\u3040'<=x<='\u30ff' for x in t)*2>=len(t): c[f]+=1; ex.setdefault(f,[]).append(t[:30])
for f,n in c.most_common(12): print(f,n,ex[f][:6])
for f in('d1/LB.EXE','d2/01EXEC.EXE'):
    d=open(f,'rb').read(); a=[m[0].decode() for m in re.finditer(rb'[ -~]{6,}',d) if re.search(rb'[A-Za-z]{4}',m[0])]; print(f,len(a),a[:70])
