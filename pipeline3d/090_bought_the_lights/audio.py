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
C=edit.C
def drone(d,f=43.65,g=1): t=tt(d); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.003*t)+.35*np.sin(2*np.pi*f*3.01*t+np.sin(t*.7))+.2*lp(rng.standard_normal(len(t)),220)*3)*np.minimum(1,t/.6)*np.minimum(1,(d-t)/.5)*g
def hum(d): t=tt(d); return (np.sin(2*np.pi*120*t)+.5*np.sin(2*np.pi*240*t)+.3*np.sin(2*np.pi*360*t)+.12*bp(rng.standard_normal(len(t)),2000,6000))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1)
def clunk(): t=tt(.5); return np.sin(2*np.pi*(62*t+3*(1-np.exp(-30*t))))*np.exp(-t*11)+.55*bp(rng.standard_normal(len(t)),700,3200)*np.exp(-t*45)+.12*np.sin(2*np.pi*1450*t)*np.exp(-t*30)
def click(): t=tt(.05); return bp(rng.standard_normal(len(t)),1800,7000)*np.exp(-t*140)
def zap(d=.5): t=tt(d); n=bp(rng.standard_normal(len(t)),1500,11000); return n*(rng.random(len(t)//400+1).repeat(400)[:len(t)]>.45)*np.exp(-t*6)
def tick(): t=tt(.03); return hp(rng.standard_normal(len(t)),5000)*np.exp(-t*220)
def fan(d): t=tt(d); return lp(hp(rng.standard_normal(len(t)),180),1600)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.3)
def note(f,d=1.6): t=tt(d); return sum(np.sin(2*np.pi*f*k*t)/k**1.6 for k in(1,2,3,4))*np.exp(-t*2.6)*np.minimum(1,t/.008)
def braam(f=43.65): t=tt(1.9); return np.tanh(2.4*sum(np.sin(2*np.pi*f*k*t*(1+.0006*k))/k for k in range(1,9)))*np.minimum(1,t/.03)*np.exp(-t*1.7)
b=60/100
def pulse(a,z,lv=1):
    n=int((z-a)/(b/2)); R=[43.65,43.65,51.91,38.89]; A=[349.23,415.3,523.25,415.3,349.23,523.25,622.25,523.25]
    for i in range(n):
        t=a+i*b/2; r=R[(i//8)%4]
        add(mus,t,bass(r*2,.26),.34); add(mus,t,tick(),.10 if i%2 else .05,.3)
        if i%2==0: add(mus,t,kick(),.40*lv)
        if lv>1 or i%2==0: add(mus,t,note(A[i%8]*(r/43.65),.5),.055,(-1)**i*.5)
        if i%8==0: add(mus,t,note(r*4,3),.10); add(mus,t,note(r*6,3),.06)
add(mus,0,drone(C['city']+.2),.10); pulse(C['city'],C['deal'],1); add(mus,C['deal'],drone(C['pylon']-C['deal']),.10); pulse(C['cash'],C['pylon'],1)
add(mus,C['pylon'],drone(C['dc']-C['pylon']+1,51.91),.13); pulse(edit.tAI,C['plug0'],2); pulse(C['plug0'],C['bill'],1); add(mus,C['bill'],drone(6,43.65),.12)
for t0 in(C['bill']+.1,C['bill']+1.7,C['bill']+3.3): add(mus,t0,note(174.61,3),.12); add(mus,t0+.4,note(207.65,3),.08)
add(fx,.32,click(),.8); add(fx,.32,hum(1.9),.10); add(fx,.33,note(1046,1.2),.08); add(fx,1.45,clunk(),.35)
for k,c in C.items():
    if k not in('city','plug'): add(fx,c-.32,whoosh(.42),.34)
add(fx,C['city']+.02,braam(),.32)
for i in range(5): add(fx,2.62+.30*i,clunk(),.38,(-1)**i*.4)
add(fx,4.0,ding(880),.08); add(fx,C['meter']+.18,click(),.5); add(fx,C['meter']+.18,hum(3),.05); add(fx,6.38,boom(.7),.5)
for i in range(14): add(fx,9.4+i*.065,tick(),.4)
for i,x in enumerate((edit.tB,edit.tE,edit.tC,edit.tQ)): add(fx,x-.08,clunk(),.85,(.3,.1,-.1,-.3)[i]); add(fx,x-.06,boom(.5),.35)
add(fx,C['deal']+.05,flut(.3),.25); add(fx,edit.tSh-.1,clunk(),.8); add(fx,edit.tDb-.1,clunk(),.9); add(fx,edit.tDb-.05,braam(38.89),.45); add(fx,edit.tDb-.05,boom(),.6)
add(fx,C['pylon']+.1,lp(rng.standard_normal(int(2.9*SR)),420)*np.hanning(int(2.9*SR)),.30); add(mus,C['pylon']+.6,riser(edit.tAI-C['pylon']-.6),.32)
for i in range(5): add(fx,edit.tAI-.30+.13*i,clunk(),.6,(-1)**i*.3)
add(fx,edit.tAI+.45,braam(),.45); add(fx,edit.tAI,boom(1.2),.8); add(fx,C['dc'],fan(C['dam']-C['dc']),.10)
for i in range(18): add(fx,edit.tGW+i*.038,tick(),.4)
add(fx,C['dam']+.12,clunk(),.8); add(fx,C['dam']+.45,boom(),.5); add(fx,C['dam'],lp(rng.standard_normal(int(1.6*SR)),700)*np.hanning(int(1.6*SR)),.35)
add(fx,C['plug']-.03,clunk(),.8); add(fx,C['plug'],zap(.6),.55); add(fx,C['plug'],hum(.6),.16); add(fx,C['plug'],boom(),.6)
add(fx,48.72,zap(.12),.2); add(fx,48.9,zap(.1),.2); add(fx,50.15,click(),.9); add(fx,50.15,clunk(),.4); add(fx,50.25,boom(.6),.35)
# duck under the voice
env=np.abs(v); k=int(.05*SR); env=np.convolve(env,np.ones(k)/k,'same'); env=np.minimum(1,env/ (np.percentile(env,90)+1e-9)); env=lp(env,6)[:,None]
mix=v[:,None]*.95+mus*.34*(1-.62*env)+fx*.40*(1-.45*env)
mix=np.tanh(mix*1.05)/1.05; fo=int(.12*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
sf.write('mix_raw.wav',mix/max(1,np.abs(mix).max()),SR)
subprocess.run('ffmpeg -loglevel error -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True,check=True)
m=lambda x,a,z:20*np.log10(np.sqrt(np.mean(x[int(a*SR):int(z*SR)]**2))+1e-9)
for p in TM['ph']:
    a,z=p['s'],p['e']; bed=(mus*.34*(1-.62*env)+fx*.40*(1-.45*env)); print(p['id'],'voice minus bed dB',round(m(v*.95,a,z)-m(bed.mean(1),a,z),1))
