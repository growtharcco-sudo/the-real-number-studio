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


import edit

def ep(f,d=2.2): t=tt(d); return (np.sin(2*np.pi*f*t+1.1*np.exp(-t*5)*np.sin(2*np.pi*f*t))+.25*np.sin(2*np.pi*f*4*t)*np.exp(-t*12))*np.exp(-t*1.7)*(1+.10*np.sin(2*np.pi*4.6*t))*np.minimum(1,t/.006)
def up(f,d=.55): t=tt(d); return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)*np.exp(-t*8)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*14))*np.exp(-t*4.5)*np.minimum(1,t/.006)
def brush(): t=tt(.16); return hp(rng.standard_normal(len(t)),3500)*np.exp(-t*26)
def tick(): t=tt(.03); return hp(rng.standard_normal(len(t)),5000)*np.exp(-t*220)
def clunk(): t=tt(.5); return np.sin(2*np.pi*(62*t+3*(1-np.exp(-30*t))))*np.exp(-t*11)+.5*bp(rng.standard_normal(len(t)),700,3200)*np.exp(-t*45)
def click(): t=tt(.05); return bp(rng.standard_normal(len(t)),1800,7000)*np.exp(-t*140)
def cash(t): add(fx,t,click(),.7); add(fx,t+.03,ding(1318),.26); add(fx,t+.11,ding(1976),.30); add(fx,t+.16,hp(rng.standard_normal(int(.18*SR)),6000)*np.exp(-tt(.18)*22),.16)
# lo-fi loop at 84 bpm, ii-V-I-vi in F, original
b=60/84; CH=[((196,233.08,293.66,349.23),49),((261.63/2*2,329.63,233.08,293.66),65.41),((174.61,220,261.63,329.63),43.65),((146.83,174.61,220,261.63),73.42)]
MEL=[587.33,523.25,466.16,440,392,440,523.25,349.23]
def lofi(a,z,lv=2):
    n=int((z-a)/(b/2))
    for i in range(n):
        sw=.06 if i%2 else 0; t=a+i*b/2+sw; ch,r=CH[(i//8)%4]
        if i%8 in(0,5):
            for k,f in enumerate(ch): add(mus,t+k*.012,ep(f,1.9 if i%8==0 else 1.0),.085 if i%8==0 else .055,(k-1.5)*.25)
        if i%8 in(0,3,4,7): add(mus,t,up(r*(1 if i%8<4 else 1.5)),.40)
        if lv>1:
            if i%4==0: add(mus,t,kick(),.36)
            if i%4==2: add(mus,t,brush(),.30); add(mus,t,clap(),.10)
            add(mus,t,tick(),.12,.3)
        if i%16 in(3,6,11,14): add(mus,t,ep(MEL[(i//2)%8],.9),.05,.35)
lofi(0,edit.C['desk'],2); lofi(edit.C['desk'],edit.C['vinyl3'],1); lofi(edit.C['vinyl3'],48.4,2)
for f in(87.31,174.61,220,261.63,329.63): add(mus,48.4,ep(f,.78),.09)
for _ in range(int(T*13)): add(mus,rng.random()*T,click()[:int(.012*SR)],.05+.10*rng.random()**3,rng.random()*1.6-.8)
mus+=(lp(rng.standard_normal(N),2600)*.006)[:,None]
C=edit.C
for k,c in C.items(): add(fx,c-.30,whoosh(.4),.26)
add(fx,.02,clunk(),.5); add(fx,edit.tP-.03,boom(.8),.6); add(fx,edit.tP,ding(880),.10)
for i in range(5): add(fx,C['shelf']+.12+.20*i,clunk(),.35,(-1)**i*.3)
for i in range(22): add(fx,edit.tK-.1+i*.04,flut(.05),.18)
for x in edit.tN: add(fx,x-.08,clunk(),.8); add(fx,x-.06,boom(.5),.3)
add(fx,edit.t8-.1,clunk(),.6); cash(edit.t8)
for i in range(3): add(fx,edit.tAp-.05+.22*i,clunk(),.4); add(fx,edit.tAp-.03+.22*i,ep(523.25*2**(i*4/12),.8),.12)
cash(edit.tR0)
add(fx,C['radio']+.02,bp(rng.standard_normal(int(.5*SR)),600,4500)*np.exp(-tt(.5)*5),.35); add(fx,C['tv']+.03,click(),.6); add(fx,C['tv']+.03,np.sin(2*np.pi*9500*tt(.5))*np.exp(-tt(.5)*6),.03)
for x in edit.tR: cash(x)
add(fx,edit.tR[2]+.02,boom(1),.7); add(fx,C['piano']+.1,ep(174.61,3),.16); add(fx,C['piano']+.5,ep(261.63,3),.12); add(fx,C['piano']+.9,ep(349.23,3),.12)
for i in range(16): add(fx,edit.t70-.05+i*.05,tick(),.35)
add(fx,C['desk']+.18,clunk(),.8); add(fx,C['desk']+.62,clunk(),.8); add(fx,edit.t27,boom(.6),.45); add(fx,edit.tFr,ding(1760),.2); add(fx,edit.tFr,pop(700),.3); add(fx,48.4,click(),.5)
# duck under the voice
env=np.abs(v); k=int(.05*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.minimum(1,env/ (np.percentile(env,90)+1e-9)); env=lp(env,6)[:,None]
mix=v[:,None]*.95+mus*.34*(1-.62*env)+fx*.40*(1-.45*env)
mix=np.tanh(mix*1.05)/1.05; fo=int(.12*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
sf.write('mix_raw.wav',mix/max(1,np.abs(mix).max()),SR)
subprocess.run('ffmpeg -loglevel error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True,check=True)
m=lambda x,a,z:20*np.log10(np.sqrt(np.mean(x[int(a*SR):int(z*SR)]**2))+1e-9)
for p in TM['ph']:
    a,z=p['s'],p['e']; bed=(mus*.34*(1-.62*env)+fx*.40*(1-.45*env)); print(p['id'],'voice minus bed dB',round(m(v*.95,a,z)-m(bed.mean(1),a,z),1))
