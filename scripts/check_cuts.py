import sys, json, re, torch, librosa, jiwer
from transformers import WhisperProcessor, WhisperForConditionalGeneration
part=int(sys.argv[1]); base="/home/oriado/Files/ukrainian_tts/my_voice"
meta=json.load(open(f"{base}/recordings/part_{part}_meta.json",encoding="utf-8"))
n="openai/whisper-large-v3-turbo"; p=WhisperProcessor.from_pretrained(n); m=WhisperForConditionalGeneration.from_pretrained(n,dtype=torch.float16).to("cuda")
norm=lambda t:" ".join(re.sub(r"[^\w\s']"," ",t.lower().replace("’","'")).split())
bad=0
for r in meta:
    a,_=librosa.load(f"{base}/wavs/{r['audio']}",sr=16000)
    h=p.batch_decode(m.generate(p(a,sampling_rate=16000,return_tensors="pt").input_features.to("cuda",torch.float16),language="uk",task="transcribe"),skip_special_tokens=True)[0]
    c=jiwer.cer(norm(r["text"]),norm(h)); r["check_cer"]=round(c,3)
    if c>0.1: bad+=1; print(f"{r['audio']}: CER {c:.2f} | {r['text']} || {h.strip()}")
json.dump(meta,open(f"{base}/recordings/part_{part}_meta.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("перевірено", len(meta), "| з CER>10%:", bad)
