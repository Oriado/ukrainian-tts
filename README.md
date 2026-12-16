# Українська F5-TTS: 6 голосів, наголоси, числа й дати

**English summary.** Ukrainian text-to-speech built by fine-tuning F5-TTS v1 Base on 5 voices from
[Yehor/opentts-uk](https://huggingface.co/datasets/Yehor/opentts-uk) plus the author's own voice (~40 h, text with stress marks).
Includes a Ukrainian text normalizer (numbers, dates, time, units, abbreviations), automatic stress placement,
an automatic benchmark (Whisper CER/WER, RTF, VRAM) against Piper, StyleTTS2, original F5-TTS and Higgs Audio v3,
and a Gradio demo on Hugging Face.

- 🤗 Модель: [Oriado08/ukrainian-f5-tts-multi](https://huggingface.co/Oriado08/ukrainian-f5-tts-multi)
- 🎙️ Демо: [Oriado08/ukrainian-tts-demo](https://huggingface.co/spaces/Oriado08/ukrainian-tts-demo)

---

## Що зроблено

1. **Препроцесинг тексту** (`preprocess.py`, `dictionaries.py`): дати, час, числа, дроби, відсотки, порядкові,
   одиниці (ГБ, кг, грн), абревіатури (ООН, ЗСУ), англійські слова (ChatGPT, Wi-Fi) → слова.
2. **Донавчання F5-TTS**: базова F5-TTS → голос Лади (10,6 год) → **6 голосів з наголосами** (~40 год, 6 епох, 27 378 кроків, Google Colab T4).
3. **Наголоси**: навчання на тексті з наголосами + автоматичне розставлення бібліотекою `ukrainian-word-stress`.
4. **Бенчмарк**: 41 речення у 8 групах, 14 систем, автоматична оцінка через Whisper.
5. **Hugging Face**: модель із карткою + демо на Gradio (ZeroGPU).

## Як це працює

Модель отримує **зразок голосу** (3–10 с) з його текстом і **новий текст**. Зразок перетворюється на мел-спектрограму
(«фото звуку»), а трансформер F5-TTS за 32 кроки перетворює шум на мел-спектрограму нового мовлення тим самим голосом.
Вокодер Vocos перетворює її на звук. Голоси окремо в моделі не зберігаються — голос задається зразком,
тому модель вміє й клонувати нові голоси.

## Результати

CER / WER — % помилок у буквах / словах (Whisper large-v3-turbo); RTF — час генерації ÷ тривалість аудіо
(RTX 4050 Laptop 6 GB; Higgs — на CPU, бо не вміщується у 6 GB).

| Модель | CER % | WER % | RTF |
|---|---|---|---|
| Higgs Audio v3 4B (Q8, audio.cpp, CPU) | 1,76 | 6,54 | 3,24 |
| **F5 multi — Тетяна** | **2,58** | 9,85 | 0,40 |
| **F5 multi — Микита** | **3,55** | 11,14 | 0,48 |
| **F5 multi — Лада** | **4,40** | 14,04 | 0,38 |
| **F5 multi — голос автора** | **4,45** | 14,54 | 0,44 |
| **F5 multi — Катерина** | **4,93** | 11,58 | 0,43 |
| **F5 multi — Олекса** | **4,98** | 11,83 | 0,43 |
| Piper Микита | 5,05 | 19,60 | 0,16 |
| F5 Лада (одноголоса) | 7,35 | 20,24 | 0,39 |
| F5 Микита (одноголоса) | 7,47 | 21,57 | 0,49 |
| Piper Лада | 15,59 | 36,32 | 0,02 |
| StyleTTS2 | 21,80 | 26,86 | 0,04 |
| F5 Лада **без препроцесингу** | 23,20 | 41,42 | 0,42 |
| F5-TTS оригінальна (англ./кит.) | 141,32 | 187,77 | 0,39 |

- Донавчання на 6 голосах майже вдвічі зменшило помилки: Лада 7,35 % → 4,40 %, Микита 7,47 % → 3,55 %.
- Препроцесинг: на **числах** CER 56,8 % → 1,5–2 %; тут модель точніша навіть за Higgs (6,3 %).
- Higgs найточніший загалом, але ~14× більший, ~8× повільніший і не вміщується у 6 GB відеопам'яті.
- Пам'ять відеокарти: F5 2,28 GB, StyleTTS2 1,09 GB, Piper — CPU.

Детально по групах: [`bench_out/by_group.csv`](bench_out/by_group.csv). Приклади аудіо: [`examples/`](examples/)
(речення 15 «Зустріч перенесли на 15.11.2026 о 14:30.» і 16 «Квиток коштує 249,50 грн, а знижка становить 15%.»).

## Структура репозиторію

| Файл / папка | Що це |
|---|---|
| `preprocess.py`, `dictionaries.py` | препроцесинг: функція `normalize(text)` |
| `tts.py` | клас `UkrainianTTS`: препроцесинг → наголоси → синтез |
| `f5tts_train_multi.ipynb` | навчання багатоголосої моделі в Google Colab |
| `benchmark.ipynb` | синтез 41 речення всіма моделями |
| `evaluate.ipynb` | оцінка через Whisper (CER/WER), підсумкові таблиці |
| `vram.ipynb` | пам'ять відеокарти кожної моделі |
| `eda.ipynb` | аналіз даних навчання (години, темп, частота літер) |
| `test_sentences.txt` | 41 тестове речення у 8 групах |
| `bench_out/` | результати бенчмарку (CSV) |
| `refs/` | зразки 5 голосів + тексти з наголосами |
| `scripts/` | підготовка даних: конвертація аудіо, метадані, нарізка власних записів |
| `examples/` | приклади згенерованого аудіо |

## Запуск

```bash
pip install f5-tts==1.1.22 ukrainian-word-stress==1.1.1 num2words soundfile
```

```python
from huggingface_hub import snapshot_download
import sys, soundfile as sf

folder = snapshot_download("Oriado08/ukrainian-f5-tts-multi")
sys.path.insert(0, folder)
from tts import UkrainianTTS

tts = UkrainianTTS(folder)
wav, sr = tts.say("Зустріч перенесли на 25 грудня, о 15:30.", voice="mykyta")
sf.write("out.wav", wav, sr)
```

Голоси: `lada`, `mykyta`, `tetiana`, `oleksa`, `kateryna`, або власний зразок: `tts.say(text, ref_file=..., ref_text=...)`.

## Обмеження

- Наголоси в омографах (за́мок / замо́к) ставляться без урахування змісту.
- Скоромовки та літера ґ (0,05 % тексту даних) — гірше, ніж у моделей на фонемах.
- Whisper не оцінює наголоси й інтонацію і сам інколи помиляється (пише «14.30» цифрами).
- Клонування з шумних або стиснутих записів (голосові з месенджерів) звучить гірше.

## Дані, ліцензія, етика

- Дані: [Yehor/opentts-uk](https://huggingface.co/datasets/Yehor/opentts-uk) (Yehor Smoliakov) + власні записи автора.
  Власні записи і зразок голосу автора не публікуються.
- Модель — CC BY-NC 4.0 (некомерційно), як і базова F5-TTS та датасет.
- Не клонуйте чужий голос без згоди людини.
