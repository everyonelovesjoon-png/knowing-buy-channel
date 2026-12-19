import sys
from PIL import Image
a,b,out=sys.argv[1:4]
A=Image.open(a).convert('RGB').resize((1024,768)); B=Image.open(b).convert('RGB').resize((1024,768))
im=Image.new('RGB',(1024,1536)); im.paste(A,(0,0)); im.paste(B,(0,768)); im.save(out)
