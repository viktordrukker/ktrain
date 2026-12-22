"""Contact sheet with file names. python sheet.py out.webp <columns> <cell width> <pictures...>"""
import sys,os
from PIL import Image,ImageDraw
o,c,w,*f=sys.argv[1:];c=int(c);w=int(w)
ims=[Image.open(x) for x in f];h=max(int(w*i.height/i.width) for i in ims)
r=-(-len(f)//c);S=Image.new("RGB",(c*w,r*(h+18)),"#fcfaf2");d=ImageDraw.Draw(S)
for n,(x,i) in enumerate(zip(f,ims)):
  i=i.convert("RGBA");i.thumbnail((w,h));p=(n%c*w,n//c*(h+18));S.paste(i,p,i);d.text((p[0]+4,p[1]+h+3),os.path.basename(x).rsplit(".",1)[0],fill="#3f4a4c")
S.save(o,quality=85)
