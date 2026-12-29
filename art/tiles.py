import sys; sys.path.insert(0,"."); from lib import *
name,scale,samples,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
reset()
CO=dict(coral="#ef4f30",cobalt="#2a50ea",mango="#ffb81c",white="#f6f3ff",ink="#1c2136",lilac="#a98bff",pink="#ff93bd",mint="#13a06f",sky="#9db7ff")
M={k:mat(k,v,.5) for k,v in CO.items()}
def stage(c,back=2.6):
    # seamless wall and floor
    m=mat("stage",c,.85); n=14; v=[];f=[]; R=1.6
    prof=[(-16,0),(back-R,0)]+[(back-R+R*math.sin(a),R-R*math.cos(a)) for a in [math.pi/2*i/n for i in range(1,n+1)]]+[(back,14)]
    for y,z in prof: v+= [(-20,y,z),(20,y,z)]
    for i in range(len(prof)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new("s"); me.from_pydata(v,[],f); o=bpy.data.objects.new("s",me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
F1=bpy.data.fonts.load("ar.ttf"); F2=bpy.data.fonts.load("arx.ttf")
def text(t,x,y,z,size,m,ext=.03,rx=90,rz=0,align="CENTER",font=F1,bev=.006,parent=None):
    c=bpy.data.curves.new("t","FONT"); c.body=t; c.font=font; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=3; c.align_x=align; c.align_y="CENTER"; o=bpy.data.objects.new("t",c); bpy.context.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=(math.radians(rx),0,math.radians(rz)); c.materials.append(m)
    if parent: o.parent=parent
    return o
def slab(pts,th,m,bev=.05):
    n=len(pts); v=[(x,-th/2,z) for x,z in pts]+[(x,th/2,z) for x,z in pts]; f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new("p"); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new("p",me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False); return finish(o,m,bev,6)
def ring(x,y,z,R,r,m,rot=(90,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=(x,y,z),rotation=[math.radians(a) for a in rot],major_segments=96,minor_segments=24); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def rbox(w,h,r,n=10):
    P=[]
    for cx,cz,a0 in ((w/2-r,h-r,0),(-w/2+r,h-r,90),(-w/2+r,r,180),(w/2-r,r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); P.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    return P
def tagshape(w,h,m,c=.55,th=.16):
    o=slab([(-w/2,0),(w/2,0),(w/2,h-c),(w/2-c,h),(-w/2+c,h),(-w/2,h-c)],th,m,.07)
    bpy.ops.mesh.primitive_cylinder_add(radius=.15,depth=2,location=(0,0,h-.42),rotation=(math.pi/2,0,0),vertices=64); k=bpy.context.object; b=o.modifiers.new("h","BOOLEAN"); b.object=k; b.solver="EXACT"; o.modifiers.move(len(o.modifiers)-1,0); k.parent=o; k.hide_render=True; return o
def string(pts,m,r=.028):
    c=bpy.data.curves.new("s","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=6; s=c.splines.new("NURBS"); s.points.add(len(pts)-1); s.order_u=4; s.use_endpoint_u=True
    for p,q in zip(s.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new("s",c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def block(t,x,z,w,m,tm,h=.86,y=0,rot=0,size=.5):
    e=bpy.data.objects.new("e",None); bpy.context.collection.objects.link(e); b=slab(rbox(w,h,.14),.8,m,.05); b.parent=e; text(t,0,-.405,h/2-.01,size,tm,.012,parent=e,bev=.003); e.location=(x,y,z); e.rotation_euler[2]=math.radians(rot); return e
def key(p=900,t=(0,0,1)): light((-4.5,-6.5,8),t,4.5,p,"#fff6ea"); light((7,-5,4.5),t,4,p*.25); world("#ffffff",.42)
if name=="sort":
    stage(CO["lilac"],3.2); w=mat("w","#efeaff",.6); X=2.12; cw,ch,d,t=1.62,1.72,1.25,.1; W3=3*cw+4*t; H2=2*ch+3*t
    for i in range(4): box(X-W3/2+t/2+i*(cw+t),.006,.004,t-.004,d-.012,H2-.008,w,0)
    for j in range(3): box(X,0,j*(ch+t),W3,d,t,w,.012)
    box(X,d/2,0,W3,.06,H2,mat("bk","#e9e3ff",.7),0)
    c=lambda i,j:(X-W3/2+t+cw/2+i*(cw+t),t+j*(ch+t))
    x,z=c(1,1); carton(x,-.02,z,"tex/front_en.png",rot=.36,s=.72)
    x,z=c(0,1); r=.46; lathe(x,0,z,rprof([(0,0),(r,0),(r,.05),(r-.03,.08),(r-.03,.9),(r,.93),(r,1.0),(r-.06,1.0),(r-.06,.97),(0,.97)],.02),M["white"]); lathe(x,0,z+.22,[(r-.022,0),(r-.022,.48)],M["coral"])
    x,z=c(2,1)
    for k,(dx,m,b) in enumerate(((-.34,"cobalt","white"),(.36,"coral","white"))): s=.82; lathe(x+dx,0,z,[(a*s,q*s) for a,q in rprof([(0,.03),(.27,.03),(.29,0),(.36,.1),(.36,1.02),(.3,1.12),(.3,1.16),(.27,1.16),(.26,1.12),(0,1.12)],.03)],M[m]); lathe(x+dx,0,z+.28,[(.366*s,0),(.366*s,.34)],M[b])
    x,z=c(0,0); bpy.ops.mesh.primitive_uv_sphere_add(radius=.56,location=(x,0,z+.56),segments=96,ring_count=48); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(M["mango"]); q=ring(x,0,z+.56,.553,.022,M["white"],(70,24,0)); ring(x,0,z+.56,.553,.022,M["white"],(82,-62,0))
    x,z=c(1,0); br=M["coral"]
    for a,b in ((-.36,0),(.36,0),(0,1)): box(x+a,0,z+b*.4,.68,.6,.37,M["coral"] if b else M["pink"],.03)
    x,z=c(2,0); s=.74; lathe(x,0,z,[(a*s,b*s) for a,b in rprof([(0,0),(.36,0),(.37,.05),(.37,1.05),(.30,1.32),(.13,1.55),(.12,1.95),(.15,1.97),(.15,2.03),(0,2.03)],.07)],M["mint"]); lathe(x,0,z+1.38*s*1.35,[(q*s,e*s) for q,e in rprof([(.165,0),(.165,.24),(0,.24)],.03)],M["white"]); lathe(x,0,z+.27,[(.377*s,0),(.377*s,.4)],M["white"])
    key(900,(X,0,1.6)); camera((-.15,-16,3.1),(-.15,0,1.98),47); w_,h_=2200,1050
elif name=="budget":
    stage(CO["pink"]); g=tagshape(2.1,3.0,M["white"]); g.location=(-.35,.55,.02); g.rotation_euler=(math.radians(-7),math.radians(-7),math.radians(10)); r=ring(0,-.085,3.0-.42,.2,.045,M["coral"]); r.parent=g
    text("1,500",.17,-.09,1.12,.78,M["ink"],.012,parent=g,bev=.003); text("₹",-.77,-.09,1.12,.78,M["coral"],.012,parent=g,font=F2,bev=.003); text("max",0,-.09,.5,.36,M["ink"],.012,parent=g,bev=.003)
    string([(-.72,.95,2.45),(-.70,.75,2.62),(-.66,.35,2.75),(-.5,.2,3.2),(.0,.3,3.6),(.5,.5,3.7),(.7,.8,4.5),(.1,1,5.4)],M["coral"],.035)
    gold=mat("gold","#ffbd2e",.32,metal=.35)
    def coin(x,y,z,tilt=(0,0)): 
        o=lathe(x,y,z,rprof([(0,0),(.46,0),(.46,.13),(.39,.13),(.37,.1),(0,.1)],.025),gold); o.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),0)
    for i in range(6): coin(1.75+.03*math.sin(i*2),-.35+.03*math.cos(i*3),i*.135)
    for i in range(3): coin(1.05+.03*math.sin(i*2.5),-1.05,i*.135)
    coin(-1.75,-1.0,.0); coin(-1.62,-.62,.42,(74,-14))
    key(900,(0,0,1.3)); camera((0,-13,2.7),(.05,0,1.5),62); w_,h_=1400,1050
elif name=="kotlin":
    stage(CO["mango"]); text("{",-2.0,.1,1.42,3.5,M["cobalt"],.24,rz=16,bev=.05); text("}",2.0,.1,1.42,3.5,M["cobalt"],.24,rz=-16,bev=.05)
    wh=mat("cup","#fbf9f6",.35,coat=.3); lathe(0,-.1,0,rprof([(0,0),(.45,0),(1.05,.1),(1.12,.17),(1.02,.17),(.5,.09),(0,.09)],.04),wh)
    lathe(0,-.1,.1,rprof([(0,0),(.34,0),(.38,.05),(.62,.35),(.72,.78),(.74,1.1),(.69,1.1),(.67,.8),(.57,.4),(.3,.12),(0,.1)],.05),wh); lathe(0,-.1,1.06,[(0,0),(.685,0)],mat("coffee","#5a2a12",.55)); h=ring(.86,-.1,.72,.27,.07,wh,(90,0,0)); h.scale=(1,1.15,1)
    for k,dx in enumerate((-.2,.18)): string([(dx,-.1,1.35),(dx+.16,-.1,1.65),(dx-.16,-.1,2.0),(dx+.14,-.1,2.35),(dx,-.1,2.7)],M["white"],.045)
    key(880,(0,0,1.2)); camera((0,-13,3.1),(0,0,1.38),62); w_,h_=1400,1050
elif name=="price":
    stage(CO["ink"]); wt=M["white"]; ik=M["ink"]
    block("wireless",-1.55,0,2.35,M["coral"],wt,rot=5); block("headphones",-1.35,.88,2.75,M["cobalt"],wt,rot=-4); block("black",-1.6,1.76,1.65,M["lilac"],ik,rot=7)
    g=tagshape(1.7,2.3,M["mango"],.45); g.location=(1.75,.1,.02); g.rotation_euler=(math.radians(-6),math.radians(6),math.radians(-12)); text("$ ?",0,-.09,.95,.95,ik,.012,parent=g,bev=.003); r=ring(0,-.085,2.3-.42,.2,.045,wt); r.parent=g
    string([(1.93,.5,1.85),(1.94,.3,1.92),(1.95,-.12,1.98),(1.85,-.2,2.5),(2.1,.0,3.0),(2.4,.3,3.7),(2.2,.6,5)],wt,.035)
    key(1250,(0,0,1.2)); camera((0,-13,2.5),(0,0,1.32),62); w_,h_=1400,1050
elif name=="word":
    stage(CO["mint"]); wt=M["white"]; ik=M["ink"]
    block("Black",-2.05,0,1.7,wt,ik,rot=4); block("phone",-.2,0,1.8,wt,ik,rot=-3); block("case",1.62,0,1.6,wt,ik,rot=3)
    e=block("Electronics",.35,1.5,2.9,M["mango"],ik,rot=0); e.rotation_euler[1]=math.radians(-7)
    key(980,(0,0,1)); camera((0,-13,2.3),(-.1,0,1.18),62); w_,h_=1400,1050
elif name in("results","story"):
    # two blocks drawn to scale, products right out of 100. results: my first network and trained Llama. story: Llama before and after training
    stage(CO["lilac"],3.2); X=2.35 if name=="results" else 0; U=2.75/76
    def col(x,v,m,cap,w=1.75):
        b=slab(rbox(w,v*U,.12),1.5,m,.06); b.location=(x,.1,0); top=v*U
        text(str(v),x,-.67,top-(.52 if v>30 else v*U/2+.02),.98 if v>30 else .74,M["white"],.02,bev=.004)
        if v>30: text(cap,x,-.67,top-1.17,.31,M["white"],.012,bev=.002)
        return top
    a=col(X-1.15,26 if name=="results" else 22,M["coral"],""); z=col(X+.75,76,M["cobalt"],"of 100")
    wool=mat("wool","#fffaf0",.95); skin=mat("skin","#f3dfc4",.8); dark=mat("dark","#1c2136",.25,coat=.5)
    L=bpy.data.objects.new("L",None); bpy.context.collection.objects.link(L)
    def ball(x,y,q,rx,ry,rz,m,rot=(0,0,0)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(x,y,q),segments=48,ring_count=24); o=bpy.context.object; o.scale=(rx,ry,rz); o.rotation_euler=[math.radians(k) for k in rot]; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=L; return o
    for lx in (-.33,.33):
        for ly in (-.15,.15): o=lathe(lx,ly,0,rprof([(0,0),(.082,0),(.082,.09),(.075,.1),(.085,.62),(0,.62)],.02),skin); o.parent=L; ball(lx,ly,.03,.088,.088,.05,dark); ball(lx,ly,.47,.13,.13,.17,wool)
    ball(0,0,.78,.55,.33,.32,wool)
    import random; random.seed(4)
    for i in range(46):
        t=random.uniform(0,2*math.pi); u=random.uniform(-.75,.95); r=math.sqrt(1-u*u); ball(.5*r*math.cos(t),.29*r*math.sin(t),.78+.27*u,.135,.125,.12,wool)
    for i in range(9): k=i/8; ball(-.40-.14*k,0,.92+.66*k,.185-.045*k,.175-.045*k,.13,wool)
    ball(-.62,0,1.70,.17,.155,.16,wool); ball(-.70,0,1.66,.17,.125,.125,skin); ball(-.84,0,1.61,.105,.09,.085,skin)
    for k in range(5): ball(-.54+.03*k,-.07+.035*k,1.84+.012*(k%2),.075,.07,.065,wool)
    for ly in (-.1,.1): ball(-.52,ly,1.95,.045,.03,.145,skin,(12 if ly<0 else -12,14,0)); ball(-.545,ly*1.05,1.95,.022,.018,.1,M["pink"],(12 if ly<0 else -12,14,0)); ball(-.765,ly*1.12,1.715,.03,.02,.036,dark); ball(-.775,ly*1.28,1.728,.009,.007,.01,M["white"])
    ball(-.935,-.03,1.635,.012,.012,.014,dark); ball(-.935,.03,1.635,.012,.012,.014,dark)
    ball(.55,0,.95,.12,.11,.13,wool); ball(.61,0,1.0,.08,.08,.09,wool)
    g=ball(.1,0,.86,.36,.365,.285,M["mango"]); ball(.1,0,.865,.27,.372,.29,M["coral"])
    ring(-.47,0,1.18,.165,.03,M["coral"],(0,18,0)).parent=L
    c=carton(.1,-.02,1.13,"tex/front_en.png",rot=.5,s=.4); c.parent=L
    L.location=(X+.8,.05,z); L.rotation_euler[2]=math.radians(24); L.scale=(.98,)*3
    key(900,(X,0,1.9))
    if name=="results": camera((-.15,-16,3.3),(-.15,0,2.28),47); w_,h_=2200,1050
    else: camera((0,-16,3.3),(-.12,0,2.38),61); w_,h_=1800,1050
render(out,int(w_*scale),int(h_*scale),samples)
