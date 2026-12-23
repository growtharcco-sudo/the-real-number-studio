import __main__ as L
from __main__ import *
WARM=(1,.62,.28); COOL=(.35,.55,1)
def filament(cx,cz,g,s=1,hot=60):
    m=mat('fil'+g,(0,0,0),emit=(1,.42,.10),es=hot*.45); pts=[]
    for k in range(5):
        a0=k/5*2*math.pi
        up=k%2==0
        for i in range(15):
            u=i/14; z=(-.055+.11*u) if up else (.055-.11*u); a=a0+u*.35; rr=.021+.004*math.sin(u*math.pi); pts.append((cx[0]+rr*math.cos(a)*s,cx[1]+rr*math.sin(a)*s,cz+z*s))
    curve(pts,.00115*s,m,g)
def bulb(x,y,z,g,s=1,e=9):
    br=mat('brass',(.75,.5,.22),1,.28,noise=(60,.7,1.05)); bk=mat('bake',(.02,.018,.016),0,.35)
    pr=[(.0135,.0),(.0145,-.012),(.017,-.03),(.026,-.055),(.038,-.085),(.0455,-.115),(.046,-.14),(.040,-.166),(.027,-.186),(.012,-.196),(.0005,-.199)]
    pr=[(a*s,b*s) for a,b in pr]
    # smooth profile
    q=[]
    for i in range(len(pr)-1):
        p0=pr[max(0,i-1)];p1=pr[i];p2=pr[i+1];p3=pr[min(len(pr)-1,i+2)]
        for k in range(6):
            t=k/6; q.append(tuple(max(.0002,.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3)) if j==0 else .5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3) for j in(0,1)))
    q.append(pr[-1]); lathe(q,(x,y,z),glass('bulbg',(1,.97,.92),1.3),96)
    sk=[(.0142,-.002),(.0142,.004)]
    for i in range(5): zz=.004+i*.0045; sk+=[(.0155,zz+.0011),(.0142,zz+.0034)]
    sk+=[(.0142,.028),(.0215,.029),(.0225,.032),(.0225,.066),(.019,.074),(.008,.080),(.0045,.092),(.0002,.092)]
    lathe([(a*s,b*s) for a,b in sk],(x,y,z),br,72); curve([(x,y,z+.09*s),(x,y,z+.5),(x+.002,y,z+3)],.0032*s,bk)
    w=mat('wire',(.6,.55,.5),1,.3); lathe([(.0002,-.052),(.0045,-.052),(.0055,-.03),(.011,-.004)],(x,y,z),glass('bulbg'),32) if s==1 else None
    for d in(-1,1): curve([(x+d*.003*s,y,z-.045*s),(x+d*.006*s,y,z-.055*s),(x+d*.021*s,y,z-.066*s)],.0006*s,w)
    filament((x,y),z-.118*s,g,s); point((x,y,z-.118*s),e,.016*s,WARM,g)
def s_bulb():
    world((.10,.16,.32),.05); con=mat('conc',(.20,.19,.185),0,.8,noise=(3.2,.45,1.35),bump=.9,bs=9)
    box((0,.62,0),(6,.1,5),con); bulb(0,0,.07,'a',1,3.2)
    for i,(x,y,z) in enumerate([(-.30,.30,.24),(.27,.38,.12),(-.17,.46,-.20),(.36,.18,-.26),(-.40,.12,-.12)]): bulb(x,y,z,'b',1,2.6)
    area((-.7,-.3,.5),(0,0,0),1.6,.35,COOL,'rim'); area((.6,.2,-.3),(0,0,-.05),.5,.25,COOL,'rim')
    return [((.02,-.60,-.015),(0,0,-.03),62,2.2,(0,-.02,-.05)),((-.05,-.50,-.02),(0,0,-.035),62,2.2,(0,-.02,-.05))]
def winmat(n,seed,col):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; k=t.links.new
    g=N('ShaderNodeNewGeometry'); sp=N('ShaderNodeSeparateXYZ'); k(g.outputs['Position'],sp.inputs[0]); ns=N('ShaderNodeSeparateXYZ'); k(g.outputs['Normal'],ns.inputs[0])
    def ma(op,a,b_=None,c=None):
        q=N('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: k(v,q.inputs[i])
        return q.outputs[0]
    nx=ma('ABSOLUTE',ns.outputs[0]); u=ma('ADD',ma('MULTIPLY',sp.outputs[1],nx),ma('MULTIPLY',sp.outputs[0],ma('SUBTRACT',1,nx)))
    fu=ma('DIVIDE',u,2.6); fv=ma('DIVIDE',sp.outputs[2],3.6); a=ma('FRACT',fu); c=ma('FRACT',fv)
    win=ma('MULTIPLY',ma('MULTIPLY',ma('GREATER_THAN',a,.16),ma('LESS_THAN',a,.86)),ma('MULTIPLY',ma('GREATER_THAN',c,.24),ma('LESS_THAN',c,.80)))
    win=ma('MULTIPLY',win,ma('LESS_THAN',ma('ABSOLUTE',ns.outputs[2]),.5))
    oi=N('ShaderNodeObjectInfo'); cm=N('ShaderNodeCombineXYZ'); k(ma('FLOOR',fu),cm.inputs[0]); k(ma('FLOOR',fv),cm.inputs[1]); k(ma('ADD',ma('MULTIPLY',oi.outputs['Random'],99.),ma('MULTIPLY',nx,7)),cm.inputs[2]); wn=N('ShaderNodeTexWhiteNoise'); k(cm.outputs[0],wn.inputs[0])
    cf=N('ShaderNodeCombineXYZ'); k(ma('FLOOR',fv),cf.inputs[1]); k(ma('MULTIPLY',oi.outputs['Random'],77.),cf.inputs[2]); wf=N('ShaderNodeTexWhiteNoise'); k(cf.outputs[0],wf.inputs[0])
    lit=ma('GREATER_THAN',ma('ADD',wn.outputs[0],ma('MULTIPLY',wf.outputs[0],.35)),.93); br=ma('POWER',wn.outputs[0],2.); cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(1,.50,.18,1); e[1].color=(.75,.86,1,1); e[1].position=.95; q=cr.color_ramp.elements.new(.7); q.color=(1,.70,.38,1); wc=N('ShaderNodeSeparateColor'); k(wn.outputs[1],wc.inputs[0]); k(wc.outputs[1],cr.inputs[0]); k(cr.outputs[0],b.inputs['Emission Color']); k(ma('MULTIPLY',ma('MULTIPLY',win,lit),ma('MULTIPLY',br,2.6)),b.inputs['Emission Strength'])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; k(win,mx.inputs[0]); mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(.01,.013,.02,1); k(mx.outputs[2],b.inputs['Base Color']); k(ma('SUBTRACT',.75,ma('MULTIPLY',win,.62)),b.inputs['Roughness']); return m
def city(gs=5,cx=0,cy=0,far=1500):
    r=random.Random(11); ms=[winmat(f'w{i}',i,c) for i,c in enumerate([(.10,.10,.11),(.16,.14,.12),(.07,.08,.10),(.20,.18,.16)])]; roof=mat('roof',(.05,.05,.055),0,.85)
    asp=mat('asph',(.022,.022,.026),0,.32,noise=(.05,.6,1.5)); box((0,700,-1),(5000,5000,2),asp)
    st=64; red=mat('red',(0,0,0),emit=(1,.05,.02),es=60)
    for ix in range(-9,10):
        for iy in range(0,24):
            x=ix*st;y=iy*st; g='c%d'%min(gs-1,int(iy/24*gs*1.35)); dn=math.exp(-((ix*.9)**2+(iy-10)**2*.5)/60)
            for q in range(r.choice((1,2,2,4))):
                w=r.uniform(18,26);d=r.uniform(18,26);h=r.uniform(18,60)+dn*r.random()**1.6*300; px=x+r.uniform(-12,12);py=y+r.uniform(-12,12); m=r.choice(ms)
                box((px,py,h/2),(w,d,h),m,g=g); box((px,py,h+.6),(w+.6,d+.6,1.2),roof)
                if h>90 and r.random()<.7: hh=h*r.uniform(1.08,1.25); box((px,py,(h+hh)/2),(w*.62,d*.62,hh-h),m,g=g); box((px,py,hh+.6),(w*.64,d*.64,1.2),roof); h=hh
                for _ in range(3): box((px+r.uniform(-5,5),py+r.uniform(-5,5),h+2.6),(r.uniform(2,5),r.uniform(2,5),r.uniform(2,4)),roof)
                if h>200: cyl((px,py,h+18),.5,34,roof,seg=8); sph((px,py,h+35),1.1,red,g)
    sl=mat('street',(0,0,0),emit=(1,.55,.2),es=26); hl=mat('head',(0,0,0),emit=(1,.92,.8),es=60); tl=mat('tail',(0,0,0),emit=(1,.05,.02),es=40)
    V_=[[],[],[]];F_=[[],[],[]]
    def qd(k,x,y,z,s):
        i=len(V_[k]); V_[k]+=[(x-s,y-s,z),(x+s,y-s,z),(x+s,y+s,z),(x-s,y+s,z),(x-s,y,z-s),(x+s,y,z-s),(x+s,y,z+s),(x-s,y,z+s)]; F_[k]+=[(i,i+1,i+2,i+3),(i+4,i+5,i+6,i+7)]
    for ix in range(-10,10):
        X=ix*st+32
        for j in range(0,int(24*st/22)): qd(0,X-7,j*22-20,8,.55); qd(0,X+7,j*22-9,8,.55)
        for j in range(110): y=r.uniform(-60,1500); s=r.choice((-1,1)); qd(1 if s<0 else 2,X+s*3+r.uniform(-1,1),y,1.0,.42)
    for k,m in enumerate((sl,hl,tl)): mesh(V_[k],F_[k],m,g='st')
def s_city():
    world((.045,.07,.16),.55); city(); area((900,2600,500),(0,500,0),9e6,900,(1,.42,.22),'env')
    return [((-20,-400,300),(10,420,70),38),((25,-260,265),(10,420,70),38)]
def s_meter():
    world((.10,.16,.32),.22); sd=mat('siding',(.36,.42,.46),0,.6,noise=(5,.75,1.12),bump=.25,bs=40); gm=mat('galv',(.42,.44,.46),1,.42,noise=(14,.65,1.1),bump=.1,bs=30); al=mat('alu',(.7,.7,.72),1,.25)
    for i in range(16): box((0,.03,-1.2+i*.16),(4,.018,.172),sd,.003,(math.radians(5),0,0))
    box((0,-.045,-.03),(.31,.12,.50),gm,.012); cyl((0,-.112,.03),.118,.03,al,(math.pi/2,0,0),96,.004); tor((0,-.128,.03),.107,.008,al,(math.pi/2,0,0))
    cyl((0,-.1335,.03),.099,.002,mat('mfw',(.72,.72,.69),0,.4),(math.pi/2,0,0),96); bpy.ops.mesh.primitive_plane_add(size=.136,location=(0,-.135,.03),rotation=(math.pi/2,0,0)); fin(bpy.context.object,mat('mf',tex='t_meter.png',rough=.4))
    cyl((0,-.142,.0265),.052,.0016,mat('disc',(.8,.8,.82),1,.18),seg=96)
    lathe([(.100,0),(.101,.035),(.097,.056),(.084,.069),(.060,.076),(.030,.079),(.0003,.080)],(0,-.128,.03),glass('dome',(1,1,1),1.5),96,(math.pi/2,0,0))
    cyl((0,-.05,.75),.032,1.05,gm); cyl((0,-.05,.235),.040,.05,gm,bev=.004); cyl((.07,-.05,-.75),.022,1.0,gm)
    for x in(-.12,.12):
        for z in(-.25,.19): cyl((x,-.107,z),.008,.006,al,(math.pi/2,0,0),6)
    pass
    spot((.75,-.9,1.1),(0,0,-.02),75,44,WARM,'a',.06); area((-1.2,-1.0,.6),(0,0,0),7,.8,COOL,'rim'); area((.3,-1.4,.2),(0,-.1,.03),1.2,.3,(1,.9,.8),'a')
    return [((.34,-1.42,.20),(0,-.08,.03),70,4,(0,-.14,.03)),((.22,-1.16,.13),(0,-.08,.025),70,3.5,(0,-.14,.03))]
def chair(x,y,rz,lt):
    c,s=math.cos(rz),math.sin(rz); P=lambda a,b,z:(x+a*c-b*s,y+a*s+b*c,z); ch=mat('chrome',(.6,.6,.62),1,.15)
    box(P(0,0,.50),(.56,.54,.11),lt,.045,(0,0,rz)); box(P(0,.27,.92),(.54,.10,.78),lt,.045,(math.radians(-7)*c,math.radians(-7)*s,rz))
    for i in range(3): box(P(0,.215-.0+.012*i,.70+i*.2),(.50,.03,.17),lt,.014,(math.radians(-7)*c,math.radians(-7)*s,rz))
    for a in(-.31,.31): box(P(a,.02,.70),(.06,.38,.045),lt,.018,(0,0,rz)); box(P(a,.12,.58),(.025,.03,.24),ch,.005,(0,0,rz))
    cyl(P(0,0,.25),.03,.42,ch)
def s_board():
    world((.05,.08,.16),.5); wd=mat('wood',(.11,.034,.016),0,.16,noise=(2.4,.55,1.5),coat=.8); lt=mat('leath',(.022,.020,.020),0,.38,bump=.35,bs=90); fl=mat('carp',(.035,.036,.042),0,.9,bump=.4,bs=120); br=mat('brs',(.62,.47,.25),0,.45); wh=mat('paper2',(.82,.81,.78),0,.6); bk=mat('blk',(.015,.015,.015),0,.4)
    box((0,3,-.02),(16,16,.04),fl); box((0,2.2,.74),(1.5,6.6,.07),wd,.02); box((0,2.2,.36),(.7,5.4,.70),mat('dk',(.02,.018,.017),0,.4),.02); wl=mat('panel',(.06,.045,.035),0,.45,noise=(2,.7,1.2))
    for i in range(12): box((2.75,-1.2+i*.72,1.6),(.06,.70,3.4),wl,.008)
    box((0,6.6,-.5),(8,.12,1.4),bk)
    for x in(-2.7,-1.35,0,1.35,2.7): box((x,6.55,1.7),(.07,.12,3.2),bk)
    names=['BLACKROCK GIP','EQT','CALPERS','QATAR QIA']
    for i,n in enumerate(names):
        y=.55+i*1.32; chair(1.22,y,-math.pi/2,lt); g='p%d'%i
        rz=-math.pi/2+math.radians(26); box((.22,y-.06,.80),(.40,.012,.105),br,.004,(math.radians(-42),0,math.radians(-40))); 
        t=text(n,(0,0,0),.046 if len(n)>8 else .062,bk,ext=.0006); t.matrix_world=Matrix.Translation((.22,y-.06,.80))@Matrix.Rotation(math.radians(-40),4,'Z')@Matrix.Rotation(math.radians(-42),4,'X')@Matrix.Translation((0,-.0075,0))@Matrix.Rotation(math.pi/2,4,'X')
        box((.50,y+.28,.778),(.22,.30,.004),wh,0,(0,0,.1)); curve([(.42,y+.20,.786),(.47,y+.34,.786)],.0042,bk); box((.62,y-.2,.79),(.24,.32,.022),lt,.006,(0,0,-.05))
        cyl((.25,y+.34,.835),.034,.115,glass('tumbler',(.96,.98,1),1.6),seg=40); cyl((.25,y+.34,.805),.031,.05,glass('water',(.9,.95,1),2),seg=40)
        cyl((.35,y,2.45),.075,.16,bk); cyl((.35,y,3.0),.008,1,bk,seg=10); spot((.45,y,2.36),(.60,y,.75),330,84,(1,.80,.55),g,.05,.8); point((1.0,y,1.75),16,.12,(1,.82,.6),g); sph((.35,y,2.385),.055,mat('lamp'+g,(0,0,0),emit=(1,.75,.45),es=14),g,(1,1,.3)); chair(-1.22,y,math.pi/2,lt)
    # city outside
    m=mat('out',(0,0,0)); t=m.node_tree; x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(L.D+'backdrop.png'); t.links.new(x.outputs[0],t.nodes['Principled BSDF'].inputs['Emission Color']); t.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.3
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,13,2.2),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.scale=(9,16,1); fin(o,m,'env'); box((0,6.6,1.7),(8,.01,3.4),glass('pane',(.8,.85,.9),.8)); area((-1.5,7.5,2.5),(0,3,.7),22,3,COOL,'env')
    return [((-1.15,-1.35,1.62),(.62,2.0,.98),30),((-.95,-.90,1.52),(.64,2.0,.98),30)]
def strapmesh():
    me=bpy.data.meshes.new('strap'); a,b,c=.156/2,.0663/2,.0110/2; vs=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]; fs=[(4,5,6,7),(3,2,1,0),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]; me.from_pydata(vs,[],fs); u=me.uv_layers.new(); 
    for p in me.polygons:
        for li,uv in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): u.data[li].uv=uv
    for f in('t_top.png','t_side.png','t_end.png'): me.materials.append(mat('s'+f,tex=f,rough=.75))
    for i,p in enumerate(me.polygons): p.material_index=0 if i<2 else 1 if i<4 else 2
    return me
def pile(me,x0,y0,nx,ny,nz,rot=0,extra=0):
    r=random.Random(nx*100+nz); c,s=math.cos(rot),math.sin(rot)
    for k in range(nz+1):
        for i in range(nx):
            for j in range(ny):
                if k==nz and r.random()>extra: continue
                a=(i-(nx-1)/2)*.160+r.uniform(-.0022,.0022);b=(j-(ny-1)/2)*.0695+r.uniform(-.0016,.0016); o=bpy.data.objects.new('s',me); o.location=(x0+a*c-b*s,y0+a*s+b*c,.0056+k*.01115); o.rotation_euler=(0,0,rot+r.gauss(0,.014)); bpy.context.collection.objects.link(o)
def s_cash():
    world((.06,.09,.16),.10); tb=mat('marble',(.018,.018,.021),0,.10,noise=(3,.4,2.2)); box((0,.5,-.03),(5,5,.06),tb); box((0,2.2,1),(6,.05,3),mat('bw',(.035,.034,.04),0,.7,noise=(1.5,.6,1.3))); me=strapmesh()
    # volumes in proportion: 10.7 vs 24.4 -> 2x4x11=88 vs 3x5x13.4=201 (ratio .438)
    pile(me,-.235,-.02,2,4,11,.13); pile(me,.215,.26,3,5,13,-.16,.4)
    for x,y,a in((-.05,-.23,.5),(.34,-.16,-.4),(.10,-.12,1.1)): o=bpy.data.objects.new('s',me); o.location=(x,y,.0056); o.rotation_euler=(0,0,a); bpy.context.collection.objects.link(o)
    spot((-.45,-.5,1.25),(-.235,-.02,.05),62,30,(1,.86,.66),'a',.05,.6); spot((.60,-.35,1.35),(.215,.26,.07),120,36,(1,.86,.66),'b',.05,.6); area((-.9,1.2,.7),(0,.1,.05),9,.7,COOL,'rim')
    return [((-.02,-1.62,.58),(.075,.09,.06),46,4,(0,.0,.08)),((.10,-1.42,.50),(.075,.10,.06),46,4,(0,.05,.08))]
def s_deal():
    world((.06,.09,.16),.12); wd=mat('wood',(.10,.045,.02),0,.22,noise=(2.4,.55,1.5),coat=.6); box((0,0,-.02),(3,3,.04),wd)
    vs=[];fs=[];n=24
    for j in range(n+1):
        for i in range(n+1): u=i/n;v=j/n; vs.append(((u-.5)*.21,(v-.5)*.297,.0012+.006*max(0,u-.72)**2*12*max(0,.45-v)*2))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    o=mesh(vs,fs,mat('deal',tex='t_deal.png',rough=.7),(0,0,.0006),(0,0,.06),True); u=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: vi=o.data.loops[li].vertex_index; u.data[li].uv=((vi%(n+1))/n,(vi//(n+1))/n)
    box((.012,-.012,.0003),(.21,.297,.0006),mat('paper3',(.8,.79,.75)),0,(0,0,-.03)); bk=mat('penb',(.012,.012,.016),0,.12,coat=1); gd=mat('gold',(.85,.6,.25),1,.16)
    def ax(p,q,r1,r2,m): d=V(q)-V(p); o=cyl((V(p)+V(q))/2,r1,d.length,m,d.to_track_quat('Z','Y').to_euler(),48,0,None,r2)
    A=V((.052,-.062,.0068));Bv=V((.135,.028,.0068)); dd=(Bv-A).normalized(); ax(A,A+dd*.018,.0005,.0032,gd); ax(A+dd*.018,A+dd*.034,.0042,.0050,bk); ax(A+dd*.034,A+dd*.037,.0056,.0056,gd); ax(A+dd*.037,A+dd*.125,.0060,.0052,bk); ax(A+dd*.125,A+dd*.128,.0053,.0053,gd)
    spot((.32,.30,.55),(0,.02,0),7.5,46,(1,.80,.56),'a',.035,.8); area((-.5,.3,.3),(0,0,0),.7,.3,COOL,'rim'); cyl((.145,.135,.05),.040,.10,mat('mug',(.03,.03,.035),0,.25,coat=.5),bev=.003)
    return [((-.03,-.27,.36),(-.002,.052,.0),50,5.6,(.0,.055,0)),((-.015,-.21,.315),(.0,.050,.0),50,5.6,(.0,.055,0))]
def tower(x,y,h,m,rz=0):
    c,s=math.cos(rz),math.sin(rz); P=lambda a,b,z:(x+a*c-b*s,y+a*s+b*c,z*h); E=[]; w=lambda z:.115*(1-z/.62)+.020 if z<.62 else .020
    zs=[0,.14,.27,.38,.47,.55,.62,.70,.78,.86,.93,1.0]
    for i in range(len(zs)-1):
        a,b=w(zs[i])*h,w(zs[i+1])*h; q=[(-1,-1),(1,-1),(1,1),(-1,1)]
        if i==len(zs)-2: b=0
        for k in range(4):
            u,v=q[k],q[(k+1)%4]; A=P(u[0]*a,u[1]*a,zs[i]);B_=P(u[0]*b,u[1]*b,zs[i+1]);C=P(v[0]*a,v[1]*a,zs[i]);D_=P(v[0]*b,v[1]*b,zs[i+1]); E+=[(A,B_,.13),(A,D_,.06),(C,B_,.06),(B_,D_,.06)]
    tips=[]
    for z,l in((.66,.20),(.78,.25),(.90,.17)):
        for sd in(-1,1): t=P(sd*l*h,0,z); E+=[(P(sd*.02*h,-.02*h,z),t,.08),(P(sd*.02*h,.02*h,z),t,.08),(P(sd*.02*h,0,z+.055),t,.07)]; tips.append((t[0],t[1],t[2]-2.6)); E+=[(t,tips[-1],.12)]
    for a,b,r in E: curve([a,b],r,m,poly=True)
    tips.append(P(0,0,1)); return tips
def s_pylon():
    world(None,.16,sky=(1.6,6,3.0)); st=mat('steel',(.10,.105,.115),.6,.5); gr=mat('field',(.030,.026,.016),0,.95,noise=(.02,.5,1.8),bump=1,bs=.6)
    vs=[];fs=[];n=90;r=random.Random(2)
    for j in range(n+1):
        for i in range(n+1): x=(i/n-.5)*2600;y=j/n*3200-120; vs.append((x,y,math.sin(x*.006+1)*7+math.sin(y*.004+x*.002)*10-6+max(0,y-1500)*.03+r.uniform(-.25,.25)))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    mesh(vs,fs,gr,smooth=True); wr=mat('wire2',(.03,.03,.035),.7,.4); pv=None
    for i in range(7):
        y=40+i*230; x=-34+i*34+(i*i)*2.2; t=tower(x,y,58,st,-.16-.02*i); 
        if pv:
            for a,b in zip(pv,t): A=V(a);Bv=V(b); curve([tuple(A.lerp(Bv,k/12)-V((0,0,9*4*(k/12)*(1-k/12)))) for k in range(13)],.075+.02*i,wr,poly=True)
        else:
            for b in t: A=V(b)+V((-70,-260,6)); Bv=V(b); curve([tuple(A.lerp(Bv,k/12)-V((0,0,9*4*(k/12)*(1-k/12)))) for k in range(13)],.075,wr,poly=True)
        pv=t
    return [((6,-105,3.2),(-6,60,37),30)]
SUNROT=0
def HD_(n):
    for r,_,f in os.walk(L.HD):
        for x in f:
            if x.startswith(n) and x.endswith(('.exr','.hdr')): return os.path.join(r,x)
def s_dc():
    world((.05,.08,.16),.02); fl=mat('dcf',(.16,.17,.19),0,.09,noise=(1.2,.8,1.15)); bk=mat('rack',(.014,.015,.018),.3,.35); bk2=mat('rack2',(.028,.030,.034),.5,.42); gap=mat('gap',(.01,.01,.01),0,.6); wl=mat('dcw',(.10,.105,.115),0,.6); L_=26
    box((0,L_/2,-.02),(6,L_+4,.04),fl); box((0,L_/2,3.05),(6,L_+4,.04),wl); box((0,L_+.6,1.5),(6,.05,3.1),wl)
    for i in range(int(L_/.6)+4): box((0,-1+i*.6,.0008),(3,.006,.0016),gap)
    for x in(-.6,0,.6): box((x,L_/2,.0008),(.006,L_+4,.0016),gap)
    r=random.Random(5); led=[mat('led%d'%k,(0,0,0),emit=c,es=e) for k,(c,e) in enumerate((((.10,.45,1),42),((.10,1,.45),30),((1,.42,.06),30),((.10,.45,1),42)))]; Vx=[[] for _ in led];Fx=[[] for _ in led]
    strip=mat('stripl',(0,0,0),emit=(.12,.42,1),es=9)
    for sd in(-1,1):
        X=sd*1.02
        for i in range(int(L_/.62)):
            y=.1+i*.62; box((sd*1.50,y,1.10),(.96,.60,2.20),bk,.008)
            for u in range(21):
                z=.14+u*.097; box((X+sd*.004,y,z),(.03,.53,.084),bk2 if r.random()<.7 else bk,.004)
                for q in range(r.choice((3,5,8,10))):
                    k=r.choice((0,0,0,1,1,2,3)); yy=y-.24+q*.021+(.0 if u%3 else .24); s=.0042; i0=len(Vx[k]); xx=X-sd*.0125; Vx[k]+=[(xx,yy-s*1.4,z-s),(xx,yy+s*1.4,z-s),(xx,yy+s*1.4,z+s),(xx,yy-s*1.4,z+s)]; Fx[k].append((i0,i0+1,i0+2,i0+3))
            box((X-sd*.004,y+.302,1.10),(.008,.010,2.1),strip,g='s%d'%min(4,int(y/L_*5)))
        box((sd*1.3,L_/2,2.62),(.5,L_+2,.05),bk2)
        for c in range(6): curve([(sd*(1.12+c*.07),-1,2.67),(sd*(1.12+c*.07),L_+.5,2.67)],.022,mat('cab%d'%c,[(.02,.10,.35),(.5,.22,.02),(.02,.02,.02)][c%3],0,.4))
    for k,m in enumerate(led): mesh(Vx[k],Fx[k],m,g='l%d'%(k%3))
    for i in range(10): y=1.3+i*2.6; g='s%d'%min(4,i//2); box((0,y,3.0),(.34,1.7,.03),mat('pan',(0,0,0),emit=(.80,.90,1),es=7),g=g); area((0,y,2.97),(0,y,0),26,.34,(.80,.90,1),g,1.7)
    return [((.10,-.55+k*1.15,1.42),(0,12+k*1.15,1.22),24) for k in range(5)]
def s_dam():
    world((.05,.075,.17),.30); con=mat('dam',(.40,.38,.34),0,.8,noise=(.035,.62,1.15),bump=.3,bs=.5); rk=mat('rock',(.13,.085,.06),0,.95,noise=(.02,.45,1.5),bump=1,bs=.25); wt=mat('wat',(.006,.014,.02),0,.06,bump=.25,bs=.25)
    R0=150;n=64;pr=[(0,0),(-14,40),(-24,90),(-31,140),(-36,180),(-38,205),(-38,221),(-50,221),(-50,0)]; vs=[];fs=[]
    for i in range(n+1):
        a=math.radians(-62+124*i/n)
        for d,z in pr: rr=R0-d*1.0; vs.append((math.sin(a)*rr,260-math.cos(a)*(R0*1.0-0)+(0) + (R0-rr)*-math.cos(a)*0+ (math.cos(a)*(R0-rr)),z))
    k=len(pr)
    for i in range(n):
        for j in range(k-1): a=i*k+j; fs.append((a,a+k,a+k+1,a+1))
    mesh(vs,fs,con,smooth=False)
    lm=mat('wl',(0,0,0),emit=(1,.72,.38),es=60)
    for i in range(2,n-1,3): a=math.radians(-62+124*i/n); rr=R0+37; x=math.sin(a)*rr;y=260-math.cos(a)*R0+math.cos(a)*-37; sph((x,y,228),1.1,lm,'a'); cyl((x,y,224),.3,8,con,seg=8)
    from mathutils import noise as nz
    for sd in(-1,1):
        vs=[];fs=[];nu,nv=110,70
        for j in range(nv+1):
            for i in range(nu+1):
                y=-420+i/nu*900; h=j/nv*330; p=V((sd*3+h*.012,y*.012,h*.014)); d=(nz.fractal(p,1.0,2.1,6)*34+nz.fractal(p*3.2,1,2,4)*9); step=math.floor(h/26)*5; vs.append((sd*(118+h*.30+step+d+max(0,-y-60)*.10),y,h-4+d*.2))
        for j in range(nv):
            for i in range(nu): a=j*(nu+1)+i; fs.append((a,a+1,a+nu+2,a+nu+1))
        mesh(vs,fs,rk)
    box((0,-100,-2),(900,900,4),wt); ph=mat('ph',(.35,.33,.30),0,.8); 
    for sd in(-1,1):
        box((sd*62,40,11),(26,120,22),ph,.4)
        for i in range(9): box((sd*48.9,-12+i*13,12),(.3,5,9),mat('pw',(0,0,0),emit=(1,.70,.34),es=9),g='a')
    for x in(-120,-60,0,60,120): spot((x*.8,-70,5),(x*1.15,150,150),1.5e6,74,(1,.74,.44),'a',3,1)
    for sd in(-1,1): spot((sd*60,-160,8),(sd*190,60,130),1.2e6,80,(1,.62,.34),'b',4,1)
    area((-500,-300,700),(0,150,60),9e6,300,COOL,'env')
    return [((60,-420,120),(0,150,112),34),((30,-370,112),(0,150,112),34)]
def s_plug(dist=0.0):
    world((.08,.12,.22),.14); wall=mat('paint',(.30,.33,.36),0,.75,bump=.35,bs=160); wp=mat('wplast',(.80,.79,.75),0,.28,coat=.3); dk=mat('slot',(.004,.004,.004),0,.8); bk=mat('pblk',(.018,.018,.020),0,.42,bump=.12,bs=260); br=mat('prong',(.78,.62,.34),1,.22); sc=mat('screw',(.6,.6,.6),1,.3)
    box((0,.05,0),(3,.1,3),wall); box((0,-.003,0),(.072,.006,.116),wp,.0028)
    for z in(-.0195,.0195):
        cyl((0,-.0068,z),.0172,.0035,wp,(math.pi/2,0,0),72,.0008)
        for x,h in((-.0064,.0088),(.0064,.0072)): box((x,-.0084,z+.003),(.0016,.002,h),dk)
        cyl((0,-.0084,z-.0080),.0026,.002,dk,(math.pi/2,0,0),24)
    cyl((0,-.0068,0),.0028,.0022,sc,(math.pi/2,0,0),24); box((0,-.0081,0),(.0045,.0006,.0006),dk,0,(0,.6,0))
    z=.0195;y=-.0086-dist
    for x,h in((-.0064,.0078),(.0064,.0064)): box((x,y-.0+.0085,z+.003),(.0013,.0175,h),br,.0003)
    cyl((0,y+.0085,z-.0080),.0022,.0175,br,(math.pi/2,0,0),24)
    box((0,y-.0100,z-.001),(.0265,.018,.0270),bk,.0052); 
    for i in range(5): box((0,y-.0205-i*.0032,z-.001),(.0190-i*.0018,.0018,.0195-i*.0018),bk,.0008)
    curve([(0,y-.018,z-.001),(0,y-.040,z-.002),(.004,y-.058,z-.018),(.012,y-.062,z-.06),(.02,y-.045,z-.12),(.03,y-.04,z-.3)],.0034,bk)
    spot((.22,-.30,.24),(0,0,.01),2.6,34,(1,.84,.64),'a',.018,.8); area((-.22,-.12,.04),(0,-.02,.01),.30,.10,COOL,'rim'); point((0,-.0135-dist*.5,z+.012),.012,.003,(.35,.65,1),'z')
    return [((.105,-.170,.066),(.004,-.016,.006),50,6.3,(0,-.018,.018)),((.092,-.150,.058),(.003,-.016,.008),50,6.3,(0,-.018,.018))]
def s_bill():
    world((.07,.11,.22),.18); wd=mat('oak',(.26,.145,.07),0,.38,noise=(2.6,.62,1.3),coat=.15); box((0,.3,-.02),(2.4,1.8,.04),wd,.004); box((0,1.6,.6),(5,.05,3),mat('kw',(.20,.19,.17),0,.8)); 
    vs=[];fs=[];n=30
    for j in range(n+1):
        for i in range(n+1): u=i/n;v=j/n; vs.append(((u-.5)*.21,(v-.5)*.297,.0012+.0055*abs(math.sin(v*math.pi*3))**6*0+.004*math.exp(-((v-.335)/.02)**2)+.004*math.exp(-((v-.665)/.02)**2)))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    o=mesh(vs,fs,mat('billp',tex='t_bill.png',rough=.7),(0,0,.0006),(0,0,-.10),True); u=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: vi=o.data.loops[li].vertex_index; u.data[li].uv=((vi%(n+1))/n,(vi//(n+1))/n)
    box((-.205,.03,.001),(.23,.11,.002),mat('env2',(.78,.75,.68),0,.7),0,(0,0,.4)); cr=mat('cer',(.72,.70,.66),0,.22,coat=.5); lathe([(.0002,.006),(.034,.006),(.036,.092),(.040,.094),(.0405,.090),(.039,.004),(.030,0),(.0002,0)],(.150,.175,0),cr,64); lathe([(.0002,.080),(.0355,.080)],(.150,.175,0),mat('cof',(.02,.009,.004),0,.06),48); curve([(.188,.178,.078),(.215,.18,.075),(.218,.18,.045),(.188,.178,.025)],.0055,cr)
    ba=mat('lbr',(.55,.38,.18),1,.28); cyl((-.13,.36,.008),.075,.016,ba,bev=.003); cyl((-.13,.36,.17),.006,.32,ba); sh=mat('shade',(.85,.74,.56),0,.8,emit=(1,.60,.28),es=1.5); lathe([(.105,.27),(.075,.42)],(-.13,.36,0),sh,72); L.grp(bpy.context.collection.objects[-1],'a'); point((-.13,.36,.33),6,.03,(1,.66,.34),'a'); spot((-.10,.30,.60),(.0,.02,0),3.4,64,(1,.72,.42),'a',.04,.9)
    bk=mat('pen2',(.02,.05,.16),0,.25); curve([(.085,-.10,.0052),(.125,.02,.0052)],.0042,bk); area((.9,.4,.8),(0,0,0),1.6,.4,COOL,'rim')
    return [((.02,-.36,.40),(.0,.065,.02),50,3.5,(0,.0,0)),((.01,-.29,.335),(.0,.055,.01),50,3.5,(0,.01,0))]
SCENES=dict(bulb=s_bulb,city=s_city,meter=s_meter,board=s_board,cash=s_cash,deal=s_deal,pylon=s_pylon,dc=s_dc,dam=s_dam,plug=s_plug,plug0=lambda:s_plug(.016),bill=s_bill)
