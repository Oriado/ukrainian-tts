import json

SPEAKER = "mykyta"
CSV = "/home/oriado/F5-TTS/data/uk_" + SPEAKER + "_pinyin/metadata.csv"
JSONL = "/home/oriado/Files/ukrainian_tts/data/raw/" + SPEAKER + "/train.jsonl"

with open(JSONL, encoding="utf-8") as jsonl_file, open(CSV, "w", encoding="utf-8") as csv_file:
    for line in jsonl_file:
        item = json.loads(line)
        wav_name = item["audio"].replace(".ogg", ".wav")
        texts = item["text"].lower()
        csv_file.write(wav_name + "|" + texts + "\n")
