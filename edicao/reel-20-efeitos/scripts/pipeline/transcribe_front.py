"""Acha as tomadas em que VOCÊ fala olhando para a câmera e transcreve só elas -> front_chunks.json.
Precisa de facescan.json (rode facescan.py antes). Se o vídeo de referência tocou ao fundo enquanto você gravava,
a voz dele fica de fora: as suas ilhas são as de rosto frontal (|yaw| < 15) e volume alto.
Uso: VIDEO=meu.mp4 python transcribe_front.py   (no venv do faster-whisper, com GPU ou CPU)"""
import json, os, subprocess, numpy as np
from faster_whisper import WhisperModel
D = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get('VIDEO', D + '/video.mp4'); SR = 16000
a = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', SRC, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True).stdout, np.float32)
fs = json.load(open(D + '/facescan.json'))
hop = SR // 100; r = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, 'same')[::hop])
on = r > 0.045; isl = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and (on[j] or on[j:j + 30].any()): j += 1
        isl.append((i / 100 - .08, j / 100 + .08)); i = j
    else: i += 1
def front(s, e):
    f = [x for x in fs if s <= x['t'] <= e]; return sum('yaw' in x and abs(x['yaw']) < 15 for x in f) / max(1, len(f))
NAMES = ("Live cursor, clone row, day dial, predict keys, orbit ring, code body, post wall, letter dive, comment drop, layer explode, "
         "sketch words, blade slice, head stack, rack focus, banknote, impact frame, dolly zoom, press front, paper tear.")
m = WhisperModel('large-v3', device=os.environ.get('WHISPER_DEVICE', 'cuda'), compute_type=os.environ.get('WHISPER_TYPE', 'float16'))
out = []
for s, e in isl:
    pk = r[int(s * 100):int(e * 100)].max()
    if e - s < .3 or front(s, e) < .8 or pk < .14: continue            # perfil ou voz baixa (fundo) -> fora
    seg = a[int((s - .1) * SR):int((e + .15) * SR)]
    _, info = m.transcribe(seg[:SR * 3], beam_size=1)
    lang = 'pt' if info.language == 'pt' and info.language_probability > .5 else 'en'
    segs, _ = m.transcribe(seg, language=lang, word_timestamps=True, initial_prompt=None if lang == 'pt' else NAMES)
    ws = [dict(w=w.word, s=round(w.start + s - .1, 3), e=round(w.end + s - .1, 3), p=round(w.probability, 2)) for sg in segs for w in sg.words]
    out.append(dict(s=round(s, 2), e=round(e, 2), lang=lang, words=ws))
    print(f'{s:7.2f} {e:7.2f} {lang} |', ' '.join(w['w'].strip() for w in ws))
json.dump(out, open(D + '/front_chunks.json', 'w'), indent=0)
