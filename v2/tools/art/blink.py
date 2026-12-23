from PIL import Image, ImageDraw, ImageFilter
import numpy as np
S=5
def frames(name, eyes):
    im=Image.open(f'/v2/public/assets/heroes/{name}.webp').convert('RGBA'); W,H=im.size; a=np.asarray(im.convert('RGB')).astype(float)
    big=im.crop((0,0,W,220)).resize((W*S,220*S),Image.LANCZOS); out={}
    for kind in ('half','shut'):
        f=big.copy()
        for (x0,y0,x1,y1,skinpts,lash) in eyes:
            sk=np.mean([a[int(y/S)-1:int(y/S)+2,int(x/S)-1:int(x/S)+2].reshape(-1,3).mean(0) for x,y in skinpts],0); col=tuple(int(v) for v in sk)+(255,)
            m=Image.new('L',f.size,0); d=ImageDraw.Draw(m); cut=y0+(y1-y0)*(.52 if kind=='half' else 1.0)
            d.ellipse((x0,y0,x1,y1),fill=255)
            (ax,ay),(bx,by),(cx,cy)=lash
            hgt=y1-y0
            if kind=='half':
                # the upper lid is still an arch, only lower; what is under it stays an open eye
                ax,cx=x0-4,x1+4; ay=y0+hgt*.56; cy=y0+hgt*.50; bx=(x0+x1)/2; by=y0+hgt*.20
            P=[((1-t)**2*ax+2*(1-t)*t*bx+t*t*cx,(1-t)**2*ay+2*(1-t)*t*by+t*t*cy) for t in np.linspace(0,1,40)]
            if kind=='half': d.polygon([(x,y) for x,y in P]+[(x1+30,y1+30),(x0-30,y1+30)],fill=0)
            m=m.filter(ImageFilter.GaussianBlur(3)); f.paste(Image.new('RGBA',f.size,col),(0,0),m)
            d=ImageDraw.Draw(f)
            for i,(x,y) in enumerate(P):
                r=2.4+3.2*np.sin(np.pi*min(1,i/39*1.02)); d.ellipse((x-r,y-r,x+r,y+r),fill=(38,30,34,255))
            # three lashes at the outer end
            for k,(dx,dy) in enumerate(((-15,9),(-9,15),(-1,18)) if kind=='shut' else ((-15,-3),(-12,-10))): 
                x,y=P[2+k*4]; d.line((x,y,x+dx,y+dy),fill=(38,30,34,255),width=4)
        small=im.copy(); small.paste(f.resize((W,220),Image.LANCZOS),(0,0)); small.save(f'/v2/public/assets/heroes/{name}-{kind}.webp',quality=90,method=6); out[kind]=small
    return out
E=[(856,482,1052,648,[(840,640),(1070,600)],((872,592),(950,662),(1032,600))),(1154,526,1278,688,[(1120,600),(1130,650)],((1262,612),(1220,690),(1163,652)))]
o=frames('sky-calm',E); sh=[]
for k in ('half','shut'):
    c=o[k].crop((60,0,272,180)); b=Image.new('RGBA',c.size,'white'); b.alpha_composite(c); sh.append(b.resize((c.width*3,c.height*3),Image.LANCZOS).convert('RGB'))
T=Image.new('RGB',(sh[0].width*2,sh[0].height)); T.paste(sh[0],(0,0)); T.paste(sh[1],(sh[0].width,0)); T.save('/tmp/kt/blink.png')
