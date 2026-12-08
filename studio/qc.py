"""Voice QC with faster-whisper (never run alongside SD). usage: qc.py spec.json -> prints flagged beats, writes <workdir>/qc.json"""
import sys, json, re, os, subprocess, numpy as np
from faster_whisper import WhisperModel
spec = json.load(open(sys.argv[1])); WD = spec['workdir']
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2)
norm = lambda s: re.sub(r'[^ء-ۿ]', '', re.sub(r'[ً-ٰٟ]', '', s)).replace('ھ', 'ہ').replace('ي', 'ی').replace('ك', 'ک')
out = {}
for i, b in enumerate(spec['beats']):
    f = f'{WD}/v/{i:03d}.wav'
    if not b.get('ur') or not os.path.exists(f): continue
    a = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    segs, _ = m.transcribe(np.frombuffer(a, np.float32), language='ur', beam_size=1)
    h = ''.join(s.text for s in segs); r = len(norm(h)) / max(1, len(norm(b['ur'])))
    out[i] = {'r': round(r, 2), 'h': h, 'src': b['ur']}
    if not 0.85 <= r <= 1.15: print('CHECK', i, round(r, 2), '\n  SRC:', b['ur'], '\n  HYP:', h, flush=True)
json.dump(out, open(f'{WD}/qc.json', 'w'), ensure_ascii=False, indent=0); print('QC done', len(out))
