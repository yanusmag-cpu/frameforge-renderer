import bpy,math,os,random,json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
D0=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(D0,'lib.py')).read())
random.seed(11)
sc.render.fps=30; sc.frame_start=1; sc.frame_end=1813
TJ=json.load(open(os.path.join(D,'talk.json'))); TALKW=TJ['talk']; ENV=TJ['env']
def ez(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def kids(o): return [o]+list(o.children_recursive)
def setvis(o,v):
    for k in kids(o):
        if k.hide_render==v: k.hide_render=not v
def yaw_to(p,q): return math.atan2(q[0]-p[0],-(q[1]-p[1]))
def cone(r1,r2,d,loc,m,rot=(0,0,0),parent=None,v=16):
    bpy.ops.mesh.primitive_cone_add(radius1=r1,radius2=r2,depth=d,location=loc,rotation=rot,vertices=v); o=bpy.context.object; o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if parent: o.parent=parent
    return o
GOLD=mat("gold",(255,190,60),0.22,1); WHITE=mat("cloth",(245,240,228),0.8)
# ================================================================ WORLD (sky)
W=bpy.data.worlds.new("W"); sc.world=W; W.use_nodes=True; nt=W.node_tree
BG=nt.nodes["Background"]; tc=nt.nodes.new("ShaderNodeTexCoord"); sep=nt.nodes.new("ShaderNodeSeparateXYZ"); gr=nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"],sep.inputs[0]); nt.links.new(sep.outputs["Z"],gr.inputs[0]); nt.links.new(gr.outputs[0],BG.inputs[0])
SKY0=gr.color_ramp.elements[0]; SKY1=gr.color_ramp.elements[1]; SKY0.position=0.45; SKY1.position=0.9
def sky(c0,c1,s): SKY0.color=(*c0,1); SKY1.color=(*c1,1); BG.inputs[1].default_value=s
SUN=bpy.data.lights.new("sun","SUN"); SUN.angle=0.05; SUNO=bpy.data.objects.new("sun",SUN); sc.collection.objects.link(SUNO)
# ================================================================ CHARACTERS
def addfaces(c,names):
    c.faces={}
    for n in names:
        m=img_mat(n,alpha=True); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.35
        p=plane((1.15,1.15),(0,0,0),m,parent=c.neck); p.location=c.face.location.copy(); p.location.y-=0.004; p.hide_render=True; c.faces[n]=p
    c.face.hide_render=True; c.cur=None
def setface(c,n):
    if c.cur==n or n not in c.faces: return
    for k,p in c.faces.items(): p.hide_render=(k!=n)
    c.cur=n
def mk(name,skin,shirt,pants,shoe,sole,faces,s=1,extra=None,sa=None,hs=(1.3,1.2,1.2)):
    c=character2(name,(0,0,0),0,skin,shirt,pants,shoe,sole,faces[0],s,extra,shirtArms=sa,headsize=hs); c.s=s
    addfaces(c,faces); setface(c,faces[0]); return c
def felix_x(c):
    n=c.neck; r=c.root; hair=mat("fhair",(70,42,26),0.9)
    for i in range(22):
        a=i*2.39996; rr=0.25+0.4*((i*7)%10)/10; sphere(0.33,(math.cos(a)*rr*1.05,math.sin(a)*rr*0.8+0.05,1.02+((i*3)%4)*0.05),hair,parent=n)
    for sx in (-0.62,0.62): sphere(0.25,(sx,0.1,0.85),hair,parent=n)
    hd=mat("fhood",(40,110,210),0.75); rbox((1.7,0.55,0.7),(0,0.42,4.1),hd,0.22,parent=r)
    rbox((1.5,0.12,0.75),(0,-0.52,2.55),mat("fpock",(34,95,185),0.75),0.08,parent=r)
    for sx in (-0.28,0.28): cyl(0.035,0.8,(sx,-0.52,3.55),mat("str",(245,245,245),0.5),parent=r)
    bp=mat("bpack",(245,130,40),0.6); rbox((1.6,0.8,1.8),(0,0.85,3.0),bp,0.25,parent=r); rbox((1.2,0.3,0.8),(0,1.3,2.6),mat("bpk2",(220,100,30),0.6),0.15,parent=r)
    for sx in (-0.6,0.6): rbox((0.22,0.08,1.9),(sx,-0.52,3.1),mat("strap",(60,60,70),0.6),0.03,parent=r)
    c.pocketglow=sphere(0.16,(0.55,-0.56,2.3),mat("chunk",(255,200,60),0.3,emit=20),parent=r)
def dun_x(c):
    n=c.neck; r=c.root; gh=mat("dhair",(150,150,155),0.8)
    for sx in (-0.68,0.68): rbox((0.12,0.9,0.55),(sx,0.15,0.75),gh,0.06,parent=n)
    rbox((1.2,0.14,0.45),(0,0.62,0.7),gh,0.06,parent=n)
    rbox((0.7,0.12,0.18),(0,-0.62,0.3),mat("must",(110,100,95),0.8),0.06,parent=n)
    gl=mat("dglass",(20,20,24),0.3,0.5)
    for sx in (-0.3,0.3): rbox((0.42,0.04,0.3),(sx,-0.63,0.6),gl,0.03,parent=n); rbox((0.34,0.03,0.22),(sx,-0.64,0.6),mat("lensg",(200,220,240),0.05,0.2),0.02,parent=n)
    rbox((0.2,0.04,0.05),(0,-0.63,0.62),gl,0.01,parent=n)
    rbox((2.06,1.06,1.5),(0,0,2.85),mat("vest",(130,30,45),0.8),0.14,parent=r)
    rbox((0.3,0.08,1.4),(0,-0.55,3.1),mat("tie",(30,50,120),0.5),0.04,parent=r)
    rbox((0.6,0.1,0.25),(0,-0.55,3.9),mat("collar",(250,250,250),0.6),0.04,parent=r)
    rbox((0.5,0.06,0.3),(0.55,-0.55,3.3),mat("pen",(40,80,200),0.4),0.03,parent=r)
def wk_x(c):
    n=c.neck; r=c.root
    hc=mat("headcloth",(238,232,215),0.8); rbox((1.38,1.28,0.42),(0,0.03,1.1),hc,0.15,parent=n); rbox((1.4,0.25,1.1),(0,0.6,0.55),hc,0.08,parent=n)
    for sx in (-0.7,0.7): rbox((0.12,0.9,0.9),(sx,0.15,0.55),hc,0.05,parent=n)
    rbox((2.1,1.1,1.1),(0,0,1.6),WHITE,0.2,parent=r); rbox((2.12,1.12,0.18),(0,0,2.15),mat("belt",(200,150,60),0.4,0.6),0.06,parent=r)
    rbox((0.5,0.08,0.9),(0,-0.58,1.5),mat("flap",(225,215,190),0.8),0.04,parent=r)
    torus(0.48,0.08,(0,-0.1,4.0),mat("collarb",(60,140,200),0.4),rot=(math.pi/2-0.3,0,0),parent=r)
def ph_x(c):
    n=c.neck; r=c.root; BL=mat("nblue",(30,60,170),0.4)
    rbox((1.42,1.32,0.5),(0,0.03,1.12),GOLD,0.15,parent=n)
    for k in range(4): rbox((1.44,1.34,0.08),(0,0.03,0.95+k*0.14),BL,0.03,parent=n)
    for sx in (-0.72,0.72):
        for k in range(5): rbox((0.14,0.75,0.3),(sx,0.0,0.7-k*0.32),GOLD if k%2==0 else BL,0.04,parent=n)
    rbox((1.2,0.5,1.0),(0,0.65,0.4),GOLD,0.1,parent=n)
    cone(0.08,0.15,0.35,(0,-0.62,1.42),GOLD,parent=n); sphere(0.1,(0,-0.66,1.62),mat("cobra",(220,40,40),0.3),parent=n)
    rbox((0.2,0.15,0.6),(0,-0.62,-0.2),BL,0.05,parent=n)
    cyl(1.15,0.3,(0,-0.05,3.9),GOLD,rot=(math.pi/2-1.35,0,0),parent=r)
    for k in range(3): torus(1.0-k*0.18,0.05,(0,-0.42,3.85-k*0.12),mat("gem%d"%k,[(220,40,40),(60,140,220),(60,200,120)][k],0.3),rot=(math.pi/2-1.1,0,0),parent=r)
    rbox((2.1,1.1,1.1),(0,0,1.6),WHITE,0.2,parent=r); rbox((0.9,0.1,1.2),(0,-0.6,1.5),GOLD,0.05,parent=r); rbox((2.12,1.12,0.2),(0,0,2.15),GOLD,0.06,parent=r)
    for sh in c.sh: torus(0.55,0.08,(0,0,-1.2),GOLD,parent=sh)
    st=empty((0,0,-1.95),c.sh[1]); st.rotation_euler=(-math.pi/2,0,0)
    cyl(0.12,6,(0,0,1.0),GOLD,parent=st); torus(0.45,0.12,(0,0,4.3),GOLD,rot=(math.pi/2,0,0),parent=st)
def st_x(scol,hat=None):
    def f(c):
        n=c.neck; r=c.root
        if hat=='cap': rbox((1.4,1.3,0.32),(0,0.1,1.0),mat("cap%s"%str(scol),scol,0.5),0.1,parent=n); rbox((1.4,0.7,0.1),(0,-0.8,0.9),mat("cap%s"%str(scol),scol,0.5),0.04,parent=n)
        elif hat=='bun': rbox((1.38,1.28,0.4),(0,0.03,1.1),mat("brh",(60,35,25),0.9),0.15,parent=n); sphere(0.4,(0,0.3,1.45),mat("brh",(60,35,25),0.9),parent=n)
        else: rbox((1.38,1.28,0.35),(0,0.03,1.08),mat("blh",(20,18,18),0.9),0.15,parent=n)
        rbox((1.6,0.8,1.7),(0,0.85,3.0),mat("bp%s"%str(scol),tuple(int(x*0.7) for x in scol),0.6),0.25,parent=r)
    return f
C={}
C['Felix']=mk("Felix",(190,140,100),(40,110,210),(70,70,80),(250,250,250),(240,80,40),["fx_smirk.png","fx_shock.png","fx_scared.png","fx_dis.png","fx_happy.png","fx_curious.png"],1,felix_x)
C['Dun']=mk("Dun",(235,190,160),(250,250,250),(120,90,70),(60,40,30),(30,20,15),["dn_angry.png","dn_talk.png","dn_stare.png","dn_whisp.png","dn_whispo.png"],1.12,dun_x,(250,250,250),(1.3,1.25,1.25))
C['Wk']=mk("Wk",(170,112,66),(170,112,66),(170,112,66),(150,110,70),(110,80,50),["wk_tired.png","wk_talk.png","wk_hold.png"],1,wk_x)
C['Ph']=mk("Ph",(150,98,58),(150,98,58),(150,98,58),(255,190,60),(200,140,40),["ph_proud.png","ph_talk.png"],1.15,ph_x)
STU=[]
for i,(scol,hat,fc,sk) in enumerate([((230,60,80),'cap','st_a.png',(120,80,55)),((80,200,120),'bun','st_b.png',(225,175,140)),((250,200,60),None,'st_c.png',(200,150,110)),((160,90,220),'cap','st_b.png',(225,175,140)),((60,180,220),None,'st_a.png',(120,80,55)),((240,140,40),'bun','st_c.png',(200,150,110))]):
    C['S%d'%i]=mk("S%d"%i,sk,scol,(50,50,60),(250,250,250),scol,[fc],1,st_x(scol,hat)); STU.append('S%d'%i)
WKS=[]
for i in range(8):
    sk=[(170,112,66),(150,95,55),(190,130,80),(130,85,50)][i%4]
    C['W%d'%i]=mk("W%d"%i,sk,sk,sk,(150,110,70),(110,80,50),["wk_hold.png","wk_cheer.png"],1,wk_x); WKS.append('W%d'%i)
for i in range(2): C['F%d'%i]=mk("F%d"%i,(150,98,58),(150,98,58),(150,98,58),(150,110,70),(110,80,50),["wk_tired.png"],1,wk_x)
FANS=[]
for i in range(2):
    e=empty((0,0,-1.95),C['F%d'%i].sh[1]); e.rotation_euler=(-math.pi/2,0,0); cyl(0.08,6,(0,0,3),mat("pole",(110,80,50),0.7),parent=e)
    for k in range(9): a=(k-4)*0.22; rbox((0.5,0.1,2.6),(math.sin(a)*1.0,0,6.2+math.cos(a)*1.0),mat("palm",(60,150,80),0.7),0.1,rot=(0,a,0),parent=e)
    FANS.append(e)
# crowd instance collections (posed workers)
def crowd_coll(name,pose):
    c=mk(name,(165,108,64),(165,108,64),(165,108,64),(150,110,70),(110,80,50),["wk_hold.png" if pose!='cheer' else "wk_cheer.png"],1,wk_x)
    if pose=='pull': c.root.rotation_euler=(-0.25,0,0); c.sh[0].rotation_euler=(-1.4,0,0.1); c.sh[1].rotation_euler=(-2.75,0,0.6); c.hips[0].rotation_euler=(0.35,0,0); c.hips[1].rotation_euler=(-0.25,0,0)
    if pose=='nose': c.sh[1].rotation_euler=(-2.75,0,0.6); c.sh[0].rotation_euler=(-0.1,-0.1,0)
    if pose=='cheer': c.sh[0].rotation_euler=(-2.9,-0.3,0); c.sh[1].rotation_euler=(-2.9,0.3,0); c.neck.rotation_euler=(-0.3,0,0)
    col=bpy.data.collections.new(name)
    for o in kids(c.root):
        for uc in o.users_collection: uc.objects.unlink(o)
        col.objects.link(o)
    return col
CP=crowd_coll("CP",'pull'); CC=crowd_coll("CC",'cheer'); CN=crowd_coll("CN",'nose')
# ================================================================ SCHOOL EXTERIOR (origin)
BR=mat("brick",(170,70,55),0.85); BRD=mat("brickd",(140,55,45),0.85); STONE=mat("trimstone",(225,215,195),0.7)
WINM=mat("schwin",(150,200,240),0.08,0.3); WINF=mat("winframe",(245,245,240),0.5)
rbox((800,800,0.4),(0,0,-0.2),mat("grassx",(90,150,70),0.95),0)
rbox((400,30,0.3),(0,-40,0.0),mat("asph",(55,56,62),0.8),0)
for i in range(-20,21): rbox((6,0.5,0.02),(i*12,-40,0.17),mat("yl",(240,200,60),0.6),0)
rbox((400,10,0.5),(0,-20,0.1),mat("walk",(200,198,192),0.8),0.05)
SCH=empty((0,40,0))
rbox((120,40,40),(0,0,20),BR,0.3,parent=SCH)
for z in (13,26): rbox((121,41,0.8),(0,0,z),STONE,0.15,parent=SCH)
rbox((122,42,2),(0,0,40.5),STONE,0.2,parent=SCH)
for row in range(3):
    for cc_ in range(12):
        x=-55+cc_*10
        if abs(x)<10 and row==0: continue
        z=6+row*13; rbox((6,0.6,8),(x,-20.1,z),WINF,0.1,parent=SCH); rbox((5,0.7,7),(x,-20.2,z),WINM,0.05,parent=SCH); rbox((0.3,0.75,7),(x,-20.3,z),WINF,0.03,parent=SCH); rbox((6.6,1.2,0.6),(x,-20.5,z-4.2),STONE,0.1,parent=SCH)
rbox((24,12,48),(0,-2,24),BRD,0.3,parent=SCH); rbox((26,14,2),(0,-2,48.5),STONE,0.2,parent=SCH)
cone(13,0.5,12,(0,-2,55.5),mat("roofgreen",(70,130,110),0.5,0.5),v=4,rot=(0,0,math.pi/4),parent=SCH)
cyl(5,0.6,(0,-8.4,40),STONE,rot=(math.pi/2,0,0),parent=SCH); cyl(4.4,0.7,(0,-8.6,40),mat("clockface",(250,248,235),0.4,emit=0.5),rot=(math.pi/2,0,0),parent=SCH)
CLK=[rbox((0.3,0.2,3.2),(0,-9.0,41.4),mat("hand",(20,20,20),0.4),0.05,parent=SCH),rbox((0.3,0.2,2.4),(0.9,-9.0,40.4),mat("hand",(20,20,20),0.4),0.05,rot=(0,-1.0,0),parent=SCH)]
rbox((14,8,14),(0,-12,7),STONE,0.2,parent=SCH)
for sx in (-5,-1.7,1.7,5): cyl(0.8,13,(sx,-16.2,6.5),STONE,parent=SCH)
rbox((8,0.6,11),(0,-8.4,5.5),mat("doorw",(110,60,40),0.5),0.1,parent=SCH)
for k in range(4): rbox((18,2,0.6),(0,-17-k*1.6,0.3+k*0.0),STONE,0.08,parent=SCH)
plane((22,2.6),(0,-16.1,15.5),img_mat("sign_school.png",rough=0.5),parent=SCH)
cyl(0.3,30,(30,-26,15),mat("flagp",(200,200,205),0.2,1)); FLAG=empty((30,-26,27))
for k in range(6): rbox((1.3,0.15,4.5),(0.7+k*1.25,0,0),mat("flag%d"%(k%2),[(200,30,40),(245,245,245)][k%2],0.7),0.03,parent=FLAG)
BUS=empty((-35,-31,0))
rbox((30,8.5,9),(0,0,5.6),mat("bus",(250,190,30),0.35,coat=0.6),0.6,parent=BUS); rbox((30.2,8.6,0.6),(0,0,4.0),mat("busl",(20,20,20),0.4),0.1,parent=BUS)
for k in range(7): rbox((3,8.7,2.6),(-11+k*3.6,0,7.4),mat("buswin",(40,50,70),0.1,0.5),0.15,parent=BUS)
for x in (-9,9):
    for y in (-4.2,4.2): cyl(1.9,1.3,(x,y,1.9),mat("tire",(20,20,22),0.8),rot=(math.pi/2,0,0),parent=BUS); cyl(1.0,1.35,(x,y,1.9),mat("hub",(200,200,205),0.2,1),rot=(math.pi/2,0,0),parent=BUS)
plane((10,1.6),(0,-4.32,7.8),img_mat("poster_bus.png",rough=0.5) if os.path.exists(os.path.join(D,"poster_bus.png")) else mat("busname",(20,20,20),0.4),parent=BUS)
for i,x in enumerate((-90,-75,75,90,-110,110)):
    tr=empty((x,-10+(i%2)*12,0)); cyl(1.0,10,(0,0,5),mat("bark",(100,70,50),0.9),parent=tr)
    for k in range(7): a=k*0.9; sphere(4.2,(math.cos(a)*3,math.sin(a)*3,11+(k%3)*1.5),mat("leafx%d"%(k%3),[(70,140,60),(90,160,70),(60,120,55)][k%3],0.85),parent=tr)
HCOL=[(240,150,125),(150,212,190),(178,160,220),(245,215,120),(140,190,235),(240,170,200)]
for i in range(10):
    x=-220+i*48+random.uniform(-4,4); y=random.choice([-90,110]); h=random.uniform(18,30)
    rbox((26,22,h),(x,y,h/2),mat("hx%d"%i,HCOL[i%6],0.6),0.3); cone(19,0.5,10,(x,y,h+5),mat("roofx",(80,70,90),0.6),v=4,rot=(0,0,math.pi/4))
    for k in range(3): rbox((3.5,0.6,4),(x-8+k*8,y-11.2 if y<0 else y-11.2,h*0.55),WINM,0.05)
for i in range(4):
    car_=empty((40+i*16,-34 if i%2 else -46,0)); cc=[(200,40,40),(40,90,200),(240,240,240),(30,30,34)][i]
    rbox((12,5.2,2.4),(0,0,2.1),mat("cb%d"%i,cc,0.25,0.3,coat=1),0.8,parent=car_); rbox((6.6,4.9,2.2),(-0.5,0,4.2),mat("cb%d"%i,cc,0.25,0.3,coat=1),0.7,parent=car_); rbox((6.2,5.0,1.6),(-0.5,0,4.3),mat("cgl",(20,25,35),0.05,0.6),0.5,parent=car_)
    for wx in (-3.8,3.8):
        for wy in (-2.6,2.6): cyl(1.1,0.9,(wx,wy,1.1),mat("tire",(20,20,22),0.8),rot=(math.pi/2,0,0),parent=car_)
# roof perch target ~ (0,40,41)
# ================================================================ INTERIORS (x=1000)
HX=1000
TILE=mat("tilef",(210,205,195),0.35); TILE2=mat("tilef2",(150,40,50),0.4)
rbox((120,24,0.4),(HX,0,-0.2),TILE,0)
for i in range(-20,21): rbox((1.4,24,0.02),(HX+i*3,0,0.01),TILE2 if i%4==0 else mat("tilef3",(190,185,175),0.4),0)
rbox((120,0.6,18),(HX,12,9),mat("hwall",(230,225,200),0.6),0); rbox((120,0.6,18),(HX,-12,9),mat("hwall",(230,225,200),0.6),0); rbox((120,24,0.4),(HX,0,18),mat("hceil",(240,240,235),0.6),0)
LCOL=[(200,60,60),(60,110,200),(250,190,50),(70,160,90)]
for side in (1,-1):
    for i in range(30):
        x=HX-55+i*3.6; lc=LCOL[(i//6)%4]; y=(12-0.9)*side
        if side>0 and abs(x-HX)<8: continue
        rbox((3.4,1.4,11),(x,y,5.5),mat("lk%d"%((i//6)%4),lc,0.35,0.4),0.12)
        for k in range(3): rbox((2.0,0.05,0.12),(x,y-0.72*side,9+k*0.4),mat("vent",(30,30,30),0.4),0.02)
        rbox((0.15,0.2,0.8),(x+1.2,y-0.75*side,5.2),mat("handle",(200,200,205),0.2,1),0.03)
for x in range(-50,51,14):
    rbox((6,2,0.3),(HX+x,0,17.7),mat("hlight",(255,250,235),0.3,emit=10),0.05)
for i,(px,img) in enumerate(((-30,"p_read.png"),(-12,"p_dance.png"),(18,"p_lost.png"),(36,"p_egypt.png"))): plane((3,4),(HX+px,-11.65,13.5),img_mat(img,rough=0.6),rot=(math.pi/2,0,math.pi))
# elevator doors in hallway end wall at x=HX+60 -> we place doors on north wall center x=HX
EL=empty((HX,11.2,0))
rbox((11,1.2,14),(0,0,7),mat("brassframe",(190,150,80),0.25,0.9),0.15,parent=EL)
HDL=rbox((4.4,1.3,11.2),(-2.25,-0.1,5.6),mat("brassdoor",(170,130,70),0.3,0.85),0.08,parent=EL); HDR=rbox((4.4,1.3,11.2),(2.25,-0.1,5.6),mat("brassdoor",(170,130,70),0.3,0.85),0.08,parent=EL)
rbox((4,0.5,2.2),(0,-0.7,13.0),mat("dial",(240,230,200),0.4),0.2,parent=EL); ARW=rbox((0.15,0.3,1.4),(0,-1.0,13.0),mat("arrow",(20,20,20),0.4),0.03,parent=EL)
cyl(0.35,0.4,(7.0,-0.6,5.5),mat("callb",(240,200,120),0.3,emit=4),rot=(math.pi/2,0,0),parent=EL)
# elevator interior (x=1100)
EX=1100
for (sx,sy,dx,dy) in ((0,5,12,0.5),(-6,0,0.5,10),(6,0,0.5,10)): rbox((dx,dy,14),(EX+sx,sy,7),mat("wood",(120,70,40),0.45),0.1)
rbox((12,10,0.4),(EX,0,-0.2),mat("efloor",(60,40,30),0.4),0); rbox((12,10,0.4),(EX,0,14),mat("eceil",(200,170,110),0.4,0.6),0)
ELIGHT=rbox((8,6,0.2),(EX,0,13.75),mat("elight",(255,240,200),0.3,emit=12),0.05)
for sx in (-5.6,5.6): cyl(0.15,9,(EX+sx,0,4),mat("rail",(200,160,80),0.2,1),rot=(math.pi/2,0,0))
rbox((0.2,8,10),(EX-5.7,0,7.5),mat("mirror",(200,210,220),0.03,1),0.05)
PANEL=empty((EX+5.65,-2.5,5.5))
rbox((0.15,2.0,4.5),(0,0,0),mat("panel",(190,150,80),0.25,0.9),0.08,parent=PANEL)
for k in range(3): cyl(0.28,0.2,(-0.12,0,1.4-k*0.9),mat("eb",(240,235,215),0.3),rot=(0,math.pi/2,0),parent=PANEL)
plane((0.7,2.6),(-0.09,0.45,0.5),img_mat("elev_lbl.png",rough=0.5),rot=(math.pi/2,0,-math.pi/2),parent=PANEL)
PYRB=empty((-0.15,0,-1.5),PANEL)
cone(0.3,0.0,0.4,(0,0,0),mat("pyrb",(255,190,60),0.25,1.0),v=4,rot=(0,-math.pi/2,0),parent=PYRB)
PYRGLOW=mat("pyrglow",(255,200,80),0.3,emit=0.0); cone(0.36,0.0,0.3,(0.05,0,0),PYRGLOW,v=4,rot=(0,-math.pi/2,0),parent=PYRB)
EDL=rbox((6,0.4,13.6),(EX-3,-5.1,6.8),mat("brassdoor",(170,130,70),0.3,0.85),0.08); EDR=rbox((6,0.4,13.6),(EX+3,-5.1,6.8),mat("brassdoor",(170,130,70),0.3,0.85),0.08)
EL_PT=bpy.data.lights.new("elp","POINT"); EL_PT.energy=2500; EL_PT.color=(1,0.85,0.6); ELO=bpy.data.objects.new("elp",EL_PT); ELO.location=(EX,0,12); sc.collection.objects.link(ELO)
# classroom (x=1200)
CX=1200
rbox((60,44,0.4),(CX,0,-0.2),mat("wfloor",(170,120,80),0.5),0)
for i in range(-14,15): rbox((0.06,44,0.02),(CX+i*2,0,0.01),mat("seam",(140,95,60),0.6),0)
rbox((60,0.6,18),(CX,22,9),mat("cwall",(240,230,205),0.6),0); rbox((0.6,44,18),(CX+30,0,9),mat("cwall",(240,230,205),0.6),0); rbox((60,44,0.4),(CX,0,18),mat("cceil",(245,245,240),0.6),0)
for y in (-14,-2,10):
    rbox((0.6,9,4),(CX-30,y,2),mat("cwall",(240,230,205),0.6),0); rbox((0.6,9,4),(CX-30,y,16),mat("cwall",(240,230,205),0.6),0); rbox((0.5,8.6,10),(CX-30,y,9),mat("cwin",(200,230,255),0.05,0.1,emit=1.5),0.05)
    for z in (4,9,14): rbox((0.7,9,0.35),(CX-30,y,z),WINF,0.05)
for y in (-20,-8,4,16): rbox((0.6,3,18),(CX-30,y,9),mat("cwall",(240,230,205),0.6),0)
rbox((30,0.4,12),(CX,21.6,9),mat("chalkframe",(120,80,50),0.5),0.1); plane((28.6,11),(CX,21.35,9),img_mat("chalk.png",rough=0.9))
rbox((26,1.2,0.4),(CX,21.0,3.2),mat("chalkledge",(120,80,50),0.5),0.05)
for i,img in enumerate(("p_egypt.png","p_read.png")): plane((4,5.3),(CX+29.65,-10+i*14,10),img_mat(img,rough=0.6),rot=(math.pi/2,0,math.pi/2))
cyl(1.8,0.3,(CX+20,21.6,15.5),mat("clk2",(250,250,245),0.4),rot=(math.pi/2,0,0))
TD=empty((CX+6,13,0)); rbox((12,5,0.6),(0,0,4.0),mat("tdesk",(110,70,45),0.5),0.1,parent=TD); rbox((11.6,4.6,3.7),(0,0.2,1.9),mat("tdesk2",(95,60,40),0.5),0.1,parent=TD)
PAPERS=[]
for k in range(6): PAPERS.append(rbox((1.6,2.1,0.03),(-3+k*0.5,-0.5,4.35),mat("paper",(250,250,245),0.6),0.01,parent=TD))
sphere(0.6,(4,0.5,4.9),mat("apple",(210,30,30),0.3),parent=TD); rbox((2,1.4,1.2),(-4.5,1,4.9),mat("books",(40,90,160),0.5),0.08,parent=TD)
GLOBE=empty((CX+24,15,0)); cyl(0.3,4,(0,0,2),mat("gstand",(120,80,50),0.5),parent=GLOBE); sphere(1.6,(0,0,5.6),mat("globe",(60,120,200),0.4),parent=GLOBE)
for k in range(5): rbox((3,1.5,0.4),(CX+27,-18,1+k*2.5),mat("shelf",(110,70,45),0.5),0.05); rbox((2.6,1.2,1.8),(CX+27,-18,2.2+k*2.5),mat("bk%d"%k,[(200,60,60),(60,120,200),(240,190,60),(70,160,90),(160,90,220)][k],0.5),0.08)
DESKS=[]
for r_ in range(3):
    for c_ in range(4):
        x=CX-16+c_*9; y=-8+r_*-6+12; DESKS.append((x,y))
        rbox((5,3.4,0.4),(x,y+1.2,3.8),mat("sdesk",(200,160,110),0.5),0.08); rbox((1.6,2.2,0.05),(x+0.8,y+1.2,4.02),mat("paper",(250,250,245),0.6),0.01)
        for lx in (-2.2,2.2): rbox((0.3,0.3,3.6),(x+lx,y+1.2,1.8),mat("sleg",(70,70,75),0.3,0.7),0.03)
        rbox((2.6,2.4,0.3),(x,y-1.4,2.2),mat("chair",(60,110,180),0.5),0.05); rbox((2.6,0.3,2.6),(x,y-2.6,3.6),mat("chair",(60,110,180),0.5),0.05)
SUNB=bpy.data.lights.new("cls","AREA"); SUNB.energy=0; SUNB.size=20; SUNB.color=(1,0.9,0.75); SB_O=bpy.data.objects.new("cls",SUNB); SB_O.location=(CX-27,0,15); SB_O.rotation_euler=(0,math.radians(-60),0); sc.collection.objects.link(SB_O)
CL_A=bpy.data.lights.new("cla","AREA"); CL_A.energy=0; CL_A.size=30; CL_A.color=(1,0.97,0.9); CLO=bpy.data.objects.new("cla",CL_A); CLO.location=(CX,-5,17.5); sc.collection.objects.link(CLO)
HL_A=bpy.data.lights.new("hla","AREA"); HL_A.energy=0; HL_A.size=40; HL_A.color=(1,0.97,0.9); HLO=bpy.data.objects.new("hla",HL_A); HLO.location=(HX,0,17.5); sc.collection.objects.link(HLO)
# ================================================================ DESERT (x=3000)
DX=3000
SAND=mat("sand",(235,195,130),0.95); SAND2=mat("sand2",(220,175,110),0.95); LIME=mat("lime",(232,212,170),0.8); LIME2=mat("lime2",(215,190,145),0.85)
rbox((2000,2000,0.4),(DX,0,-0.2),SAND,0)
for i in range(60):
    a=random.uniform(0,2*math.pi); r=random.uniform(260,700); sphere(random.uniform(40,110),(DX+math.cos(a)*r,math.sin(a)*r,-random.uniform(25,45)),SAND2 if i%2 else SAND,(1,random.uniform(0.6,1.4),0.45))
for i in range(80): sphere(random.uniform(0.6,2.5),(DX+random.uniform(-150,150),random.uniform(-120,60),0.2),mat("rock",(170,140,100),0.9),(1,1,0.6))
# main pyramid under construction
PY=Vector((DX,150,0)); B=170; LV=9; H=11
for l in range(LV):
    s=B-l*(B/12); rbox((s,s,H),(PY.x,PY.y,l*H+H/2),LIME if l%2==0 else LIME2,0.6)
    for k in range(int(s/6)):
        rbox((0.15,s+0.4,H*0.98),(PY.x-s/2+k*6,PY.y,l*H+H/2),mat("jointv",(195,170,125),0.9),0)
    rbox((s+0.3,s+0.3,0.18),(PY.x,PY.y,l*H+H-0.05),mat("jointh",(195,170,125),0.9),0)
top=B-LV*(B/12)
for k in range(30): rbox((5.5,5.5,4.5),(PY.x+random.uniform(-top/2+3,top/2-3),PY.y+random.uniform(-top/2+3,top/2-3),LV*H+2.25),LIME,0.3,rot=(0,0,random.uniform(-0.1,0.1)))
for k in range(8):
    x=PY.x-top/2+k*top/7; cyl(0.25,22,(x,PY.y-top/2-1,LV*H+11),mat("scaf",(130,95,60),0.8))
rbox((top+2,0.5,0.5),(PY.x,PY.y-top/2-1,LV*H+20),mat("scaf",(130,95,60),0.8),0.05)
RAMPL=110; rp=empty((PY.x+30,PY.y-B/2-RAMPL/2+6,0))
rbox((26,RAMPL,2),(0,0,0),mat("ramp",(205,175,125),0.9),0.3,rot=(math.atan2(60,RAMPL),0,0),parent=rp); rp.location.z=30
for k in range(14): rbox((26.5,1.2,0.4),(0,-RAMPL/2+k*8,1.1),mat("rung",(140,100,60),0.8),0.1,rot=(0,0,0),parent=rp)
# finished pyramids far
for (px,py,b) in ((DX-420,620,380),(DX+380,760,300),(DX+60,1100,260)):
    cone(b*0.71,0,b*0.62,(px,py,b*0.31),mat("fpyr",(240,215,165),0.8),v=4,rot=(0,0,math.pi/4)); cone(b*0.12,0,b*0.105,(px,py,b*0.62-b*0.05),mat("cap",(255,200,90),0.3,1),v=4,rot=(0,0,math.pi/4))
# obelisks, sphinx-ish, tents, palms, nile
for ox in (-60,60):
    cone(3.2,2.2,46,(PY.x+ox,PY.y-B/2-30,23),LIME,v=4,rot=(0,0,math.pi/4)); cone(2.2,0,4,(PY.x+ox,PY.y-B/2-30,48),GOLD,v=4,rot=(0,0,math.pi/4))
SPH=empty((DX-170,40,0)); rbox((30,60,16),(0,0,8),LIME2,2,parent=SPH); rbox((22,20,24),(0,-28,22),LIME2,3,parent=SPH)
for sx in (-13,13): rbox((6,20,5),(sx,-38,2.5),LIME2,1.5,parent=SPH)
for i in range(12):
    tx=DX+random.choice([-1,1])*random.uniform(70,140); ty=random.uniform(-110,-30); cone(7,0.3,9,(tx,ty,4.5),mat("tent%d"%(i%3),[(240,230,210),(200,80,60),(80,120,190)][i%3],0.8),v=6)
PALMS=[]
for i in range(26):
    px=DX+random.uniform(-260,260); py=random.choice([random.uniform(-200,-150),random.uniform(-130,-90)]) if i%2 else random.uniform(-220,-170)
    p=empty((px,py,0)); h=random.uniform(16,26); cyl(0.7,h,(0,0,h/2),mat("ptrunk",(140,100,60),0.9),rot=(0.08,0,0),parent=p)
    for k in range(8): a=k*0.785; rbox((1.6,9,0.3),(math.cos(a)*4.2,math.sin(a)*4.2,h-0.8),mat("pleaf",(70,150,60),0.7),0.15,rot=(0.45*math.sin(a+math.pi/2)*0,0,a+math.pi/2),parent=p)
    PALMS.append(p)
rbox((1400,80,0.3),(DX,-260,0.15),mat("nile",(60,150,190),0.05,0.2,emit=0.15),0)
for i in range(6): rbox((10,3,1.6),(DX-200+i*80,-240,0.8),mat("boat",(140,100,60),0.6),0.6); cyl(0.2,10,(DX-200+i*80,-240,6),mat("mast",(120,90,60),0.7)); rbox((0.2,6,7),(DX-200+i*80,-240,7),WHITE,0.05)
# sledges with blocks + rope lines (+ crowd instances)
BLOCKM=mat("block",(225,200,150),0.85)
SLED=[]; INST=[]
def inst(col,loc,yaw,s=1.0):
    e=bpy.data.objects.new("i",None); e.instance_type='COLLECTION'; e.instance_collection=col; e.location=loc; e.rotation_euler=(0,0,yaw); e.scale=(s,s,s); sc.collection.objects.link(e); INST.append(e); return e
ROPE=mat("rope",(180,140,90),0.9)
for j in range(18):
    ang=random.uniform(-0.5,0.5); x0=DX+random.uniform(-160,170); y0=random.uniform(-40,40)
    if abs(x0-DX)<25 and y0<10: x0+=60
    sl=empty((x0,y0,0)); sl.rotation_euler=(0,0,ang)
    rbox((7,8,5.5),(0,0,3.6),BLOCKM,0.25,parent=sl)
    for sx in (-3,3): rbox((0.8,10,0.8),(sx,0,0.4),mat("sledw",(130,90,55),0.8),0.2,parent=sl)
    n=14; cyl(0.15,n*2.6+4,(0,4+(n*2.6)/2,1.8),ROPE,rot=(math.pi/2,0,0),parent=sl,v=6)
    for k in range(n):
        side=1 if k%2 else -1; e=inst(CP,(0,0,0),0); e.parent=sl; e.location=(side*1.25,6+k*2.6,0); e.rotation_euler=(0,0,math.pi)
    SLED.append(sl)
for k in range(260):
    x=DX+random.uniform(-200,200); y=random.uniform(-30,110)
    if abs(x-PY.x)<B/2+4 and y>PY.y-B/2-4: continue
    e=inst(CP if k%3 else CN,(x,y,0),random.uniform(0,2*math.pi)); e['base']=0 if k%3 else 1
for k in range(70):
    l=random.randint(1,LV-1); s=B-l*(B/12); side=random.choice([-1,1])
    e=inst(CP,(PY.x+random.uniform(-s/2+3,s/2-3),PY.y+side*(s/2+1.5),l*H),0 if side<0 else math.pi)
# near rope line passing Felix (real characters W0..W7), moving block
NB=empty((DX+16,-30,0)); NB.rotation_euler=(0,0,0)
rbox((7,8,5.5),(0,0,3.6),BLOCKM,0.25,parent=NB)
for sx in (-3,3): rbox((0.8,10,0.8),(sx,0,0.4),mat("sledw",(130,90,55),0.8),0.2,parent=NB)
cyl(0.15,30,(0,4+15,1.9),ROPE,rot=(math.pi/2,0,0),parent=NB,v=6)
# elevator in desert
ELD=empty((DX,-62,0)); ELD.rotation_euler=(0,0,math.pi)
rbox((11,1.6,15),(0,0,7.5),mat("brassframe",(190,150,80),0.25,0.9),0.15,parent=ELD); rbox((9.4,1.0,13),(0,0.4,6.5),mat("eldark",(40,25,15),0.6),0.1,parent=ELD)
DDL=rbox((4.6,1.0,12.6),(-2.3,-0.2,6.3),mat("brassdoor",(170,130,70),0.3,0.85),0.08,parent=ELD); DDR=rbox((4.6,1.0,12.6),(2.3,-0.2,6.3),mat("brassdoor",(170,130,70),0.3,0.85),0.08,parent=ELD)
rbox((9.4,1.0,13),(0,0.6,6.5),mat("elwarm",(255,220,150),0.3,emit=6),0.1,parent=ELD)
for k in range(5): sphere(1.4,(random.uniform(-6,6),random.uniform(-2,2),0),SAND,(1.5,1,0.4),parent=ELD)
# dust motes
for k in range(120): sphere(0.08,(DX+random.uniform(-40,40),random.uniform(-90,-10),random.uniform(1,20)),mat("mote",(255,230,180),0.5,emit=2))
# ================================================================ PHOENIX
PHX=empty((DX-600,400,260)); PSC=4.5; PHX.scale=(PSC,PSC,PSC)
PG=mat("pgold",(255,170,30),0.35,0.5,emit=0.8); PO=mat("porange",(255,95,15),0.4,0.2,emit=1.4); PR=mat("pred",(220,35,15),0.4,0.1,emit=1.2); PY_=mat("pyel",(255,215,90),0.3,0.3,emit=3)
BODY=empty((0,0,0),PHX)
sphere(3.2,(0,0,0),PG,(1,1.8,1),parent=BODY); sphere(2.6,(0,-3.4,0.8),PO,(1,1,1),parent=BODY)
for k in range(5): sphere(2.2-k*0.2,(0,-1+k*1.4,-1.6-k*0.1),PR if k%2 else PO,(1.0,0.7,0.5),parent=BODY)
NECK=empty((0,-4.6,1.6),BODY)
for k in range(4): sphere(1.6-k*0.15,(0,-k*1.1,k*0.9),PG,parent=NECK)
HEAD=empty((0,-4.6,4.0),NECK)
sphere(1.9,(0,0,0),PG,(1,1.15,1),parent=HEAD)
BEAK=empty((0,-1.8,-0.1),HEAD); cone(0.9,0,2.6,(0,-1.2,0),mat("beak",(255,210,80),0.25,0.9,emit=1),rot=(math.pi/2,0,0),parent=BEAK)
JAW=empty((0,-1.5,-0.5),HEAD); cone(0.7,0,2.0,(0,-0.9,0),mat("beak2",(230,170,60),0.3,0.9,emit=1),rot=(math.pi/2,0,0),parent=JAW)
for sx in (-1,1):
    sphere(0.55,(sx*1.2,-1.1,0.5),mat("peye",(255,255,240),0.2,emit=8),parent=HEAD); sphere(0.3,(sx*1.38,-1.35,0.55),mat("ppupil",(20,10,5),0.2),parent=HEAD)
    rbox((1.4,0.3,0.25),(sx*1.15,-1.25,1.15),mat("pbrow",(200,40,10),0.4,emit=3),0.08,rot=(0,sx*-0.45,0),parent=HEAD)
CREST=[]
for k in range(7):
    a=(k-3)*0.25; o=cone(0.45,0,4.5-abs(k-3)*0.5,(math.sin(a)*1.2,1.0,2.5+math.cos(a)*1.0),PY_ if k%2 else PO,rot=(-0.6,a*0.6,0),parent=HEAD); CREST.append(o)
WINGS=[]
for sx in (-1,1):
    sh=empty((sx*2.4,-0.5,1.2),BODY); el=empty((sx*7,0,0),sh); tip=empty((sx*7,0.5,0),el)
    sphere(1.5,(sx*3.5,0,0),PG,(2.6,1.0,0.45),parent=sh);
    for k in range(6): rbox((1.6,4+k*0.5,0.35),(sx*(1+k*1.1),1.5+k*0.3,-0.1),PO if k%2 else PG,0.15,rot=(0,0,sx*0.08*k),parent=sh)
    sphere(1.2,(sx*3.5,0.4,0),PO,(3,1,0.4),parent=el)
    for k in range(7): rbox((1.4,5.5+k*0.6,0.3),(sx*(0.5+k*1.0),2.6+k*0.4,-0.1),PR if k%2 else PO,0.12,rot=(0,0,sx*(0.1+0.05*k)),parent=el)
    for k in range(8): rbox((1.1,6.5+k*0.7,0.25),(sx*(0.4+k*0.9),3.5+k*0.6,-0.1),PY_ if k%3==0 else PR,0.1,rot=(0,0,sx*(0.25+0.06*k)),parent=tip)
    WINGS.append((sh,el,tip,sx))
TAILR=empty((0,3.8,-0.4),BODY); TAILF=[]
for k in range(9):
    a=(k-4)*0.16; e=empty((0,0,0),TAILR); e.rotation_euler=(0,0,a)
    rbox((0.8,14+abs(k-4)*-1.2,0.3),(0,7,0),PO if k%2 else PR,0.15,parent=e); sphere(0.9,(0,14.5-abs(k-4)*1.2,0),PY_,(1,1.4,0.4),parent=e); TAILF.append(e)
LEGS=empty((0,0,0),BODY)
for sx in (-1.2,1.2):
    cyl(0.35,3.2,(sx,0.6,-4.2),mat('pleg',(200,120,40),0.4,0.5),parent=LEGS)
    for a in (-0.4,0,0.4): cone(0.25,0,1.2,(sx+math.sin(a)*0.5,0.6-math.cos(a)*0.6,-5.8),mat('claw',(40,30,20),0.3),rot=(math.pi/2+0.4,0,a),parent=LEGS)
for o_ in kids(LEGS): o_.hide_render=True
EMB=[]
EMBM=mat("ember",(255,170,40),0.3,emit=40)
for k in range(90): EMB.append(sphere(random.uniform(0.15,0.4),(0,0,-500),EMBM))
PL=bpy.data.lights.new("pl","POINT"); PL.energy=0; PL.color=(1,0.6,0.2); PL.shadow_soft_size=20; PLO=bpy.data.objects.new("pl",PL); PLO.parent=PHX; PLO.location=(0,0,-6); sc.collection.objects.link(PLO)
# poop drops -> blocks
DROPM=mat("drop",(255,200,60),0.3,0.4,emit=25); TRAILM=mat("trail",(255,220,120),0.3,emit=12)
DROPS=[]
for k in range(46):
    if k==0: land=Vector((DX+6.5,-52,0)); t0=42.9
    else:
        land=Vector((DX+random.uniform(-110,110),random.uniform(-45,55),0))
        if (land-Vector((DX,-56,0))).length<10: land.x+=18
        t0=35.6+random.uniform(0,2.6) if k<34 else 43.0+random.uniform(-0.3,2.2)
    d=empty((0,0,-600)); sphere(2.0,(0,0,0),DROPM,(1,1,1.1),parent=d); cone(1.6,0,3.2,(0,0,2.2),DROPM,parent=d); cyl(0.9,14,(0,0,9),TRAILM,parent=d,v=8)
    bl=rbox((6,6,5),(land.x,land.y,-50),BLOCKM,0.3,rot=(0,0,random.uniform(-0.3,0.3)))
    hot=rbox((6.05,6.05,5.05),(land.x,land.y,-50),mat("hotblock%d"%k,(255,150,50),0.4,emit=6),0.3)
    DROPS.append((d,bl,hot,land,t0))
STEAM=[]
for k in range(14): STEAM.append(sphere(0.5,(0,0,-500),mat("steam",(255,255,255),0.9,emit=1.5)))
HCH=sphere(0.35,(0,0,-2.0),mat("chunk",(255,200,60),0.3,emit=20),(1,0.8,0.7),parent=C['Felix'].sh[1]); HCH.hide_render=True
CHUNK=empty((0,0,-500)); sphere(0.35,(0,0,0),mat("chunk",(255,200,60),0.3,emit=20),(1,0.8,0.7),parent=CHUNK)
# ================================================================ helpers: pose
def noise(t,seed): return math.sin(t*0.9+seed)*0.6+math.sin(t*2.3+seed*1.7)*0.3+math.sin(t*5.1+seed*0.3)*0.1
def talking(key,t):
    for s,e in TALKW.get(key,[]):
        if s-0.03<=t<=e+0.05: return ENV[min(len(ENV)-1,int(t*30))]>0.12
    return False
def pose(c,p,y,ps,face,t,ph,look=None,z=0.0,talk=None,tf=None):
    s=c.s; r=c.root; hips=[0,0]; sh=[[-0.05,-0.08,0],[-0.05,0.08,0]]; bob=0; lean=0; tw=0
    if ps in('walk','run','pullwalk','nosewalk'):
        f={'walk':7.0,'run':13,'pullwalk':5.0,'nosewalk':6.0}[ps]; amp={'walk':0.5,'run':1.0,'pullwalk':0.4,'nosewalk':0.45}[ps]; q=t*f+ph
        hips=[math.sin(q)*amp,-math.sin(q)*amp]; sh=[[-math.sin(q)*amp*0.9,-0.1,0],[math.sin(q)*amp*0.9,0.1,0]]; bob=abs(math.sin(q))*0.14*s; tw=math.sin(q)*0.05
        if ps=='run': lean=0.18
        if ps=='pullwalk': lean=0.22; sh=[[-1.4,0,0.1],[-2.75,0,0.6]]
        if ps=='nosewalk': sh[1]=[-2.75,0,0.6]
    else:
        ws=noise(t,ph); hips=[0.04*ws,-0.04*ws]; tw=0.05*noise(t*0.7,ph+2); bob=0.02*math.sin(t*2.2+ph)
        sh=[[-0.08+0.08*noise(t,ph+4),-0.1,0],[-0.08+0.08*noise(t,ph+5),0.1,0]]
    if ps=='nose': sh[1]=[-2.75,0,0.6]
    if ps=='cheer': sh=[[-2.9+0.25*math.sin(t*9+ph),-0.3,0],[-2.9-0.25*math.sin(t*9+ph),0.3,0]]; bob=abs(math.sin(t*9+ph))*0.6
    if ps=='slam': k=(t-7.68)/0.5; a=-2.9 if k<0.5 else -2.9+min(1,(k-0.5)/0.25)*1.9; sh=[[a,-0.1,0],[a,0.1,0]]; lean=0.25 if k>0.6 else -0.1
    if ps=='shout': sh=[[-0.3,-0.1,0],[-1.6+0.15*math.sin(t*10),0,-0.3]]; lean=0.12
    if ps=='press': sh[1]=[-1.45,0,0.55]
    if ps=='brace': sh=[[-0.9,-0.9,0],[-0.9,0.9,0]]; hips=[0.15,-0.15]
    if ps=='shield': sh[1]=[-2.5,0,0.7]; sh[0]=[-0.2,-0.1,0]
    if ps=='seated': hips=[-1.55,-1.55]; sh=[[-1.3,0,0.3],[-1.3,0,-0.3]]
    if ps=='behold': sh=[[-2.5,-0.9,0],[-2.5,0.9,0]]; lean=-0.08
    if ps=='fan': sh[1]=[-2.6+0.35*math.sin(t*3+ph),0,0.2]
    if ps=='tap': sh[1]=[-1.5,0,-0.4]
    if ps=='touch': sh[1]=[-1.3+0.2*math.sin(t*8),0,0.1]; lean=0.2
    if ps=='grab': sh[1]=[-1.0,0,0.2]; lean=0.35
    if ps=='hold': sh[1]=[-1.4,0,-0.5]; sh[0]=[-0.2,-0.1,0]
    if ps=='lookup': lean=-0.1
    r.location=(p[0],p[1],z+bob); r.rotation_euler=(lean,0,y+tw)
    c.hips[0].rotation_euler=(hips[0],-0.04,0); c.hips[1].rotation_euler=(hips[1],0.04,0)
    c.sh[0].rotation_euler=sh[0]; c.sh[1].rotation_euler=sh[1]
    nx=-0.03+0.04*noise(t*0.8,ph+7); nz=0.22*noise(t*0.6,ph+9)
    if look is not None:
        hp=Vector((p[0],p[1],z+4.7*s)); d=Vector(look)-hp; ya=math.atan2(d.x,-d.y); rel=(ya-y+math.pi)%(2*math.pi)-math.pi
        nz=max(-1.1,min(1.1,rel))+0.05*noise(t,ph); nx=-max(-0.8,min(0.6,math.atan2(d.z,math.hypot(d.x,d.y))))
    c.neck.rotation_euler=(nx,0,nz)
    if face:
        if talk and talking(talk,t) and tf: face=tf
        setface(c,face)
def hide(c): c.root.location=(0,0,-400)
# ================================================================ timeline
SHOTS=[]
def S(t0,t1,fn): SHOTS.append((t0,t1,fn))
CAMD=bpy.data.cameras.new("cam"); CAMD.dof.use_dof=True; CAMD.sensor_fit='VERTICAL'; cam=bpy.data.objects.new("cam",CAMD); sc.collection.objects.link(cam); sc.camera=cam
def setcam(pos,tg,lens,fs,shake=0.0,t=0):
    pos=Vector(pos); tg=Vector(tg)
    if shake: pos=pos+Vector((math.sin(t*37)*shake,math.cos(t*29)*shake,math.sin(t*41)*shake*0.6))
    cam.location=pos; d=tg-pos; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); CAMD.lens=lens; CAMD.dof.aperture_fstop=fs; CAMD.dof.focus_distance=max(0.5,d.length)
def L(a,b,k): return Vector(a).lerp(Vector(b),ez(k))
def head(n,dz=0): c=C[n]; return c.root.location+Vector((0,0,4.7*c.s+0.1+dz))
def phoenix_pose(t,flap=1.0,tailshake=0.0,squawk=0.0):
    for sh,el,tip,sx in WINGS:
        f=math.sin(t*3.2)*flap; sh.rotation_euler=(0,sx*(0.45*f+0.1),0); el.rotation_euler=(0,sx*(0.35*f),0); tip.rotation_euler=(0,sx*(0.3*f+0.05),0)
    for k,e in enumerate(TAILF): e.rotation_euler=(0.1*math.sin(t*2+k)+0.35*tailshake*math.sin(t*30+k),0,(k-4)*0.16+tailshake*0.25*math.sin(t*25+k*0.6))
    TAILR.rotation_euler=(-0.9*tailshake,0,0)
    JAW.rotation_euler=(0.5*squawk,0,0); HEAD.rotation_euler=(0.25*squawk*math.sin(t*20),0,0)
    for k,o in enumerate(CREST): o.scale=(1,1,1+0.15*math.sin(t*12+k))
def embers(t,on):
    base=PHX.matrix_world
    for k,e in enumerate(EMB):
        if not on: e.location=(0,0,-500); continue
        life=(t*0.8+k*0.137)%1.0; src=base@Vector(((k%7-3)*1.2,6+life*20,-1-life*6))
        e.location=src+Vector((math.sin(k*3.1+t)*3,math.cos(k*1.7)*3,-life*8*PSC*0.2))
# ---- global states per location
def env_school(morning=False):
    (sky((0.55,0.75,0.95),(0.25,0.5,0.9),1.0) if not morning else sky((0.95,0.8,0.65),(0.45,0.6,0.9),1.0))
    SUN.energy=2.6 if not morning else 2.2; SUN.color=(1,0.95,0.85) if not morning else (1,0.85,0.65); SUNO.rotation_euler=(math.radians(50),0,math.radians(-30 if not morning else -70))
def env_desert(dark=0.0):
    sky(tuple((1-dark)*a+dark*b for a,b in zip((0.95,0.85,0.65),(0.45,0.22,0.18))),tuple((1-dark)*a+dark*b for a,b in zip((0.2,0.5,0.95),(0.12,0.06,0.18))),0.75-0.45*dark)
    SUN.energy=3.4*(1-0.8*dark); SUN.color=(1,0.92,0.78); SUNO.rotation_euler=(math.radians(35),0,math.radians(20))
STATE={}
def everyone_away():
    for c in C.values(): hide(c)
# ================================================================ SHOT FUNCTIONS
def s_town(t,k):
    env_school(); setcam(L((-140,-220,120),(-50,-120,55),k),(0,30,22),24,16)
    for i,n in enumerate(STU[:4]):
        x=-40+i*14+3*t; pose(C[n],(x,-20+(i%2)*3,0),math.pi/2,'walk',None,t,i,None,0.35)
def s_button(t,k):
    EL_PT.energy=2500
    setcam(L((EX+1.6,-1.0,4.9),(EX+3.0,-1.7,4.6),k),(EX+5.6,-2.5,4.4),34,2.0)
    PYRGLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=1.5+1.0*math.sin(t*4)
def s_nobody(t,k):
    HL_A.energy=2200
    setcam(L((HX-22,-9,7),(HX-17,-8,6.5),k),(HX,8,5),24,6)
    n=C['S0']; x=HX-8+3.5*(t-3.94); pose(n,(x,2,0),math.pi/2,'walk','st_a.png',t,1,(HX+7,10,5.5) if t>4.2 else None)
    if 4.15<t<4.5: n.sh[1].rotation_euler=(-1.4,0,0.4)
    pose(C['S1'],(HX+14-4*(t-3.94),-4,0),-math.pi/2,'walk',None,t,2,(HX,11,6))
    pose(C['S2'],(HX-30+4*(t-3.94),-6,0),math.pi/2,'walk',None,t,3)
def s_talks(t,k):
    HL_A.energy=2200
    setcam(L((HX+18,-6,6),(HX+15,-5,6),k),(HX+7,6,5),28,3)
    pose(C['S3'],(HX+5,9.0,0),math.pi/2+0.3,'idle','st_b.png',t,1,(HX+0.5,11,8) if t<5.2 else head('S4'))
    pose(C['S4'],(HX+8.5,8.6,0),-math.pi/2-0.3,'idle','st_a.png',t,2,head('S3') if t<5.3 else (HX,11,8))
    if t>5.3: C['S3'].sh[1].rotation_euler=(-2.4,0,0.7)
def classroom(t,morning=False,felix_face='fx_smirk.png'):
    SUNB.energy=4500 if not morning else 5500; CL_A.energy=1500
    for i,n in enumerate(STU):
        x,y=DESKS[[0,3,5,7,9,11][i]]; pose(C[n],(x,y-1.0,0.0),math.pi,'seated',None,t,i*1.3,(CX+6,16,5) if not morning else None,0.2)
    x,y=DESKS[6]; pose(C['Felix'],(x,y-1.0,0),math.pi,'seated',felix_face,t,4,head('Dun') if not morning else None,0.2)
def s_class(t,k):
    env_school(); classroom(t); setcam(L((CX-22,-24,12),(CX-14,-20,10),k),(CX+3,14,6),22,8)
    pose(C['Dun'],(CX-4+min(t-5.92,1.0)*10,17,0),math.pi/2 if t<6.92 else 0,'walk' if t<6.92 else 'idle','dn_angry.png',t,1,None,0)
def s_slam(t,k):
    env_school(); classroom(t,felix_face='fx_shock.png'); setcam(L((CX-1,1,7),(CX-0.5,2.5,7),k),(CX+6,14,5.0),24,5,0.25 if 7.9<t<8.3 else 0,t)
    pose(C['Dun'],(CX+6,16.4,0),0,'slam','dn_angry.png',t,1,None,0)
    for j,pp in enumerate(PAPERS):
        f=max(0,t-7.95); pp.location=(-3+j*0.5+f*math.sin(j*2)*3,-0.5-f*1.5,4.35+max(0,f*4-f*f*6)); pp.rotation_euler=(f*3*(j%2),f*4,f*2)
    for n in STU: C[n].root.location.z=0.2+(0.4 if 8.0<t<8.25 else 0)
def s_shout(t,k):
    env_school(); classroom(t,felix_face='fx_curious.png')
    pose(C['Dun'],(CX+6,16.4,0),-0.25,'shout','dn_angry.png',t,1,(CX+2,0,4) if int(t*1.5)%2 else (CX-8,-6,4),0,'Dun','dn_talk.png')
    setcam(L((CX+5.5,7.0,6.6),(CX+5.6,8.4,6.5),k),head('Dun'),30,2.4)
def s_felix(t,k):
    env_school(); classroom(t,felix_face='fx_smirk.png'); x,y=DESKS[6]
    setcam(L((x+5.5,y+5.5,5.2),(x+4.0,y+3.2,4.9),k),(x,y-1,4.4),30,2.2)
    C['Felix'].neck.rotation_euler=(0.05,0,-0.45)
    pose(C['Dun'],(CX+6,16.4,0),-0.25,'shout','dn_angry.png',t,1,None,0)
def s_walkin(t,k):
    HL_A.energy=2200
    kk=min(1,(t-13.5)/1.4); p=Vector((HX-9,-2,0)).lerp(Vector((HX,9.0,0)),kk)
    pose(C['Felix'],(p.x,p.y),yaw_to((HX-9,-2),(HX,9)) if kk<1 else 0.0,'walk' if kk<1 else 'idle','fx_curious.png',t,1,None,0)
    setcam(L((HX-14,-8,5.5),(HX-6,-6,5.5),k),head('Felix'),26,4)
    o=ez((t-13.5)/0.6)*(1-ez((t-14.85)/0.25)); HDL.location.x=-2.25-4.2*o; HDR.location.x=2.25+4.2*o
def s_press(t,k):
    setcam(L((EX-2.0,3.2,6.6),(EX-1.2,2.6,6.3),k),(EX+5.2,-2.4,4.3),28,3)
    pose(C['Felix'],(EX+1.6,0.4,0),yaw_to((EX+1.6,0.4),(EX+5.6,-2.5)),'press' if t>15.45 else 'idle','fx_curious.png',t,1,(EX+5.6,-2.5,4.1),0)
    g=0 if t<15.5 else 30*ez((t-15.5)/0.2); PYRGLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=g
    EL_PT.energy=2500
def s_shake(t,k):
    fl=(math.sin(t*47)>0.2)*(1 if (t*13)%1>0.3 else 0.1); EL_PT.energy=2500*fl+80; ELIGHT.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=12*fl+0.3
    pose(C['Felix'],(EX+1.0,1.2,0),-0.2,'brace','fx_scared.png',t,1,None,math.sin(t*40)*0.12)
    setcam(L((EX-3.5,-3.6,6.5),(EX-3.0,-3.2,6.2),k),head('Felix'),24,3,0.18,t)
    PYRGLOW.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=30
def s_open(t,k):
    env_desert(); ELIGHT.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=12; EL_PT.energy=2500
    o=ez((t-18.4)/0.9); EDL.location.x=EX-3-5.6*o; EDR.location.x=EX+3+5.6*o
    setcam(L((EX-1,4.4,6),(EX-0.6,3.6,5.8),k),(EX,-30,6),22,6)
    pose(C['Felix'],(EX+0.4,-1.0,0),math.pi,'shield' if t>18.9 else 'idle','fx_shock.png',t,1,None,0)
    BACKDROP.hide_render=False
def desert_crowd(t,cheer=False):
    for i,sl in enumerate(SLED):
        base=sl.get('b');
        if base is None: sl['b']=(sl.location.x,sl.location.y)
        b=sl['b']; a=sl.rotation_euler.z; v=0.0 if cheer else 0.9*(t-20)
        sl.location=(b[0]-math.sin(a)*v*0+0,b[1]+v*0.0,0)
    for j,e in enumerate(INST[:]):
        if e.parent is None: e.location.z=(abs(math.sin(t*(8 if cheer else 4)+j))*(1.2 if cheer and e.instance_collection==CC else 0.15))
        if e.parent is None:
            if cheer and j%2==0: e.instance_collection=CC
            elif not cheer: e.instance_collection=CN if e.get('base',0)==1 else CP
def near_line(t,cheer=False,stop=False):
    v=0 if stop else 1.6; y0=-30+v*(t-20)
    NB.location=(DX+16,y0,0)
    for i,n in enumerate(WKS):
        side=1 if i%2 else -1; p=(DX+16+side*1.4,y0+6+i*3.2)
        if cheer: pose(C[n],p,math.pi,'cheer','wk_cheer.png',t,i,PHX.location,0)
        else: pose(C[n],p,math.pi,'pullwalk' if not stop else 'nose','wk_hold.png',t,i*0.9,None,0)
def s_wide(t,k):
    env_desert(); desert_crowd(t); near_line(t)
    setcam(L((DX-30,-110,18),(DX-90,-190,95),k),L((DX,-60,8),(DX+20,60,40),k),22,16)
    pose(C['Felix'],(DX,-57,0),math.pi,'idle','fx_shock.png',t,1,(DX,150,60))
def s_nose(t,k):
    env_desert(); desert_crowd(t); near_line(t)
    hp=C['W2'].root.location; setcam(L(hp+Vector((-9,13,4.5)),hp+Vector((-8,10,4.5)),k),hp+Vector((0,0,4.2)),26,4)
    pose(C['Felix'],(DX,-57,0),math.pi,'idle','fx_curious.png',t,1,head('W0'))
def s_ask(t,k):
    env_desert(); desert_crowd(t); near_line(t,stop=True)
    pose(C['Wk'],(DX+7.5,-52,0),yaw_to((DX+7.5,-52),(DX+2.9,-54.5)),'nose','wk_tired.png',t,3,head('Felix'),0)
    fx=DX+min(7.5-4.6,(t-24.48)*4); pose(C['Felix'],(DX+min(2.9,(t-24.48)*3.2),-54.5,0),yaw_to((DX,-54.5),(DX+7.5,-52)),'walk' if t<25.3 else 'tap','fx_curious.png',t,1,head('Wk'))
    setcam(L((DX-9,-46,5),(DX-8,-47,5),k),(DX+5,-53,4.5),26,4)
def s_worker(t,k):
    env_desert(); desert_crowd(t); near_line(t,stop=True)
    pose(C['Wk'],(DX+7.5,-52,0),yaw_to((DX+7.5,-52),(DX+2.9,-54.5)),'nose' if t<26.3 else 'idle','wk_tired.png',t,3,head('Felix'),0,'Wk','wk_talk.png')
    pose(C['Felix'],(DX+2.9,-54.5,0),yaw_to((DX+2.9,-54.5),(DX+7.5,-52)),'idle','fx_curious.png',t,1,head('Wk'))
    setcam(L((DX+3.6,-58.0,5.0),(DX+3.8,-57.2,5.0),k),head('Wk'),32,2.4)
def s_dark(t,k):
    d=ez((t-28.5)/0.8); env_desert(d); desert_crowd(t); near_line(t,stop=True)
    pose(C['Felix'],(DX+2.9,-54.5,0),0.3,'lookup','fx_shock.png',t,1,(DX-100,100,200)); pose(C['Wk'],(DX+7.5,-52,0),0.0,'lookup','wk_tired.png',t,3,(DX-100,100,200))
    setcam(L((DX-20,-90,6),(DX-24,-96,8),k),(DX,-20,30),20,12)
    PHX.location=L((DX-900,500,330),(DX-600,350,260),k); phoenix_pose(t); embers(t,True); PL.energy=0
def phoenix_fly(t):
    # 28.5 -> 34.0 fly from far to over pyramid; then hover
    if t<34.0: PHX.location=Vector((DX-600,350,260)).lerp(Vector((DX-10,40,120)),ez((t-28.6)/3.6)); PHX.rotation_euler=(0.1,0,1.09*(1-ez((t-32.5)/1.5)))
    else: PHX.location=Vector((DX-10,40,120))+Vector((math.sin(t)*3,0,math.sin(t*1.6)*4)); PHX.rotation_euler=(0.05,0,0)
    PL.energy=2.0e7*ez((t-29)/2)
def s_reveal(t,k):
    env_desert(0.85); desert_crowd(t); near_line(t,stop=True); phoenix_fly(t); phoenix_pose(t); embers(t,True)
    pose(C['Felix'],(DX+2.9,-54.5,0),0.3,'lookup','fx_shock.png',t,1,PHX.location)
    setcam(L((DX+6,-58,2.2),(DX+5,-60,1.8),k),L(PHX.location+Vector((0,0,-10)),PHX.location,k),18,16)
def s_cheer(t,k):
    env_desert(0.8); desert_crowd(t,True); near_line(t,True); phoenix_fly(t); phoenix_pose(t); embers(t,True)
    pose(C['Felix'],(DX+2.9,-54.5,0),0.3,'lookup','fx_happy.png',t,1,PHX.location); pose(C['Wk'],(DX+7.5,-52,0),0.0,'cheer','wk_tired.png',t,3,PHX.location)
    setcam(L((DX-60,-120,40),(DX-80,-150,70),k),(DX,0,60),20,16)
def s_squawk(t,k):
    env_desert(0.8); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t,0.6,0,ez((t-34.1)/0.15)); embers(t,True)
    h=HEAD.matrix_world.translation; setcam(h+Vector((-30,-34,-6))+Vector((0,6*k,0)),h,40,22,0.3,t)
def s_tail(t,k):
    env_desert(0.8); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t,0.5,ez((t-34.8)/0.2)); embers(t,True)
    tr=PHX.location+Vector((0,20,0)); setcam(tr+Vector((70,110,-20)),tr,30,22,0.2,t)
def drops(t):
    for (d,bl,hot,land,t0) in DROPS:
        fall=2.2
        if t<t0-fall: d.location=(0,0,-600); bl.location.z=-50; hot.location.z=-50; continue
        if t<t0:
            k=(t-(t0-fall))/fall; src=Vector((DX-10,44,112)); d.location=src.lerp(land,k)+Vector((0,0,math.sin(k*math.pi)*20*0)); d.location.z=112*(1-k*k)+2; bl.location.z=-50; hot.location.z=-50
        else:
            d.location=(0,0,-600); bl.location.z=2.5; g=1-ez((t-t0)/1.2); hot.location.z=2.5 if g>0.02 else -50
            hot.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=8*g
            sq=1+0.25*max(0,1-(t-t0)*5); bl.scale=(sq,sq,1/sq)
def s_rain(t,k):
    env_desert(0.8); desert_crowd(t,True); near_line(t,True); phoenix_fly(t); phoenix_pose(t,0.6,0.3); embers(t,True); drops(t)
    setcam(L((DX-70,-120,25),(DX-60,-110,30),k),(DX-10,0,45),20,16)
def s_harden(t,k):
    env_desert(0.75); desert_crowd(t,True); near_line(t,stop=True); phoenix_fly(t); phoenix_pose(t,0.6,0.1); embers(t,True); drops(t)
    d=[x for x in DROPS[1:] if 36.6<x[4]<37.6][0]; land=d[3]
    setcam(land+Vector((-16,-24,6))+Vector((0,4*k,0)),land+Vector((0,0,3)),30,6)
    for i,n in enumerate(WKS[:3]): pose(C[n],(land.x-6+i*5,land.y-7,0),0,'cheer','wk_cheer.png',t,i,land+Vector((0,0,3)),0)
def s_pharaoh(t,k):
    env_desert(0.6); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t,0.7); embers(t,True); drops(t)
    setvis(DAIS,True)
    pose(C['Ph'],(DX-22,-24+min(1,(t-39.1)/1.2)*-4,3.0),0,'walk' if t<40.3 else 'idle','ph_proud.png',t,1,None,3.0)
    for i in range(2): pose(C['F%d'%i],(DX-22+(-4 if i==0 else 4),-21,3.0),0,'fan','wk_tired.png',t,i,None,3.0)
    setcam(L((DX-20,-52,3.5),(DX-21,-46,4.5),k),head('Ph'),26,6)
def s_behold(t,k):
    setvis(DAIS,True)
    env_desert(0.55); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t,0.7); embers(t,True); drops(t)
    pose(C['Ph'],(DX-22,-28,3.0),0,'behold','ph_proud.png',t,1,PHX.location,3.0,'Ph','ph_talk.png')
    for i in range(2): pose(C['F%d'%i],(DX-22+(-4 if i==0 else 4),-21,3.0),0,'fan','wk_tired.png',t,i,None,3.0)
    setcam(L((DX-26,-38.5,6.6),(DX-25.5,-37,7.0),k),head('Ph'),28,2.8)
def s_block(t,k):
    env_desert(0.5); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t,0.7); drops(t); embers(t,True)
    land=DROPS[0][3]
    pose(C['Felix'],(DX+2.4,-53.5,0),yaw_to((DX+2.4,-53.5),land) if t>43.6 else 0.3,'touch' if t>44.4 else ('brace' if t<43.9 else 'idle'),'fx_shock.png' if t<44.5 else 'fx_dis.png',t,1,land+Vector((0,0,3)))
    setcam(L((DX-4,-45,4.6),(DX-3.5,-46,4.6),k),(DX+4,-52.5,3.6),26,4,0.3 if 42.9<t<43.3 else 0,t)
    for j,s in enumerate(STEAM):
        life=(t*0.7+j*0.13)%1; s.location=land+Vector((math.sin(j*2.3)*2,math.cos(j*1.7)*2,5+life*6)) if t>43.0 else Vector((0,0,-500)); s.scale=(1+life*2,)*3
def s_bathroom(t,k):
    env_desert(0.35); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t,0.8,0.2); embers(t,True); drops(t)
    a=(t-45.82)*0.12; setcam(Vector((DX+math.sin(a)*260,150-math.cos(a)*260,90+60*k)),(DX,150,60),22,16)
def s_grab(t,k):
    env_desert(0.35); desert_crowd(t,True); drops(t); phoenix_fly(t); phoenix_pose(t)
    land=DROPS[0][3]; CHUNK.location=land+Vector((-1.6,-2.4,0.4)) if t<49.3 else Vector((0,0,-500)); HCH.hide_render=t<49.3
    pose(C['Felix'],(DX+3.0,-55.2,0),yaw_to((DX+3,-55.2),land),'grab' if t<49.6 else 'hold','fx_happy.png',t,1,land+Vector((-1.6,-2.4,0.4)))
    setcam(L((DX+0.5,-48.5,4.2),(DX+0.8,-49.5,4.2),k),(DX+3.6,-55,3.2),30,3)
def s_runback(t,k):
    env_desert(0.35); desert_crowd(t,True); phoenix_fly(t); phoenix_pose(t)
    CHUNK.location=(0,0,-500); x=DX+3-(t-50.3)*3.0; y=-55.2-(t-50.3)*7
    pose(C['Felix'],(max(DX,x),max(-61,y),0),yaw_to((DX+3,-55.2),(DX,-62)),'run','fx_happy.png',t,1,None)
    o=1-ez((t-50.9)/0.4); DDL.location.x=-2.3-4.4*o; DDR.location.x=2.3+4.4*o
    setcam(L((DX+9,-44,5),(DX+8,-42,5.5),k),(DX,-60,5),24,6)
def s_tell(t,k):
    env_school(True); classroom(t,True,'fx_happy.png'); x,y=DESKS[6]
    pose(C['Felix'],(CX+6,8.4,0),math.pi,'hold','fx_happy.png',t,1,head('Dun')); HCH.hide_render=False
    pose(C['Dun'],(CX+6,16.4,0),0,'idle','dn_stare.png',t,1,head('Felix'),0)
    setcam(L((CX-3,1.5,6.5),(CX-2,3,6.5),k),(CX+6,12,5.0),24,5)
    STU_SEAT(t)
def STU_SEAT(t): pass
def s_stare(t,k):
    env_school(True); classroom(t,True,'fx_happy.png')
    pose(C['Felix'],(CX+6,8.4,0),math.pi,'hold','fx_happy.png',t,1,head('Dun')); HCH.hide_render=False
    pose(C['Dun'],(CX+6,16.4,0),0,'idle','dn_stare.png',t,1,head('Felix'),0); C['Dun'].neck.rotation_euler=(0.1,0,0)
    setcam(L((CX+3.8,8.8,6.4),(CX+4.3,9.8,6.3),k),head('Dun'),36,2.4)
def s_whisper(t,k):
    env_school(True); classroom(t,True,'fx_happy.png')
    pose(C['Felix'],(CX+6,8.4,0),math.pi,'hold','fx_happy.png',t,1,head('Dun')); HCH.hide_render=False
    pose(C['Dun'],(CX+6,16.4,0),0,'idle','dn_whisp.png',t,1,head('Felix',-0.5),0,'Dun','dn_whispo.png'); C['Dun'].root.rotation_euler.x=0.18
    if t>55.6: C['Dun'].sh[1].rotation_euler=(-2.8,0,0.2)
    setcam(L((CX+5.0,10.8,6.6),(CX+5.3,11.6,6.5),k),head('Dun'),40,2.2)
def s_lookup(t,k):
    env_school(True); classroom(t,True,'fx_shock.png')
    pose(C['Felix'],(CX+6,8.4,0),math.pi,'lookup','fx_shock.png',t,1,(CX+6,8.4,30)); C['Felix'].neck.rotation_euler=(-0.7,0,0)
    pose(C['Dun'],(CX+6,16.4,0),0,'idle','dn_whisp.png',t,1,(CX+6,10,30),0)
    setcam(L((CX-1.5,10.0,3.8),(CX-1.0,10.0,3.9),k),head('Felix'),30,2.4)
def s_roof(t,k):
    env_school(True)
    PHX.location=Vector((-35,44,50)); PHX.rotation_euler=(0.15,0,0); PHX.scale=(2.6,2.6,2.6)
    for o_ in kids(LEGS): o_.hide_render=False
    for sh,el,tip,sx in WINGS: sh.rotation_euler=(0,sx*-0.9,sx*0.3); el.rotation_euler=(0,sx*-1.4,0); tip.rotation_euler=(0,sx*-0.6,0)
    lift=ez((t-59.4)/0.6); TAILR.rotation_euler=(-1.1*lift,0,0); HEAD.rotation_euler=(0.3,0,0); JAW.rotation_euler=(0,0,0)
    for kk,e in enumerate(TAILF): e.rotation_euler=(0.05*math.sin(t*3+kk),0,(kk-4)*0.2)
    embers(t,False); PL.energy=2e5
    for i,n in enumerate(STU[:3]): pose(C[n],(-30+i*9,-12,0.0),math.pi,'lookup','st_b.png',t,i,PHX.location)
    pose(C['Felix'],(-20,-8,0.0),math.pi,'lookup','fx_scared.png',t,1,PHX.location); C['Felix'].pocketglow.hide_render=False
    setcam(L((-18,-26,3.5),(-10,-60,8),k),L((-30,30,44),(-32,36,42),k),24,10)
BACKDROP=rbox((80,0.5,40),(EX,-30,20),mat("sunwall",(255,240,200),0.3,emit=18),0); BACKDROP.hide_render=True
DAIS=empty((DX-22,-24,0)); rbox((16,14,3),(0,-2,1.5),LIME,0.3,parent=DAIS)
for k in range(3): rbox((16,2,1),(0,-10-k*2,0.5+k*0.0),LIME2,0.1,parent=DAIS)
for sx in (-7,7): cyl(0.8,10,(sx,4,8),mat("col",(220,200,150),0.7),parent=DAIS); cyl(1.3,1,(sx,4,13),GOLD,parent=DAIS)
SEQ=[(0.0,1.58,s_town),(1.58,3.94,s_button),(3.94,4.76,s_nobody),(4.76,5.92,s_talks),(5.92,7.68,s_class),(7.68,9.20,s_slam),(9.20,11.30,s_shout),(11.30,13.50,s_felix),(13.50,15.10,s_walkin),(15.10,16.74,s_press),(16.74,18.34,s_shake),(18.34,20.30,s_open),(20.30,22.58,s_wide),(22.58,24.48,s_nose),(24.48,25.84,s_ask),(25.84,28.50,s_worker),(28.50,29.48,s_dark),(29.48,32.24,s_reveal),(32.24,34.06,s_cheer),(34.06,34.78,s_squawk),(34.78,35.54,s_tail),(35.54,37.20,s_rain),(37.20,39.10,s_harden),(39.10,41.02,s_pharaoh),(41.02,43.08,s_behold),(43.08,45.82,s_block),(45.82,48.42,s_bathroom),(48.42,50.30,s_grab),(50.30,51.36,s_runback),(51.36,53.48,s_tell),(53.48,54.80,s_stare),(54.80,56.68,s_whisper),(56.68,57.12,s_lookup),(57.12,60.5,s_roof)]
def frame(t):
    everyone_away(); BACKDROP.hide_render=True; setvis(DAIS,False); HCH.hide_render=True
    for o_ in kids(LEGS): o_.hide_render=True
    PHX.scale=(PSC,PSC,PSC); PHX.location=(DX-900,500,330); embers(t,False); PL.energy=0; CHUNK.location=(0,0,-500); C['Felix'].pocketglow.hide_render=True
    for s_ in STEAM: s_.location=(0,0,-500)
    for (d,bl,hot,land,t0) in DROPS:
        if t<t0: bl.location.z=-50; hot.location.z=-50
    SUNB.energy=0; CL_A.energy=0; HL_A.energy=0; EL_PT.energy=0
    EDL.location.x=EX-3; EDR.location.x=EX+3; DDL.location.x=-2.3; DDR.location.x=2.3; HDL.location.x=-2.25; HDR.location.x=2.25
    ELIGHT.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=12
    env_school()
    for a,b,fn in SEQ:
        if a<=t<b: fn(t,(t-a)/(b-a)); break
    if t>=51.36:
        for (d,bl,hot,land,t0) in DROPS: pass
    FLAG.rotation_euler=(0,0,math.sin(t*3)*0.2); CLK[0].rotation_euler=(0,t*0.02,0)
def handler(scene,depsgraph=None): frame((scene.frame_current-1)/30.0)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)
if os.environ.get('TEST'):
    for t in [float(x) for x in os.environ['TEST'].split(',')]: frame(t)
    print('TEST OK'); raise SystemExit
sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=int(os.environ.get('SAMP','8'))
try: sc.eevee.shadow_ray_count=1; sc.eevee.shadow_step_count=2; sc.eevee.shadow_resolution_scale=0.5
except Exception as e: print(e)
sc.render.resolution_x=int(os.environ.get('RX','540')); sc.render.resolution_y=int(os.environ.get('RY','960'))
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-0.25
sc.render.image_settings.file_format='PNG'; out=os.environ.get("OUT","frames/f_"); sc.render.filepath=os.path.join(D,out)
fr=os.environ.get("FRAMES")
if fr:
    for x in fr.split(","): sc.frame_set(int(x)); sc.render.filepath=os.path.join(D,out+"%04d"%int(x)); bpy.ops.render.render(write_still=True)
else:
    sc.frame_start=int(os.environ.get("FS","1")); sc.frame_end=int(os.environ.get("FE","1813")); bpy.ops.render.render(animation=True)
print("done")
