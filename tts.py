"""Ukrainian multi-speaker F5-TTS: text preprocessing + stress marks + synthesis.

Usage:
    from tts import UkrainianTTS
    tts = UkrainianTTS(".")                      # folder with model.safetensors, vocab.txt, refs/
    wav, sr = tts.say("Зустріч 25 грудня о 15:30.", voice="mykyta")
"""
import json
import os

from f5_tts.api import F5TTS
from f5_tts.infer.utils_infer import preprocess_ref_audio_text
from ukrainian_word_stress import Stressifier
import soundfile as sf

from preprocess import normalize

VOWELS = "аеєиіїоуюя"
STRESS = "́"


class UkrainianTTS:
    def __init__(self, folder=".", device="cuda"):
        self.folder = folder
        self.refs = json.load(open(os.path.join(folder, "refs/refs.json"), encoding="utf-8"))
        self.model = F5TTS(model="F5TTS_v1_Base",
                           ckpt_file=os.path.join(folder, "model.safetensors"),
                           vocab_file=os.path.join(folder, "vocab.txt"),
                           device=device)
        self.stressifier = Stressifier()

    def add_stress(self, text):
        words = []
        t = self.stressifier(text).replace("\u00b4", STRESS)   # деякі версії ставлять ´ замість ◌́
        for w in t.split(" "):
            vowels = sum(1 for ch in w.lower() if ch in VOWELS)
            if vowels <= 1 or w.count(STRESS) > 1:
                w = w.replace(STRESS, "")
            words.append(w)
        return " ".join(words)

    def say(self, text, voice="lada", ref_file=None, ref_text=None, seed=42):
        if ref_file is None:
            ref_file = os.path.join(self.folder, self.refs[voice]["file"])
            ref_text = self.refs[voice]["text_stressed"]
        else:
            ref_text = self.add_stress(normalize(ref_text))
        gen_text = self.add_stress(normalize(text))
        fix = None
        if len(gen_text) < 20:
            ref_path, _ = preprocess_ref_audio_text(ref_file, ref_text, show_info=lambda *a: None)
            fix = sf.info(ref_path).duration + 2.2
        wav, sr, _ = self.model.infer(ref_file=ref_file, ref_text=ref_text, gen_text=gen_text,
                                      nfe_step=32, seed=seed, fix_duration=fix, show_info=lambda *a: None)
        return wav, sr
