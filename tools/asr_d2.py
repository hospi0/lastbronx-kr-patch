# 디스크 2 음성(V_* · 05MAIN 등장 대사) 전부 받아쓰기, 힌트 있음/없음 두 번 → work/voice_d2.jsonl
import sys,os,glob,json,numpy as np;sys.stdout.reconfigure(encoding='utf-8')
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cuda',compute_type='float16')
F=sorted(glob.glob('work/d2/V_*/*.BIN'))+[f for f in sorted(glob.glob('work/d1/MAIN/*.BIN')) if os.path.basename(f)[1]=='_' or os.path.basename(f).startswith('SR_')]
P='格闘ゲーム「ラストブロンクス」のラスブロ教室。ヨーコ、リサ、ユサク、ジョー、クロサワ、ナギ、トミー、レッドアイ、ザイモク。攻撃、防御、固有技、ダウン攻撃、起きあがり、投げ、アタックキャンセル、潜り込み、空中コンボ、Pボタン、Kボタン、Gボタン。'
o=open('work/voice_d2.jsonl','w',encoding='utf-8')
for f in F:
    a=np.frombuffer(open(f,'rb').read(),'>i2').astype(np.float32)/32768; k=11025/16000; n=int(len(a)/k)
    b=np.interp(np.arange(n)*k,np.arange(len(a)),a).astype(np.float32); b*=.9/max(1e-3,abs(b).max()); b=np.concatenate([np.zeros(8000,np.float32),b,np.zeros(8000,np.float32)]); r={'f':os.path.basename(f)[:-4],'len':round(len(a)/11025,2)}
    for key,hint in(('h',P),('n',None)):
        s,_=m.transcribe(b,language='ja',beam_size=5,condition_on_previous_text=False,word_timestamps=True,initial_prompt=hint)
        r[key]=[(round(max(0,x.start-.5),2),round(max(0,x.end-.5),2),round(x.avg_logprob,2),x.text.strip(),[(round(w.start-.5,2),w.word) for w in x.words]) for x in s]
    o.write(json.dumps(r,ensure_ascii=False)+'\n'); o.flush()
print('끝',len(F))
