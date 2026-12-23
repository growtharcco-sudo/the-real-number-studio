import sys,os,json,re,numpy as np,cv2,subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import comp
cv2.setNumThreads(2)
W,H=1080,1920; KW,KH=1188,2112; TM=json.load(open('timing.json')); P={p['id']:p for p in TM['ph']}; S=lambda k:P[k]['s']; E=lambda k:P[k]['e']; TOT=TM['total']; N=int(TOT*30)
FB='/home/claude/work/xmas/Poppins-ExtraBold.ttf'; FM='/home/claude/work/r3d/Poppins-SemiBold.ttf'
src=open('scenes.py').read(); CAMS={}
for m in re.finditer(r"def s_(\w+)\(.*?\n(.*?)(?=\ndef |\nSCENES)",src,re.S):
    r=re.findall(r"^    return (\[.*\])\s*$",m.group(2),re.M)
    if r: CAMS[m.group(1)]=eval(r[-1])
CAMS['dc']=CAMS['dc'][::2]; CAMS['plug0']=CAMS['plug']; CAMS['pylon']=[CAMS['pylon'][0],((4.5,-92,3.2),(-6,60,35.5),31)]
clamp=lambda x,a=0,b=1:max(a,min(b,x)); prog=lambda t,a,b:clamp((t-a)/(b-a)); io=lambda x:x*x*(3-2*x); out3=lambda x:1-(1-x)**3
def back(x): return 0 if x<=0 else 1 if x>=1 else 1+2.9*(x-1)**3+1.9*(x-1)**2
def basis(p,to):
    f=np.array(to,float)-np.array(p,float); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); return np.array(p,float),r,np.cross(r,f),f
class Shot:
    c={}
    def __new__(cls,n):
        if n not in cls.c:
            cls.c.clear(); o=object.__new__(cls); cls.c[n]=o; o.n=n; o.K=[]; ks=CAMS[n]
            for i in range(9):
                f=f'f/{n}_{i}.exr'
                if not os.path.exists(f): break
                cp=f'f/{n}_{i}.npz'
                if os.path.exists(cp): z=np.load(cp); g={k:z[k].astype(np.float32) for k in z.files if k!='_z'}; d=z['_z']
                else:
                    g,d,a=comp.groups(f); d=np.minimum(np.nan_to_num(d,posinf=9000),9000).astype(np.float32)
                    if n in('city','dam','pylon'):
                        k={'city':1/1500,'dam':1/2600,'pylon':1/4000}[n]; T=np.exp(-np.minimum(d,2500)*k)[...,None]; col=np.array({'city':(.05,.055,.115),'dam':(.03,.045,.10),'pylon':(.30,.16,.12)}[n],np.float32)
                        if n!='pylon':
                            for q in g: g[q]=g[q]*(T if q!='env' else np.where(d[...,None]>4000,1,T))
                            g['env']=g['env']+col*(1-T)*(d[...,None]<4000)
                    np.savez(cp,_z=d,**{k:v.astype(np.float16) for k,v in g.items()})
                q=3; dd=cv2.resize(d,(KW//q,KH//q),interpolation=cv2.INTER_AREA); dd=cv2.GaussianBlur(cv2.erode(dd,np.ones((3,3))),(0,0),1.6); 
                if n=='bulb': dd=np.full_like(dd,.52)
                o.K.append((g,dd,ks[i]))
                if n=='bulb': break
            o.cache={}
        return cls.c[n]
    def mix(s,i,w):
        key=(i,tuple(sorted((k,round(v,3)) for k,v in w.items())))
        if key in s.cache: return s.cache[key]
        g=s.K[i][0]; a=None
        for k,v in g.items():
            x=w.get(k,w.get('*',1.))
            if x<=0.001: continue
            a=v*x if a is None else cv2.scaleAdd(v,x,a)
        if a is None: a=np.zeros((KH,KW,3),np.float32)
        sm=cv2.resize(a,(KW//6,KH//6),interpolation=cv2.INTER_AREA); hi=np.clip(sm-1.0,0,5); gl=cv2.GaussianBlur(hi,(0,0),3)*.10+cv2.GaussianBlur(hi,(0,0),14)*.11; a=a+cv2.resize(gl,(KW,KH),interpolation=cv2.INTER_LINEAR)
        r=comp.tm(a).astype(np.float32)
        if len(s.cache)>5: s.cache.pop(next(iter(s.cache)))
        s.cache[key]=r; return r
    def warp(s,i,cam):
        g,D,k=s.K[i]; q=3; h,w=H//q,W//q; fk=k[2]/36*KH; ft=cam[2]/36*KH; pk,rk,uk,dk=basis(k[0],k[1]); pt,rt,ut,dt=basis(cam[0],cam[1])
        X,Y=np.meshgrid((np.arange(w)+.5)*q-W/2,(np.arange(h)+.5)*q-H/2); X=X.astype(np.float32);Y=Y.astype(np.float32); u,v=X*fk/ft,Y*fk/ft
        if s.n=='dc':
            d3=[dt[a]+rt[a]*X/ft-ut[a]*Y/ft for a in range(3)]; e=1e-6
            tx=np.where(d3[0]>0,(1.02-pt[0]),(-1.02-pt[0]))/np.where(abs(d3[0])<e,e,d3[0]); tz=np.where(d3[2]>0,(2.97-pt[2]),(0-pt[2]))/np.where(abs(d3[2])<e,e,d3[2]); ty=(26.5-pt[1])/np.maximum(d3[1],e)
            zz=np.minimum(np.minimum(np.abs(tx),np.abs(tz)),ty); wx=[pt[a]+zz*d3[a]-pk[a] for a in range(3)]; dz=np.maximum(sum(wx[a]*dk[a] for a in range(3)),1e-3)
            u=sum(wx[a]*rk[a] for a in range(3))/dz*fk; v=-sum(wx[a]*uk[a] for a in range(3))/dz*fk; uu,vv=X,Y
        for _ in range(0 if s.n=='dc' else 9):
            z=cv2.remap(D,((u+KW/2)/q-.5).astype(np.float32),((v+KH/2)/q-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            wx=[pk[a]-pt[a]+z*(dk[a]+rk[a]*u/fk-uk[a]*v/fk) for a in range(3)]; zz=np.maximum(sum(wx[a]*dt[a] for a in range(3)),1e-3); uu=sum(wx[a]*rt[a] for a in range(3))/zz*ft; vv=-sum(wx[a]*ut[a] for a in range(3))/zz*ft
            u=u+(X-uu)*.9; v=v+(Y-vv)*.9
        if s.n!='dc': u=cv2.GaussianBlur(u.astype(np.float32),(0,0),.8);v=cv2.GaussianBlur(v.astype(np.float32),(0,0),.8)
        err=np.hypot(X-uu,Y-vv)
        A=np.float32([[1/q,0,.5/q-.5],[0,1/q,.5/q-.5]]); up=lambda m:cv2.warpAffine(m.astype(np.float32),A,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        return up(u)+KW/2-.5,up(v)+KH/2-.5,up(err)
    def frame(s,k,w,zoom=1.):
        C=[x for x in CAMS[s.n]]; n=len(C); a=clamp(k)*(n-1); j=min(int(a),n-2); f=a-j; c0,c1=C[j],C[j+1]; L=lambda A,B:tuple(x+(y-x)*f for x,y in zip(A,B)); cam=(L(c0[0],c1[0]),L(c0[1],c1[1]),(c0[2]+(c1[2]-c0[2])*f)*zoom)
        if s.n=='dc': f=prog(f,.72,1)
        ids=[(0,1.)] if len(s.K)==1 else [(j,1-f),(j+1,f)]; acc=0;tw=0
        for i,q in ids:
            if q<.004: continue
            mx,my,er=s.warp(i,cam); im=cv2.remap(s.mix(i,w),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            if len(ids)==1: return np.clip(im,0,1)
            
            inb=np.clip(np.minimum(np.minimum(mx,KW-1-mx),np.minimum(my,KH-1-my))/40,0,1); inb=inb*inb*(3-2*inb)
            q=((io(clamp(q))+.002)*np.exp(-np.minimum(er,8)*.9)*(inb if i>j else 1.)+(1e-3 if i==j else 0.))[...,None]; acc=acc+im*q; tw=tw+q
        return np.clip(acc/tw,0,1)
# ---- text
FC={}
def F(s,b=True): return FC.setdefault((int(s),b),ImageFont.truetype(FB if b else FM,int(s)))
TC={}
def tile(txt,size,col,bold=True,maxw=960):
    k=(txt,int(size),col,bold)
    if k in TC: return TC[k]
    f=F(size,bold); w=f.getlength(txt)
    if w>maxw: size*=maxw/w; f=F(size,bold); w=f.getlength(txt)
    pd=int(size*.5)+14; hh=int(size*1.45)+2*pd; im=Image.new('RGBA',(int(w)+2*pd,hh)); sh=Image.new('L',im.size); ImageDraw.Draw(sh).text((pd,hh/2+size*.03),txt,font=f,fill=255,anchor='lm',stroke_width=max(2,int(size*.05)),stroke_fill=255); sh=sh.filter(ImageFilter.GaussianBlur(size*.10)); sh=sh.point(lambda v:min(255,int(v*1.5))); a=np.zeros((hh,im.size[0],4),np.float32); m=Image.new('L',im.size); ImageDraw.Draw(m).text((pd,hh/2),txt,font=f,fill=255,anchor='lm'); m=np.asarray(m,np.float32)/255; s=np.asarray(sh,np.float32)/255*.78; al=m+s*(1-m); a[...,:3]=np.array(col,np.float32)*(m/np.maximum(al,1e-4))[...,None]; a[...,3]=al
    if len(TC)>400: TC.clear()
    TC[k]=(a,w,size); return TC[k]
YEL=(1.,.86,.20); WHT=(1.,1.,1.); RED=(1.,.32,.25); BLU=(.45,.75,1.)
def put(im,txt,x,y,size,col=WHT,k=1.,al=1.,bold=True,anchor='m',maxw=960):
    if k<=0 or al<=0: return
    a,w,sz=tile(txt,size,col,bold,maxw); 
    if abs(k-1)>.004: a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_LINEAR if k>1 else cv2.INTER_AREA)
    h,ww=a.shape[:2]; x0=int(round(x-ww/2 if anchor=='m' else x-(ww-w*k)/2)); y0=int(round(y-h/2)); X0,Y0=max(0,x0),max(0,y0);X1,Y1=min(W,x0+ww),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    b=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; m=b[...,3:]*al; r=im[Y0:Y1,X0:X1]; r*=1-m; r+=b[...,:3]*m
def bar(im,x0,y0,x1,y1,col,al):
    r=im[int(y0):int(y1),int(x0):int(x1)]; r*=1-al; r+=np.array(col,np.float32)*al
def caps(im,t):
    for i,p in enumerate(TM['ph']):
        nx=TM['ph'][i+1]['s']-.04 if i+1<len(TM['ph']) else 99
        if p['s']-.04<=t<min(nx,p['e']+.45): break
    else: return
    if 'w' not in p:
        em=False;p['w']=[]
        for w in p['cap'].split():
            if w[0]=='*': em=True
            p['w'].append(dict(w=w.replace('*',''),em=em,x=(14 if w.strip('*').startswith('$') or '8.2' in w else 0)+(3 if w.strip('*.?') in('AES','AI','EQT') else 0)))
            if w[-1]=='*': em=False
        T=sum(len(w['w'])+1.5+w['x'] for w in p['w']); q=0
        for w in p['w']: w['t']=p['s']+(p['e']-p['s'])*q/T; q+=len(w['w'])+1.5+w['x']
        ch=[];cur=[];n=0
        for w in p['w']:
            if cur and (n+len(w['w'])>15 or len(cur)>=4): ch.append(cur);cur=[];n=0
            cur.append(w); n+=len(w['w'])+1
        ch.append(cur); p['ch']=ch
    c=[c for c in p['ch'] if t>=c[0]['t']-.04 or c is p['ch'][0]][-1]; sz=84; tx=[w['w'].upper() if w['em'] and w['w'] not in('AI',) else w['w'] for w in c]
    ws=lambda:[F(sz*(1.12 if w['em'] else 1)).getlength(s) for w,s in zip(c,tx)]
    while sum(ws())+sz*.27*(len(c)-1)>930: sz*=.96
    q=ws(); x=W/2-(sum(q)+sz*.27*(len(c)-1))/2
    for w,s,l in zip(c,tx,q):
        k=back(prog(t,w['t']-.04,w['t']+.12)); put(im,s,x+l/2,1425,sz*(1.12 if w['em'] else 1),YEL if w['em'] else WHT,.7+.3*k if k>0 else 0,clamp(k*2)); x+=l+sz*.27
usd=lambda n:'$'+format(int(n),',')
def word(pid,sub):
    p=P[pid]; caps(np.zeros((H,W,3),np.float32),p['s']+.01); return next(w['t'] for w in p['w'] if sub in w['w'])
tB,tE,tC,tQ=[word('who',x) for x in("BLACKROCK","EQT","PENSION","QATAR")]; tSh=word('fine','$10.7'); tDb=word('debt','$24'); tAI=word('ai','AI')-.05; tDam=word('gw','HOOVER')-.75; tGW=word('gw','8.2'); tPl=word('plug','PLUG')-.12; tCash=word('fine','they')-.05
C=dict(city=2.2,meter=5.9,city2=9.25,board=12.3,deal=19.72,cash=tCash,pylon=28.42,dc=31.15,dam=tDam,plug0=39.62,plug=tPl,bill=45.2)
fl=lambda t,t0,d=.10:0. if t<t0 else (.9 if t<t0+.03 else .15 if t<t0+.07 else .75 if t<t0+.10 else .4 if t<t0+.13 else 1.)
ease=lambda t,a,d=.5:io(prog(t,a,a+d))
def shot(t):
    if t<C['city']:
        a=.14 if t<.32 else fl(t,.32)*(.55+.45*ease(t,.32,.6)); b=fl(t,1.45)*.9; return Shot('bulb').frame(t/C['city'],dict(a=.42*a,b=.40*b,rim=1.5-.7*ease(t,.32,.4),env=1.6),1.)
    if t<C['meter']:
        w=dict(env=1.15,st=1.0*ease(t,2.3,.5)); [w.__setitem__(f'c{i}',1.05*fl(t,2.62+.30*i)) for i in range(5)]; return Shot('city').frame(prog(t,C['city'],C['meter'])*.42,w)
    if t<C['city2']: return Shot('meter').frame(prog(t,C['meter'],C['city2']),dict(a=.95*fl(t,C['meter']+.18),rim=1.1,env=1.1))
    if t<C['board']: return Shot('city').frame(.10+.4*prog(t,C['city2'],C['board']),dict(env=1.1,**{'*':1.1}),1.32)
    if t<C['deal']:
        w=dict(env=.75); [w.__setitem__(f'p{i}',.62*fl(t,x-.08)) for i,x in enumerate((tB,tE,tC,tQ))]; return Shot('board').frame(prog(t,C['board'],C['deal']),w)
    if t<C['cash']: return Shot('deal').frame(prog(t,C['deal'],C['cash']+.6)*.35,dict(a=.92,rim=1,env=1),.925)
    if t<C['pylon']: return Shot('cash').frame(prog(t,C['cash'],C['pylon']),dict(a=.80*fl(t,tSh-.10),b=.80*fl(t,tDb-.10),rim=1.7,env=2.2))
    if t<C['dc']: return Shot('pylon').frame(prog(t,C['pylon'],C['dc']),{'*':.95})
    if t<C['dam']:
        w=dict(env=1.6); [w.__setitem__(f's{i}',.50*fl(t,tAI-.30+.13*i)) for i in range(5)]; 
        for i in range(3): r=math.sin(math.floor(t*(9+2*i)+i*7)*12.9898)*43758.5453; w[f'l{i}']=(.75+.75*(r-math.floor(r)))*(1. if t>C['dc']+.1*i else .2)
        return Shot('dc').frame(prog(t,C['dc'],C['dam']),w)
    if t<C['plug0']: return Shot('dam').frame(prog(t,C['dam'],C['plug0']),dict(a=.55*fl(t,C['dam']+.12),b=.7*fl(t,C['dam']+.25),env=1.5))
    if t<C['plug']: return Shot('plug0').frame(prog(t,C['plug0'],C['plug']),dict(a=.95,rim=1.1,env=1.1,z=0))
    if t<C['bill']: k=t-C['plug']; r=math.sin(math.floor(k*30)*78.233)*43758.5; r-=math.floor(r); return Shot('plug').frame(.6+.4*prog(t,C['plug'],C['bill']),dict(a=.95,rim=1.1,env=1.1,z=(26*r+6)*math.exp(-k*6.5)))
    off=50.15; a=1. if t<48.72 else (.25 if t<48.78 else 1. if t<48.9 else .5 if t<48.95 else 1.); a=a if t<off else (.35 if off+.05<t<off+.1 else 0.); return Shot('bill').frame(prog(t,C['bill'],off+.6)*.62,dict(a=.95*a,rim=1.5,env=2.2 if t<off else 2.6))
def over(im,t):
    if t<C['city']: pass
    elif t<C['meter']:
        k=out3(prog(t,2.55,4.0)); put(im,usd(35.1e9*k) if k<1 else '$35.1 BILLION',W/2,330,150,YEL,1,prog(t,2.5,2.65)); put(im,'BUYOUT CLOSED DEC 2, 2026',W/2,440,44,WHT,1,ease(t,4.0,.3),False)
    elif t<C['city2']: k=back(prog(t,6.35,6.65)); put(im,'AES',W/2,330,230,WHT,.8+.2*k,clamp(k*2))
    elif t<C['board']: k=out3(prog(t,9.4,10.3)); put(im,format(int(1.1e6*k),','),W/2,320,180,YEL,1,prog(t,9.35,9.5)); put(im,'UTILITY CUSTOMERS',W/2,440,54,WHT,1,ease(t,9.8,.3),False)
    elif t<C['deal']:
        for i,(t0,a,b) in enumerate(((tB,'BLACKROCK','Global Infrastructure Partners'),(tE,'EQT','Sweden'),(tC,'CALPERS','California pension fund'),(tQ,'QIA','Qatar'))):
            k=ease(t,t0-.06,.22); y=215+i*122; x=80-50*(1-k)
            if k>0: bar(im,72,y-38,80,y+56,YEL,k); put(im,a,x+24,y,62,WHT,1,k,True,'l'); put(im,b,x+24,y+50,35,(.82,.86,.95),1,k,False,'l')
    elif t<C['cash']: pass
    elif t<C['pylon']:
        k=back(prog(t,tSh-.05,tSh+.2)); put(im,'$10.7B',225,440,100,WHT,.8+.2*k if k>0 else 0,clamp(k*2)); put(im,'FOR THE SHARES',225,520,38,WHT,1,ease(t,tSh+.1,.25),False)
        k=back(prog(t,tDb-.05,tDb+.2)); put(im,'$24.4B',735,330,158,RED,.8+.2*k if k>0 else 0,clamp(k*2)); put(im,'EXISTING DEBT',735,440,50,WHT,1,ease(t,tDb+.1,.25),False)
        k=ease(t,tDb+1.5,.35)
        if k>0: x0,x1=90,990; s=x0+(x1-x0)*.305; bar(im,x0,640,x0+(s-x0)*k,672,WHT,.95); bar(im,s,640,s+(x1-s)*k,672,RED,.95); put(im,'ABOUT 70% IS DEBT',W/2,725,50,WHT,1,k)
    elif t<C['dc']: pass
    elif t<C['dam']:
        if t<tGW-.1: k=back(prog(t,tAI,tAI+.22)); a=1-prog(t,tGW-.4,tGW-.12); put(im,'AI',W/2,430,470,WHT,(1.5-.5*k) if k>0 else 0,clamp(k*2)*a)
        else: k=out3(prog(t,tGW,tGW+.7)); put(im,'%.1f GW'%(8.2*k),W/2,340,210,YEL,1,prog(t,tGW-.05,tGW+.1)); put(im,'SIGNED WITH DATA CENTERS',W/2,470,48,WHT,1,ease(t,tGW+.4,.3),False)
    elif t<C['plug0']:
        k=back(prog(t,C['dam']+.45,C['dam']+.75)); put(im,'≈ 4 HOOVER DAMS'.replace('≈','ALMOST'),W/2,300,104,YEL,.8+.2*k if k>0 else 0,clamp(k*2)); put(im,'8.2 GW vs 2.08 GW each',W/2,395,44,WHT,1,ease(t,C['dam']+.8,.3),False)
    elif t<C['bill']: pass
    elif t<50.15:
        k=ease(t,45.7,.35)*(1-ease(t,48.45,.2)); put(im,'"not expected to impact',W/2,290,62,WHT,1,k); put(im,'customer rates"',W/2,368,62,WHT,1,k); put(im,'AES and EQT, on the deal',W/2,445,38,(.85,.88,.95),1,k,False)
        k=back(prog(t,48.7,48.95)); put(im,'YES OR NO?',W/2,320,150,YEL,.8+.2*k if k>0 else 0,clamp(k*2))
    else: put(im,'Follow @the_real.number',W/2,330,58,WHT,1,ease(t,50.4,.25))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.42*np.clip((np.hypot((xx-W/2)/W*1.0,(yy-H/2)/H*1.15)-.33)/.42,0,1)**1.6)[...,None]; GT=(1-.40*np.clip(1-yy/700,0,1)**1.2)[...,None]; DI=(np.random.default_rng(1).random((H,W,1),np.float32)-.5)
CUT=[c for c in C.values()]
def frame(t):
    im=shot(t)*VG
    if t>C['city'] and not C['cash']>t>C['deal'] and t<50.1: im=im*GT
    for c in(tAI+.02,C['plug'],tDb-.05):
        d=t-c
        if 0<=d<.14: im=im*(1-.5*(1-d/.14))+.5*(1-d/.14)*(np.array((.75,.88,1.),np.float32) if c==C['plug'] else .55)
    im=np.ascontiguousarray(im.astype(np.float32)); over(im,t)
    if t<50.15: caps(im,t)
    return np.clip(im*255+.5+DI,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='s':
        L=[cv2.resize(frame(float(x)),(360,640),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]
        while len(L)%6: L.append(np.zeros_like(L[0]))
        cv2.imwrite('es.png',np.vstack([np.hstack(L[i:i+6]) for i in range(0,len(L),6)])[...,::-1])
    elif sys.argv[1]=='1': cv2.imwrite(sys.argv[3],frame(float(sys.argv[2]))[...,::-1])
    else:
        a,b,o=int(sys.argv[2]),min(N,int(sys.argv[3])),sys.argv[4]; tmp=o.replace('.mp4','.tmp.mp4'); p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','12','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',tmp],stdin=subprocess.PIPE)
        for i in range(a,b):
            p.stdin.write(frame(i/30).tobytes())
            if i%60==0: print(i,flush=True)
        p.stdin.close(); p.wait()==0 and os.rename(tmp,o)
