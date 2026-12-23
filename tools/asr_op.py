# 오프닝 노래 받아쓰기: 목소리 분리본·전체본 × 언어·모델 여러 번 → work/mv/op_asr.txt
import sys,os,subprocess,json,numpy as np; sys.stdout.reconfigure(encoding='utf-8')
from faster_whisper import WhisperModel
import glob
FF=glob.glob('C:/claude/utils/ffmpeg*/**/ffmpeg.exe',recursive=True)[0]
def W(p): return np.frombuffer(subprocess.run([FF,'-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
A={k:W(p) for k,p in(('분리','work/mv/OP_v.wav'),('전체','work/mv/OP.wav'))}
out=open('work/mv/op_asr.txt','w',encoding='utf-8')
for name in('large-v3','large-v2','kotoba-tech/kotoba-whisper-v2.0-faster'):
    m=WhisperModel(name,device='cuda',compute_type='float16')
    for k,a in A.items():
        for lang in(('ja','en') if name.startswith('large') else('ja',)):
            for t in(0.0,0.4):
                s,_=m.transcribe(a,language=lang,beam_size=5,temperature=t,vad_filter=False,condition_on_previous_text=False,word_timestamps=True)
                print('==',name,k,lang,t,file=out,flush=True)
                for x in s: print(f'{x.start:.2f}\t{x.end:.2f}\t{x.text}\t{x.avg_logprob:.2f}\t{x.no_speech_prob:.2f}',file=out,flush=True)
    del m
print('끝',file=out)
