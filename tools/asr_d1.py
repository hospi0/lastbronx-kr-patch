# 디스크 1 음성(11025 Hz, 16비트 BE) 전부 받아쓰기 → work/voice_d1.tsv
import sys,os,glob,numpy as np;sys.stdout.reconfigure(encoding='utf-8')
from faster_whisper import WhisperModel
m=WhisperModel('large-v3',device='cuda',compute_type='float16'); o=open('work/voice_d1.tsv','w',encoding='utf-8')
F=sorted(f for f in glob.glob('work/d1/MAIN/*.BIN') if os.path.basename(f).startswith('SR_') or os.path.basename(f)[1]=='_')
for f in F:
    a=np.frombuffer(open(f,'rb').read(),'>i2').astype(np.float32)/32768; n=int(len(a)*16000/11025); b=np.interp(np.arange(n)*11025/16000,np.arange(len(a)),a).astype(np.float32); b=np.concatenate([np.zeros(4000,np.float32),b,np.zeros(4000,np.float32)])
    s,_=m.transcribe(b,language='ja',beam_size=5,condition_on_previous_text=False,word_timestamps=True,initial_prompt='格闘ゲーム「ラストブロンクス」の台詞。ヨーコ、リサ、ユサク、ジョー、クロサワ、ナギ、トミー、レッドアイ、ザイモク。')
    for x in s: o.write('%s\t%.2f\t%.2f\t%.2f\t%.2f\t%s\n'%(os.path.basename(f),len(a)/11025,max(0,x.start-.25),max(0,x.end-.25),x.avg_logprob,x.text.strip()))
    o.flush()
