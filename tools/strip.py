import sys
from PIL import Image
# strip.py out.png W H nframes seed...
out=sys.argv[1]; W=int(sys.argv[2]); H=int(sys.argv[3]); NF=int(sys.argv[4]); seeds=[int(x) for x in sys.argv[5:]]
TW=int(sys.argv[5+len(seeds)]) if False else 202
sw=0
rows=[]
for sd in seeds:
    d=open(f'out/cand_{sd}.rgb','rb').read(); S=W*H*3
    ims=[Image.frombytes('RGB',(W,H),d[k*S:(k+1)*S]).resize((TW,int(TW*H/W))) for k in range(NF)]
    rows.append((sd,ims))
tw=TW; th=rows[0][1][0].size[1]
sh=Image.new('RGB',(NF*(tw+2)+2,len(rows)*(th+22)+2),(16,16,20))
from PIL import ImageDraw
dr=ImageDraw.Draw(sh)
for r,(sd,ims) in enumerate(rows):
    y=2+r*(th+22); dr.text((4,y+3),f'seed {sd}',fill=(240,230,230))
    for c,im in enumerate(ims): sh.paste(im,(2+c*(tw+2),y+18))
sh.save(out); print(out,sh.size)
