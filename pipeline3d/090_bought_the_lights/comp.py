import OpenEXR,numpy as np,cv2,sys,glob,os,pyoidn
def load(p):
    d={}
    for part in OpenEXR.File(p).parts:
        for n,c in part.channels.items(): d[n.replace('ViewLayer.','')]=c.pixels.astype(np.float32)
    return d
def groups(p,q='high'):
    d=load(p); al=np.clip(np.nan_to_num(d['Denoising Albedo']),0,1); no=np.clip(np.nan_to_num(np.dstack([d['Denoising Normal.'+a] for a in 'XYZ'])),-1,1); g={}
    for k,v in d.items():
        if k.startswith('Combined_'): g[k[9:]]=pyoidn.denoise(np.ascontiguousarray(np.clip(np.nan_to_num(v),0,5000)),np.ascontiguousarray(al),np.ascontiguousarray(no),hdr=True,quality=q)
    return g,d['Depth.Z'],d['Combined'][...,3]
def tm(x): # filmic curve with soft highlight desaturation
    x=np.maximum(x,0); L=x.max(2,keepdims=True); k=np.clip((L-.8)/6,0,1)**.6*.55; x=x*(1-k)+x.mean(2,keepdims=True)*k*1.25
    y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return np.clip(y,0,1)**(1/2.2)
if __name__=='__main__':
    ims=[]
    for p in sys.argv[2:]:
        g,z,a=groups(p); im=(tm(sum(g.values())*float(sys.argv[1]))*255).astype(np.uint8)[...,::-1]; im=cv2.resize(im,(360,640),interpolation=cv2.INTER_CUBIC); cv2.putText(im,os.path.basename(p),(8,20),0,.5,(0,255,255),1); ims.append(im)
    while len(ims)%6: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite('ps.png',np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]))
