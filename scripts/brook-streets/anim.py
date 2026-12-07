import bpy,math,os,random
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py')).read())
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
car(-11,-4.8,0,(170,30,40)); car(20,-4.8,math.pi,(30,30,34),2); car(-24,-13,0,(240,240,240),2); car(30,-13.2,math.pi,(40,80,160))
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
# ================= CAST
GOLD=mat("gold",(255,190,60),0.2,1); SILV=mat("silver",(220,225,235),0.15,1)
def durag(c,col=(18,18,22)):
    blk=mat("durag%s"%str(col),col,0.18,coat=0.6); n=c.neck
    rbox((1.36,1.26,0.62),(0,0.04,1.09),blk,0.24,parent=n); rbox((1.0,0.12,1.4),(0,0.66,0.45),blk,0.05,parent=n)
    rbox((0.26,0.14,0.9),(-0.3,0.72,-0.05),blk,0.05,rot=(0.25,0,0.2),parent=n); rbox((0.26,0.14,0.9),(0.3,0.72,-0.05),blk,0.05,rot=(0.25,0,-0.2),parent=n)
def jv_x(c):
    durag(c); r=c.root
    rbox((1.7,0.55,0.7),(0,0.42,4.1),mat("hood",(170,22,32),0.75),0.22,parent=r)
    rbox((1.5,0.12,0.75),(0,-0.52,2.55),mat("pocket",(150,18,28),0.75),0.08,parent=r)
    for sx in (-0.28,0.28): cyl(0.035,0.8,(sx,-0.52,3.55),mat("str",(245,245,245),0.5),parent=r)
    torus(0.55,0.05,(0,-0.47,3.75),SILV,rot=(math.pi/2-0.15,0,0),parent=r); rbox((0.22,0.06,0.3),(0,-0.55,3.18),SILV,0.04,parent=r)
def dre_x(c):
    afro=mat("afro",(22,16,14),0.95); n=c.neck; r=c.root
    for i in range(26):
        a=i*2.39996; rr=0.35+0.45*((i*7)%10)/10; sphere(0.42,(math.cos(a)*rr*0.95,math.sin(a)*rr*0.7+0.08,1.1+((i*3)%5)*0.06),afro,parent=n)
    sphere(0.75,(0,0.12,1.2),afro,(1.1,0.95,0.7),parent=n)
    puff=mat("puff",(20,20,24),0.3,coat=0.5)
    for z in (2.35,2.98,3.6): rbox((2.18,1.16,0.66),(0,0,z),puff,0.3,parent=r)
    rbox((2.0,0.3,0.4),(0,0.0,4.12),mat("collar",(230,170,40),0.6),0.12,parent=r)
    torus(0.48,0.07,(0,-0.6,3.7),GOLD,rot=(math.pi/2-0.1,0,0),parent=r); sphere(0.14,(0,-0.64,3.18),GOLD,parent=r)
def tank_x(c):
    bn=mat("beanie",(25,25,28),0.9); n=c.neck
    rbox((1.38,1.28,0.6),(0,0.03,1.1),bn,0.24,parent=n); rbox((1.42,1.32,0.24),(0,0.03,0.83),bn,0.1,parent=n)
    torus(0.5,0.045,(0,-0.47,3.75),GOLD,rot=(math.pi/2-0.15,0,0),parent=c.root)
def masked_x(col):
    def f(c):
        n=c.neck; MK=mat("mask",(16,16,18),0.95)
        for ch in c.neck.children:
            pass
        rbox((1.34,1.24,1.24),(0,0,0.55),MK,0.22,parent=n); rbox((1.38,1.28,0.3),(0,0,1.15),MK,0.12,parent=n)
        c.face.location.y-=0.03
        r=c.root; rbox((2.04,1.04,0.2),(0,0,3.9),mat("stripe%s"%str(col),(245,245,245),0.6),0.06,parent=r)
        for sx in (-1,1): rbox((0.12,1.02,2.0),(sx*0.75,0,3.05),mat("trk",(245,245,245),0.6),0.03,parent=r)
    return f
def nana_x(c):
    hair=mat("grey",(205,205,212),0.8); n=c.neck; r=c.root
    rbox((1.38,1.28,0.42),(0,0.04,1.13),hair,0.18,parent=n); sphere(0.42,(0,0.25,1.45),hair,(1,1,0.85),parent=n)
    torus(0.38,0.06,(0,0.25,1.47),mat("band",(170,90,200),0.5),parent=n)
    gl=mat("glasses",(30,30,35),0.3,0.4)
    for sx in (-0.3,0.3): torus(0.19,0.025,(sx,-0.63,0.59),gl,rot=(math.pi/2,0,0),parent=n)
    rbox((0.18,0.04,0.04),(0,-0.63,0.61),gl,0.01,parent=n)
    rbox((1.0,0.1,0.7),(0,-0.5,3.75),mat("blouse",(250,248,240),0.6),0.08,parent=r)
    for z in (3.3,2.9,2.5): sphere(0.07,(0.25,-0.53,z),mat("btn",(250,230,180),0.3),parent=r)
    for i in range(13): a=math.pi*(0.15+0.7*i/12); sphere(0.06,(math.cos(a)*0.45,-0.52,3.95-math.sin(a)*0.35),mat("pearl",(250,248,245),0.15),parent=r)
    rbox((2.1,1.1,1.3),(0,0,1.35),mat("skirt",(110,60,90),0.8),0.2,parent=r)
def granny_x(c):
    n=c.neck; hair=mat("white",(240,240,242),0.8)
    rbox((1.38,1.28,0.42),(0,0.04,1.13),hair,0.18,parent=n)
    for k in range(5): cyl(0.16,0.5,(-0.5+k*0.25,-0.1+(k%2)*0.3,1.4),mat("roller",(255,140,190),0.4),rot=(0,math.pi/2,0),parent=n)
    gl=mat("glasses2",(200,120,60),0.3,0.4)
    for sx in (-0.3,0.3): torus(0.19,0.025,(sx,-0.63,0.59),gl,rot=(math.pi/2,0,0),parent=n)
    rbox((2.1,1.1,1.3),(0,0,1.35),mat("skirt2",(70,110,160),0.8),0.2,parent=c.root)
CAST={}
CAST['JV']=character2("JV",(0,1.6,0.18),0,(150,100,70),(196,28,40),(28,28,32),(250,250,250),(200,30,40),"face_jv.png",1,jv_x)
CAST['Dre']=character2("Dre",(-2.9,2.6,0.18),0.1,(100,66,48),(20,20,24),(60,90,150),(200,160,100),(90,60,30),"face_dre_nah.png",1,dre_x,shirtArms=(20,20,24))
CAST['Tank']=character2("Tank",(2.6,0.9,0.18),-0.12,(170,118,80),(245,245,245),(28,28,32),(220,40,40),(250,250,250),"face_tank_ann.png",0.72,tank_x)
CAST['C1']=character2("C1",(-5.6,3.6,0.18),0.2,(120,80,58),(185,25,35),(150,20,30),(30,30,30),(240,240,240),"face_mask1.png",1,masked_x(1))
CAST['C2']=character2("C2",(5.4,3.4,0.18),-0.25,(150,100,70),(185,25,35),(150,20,30),(250,250,250),(30,30,30),"face_mask2.png",1,masked_x(2))
# bats
def bat(parent,col):
    b=empty((0,0,-1.95),parent); b.rotation_euler=(-math.pi/2,0,0)
    BM=mat("bat%s"%str(col),col,0.4)
    cyl(0.12,1.0,(0,0,0.2),mat("grip",(30,30,30),0.8),parent=b); cyl(0.2,1.2,(0,0,1.2),BM,parent=b); cyl(0.27,1.1,(0,0,2.3),BM,parent=b); sphere(0.27,(0,0,2.85),BM,parent=b)
    return b
bat(CAST['C1'].sh[1],(196,150,96)); bat(CAST['C2'].sh[0],(40,40,44)); bat(CAST['Dre'].sh[1],(200,200,205))
# Tank phone
ph=empty((0,0,-2.0),CAST['Tank'].sh[1]); ph.rotation_euler=(1.25,0,0)
rbox((0.62,0.08,1.2),(0,0,0.35),mat("phone",(15,15,18),0.2),0.08,parent=ph)
scrA=plane((0.54,1.08),(0,-0.05,0.35),img_mat("phone_call.png",emit=3),parent=ph); scrB=plane((0.54,1.08),(0,-0.052,0.35),img_mat("phone_dec.png",emit=3),parent=ph)
# police car
PC=empty((2.8,10.5,0)); PC.rotation_euler=(0,0,-math.pi/2+0.25)
CMw=mat("pcw",(240,240,240),0.25,0.2,coat=1); CMb=mat("pcb",(20,20,26),0.25,0.2,coat=1)
rbox((6.6,2.9,1.3),(0,0,1.15),CMb,0.45,parent=PC); rbox((3.0,2.92,1.32),(0,0,1.15),CMw,0.4,parent=PC); rbox((3.6,2.7,1.15),(-0.2,0,2.3),CMw,0.4,parent=PC); rbox((3.4,2.75,0.85),(-0.2,0,2.35),mat("glass",(15,20,30),0.05,0.6),0.3,parent=PC)
for wx in (-2,2):
    for wy in (-1.45,1.45): cyl(0.6,0.5,(wx,wy,0.62),mat("tire",(20,20,22),0.8),rot=(math.pi/2,0,0),parent=PC)
rbox((2.0,0.6,0.3),(-0.2,0,3.05),mat("lb",(25,25,25),0.4),0.1,parent=PC)
LR=rbox((0.9,0.55,0.35),(-0.7,0,3.25),mat("lr",(255,30,30),0.2,emit=40),0.1,parent=PC); LB=rbox((0.9,0.55,0.35),(0.3,0,3.25),mat("lbb",(40,90,255),0.2,emit=40),0.1,parent=PC)
plane((2.4,0.55),(0.2,-1.47,1.4),img_mat("sign_police.png",rough=0.4),rot=(math.pi/2,0,0),parent=PC)
lr=bpy.data.lights.new("lr","POINT"); lr.color=(1,0.1,0.1); lr.shadow_soft_size=0.3; lro=bpy.data.objects.new("lr",lr); lro.parent=PC; lro.location=(-0.7,0,3.8); sc.collection.objects.link(lro)
lb=bpy.data.lights.new("lb","POINT"); lb.color=(0.15,0.3,1); lb.shadow_soft_size=0.3; lbo=bpy.data.objects.new("lb",lb); lbo.parent=PC; lbo.location=(0.3,0,3.8); sc.collection.objects.link(lbo)
# ================= MUGSHOT ROOM at x=300
MX=300
rbox((30,20,0.4),(MX,0,-0.2),mat("mfloor",(70,72,78),0.7),0)
rbox((30,0.6,16),(MX,4,8),mat("mwall",(210,214,222),0.6),0)
for h in range(1,9): rbox((30,0.05,0.07),(MX,3.68,h),mat("hl",(40,40,44),0.5),0); 
plane((10,1.1),(MX,3.66,10.6),img_mat("sign_pd.png",rough=0.5),rot=(math.pi/2,0,0))
area_=bpy.data.lights.new("fluo","AREA"); area_.energy=900; area_.color=(0.92,0.96,1); area_.size=8; ao=bpy.data.objects.new("fluo",area_); ao.location=(MX,-3,12); ao.rotation_euler=(math.radians(20),0,0); sc.collection.objects.link(ao)
fl=bpy.data.lights.new("flash","POINT"); fl.shadow_soft_size=1.2; flo=bpy.data.objects.new("flash",fl); flo.location=(MX,-9,5); sc.collection.objects.link(flo)
NANA=character2("Nana",(MX-1.8,1.2,0),0,(118,80,58),(130,70,170),(110,60,90),(255,150,200),(255,120,180),"face_nana_smug.png",1,nana_x)
GRAN=character2("Gran",(MX+1.8,1.2,0),0,(225,180,150),(150,200,160),(70,110,160),(240,240,240),(200,200,200),"face_granny.png",0.95,granny_x)
for c,img in ((NANA,"board_nana.png"),(GRAN,"board_granny.png")):
    c.sh[0].rotation_euler=(-0.75,0,0.3); c.sh[1].rotation_euler=(-0.75,0,-0.3)
    plane((1.9,1.07),(0,-1.75,2.35),img_mat(img,rough=0.6),rot=(math.pi/2,0,0),parent=c.root)
# cat on stool at MX+40
CX=MX+40
rbox((30,20,0.4),(CX,0,-0.2),mat("mfloor",(70,72,78),0.7),0); rbox((30,0.6,16),(CX,4,8),mat("mwall",(210,214,222),0.6),0)
for h in range(1,9): rbox((30,0.05,0.07),(CX,3.68,h),mat("hl",(40,40,44),0.5),0)
plane((10,1.1),(CX,3.66,8.6),img_mat("sign_pd.png",rough=0.5),rot=(math.pi/2,0,0))
cyl(1.0,0.2,(CX,1,2.0),mat("stool",(150,40,40),0.4)); 
for a in range(3): cyl(0.08,2.0,(CX+math.cos(a*2.1)*0.6,1+math.sin(a*2.1)*0.6,1.0),mat("sl",(60,60,64),0.3,0.8))
OR=mat("cat",(235,140,50),0.8); CAT=empty((CX,1,2.1))
rbox((1.6,2.2,1.4),(0,0.3,0.75),OR,0.4,parent=CAT); rbox((1.6,1.3,1.3),(0,-0.6,1.95),OR,0.4,parent=CAT)
for sx in (-0.45,0.45): bpy.ops.mesh.primitive_cone_add(radius1=0.28,depth=0.6,location=(CX+sx,1-0.6,2.1+2.75)); e=bpy.context.object; e.data.materials.append(OR); e.parent=None
for k in range(3): rbox((1.62,0.3,0.15),(0,0.3+k*0.5-0.3,1.45),mat("stripe",(190,100,30),0.8),0.05,parent=CAT)
cyl(0.18,2.0,(0.5,1.5,1.6),OR,rot=(0.6,0.4,0),parent=CAT)
plane((1.3,1.3),(0,-1.26,1.95),img_mat("face_cat.png",rough=0.4,alpha=True),parent=CAT)
plane((1.6,0.9),(0,-1.4,0.6),img_mat("board_cat.png",rough=0.6),rot=(math.pi/2,0,0),parent=CAT)
area2=bpy.data.lights.new("fluo2","AREA"); area2.energy=700; area2.size=8; ao2=bpy.data.objects.new("fluo2",area2); ao2.location=(CX,-3,10); ao2.rotation_euler=(math.radians(20),0,0); sc.collection.objects.link(ao2)
fl2=bpy.data.lights.new("flash2","POINT"); fl2.shadow_soft_size=1.2; flo2=bpy.data.objects.new("flash2",fl2); flo2.location=(CX,-7,4); sc.collection.objects.link(flo2)
# ================= STREET LIGHTING
def area(loc,rot,energy,c,size):
    L=bpy.data.lights.new("a","AREA"); L.energy=energy; L.color=c; L.size=size; o=bpy.data.objects.new("a",L); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); return L
area((-8,-10,10),(math.radians(50),0,math.radians(-35)),2200,(1,0.82,0.62),7)
area((10,-9,7),(math.radians(60),0,math.radians(40)),800,(0.6,0.7,1.0),6)
area((0,8,10),(math.radians(-45),0,0),1800,(0.45,0.55,1.0),9)
moon=bpy.data.lights.new("moon","SUN"); moon.energy=0.35; moon.color=(0.6,0.7,1.0); mo=bpy.data.objects.new("moon",moon); mo.rotation_euler=(math.radians(50),0,math.radians(30)); sc.collection.objects.link(mo)
# ================= CAMERA
cam=bpy.data.cameras.new("c"); cam.dof.use_dof=True; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
cam.sensor_fit='VERTICAL'
# shots: (t0,t1,camfunc(a)->(pos,target,lens,fstop))
V=Vector
def lerp(a,b,k): return a.lerp(b,k)
SH=[
 (0.0,1.20,lambda a:(lerp(V((-30,-44,34)),V((-14,-26,15)),ease(a)),lerp(V((0,6,2)),V((0,4,3)),ease(a)),24,8)),
 (1.20,3.25,lambda a:(lerp(V((0.6,-7.5,1.0)),V((0.4,-5.8,1.3)),ease(a)),V((0,4,6.5)),20,4)),
 (3.25,4.90,lambda a:(lerp(V((-6.2,-6.8,4.0)),V((-5.4,-5.6,4.2)),ease(a)),V((-2.9,2.6,4.6)),42,2.0)),
 (4.90,6.10,lambda a:(lerp(V((3.4,-6.0,3.3)),V((3.1,-4.9,3.2)),ease(a)),V((2.3,0.6,2.6)),30,2.4)),
 (6.10,7.35,lambda a:(lerp(V((0.2,-11.5,1.3)),V((0.2,-12.5,1.2)),a),V((0,0,3.8)),21,6)),
 (7.35,8.85,lambda a:(lerp(V((MX,-15,4.0)),V((MX,-13.2,4.0)),ease(a)),V((MX,1,3.6)),26,8)),
 (8.85,10.01,lambda a:(lerp(V((CX,-7.2,3.6)),V((CX,-5.8,3.6)),ease(a)),V((CX,0.6,3.0)),35,4)),
]
def shot(t):
    for s in SH:
        if s[0]<=t<s[1]: return s
    return SH[-1]
# ================= ANIMATE
ufo_path=lambda t: lerp(V((-70,90,60)),V((-3,26,22)),ease(seg(t,0,3.0)))
for f in range(1,NF+1):
    t=T(f); s=shot(t); a=(t-s[0])/(s[1]-s[0]); p,tg,lens,fs=s[2](a)
    co.location=p; d=tg-p; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.dof.aperture_fstop=fs; cam.dof.focus_distance=d.length
    co.keyframe_insert("location",frame=f); co.keyframe_insert("rotation_euler",frame=f); cam.keyframe_insert("lens",frame=f); cam.dof.keyframe_insert("aperture_fstop",frame=f); cam.dof.keyframe_insert("focus_distance",frame=f)
    key(UFO,"location",ufo_path(t)+V((0,0,math.sin(t*2)*0.4)),f); key(UFO,"rotation_euler",(math.sin(t)*0.05,0.08,t*0.8),f)
    # idle breathing / bob for street cast
    walking=6.1<=t<7.4
    for i,(n,c) in enumerate(CAST.items()):
        base={'JV':(0,1.6),'Dre':(-2.9,2.6),'Tank':(2.6,0.9),'C1':(-5.6,3.6),'C2':(5.4,3.4)}[n]
        if walking:
            k=t-6.1; ph=k*7.5+i
            key(c.root,"location",(base[0],base[1]-k*1.8,0.18+abs(math.sin(ph))*0.12),f)
            key(c.hips[0],"rotation_euler",(math.sin(ph)*0.55,0,0),f); key(c.hips[1],"rotation_euler",(-math.sin(ph)*0.55,0,0),f)
            if n in ('C1','C2','Dre'):
                key(c.sh[0],"rotation_euler",(-math.sin(ph)*0.4,-0.08,0),f); key(c.sh[1],"rotation_euler",(-2.6,0.15,0),f) if n!='C2' else None
                if n=='C2': key(c.sh[0],"rotation_euler",(-2.6,-0.15,0),f); key(c.sh[1],"rotation_euler",(math.sin(ph)*0.4,0.08,0),f)
            else:
                key(c.sh[0],"rotation_euler",(-math.sin(ph)*0.45,-0.08,0),f); key(c.sh[1],"rotation_euler",(math.sin(ph)*0.45,0.08,0),f)
            key(c.neck,"rotation_euler",(-0.08,0,0),f)
        else:
            br=math.sin(t*2.2+i)*0.03
            key(c.root,"location",(base[0],base[1],0.18+br*0.3),f)
            key(c.hips[0],"rotation_euler",(0,-0.04,0),f); key(c.hips[1],"rotation_euler",(0,0.04,0),f)
            ny=0; nx=-0.05+br
            if n=='Dre' and 3.25<=t<4.9: ny=math.sin((t-3.25)*14)*0.35*min(1,(t-3.25)*3)
            if n in('JV','C1','C2') and 3.25<=t<4.9: key(c.sh[0],"rotation_euler",(-1.0,-0.9,0),f); key(c.sh[1],"rotation_euler",(-1.0,0.9,0),f) if n!='C1' else key(c.sh[1],"rotation_euler",(-2.5,0.1,0),f)
            elif n=='Tank': key(c.sh[0],"rotation_euler",(-0.1,-0.08,0),f); key(c.sh[1],"rotation_euler",(-1.25,0,-0.45),f)
            elif n=='C1': key(c.sh[0],"rotation_euler",(-0.15,-0.1,0),f); key(c.sh[1],"rotation_euler",(-2.6,0.12,0),f)
            elif n=='C2': key(c.sh[0],"rotation_euler",(-2.6,-0.12,0),f); key(c.sh[1],"rotation_euler",(-0.15,0.1,0),f)
            elif n=='Dre': key(c.sh[0],"rotation_euler",(-0.2,-0.15,0),f); key(c.sh[1],"rotation_euler",(-2.5,0.15,0),f)
            else: key(c.sh[0],"rotation_euler",(-0.05,-0.08,0),f); key(c.sh[1],"rotation_euler",(-0.05,0.08,0),f)
            if 1.2<=t<3.25: nx=-0.35   # look up at UFO
            if n=='Tank' and 4.9<=t<6.1: nx=0.25
            key(c.neck,"rotation_euler",(nx,0,ny),f)
    key(scrA,"hide_render",t>=5.55,f); key(scrB,"hide_render",t<5.55,f)
    on=int(t*6)%2==0; lr.energy=2500 if on else 200; lb.energy=200 if on else 2500; lr.keyframe_insert("energy",frame=f); lb.keyframe_insert("energy",frame=f)
    fl.energy=max(0,1-abs(t-7.75)*7)*60000; fl.keyframe_insert("energy",frame=f)
    fl2.energy=max(0,1-abs(t-9.3)*7)*40000; fl2.keyframe_insert("energy",frame=f)
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        try:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation='CONSTANT'
        except Exception: pass
# ================= RENDER SETTINGS
sc.render.engine=os.environ.get('ENG','BLENDER_EEVEE'); sc.eevee.taa_render_samples=int(os.environ.get('SAMP','8'))
if sc.render.engine=='CYCLES':  sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get("SAMP","5")); sc.cycles.use_denoising=True
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transparent_max_bounces=8; sc.cycles.use_adaptive_sampling=False
sc.render.use_persistent_data=True
try:
    sc.eevee.shadow_ray_count=1; sc.eevee.shadow_step_count=2; sc.eevee.shadow_resolution_scale=0.5
except Exception as e: print(e)
sc.render.resolution_x=int(os.environ.get('RX','720')); sc.render.resolution_y=int(os.environ.get('RY','1280')); sc.render.resolution_percentage=int(os.environ.get("PCT","100"))
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
out=os.environ.get("OUT","frames/f_")
sc.render.filepath=os.path.join(D,out)
fr=os.environ.get("FRAMES")
if fr:
    for x in fr.split(","): sc.frame_set(int(x)); sc.render.filepath=os.path.join(D,out+"%04d"%int(x)); bpy.ops.render.render(write_still=True)
else:
    sc.frame_start=int(os.environ.get("FS","1")); sc.frame_end=int(os.environ.get("FE",str(NF)))
    bpy.ops.render.render(animation=True)
print("done")
