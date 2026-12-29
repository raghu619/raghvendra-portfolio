import bpy,math,sys
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.use_denoising=True; s.cycles.denoiser="OPENIMAGEDENOISE"; s.view_settings.view_transform="Standard"; s.cycles.max_bounces=6
    s.world=bpy.data.worlds.new("w"); s.world.use_nodes=True; return s
def rgb(h): 
    h=h.lstrip("#"); f=lambda c:(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def mat(name,color=None,rough=.5,img=None,metal=0,coat=0,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if "Coat Weight" in b.inputs: b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.15
    if trans: b.inputs["Transmission Weight"].default_value=trans
    if img:
        t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(img); t.interpolation="Cubic"; t.extension="EXTEND"; m.node_tree.links.new(t.outputs[0],b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value=rgb(color)
    return m
def finish(o,m,bevel=.02,seg=4,smooth=True):
    if m: 
        o.data.materials.clear(); o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new("b","BEVEL"); b.width=bevel; b.segments=seg; b.limit_method="ANGLE"; b.angle_limit=math.radians(35)
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
        w=o.modifiers.new("wn","WEIGHTED_NORMAL"); w.keep_sharp=False
    return o
def box(x,y,z,w,d,h,m,bevel=.02,rot=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2)); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler[2]=rot; return finish(o,m,bevel)
def lathe(x,y,z,prof,m,seg=96,rot=0):
    v=[];f=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,h in prof: v.append((r*math.cos(a),r*math.sin(a),h))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): f.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    me=bpy.data.meshes.new("l"); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new("l",me); bpy.context.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler[2]=rot
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    b=o.modifiers.new("e","EDGE_SPLIT"); b.split_angle=math.radians(40)
    return o
def rprof(pts,r=.03,n=6):
    """round the corners of a lathe profile"""
    out=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        A,B,C=Vector(a),Vector(b),Vector(c); d1=min(r,(A-B).length/2); d2=min(r,(C-B).length/2); P=B+(A-B).normalized()*d1; Q=B+(C-B).normalized()*d2
        for i in range(n+1):
            t=i/n; q=(1-t)**2*P+2*t*(1-t)*B+t*t*Q; out.append((q.x,q.y))
    return out+[pts[-1]]
def carton(x,y,z,front,rot=-.42,s=1.0,side="tex/side.png"):
    w,d,h,rh=1.0,1.0,1.5,.46
    v=[(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(-w/2,-d/2,h),(w/2,-d/2,h),(w/2,d/2,h),(-w/2,d/2,h),(-w/2,0,h+rh),(w/2,0,h+rh),(-w/2+.17,0,h+.12),(w/2-.17,0,h+.12)]
    f=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(6,7,8,9),(5,6,11),(6,9,11),(9,5,11),(7,4,10),(4,8,10),(8,7,10),(3,2,1,0)]
    me=bpy.data.meshes.new("c"); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new("carton",me); bpy.context.collection.objects.link(o)
    for m in (mat("front",img=front,rough=.6),mat("side",img=side,rough=.6),mat("roof","#f7b415",.6),mat("fold","#f3a90f",.5)): me.materials.append(m)
    idx=[0,1,0,1,2,2,3,3,3,3,3,3,2]
    uv=me.uv_layers.new()
    for p,i in zip(me.polygons,idx):
        p.material_index={0:0,1:1,2:2,3:3}[i]
        if len(p.vertices)==4:
            for li,c in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv.data[li].uv=c
    for i in range(4): me.polygons[i].material_index=0 if i==0 else 1
    b=o.modifiers.new("b","BEVEL"); b.width=.012; b.segments=3; b.limit_method="ANGLE"; b.angle_limit=math.radians(20)
    o.location=(x,y,z); o.rotation_euler[2]=rot; o.scale=(s,s,s)
    fin=box(0,0,h+rh-.02,w,.05,.24,mat("fin","#fbbd22",.6),.012); fin.parent=o
    cr=box(0,-.028,h+rh+.06,w*.98,.012,.05,mat("crimp","#eaa511",.5),.004); cr.parent=o
    return o
def light(loc,target,size,power,color="#ffffff",sy=None):
    l=bpy.data.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size=size; l.size_y=sy or size; l.energy=power; l.color=rgb(color)[:3]; o=bpy.data.objects.new("a",l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def camera(loc,target,lens=70,shift=(0,0)):
    c=bpy.data.cameras.new("c"); c.lens=lens; c.shift_x,c.shift_y=shift; o=bpy.data.objects.new("c",c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); bpy.context.scene.camera=o; return o
def world(c,s):
    b=bpy.context.scene.world.node_tree.nodes["Background"]; b.inputs[0].default_value=rgb(c); b.inputs[1].default_value=s
def render(out,w,h,samples):
    s=bpy.context.scene; s.render.resolution_x,s.render.resolution_y=w,h; s.cycles.samples=samples; s.render.filepath=out; s.render.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True)
