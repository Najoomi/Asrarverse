"""thumb.py img.png "TEXT" out.jpg [TAG]"""
from PIL import Image, ImageDraw, ImageFont
import sys, os
F = os.path.dirname(os.path.abspath(__file__)) + '/fonts/Oswald.ttf'
def font(s):
    f = ImageFont.truetype(F, s)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    return f
img, text, out = sys.argv[1:4]; tag = sys.argv[4] if len(sys.argv) > 4 else 'CASE FILE'
im = Image.open(img).convert('RGB').resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(im, 'RGBA')
d.rectangle([0, 510, 1280, 720], fill=(0, 0, 0, 150)); d.rectangle([30, 28, 340, 92], fill=(200, 70, 50, 255))
d.text((185, 60), tag, font=font(46), fill='white', anchor='mm')
sz = 170
while d.textlength(text, font=font(sz)) > 1210: sz -= 6
d.text((640, 700 - sz * 0.55), text, font=font(sz), fill=(240, 196, 80), anchor='mm', stroke_width=5, stroke_fill='black')
im.save(out, quality=92)
