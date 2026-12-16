"""Cut final clips for one part: keep the LAST good take of every sentence.

Usage: python cut_part.py N   (after split_part.py N)
Writes wavs/me_pN_XX.wav and recordings/part_N_meta.json.
"""
import sys, os, json, glob
import soundfile as sf

part = int(sys.argv[1])
base = "/home/oriado/Files/ukrainian_tts/my_voice"
a, sr = sf.read(f"{base}/recordings/part_{part}_24k.wav")
segs = json.load(open(f"{base}/recordings/part_{part}_segments.json", encoding="utf-8"))
sents = json.load(open(f"{base}/sentences.json", encoding="utf-8"))[(part - 1) * 50: part * 50]

final = {}
for r in segs:
    if r["score"] >= 0.85:
        final[r["idx"]] = (int(r["start"] * sr), int(r["end"] * sr))  # later take overwrites earlier

os.makedirs(f"{base}/wavs", exist_ok=True)
for old in glob.glob(f"{base}/wavs/me_p{part}_*.wav"):
    os.remove(old)
meta = []
for k in sorted(final):
    s, e = final[k]
    seg = a[max(0, s - int(0.12 * sr)): min(len(a), e + int(0.2 * sr))]
    name = f"me_p{part}_{k + 1:02d}.wav"
    sf.write(f"{base}/wavs/{name}", seg, sr)
    meta.append({"audio": name, "text": sents[k]["text"], "text_stressed": sents[k]["text_stressed"],
                 "duration": round(len(seg) / sr, 2)})
json.dump(meta, open(f"{base}/recordings/part_{part}_meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
missing = [i + 1 for i in range(len(sents)) if i not in final]
print("речень нарізано:", len(meta), "з", len(sents), "| пропущені:", missing,
      "| хвилин:", round(sum(m["duration"] for m in meta) / 60, 2))
