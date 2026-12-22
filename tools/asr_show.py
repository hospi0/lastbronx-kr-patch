import json,sys;sys.stdout.reconfigure(encoding='utf-8')
pre=sys.argv[1]; R=[json.loads(l) for l in open('work/voice_d2.jsonl',encoding='utf-8')]
key=lambda r:(int(''.join(c for c in r['f'].split('_')[1] if c.isdigit()) or 0))
for r in sorted([r for r in R if r['f'].startswith(pre+'_')],key=key):
    seg=[(s[0],s[3]) for s in r['h']]; h=' '.join(('[%.1f]'%t if i else '')+x for i,(t,x) in enumerate(seg)); k=''.join(s[3] for s in r['n']); import re
    n=lambda s:re.sub(r'[\s。、?？!！\[\]\.0-9]','',s); import difflib
    d=difflib.SequenceMatcher(None,n(h),n(k)).ratio(); print(r['f'].split('_')[1],r['len'],h,('‖'+k) if d<.8 else '')
