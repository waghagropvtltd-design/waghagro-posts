import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert("RGB"); im.thumbnail((int(sys.argv[2]),) * 2, Image.LANCZOS); im.save(sys.argv[1], "JPEG", quality=95)
