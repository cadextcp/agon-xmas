"""Contact sheet of emulator shots: sheet.py OUT COLS files..."""
import sys
from PIL import Image
ims = [Image.open(f).convert('RGB').crop((8, 30, 1288, 991)).resize((480, 360)) for f in sys.argv[3:]]; c = int(sys.argv[2])
o = Image.new('RGB', (480 * c, 360 * ((len(ims) + c - 1) // c)))
for i, m in enumerate(ims): o.paste(m, (i % c * 480, i // c * 360))
o.save(sys.argv[1])
