"""Records Ajzz's lines with AI4Bharat Indic Parler-TTS (Apache-2.0).
Needs: torch, transformers, parler_tts, numpy, soundfile, lameenc.
  python tools/record_voice.py . all [hindi_voice] [marathi_voice]   -> every line into sons/ajzz/*.mp3 + liste.json
Hindi lines use a Hindi speaker, Marathi lines a Marathi speaker. The description steers the delivery."""
import json, re, sys, time
from pathlib import Path
import numpy as np, soundfile as sf, torch, lameenc
from transformers import AutoTokenizer
from parler_tts import ParlerTTSForConditionalGeneration

root, mode = Path(sys.argv[1]), sys.argv[2]
torch.manual_seed(7)
MID = 'ai4bharat/indic-parler-tts'
model = ParlerTTSForConditionalGeneration.from_pretrained(MID)
tok = AutoTokenizer.from_pretrained(MID)
dtok = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
SR = model.config.sampling_rate

STYLE = ("speaks in a warm, friendly, small-town Vidarbha style, casual and playful, "
         "with an energetic and expressive delivery at a moderately fast pace. "
         "The recording is close-sounding and very clear, with no background noise.")
ONLY = set(sys.argv[3].split(',')) if mode == 'only' else None      # python tools/record_voice.py . only remise_1,frole_2 : just those lines
shift = 1 if ONLY else 0
HI = sys.argv[3 + shift] if len(sys.argv) > 3 + shift else 'Rohit'
MR = sys.argv[4 + shift] if len(sys.argv) > 4 + shift else 'Sanjay'
MARATHI = re.compile(r'ळ|आहे|चालव|काय|लागली|वाचलो|करूया|इथे|कुठे|नाही|जत्रा|लवकर|तुझी|घेतोस|पुढच्या|समजला|आणि|पाऊस|बावा|हलकासा|झालं|चिवडा|घाबरले|हे बघ|वादळ|लय |ऑफिसची|मैदानाला|सारखी')

def dire(texte, voix):
    d = dtok(f'{voix} {STYLE}', return_tensors='pt'); p = tok(texte, return_tensors='pt')
    with torch.inference_mode():
        a = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
    a = a.cpu().numpy().squeeze().astype(np.float32)
    nz = np.nonzero(np.abs(a) > 0.01)[0]                    # trim leading / trailing silence
    if len(nz): a = a[max(0, nz[0] - int(0.05 * SR)): nz[-1] + int(0.15 * SR)]
    return a / max(1e-6, np.abs(a).max()) * 0.92

def mp3(a, path):
    e = lameenc.Encoder(); e.set_bit_rate(96); e.set_in_sample_rate(SR); e.set_channels(1); e.set_quality(2)
    path.write_bytes(e.encode((a * 32767).astype(np.int16).tobytes()) + e.flush())

src = (root / 'src' / 'ajzz.js').read_text(encoding='utf-8')
body = src[src.index('export const AJZZ = {'):src.index('\n};')]
lignes, cat = [], None
for row in body.splitlines():
    m = re.match(r'\s+(\w+): \[', row)
    if m: cat, n = m.group(1), 0; continue
    m = re.search(r'h: "([^"]+)"', row)
    if m and cat: n += 1; lignes.append((cat, n, m.group(1)))

if mode == 'test':
    out = root.parent / 'ajzz-tts' / 'tests'; out.mkdir(exist_ok=True)
    for cat, n, h in [l for l in lignes if (l[0], l[1]) in {('debut', 1), ('choc_fort', 1), ('debut', 3)}]:
        voix = MR if MARATHI.search(h) else HI
        t0 = time.time(); a = dire(h, voix); mp3(a, out / f'{cat}_{n}_{voix}.mp3')
        print(f'{cat}_{n} {voix} {len(a)/SR:.1f}s audio in {time.time()-t0:.0f}s', flush=True)
else:
    out = root / 'sons' / 'ajzz'; out.mkdir(parents=True, exist_ok=True); done = []
    if ONLY:
        old = out / 'liste.json'; done = json.loads(old.read_text(encoding='utf-8')) if old.exists() else []
    for cat, n, h in lignes:
        if ONLY and f'{cat}_{n}' not in ONLY: continue
        voix = MR if MARATHI.search(h) else HI
        t0 = time.time(); a = dire(h, voix); f = f'{cat}_{n}.mp3'; mp3(a, out / f)
        if f not in done: done.append(f)
        (out / 'liste.json').write_text(json.dumps(done, indent=1), encoding='utf-8')
        print(f'{f} {voix} {len(a)/SR:.1f}s in {time.time()-t0:.0f}s', flush=True)
    (out / 'liste.json').write_text(json.dumps(done, indent=1), encoding='utf-8')
    print('ALL DONE', len(done), flush=True)
