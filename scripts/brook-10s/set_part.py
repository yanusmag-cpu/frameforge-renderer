import bpy,math,os,random,json
D0=os.path.dirname(os.path.abspath(__file__))
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(D0,'lib.py')).read())
FPS=30; NF=300
sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=NF
def T(f): return (f-1)/FPS
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def seg(t,a,b): return max(0,min(1,(t-a)/(b-a)))
random.seed(7)
# ================= WORLD (night sky + stars)
W=bpy.data.worlds.new("W"); sc.world=W; W.use_nodes=True; nt=W.node_tree
bg=nt.nodes["Background"]; tc=nt.nodes.new("ShaderNodeTexCoord"); vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=180
cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=0.0; cr.color_ramp.elements[0].color=(3,3,3.5,1); cr.color_ramp.elements[1].position=0.035; cr.color_ramp.elements[1].color=(0,0,0,1)
sep=nt.nodes.new("ShaderNodeSeparateXYZ"); gr=nt.nodes.new("ShaderNodeValToRGB"); gr.color_ramp.elements[0].color=(0.05,0.06,0.16,1); gr.color_ramp.elements[1].color=(0.004,0.006,0.03,1)
mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='RGBA'; mx.blend_type='ADD'; mx.inputs[0].default_value=1
nt.links.new(tc.outputs["Generated"],vo.inputs["Vector"]); nt.links.new(vo.outputs["Distance"],cr.inputs[0])
nt.links.new(tc.outputs["Generated"],sep.inputs[0]); nt.links.new(sep.outputs["Z"],gr.inputs[0])
nt.links.new(gr.outputs[0],mx.inputs[6]); nt.links.new(cr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.0
# ================= STREET
ASPH=mat("asphalt",(40,41,48),0.8); SW=mat("sidewalk",(150,148,145),0.8); CURB=mat("curb",(185,183,178),0.7)
rbox((160,90,0.4),(0,0,-0.2),ASPH,0)
for sy in (1,-1):
    y0=1.5 if sy>0 else -19.5
    rbox((160,7,0.35),(0,y0,0.0),SW,0.05); rbox((160,0.4,0.42),(0,y0-3.5*sy,0.02),CURB,0.08)
    for i in range(-26,27): rbox((0.06,7,0.36),(i*3.0,y0,0.01),mat("seam",(110,108,105),0.9),0)
    rbox((160,7,0.3),(0,y0+7*sy,-0.03),mat("grass",(52,92,50),0.95),0)
YL=mat("yellow",(235,190,50),0.6); WL=mat("white",(235,235,235),0.6)
for i in range(-20,21): rbox((3,0.25,0.02),(i*6,-9,0.005),YL,0)
for y in (-3.2,-14.8): rbox((160,0.2,0.02),(0,y,0.005),WL,0)
for x in range(-12,13,6): rbox((0.18,4,0.02),(x,-4.6,0.006),WL,0)
# ================= HOUSES
palette=[(240,150,125),(150,212,190),(178,160,220),(245,215,120),(140,190,235),(240,170,200),(170,196,150)]
WIN=mat("win",(255,196,120),0.4,emit=5); DWIN=mat("darkwin",(28,36,58),0.15); TRIM=mat("trim",(245,245,245),0.5)
CURT=mat("curtain",(170,50,60),0.9); DOOR=mat("door",(80,52,36),0.5); ROOFD=mat("roofdark",(54,54,60),0.6)
PL=mat("porchlight",(255,220,160),0.3,emit=12); FENCE=mat("fence",(245,245,245),0.6)
def house(x,y,face,i):
    s=1 if face>0 else -1  # face>0: front faces -Y
    c=palette[i%len(palette)]; up=(245,242,236) if i%2 else (60,64,72)
    fy=y-5*s
    rbox((12,10,8),(x,y,4),mat("h%d"%i,c,0.6),0.2)
    ux=1 if i%2 else -1
    rbox((10,9,6.5),(x+ux,y+0.5*s,11.25),mat("hu%d"%i,up,0.6),0.2)
    rbox((10.4,9.4,0.5),(x+ux,y+0.5*s,14.7),TRIM,0.1); rbox((12.4,10.4,0.4),(x,y,8.1),TRIM,0.08)
    for k,wx in enumerate((-2.8,0.4,3.6)):
        lit=(i+k)%3!=0; wz=11.3; wy=fy+0.5*s-0.18*s
        rbox((2.0,0.35,2.4),(x+ux+wx-0.6,wy,wz),WIN if lit else DWIN,0.06)
        rbox((2.5,0.45,0.25),(x+ux+wx-0.6,wy,wz-1.35),TRIM,0.05); rbox((2.5,0.45,0.25),(x+ux+wx-0.6,wy,wz+1.35),TRIM,0.05)
        if lit: rbox((0.7,0.4,2.3),(x+ux+wx-1.25,wy-0.02*s,wz),CURT,0.05)
    dx=x-3.2
    rbox((1.9,0.3,3.6),(dx,fy-0.1*s,1.8),DOOR,0.06); rbox((0.25,0.32,2.6),(dx+0.55,fy-0.15*s,1.9),WIN,0.04)
    rbox((3.6,2.6,0.3),(dx,fy-1.4*s,4.4),ROOFD,0.08)
    for px in (-1.6,1.6): cyl(0.12,4.2,(dx+px,fy-2.5*s,2.2),TRIM)
    rbox((3.6,2.6,0.35),(dx,fy-1.4*s,0.25),mat("porch",(160,158,150),0.8),0.05)
    pl=rbox((0.4,0.3,0.4),(dx-1.3,fy-0.2*s,3.6),PL,0.05)
    L=bpy.data.lights.new("pl","POINT"); L.energy=60; L.use_shadow=False; L.color=(1,0.8,0.55); L.shadow_soft_size=0.3; lo=bpy.data.objects.new("pl",L); lo.location=(dx-1.3,fy-0.6*s,3.5); sc.collection.objects.link(lo)
    gx=x+3
    rbox((4.4,0.3,3.6),(gx,fy-0.1*s,1.9),TRIM,0.05)
    for k in range(6): rbox((4.0,0.35,0.55),(gx,fy-0.15*s,0.45+k*0.6),mat("garage",(225,225,230),0.5),0.05)
    rbox((2.4,0.3,2.0),(x+0.2,fy-0.12*s,4.6),WIN if i%2==0 else DWIN,0.06)
    for k in range(9): rbox((0.25,0.15,1.1),(x-5.6+k*0.7,y-11.7*s,0.55),FENCE,0.04)
    rbox((6,0.12,0.15),(x-2.8,y-11.7*s,0.95),FENCE,0.03)
    cyl(0.07,1.4,(x+0.8,y-11.7*s,0.7),mat("post",(60,60,60),0.4)); rbox((0.5,0.8,0.45),(x+0.8,y-11.7*s,1.5),mat("mail",(30,60,150),0.4,0.3),0.12)
    for k in range(4): sphere(0.6+0.15*(k%2),(x-5+k*1.4,fy-0.9*s,0.55),mat("bush",(56+(k*9)%20,104,56),0.9),(1,1,0.8))
    rbox((1.0,1.0,1.4),(x+6.4,fy+0.8*s,0.7),mat("bin",(40,90,50),0.6),0.1)
    # tree
    tx=x-6.0; ty=y-9*s; cyl(0.22,3.5,(tx,ty,1.75),mat("bark",(92,66,46),0.9))
    for k in range(6): a=k*1.1; sphere(1.1,(tx+math.cos(a)*0.8,ty+math.sin(a)*0.8,3.8+(k%2)*0.5),mat("leaf%d"%(k%3),[(60,118,60),(72,132,64),(52,104,58)][k%3],0.85))
    if i%3==0:
        for k in range(12): sphere(0.09,(dx-1.6+k*0.29,fy-2.65*s,4.2-math.sin(k/11*math.pi)*0.3),mat("fl%d"%(k%4),[(255,90,90),(255,220,90),(90,200,255),(120,255,140)][k%4],0.3,emit=20))
for i,x in enumerate(range(-42,43,14)):
    house(x,17,1,i); house(x+7,-36,-1,i+3)
# back skyline
for i in range(40):
    x=-120+i*6+random.uniform(-2,2); h=random.uniform(14,40); y=random.choice([60,-80])
    rbox((5,5,h),(x,y,h/2),mat("bld",(30,34,52),0.7),0.2)
    for k in range(int(h/3)):
        if random.random()<0.4: rbox((1,0.2,1.2),(x+random.uniform(-1.5,1.5),y-2.55*(1 if y>0 else -1),2+k*3),WIN if random.random()<0.6 else mat("bw",(160,210,255),0.3,emit=4),0)
# street lamps, poles, props
LAMP=mat("lamp",(55,58,66),0.4,0.6); BULB=mat("bulb",(255,214,150),0.3,emit=30)
for lx in range(-35,36,14):
    for sy,yb in ((1,-1.6),(-1,-16.4)):
        cyl(0.16,9,(lx,yb,4.5),LAMP); rbox((0.3,2.4,0.3),(lx,yb-1.1*sy,9),LAMP,0.1)
        rbox((0.8,1.1,0.3),(lx,yb-2.2*sy,8.85),BULB,0.1)
        L=bpy.data.lights.new("sl","SPOT"); L.energy=1800; L.use_shadow=abs(lx)<10 and sy>0; L.color=(1,0.8,0.6); L.spot_size=2.0; L.spot_blend=0.6; L.shadow_soft_size=0.6
        lo=bpy.data.objects.new("sl",L); lo.location=(lx,yb-2.2*sy,8.6); sc.collection.objects.link(lo)
WOOD=mat("pole",(100,76,56),0.9)
prev=None
for px in range(-42,43,14):
    cyl(0.18,12,(px+7,6,6),WOOD); rbox((3,0.25,0.25),(px+7,6,11.5),WOOD,0.05)
    if prev is not None:
        for o in (-1.2,0,1.2):
            a=Vector((prev+o,6,11.6)); b=Vector((px+7+o,6,11.6)); 
            for k in range(8):
                p0=a.lerp(b,k/8); p1=a.lerp(b,(k+1)/8); p0.z-=math.sin(k/8*math.pi)*0.9; p1.z-=math.sin((k+1)/8*math.pi)*0.9
                d=p1-p0; cyl(0.03,d.length,(p0+p1)/2,mat("wire",(15,15,15),0.5),rot=(0,math.atan2(d.length,0) if False else math.pi/2,0)).rotation_euler=d.to_track_quat('Z','Y').to_euler()
    prev=px+7
RED=mat("hyd",(210,30,30),0.4,0.2)
for hx in (-20,9,26):
    cyl(0.3,1.1,(hx,-1.3,0.7),RED); sphere(0.3,(hx,-1.3,1.25),RED); cyl(0.12,0.9,(hx,-1.3,0.8),RED,rot=(math.pi/2,0,0))
for bx in (-14.5,18):
    for k in range(3): sphere(0.55,(bx+k*0.7,4.4,0.7),mat("bag",(20,20,22),0.3),(1,0.9,0.85))
for cx in (11.5,13): 
    cyl(0.5,0.12,(cx,-2.8,0.25),mat("cone",(240,110,20),0.5)); bpy.ops.mesh.primitive_cone_add(radius1=0.38,radius2=0.05,depth=1.2,location=(cx,-2.8,0.85)); bpy.context.object.data.materials.append(mat("cone",(240,110,20),0.5))
# parked cars
def car(x,y,yaw,c,style=1):
    r=empty((x,y,0)); r.rotation_euler=(0,0,yaw)
    CM=mat("car%s"%str(c),c,0.22,0.3,coat=1); GL=mat("glass",(15,20,30),0.05,0.6)
    L,Wd=(6.6,2.9) if style==1 else (7.2,3.1)
    rbox((L,Wd,1.3),(0,0,1.15),CM,0.45,parent=r); rbox((L*0.55,Wd*0.94,1.15),(-0.2,0,2.3),CM,0.4,parent=r); rbox((L*0.52,Wd*0.95,0.85),(-0.2,0,2.35),GL,0.3,parent=r)
    for wx in (-L/2+1.3,L/2-1.3):
        for wy in (-Wd/2,Wd/2): cyl(0.6,0.5,(wx,wy,0.62),mat("tire",(20,20,22),0.8),rot=(math.pi/2,0,0),parent=r); cyl(0.33,0.52,(wx,wy,0.62),mat("rim",(200,200,205),0.2,1),rot=(math.pi/2,0,0),parent=r)
    for wy in (-0.9,0.9): rbox((0.12,0.7,0.35),(L/2,wy,1.35),mat("hl",(255,245,220),0.2,emit=8),0.06,parent=r); rbox((0.12,0.7,0.3),(-L/2,wy,1.35),mat("tl",(255,30,30),0.2,emit=6),0.06,parent=r)
    return r
REDCAR=car(-11,-4.8,0,(170,30,40)); car(20,-4.8,math.pi,(30,30,34),2); car(-24,-13,0,(240,240,240),2); car(30,-13.2,math.pi,(40,80,160))
# ================= UFO
UFO=empty((0,0,0)); 
cyl(5,0.7,(0,0,0),mat("ufo",(180,186,200),0.25,0.8),parent=UFO); cyl(5.6,0.35,(0,0,-0.3),mat("ufo2",(120,126,140),0.3,0.8),parent=UFO)
sphere(2.6,(0,0,0.5),mat("dome",(120,230,255),0.05,emit=1.5),(1,1,0.6),parent=UFO)
RIM=mat("rim",(120,255,160),0.2,emit=30)
for k in range(16): a=k/16*2*math.pi; sphere(0.28,(math.cos(a)*5.35,math.sin(a)*5.35,-0.25),RIM,parent=UFO)
cyl(2.2,0.1,(0,0,-0.55),mat("under",(150,255,190),0.2,emit=20),parent=UFO)
bm=mat("beam",(120,255,170),0.2,emit=3)
bm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.12
bpy.ops.mesh.primitive_cone_add(radius1=6,radius2=1.8,depth=24,location=(0,0,-12.5)); beam=bpy.context.object; beam.data.materials.append(bm); beam.parent=UFO
ul=bpy.data.lights.new("ufoL","SPOT"); ul.energy=9000; ul.color=(0.5,1,0.7); ul.spot_size=0.9; ulo=bpy.data.objects.new("ufoL",ul); ulo.parent=UFO; ulo.location=(0,0,-1); sc.collection.objects.link(ulo)
# ================= STREET LIGHTING
def area(loc,rot,energy,c,size):
    L=bpy.data.lights.new("a","AREA"); L.energy=energy; L.color=c; L.size=size; o=bpy.data.objects.new("a",L); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); return L
area((-8,-10,10),(math.radians(50),0,math.radians(-35)),2200,(1,0.82,0.62),7)
area((10,-9,7),(math.radians(60),0,math.radians(40)),800,(0.6,0.7,1.0),6)
area((0,8,10),(math.radians(-45),0,0),1800,(0.45,0.55,1.0),9)
moon=bpy.data.lights.new("moon","SUN"); moon.energy=0.35; moon.color=(0.6,0.7,1.0); mo=bpy.data.objects.new("moon",moon); mo.rotation_euler=(math.radians(50),0,math.radians(30)); sc.collection.objects.link(mo)
