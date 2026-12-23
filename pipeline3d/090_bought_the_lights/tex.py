from PIL import Image,ImageDraw,ImageFont
import numpy as np,math
B='/home/claude/work/xmas/Poppins-ExtraBold.ttf'; M='/home/claude/work/r3d/Poppins-Medium.ttf'
f=lambda p,s:ImageFont.truetype(p,s)
rng=np.random.default_rng(3)
def paper(w,h,c=(243,240,232)):
    n=rng.normal(0,2.2,(h,w,1)); return Image.fromarray(np.clip(np.array(c)+n,0,255).astype('uint8'))
# deal summary sheet
im=paper(1400,1980); d=ImageDraw.Draw(im); ink=(28,28,34)
d.text((130,150),'THE DEAL',font=f(B,128),fill=ink); d.text((134,310),'Summary of a buyout. December 2, 2026',font=f(M,40),fill=(90,90,98)); d.line((130,400,1270,400),fill=ink,width=6)
for i,(a,b) in enumerate([('Shares','$10.7 billion'),('Debt','$24.4 billion')]):
    y=520+i*190; d.text((130,y),a,font=f(M,74),fill=ink); w=d.textlength(b,font=f(B,82)); d.text((1270-w,y-8),b,font=f(B,82),fill=ink)
d.line((130,900,1270,900),fill=ink,width=4); d.text((130,950),'Total',font=f(M,74),fill=ink); w=d.textlength('$35.1 billion',font=f(B,82)); d.text((1270-w,942),'$35.1 billion',font=f(B,82),fill=ink)
for i in range(17):
    x=130
    while x<1270-60:
        l=int(rng.integers(30,130)); l=min(l,1270-x)
        if i%6==5 and x>700: break
        d.rounded_rectangle((x,1160+i*38,x+l,1171+i*38),4,fill=(150,150,156)); x+=l+16
im.save('t_deal.png')
# bill
im=paper(1400,1980,(247,247,244)); d=ImageDraw.Draw(im); d.rectangle((0,0,1400,300),fill=(30,86,150)); d.text((110,82),'ELECTRIC BILL',font=f(B,120),fill='white')
d.text((110,400),'Amount due',font=f(M,70),fill=(70,70,80)); d.text((110,490),'$ ? ? ?',font=f(B,230),fill=ink); d.line((110,830,1290,830),fill=(190,190,196),width=4)
d.text((110,880),'Your usage this year',font=f(M,56),fill=(70,70,80))
hs=[210,190,170,150,180,240,300,310,250,190,230,330]
for i,h in enumerate(hs): d.rounded_rectangle((120+i*98,1420-h,120+i*98+64,1420),8,fill=(30,86,150) if i<11 else (226,86,40))
d.line((110,1424,1290,1424),fill=(120,120,130),width=4)
for i in range(9): d.rounded_rectangle((110,1520+i*44,110+int(rng.integers(700,1150)),1533+i*44),5,fill=(165,165,172))
im.save('t_bill.png')
# meter face
S=1400; im=Image.new('RGB',(S,S),(226,226,220)); d=ImageDraw.Draw(im); 
for i in range(5):
    cx=250+i*225; cy=430; r=98; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(248,248,244),outline=(30,30,34),width=7)
    for k in range(10):
        a=math.radians((-1)**i*k*36-90); d.text((cx+math.cos(a)*70,cy+math.sin(a)*70),str(k),font=f(B,28),fill=(30,30,34),anchor='mm')
    a=math.radians([40,155,260,95,310][i]); d.line((cx-math.cos(a)*16,cy-math.sin(a)*16,cx+math.cos(a)*56,cy+math.sin(a)*56),fill=(180,30,24),width=10); d.ellipse((cx-11,cy-11,cx+11,cy+11),fill=(30,30,34))
d.text((S/2,620),'KILOWATT HOURS',font=f(B,62),fill=(30,30,34),anchor='mm'); d.rectangle((180,740,1220,880),fill=(24,24,28)); d.text((S/2,985),'TYPE R1   240 V   60 Hz   3 W',font=f(M,44),fill=(50,50,56),anchor='mm')
for i in range(56): d.rectangle((330+i*13,1050,330+i*13+(3+int(rng.integers(0,6))),1140),fill=(30,30,34))
im.save('t_meter.png')
# strap faces: own bill design, not real currency
w,h=1024,436
im=Image.new('RGB',(w,h),(196,214,184)); d=ImageDraw.Draw(im)
for k in range(30):
    d.line([(x,h/2+math.sin(x/60+k*.5)*(30+k*6)) for x in range(0,w+8,8)],fill=(150,182,146),width=2)
d.rectangle((20,20,w-20,h-20),outline=(38,92,62),width=14); d.ellipse((w/2-190,h/2-150,w/2+190,h/2+150),fill=(214,226,202),outline=(38,92,62),width=9); d.text((w/2,h/2),'100',font=f(B,180),fill=(28,78,52),anchor='mm')
for x,y in((128,98),(w-128,98),(128,h-98),(w-128,h-98)): d.text((x,y),'100',font=f(B,86),fill=(28,78,52),anchor='mm')
d.rectangle((w/2-95,0,w/2+95,h),fill=(206,160,62)); im.save('t_top.png')
def side(n,w=1024,h=128,strap=True):
    a=np.zeros((h,w,3))+np.array((198,206,186)); a*= (0.72+.33*rng.random((h,1,1))); a+=rng.normal(0,5,(h,w,1)); a[:4]*=.4; a[-5:]*=.35
    if strap: a[4:-5,w//2-95:w//2+95]=np.array((200,154,58))*(.95+.05*rng.random((h-9,1,1)))
    Image.fromarray(np.clip(a,0,255).astype('uint8')).save(n)
side('t_side.png'); side('t_end.png',436,128,False)
