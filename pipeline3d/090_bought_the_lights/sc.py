import bpy,math,random,sys,os,time
from mathutils import Vector as V, Matrix
import warnings; warnings.filterwarnings('ignore')
D='/home/claude/work/pe/'; HD=os.path.join(os.path.dirname(bpy.__file__)); R=random.Random(4)
G=set()
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); G.clear(); MC.clear()
MC={}
def mat(n,col=(.8,.8,.8),metal=0,rough=.5,emit=None,es=0,tex=None,noise=None,bump=0,bs=20,coat=0,uvs=None):
    if n in MC: return MC[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; I=b.inputs; I['Base Color'].default_value=(*col,1); I['Metallic'].default_value=metal; I['Roughness'].default_value=rough; I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.08
    if emit: I['Emission Color'].default_value=(*emit,1); I['Emission Strength'].default_value=es
    if tex:
        x=t.nodes.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(D+tex); x.interpolation='Cubic'; t.links.new(x.outputs[0],I['Base Color'])
        if uvs: u=t.nodes.new('ShaderNodeUVMap'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(*uvs,1); t.links.new(u.outputs[0],mp.inputs[0]); t.links.new(mp.outputs[0],x.inputs[0])
    if noise: # (scale, dark, light) multiplies color and varies roughness
        c=t.nodes.new('ShaderNodeTexCoord'); q=t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=noise[0]; q.inputs['Detail'].default_value=9; q.inputs['Roughness'].default_value=.65; t.links.new(c.outputs['Object'],q.inputs['Vector'])
        r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.72; r.color_ramp.elements[0].color=(*[a*noise[1] for a in col],1); r.color_ramp.elements[1].color=(*[a*noise[2] for a in col],1); t.links.new(q.outputs[0],r.inputs[0])
        if not tex: t.links.new(r.outputs[0],I['Base Color'])
        mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=max(.03,rough-.14); mr.inputs['To Max'].default_value=min(1,rough+.14); t.links.new(q.outputs[0],mr.inputs[0]); t.links.new(mr.outputs[0],I['Roughness'])
    if bump:
        c=t.nodes.new('ShaderNodeTexCoord'); q=t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=bs; q.inputs['Detail'].default_value=8; t.links.new(c.outputs['Object'],q.inputs['Vector']); u=t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.02; t.links.new(q.outputs[0],u.inputs['Height']); t.links.new(u.outputs[0],I['Normal'])
    MC[n]=m; return m
def glass(n='glass',tint=(1,1,1),f=1.0):
    if n in MC: return MC[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); a=t.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(*tint,1); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; x=t.nodes.new('ShaderNodeMixShader'); fr=t.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.22*f; t.links.new(fr.outputs['Fresnel'],x.inputs[0]); t.links.new(a.outputs[0],x.inputs[1]); t.links.new(g.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],o.inputs[0]); MC[n]=m; return m
def grp(o,g):
    if g: G.add(g); o.lightgroup=g
    return o
def fin(o,m=None,g=None,bev=0,smooth=False,seg=3):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    if smooth or bev:
        for p in o.data.polygons: p.use_smooth=True
        if bev: w=o.modifiers.new('w','WEIGHTED_NORMAL')
    return grp(o,g)
def box(p,s,m,bev=0,rot=(0,0,0),g=None):
    a,b,c=[k/2 for k in s]; return fin(mesh([(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,p,rot),None,g,bev)
def cyl(p,r,h,m,rot=(0,0,0),seg=48,bev=0,g=None,r2=None):
    r2=r if r2 is None else r2; A=[2*math.pi*i/seg for i in range(seg)]; vs=[(r*math.cos(a),r*math.sin(a),-h/2) for a in A]+[(r2*math.cos(a),r2*math.sin(a),h/2) for a in A]
    fs=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg-1,-1,-1)),tuple(range(seg,2*seg))]; o=mesh(vs,fs,m,p,rot)
    if bev: return fin(o,None,g,bev)
    for q in o.data.polygons: q.use_smooth=len(q.vertices)==4
    return grp(o,g)
def sph(p,r,m,g=None,s=(1,1,1)):
    o=lathe([(max(1e-5,r*math.sin(math.pi*k/24)),-r*math.cos(math.pi*k/24)) for k in range(25)],p,m,40); o.scale=s; return grp(o,g)
def tor(p,R_,r,m,rot=(0,0,0)): return lathe([(R_+r*math.cos(2*math.pi*k/16),r*math.sin(2*math.pi*k/16)) for k in range(17)],p,m,72,rot)
def lathe(pr,p,m,seg=64,rot=(0,0,0)):
    vs=[];fs=[];n=len(pr)
    for i in range(seg):
        a=i/seg*2*math.pi
        for r,z in pr: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        for j in range(n-1): a=i*n+j; b=((i+1)%seg)*n+j; fs.append((a,b,b+1,a+1))
    return mesh(vs,fs,m,p,rot,True)
def mesh(vs,fs,m,p=(0,0,0),rot=(0,0,0),smooth=False,g=None):
    me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new('o',me); o.location=p; o.rotation_euler=rot; bpy.context.collection.objects.link(o); return fin(o,m,g,0,smooth)
def curve(pts,r,m,g=None,cyc=False,poly=False):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; c.use_fill_caps=True
    s=c.splines.new('POLY' if poly else 'NURBS'); s.points.add(len(pts)-1)
    for q,p in zip(s.points,pts): q.co=(*p,1)
    if not poly: s.use_endpoint_u=True; s.order_u=4; s.resolution_u=6
    o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); c.materials.append(m); return grp(o,g)
def text(s,p,size,m,rot=(0,0,0),ext=.002,al='CENTER'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x=al; c.align_y='CENTER'; c.font=bpy.data.fonts.load('/home/claude/work/xmas/Poppins-ExtraBold.ttf',check_existing=True); o=bpy.data.objects.new('t',c); o.location=p; o.rotation_euler=rot; bpy.context.collection.objects.link(o); c.materials.append(m); return o
def area(p,to,e,size,col=(1,1,1),g='key',sy=None,spread=180):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col; l.spread=math.radians(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return grp(o,g)
def spot(p,to,e,ang,col=(1,1,1),g='key',r=.05,blend=.5):
    l=bpy.data.lights.new('s','SPOT'); l.energy=e; l.spot_size=math.radians(ang); l.spot_blend=blend; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('s',l); o.location=p; o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return grp(o,g)
def point(p,e,r=.02,col=(1,1,1),g='key'):
    l=bpy.data.lights.new('p','POINT'); l.energy=e; l.shadow_soft_size=r; l.color=col; o=bpy.data.objects.new('p',l); o.location=p; bpy.context.collection.objects.link(o); return grp(o,g)
def world(col=None,st=1,hdr=None,rotz=0,g='env',sky=None):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; b=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value=st
    if col: b.inputs[0].default_value=(*col,1)
    if hdr:
        e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(hdr); c=t.nodes.new('ShaderNodeTexCoord'); m=t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2]=rotz; t.links.new(c.outputs['Generated'],m.inputs[0]); t.links.new(m.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],b.inputs[0])
    if sky:
        k=t.nodes.new('ShaderNodeTexSky'); print([e.identifier for e in k.bl_rna.properties['sky_type'].enum_items]) if 0 else None
        k.sky_type=[e.identifier for e in k.bl_rna.properties['sky_type'].enum_items if 'SCATT' in e.identifier or e.identifier=='NISHITA'][-1]; k.sun_elevation=math.radians(sky[0]); k.sun_rotation=math.radians(sky[1]); k.sun_disc=True; k.sun_size=math.radians(1.2); k.sun_intensity=.35
        for a,v in (('air_density',1.6),('dust_density',sky[2]),('aerosol_density',sky[2]),('ozone_density',2.2)):
            if hasattr(k,a): setattr(k,a,v)
        t.links.new(k.outputs[0],b.inputs[0])
    G.add(g); w.lightgroup=g
def cam(p,to,lens,fstop=None,focus=None,roll=0):
    s=bpy.context.scene
    if not s.camera: c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('cam',c); bpy.context.collection.objects.link(o); s.camera=o
    o=s.camera; c=o.data; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.clip_start=.005; c.clip_end=20000; o.location=p; q=(V(to)-V(p)).to_track_quat('-Z','Y'); o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); c.dof.use_dof=bool(fstop)
    if fstop: c.dof.aperture_fstop=fstop; c.dof.focus_distance=(V(focus or to)-V(p)).length
def uvbox(o,mats): # per-face materials order: -x +x -y +y -z +z for cube prim
    pass
from scenes import SCENES
def setup(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=False; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=4; c.transparent_max_bounces=16; c.transmission_bounces=4; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.6; c.use_light_tree=True
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.use_persistent_data=True; s.view_settings.view_transform='Raw'
    vl=s.view_layers[0]; vl.use_pass_z=True; vl.cycles.denoising_store_passes=True
    for g in sorted(G): vl.lightgroups.add(name=g)
    im=s.render.image_settings; im.media_type='MULTI_LAYER_IMAGE' if hasattr(im,'media_type') else im.media_type
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
if __name__=='__main__':
    mode=sys.argv[1]; names=sys.argv[2].split(','); 
    for n in names:
        reset(); t0=time.time(); keys=SCENES[n](); W,H=(270,480) if mode!='f' else (1188,2112); spp=int(sys.argv[3]); setup(W,H,spp)
        ks=(keys if n in('bulb','meter','board','cash') else keys[::2] if n=='dc' else keys[:1]) if mode=='f' else [keys[0]]+([keys[-1]] if len(keys)>1 and mode=='p2' else [])
        meta=[]
        for i,k in enumerate(ks):
            out=f"{D}{"r" if mode!="f" else "f"}/{n}_{i}{'p' if mode!='f' else ''}.exr"
            if mode=='f' and os.path.exists(out): continue
            cam(*k); s=bpy.context.scene; s.render.filepath=out.replace('.exr','.tmp.exr'); bpy.ops.render.render(write_still=True); os.rename(s.render.filepath,out); print('DONE',n,i,round(time.time()-t0,1),flush=True)
