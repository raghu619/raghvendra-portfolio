import sys; sys.path.insert(0,"."); from lib import *
state,layout,scale,samples,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
reset()
C=dict(before=dict(wall="#d6381d",board="#e95a3c",a="#f58a70",b="#ffd9cd",c="#c9351c",d="#ffb7a3"),after=dict(wall="#2149e0",board="#3d64f2",a="#6d8cff",b="#dbe4ff",c="#1a37b0",d="#a5baff"))[state]
M={k:mat(k,C[k],.5,coat=.15) for k in "abcd"}
box(0,2.2,-6,40,.2,16,mat("wall",C["wall"],.9),0)
box(0,.35,-.26,40,3.3,.26,mat("board",C["board"],.55),.035)
X=1.95
carton(X,0,0,"tex/front_de.png" if state=="before" else "tex/front_en.png",rot=.36,s=1.12)
if state=="before":
    # paint tin
    r=.62; lathe(X-1.75,.35,0,rprof([(0,0),(r,0),(r,.06),(r-.03,.09),(r-.03,1.12),(r,1.15),(r,1.24),(r-.07,1.24),(r-.07,1.2),(0,1.2)],.02),M["b"])
    lathe(X-1.75,.35,.3,[(r-.022,0),(r-.022,.55)],M["c"])
    # brick stack
    br=mat("brick",C["d"],.85); i=0
    for z,row in enumerate(((0,1,2),(0,1),(0,))):
        for k in row: box(X+1.62+(k+z*.5)*.74+(.03 if z==1 else 0),.25,z*.375,.7,.52,.35,br if (k+z)%2 else M["a"],.03,rot=(.05 if z==2 else 0))
    # cone
    cx=X+4.35; box(cx,.4,0,1.15,1.15,.1,M["b"],.05); lathe(cx,.4,.1,rprof([(.46,0),(.09,1.5),(0,1.5)],.05),M["b"]); 
    for h0,h1 in ((.4,.68),(.95,1.15)): lathe(cx,.4,.1,[(.46-.37*h0/1.5+.006,h0),(.46-.37*h1/1.5+.006,h1)],M["c"])
else:
    def bottle(x,y,s,m,cap,lab):
        p=rprof([(0,0),(.36,0),(.37,.05),(.37,1.05),(.30,1.32),(.13,1.55),(.12,1.95),(.15,1.97),(.15,2.03),(0,2.03)],.07); lathe(x,y,0,[(a*s,b*s) for a,b in p],m); lathe(x,y,1.86*s,[(q*s,w*s) for q,w in rprof([(.165,0),(.165,.26),(0,.26)],.03)],cap); lathe(x,y,.34*s,[(.375*s,0),(.375*s,.5*s)],lab)
    def can(x,y,m,b): lathe(x,y,0,rprof([(0,.03),(.27,.03),(.29,0),(.36,.1),(.36,1.02),(.3,1.12),(.3,1.16),(.27,1.16),(.26,1.12),(0,1.12)],.03),m); lathe(x,y,.34,[(.366,0),(.366,.42)],b)
    bottle(X-1.72,.4,1.0,M["b"],M["c"],M["a"])
    can(X+1.5,.2,M["a"],M["b"]); can(X+2.36,.42,M["b"],M["c"])
    bottle(X+3.35,.4,.96,M["d"],M["b"],M["c"]); can(X+4.35,.2,M["d"],M["a"])
# shelf-edge tag
tw=(1500 if state=="before" else 830)/330*.4
bpy.ops.mesh.primitive_plane_add(size=1,location=(X-.56+tw/2,-1.345,-.2),rotation=(math.radians(82),0,0)); t=bpy.context.object; t.scale=(tw,.4,1); t.data.materials.append(mat("tag",img=f"tex/tag_{state}.png",rough=.6)); so=t.modifiers.new("s","SOLIDIFY"); so.thickness=.02
light((-4.5,-7,7.5),(X,0,.7),4.2,960,"#fff6e8"); light((7.5,-5,4),(X,0,.8),4,230,"#ffffff"); light((X,-3,6.5),(X,1.5,0),3,70)
world("#ffffff",.36)
if layout=="wide": camera((0,-15.5,2.2),(0,0,1.36),62); W,H=2400,1240
else: camera((X+.12,-13.5,2.1),(X+.12,0,1.12),96); W,H=1200,1080
render(out,int(W*scale),int(H*scale),samples)
