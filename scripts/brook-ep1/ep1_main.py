# ---------------------------------------------------------------- data
TJ=json.load(open(os.path.join(D,'talk.json'))); TALKW=TJ['talk']; ENV=TJ['env']
GOLD=mat("gold",(255,190,60),0.2,1); SILV=mat("silver",(220,225,235),0.15,1)
WHT=mat("whiteprop",(245,245,245),0.5)
def kids(o): return [o]+list(o.children_recursive)
def setvis(o,v):
    for k in kids(o):
        if k.hide_render==v: k.hide_render=not v
def feet(c):
    c.feet=[[ch for ch in hp.children if ch.location.z<-1.5] for hp in c.hips]
def addfaces(c,names):
    c.faces={}
    base=c.face
    for n in names:
        m=bpy.data.materials.new("F"+n+c.name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(D,n))
        nt.links.new(t.outputs["Color"],b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"],b.inputs["Alpha"]); b.inputs["Roughness"].default_value=0.35
        p=plane((1.15,1.15),tuple(base.location),m,parent=c.neck); p.location=base.location.copy(); p.location.y-=0.004
        c.faces[n]=p
    base.hide_render=True
    c.cur=None
def setface(c,n):
    if c.cur==n: return
    for k,p in c.faces.items(): p.hide_render=(k!=n)
    c.cur=n
# ---------------------------------------------------------------- outfits
def durag(c,col=(18,18,22)):
    blk=mat("durag%s"%str(col),col,0.18,coat=0.6); n=c.neck
    rbox((1.36,1.26,0.62),(0,0.04,1.09),blk,0.24,parent=n); rbox((1.0,0.12,1.4),(0,0.66,0.45),blk,0.05,parent=n)
    rbox((0.26,0.14,0.9),(-0.3,0.72,-0.05),blk,0.05,rot=(0.25,0,0.2),parent=n); rbox((0.26,0.14,0.9),(0.3,0.72,-0.05),blk,0.05,rot=(0.25,0,-0.2),parent=n)
def hoodie(c,col,chain=SILV):
    r=c.root; dk=tuple(int(x*0.85) for x in col)
    rbox((1.7,0.55,0.7),(0,0.42,4.1),mat("hood%s"%str(col),dk,0.75),0.22,parent=r)
    rbox((1.5,0.12,0.75),(0,-0.52,2.55),mat("pk%s"%str(col),dk,0.75),0.08,parent=r)
    for sx in (-0.28,0.28): cyl(0.035,0.8,(sx,-0.52,3.55),mat("str",(245,245,245),0.5),parent=r)
    if chain: torus(0.55,0.05,(0,-0.47,3.75),chain,rot=(math.pi/2-0.15,0,0),parent=r); rbox((0.22,0.06,0.3),(0,-0.55,3.18),chain,0.04,parent=r)
def jv_x(c): durag(c); hoodie(c,(196,28,40))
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
def masked(col,stripe=(245,245,245)):
    def f(c):
        n=c.neck; MK=mat("mask%s"%str(col),col,0.95)
        rbox((1.34,1.24,1.24),(0,0,0.55),MK,0.22,parent=n); rbox((1.38,1.28,0.3),(0,0,1.15),MK,0.12,parent=n)
        c.face.location.y-=0.03
        r=c.root; rbox((2.04,1.04,0.2),(0,0,3.9),mat("stripe%s"%str(stripe),stripe,0.6),0.06,parent=r)
        for sx in (-1,1): rbox((0.12,1.02,2.0),(sx*0.75,0,3.05),mat("trk%s"%str(stripe),stripe,0.6),0.03,parent=r)
    return f
def opp1_x(c): durag(c,(30,70,190)); hoodie(c,(35,85,200),GOLD)
def nana_x(c):
    hair=mat("grey",(205,205,212),0.8); n=c.neck; r=c.root
    rbox((1.38,1.28,0.42),(0,0.04,1.13),hair,0.18,parent=n); sphere(0.42,(0,0.25,1.45),hair,(1,1,0.85),parent=n)
    torus(0.38,0.06,(0,0.25,1.47),mat("band",(170,90,200),0.5),parent=n)
    gl=mat("glasses",(30,30,35),0.3,0.4)
    for sx in (-0.3,0.3): torus(0.19,0.025,(sx,-0.66,0.59),gl,rot=(math.pi/2,0,0),parent=n)
    rbox((0.18,0.04,0.04),(0,-0.66,0.61),gl,0.01,parent=n)
    rbox((1.0,0.1,0.7),(0,-0.5,3.75),mat("blouse",(250,248,240),0.6),0.08,parent=r)
    for z in (3.3,2.9,2.5): sphere(0.07,(0.25,-0.53,z),mat("btn",(250,230,180),0.3),parent=r)
    for i in range(13): a=math.pi*(0.15+0.7*i/12); sphere(0.06,(math.cos(a)*0.45,-0.52,3.95-math.sin(a)*0.35),mat("pearl",(250,248,245),0.15),parent=r)
    rbox((2.1,1.1,1.3),(0,0,1.35),mat("skirt",(110,60,90),0.8),0.2,parent=r)
def alien_x(suit):
    def f(c):
        n=c.neck; r=c.root; G=mat("glow",(150,255,120),0.3,emit=25)
        for sx in (-0.35,0.35):
            cyl(0.05,1.0,(sx,0,1.55),c.SK,rot=(0,sx*0.5,0),parent=n); sphere(0.16,(sx*1.45,0,2.05),G,parent=n)
        rbox((2.1,1.1,0.3),(0,0,2.15),SILV,0.1,parent=r); rbox((0.5,0.1,0.35),(0,-0.6,2.15),G,0.05,parent=r)
        for sx in (-1.5,1.5): rbox((1.15,1.15,0.35),(sx,0,4.0),mat("pad%s"%str(suit),suit,0.3,0.6),0.12,parent=r)
        rbox((1.2,0.1,0.9),(0,-0.53,3.2),mat("chest",(40,40,50),0.2,0.5),0.08,parent=r)
        for k in range(3): sphere(0.08,(-0.3+k*0.3,-0.6,3.2),mat("cl%d"%k,[(255,60,60),(255,220,60),(60,255,120)][k],0.3,emit=15),parent=r)
        c.band=[]
        b1=rbox((1.4,0.12,0.25),(0,-0.62,1.0),WHT,0.05,rot=(0,0,0.5),parent=n); b2=rbox((0.5,0.13,0.25),(0.35,-0.63,1.0),mat("bandaid",(230,180,140),0.6),0.05,rot=(0,0,-0.7),parent=n)
        b3=rbox((1.36,1.26,0.18),(0,0,1.05),WHT,0.06,parent=n)
        c.band=[b1,b2,b3]
    return f
def cop_x(c):
    n=c.neck; r=c.root; NV=mat("navycap",(25,32,70),0.5)
    rbox((1.4,1.3,0.5),(0,0.05,1.15),NV,0.15,parent=n); rbox((1.45,0.6,0.1),(0,-0.75,0.92),mat("brim",(15,15,20),0.3),0.04,parent=n)
    rbox((0.3,0.05,0.3),(0,-0.67,1.2),GOLD,0.04,parent=n)
    rbox((0.35,0.06,0.42),(0.5,-0.53,3.6),GOLD,0.06,parent=r)
    rbox((2.06,1.06,0.3),(0,0,2.15),mat("belt",(20,20,22),0.4),0.06,parent=r)
    for x in (-0.7,0.7): rbox((0.4,0.3,0.5),(x,-0.6,2.1),mat("pouch",(30,30,32),0.5),0.06,parent=r)
    rbox((0.06,0.08,0.5),(0,-0.62,3.3),mat("tie",(20,20,40),0.5),0.02,parent=r)
    rbox((0.55,0.1,0.12),(0,-0.62,0.36),mat("stache",(90,60,40),0.8),0.05,parent=n)
# ---------------------------------------------------------------- cast
def mk(name,loc,skin,shirt,pants,shoe,sole,faces,s=1,extra=None,sa=None):
    c=character2(name,loc,0,skin,shirt,pants,shoe,sole,faces[0],s,extra,shirtArms=sa); feet(c); c.s=s
    addfaces(c,faces); setface(c,faces[0]); return c
C={}
C['JV']=mk("JV",(0,0,0),(150,100,70),(196,28,40),(28,28,32),(250,250,250),(200,30,40),["face_jv.png","jv_dead.png","jv_shock.png","jv_angry.png"],1,jv_x)
C['Dre']=mk("Dre",(0,0,0),(100,66,48),(20,20,24),(60,90,150),(200,160,100),(90,60,30),["dre_cocky.png","dre_talk.png","dre_scared.png","dre_scared_t.png","face_dre_nah.png"],1,dre_x,(20,20,24))
C['Tank']=mk("Tank",(0,0,0),(170,118,80),(245,245,245),(28,28,32),(220,40,40),(250,250,250),["face_tank_ann.png","tank_smug.png","tank_talk.png","tank_shock.png"],0.72,tank_x)
C['C1']=mk("C1",(0,0,0),(120,80,58),(185,25,35),(150,20,30),(30,30,30),(240,240,240),["face_mask1.png"],1,masked((16,16,18)))
C['C2']=mk("C2",(0,0,0),(150,100,70),(185,25,35),(150,20,30),(250,250,250),(30,30,30),["face_mask2.png"],1,masked((16,16,18)))
C['O1']=mk("O1",(0,0,0),(90,60,45),(35,85,200),(30,40,70),(250,250,250),(30,90,220),["o1_angry.png","o1_talk.png","o1_shock.png"],1,opp1_x)
C['O2']=mk("O2",(0,0,0),(110,74,52),(30,75,180),(30,40,70),(20,20,24),(250,250,250),["face_mask1.png"],1,masked((20,40,110),(120,180,255)))
C['O3']=mk("O3",(0,0,0),(140,95,68),(30,75,180),(70,70,76),(250,250,250),(30,30,30),["face_mask2.png"],1.05,masked((20,40,110),(120,180,255)))
C['Nana']=mk("Nana",(0,0,0),(118,80,58),(130,70,170),(110,60,90),(255,150,200),(255,120,180),["nana_smirk.png","nana_angry.png","nana_talk.png","face_nana.png"],1,nana_x)
C['Alien']=mk("Alien",(0,0,0),(120,200,90),(200,205,215),(200,205,215),(60,60,70),(150,255,120),["al_calm.png","al_talk.png","al_shock.png","al_side.png","al_whisp.png","al_sad.png","al_sadt.png","al_angry.png"],1.22,alien_x((120,90,220)),(200,205,215))
C['A2']=mk("A2",(0,0,0),(140,215,100),(150,110,230),(150,110,230),(60,60,70),(150,255,120),["al_shock.png","al_angry.png","al_sad.png"],0.8,alien_x((200,205,215)))
C['A3']=mk("A3",(0,0,0),(110,190,120),(60,200,200),(60,200,200),(60,60,70),(150,255,120),["al_angry.png","al_shock.png","al_sad.png"],0.8,alien_x((200,205,215)))
C['Pk']=mk("Pk",(0,0,0),(225,170,130),(40,60,120),(25,32,70),(15,15,18),(40,40,40),["pk_nerv.png","pk_talk.png","pk_dizzy.png"],1,cop_x)
TALKF={'dre_cocky.png':'dre_talk.png','al_calm.png':'al_talk.png','al_side.png':'al_whisp.png','al_sad.png':'al_sadt.png','nana_angry.png':'nana_talk.png','tank_smug.png':'tank_talk.png','o1_angry.png':'o1_talk.png','pk_nerv.png':'pk_talk.png','al_angry.png':'al_talk.png'}
TALKER={'Dre':'Dre','Alien':'Alien','Nana':'Nana','Tank':'Tank','O1':'O1','Pk':'Pickles'}
# props
def bat(parent,col):
    b=empty((0,0,-1.95),parent); b.rotation_euler=(-math.pi/2,0,0); BM=mat("bat%s"%str(col),col,0.4)
    cyl(0.12,1.0,(0,0,0.2),mat("grip",(30,30,30),0.8),parent=b); cyl(0.2,1.2,(0,0,1.2),BM,parent=b); cyl(0.27,1.1,(0,0,2.3),BM,parent=b); sphere(0.27,(0,0,2.85),BM,parent=b)
    return b
bat(C['C1'].sh[1],(196,150,96)); bat(C['C2'].sh[0],(40,40,44)); DREBAT=bat(C['Dre'].sh[0],(200,200,205)); bat(C['O2'].sh[1],(150,150,160)); bat(C['O3'].sh[0],(120,80,50))
def phone(parent,img=None):
    ph=empty((0,0,-2.0),parent); ph.rotation_euler=(1.25,0,0)
    rbox((0.62,0.08,1.2),(0,0,0.35),mat("phone",(15,15,18),0.2),0.08,parent=ph)
    plane((0.54,1.08),(0,-0.05,0.35),img_mat(img or "phone_call.png",emit=3),parent=ph); return ph
APHONE=phone(C['Alien'].sh[1])
GUN=empty((0,0,-1.75),C['Alien'].sh[1])
rbox((0.5,0.7,0.5),(0,0,-0.1),mat("gunb",(60,60,70),0.3,0.7),0.12,parent=GUN); cyl(0.16,1.3,(0,0,-0.9),mat("gunbar",(200,205,215),0.2,1),parent=GUN)
for k in range(3): torus(0.2,0.05,(0,0,-0.5-k*0.3),mat("gring",(120,255,160),0.3,emit=20),parent=GUN)
sphere(0.2,(0,0,-1.6),mat("gtip",(150,255,180),0.3,emit=40),parent=GUN)
FOB=empty((0,0,-1.95),C['Alien'].sh[0]); rbox((0.35,0.15,0.55),(0,0,0),mat("fob",(20,20,24),0.3),0.08,parent=FOB); sphere(0.08,(0,-0.1,0.1),mat("fobl",(255,60,60),0.3,emit=20),parent=FOB)
SLIP=empty((0,0,-1.95),C['Nana'].sh[1]); rbox((0.6,0.3,1.3),(0,0,0.4),mat("slip",(255,150,200),0.8),0.14,parent=SLIP); sphere(0.24,(0,-0.2,0.7),mat("pom",(255,200,230),0.9),parent=SLIP)
SHOE=empty((0,0,0)); rbox((1.04,1.25,0.42),(0,0,0.1),mat("so(200, 160, 100)",(200,160,100),0.4),0.16,parent=SHOE); rbox((1.08,1.3,0.16),(0,0,-0.12),mat("sl(90, 60, 30)",(90,60,30),0.5),0.06,parent=SHOE)
STARS=empty((0,0,1.8),C['Pk'].neck)
for k in range(4): a=k*math.pi/2; rbox((0.25,0.25,0.25),(math.cos(a)*0.9,math.sin(a)*0.9,0),mat("star",(255,230,60),0.3,emit=25),0.05,rot=(0.5,0.5,a),parent=STARS)
BEAMS=[]
LZ=mat("laser",(80,255,120),0.3,emit=60); LZ2=mat("laser2",(255,60,90),0.3,emit=60)
for k in range(6): BEAMS.append(cyl(0.09,12,(0,0,-50),LZ if k%2 else LZ2,v=8))
# UFO extras
UFO.scale=(0.55,0.55,0.55)
LEG=mat("leg",(150,155,170),0.3,0.8)
for k in range(3):
    a=k*2*math.pi/3+0.5; cyl(0.25,3.0,(math.cos(a)*3.6,math.sin(a)*3.6,-1.6),LEG,rot=(math.sin(a)*0.25,-math.cos(a)*0.25,0),parent=UFO); cyl(0.7,0.2,(math.cos(a)*4.0,math.sin(a)*4.0,-2.95),LEG,parent=UFO)
RAMP=empty((-4.4,0,-0.5),UFO); rbox((4.6,2.6,0.2),(-2.3,0,0),mat("ramp",(170,175,190),0.3,0.8),0.06,parent=RAMP)
for k in range(5): rbox((0.12,2.5,0.06),(-0.6-k*0.85,0,0.12),mat("rstep",(80,255,140),0.3,emit=8),0.02,parent=RAMP)
DOORL=rbox((0.2,2.4,1.6),(-4.35,0,0.35),mat("doorlight",(200,255,220),0.3,emit=30),0.05,parent=UFO)
RIMB=bpy.data.materials.get(RIM.name)
# police car
PC=empty((200,-10,0)); PC.rotation_euler=(0,0,math.pi)
CMw=mat("pcw",(240,240,240),0.25,0.2,coat=1); CMb=mat("pcb",(20,20,26),0.25,0.2,coat=1)
rbox((6.6,2.9,1.3),(0,0,1.15),CMb,0.45,parent=PC); rbox((3.0,2.92,1.32),(0,0,1.15),CMw,0.4,parent=PC); rbox((3.6,2.7,1.15),(-0.2,0,2.3),CMw,0.4,parent=PC); rbox((3.4,2.75,0.85),(-0.2,0,2.35),mat("glass",(15,20,30),0.05,0.6),0.3,parent=PC)
for wx in (-2,2):
    for wy in (-1.45,1.45): cyl(0.6,0.5,(wx,wy,0.62),mat("tire",(20,20,22),0.8),rot=(math.pi/2,0,0),parent=PC); cyl(0.33,0.52,(wx,wy,0.62),mat("rim",(200,200,205),0.2,1),rot=(math.pi/2,0,0),parent=PC)
rbox((2.0,0.6,0.3),(-0.2,0,3.05),mat("lb",(25,25,25),0.4),0.1,parent=PC)
rbox((0.9,0.55,0.35),(-0.7,0,3.25),mat("lr",(255,30,30),0.2,emit=40),0.1,parent=PC); rbox((0.9,0.55,0.35),(0.3,0,3.25),mat("lbb",(40,90,255),0.2,emit=40),0.1,parent=PC)
for sy in (-1,1): plane((2.4,0.55),(0.2,1.47*sy,1.4),img_mat("sign_police.png",rough=0.4),rot=(math.pi/2,0,0 if sy<0 else math.pi),parent=PC)
for wy in (-0.9,0.9): rbox((0.12,0.7,0.35),(3.3,wy,1.35),mat("hl",(255,245,220),0.2,emit=8),0.06,parent=PC)
lr=bpy.data.lights.new("lr","POINT"); lr.color=(1,0.1,0.1); lr.shadow_soft_size=0.3; lro=bpy.data.objects.new("lr",lr); lro.parent=PC; lro.location=(-0.7,0,3.9); sc.collection.objects.link(lro)
lb=bpy.data.lights.new("lb","POINT"); lb.color=(0.15,0.3,1); lb.shadow_soft_size=0.3; lbo=bpy.data.objects.new("lb",lb); lbo.parent=PC; lbo.location=(0.3,0,3.9); sc.collection.objects.link(lbo)
# red car convertible bits + glass
CABIN=[ch for ch in REDCAR.children if ch.location.z>2.0]
# mega ship
MEGA=empty((0,-400,200))
HULL=mat("hull",(70,74,90),0.35,0.8,emit=0.5); HULL2=mat("hull2",(60,64,80),0.4,0.8,emit=0.4); RL=mat("redl",(255,40,40),0.3,emit=40); GL2=mat("mgl",(120,255,160),0.3,emit=30)
cyl(90,10,(0,0,0),HULL,parent=MEGA,v=96); cyl(95,3,(0,0,-4),HULL2,parent=MEGA,v=96); cyl(40,4,(0,0,-6.5),HULL2,parent=MEGA,v=64)
sphere(45,(0,0,6),mat("mdome",(90,200,170),0.1,emit=0.6),(1,1,0.35),parent=MEGA)
for k in range(48): a=k/48*2*math.pi; sphere(1.8,(math.cos(a)*93,math.sin(a)*93,-5),RL if k%2 else GL2,parent=MEGA)
for k in range(12): a=k/12*2*math.pi; rbox((18,3,1.2),(math.cos(a)*62,math.sin(a)*62,-5.8),HULL2,0.4,rot=(0,0,a),parent=MEGA); rbox((6,1.2,0.6),(math.cos(a)*62,math.sin(a)*62,-6.6),RL,0.2,rot=(0,0,a),parent=MEGA)
for k in range(24): a=k/24*2*math.pi; sphere(1.2,(math.cos(a)*30,math.sin(a)*30,-8.5),mat("ul",(255,120,80),0.3,emit=30),parent=MEGA)
cyl(18,0.5,(0,0,-8.8),mat("core",(255,60,40),0.3,emit=12),parent=MEGA)
CLOUD=mat("cloud",(90,80,100),0.95,emit=0.25)
for k in range(40): a=k/40*2*math.pi+random.uniform(-0.1,0.1); rr=random.uniform(92,108); sphere(random.uniform(9,15),(math.cos(a)*rr,math.sin(a)*rr,random.uniform(-6,4)),CLOUD,(1,1,0.5),parent=MEGA)
BOLTS=[]
LT=mat("bolt",(200,220,255),0.3,emit=80)
for k in range(5):
    a=k*1.3; x0=math.cos(a)*85; y0=math.sin(a)*85; b=empty((x0,y0,-6),MEGA); z=0; x=0; y=0
    for j in range(5):
        nx=x+random.uniform(-5,5); ny=y+random.uniform(-5,5); nz=z-random.uniform(8,12)
        p0=Vector((x,y,z)); p1=Vector((nx,ny,nz)); d=p1-p0; o=cyl(0.35,d.length,(p0+p1)/2,LT,parent=b,v=6); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); x,y,z=nx,ny,nz
    BOLTS.append(b)
# mom window on underside, facing down/north
MOMW=empty((0,60,-9),MEGA); MOMW.rotation_euler=(math.radians(180-35),0,0)
cyl(16,0.6,(0,0,-0.9),mat("momglass",(20,60,40),0.2,emit=1.5),parent=MOMW,v=64); torus(16,1.2,(0,0,0),HULL2,parent=MOMW)
mm=img_mat("mom_c.png",emit=1.2,alpha=True); mo_=img_mat("mom_o.png",emit=1.2,alpha=True)
MOMC=plane((28,28),(0,0,-0.4),mm,rot=(0,0,math.pi),parent=MOMW); MOMO=plane((28,28),(0,0,-0.45),mo_,rot=(0,0,math.pi),parent=MOMW)
for o in (MOMC,MOMO): o.rotation_euler=(0,0,math.pi)
red=bpy.data.lights.new("megared","SPOT"); red.energy=0; red.color=(1,0.25,0.15); red.spot_size=2.4; red.shadow_soft_size=8; redo=bpy.data.objects.new("megared",red); redo.location=(0,-10,60); sc.collection.objects.link(redo)
BGN=sc.world.node_tree.nodes["Background"]
# ---------------------------------------------------------------- helpers
def ez(x): x=max(0.0,min(1.0,x)); return x*x*(3-2*x)
def lp(a,b,k): return Vector(a).lerp(Vector(b),k)
def yaw_to(p,q): return math.atan2(q[0]-p[0],-(q[1]-p[1]))
def gz(y): return 0.18 if y>-2.0 else 0.0
M=Vector((0,-6.3,0))
ORDER=['JV','Dre','Tank','C1','C2','O1','O2','O3']
def fightpos(n,t):
    i=ORDER.index(n); a=i/8*2*math.pi+0.35+math.sin(t*1.3+i)*0.08; r=4.6+math.sin(t*3+i*2)*0.25
    p=(M.x+math.cos(a)*r,M.y+math.sin(a)*r); return p,yaw_to(p,M)
def talking(name,t):
    if name not in TALKER: return False
    for s,e in TALKW[TALKER[name]]:
        if s-0.03<=t<=e+0.05: return True
    return False
# --------------------------------------------------- per-character direction: returns pos(x,y), yaw, pose, face, extra
BEEF={'JV':(2.5,-0.8),'Dre':(-0.3,-0.4),'Tank':(4.8,-0.9),'C1':(-2.8,0.4),'C2':(7.2,0.3),'O1':(4.0,-10.2),'O2':(6.8,-10.6),'O3':(-3.0,-10.8)}
CURB={'JV':(0.8,1.4),'Dre':(-2.2,1.6),'Tank':(3.6,1.0),'C1':(-4.8,1.6),'C2':(6.0,1.5),'O1':(-6.0,-8.5),'O2':(-8.5,-9.6),'O3':(-3.8,-10.3)}
FRONT={'O1':(2.6,-2.8),'O2':(5.2,-2.7),'O3':(-4.4,-2.9)}
AL=(-0.4,-5.6)
UFOX=lambda t: 4.0+7.5*ez((t-32.2)/0.9)
def direct(n,t):
    pose='idle'; face=None; lean=0; neck=(0,0); extra={}
    if n in BEEF and n not in ('O1','O2','O3'):
        p=BEEF[n]; y=0.0
        if n=='Dre' and 18.5<=t<20.0: p=(3.6,0.9); lean=0
        if n=='Tank' and t>=33.28:
            if t<34.96: k=(t-33.28)/1.68; p=tuple(lp(BEEF['Tank'],(0.9,-3.4),k)[:2]); pose='walk'; y=yaw_to(BEEF['Tank'],(0.9,-3.4))
            elif t<42.5: p=(0.9,-3.4); y=yaw_to(p,AL)
            else: p=(3.4,-0.4)
        if t<9.83: pass
        elif t<13.2: pose='point' if n in('JV','Dre','C1') else 'bat' if n=='C2' else 'idle'
        elif t<14.64: neck=(-0.45,0)
        if 25.84<=t<31.12: y=yaw_to(p,(-4.2,-1.8)) if t>=27.5 else y; pose='point' if 27.5<=t<29.12 else pose
        if 43.4<=t<47.76: pose='bat'
    elif n in ('O1','O2','O3'):
        p=BEEF[n]; y=math.pi
        if t<13.2: pose='point'
        elif t<14.64: neck=(-0.45,0)
        if 25.84<=t<29.12: y=yaw_to(p,(-5.0,-1.6)); pose='point' if t<27.5 else 'idle'
        if t>=43.4:
            k=ez((t-43.4)/1.6); p=tuple(lp(BEEF[n],FRONT[n],k)[:2])
            if t<45.0: pose='walk'; y=yaw_to(BEEF[n],FRONT[n])
            else: y=0.0; pose='bat' if n!='O1' else 'idle'
    if n=='Nana':
        p=(-7.0,2.2); y=0.0; face='face_nana.png'
        if t>=25.84:
            k=(t-25.84)/(29.12-25.84); p=tuple(lp((-7.0,2.2),(-4.2,-1.8),ez(k))[:2]); face='nana_angry.png'
            if t<29.12: pose='walk'; y=yaw_to((-7,2.2),(-4.2,-1.8))
            else: y=yaw_to(p,AL); pose='point' if t<31.12 else 'idle'
        if 46.0<=t<51.34: p=(-7.5,-0.6); y=yaw_to(p,M); face='nana_angry.png'; pose='cheer'
        if 51.34<=t<62.66: p=(7.6,-5.5) if t<56.14 else (-7.5,-0.6); y=math.pi/2 if t<56.14 else yaw_to(p,M); face='nana_angry.png'; pose='slipper' if t>=52.3 and t<56.14 else 'cheer'
        if t>=62.66: p=(-0.6,2.8); y=0.0; face='nana_smirk.png'; pose='wave' if 68.28<=t<70.32 else 'idle'
        if t>=71.34: face='nana_angry.png'
        if t>=82.78: pose='slipper_up' if t>=84.1 else 'idle'
        extra['slip']=(52.3<=t<56.14) or (68.28<=t<70.32) or t>=84.1
        extra['footoff']=[t>=52.3, t>=84.1]
        return p,y,pose,face,lean,neck,extra
    if n in ORDER:
        if 47.76<=t<62.66 and not (n=='Dre' and 56.14<=t<57.4):
            p,y=fightpos(n,t); pose='swing'
        if n=='Dre' and 56.14<=t<57.4: p,yy=fightpos(n,56.14); y=math.pi/2+0.25; pose='throw'
        if t>=62.66: p=CURB[n]; y=0.0 if n not in('O1','O2','O3') else yaw_to(CURB[n],(0,-2)); pose='bat' if n in('C1','C2') else 'cross' if n in('O1','O2','O3') else 'idle'
        if n in('O1','O2','O3') and t>=76.12: k=t-76.12; p=(CURB[n][0]-k*9,CURB[n][1]); y=math.pi/2; pose='run'
        if n=='Dre' and t>=81.0: pose='car'
    # faces
    if n=='JV':
        face='face_jv.png'
        if 13.2<=t<14.64 or 71.34<=t<76: face='jv_shock.png'
        if 18.5<=t<20.0 or 24.76<=t<26 or 39.26<=t<40.7 or 70.32<=t<71.34: face='jv_dead.png'
        if 47.76<=t<62.66: face='jv_angry.png'
    if n=='Dre':
        face='face_dre_nah.png'
        if 14.64<=t<17.24 or 78.78<=t<81: face='dre_cocky.png'; neck=(-0.35,0) if t<17 else neck
        if 17.24<=t<20.92 or 71.34<=t<78.78: face='dre_scared.png'
        if 47.76<=t<62.66: face='face_dre_nah.png'
    if n=='Tank':
        face='face_tank_ann.png'
        if 13.2<=t<14.64 or 71.34<=t<77: face='tank_shock.png'
        if 34.96<=t<39.26: face='tank_smug.png'
    if n=='O1':
        face='o1_angry.png'
        if 13.2<=t<14.64 or 71.34<=t<77: face='o1_shock.png'
    return p,y,pose,face,lean,neck,extra
def direct_alien(n,t):
    face='al_calm.png'; pose='idle'; neck=(0,0); lean=0; extra={}
    if n=='Alien':
        if t<20.92: p=(1.6,-5.6); z=-50; y=-math.pi/2
        elif t<22.6:
            k=ez((t-20.92)/1.68); p=tuple(lp((1.4,-5.6),AL,k)[:2]); z=1.35*(1-k); y=-math.pi/2+(math.pi/2+math.pi)*ez((t-22.0)/0.6)*0 ; pose='walk'; y=-math.pi/2
        else: p=AL; z=0; y=math.pi
        if 22.6<=t<24.76: y=math.pi; face='al_calm.png'
        if 31.12<=t<33.28: neck=(0,-1.0) if t<32.0 else (0,-0.6); pose='fob' if 31.9<=t<33.0 else 'idle'
        if 33.28<=t<40.72: y=yaw_to(AL,(0.9,-3.4)) if t>=34.0 else math.pi; face='al_shock.png' if t>=37.4 else 'al_calm.png'
        if 40.72<=t<42.14: y=math.pi; face='al_side.png'; lean=0.12; neck=(-0.1,0.25)
        if t>=42.14: face='al_angry.png'; pose='gun'; y=math.pi
        if 47.76<=t<62.66: p=(M.x,M.y); y=t*2.2; pose='gun'
        if t>=62.66: p=(0.0,-1.9); y=0.0; face='al_sad.png'; pose='sit'
        if 65.12<=t<70.32: pose='sitphone'
        if t>=71.34: face='al_shock.png' if t<74.7 else 'al_sad.png'
        if t>=74.74: face='al_sad.png'
        return p,y,pose,face,lean,neck,extra,z
    # small aliens
    tgt={'A2':(-2.2,-9.0),'A3':(1.6,-9.2)}[n]
    if t<45.4: return (0,0),0,'idle',face,0,neck,extra,-60
    if t<47.0: k=ez((t-45.4)/1.6); p=tuple(lp((6.0,-6.0),tgt,k)[:2]); return p,yaw_to((6,-6),tgt),'walk','al_angry.png',0,neck,extra,0
    if t<47.76: return tgt,math.pi,'idle','al_angry.png',0,neck,extra,0
    if t<62.66:
        off=Vector((1.9,1.3)) if n=='A2' else Vector((-1.9,-1.1)); p=(M.x+off.x,M.y+off.y); return p,t*-3+(1 if n=='A2' else 0),'swing','al_shock.png',0,neck,extra,0
    p=(-3.0,-1.9) if n=='A2' else (2.8,-1.9)
    return p,0.0,'sit','al_sad.png',0,(0,0.3 if n=='A2' else -0.3),extra,0
def direct_pk(t):
    face='pk_nerv.png'; pose='idle'; neck=(0,0)
    if t<58.3: return (0,0),0,'idle',face,0,neck,{},-80
    if t<59.56: return (16.2,-7.4),-math.pi/2,'idle','pk_nerv.png' if t<58.95 else 'pk_dizzy.png',0,neck,{'stars':t>=58.95},0
    if t<77.42: return (24.2,-10.0),-math.pi/2,'crouch','pk_nerv.png',0,neck,{},0
    k=t-77.42; return (24.2+k*9,-9.0),math.pi/2+math.pi,'run','pk_nerv.png',0,neck,{},0
# ---------------------------------------------------------------- pose application
def apply(c,p,y,pose,face,lean,neck,t,z=None,phase=0.0):
    s=c.s; r=c.root
    if z is None: z=gz(p[1])
    hips=[0,0]; sh=[(-0.05,-0.08,0),(-0.05,0.08,0)]; br=math.sin(t*2.3+phase)*0.03; bob=0
    if pose=='walk' or pose=='run':
        f=7.5 if pose=='walk' else 12; amp=0.55 if pose=='walk' else 0.95; ph=t*f+phase
        hips=[math.sin(ph)*amp,-math.sin(ph)*amp]; sh=[(-math.sin(ph)*amp*0.8,-0.08,0),(math.sin(ph)*amp*0.8,0.08,0)]; bob=abs(math.sin(ph))*0.12*s
        if pose=='run': lean=0.18
    elif pose=='point': sh=[(-0.1,-0.08,0),(-1.5+math.sin(t*9+phase)*0.12,0,0.1)]
    elif pose=='bat': sh=[(-0.15,-0.1,0),(-2.6,0.12,0)]
    elif pose=='swing': w=math.sin(t*9+phase); sh=[(-1.2+w*0.9,-0.2,0),(-2.4-w*0.9,0.2,0.3)]; hips=[math.sin(t*9+phase)*0.25,-math.sin(t*9+phase)*0.25]; lean=0.1
    elif pose=='throw':
        k=(t-56.14)/1.26; a=-3.0 if k<0.62 else -3.0+ (k-0.62)/0.38*2.2; sh=[(-0.4,-0.1,0),(min(a,-0.8),0,0)]; hips=[0.0,-0.35 if k<0.5 else 0.0]
    elif pose=='slipper' or pose=='slipper_up':
        w=math.sin(t*14) if pose=='slipper' else 0.0; sh=[(-0.3,-0.1,0),(-2.7+w*0.8,0,0)] if pose=='slipper' else [(-0.1,-0.08,0),(-2.9,0,0.15)]
    elif pose=='cheer': sh=[(-2.8+math.sin(t*8)*0.2,-0.15,0),(-2.8-math.sin(t*8)*0.2,0.15,0)]
    elif pose=='wave': sh=[(-0.1,-0.08,0),(-2.8,0,0.3+math.sin(t*10)*0.4)]
    elif pose=='cross': sh=[(-1.25,0,-0.95),(-1.25,0,0.95)]
    elif pose=='gun': sh=[(-0.1,-0.1,0),(-1.5,0,0.05)]
    elif pose=='fob': sh=[(-1.45,0,0),(-0.05,0.08,0)]
    elif pose in('sit','sitphone','car'): hips=[-1.55,-1.55]; sh=[(-0.5,-0.1,0),(-0.5,0.1,0)]
    if pose=='sitphone': sh=[(-0.5,-0.1,0),(-2.75,0,0.55)]
    if pose=='crouch': hips=[-1.2,-1.2]; sh=[(-1.0,-0.1,0),(-1.0,0.1,0)]
    zz=z+bob+br*0.2*s
    if pose in('sit','sitphone'): zz=0.52-2.05*s
    if pose=='crouch': zz=-0.9
    r.location=(p[0],p[1],zz); r.rotation_euler=(lean*0.6,0,y)
    c.hips[0].rotation_euler=(hips[0],-0.04,0); c.hips[1].rotation_euler=(hips[1],0.04,0)
    c.sh[0].rotation_euler=sh[0]; c.sh[1].rotation_euler=sh[1]
    c.neck.rotation_euler=(neck[0]-0.03+br,0,neck[1]+math.sin(t*0.9+phase)*0.06)
    if face:
        f=face
        if talking(c.name if c.name!='Pk' else 'Pk',t):
            fi=min(len(ENV)-1,int(t*30));
            if ENV[fi]>0.12 and f in TALKF and TALKF[f] in c.faces: f=TALKF[f]
        if f in c.faces: setface(c,f)
# ---------------------------------------------------------------- cameras
def V3(*a): return Vector(a)
def head(n,dz=0.0):
    c=C[n]; return c.root.location+Vector((0,0,4.7*c.s+0.1+dz))
SH=[]
def S(t0,t1,pa,pb,ta,tb,lens,fs=2.4,shake=0.0): SH.append((t0,t1,pa,pb,ta,tb,lens,fs,shake))
S(9.80,11.25,V3(3.7,-6.2,2.3),V3(3.3,-4.8,2.7),'JV','JV',30,2.0)
S(11.25,13.2,V3(-15,-9.8,3.8),V3(-13,-9.0,4.0),V3(3,-5.5,3.0),V3(3,-5.5,3.3),24,6)
S(13.2,14.64,V3(15,-15,9),V3(14,-14,8.5),V3(4,-5.5,6.0),V3(4,-5.5,2.5),22,8)
S(14.64,17.24,V3(0.9,-6.4,4.5),V3(0.6,-5.6,4.7),'Dre','Dre',32,2.2)
S(17.24,18.5,V3(0.3,-5.0,4.9),V3(0.2,-4.6,4.9),'Dre','Dre',32,2.2,0.06)
S(18.5,20.0,V3(2.6,-6.6,3.8),V3(2.6,-5.6,4.0),V3(2.8,-0.4,4.4),V3(2.8,-0.4,4.5),30,3)
S(20.0,20.92,V3(-5.5,-10,2.0),V3(-5,-9.4,2.2),V3(1.6,-5.6,1.5),V3(1.6,-5.6,1.7),30,4)
S(20.92,22.96,V3(-6.5,-7.2,0.7),V3(-5.6,-6.9,0.9),'Alien','Alien',22,4)
S(22.96,24.76,V3(-0.1,-0.8,6.3),V3(-0.25,-1.5,6.2),'Alien','Alien',30,2.4)
S(24.76,25.84,V3(9,5,9.5),V3(8.4,4.4,9.0),V3(1,-5,2.5),V3(1,-5,2.5),22,8)
S(25.84,27.5,V3(8.5,-17,8.0),V3(7.5,-16,7.6),V3(-4,-1,4.0),V3(-4,-1,4.0),24,6)
S(27.5,29.12,V3(14,-3.2,7.8),V3(13,-3.4,7.4),V3(-3,-0.6,3.6),V3(-3,-0.6,3.6),24,7)
S(29.12,31.12,V3(-2.3,-4.9,4.8),V3(-2.6,-4.5,4.8),'Nana','Nana',35,2.2)
S(31.12,33.28,V3(-9,5,7),V3(-8,4.5,6.6),V3(5,-5.5,2.2),V3(7,-5.5,2.2),24,8)
S(33.28,34.96,V3(5.8,-7.8,2.6),V3(5.2,-7.4,2.6),'Tank','Tank',28,3)
S(34.96,36.22,V3(-5.6,-3.0,1.2),V3(-5.3,-3.2,1.3),V3(0.0,-4.6,4.2),V3(0.0,-4.6,4.4),20,5)
S(36.22,37.4,V3(1.9,-7.6,4.6),V3(1.8,-7.2,4.5),'Tank','Tank',30,2.4)
S(37.4,39.26,V3(2.3,-1.6,3.9),V3(2.2,-1.8,4.0),'Alien','Alien',28,2.6)
S(39.26,40.72,V3(1,7,7.5),V3(1,6,7.2),V3(0,-4,3),V3(0,-4,3),24,8)
S(40.72,42.14,V3(2.6,-0.2,5.8),V3(2.4,-0.6,5.8),'Alien','Alien',28,2.4)
S(42.14,43.4,V3(3.4,-1.2,5.0),V3(3.1,-1.6,5.0),'GUN','Alien',28,2.8)
S(43.4,46.56,V3(-6.5,-12,6.0),V3(-5.8,-11.2,6.0),V3(1,-2,4.0),V3(1,-2,4.0),24,5)
S(46.56,47.76,V3(3.4,-6.6,4.9),V3(3.2,-6.2,4.9),'O1','O1',38,2.2)
S(47.76,49.08,V3(-11,-14,4.8),V3(-10,-13,4.6),V3(0,-6,3),V3(0,-6,3),22,6,0.18)
S(49.08,51.34,'OVER','OVER',V3(0,-6.3,1),V3(0,-6.3,1),24,8,0.05)
S(51.34,54.0,V3(8.2,-0.9,4.6),V3(8.4,-1.4,4.4),V3(9.2,-5.5,3.4),V3(9.2,-5.5,3.4),26,4)
S(54.0,56.14,V3(1.0,0.0,4.0),V3(1.6,-0.4,4.0),V3(11.5,-5.5,2.0),V3(11.5,-5.5,2.0),24,6,0.05)
S(56.14,57.2,V3(6.4,-3.6,4.6),V3(6.0,-3.4,4.6),'Dre','Dre',28,2.6)
S(57.2,58.95,'SHOE','SHOE','SHOE','SHOE',26,4)
S(58.95,59.56,V3(12.6,-4.8,4.8),V3(13.0,-5.2,4.8),'Pk','Pk',32,2.6,0.08)
S(59.56,60.7,V3(12.8,-11.4,3.8),V3(13.2,-11.2,3.8),V3(24.2,-10,3.4),V3(24.2,-10,3.4),35,4)
S(60.7,62.66,V3(-10,-13,5),V3(-8,-12,4.6),V3(0,-6,3),V3(0,-6,3),22,6,0.18)
S(62.66,65.12,V3(0.5,-12.5,3.0),V3(0.5,-11,3.0),V3(0.5,-1.5,2.8),V3(0.5,-1.5,2.8),24,6)
S(65.12,66.66,V3(0.8,-6.3,3.6),V3(0.6,-5.8,3.7),'Alien','Alien',35,2.4)
S(66.66,68.28,V3(0.4,-5.2,3.8),V3(0.3,-4.9,3.9),'Alien','Alien',35,2.4)
S(68.28,70.32,V3(2.4,-7.2,3.4),V3(2.2,-6.8,3.5),V3(-0.6,2.8,4.6),V3(-0.6,2.8,4.6),30,4)
S(70.32,71.34,V3(0.95,-2.6,4.8),V3(0.9,-2.2,4.8),'JV','JV',35,2.2)
S(71.34,72.66,V3(-4,-15,1.4),V3(-4,-14,1.6),V3(0,-2,9),V3(0,-2,12),20,10)
S(72.66,74.74,V3(0,0,1.6),V3(0,-1,1.8),V3(0,-30,60),V3(0,-25,62),18,12,0.03)
S(74.74,76.12,V3(0,-3,2.0),V3(0,-3.5,2.2),'MOM','MOM',55,16,0.04)
S(76.12,77.42,V3(-27,-4,1.6),V3(-28,-4.2,1.7),'OPPS','OPPS',24,5)
S(77.42,78.78,V3(41,-4.5,2.2),V3(42,-4.4,2.3),'Pk','Pk',26,5)
S(78.78,81.0,V3(-2.1,-3.0,4.8),V3(-2.15,-2.4,4.85),'Dre','Dre',30,2.2)
S(81.0,82.78,V3(-4,-15,2.2),V3(-3,-15,2.4),'CAR','CAR',24,5)
S(82.78,85.1,V3(-0.5,-1.4,4.8),V3(-0.55,-0.4,4.85),'Nana','Nana',35,2.2)
def resolve(x,t,k):
    if isinstance(x,Vector): return x
    if x in C: return head(x)
    if x=='GUN': return GUN.matrix_world.translation.copy()
    if x=='SHOE': return SHOE.location.copy()
    if x=='MOM': return MOMW.matrix_world.translation.copy()
    if x=='OPPS': return C['O1'].root.location+Vector((0,0,3.5))
    if x=='CAR': return REDCAR.location+Vector((0,0,2.0))
CAMO=bpy.data.cameras.new("cam"); CAMO.dof.use_dof=True; CAMO.sensor_fit='VERTICAL'
cam=bpy.data.objects.new("cam",CAMO); sc.collection.objects.link(cam); sc.camera=cam
def camera(t):
    for s in SH:
        if s[0]<=t<s[1]: break
    t0,t1,pa,pb,ta,tb,lens,fs,shake=s; k=ez((t-t0)/(t1-t0))
    tg=resolve(ta,t,k).lerp(resolve(tb,t,k),k)
    if pa=='TT1': tp=C['Tank'].root.location; pos=tp+Vector((4.2,-2.6,1.7))
    elif pa=='OVER': a=(t-49.08)*0.5; pos=Vector((math.cos(a)*7,-6.3+math.sin(a)*7,17))
    elif pa=='SHOE': pos=SHOE.location+Vector((-2.6,-4.2,1.3))
    else: pos=pa.lerp(pb,k)
    if shake: pos=pos+Vector((math.sin(t*37)*shake,math.cos(t*29)*shake,math.sin(t*41)*shake*0.6))
    cam.location=pos; d=tg-pos; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); CAMO.lens=lens; CAMO.dof.aperture_fstop=fs; CAMO.dof.focus_distance=max(0.5,d.length)
# ---------------------------------------------------------------- frame driver
def frame(t):
    fi=int(round(t*30))
    # UFO
    if t<13.2: u=Vector((-3+math.sin(t)*1.5,26,22+math.sin(t*2)*0.6))
    elif t<14.45: k=ez((t-13.2)/1.25); u=Vector((-3,26,22)).lerp(Vector((4,-5.5,1.62)),k)
    else: u=Vector((UFOX(t),-5.5,1.62))
    UFO.location=u; UFO.rotation_euler=(0,0,(t*0.8 if t<14.45 else 0.0))
    beam.hide_render=not (12.6<=t<14.6); ulo.data.energy=9000 if t<14.6 else 1500
    op=ez((t-20.05)/0.7); RAMP.rotation_euler=(0,0.25-0.87*op,0); setvis(RAMP,t>=20.05); DOORL.hide_render=t<20.1
    alarm=53.86<=t<56.14 or (31.9<=t<32.3)
    bsdf=RIM.node_tree.nodes["Principled BSDF"]
    if alarm: bsdf.inputs["Emission Color"].default_value=(1,0.1,0.05,1) if int(t*8)%2 else (1,0.8,0.1,1)
    else: bsdf.inputs["Emission Color"].default_value=(0.19,1,0.36,1)
    # cast
    ph=0
    for n,c in C.items():
        ph+=1.3
        if n in('Alien','A2','A3'):
            p,y,pose,face,lean,neck,ex,z=direct_alien(n,t); apply(c,p,y,pose,face,lean,neck,t,z,ph)
            for b in c.band: b.hide_render=t<62.66
            continue
        if n=='Pk':
            p,y,pose,face,lean,neck,ex,z=direct_pk(t); apply(c,p,y,pose,face,lean,neck,t,z,ph); setvis(STARS,ex.get('stars',False)); STARS.rotation_euler=(0,0,t*8); continue
        p,y,pose,face,lean,neck,ex=direct(n,t)
        if n=='Dre' and pose=='car':
            cp=REDCAR.location; apply(c,(cp.x-0.3,cp.y),math.pi/2,'car',face,0,(0,0),t,0,ph); c.root.location.z=-0.45;
        else: apply(c,p,y,pose,face,lean,neck,t,None,ph)
        if n=='Nana':
            setvis(SLIP,ex['slip'])
            for i in (0,1):
                for o in c.feet[i]: o.hide_render=ex['footoff'][i]
    # props
    setvis(APHONE,65.4<=t<70.32); setvis(GUN,42.3<=t<62.66); setvis(FOB,31.6<=t<33.28)
    shoeoff=t>=56.6
    for o in C['Dre'].feet[1]: o.hide_render=shoeoff
    setvis(DREBAT,not(56.14<=t<57.4) and t<81.0)
    if 57.0<=t<58.95:
        k=(t-57.0)/1.95; a=C['Dre'].root.location+Vector((0.6,0,4.6)); b=head('Pk',-0.2)
        if t<58.3: b=Vector((16.2,-7.4,4.6))
        pos=a.lerp(b,k); pos.z+=math.sin(k*math.pi)*3.0; SHOE.location=pos; SHOE.rotation_euler=(t*14,t*9,0); setvis(SHOE,True)
    else: SHOE.location=(0,0,-60); setvis(SHOE,False)
    # lasers
    fighting=47.76<=t<62.66
    rnd=random.Random(fi)
    for i,bm_ in enumerate(BEAMS):
        on=fighting and rnd.random()<0.55
        if on:
            a=rnd.uniform(0,2*math.pi); el=rnd.uniform(-0.05,0.35); src=Vector((M.x,M.y,3.5))
            d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); bm_.location=src+d*7; bm_.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        else: bm_.location=(0,0,-50)
    # police
    if t<57.4: PC.location=(200,-10,0)
    else: k=ez((t-57.4)/0.9); PC.location=(45-(45-19.5)*k,-10.0,0)
    on=int(t*6)%2==0; lr.energy=2500 if on else 200; lb.energy=200 if on else 2500
    # red car / Dre escape
    if t<81.0: REDCAR.location=(-11,-4.8,0)
    else: k=t-81.0; REDCAR.location=(-11+7*k*k, -4.8-2.6*ez(k/0.8),0)
    for o in CABIN: o.hide_render=t>=81.0
    # mega ship + darkness
    dk=ez((t-71.2)/1.3)
    MEGA.location=Vector((0,-400,200)).lerp(Vector((0,-35,72)),ez((t-71.0)/1.6)); MEGA.rotation_euler=(0,0,0)
    BGN.inputs[1].default_value=1.0-0.75*dk; moon.energy=0.35*(1-0.8*dk); red.energy=dk*400000
    for i,b in enumerate(BOLTS): setvis(b, dk>0.5 and (int(t*10)+i*3)%7==0)
    talkm=False
    for s_,e_ in TALKW['Mom']:
        if s_<=t<=e_ and ENV[min(len(ENV)-1,int(t*30))]>0.12: talkm=True
    MOMC.hide_render=talkm; MOMO.hide_render=not talkm
    camera(t)
def handler(scene,depsgraph=None):
    frame((scene.frame_current-1)/30.0)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler)
