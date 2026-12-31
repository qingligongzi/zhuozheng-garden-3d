from PIL import Image,ImageDraw,ImageFont,ImageFilter
import subprocess,numpy as np,os
from pathlib import Path
out=Path('renders');out.mkdir(exist_ok=True)
shots=[(0,'春','梧竹幽居'),(1,'春','荷塘南岸'),(10,'春','远香堂'),(2,'夏','北月台'),(3,'夏','荷间'),(4,'秋','香洲'),(5,'秋','小飞虹'),(6,'冬','荷风四面亭'),(9,'冬','北月台'),(7,'冬','见山楼')]
def title(n,season,place):
    W,H=900,324
    s=2
    def font(sz,i=6):return ImageFont.truetype(os.environ.get('HAN_FONT','/System/Library/Fonts/Supplemental/Songti.ttc'),size=sz*s,index=0 if 'HAN_FONT' in os.environ else i)
    txt=Image.new('RGBA',(W*s,H*s))
    d=ImageDraw.Draw(txt)
    def label(x,y,words,f,col,track):
        for ch in words:
            d.text((x*s,y*s),ch,font=f,anchor='lm',fill=col)
            x+=f.getlength(ch)/s+track
    # Season is set like a small cinnabar seal next to the Song type.
    d.rounded_rectangle((95*s,168*s,143*s,225*s),radius=4*s,fill=(149,47,34,239))
    d.rounded_rectangle((98*s,171*s,140*s,222*s),radius=2*s,outline=(246,213,169,218),width=2)
    d.text((119*s,196*s),season,font=font(35,1),anchor='mm',fill='#fff7e7')
    label(163,195,place,font(57),'#fff9ec',7)
    d.line((96*s,131*s,145*s,131*s),fill='#e4cb99',width=3)
    label(164,131,'拙政园',font(24,6),'#fff4d9',5)
    d.ellipse((269*s,129*s,273*s,133*s),fill='#f5d99c')
    label(292,131,'中园四时',font(24),'#fff4d9',5)
    txt=txt.resize((W,H),Image.Resampling.LANCZOS)
    y,x=np.mgrid[:H,:W]
    a=np.maximum(0,1-(x/742)**1.52)**2*np.sin(np.minimum(1,y/260)*1.5708)**1.55
    shade=Image.new('RGBA',(W,H),(8,16,11,0));shade.putalpha(Image.fromarray(np.uint8(138*a)))
    shadow=Image.new('RGBA',(W,H),(8,9,7,0));shadow.putalpha(txt.getchannel('A').filter(ImageFilter.GaussianBlur(3.4)).point(lambda x:x*.76))
    shade.alpha_composite(shadow,(1,2));shade.alpha_composite(txt)
    shade.save(f'title{n}.png')
cmd=['ffmpeg','-nostdin','-y','-hide_banner','-loglevel','error','-filter_complex_threads','1']
for n,(i,season,place) in enumerate(shots):
    title(n,season,place)
    cmd+=['-threads','1','-i',f'view{i}.mp4']
for n in range(10):cmd+=['-threads','1','-framerate','24','-loop','1','-t','5.5','-i',f'title{n}.png']
f=[]
for n in range(10):
    f.append(f'[{n}:v]settb=1/24,setpts=N,format=yuv444p[v{n}]')
last='v0'
for n in range(1,10):
    f.append(f'[{last}][v{n}]xfade=transition=fade:duration=0.5:offset={n*5}[m{n}]')
    last=f'm{n}'
f.append(f'[{last}]fade=t=in:s=0:n=15,fade=t=out:s=1186:n=25,format=yuv420p,split=2[clean][f0]')
for n in range(10):
    f.append(f'[{10+n}:v]format=rgba,fade=t=in:st=.7:d=.48:alpha=1,fade=t=out:st=3.65:d=.65:alpha=1,setpts=PTS+{5*n}/TB[t{n}]'.replace('=.','=0.'))
    f.append(f'[f{n}][t{n}]overlay=x=0:y=H-h:eof_action=pass:repeatlast=0:enable=between(t\\,{5*n+.65}\\,{5*n+4.4})[f{n+1}]')
cmd+=['-filter_complex',';'.join(f)]
for k,fn in [('f10','FourSeasons'),('clean','FourSeasons_Clean')]:
    cmd+=['-map','['+k+']','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=拙政园 · 中园四时'+('（无字幕）' if k=='clean' else ''),str(out/(fn+'.mp4'))]
subprocess.run(cmd,check=True)
