"""Synthesised music bed (pad + soft plucks), ducked under the voice, loudnorm -14.
usage: music.py in.mp4 out.mp4 [seed]   (video copied, audio remixed)"""
import sys, subprocess, numpy as np, soundfile as sf, tempfile, os
src, dst = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
SR = 48000; tmp = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '2', '-ar', str(SR), f'{tmp}/v.wav'], check=True)
voice, _ = sf.read(f'{tmp}/v.wav'); n = len(voice); t = np.arange(n) / SR
rng = np.random.default_rng(seed)
prog = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 196.0, 246.94]]
bar = 8.0; pad = np.zeros(n)
for i, ch in enumerate(prog * int(t[-1] / bar / 4 + 2)):
    a, b = int(i * bar * SR), int((i + 1) * bar * SR)
    if a >= n: break
    b = min(b, n); tt = t[a:b] - t[a]
    env = np.minimum(1, tt / 2) * np.minimum(1, (bar - tt) / 2)
    for f in ch:
        pad[a:b] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.003 * tt)) / 3
    for k in range(4):
        st = a + int((k * 2 + rng.random() * 0.3) * SR)
        if st >= n: break
        L = min(int(1.5 * SR), n - st); tp = np.arange(L) / SR; f = ch[rng.integers(3)] * 2
        pad[st:st + L] += 0.35 * np.exp(-tp * 3) * np.sin(2 * np.pi * f * tp)
pad /= np.abs(pad).max() + 1e-9
env = np.abs(voice).mean(axis=1); k = int(0.25 * SR)
env = np.convolve(env, np.ones(k) / k, mode='same')
duck = np.where(env > 0.01, 0.12, 0.30)
duck = np.convolve(duck, np.ones(k) / k, mode='same')
mix = voice + (pad * duck)[:, None] * 0.6
sf.write(f'{tmp}/m.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', f'{tmp}/m.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', dst], check=True)
print('music ok')
