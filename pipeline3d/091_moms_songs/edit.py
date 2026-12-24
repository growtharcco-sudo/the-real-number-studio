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
pass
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
                    if False:
                        k={'city':1/1500,'dam':1/2600,'pylon':1/4000}[n]; T=np.exp(-np.minimum(d,2500)*k)[...,None]; col=np.array({'city':(.05,.055,.115),'dam':(.03,.045,.10),'pylon':(.30,.16,.12)}[n],np.float32)
                        if n!='pylon':
                            for q in g: g[q]=g[q]*(T if q!='env' else np.where(d[...,None]>4000,1,T))
                            g['env']=g['env']+col*(1-T)*(d[...,None]<4000)
                    np.savez(cp,_z=d,**{k:v.astype(np.float16) for k,v in g.items()})
                q=3; dd=cv2.resize(d,(KW//q,KH//q),interpolation=cv2.INTER_AREA); dd=cv2.GaussianBlur(cv2.erode(dd,np.ones((3,3))),(0,0),1.6); 
                if n in('mic','apt','desk'): dd=np.full_like(dd,dict(mic=.42,apt=.355,desk=1.2)[n])
                if n=='shelf':
                    pk,rk,uk,dk=basis(*ks[i][:2]); fk=ks[i][2]/36*KH; hh,ww=dd.shape; X_,Y_=np.meshgrid((np.arange(ww)+.5)*q-KW/2,(np.arange(hh)+.5)*q-KH/2); dd=((.02-pk[1])/(dk[1]+rk[1]*X_/fk-uk[1]*Y_/fk)).astype(np.float32)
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
    def clean(s,i,w):
        im=s.mix(i,w)
        if getattr(s,'_cl',None) is not None and s._cl[0] is im: return s._cl[1]
        m=(s.spin_mask(i)>.02).astype(np.uint8); ys,xs=np.where(m); a,b,c,d=ys.min()-40,ys.max()+40,xs.min()-40,xs.max()+40; cr=(im[a:b,c:d]*255).astype(np.uint8); 
        k=s.K[i][2]; pk,rk,uk,dk=basis(k[0],k[1]); fk=k[2]/36*KH; X_,Y_=np.meshgrid(np.arange(c,d)+.5-KW/2,np.arange(a,b)+.5-KH/2); d3=[dk[e]+rk[e]*X_/fk-uk[e]*Y_/fk for e in range(3)]; tz=(.0196-pk[2])/d3[2]; gx=pk[0]+tz*d3[0]; gy=pk[1]+tz*d3[1]
        if not hasattr(Shot,'lab'): Shot.lab=cv2.GaussianBlur(cv2.imread('t_label.png')[...,::-1],(0,0),1.5).astype(np.float32)/255
        tx=cv2.remap(Shot.lab,((gx/.050/2+.5)*1600).astype(np.float32),((.5-gy/.050/2)*1600).astype(np.float32),cv2.INTER_AREA); ok=(m[a:b,c:d]==0)&(np.hypot(gx,gy)<.047); red=tx[...,1]<.35; A=[]
        for lo in(red,~red): z=ok&lo; A.append(np.median(im[a:b,c:d][z],0)/np.maximum(np.median(tx[z],0),1e-3))
        f=np.clip(np.where(red[...,None],tx*A[0],tx*A[1]),0,1).astype(np.float32); o=im.copy(); mm=m[a:b,c:d,None]; o[a:b,c:d]=o[a:b,c:d]*(1-mm)+f*mm; s._cl=(im,o); return o
    def spin_mask(s,i):
        if getattr(s,'_sm',None) is None:
            k=s.K[i][2]; pk,rk,uk,dk=basis(k[0],k[1]); fk=k[2]/36*KH; pr=lambda p:(lambda q:(q@rk/(q@dk)*fk+KW/2,-(q@uk)/(q@dk)*fk+KH/2))(np.array(p)-pk); m=np.zeros((KH,KW),np.float32); a=pr((0,0,.0196));b=pr((0,0,.0290)); wd=abs(pr(tuple(rk*.0052+np.array((0,0,.02))))[0]-pr((0,0,.02))[0])*2
            cv2.line(m,tuple(int(v) for v in a),tuple(int(v) for v in b),1.,int(wd)); s._sm=cv2.GaussianBlur(m,(0,0),3)
        return s._sm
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
        if getattr(s,'spin',None) is not None:
            d3=[dk[a]+rk[a]*u/fk-uk[a]*v/fk for a in range(3)]; tz=(.0196-pk[2])/np.minimum(d3[2],-1e-6); gx=pk[0]+tz*d3[0]; gy=pk[1]+tz*d3[1]; rr=np.hypot(gx,gy); m=np.clip((.0502-rr)/.0005,0,1)*(1-np.clip(cv2.remap(s.spin_mask(i),(u+KW/2).astype(np.float32),(v+KH/2).astype(np.float32),cv2.INTER_LINEAR)*1.3,0,1)); a=s.spin*2*math.pi*33.333/60; cx,sx=math.cos(a),math.sin(a); hx,hy=gx*cx-gy*sx,gx*sx+gy*cx
            q3=[hx-pk[0],hy-pk[1],.0196-pk[2]]; dz=sum(q3[b]*dk[b] for b in range(3)); u2=sum(q3[b]*rk[b] for b in range(3))/dz*fk; v2=-sum(q3[b]*uk[b] for b in range(3))/dz*fk; s.sp=(u2.astype(np.float32),v2.astype(np.float32),m.astype(np.float32))
        else: s.sp=None
        if s.n!='dc': u=cv2.GaussianBlur(u.astype(np.float32),(0,0),.8);v=cv2.GaussianBlur(v.astype(np.float32),(0,0),.8)
        err=np.hypot(X-uu,Y-vv)
        A=np.float32([[1/q,0,.5/q-.5],[0,1/q,.5/q-.5]]); up=lambda m:cv2.warpAffine(m.astype(np.float32),A,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        return up(u)+KW/2-.5,up(v)+KH/2-.5,up(err)
    def frame(s,k,w,zoom=1.,spin=None):
        s.spin=spin
        C=[x for x in CAMS[s.n]]; n=len(C); a=clamp(k)*(n-1); j=min(int(a),n-2); f=a-j; c0,c1=C[j],C[j+1]; L=lambda A,B:tuple(x+(y-x)*f for x,y in zip(A,B)); cam=(L(c0[0],c1[0]),L(c0[1],c1[1]),(c0[2]+(c1[2]-c0[2])*f)*zoom)
        if s.n=='dc': f=prog(f,.72,1)
        ids=[(0,1.)] if len(s.K)==1 else [(j,1-f),(j+1,f)]; acc=0;tw=0
        for i,q in ids:
            if q<.004: continue
            mx,my,er=s.warp(i,cam); im=cv2.remap(s.mix(i,w),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            if s.sp is not None:
                q_=3; A=np.float32([[1/q_,0,.5/q_-.5],[0,1/q_,.5/q_-.5]]); up=lambda m:cv2.warpAffine(m,A,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); m=up(s.sp[2])[...,None]; im2=cv2.remap(s.clean(i,w),up(s.sp[0])+KW/2-.5,up(s.sp[1])+KH/2-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); lo=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//12,H//12),interpolation=cv2.INTER_AREA),(0,0),5),(W,H)).mean(2,keepdims=True); im=im*(1-m)+im2*m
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
tN=[word('names',x) for x in('JONI','MILES','SHERYL')]; tK=word('co','150,000'); t8=word('math','$8,000'); tAp=word('why','TINY'); tR0=word('why','RENT'); tR=[word(k,'RENT') for k in('radio','movie','ad')]; t70=word('life','70'); tW=word('who','TWO'); t27=word('who','2027'); tP=word('price','$1.2'); tFr=word('free','FREE')
C=dict(shelf=5.25,mic=10.95,money=14.0,vinyl2=17.5,apt=tAp-.65,radio=24.42,movie=25.92,tv=27.28,piano=30.4,desk=35.3,vinyl3=43.1)
fl=lambda t,t0,d=.10:0. if t<t0 else (.9 if t<t0+.03 else .15 if t<t0+.07 else .75 if t<t0+.10 else .4 if t<t0+.13 else 1.)
ease=lambda t,a,d=.5:io(prog(t,a,a+d))
def shot(t):
    if t<C['shelf']: return Shot('vinyl').frame(.75*prog(t,-1.2,C['shelf']),dict(a=1.75*(.35+.65*ease(t,-.1,.5)),rim=1.9,env=1.8),spin=t)
    if t<C['mic']:
        w=dict(env=1.3); [w.__setitem__(f'r{i}',.72*fl(t,C['shelf']+.12+.20*i)) for i in range(5)]; return Shot('shelf').frame(prog(t,C['shelf'],C['mic'])*.5,w)
    if t<C['money']:
        w=dict(env=1.3*(.3+.7*ease(t,tN[0]-.1,.2)),rim=1.5); [w.__setitem__(f'n{i}',.9*fl(t,x-.08)) for i,x in enumerate(tN)]; return Shot('mic').frame(prog(t,C['mic'],C['money'])*.4,w)
    if t<C['vinyl2']: return Shot('money').frame(prog(t,C['money'],C['vinyl2'])*.7,dict(a=1.5,b=1.15*fl(t,t8-.1),rim=1.6,env=1.6))
    if t<C['apt']: return Shot('vinyl').frame(.3+.6*prog(t,C['vinyl2'],C['apt']),dict(a=1.75,rim=1.9,env=1.8),1.12,spin=t)
    if t<C['radio']:
        w=dict(a=1.3,rim=1.7,env=1.5); [w.__setitem__(f'w{i}',.42*fl(t,tAp-.05+.22*i)*(1+.7*math.exp(-max(0,t-tR0)*5)*(t>tR0))) for i in range(3)]; return Shot('apt').frame(.4*(1-prog(t,C['apt'],C['radio'])),w)
    if t<C['movie']: return Shot('radio').frame(.2+.6*prog(t,C['radio'],C['movie']),dict(a=.75*fl(t,C['radio']+.05),k=1.7,rim=1.6,env=1.6))
    if t<C['tv']: return Shot('movie').frame(.7*prog(t,C['movie'],C['tv']),dict(a=.85+.05*math.sin(t*31),k=.5,env=1))
    if t<C['piano']: return Shot('tv').frame(.7*prog(t,C['tv'],C['piano']),dict(a=(.62+.04*math.sin(t*47))*fl(t,C['tv']+.05),k=1.5,env=1.4))
    if t<C['desk']: return Shot('piano').frame(.75*prog(t,C['piano'],C['desk']),dict(a=.95+.13*math.sin(t*11)+.08*math.sin(t*23+1),k=1.25,rim=1.7,env=1.5))
    if t<C['vinyl3']: return Shot('desk').frame(.75*prog(t,C['desk'],C['vinyl3'])*.35,dict(p0=.75*fl(t,C['desk']+.18),p1=.75*fl(t,C['desk']+.62),env=.9))
    a=1. if t<48.35 else 1-.8*ease(t,48.35,.6); return Shot('vinyl').frame(.75-.5*prog(t,C['vinyl3'],TOT),dict(a=1.75*a,rim=1.9,env=1.8),spin=t)
def rent(im,t,t0,s='RENT',sz=250,y=360):
    k=prog(t,t0-.04,t0+.13)
    if k>0: put(im,s,W/2,y,sz,YEL,1.7-.7*back(k),clamp(k*2))
def over(im,t):
    if t<C['shelf']:
        k=back(prog(t,tP-.05,tP+.2)); put(im,'$1.2 BILLION',W/2,330,160,YEL,.8+.2*k if k>0 else 0,clamp(k*2)); put(im,'BUYOUT ANNOUNCED DEC 16, 2026',W/2,442,42,WHT,1,ease(t,tP+.3,.3),False)
    elif t<C['mic']:
        if t<tK-.12: put(im,'RESERVOIR MEDIA',W/2,330,104,WHT,1,ease(t,6.3,.25))
        else: k=out3(prog(t,tK-.1,tK+.8)); put(im,format(int(150000*k),',')+('+' if k>=1 else ''),W/2,330,200,YEL,1,prog(t,tK-.1,tK)); put(im,'SONG RIGHTS',W/2,455,56,WHT,1,ease(t,tK+.3,.3),False)
    elif t<C['money']:
        for i,(t0,n) in enumerate(zip(tN,('JONI MITCHELL','MILES DAVIS','SHERYL CROW'))):
            k=ease(t,t0-.06,.2); y=205+i*96
            if k>0: bar(im,72,y-33,80,y+31,YEL,k); put(im,n,104-50*(1-k),y,64,WHT,1,k,True,'l')
    elif t<C['vinyl2']:
        k=ease(t,14.5,.25)*(1-ease(t,t8-.25,.15)); put(im,'$1.2 BILLION / 150,000 SONGS',W/2,330,56,WHT,1,k); k=back(prog(t,t8-.05,t8+.2)); put(im,'$8,000',W/2,310,240,YEL,.8+.2*k if k>0 else 0,clamp(k*2)); put(im,'PER SONG, ROUGHLY',W/2,450,52,WHT,1,ease(t,t8+.25,.3),False)
    elif t<C['apt']: pass
    elif t<C['radio']: rent(im,t,tR0,sz=185,y=205)
    elif t<C['movie']: rent(im,t,tR[0])
    elif t<C['tv']: rent(im,t,tR[1],y=250)
    elif t<C['piano']: rent(im,t,tR[2],'BIG RENT',215,y=270)
    elif t<C['desk']:
        k=out3(prog(t,t70-.05,t70+.8)); put(im,'%d YEARS'%int(70*k),430,290,150,YEL,1,prog(t,t70-.05,t70+.1)); put(im,'AFTER THE SONGWRITER DIES',430,395,42,WHT,1,ease(t,t70+.6,.3),False)
    elif t<C['vinyl3']:
        k=ease(t,tW+.6,.3)*(1-ease(t,t27-.3,.2)); put(im,'ALREADY SHAREHOLDERS',W/2,320,78,WHT,1,k); k=back(prog(t,t27-.05,t27+.2)); put(im,'2027',W/2,310,230,YEL,.8+.2*k if k>0 else 0,clamp(k*2)); put(im,'EXPECTED TO CLOSE',W/2,445,50,WHT,1,ease(t,t27+.2,.3),False)
    else:
        rent(im,t,tFr,'$0',300,y=330) if t<47.75 else None
        k=ease(t,47.8,.25); put(im,'WHICH SONG WOULD YOU BUY?',W/2,320,76,YEL,1,k); put(im,'Follow @the_real.number',W/2,430,50,WHT,1,ease(t,48.1,.25))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.42*np.clip((np.hypot((xx-W/2)/W*1.0,(yy-H/2)/H*1.15)-.33)/.42,0,1)**1.6)[...,None]; GT=(1-.40*np.clip(1-yy/700,0,1)**1.2)[...,None]; DI=(np.random.default_rng(1).random((H,W,1),np.float32)-.5)
CUT=[c for c in C.values()]
def frame(t):
    im=shot(t)*VG*GT
    for c in tR+[tP-.03,t8-.03]:
        d=t-c
        if 0<=d<.14: im=im*(1-.35*(1-d/.14))+.35*(1-d/.14)*.45
    im=np.ascontiguousarray(im.astype(np.float32)); over(im,t)
    if t<47.95: caps(im,t)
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
