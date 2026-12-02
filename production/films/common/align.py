import json,sys
from pocketsphinx import Decoder
d=Decoder(lm=None)
txt=' '.join(open('script.txt').read().split())
d.set_align_text(txt)
raw=open('vo16.raw','rb').read()
d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
out=[]
for s in d.seg():
    if s.word in('<s>','</s>','<sil>','(NULL)'): continue
    out.append((s.word,s.start_frame/100,(s.end_frame+1)/100))
json.dump(out,open('words.json','w'))
for w in out: print(f"{w[1]:6.2f} {w[2]:6.2f} {w[0]}")
