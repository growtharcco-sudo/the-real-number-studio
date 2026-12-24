from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,math
B='/home/claude/work/xmas/Poppins-ExtraBold.ttf'; M='/home/claude/work/r3d/Poppins-Medium.ttf'; f=lambda p,s:ImageFont.truetype(p,s)
S=1600; im=Image.new('RGB',(S,S),(196,54,34)); d=ImageDraw.Draw(im); c=S/2
d.ellipse((40,40,S-40,S-40),outline=(246,226,190),width=14); d.ellipse((80,80,S-80,S-80),outline=(246,226,190),width=5)
cr=(248,232,200); d.text((c,330),"YOUR MOM'S",font=f(B,150),fill=cr,anchor='mm'); d.text((c,490),'FAVORITE SONG',font=f(B,120),fill=cr,anchor='mm'); d.text((c,1130),'SIDE A',font=f(B,110),fill=cr,anchor='mm'); d.text((c,1260),'33 1/3 RPM   STEREO',font=f(M,64),fill=cr,anchor='mm'); d.text((280,800),'TRN',font=f(B,90),fill=cr,anchor='mm'); d.text((1320,800),'2026',font=f(B,90),fill=cr,anchor='mm'); im.save('t_label.png')
im=Image.new('RGB',(1400,420),(255,196,110)); d=ImageDraw.Draw(im)
for y,lab,v in((120,'FM',range(88,109,4)),(290,'AM',(54,60,70,80,100,120,160))):
    d.text((60,y),lab,font=f(B,70),fill=(70,24,8),anchor='lm'); v=list(v)
    for i,n in enumerate(v): x=230+i*1080/(len(v)-1); d.text((x,y),str(n),font=f(B,62),fill=(70,24,8),anchor='mm')
for i in range(56): x=230+i*1080/55; d.line((x,195,x,215 if i%5 else 235),fill=(70,24,8),width=5)
d.rectangle((760,20,770,400),fill=(200,20,10)); im.save('t_dial.png')
# TV ad: own drawing
im=Image.new('RGB',(1200,900),(24,92,170)); d=ImageDraw.Draw(im)
for i in range(18): a=i/18*2*math.pi; d.polygon([(600,470),(600+1400*math.cos(a),470+1400*math.sin(a)),(600+1400*math.cos(a+.17),470+1400*math.sin(a+.17))],fill=(38,116,200))
d.rectangle((0,690,1200,900),fill=(50,54,66)); d.rounded_rectangle((280,500,920,680),50,fill=(230,60,40)); d.polygon([(390,505),(480,390),(740,390),(830,505)],fill=(230,60,40)); d.polygon([(425,500),(495,410),(600,410),(600,500)],fill=(200,230,250)); d.polygon([(625,500),(625,410),(728,410),(790,500)],fill=(200,230,250))
for x in(420,780): d.ellipse((x-68,612,x+68,748),fill=(18,18,22)); d.ellipse((x-32,648,x+32,712),fill=(190,190,200))
d.text((600,150),'SAVE ON CAR',font=f(B,130),fill='white',anchor='mm'); d.text((600,280),'INSURANCE!',font=f(B,130),fill=(255,222,60),anchor='mm')
a=np.asarray(im).astype(float); a[::4]*=.8; Image.fromarray(a.clip(0,255).astype('uint8')).save('t_tv.png')
# movie still: sunset road, own drawing
W,H=1920,820; y=np.linspace(0,1,H)[:,None,None]; a=np.array((40,30,90))*(1-y)+np.array((255,140,70))*y; a=np.repeat(a,W,1); im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im); d.ellipse((850,330,1070,550),fill=(255,236,170)); d.polygon([(0,560),(420,430),(760,540),(1150,440),(1500,530),(1920,420),(1920,820),(0,820)],fill=(60,30,60)); d.polygon([(925,540),(995,540),(1500,820),(420,820)],fill=(30,24,36)); 
for i in range(6): k=(i+.3)/6; k=k*k; d.polygon([(958-6*k,540+280*k),(962+6*k,540+280*k),(964+10*k,540+280*(k+.05)),(956-10*k,540+280*(k+.05))],fill=(255,220,120))
im.save('t_movie.png')
