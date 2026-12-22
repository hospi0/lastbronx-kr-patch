import sys,json;sys.stdout.reconfigure(encoding='utf-8')
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cuda',compute_type='float16'); R={}
import wave,numpy as np,os
def W(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768; return a
for n in 'OP EDJO EDKU EDLI EDNA EDRE EDTO EDYO EDYU EDZA'.split():
    for vad in(True,False):
        s,_=m.transcribe(W('work/mv/%s.wav'%n if not vad else 'work/mv/%s_v.wav'%n),language='ja',beam_size=5,vad_filter=False,condition_on_previous_text=False,word_timestamps=True)
        L=[(round(x.start,2),round(x.end,2),x.text,round(x.avg_logprob,2),round(x.no_speech_prob,2)) for x in s]; R[n,vad]=L; print('==',n,'분리' if vad else '전체'); [print(' ',*x) for x in L]
