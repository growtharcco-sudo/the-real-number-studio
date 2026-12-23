import sys,json
sys.path.insert(0,'/home/claude/the-real-number-studio/pipeline')
import voice, numpy as np, soundfile as sf
P=json.load(open('script.json'))
_,t,tot=voice.synth(P,'voice.wav',speed=1.08,lead=0.05,tail=1.5)
y,sr=sf.read('voice.wav'); y=y if y.ndim==1 else y[:,0]
n=int(tot*30)+1; h=sr//30
amp=[float(np.sqrt(np.mean(y[i*h:(i+1)*h]**2))) if (i+1)*h<=len(y) else 0. for i in range(n)]
m=np.percentile(amp,95); amp=[round(min(1,a/m),3) for a in amp]
json.dump({'total':tot,'ph':[dict(id=p['id'],cap=p['cap'],s=a,e=b) for p,(a,b) in zip(P,t)],'amp':amp},open('timing.json','w'))
for p,(a,b) in zip(P,t): print(f"{a:6.2f} {b:6.2f} {p['id']}")
print(tot)
