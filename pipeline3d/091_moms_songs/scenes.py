import __main__ as L
from __main__ import *
WARM=(1,.62,.28); COOL=(.35,.55,1)
def quad(w,h,p,m,rot=(0,0,0),g=None,n=1,bulge=0):
    vs=[];fs=[]
    for j in range(n+1):
        for i in range(n+1): u=i/n;v=j/n; vs.append(((u-.5)*w,(v-.5)*h,bulge*(1-(2*u-1)**2)*(1-(2*v-1)**2)))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    o=mesh(vs,fs,m,p,rot,True); u=o.data.uv_layers.new()
    for q in o.data.polygons:
        for li in q.loop_indices: vi=o.data.loops[li].vertex_index; u.data[li].uv=((vi%(n+1))/n,(vi//(n+1))/n)
    return grp(o,g)
def emit(n,tex,es):
    if n in MC: return MC[n]
    m=mat(n,(0,0,0),rough=.2); t=m.node_tree; x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(L.D+tex); t.links.new(x.outputs[0],t.nodes['Principled BSDF'].inputs['Emission Color']); t.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=es; return m
def groove():
    m=mat('vin',(.008,.008,.009),0,.22,coat=.0); t=m.node_tree; b=t.nodes['Principled BSDF']; c=t.nodes.new('ShaderNodeTexCoord'); l=t.nodes.new('ShaderNodeVectorMath'); l.operation='LENGTH'; sx=t.nodes.new('ShaderNodeVectorMath'); sx.operation='MULTIPLY'; sx.inputs[1].default_value=(1,1,0); t.links.new(c.outputs['Object'],sx.inputs[0]); t.links.new(sx.outputs[0],l.inputs[0])
    w=t.nodes.new('ShaderNodeMath'); w.operation='MULTIPLY'; w.inputs[1].default_value=5200; t.links.new(l.outputs['Value'],w.inputs[0]); s=t.nodes.new('ShaderNodeMath'); s.operation='SINE'; t.links.new(w.outputs[0],s.inputs[0]); n=t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions='1D'; n.inputs['Scale'].default_value=420; t.links.new(l.outputs['Value'],n.inputs['W']); a=t.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=2.4; t.links.new(n.outputs[0],a.inputs[0]); t.links.new(s.outputs[0],a.inputs[2]); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.55; u.inputs['Distance'].default_value=.00025; t.links.new(a.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],b.inputs['Normal']); return m
def record(p,rot=(0,0,0)):
    o=lathe([(.0036,.0),(.0036,.0022),(.052,.0022),(.053,.0018),(.0575,.0018),(.058,.0021),(.146,.0021),(.1475,.0026),(.150,.0022),(.1505,.0011),(.150,.0)],p,groove(),256,rot); return o
def label(p,rot=(0,0,0),r=.050):
    n=96; vs=[(0,0,0)]+[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),0) for i in range(n)]; o=mesh(vs,[(0,i+1,(i+1)%n+1) for i in range(n)],mat('lab',tex='t_label.png',rough=.6),p,rot); u=o.data.uv_layers.new()
    for q in o.data.polygons:
        for li in q.loop_indices: v=vs[o.data.loops[li].vertex_index]; u.data[li].uv=(v[0]/r/2+.5,v[1]/r/2+.5)
def deck():
    wd=mat('wal',(.16,.075,.032),0,.30,noise=(3,.55,1.4),coat=.4); al=mat('alu',(.72,.72,.74),1,.24); bk=mat('blk',(.015,.015,.016),0,.35); tb=mat('tab',(.045,.035,.03),0,.5,noise=(2,.7,1.3))
    box((0,0,-.12),(4,4,.04),tb); box((.045,0,-.045),(.46,.37,.085),wd,.008); box((.045,0,-.0015),(.45,.36,.004),bk,.0015); cyl((0,0,.007),.156,.014,al,seg=160,bev=.002); cyl((0,0,.0155),.151,.003,bk,seg=128); record((0,0,.017)); label((0,0,.0196)); cyl((0,0,.022),.0034,.012,al,seg=32,bev=.001)
    P=V((.205,.120,.0)); cyl((P.x,P.y,.010),.030,.020,al,seg=64,bev=.002); cyl((P.x,P.y,.030),.014,.03,bk); T=V((.066,-.068,.030)); A=V((P.x,P.y,.046)); d=(T-A).normalized(); curve([tuple(A-d*.05),tuple(A),tuple(A.lerp(T,.5)),tuple(T)],.0045,al); q=d.to_track_quat('X','Z').to_euler(); cyl(tuple(A-d*.055),.016,.030,bk,(d.to_track_quat('Z','Y')).to_euler(),48,.002); box(tuple(T+d*.012+V((0,0,-.001))),(.036,.017,.008),bk,.0018,q); box(tuple(T+d*.022+V((0,0,-.0065))),(.012,.007,.006),mat('red',(.7,.05,.03),0,.35),.001,q); curve([tuple(T+d*.024+V((0,0,-.008))),tuple(T+d*.027+V((0,0,-.0128)))],.0005,al); curve([tuple(T+d*.022+V((-.008,-.004,.002))),tuple(T+d*.030+V((-.017,-.010,.004)))],.0011,al)
    cyl((.235,-.145,.006),.012,.012,al,seg=48,bev=.0015)
def s_vinyl():
    world((.08,.12,.24),.16); deck(); area((-.35,.55,.42),(0,0,.02),5.5,.22,(1,.74,.48),'a'); area((.55,.35,.30),(.0,0,.02),2.2,.12,COOL,'rim'); spot((.10,-.45,.62),(0,-.01,.02),5,30,(1,.86,.70),'a',.03,.8); box((0,1.6,.6),(6,.05,3),mat('bw',(.05,.04,.038),0,.8))
    for i in range(16): sph((-1.2+i*.16+R.uniform(-.05,.05),1.45,.15+R.uniform(0,.7)),.012,mat('bok',(0,0,0),emit=(1,.6,.28),es=30),'a')
    return [((-.05,-.40,.30),(.012,-.004,.012),50,4,(.0,-.045,.02)),((-.03,-.315,.235),(.014,-.006,.014),50,4,(.0,-.045,.02))]
def s_shelf():
    world((.08,.12,.24),.10); wd=mat('sh',(.20,.10,.045),0,.42,noise=(2.5,.6,1.35)); r=random.Random(8); cols=[(.55,.10,.07),(.08,.14,.32),(.70,.52,.16),(.72,.69,.62),(.03,.03,.035),(.10,.28,.20),(.46,.22,.08),(.28,.09,.22),(.12,.36,.46),(.62,.30,.20),(.82,.78,.70),(.18,.18,.20)]; ms=[mat('sp%d'%i,c,0,.5) for i,c in enumerate(cols)]
    nx,nz=6,9; cw=.36
    for i in range(nx+1): box(((i-nx/2)*cw,.16,nz*cw/2),(.022,.34,nz*cw),wd,.002)
    for k in range(nz+1): box((0,.16,k*cw),(nx*cw+.022,.34,.022),wd,.002)
    box((0,.335,nz*cw/2),(nx*cw,.01,nz*cw),wd); inv={}
    for k in range(nz):
        g='r%d'%min(4,k*5//nz)
        for i in range(nx):
            x=(i-nx/2)*cw+.014; end=(i+1-nx/2)*cw-.014-r.choice((0,0,.02,.06))
            while x<end-.006: t=r.uniform(.0032,.0065); h=r.uniform(.306,.315); q=r.randrange(len(ms)); inv.setdefault(q,([],[])); V_,F_=inv[q]; a=len(V_); y0=.012+r.uniform(0,.010); z0=k*cw+.011; x1=x+t; V_+=[(x,y0,z0),(x1,y0,z0),(x1,.32,z0),(x,.32,z0),(x,y0,z0+h),(x1,y0,z0+h),(x1,.32,z0+h),(x,.32,z0+h)]; F_+=[(a+0,a+1,a+5,a+4),(a+4,a+5,a+6,a+7),(a+1,a+2,a+6,a+5),(a+3,a+0,a+4,a+7)]; x+=t+.0006
        area((0,-.10,(k+.97)*cw),(0,.12,k*cw+.05),3.2,nx*cw,(1,.70,.40),g,.03)
    for q,(a,b) in inv.items(): mesh(a,b,ms[q])
    box((0,-1,-.01),(6,4,.02),mat('flo',(.12,.065,.035),0,.22,noise=(2,.6,1.4)))
    return [((-.42,-1.75,1.15),(.06,.1,1.62),30),((.18,-1.35,1.40),(.02,.1,1.66),30)]
def s_mic():
    world((.04,.05,.10),.05); ch=mat('chr',(.78,.78,.80),1,.14); bk=mat('mbk',(.012,.012,.013),0,.42); fl=mat('stage',(.09,.05,.03),0,.20,noise=(2.5,.6,1.4)); box((0,2,-1.42),(12,12,.04),fl)
    core=sph((0,0,0),.0235,mat('foam',(.01,.01,.01),0,.95),None,(1,1,1.06))
    for a,b in((1,0),(-1,0)):
        for i in range(26):
            pts=[]; 
            for j in range(25): th=.12+(math.pi-.24)*j/24; ph=i/26*2*math.pi+a*th*.9; pts.append((.0255*math.sin(th)*math.cos(ph),.0255*math.sin(th)*math.sin(ph),.0268*math.cos(th)))
            curve(pts,.00062,ch,poly=True)
    tor((0,0,-.002),.0262,.0022,ch); lathe([(.0002,-.019),(.0225,-.019),(.0232,-.028),(.0205,-.034),(.0195,-.040),(.0190,-.085),(.0165,-.17),(.0160,-.185),(.0002,-.185)],(0,0,0),bk,64); tor((0,0,-.036),.0202,.0014,ch); box((0,-.0192,-.062),(.007,.004,.014),ch,.0012)
    for o in list(bpy.context.collection.objects)[1:]: o.matrix_world=Matrix.Rotation(math.radians(-32),4,'X')@Matrix.Rotation(math.radians(12),4,'Y')@o.matrix_world
    bpy.context.view_layer.update(); D_=(Matrix.Rotation(math.radians(-32),4,'X')@Matrix.Rotation(math.radians(12),4,'Y')).to_3x3()@V((0,0,-1)); c=D_*.10; cyl(tuple(c),.0225,.035,bk,D_.to_track_quat('Z','Y').to_euler(),48,.003); curve([tuple(c+V((0,.004,-.02))),tuple(c+V((0,.01,-.05)))],.007,bk); cyl((c.x,c.y+.01,-.80),.0085,1.40,ch)
    for i,(x,g) in enumerate(((.16,'n0'),(.46,'n1'),(.74,'n2'))):
        y=5.2; cyl((x*1.05,y+.1,.52-.45*x),.14,.30,bk,(math.radians(62),0,math.radians(-x*9)),40); sph((x*1.05,y-.12,.42-.45*x),.105,mat('lens'+g,(0,0,0),emit=((1,.42,.16),(1,.62,.30),(1,.34,.20))[i],es=5),g,(1,.3,1)); spot((x*.55,2.4,1.9),(0,0,0),70,26,((1,.70,.42),(1,.80,.62),(1,.58,.34))[i],g,.06,.6)
    area((-.45,-.45,.25),(0,0,-.02),2.4,.20,COOL,'rim'); area((.35,-.5,.30),(0,0,-.02),3.2,.18,(1,.84,.66),'env')
    return [((.05,-.42,.03),(.0,0,-.035),58,2.8,(0,-.02,0)),((-.03,-.35,.02),(.0,0,-.032),58,2.8,(0,-.02,0))]
def straps():
    me=bpy.data.meshes.new('strap'); a,b,c=.156/2,.0663/2,.0110/2; vs=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]; me.from_pydata(vs,[],[(4,5,6,7),(3,2,1,0),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)]); u=me.uv_layers.new()
    for p in me.polygons:
        for li,uv in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): u.data[li].uv=uv
    for f in('t_top.png','t_side.png','t_end.png'): me.materials.append(mat('s'+f,tex=f,rough=.75))
    for i,p in enumerate(me.polygons): p.material_index=0 if i<2 else 1 if i<4 else 2
    return me
def s_money():
    # $8,000 = 80 bills = 0.8 of a strap, shown next to one record
    world((.06,.09,.16),.16); box((0,.5,-.03),(5,5,.06),mat('marble',(.018,.018,.021),0,.10,noise=(3,.4,2.2))); box((0,2.0,1),(6,.05,3),mat('bw',(.035,.034,.04),0,.7,noise=(1.5,.6,1.3)))
    tl=math.radians(78); record((-.035,.115,.1475),(tl,0,.12)); n=V((0,0,1)); M=Matrix.Rotation(.12,3,'Z')@Matrix.Rotation(tl,3,'X'); p=V((-.035,.115,.1475))+M@V((0,0,.0028)); label(tuple(p),(tl,0,.12)); box((-.035,.150,.022),(.05,.05,.044),mat('blk',(.015,.015,.016),0,.35),.004,(0,0,.12))
    o=bpy.data.objects.new('s',straps()); o.location=(.055,-.045,.0045); o.scale=(1,1,.8); o.rotation_euler=(0,0,-.32); bpy.context.collection.objects.link(o)
    spot((-.35,-.55,.75),(-.03,.08,.12),17,38,(1,.82,.60),'a',.05,.7); spot((.45,-.35,.75),(.055,-.045,.01),12,22,(1,.88,.70),'b',.04,.7); area((.6,.7,.5),(0,.1,.1),4,.4,COOL,'rim')
    return [((.05,-.78,.27),(.0,.05,.105),46,4,(0,.02,.08)),((-.02,-.66,.23),(.004,.05,.10),46,4,(0,.02,.08))]
def s_apt():
    world((.08,.12,.24),.16); deck(); br=mat('brick',(.42,.15,.09),0,.75,noise=(60,.7,1.2)); st=mat('stone',(.62,.56,.46),0,.7); gl=mat('gl',(.01,.012,.018),0,.08); W_,D_,F_=.050,.040,.0175; z0=.0197
    r=random.Random(3); n=5; box((0,0,z0+F_*n/2),(W_,D_,F_*n),br,.0006); box((0,0,z0+F_*n+.0012),(W_+.005,D_+.005,.0028),st,.0006); box((0,0,z0+F_*n+.004),(W_+.002,D_+.002,.004),br,.0005); box((.012,.006,z0+F_*n+.010),(.010,.010,.010),st,.0005); cyl((-.012,.004,z0+F_*n+.013),.0055,.012,mat('tank',(.22,.12,.06),0,.8),seg=24); cyl((-.012,.004,z0+F_*n+.0205),.0062,.004,st,seg=24,r2=.0003)
    for k in range(n):
        g='w%d'%(k%3); box((0,0,z0+F_*k),(W_+.0012,D_+.0012,.0009),st)
        for i in range(4):
            x=(i-1.5)*.0118; z=z0+F_*k+.0088
            for y,sd in((-D_/2,1),(D_/2,-1)):
                if k==0 and i in(1,2) and sd==1: continue
                box((x,y,z),(.0072,.0010,.0105),st); g=('w0','w1','w2')[r.randrange(3)]; box((x,y-sd*.0004,z),(.0058,.0010,.0090),mat('win'+g,(0,0,0),emit=(1,.62,.28),es=5.5),g=g); box((x,y-sd*.0010,z),(.0005,.0004,.0090),st); box((x,y-sd*.0010,z),(.0058,.0004,.0005),st); box((x,y-sd*.0012,z-.0056),(.0080,.0022,.0008),st)
        for j in range(3):
            y=(j-1)*.0125; z=z0+F_*k+.0088
            for sd in(-1,1): g=('w0','w1','w2')[r.randrange(3)]; box((sd*W_/2,y,z),(.0010,.0072,.0105),st); box((sd*(W_/2+.0004),y,z),(.0010,.0058,.0090),mat('win'+g,(0,0,0),emit=(1,.62,.28),es=5.5),g=g); box((sd*(W_/2+.0010),y,z),(.0004,.0005,.0090),st)
    box((0,-D_/2-.0008,z0+.0065),(.0090,.0016,.0130),mat('door',(.10,.03,.02),0,.3),.0004); box((0,-D_/2-.004,z0+.0148),(.016,.009,.0012),st,.0003); box((0,-D_/2-.005,z0+.0010),(.014,.010,.0020),st,.0003); point((0,-D_/2-.006,z0+.0132),.006,.001,WARM,'w0')
    area((-.35,.45,.42),(0,0,.04),4.6,.22,(1,.74,.48),'a'); area((.45,-.10,.30),(0,0,.05),1.3,.14,COOL,'rim'); spot((-.25,-.45,.45),(0,0,.05),3.0,26,(1,.80,.60),'a',.03,.8); box((0,1.6,.6),(6,.05,3),mat('bw',(.05,.04,.038),0,.8))
    return [((-.115,-.315,.150),(.004,0,.058),58,5,(0,-.02,.05)),((-.075,-.255,.115),(.002,0,.060),58,5,(0,-.02,.05))]
def s_radio():
    world((.08,.12,.24),.14); wd=mat('wal',(.24,.10,.04),0,.22,noise=(3.5,.55,1.4),coat=.7); gd=mat('brs',(.80,.56,.24),1,.22); cl=mat('cloth',(.36,.25,.13),0,.95,bump=1,bs=900); box((0,.3,-.02),(3,2,.04),mat('tab',(.07,.035,.02),0,.25,noise=(2,.6,1.4))); box((0,1.3,.6),(5,.05,3),mat('wallp',(.10,.13,.12),0,.85))
    box((0,0,.105),(.40,.15,.205),wd,.030); box((-.075,-.0745,.115),(.200,.004,.145),cl,.002); box((-.075,-.0755,.115),(.212,.003,.157),gd,.003); box((-.075,-.0775,.115),(.200,.004,.145),cl,.002)
    for i in range(9): box((-.075+(i-4)*.022,-.0805,.115),(.0035,.004,.145),gd,.001)
    box((.112,-.0755,.150),(.128,.004,.052),gd,.003); quad(.120,.044,(.112,-.0785,.150),emit('dial','t_dial.png',2.6),(math.pi/2,0,0),'a'); area((.112,-.085,.150),(.112,-.5,.05),.35,.10,(1,.66,.30),'a')
    for x in(.078,.146): cyl((x,-.084,.072),.020,.018,gd,(math.pi/2,0,0),48,.002); cyl((x,-.094,.072),.013,.004,wd,(math.pi/2,0,0),48,.001)
    spot((-.5,-.6,.7),(0,0,.1),7,36,(1,.80,.58),'k',.05,.8); area((.7,.1,.5),(0,0,.1),2.6,.3,COOL,'rim')
    return [((.20,-.90,.24),(.015,0,.118),46,4,(.05,-.08,.12)),((.17,-.74,.21),(.025,0,.120),46,4,(.05,-.08,.12))]
def s_movie():
    world((.05,.06,.12),.02); vl=mat('velvet',(.22,.012,.014),0,.75,bump=.3,bs=60); bk=mat('blk',(.015,.015,.016),0,.5); quad(9.6,4.1,(0,11,3.4),emit('scr','t_movie.png',2.3),(math.pi/2,0,0),'a'); area((0,10.8,3.4),(0,0,.4),900,9,(1,.62,.42),'a',4)
    for x in(-5.6,5.6): box((x,6,3),(.1,14,8),mat('side',(.05,.03,.035),0,.9))
    box((0,5,7),(12,16,.1),bk); box((0,5,-.9),(12,16,.1),mat('carp',(.05,.02,.02),0,.9))
    for j in range(8):
        y=.2+j*1.05; z=-.12-j*.10
        for i in range(-7,8):
            x=i*.62+(.31 if j%2 else 0); box((x,y,z+.50),(.53,.13,.72),vl,.06,(math.radians(-9),0,0)); box((x,y-.02,z+.80),(.40,.13,.20),vl,.05,(math.radians(-9),0,0)); box((x+.31,y+.22,z+.30),(.07,.44,.06),bk,.02)
    for sd in(-1,1):
        for j in range(5): sph((sd*5.4,1.5+j*2,2.6),.06,mat('sc',(0,0,0),emit=WARM,es=16),'k')
    return [((.32,-1.55,1.36),(.0,6,2.05),30),((.16,-.95,1.42),(.0,6,2.10),30)]
def s_tv():
    world((.08,.12,.24),.08); wd=mat('wal',(.22,.10,.045),0,.28,noise=(3,.55,1.4),coat=.5); ch=mat('chr',(.72,.72,.74),1,.2); bk=mat('blk',(.02,.02,.022),0,.4); box((0,.5,-.02),(5,4,.04),mat('fl2',(.20,.12,.07),0,.45,noise=(2,.6,1.3))); box((0,1.0,1),(6,.05,3),mat('wallp',(.16,.12,.09),0,.85))
    box((0,.18,.42),(.80,.44,.56),wd,.045); box((-.075,-.045,.425),(.59,.03,.46),bk,.05); quad(.54,.405,(-.075,-.063,.425),emit('tvs','t_tv.png',2.7),(math.pi/2,0,0),'a',24,.028); area((-.075,-.12,.425),(-.05,-1.2,.1),9,.45,(.62,.78,1),'a',.35)
    for z in(.55,.44): cyl((.305,-.052,z),.036,.03,ch,(math.pi/2,0,0),48,.003); box((.305,-.070,z),(.008,.012,.05),bk,.002)
    for i in range(7): box((.305,-.044,.355-i*.022),(.085,.006,.009),bk,.002)
    for x in(-.32,.32):
        for y in(.02,.34): cyl((x,y,.075),.012,.16,wd,seg=24,r2=.020)
    for sd in(-1,1): curve([(sd*.02,.15,.70),(sd*.22,.17,1.10)],.0028,ch)
    cyl((0,.15,.705),.05,.02,bk,bev=.004); spot((-1.0,-1.0,1.6),(0,.1,.4),26,40,(1,.72,.45),'k',.08,.8)
    return [((-.42,-1.95,.66),(0,0,.46),48,5,(0,-.06,.44)),((-.30,-1.60,.60),(-.02,0,.46),48,5,(0,-.06,.44))]
def s_piano():
    world((.07,.11,.22),.16); iv=mat('ivory',(.80,.78,.72),0,.16,coat=.5); eb=mat('ebony',(.008,.008,.009),0,.14,coat=.6); lac=mat('lacq',(.006,.006,.007),0,.06,coat=1); w=.0235
    for i in range(-20,21): box((i*w,0,0),(.0228,.150,.020),iv,.0012); 
    for i in range(-20,21):
        if i%7 in(0,1,3,4,5): box((i*w+w/2,.028,.0155),(.0112,.094,.012),eb,.0018)
    box((0,.080,.028),(1.2,.012,.075),lac,.003); box((0,.13,.068),(1.2,.10,.010),lac,.003); box((0,-.086,-.010),(1.2,.022,.034),lac,.004); box((0,.35,.3),(2,.02,1),lac)
    quad(.17,.24,(-.01,.128,.19),mat('sheet',(.78,.74,.64),0,.8),(math.radians(78),0,0)); ln=mat('ln',(.05,.04,.04),0,.7); M=Matrix.Translation((-.01,.1265,.19))@Matrix.Rotation(math.radians(78),4,'X')
    for s_ in range(6):
        for k in range(5): o=box((0,0,0),(.145,.0004,.0004),ln); o.matrix_world=M@Matrix.Translation((0,.095-s_*.034-k*.0035,.0006))
        for k in range(11): q=R.randrange(9); o=lathe([(.0001,-.0012),(.0016,0),(.0001,.0012)],(0,0,0),ln,12); o.matrix_world=M@Matrix.Translation((-.064+k*.0125+R.uniform(-.002,.002),.081-s_*.034+q*.00175,.0008)); o=box((0,0,0),(.0004,.010,.0003),ln); o.matrix_world=M@Matrix.Translation((-.0625+k*.0125,.086-s_*.034+q*.00175,.0008))
    wx=mat('wax',(.85,.78,.62),0,.4); cyl((.150,.13,.098),.020,.050,wx,seg=48,bev=.003); cyl((.150,.13,.0745),.034,.004,mat('brs',(.80,.56,.24),1,.22),seg=48,bev=.001); curve([(.150,.13,.122),(.1505,.13,.130)],.0008,ln)
    lathe([(.0001,-.008),(.0030,-.005),(.0040,0),(.0028,.009),(.0001,.021)],(.1505,.13,.137),mat('flame',(0,0,0),emit=(1,.52,.16),es=26),32); grp(bpy.context.collection.objects[-1],'a'); point((.150,.128,.150),.62,.006,(1,.58,.26),'a')
    ro=mat('rose',(.42,.008,.02),0,.55); gr=mat('stem',(.03,.10,.03),0,.6); c=V((-.075,-.030,.030)); curve([tuple(c),(.0,-.045,.022),(.075,-.028,.021)],.0016,gr)
    for k in range(5):
        rr=.006+k*.0034
        for i in range(3+k): a=i/(3+k)*6.283+k*.8; o=sph((0,0,0),1,ro,None,(1,1,1)); o.scale=(rr*.75,.0022,rr*.95); o.rotation_euler=(math.radians(-14-k*8),0,a); o.location=c+V((-.006+math.sin(a)*rr*.62,-.0-math.cos(a)*rr*.62*.8,.004+k*-.0006))
    area((-.5,-.35,.45),(0,0,0),1.0,.3,COOL,'rim'); spot((-.25,-.35,.55),(-.02,0,.03),5.5,40,(1,.82,.62),'k',.03,.8)
    return [((-.10,-.36,.215),(.045,.05,.055),46,4.5,(.02,.02,.03)),((-.06,-.29,.180),(.045,.055,.058),50,4.5,(.02,.03,.03))]
def s_desk():
    world((.05,.08,.16),.5); wd=mat('wood',(.11,.034,.016),0,.16,noise=(2.4,.55,1.5),coat=.8); br=mat('plate',(.62,.47,.25),0,.45); bk=mat('blk',(.015,.015,.015),0,.4); wh=mat('paper2',(.82,.81,.78),0,.6); lt=mat('leath',(.022,.020,.020),0,.38,bump=.35,bs=90); box((0,-.1,-.02),(3.2,3.0,.04),wd,.01)
    for i,(n,x) in enumerate((('WESBILD',-.165),('RICHMOND HILL',.165))):
        g='p%d'%i; box((x,.10,.034),(.30,.010,.086),br,.003,(math.radians(-24),0,0)); t=text(n,(0,0,0),.052 if i==0 else .032,bk,ext=.0006); t.matrix_world=Matrix.Translation((x,.10,.034))@Matrix.Rotation(math.radians(-24),4,'X')@Matrix.Translation((0,-.0062,0))@Matrix.Rotation(math.pi/2,4,'X')
        box((x,-.09,.0025),(.20,.27,.004),wh,0,(0,0,.05-.1*i)); curve([(x-.05,-.12,.010),(x+.07,-.05,.010)],.0045,bk); box((x*2.2,1.5,.26),(.60,.10,.72),lt,.045); 
        for k in range(3): box((x*2.2,1.442,.10+k*.19),(.54,.03,.17),lt,.014)
        spot((x,-.10,1.5),(x,.10,.0),30,34,(1,.80,.55),g,.05,.8); point((x*2,1.1,.95),9,.1,(1,.8,.6),g)
    x=mat('out',(0,0,0)); t=x.node_tree; q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(L.D+'backdrop.png'); t.links.new(q.outputs[0],t.nodes['Principled BSDF'].inputs['Emission Color']); t.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.1; o=quad(4.5,8,(0,6,1.4),x,(math.pi/2,0,0),'env')
    for xx in(-.75,.75): box((xx,2.4,1.5),(.05,.08,4),bk)
    return [((.05,-1.05,.40),(0,.20,.13),42,4,(0,.08,.04)),((-.03,-.86,.35),(0,.20,.125),42,4,(0,.08,.04))]
SCENES=dict(vinyl=s_vinyl,shelf=s_shelf,mic=s_mic,money=s_money,apt=s_apt,radio=s_radio,movie=s_movie,tv=s_tv,piano=s_piano,desk=s_desk)
