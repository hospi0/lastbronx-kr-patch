import sys,os,time,wave,numpy as np;sys.stdout.reconfigure(encoding='utf-8')
t=time.time()
from faster_whisper import WhisperModel
try: m=WhisperModel('large-v3',device='cuda',compute_type='float16'); print('GPU')
except Exception as e: print(repr(e)[:80]); m=WhisperModel('small',device='cpu',compute_type='int8')
os.makedirs('work/wav',exist_ok=True)
for f in('d1/MAIN/SR_BOKL','d1/MAIN/SR_BOSE1','d1/MAIN/Y_01','d2/V_JO/J_23','d2/V_NA/N_94'):
    p='work/'+f+'.BIN'
    a=np.frombuffer(open(p,'rb').read(),'>i2').astype(np.float32)/32768
    for r in(22050,16000,11025):
        n=int(len(a)*16000/r); b=np.interp(np.arange(n)*r/16000,np.arange(len(a)),a).astype(np.float32)
        s,i=m.transcribe(b[:16000*40],language='ja',beam_size=2,condition_on_previous_text=False); s=list(s)
        print(os.path.basename(f),r,'%.1f초'%(len(a)/r),'확신 %.2f'%(np.mean([x.avg_logprob for x in s]) if s else 0),''.join(x.text for x in s)[:150])
    w=wave.open('work/wav/%s.wav'%os.path.basename(f),'wb'); w.setparams((1,2,22050,0,'NONE','')); w.writeframes(np.frombuffer(open(p,'rb').read(),'>i2').astype('<i2').tobytes()); w.close()
    if time.time()-t>75: print('시간'); break
