"""Split one recorded part into sentence clips.

Usage: python split_part.py N
Reads recordings/part_N.mp3, writes recordings/part_N_segments.json
(one entry per detected take: start, end, heard text, matched sentence index, score).
Segments that contain several sentences are re-split at quieter gaps.
"""
import sys, json, re, difflib, subprocess
import numpy as np, librosa, soundfile as sf, torch
from transformers import WhisperProcessor, WhisperForConditionalGeneration

part = int(sys.argv[1])
base = "/home/oriado/Files/ukrainian_tts/my_voice"
src = f"{base}/recordings/part_{part}.mp3"
wav24 = f"{base}/recordings/part_{part}_24k.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1", "-ar", "24000", wav24], check=True)
a, sr = sf.read(wav24)
sents = json.load(open(f"{base}/sentences.json", encoding="utf-8"))[(part - 1) * 50: part * 50]

name = "openai/whisper-large-v3-turbo"
proc = WhisperProcessor.from_pretrained(name)
model = WhisperForConditionalGeneration.from_pretrained(name, dtype=torch.float16).to("cuda")
norm = lambda t: " ".join(re.sub(r"[^\w\s']", " ", t.lower().replace("’", "'").replace("ʼ", "'")).split())


def split_on_silence(x, top_db, min_gap):
    iv = librosa.effects.split(x, top_db=top_db, frame_length=1024, hop_length=256)
    out = []
    for s, e in iv:
        if out and (s - out[-1][1]) / sr < min_gap:
            out[-1][1] = e
        else:
            out.append([s, e])
    return [(s, e) for s, e in out if (e - s) / sr > 0.5]


def hear(s, e):
    seg = a[max(0, s - int(0.1 * sr)): min(len(a), e + int(0.15 * sr))]
    a16 = librosa.resample(seg, orig_sr=sr, target_sr=16000)
    feats = proc(a16, sampling_rate=16000, return_tensors="pt").input_features.to("cuda", torch.float16)
    ids = model.generate(feats, language="uk", task="transcribe")
    return proc.batch_decode(ids, skip_special_tokens=True)[0].strip()


def match(heard):
    scores = [difflib.SequenceMatcher(None, norm(heard), norm(x["text"])).ratio() for x in sents]
    k = int(np.argmax(scores))
    return k, scores[k]


def process(s, e, depth=0):
    heard = hear(s, e)
    k, score = match(heard)
    too_long = len(norm(heard)) > 1.4 * len(norm(sents[k]["text"]))
    if too_long and depth < 3:
        x = a[s:e]
        for top_db, gap in ((30, 0.3), (24, 0.25), (18, 0.2), (14, 0.15)):
            subs = split_on_silence(x, top_db, gap)
            if len(subs) > 1:
                res = []
                for ss, ee in subs:
                    res += process(s + ss, s + ee, depth + 1)
                return res
    return [dict(start=s / sr, end=e / sr, heard=heard, idx=k, score=score)]


res = []
for s, e in split_on_silence(a, 38, 0.45):
    res += process(s, e)
json.dump(res, open(f"{base}/recordings/part_{part}_segments.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("сегментів:", len(res))
for r in res:
    print(f"{r['start']:6.1f}-{r['end']:6.1f}s  #{r['idx'] + 1:2d} score={r['score']:.2f} | {r['heard'][:70]}")
