# 엉뚱하게 나온 짧은 대사 다시: 힌트 문장 없이, 앞뒤 무음·속도·모델을 바꿔 여러 번
import sys,numpy as np;sys.stdout.reconfigure(encoding='utf-8')
from faster_whisper import WhisperModel
L='SR_BOKW1 SR_BOKW3 SR_BOSE1 SR_BOSE2 SR_BOSL1 SR_BOSL2 SR_BOSW1 SR_BOSW2 SR_HAMW1 SR_HAMW2 SR_HAMW3 SR_HAML SR_KANL1 SR_KONL SR_KONW2 SR_KONW3 SR_NUNW2 SR_SAIW1 SR_SAIW3 SR_SSKW1 SR_TONL SR_TONW1 SR_TONW3 J_03 Y_01 Z_01'.split()
for name in('large-v3','kotoba-tech/kotoba-whisper-v2.0-faster'):
    m=WhisperModel(name,device='cuda',compute_type='float16')
    for f in L:
        a=np.frombuffer(open('work/d1/MAIN/%s.BIN'%f,'rb').read(),'>i2').astype(np.float32)/32768; r=[]
        for sp in(1.0,.85):
            k=11025*sp/16000; n=int(len(a)/k); b=np.interp(np.arange(n)*k,np.arange(len(a)),a).astype(np.float32); b/=max(1e-3,abs(b).max()); b=np.concatenate([np.zeros(8000,np.float32),b*.9,np.zeros(8000,np.float32)])
            s,_=m.transcribe(b,language='ja',beam_size=5,condition_on_previous_text=False,temperature=0); r.append(' '.join(x.text.strip()+'(%.1f)'%x.avg_logprob for x in s))
        print(f,name[:6],' | '.join(r),flush=True)
