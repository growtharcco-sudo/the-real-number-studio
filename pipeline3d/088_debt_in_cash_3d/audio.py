import numpy as np, soundfile as sf, json, subprocess
from scipy.signal import butter,sosfilt
SR=48000; TM=json.load(open('timing.json')); T=TM['total']; N=int(T*SR); rng=np.random.default_rng(7)
P={p['id']:p for p in TM['ph']}; S=lambda k:P[k]['s']
v,sr=sf.read('voice.wav'); v=v if v.ndim==1 else v[:,0]; v=np.pad(v,(0,max(0,N-len(v))))[:N]
mus=np.zeros((N,2)); fx=np.zeros((N,2))
def add(b,t,x,g=1,pan=0):
    i=int(t*SR); 
    if i>=N or i<0: return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
tt=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x); hp=lambda x,a:sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def kick(): t=tt(.32); return np.sin(2*np.pi*(48*t+ (120/28)*(1-np.exp(-28*t))))*np.exp(-t*11)
def clap(): t=tt(.2); return bp(rng.standard_normal(len(t)),900,4200)*np.exp(-t*24)
def hat(): t=tt(.05); return hp(rng.standard_normal(len(t)),7500)*np.exp(-t*90)
def pluck(f,d=.32): t=tt(d); return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*16))*np.exp(-t*9)*np.minimum(1,t/.003)
def bass(f,d=.3): t=tt(d); return np.tanh(1.8*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.exp(-t*5)*np.minimum(1,t/.005)
def boom(g=1): t=tt(1.5); return (np.sin(2*np.pi*(36*t+11*(1-np.exp(-9*t))))*np.exp(-t*3.2)+.35*lp(rng.standard_normal(len(t)),500)*np.exp(-t*7))*g
def thud(): t=tt(.45); return np.sin(2*np.pi*(55*t+4*(1-np.exp(-25*t))))*np.exp(-t*10)+.5*lp(rng.standard_normal(len(t)),900)*np.exp(-t*22)
def whoosh(d=.45): t=tt(d); n=rng.standard_normal(len(t)); e=np.sin(np.pi*(t/d)**1.6)**2; return (lp(n,900)*.6+bp(n,900,4500)*.8*(t/d))*e
def pop(f=520): t=tt(.12); return np.sin(2*np.pi*(f*t+90*t*t*8))*np.exp(-t*32)
def ding(f=1568): t=tt(.9); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)+.25*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*6)
def flut(d=.4): t=tt(d); n=bp(rng.standard_normal(len(t)),1800,8000); return n*(.5+.5*np.sign(np.sin(2*np.pi*38*t)))*np.sin(np.pi*t/d)
def riser(d): t=tt(d); k=t/d; return (bp(rng.standard_normal(len(t)),500,6000)*.5*k**2+.25*np.sin(2*np.pi*(180*t+260*t*t/d))*k**2)
C=dict(prove=4.14,b100=6.27,b10k=7.84,b1m=10.55,b100m=12.55,b1b=15.84,t1=21.8,t2=23.48,owe=28.35,jet=34.62,hero=35.72,share=36.3,baby=39.3,grew=42.02,who=45.93)
# music 122 bpm, C minor bounce; drops out for the trillion reveal, returns bigger
bpm=122; b=60/bpm; prog=[(130.81/2,[261.63,311.13,392.0]),(103.83/2,[261.63,311.13,415.3]),(155.56/2,[233.08,311.13,392.0]),(116.54/2,[233.08,293.66,349.23])]
def play(a,z,lv):
    n=int((z-a)/b*4)
    for i in range(n):
        t=a+i*b/4; f,ch=prog[(i//16)%4]
        if i%4==0: add(mus,t,kick(),.62)
        if i%8==4 and lv>1: add(mus,t,clap(),.34)
        if i%2==0: add(mus,t,hat(),.10 if i%4 else .06,.2)
        if i%16 in(0,3,6,8,11,14): add(mus,t,bass(f*(2 if i%16 in(6,14) else 1)),.40)
        if i%16 in(0,3,6,10,12): add(mus,t,pluck(ch[(i*7)%3]*(2 if lv>1 else 1)),.13,(-1)**i*.4)
        if lv>2 and i%2==1: add(mus,t,pluck(ch[i%3]*4,.18),.05,(-1)**(i//2)*.6)
play(47.15,T,2); play(0,C['prove'],3); play(C['prove'],C['t1'],2); play(28.85,C['jet'],3); play(C['hero']+.05,C['who'],2)
t=tt(C['t2']-C['t1']+.2); 
for k in(0,.42,.84,1.26): add(fx,C['t1']+k,thud(),.35)
add(mus,C['t2'],riser(3.2),.5)
pad=tt(5.2); add(mus,C['t2'],sum(np.sin(2*np.pi*f*pad+.3*np.sin(2*np.pi*4.5*pad)) for f in(65.41,130.81,155.56,196))*np.sin(np.pi*pad/5.2)**.6,.07)
add(mus,C['jet'],sum(np.sin(2*np.pi*f*tt(1.1)) for f in(130.81,155.56,196))*np.exp(-tt(1.1)*2),.10)
# hits synced to picture
for k in C.values(): add(fx,k-.3,whoosh(),.55)
for a,z in[(0,4),(C['t2'],28),(29,34.5)]:
    for x in np.arange(a,z,.33): add(fx,x+rng.random()*.1,flut(),.05,rng.random()*1.6-.8)
add(fx,.05,boom(),.6); add(fx,S('hook2'),thud(),.7)
zeros=[('b100',4),('b10k',3),('b1m',3),('b100m',2),('b1b',2)]
for k,n in zeros:
    for i in range(n): add(fx,S(k)+i*.055+.03,pop(480+90*i),.30)
    add(fx,S(k)+.22,ding(1318 if k!='b1b' else 1760),.10)
for i in range(16): add(fx,C['b10k']+.12+i*.05,flut(.09),.16)
add(fx,8.82,thud(),.5)
for i in range(24): add(fx,C['b1m']+.2+i*.022,pop(300+14*i),.13)
add(fx,C['b1m']+1.22,thud(),.9); add(fx,S('b100m')+.12,boom(.8),.8); add(fx,14.4,whoosh(.4),.4); add(fx,14.85,boom(),.9)
for i in range(9): add(fx,16.35+i*.1,thud(),.55,(-1)**i*.3)
for i in range(42): add(fx,17.7+i*.078,flut(.1),.11,.4)
for i in range(30): add(fx,17.9+3.4*(i/30)**.85,pop(700+18*i),.07)
add(fx,21.3,ding(1046),.13)
for i in range(4): add(fx,S('t1')+.44+i*.05,pop(500+120*i),.3)
add(fx,S('t1')+.4,boom(1.2),1.1)
add(fx,27.35,pop(330),.3); add(fx,27.95,pop(220),.35)
add(fx,28.4,whoosh(.45),.8); add(fx,28.85,boom(1.2),1.1)
for n in range(2,32):
    x=29.05+((n-1)/30.4)**(1/1.35)*5.55
    if x<34.6: add(fx,x,thud(),.30); add(fx,x,pop(260+16*n),.10)
add(fx,S('up')+.7,ding(880),.16); add(fx,35.55,pop(180),.4); add(fx,35.76,boom(1.2),1.0); add(fx,35.8,ding(2093),.12)
for i in range(12): add(fx,S('share')+.8+i*.045,thud(),.18); 
for i in range(18): add(fx,S('share')+.8+i*.06,pop(600+30*i),.08)
add(fx,38.2,ding(1568),.15); 
for i in range(12): add(fx,C['baby']+.15+i*.04,pop(400+40*i),.10)
add(fx,40.75,thud(),.7); add(fx,40.85,pop(900),.25)
for i in range(30): add(fx,42.4+i*.05,pop(1200),.035)
for i,x in enumerate((43.95,44.4,44.85)): add(fx,x,boom(.7+.15*i),.75); add(fx,x,thud(),.5)
add(fx,44.95,pop(200),.4); add(fx,46.95,ding(1568),.14); add(fx,47.4,pop(700),.25)
add(mus,C['who'],sum(pluck(f,1.6) for f in(130.81,261.63,311.13,392)),.12); add(fx,48.1,riser(T-48.1),.35)
# duck under the voice
env=np.abs(v); k=int(.05*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.minimum(1,env/ (np.percentile(env,90)+1e-9)); env=lp(env,6)[:,None]
mix=v[:,None]*.95+mus*.34*(1-.62*env)+fx*.40*(1-.45*env)
mix=np.tanh(mix*1.05)/1.05; fo=int(.12*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
sf.write('mix_raw.wav',mix/max(1,np.abs(mix).max()),SR)
subprocess.run('ffmpeg -loglevel error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True,check=True)
m=lambda x,a,z:20*np.log10(np.sqrt(np.mean(x[int(a*SR):int(z*SR)]**2))+1e-9)
for p in TM['ph']:
    a,z=p['s'],p['e']; bed=(mus*.34*(1-.62*env)+fx*.40*(1-.45*env)); print(p['id'],'voice minus bed dB',round(m(v*.95,a,z)-m(bed.mean(1),a,z),1))
