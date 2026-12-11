import sys
from PIL import Image, ImageDraw, ImageFont
# temas.py dizin cikti.png genislik f1 f2 ...
d, out, w = sys.argv[1], sys.argv[2], int(sys.argv[3]); fs = [int(x) for x in sys.argv[4:]]
h = w * 16 // 9; lab = max(28, w // 9)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(lab * 0.7))
im = Image.new("RGB", (len(fs) * (w + 6) + 6, h + lab + 12), "#202228")
dr = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    x = 6 + i * (w + 6)
    im.paste(Image.open(f"{d}/{f:04d}.png").convert("RGB").resize((w, h), Image.LANCZOS), (x, 6))
    dr.text((x + 4, h + 8), f"f{f}  {(f-1)/30:.2f} sn", fill="white", font=font)
im.save(out, optimize=True); print(out, im.size)
