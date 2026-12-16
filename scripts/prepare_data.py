import json
import subprocess

SPEAKER = "mykyta"
OGG_DIR = "/home/oriado/Files/ukrainian_tts/data/raw/" + SPEAKER + "/" + SPEAKER + "/"
WAV_DIR = "/home/oriado/F5-TTS/data/uk_" + SPEAKER + "_pinyin/wavs/"


with open("/home/oriado/Files/ukrainian_tts/data/raw/" + SPEAKER + "/train.jsonl", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        print(item["audio"], item["text"])
        ogg_path = OGG_DIR + item["audio"]
        wav_path = WAV_DIR + item["audio"].replace(".ogg", ".wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ogg_path, "-ar", "24000", wav_path])
        
