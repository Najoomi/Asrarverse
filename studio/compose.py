"""Asrarverse composer (Shorts + long). ffmpeg + PIL, resumable.
usage: compose.py spec.json [voice|clips|all]
spec: {slug, mode:"short"|"long", workdir, header, title, sub, next,
       beats:[{img:"path.png", ur:"urdu for TTS", cap:"caption (Roman for shorts / English for long)", tag:"", sec:"section label"}]}
img may be "path.mp4" (pre-rendered clip, looped/trimmed). Title/end cards: beats with "card":"title"|"end".
Output: <workdir>/<slug>.mp4 (with music)."""
import sys, os, json, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
OSW = f'{HERE}/fonts/Oswald.ttf'
spec = json.load(open(sys.argv[1])); STEP = sys.argv[2] if len(sys.argv) > 2 else 'all'
SHORT = spec['mode'] == 'short'; W, H = (1080, 1920) if SHORT else (1920, 1080); FPS = 30
WD = spec['workdir']; os.makedirs(f'{WD}/v', exist_ok=True); os.makedirs(f'{WD}/c', exist_ok=True); os.makedirs(f'{WD}/o', exist_ok=True)
GOLD, CREAM = (227, 199, 122), (243, 234, 211)
def F(sz, wt=500):
    f = ImageFont.truetype(OSW, sz)
    try: f.set_variation_by_axes([wt])
    except Exception: pass
    return f
def run(c): subprocess.run(c, check=True)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())

def voice():
    for i, b in enumerate(spec['beats']):
        if not b.get('ur'): continue
        o = f'{WD}/v/{i:03d}.wav'
        if os.path.exists(o): continue
        m = f'{WD}/v/{i:03d}.mp3'
        for _ in range(3):
            subprocess.run(['python3', f'{HERE}/etts.py', 'ur-PK-AsadNeural', b['ur'], m, '-5%'], capture_output=True)
            if os.path.exists(m) and os.path.getsize(m) > 1000: break
        run(['ffmpeg', '-v', 'error', '-y', '-i', m, '-af',
             'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=120',
             '-ar', '48000', '-ac', '2', o])
        print('voice', i, flush=True)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def overlay(b, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if SHORT:
        top = spec.get('header', '')
        f = F(64, 600); ls = wrap(d, top, f, W - 120); y = 150
        for l in ls:
            d.text((W / 2, y), l, font=f, fill=GOLD, anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0)); y += 78
        cap = b.get('cap', '')
        if cap:
            f = F(58, 500); ls = wrap(d, cap, f, W - 160); hh = 74 * len(ls) + 50; y0 = int(H * 0.70)
            d.rounded_rectangle([50, y0, W - 50, y0 + hh], 26, fill=(10, 14, 24, 200))
            for i, l in enumerate(ls): d.text((W / 2, y0 + 25 + 74 * i + 37), l, font=f, fill='white', anchor='mm')
    else:
        d.text((44, 34), f"ASRAR-E-SCIENCE · CASE FILE{(' · ' + b['sec']) if b.get('sec') else ''}", font=F(26, 400), fill=GOLD)
        d.text((W - 44, 34), 'ASRARVERSE', font=F(26, 400), fill=GOLD, anchor='ra')
        if b.get('tag'):
            f = F(84, 600); d.text((W / 2, 150), b['tag'], font=f, fill=GOLD, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
        cap = b.get('cap', '')
        if cap:
            f = F(36, 400); ls = wrap(d, cap, f, 1500); hh = 48 * len(ls) + 28; y0 = H - 70 - hh
            wmax = max(d.textlength(l, font=f) for l in ls) + 60
            d.rounded_rectangle([(W - wmax) / 2, y0, (W + wmax) / 2, y0 + hh], 14, fill=(10, 14, 24, 190))
            for i, l in enumerate(ls): d.text((W / 2, y0 + 14 + 48 * i + 24), l, font=f, fill='white', anchor='mm')
    im.save(path)

def card(b, path):
    bg = Image.open(b['img']).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
    dk = Image.new('RGBA', (W, H), (8, 12, 24, 150)); im = Image.alpha_composite(bg.convert('RGBA'), dk); d = ImageDraw.Draw(im)
    if b['card'] == 'title':
        d.text((W / 2, H / 2 - 50), spec['title'], font=F(130, 700), fill=GOLD, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
        d.text((W / 2, H / 2 + 60), spec.get('sub', ''), font=F(48, 400), fill=CREAM, anchor='mm')
        d.text((W / 2, H / 2 - 150), 'ASRAR-E-SCIENCE · CASE FILE', font=F(34, 400), fill=CREAM, anchor='mm')
    else:
        d.text((W / 2, H / 2 - 120), 'AGLI CASE FILE', font=F(44, 400), fill=CREAM, anchor='mm')
        d.text((W / 2, H / 2 - 30), spec.get('next', ''), font=F(110, 700), fill=GOLD, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
        d.text((W / 2, H / 2 + 90), 'SUBSCRIBE · ASRARVERSE', font=F(44, 500), fill=CREAM, anchor='mm')
    im.convert('RGB').save(path)

def clips():
    lst = []
    for i, b in enumerate(spec['beats']):
        o = f'{WD}/c/{i:03d}.mp4'; lst.append(o)
        if os.path.exists(o): continue
        a = f'{WD}/v/{i:03d}.wav'
        D = (dur(a) + 0.45) if os.path.exists(a) else b.get('dur', 4.0)
        N = int(D * FPS) + 1
        aud = ['-i', a] if os.path.exists(a) else ['-f', 'lavfi', '-t', f'{D:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']
        if b.get('card'):
            card(b, f'{WD}/o/{i:03d}_card.png')
            src = ['-loop', '1', '-framerate', str(FPS), '-t', f'{D:.3f}', '-i', f'{WD}/o/{i:03d}_card.png']
            vf = f'[0:v]scale={W}:{H},format=yuv420p,fade=t=in:st=0:d=0.4,fade=t=out:st={D - 0.4:.2f}:d=0.4[v]'
            run(['ffmpeg', '-v', 'error', '-y', *src, *aud, '-filter_complex', vf, '-map', '[v]', '-map', '1:a',
                 '-t', f'{D:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k', o])
            continue
        overlay(b, f'{WD}/o/{i:03d}.png')
        if b['img'].endswith('.mp4'):
            src = ['-stream_loop', '-1', '-i', b['img']]; base = f'[0:v]scale={W}:{H},setsar=1,fps={FPS}'
        else:
            z = ['zoom+0.0006', 'if(eq(on,0),1.12,zoom-0.0006)'][i % 2]
            xs = ['iw/2-(iw/zoom/2)', 'iw/2-(iw/zoom/2)+on*0.15'][(i // 2) % 2]
            src = ['-i', b['img']]
            cx = b.get("cx", 0.5)
            base = f"[0:v]crop='min(iw,ih*{W}/{H})':'min(ih,iw*{H}/{W})':'(iw-min(iw,ih*{W}/{H}))*{cx}':'(ih-min(ih,iw*{H}/{W}))/2',scale={W * 2}:{H * 2}:flags=lanczos,zoompan=z='{z}':x='{xs}':y='ih/2-(ih/zoom/2)':d={N}:s={W}x{H}:fps={FPS},setsar=1"
        fc = f"{base}[b];[b][2:v]overlay=0:0,format=yuv420p,fade=t=in:st=0:d=0.25[v]"
        run(['ffmpeg', '-v', 'error', '-y', *src, *aud, '-i', f'{WD}/o/{i:03d}.png', '-filter_complex', fc, '-map', '[v]', '-map', '1:a',
             '-t', f'{D:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-b:a', '192k', o])
        print('clip', i, round(D, 1), flush=True)
    open(f'{WD}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in lst))
    raw = f'{WD}/{spec["slug"]}_raw.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WD}/list.txt', '-c', 'copy', raw])
    out = f'{WD}/{spec["slug"]}.mp4'
    run(['python3', f'{HERE}/music.py', raw, out, str(spec.get('seed', 1))])
    print('DONE', out, round(dur(out), 1), flush=True)

if STEP in ('voice', 'all'): voice()
if STEP in ('clips', 'all'): clips()
