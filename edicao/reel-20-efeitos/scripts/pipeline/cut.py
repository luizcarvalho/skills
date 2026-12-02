"""Cut Luiz's own frontal takes (his voice, looking at camera) into base.mp4 + vo.wav + edit.json.
The background in video.mp4 also carries the reference reel's voice; those islands are never used (see facescan.json / front_chunks.json)."""
import json, subprocess, numpy as np, soundfile as sf, os
D = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get('VIDEO', D + '/video.mp4')
SEGS = [tuple(x) for x in json.load(open(D + '/segs.json'))]   # [[inicio, fim], ...] em segundos no vídeo bruto, uma tomada por nome
FIX = {'red': 'Head', 'case': 'keys', 'font': 'front', 'rings': 'ring'}   # erros de transcrição comuns -> nome certo
FPS = 30
ch = json.load(open(D + '/front_chunks.json'))
hop = 160; a16 = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', SRC, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
a16 = np.frombuffer(a16, np.float32)
parts, words, t_out = [], [], 0.0
for i, (s, e) in enumerate(SEGS):
    n = int(round((e - s) * FPS)); e = s + n / FPS
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f'{s:.3f}', '-i', SRC, '-t', f'{n / FPS:.4f}',
                    '-vf', f'fps={FPS},scale=1080:1920,setsar=1', '-frames:v', str(n), '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', f'{D}/seg{i}.mp4'], check=True)
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f'{s:.3f}', '-i', SRC, '-t', f'{n / FPS:.4f}', '-vn', '-ac', '1',
                          '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy(); a = np.pad(a, (0, max(0, int(n / FPS * 48000) - len(a))))[:int(n / FPS * 48000)]
    f = int(0.008 * 48000); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    parts.append(a)
    # energy onset of his voice in this take: whisper word starts run ~0.1 s early, so anchor the first word on it
    seg16 = a16[int(s * 16000):int(e * 16000)]; r = np.sqrt(np.convolve(seg16 ** 2, np.ones(hop) / hop, 'same')[::hop])
    onset = s + np.argmax(r > 0.045) * 0.01
    ws = [w for c in ch for w in c['words'] if s - 0.2 <= w['s'] and w['e'] <= e + 0.2]
    dt = onset - ws[0]['s'] if ws else 0
    for w in ws:
        t = w['w'].strip(' ,.'); t = FIX.get(t.lower(), t)
        words.append({'w': t, 's': round(w['s'] + dt - s + t_out, 3), 'e': round(min(w['e'] + dt, e) - s + t_out, 3), 'seg': i})
    t_out += n / FPS
for q in range(len(words) - 1):   # whisper splits the spoken keyword "EDIT" into "e edite"
    if words[q]['w'].lower() == 'e' and words[q + 1]['w'].lower().startswith('edit'):
        words[q + 1] = dict(words[q + 1], w='EDIT', s=words[q]['s']); words[q] = None
words = [w for w in words if w]
open(f'{D}/list.txt', 'w').write(''.join(f"file 'seg{i}.mp4'\n" for i in range(len(SEGS))))
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{D}/list.txt', '-c', 'copy', f'{D}/base.mp4'], check=True)
sf.write(f'{D}/vo.wav', np.concatenate(parts), 48000)
cuts = np.cumsum([0] + [int(round((e - s) * FPS)) for s, e in SEGS]).tolist()
json.dump({'words': words, 'cut_frames': cuts, 'dur': t_out, 'segs': SEGS}, open(f'{D}/edit.json', 'w'), indent=1)
print(round(t_out, 2), cuts); print(' '.join(f"{w['w']}@{w['s']:.2f}" for w in words))
