# ---- Brook Streets 10s v2: proper scale, alive cast, rich street. Runs after set_part.py + ep1_main.py
SF=1.8
SETROOT=empty((0,0,0)); SETROOT.scale=(SF,SF,SF)
for o in SETOBJS:
    if o.parent is None and o is not UFO and o.type!='CAMERA' and not (o.type=='LIGHT' and o.data.type=='SUN'):
        o.parent=SETROOT
    if o.type=='LIGHT' and o.data.type!='SUN': o.data.energy*=SF*SF
REDCAR.scale=(1,1,1)
# hide unused ep1 bits
for n in ('O1','O2','O3','Alien','A2','A3'): C[n].root.location=(0,0,-300)
setvis(MEGA,False); MEGA.location=(0,0,-900)
for o in UFO.children_recursive:
    if o.data and hasattr(o.data,'materials') and o.data.materials and o.data.materials[0].name.startswith(('leg','ramp','rstep','doorlight')): o.hide_render=True
setvis(RAMP,False); DOORL.hide_render=True
for b in BEAMS: b.location=(0,0,-50)
PC.scale=(SF,SF,SF)
TG=mat("tglass",(40,50,70),0.05,0.3); TG.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.28
for o in PC.children:
    if o.data and hasattr(o.data,'materials') and o.data.materials and o.data.materials[0].name.startswith('glass'): o.data.materials[0]=TG
GZ=0.175*SF
for o_ in (SLIP,APHONE,GUN,FOB,SHOE,STARS): setvis(o_,False)
def addface(c,n):
    m=img_mat(n,alpha=True); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.35
    p=plane((1.15,1.15),(0,0,0),m,parent=c.neck); p.location=c.face.location.copy(); p.location.y-=0.004; c.faces[n]=p; p.hide_render=True
addface(C['Pk'],'pk_focus.png')
# ---- tank phone (two screens)
TPH=empty((0,0,-2.0),C['Tank'].sh[1]); TPH.rotation_euler=(1.25,0,0)
rbox((0.62,0.08,1.2),(0,0,0.35),mat("phone",(15,15,18),0.2),0.08,parent=TPH)
SCA=plane((0.54,1.08),(0,-0.05,0.35),img_mat("phone_call.png",emit=3),parent=TPH); SCB=plane((0.54,1.08),(0,-0.052,0.35),img_mat("phone_dec.png",emit=3),parent=TPH)
# ---- NPCs
C['N1']=mk("N1",(0,0,0),(200,150,110),(60,170,90),(40,40,46),(250,250,250),(40,160,80),["npc_a.png"],1,lambda c: (rbox((1.4,1.3,0.3),(0,0.1,1.0),mat("cap",(40,160,80),0.5),0.1,parent=c.neck),rbox((1.4,0.7,0.1),(0,-0.8,0.9),mat("cap",(40,160,80),0.5),0.04,parent=c.neck)))
C['N2']=mk("N2",(0,0,0),(90,60,45),(240,170,60),(70,60,120),(240,240,240),(200,200,200),["npc_b.png"],1,lambda c: [sphere(0.5,(sx,0.1,1.05),mat("puffs",(25,20,20),0.9),parent=c.neck) for sx in (-0.45,0.45)])
C['N3']=mk("N3",(0,0,0),(160,110,80),(90,140,230),(40,40,46),(250,90,90),(250,250,250),["npc_c.png"],0.7,lambda c: None)
# dog
DOG=empty((0,0,0)); DM=mat("dog",(150,100,60),0.8); DW=mat("dogw",(240,235,225),0.8)
rbox((1.0,2.2,1.0),(0,0,1.4),DM,0.3,parent=DOG); DH=empty((0,-1.3,1.9),DOG); rbox((1.0,1.0,0.95),(0,-0.2,0.1),DM,0.3,parent=DH); rbox((0.6,0.6,0.45),(0,-0.85,-0.05),DW,0.15,parent=DH)
sphere(0.12,(0,-1.18,0.08),mat("nose",(15,15,15),0.3),parent=DH)
for sx in (-0.25,0.25): sphere(0.1,(sx,-0.72,0.3),mat("deye",(15,15,15),0.2),parent=DH); rbox((0.25,0.12,0.6),(sx*1.8,0.0,0.3),mat("ear",(100,60,35),0.8),0.08,rot=(0,sx*0.6,0),parent=DH)
DLEGS=[]
for lx,ly in ((-0.32,-0.8),(0.32,-0.8),(-0.32,0.8),(0.32,0.8)):
    e=empty((lx,ly,1.0),DOG); rbox((0.32,0.32,1.0),(0,0,-0.5),DM,0.1,parent=e); DLEGS.append(e)
DT=empty((0,1.1,1.7),DOG); rbox((0.18,0.18,0.9),(0,0,0.4),DM,0.08,parent=DT)
LEASH=cyl(0.03,1,(0,0,0),mat("leash",(220,40,40),0.5),v=6)
# moving cars
CAR1=car(0,0,0,(40,140,200),2); CAR1.scale=(SF,SF,SF)
CAR2=car(0,0,0,(240,200,60),1); CAR2.scale=(SF,SF,SF)
# ---- mugshot room
MX=400.0
RM=empty((MX,0,0))
rbox((60,40,0.4),(0,-10,-0.2),mat("mfloor",(80,84,92),0.6),0,parent=RM)
for k in range(15): rbox((60,0.05,0.02),(0,-28+k*2.4,0.01),mat("tile",(60,62,70),0.6),0,parent=RM)
rbox((60,0.6,18),(0,4.3,9),mat("mwall",(214,218,226),0.6),0,parent=RM)
for sx in (-30,30): rbox((0.6,40,18),(sx,-10,9),mat("swall",(170,178,196),0.6),0,parent=RM)
rbox((60,40,0.4),(0,-10,18),mat("ceil",(230,232,236),0.7),0,parent=RM)
for x in (-12,0,12,24):
    for y in (-14,-4): rbox((6,1.6,0.2),(x,y,17.7),mat("fluo",(240,248,255),0.3,emit=12),0.05,parent=RM)
HT=img_mat("height.png",rough=0.6)
for x in (0,12): plane((11,9.2),(x,3.98,4.6),HT,parent=RM)
plane((14,1.4),(4,3.95,11.2),img_mat("sign_pd.png",rough=0.5),parent=RM)
plane((2.4,3.3),(-8,3.95,6.2),img_mat("wanted1.png",rough=0.7),parent=RM); plane((2.4,3.3),(-11,3.95,6.6),img_mat("wanted2.png",rough=0.7),parent=RM)
rbox((5,2.6,3.0),(-14,-6,1.5),mat("desk",(120,80,50),0.5),0.1,parent=RM); rbox((2.2,0.3,1.6),(-14,-6,4.0),mat("mon",(20,20,24),0.3),0.08,parent=RM); rbox((2.0,0.05,1.4),(-14,-6.17,4.0),mat("scr",(80,160,255),0.3,emit=4),0.02,parent=RM)
for k in range(3): rbox((2.0,1.8,1.6),(-24,0,0.8+k*1.65),mat("cab",(120,130,140),0.4,0.5),0.08,parent=RM)
rbox((1.0,1.0,1.2),(-20,2.5,0.6),mat("plantpot",(170,90,60),0.6),0.1,parent=RM)
for k in range(6): sphere(0.6,(-20+math.cos(k)*0.4,2.5+math.sin(k)*0.4,1.6+k*0.25),mat("plant",(60,140,70),0.8),parent=RM)
# tripod camera
TRI=empty((MX+1.5,-5.8,0))
for a in (0,2.1,4.2): o=cyl(0.06,4.6,(math.cos(a)*0.5,math.sin(a)*0.5,2.2),mat("tri",(30,30,34),0.4,0.5),rot=(math.sin(a)*0.11,-math.cos(a)*0.11,0),parent=TRI)
rbox((1.4,1.1,1.0),(0,0,4.8),mat("cambody",(25,25,28),0.3),0.12,parent=TRI); cyl(0.38,0.8,(0,-0.8,4.8),mat("lens",(40,40,44),0.2,0.6),rot=(math.pi/2,0,0),parent=TRI)
FLB=rbox((0.9,0.4,0.6),(0,-0.2,5.6),mat("flashbox",(240,240,240),0.3),0.08,parent=TRI)
FLM=mat("flashe",(255,255,255),0.2,emit=0.0); FLP=rbox((0.8,0.05,0.5),(0,-0.42,5.6),FLM,0.03,parent=TRI)
TRI.rotation_euler=(0,0,yaw_to((MX+1.5,-5.8),(MX+0.2,1.2)))
fl=bpy.data.lights.new("flash","POINT"); fl.shadow_soft_size=1.0; fl.energy=0; flo=bpy.data.objects.new("flash",fl); flo.location=(MX+3.5,-5.5,5.6); sc.collection.objects.link(flo)
for x,e in ((MX,2600),(MX+12,1800)):
    L=bpy.data.lights.new("rk","AREA"); L.energy=e; L.size=9; L.color=(0.95,0.97,1); o=bpy.data.objects.new("rk",L); o.location=(x,-6,15); o.rotation_euler=(math.radians(25),0,0); sc.collection.objects.link(o)
# grandmas
def granny_x(c):
    n=c.neck; hair=mat("white",(240,240,242),0.8)
    rbox((1.38,1.28,0.42),(0,0.04,1.13),hair,0.18,parent=n)
    for k in range(5): cyl(0.16,0.5,(-0.5+k*0.25,-0.1+(k%2)*0.3,1.4),mat("roller",(255,140,190),0.4),rot=(0,math.pi/2,0),parent=n)
    gl=mat("glasses2",(200,120,60),0.3,0.4)
    for sx in (-0.3,0.3): torus(0.19,0.025,(sx,-0.66,0.59),gl,rot=(math.pi/2,0,0),parent=n)
    rbox((2.1,1.1,1.3),(0,0,1.35),mat("skirt2",(70,110,160),0.8),0.2,parent=c.root)
    rbox((2.06,1.06,0.6),(0,0,3.2),mat("apron",(250,240,250),0.7),0.1,parent=c.root)
C['Gran']=mk("Gran",(0,0,0),(225,180,150),(150,200,160),(70,110,160),(240,240,240),(200,200,200),["face_granny.png"],0.95,granny_x)
BN=plane((1.9,1.07),(0,-1.75,2.4),img_mat("board_nana.png",rough=0.6),parent=C['Nana'].root)
BG=plane((1.9,1.07),(0,-1.75,2.4),img_mat("board_granny.png",rough=0.6),parent=C['Gran'].root)
# cat
CX=MX+12
cyl(1.1,0.25,(CX,1.2,2.2),mat("stool",(150,40,40),0.4))
for a in range(3): cyl(0.09,2.2,(CX+math.cos(a*2.1)*0.7,1.2+math.sin(a*2.1)*0.7,1.1),mat("sl",(60,60,64),0.3,0.8))
OR=mat("cat",(235,140,50),0.8); ST=mat("cstripe",(190,100,30),0.8); CAT=empty((CX,1.2,2.33))
rbox((1.5,2.2,1.3),(0,0.35,0.65),OR,0.45,parent=CAT)
for k in range(3): rbox((1.53,0.28,0.12),(0,0.0+k*0.5,1.25),ST,0.05,parent=CAT)
for sx in (-0.42,0.42): rbox((0.4,0.45,0.9),(sx,-0.55,0.45),OR,0.15,parent=CAT); rbox((0.42,0.5,0.2),(sx,-0.62,0.08),mat("paw",(250,240,230),0.8),0.08,parent=CAT)
CH=empty((0,-0.55,1.55),CAT)
rbox((1.7,1.35,1.35),(0,0,0.55),OR,0.45,parent=CH)
for sx in (-0.48,0.48):
    bpy.ops.mesh.primitive_cone_add(radius1=0.3,depth=0.6,vertices=4,location=(sx,0.1,1.4)); e=bpy.context.object; e.data.materials.append(OR); e.parent=CH; e.location=(sx,0.1,1.42)
    bpy.ops.mesh.primitive_cone_add(radius1=0.17,depth=0.4,vertices=4,location=(0,0,0)); e2=bpy.context.object; e2.data.materials.append(mat("earin",(255,170,180),0.8)); e2.parent=CH; e2.location=(sx,0.02,1.38)
CATF={}
for n_ in ("face_cat.png","face_cat_blink.png"):
    CATF[n_]=plane((1.4,1.4),(0,-0.69,0.55),img_mat(n_,rough=0.4,alpha=True),parent=CH)
TAIL=[]; prev=CAT; loc=(0,1.45,0.55)
for k in range(4):
    e=empty(loc,prev); rbox((0.26,0.26,0.6),(0,0,0.3),OR if k%2==0 else ST,0.1,parent=e); TAIL.append(e); prev=e; loc=(0,0,0.55)
BC=plane((1.7,0.95),(CX,-0.15,1.45),img_mat("board_cat.png",rough=0.6))
cyl(0.02,1.2,(CX-0.55,-0.1,2.3),mat("string",(230,230,230),0.6),rot=(0,0.5,0)); cyl(0.02,1.2,(CX+0.55,-0.1,2.3),mat("string",(230,230,230),0.6),rot=(0,-0.5,0))
# ---------------------------------------------------------------- motion
def noise(t,seed): return math.sin(t*0.9+seed)*0.6+math.sin(t*2.3+seed*1.7)*0.3+math.sin(t*5.1+seed*0.3)*0.1
def pose2(c,p,y,pose,face,t,ph,look=None,z=None,s_extra=None):
    s=c.s; r=c.root
    if z is None: z=GZ if p[1]>-3.6*1 and p[1]<12 else 0.0
    hips=[0,0]; sh=[[-0.05,-0.08,0],[-0.05,0.08,0]]; bob=0; lean=0; tw=0
    if pose in('walk','run','walkbat','jog'):
        f={'walk':7.0,'walkbat':7.0,'run':12,'jog':10}[pose]; amp={'walk':0.5,'walkbat':0.5,'run':0.95,'jog':0.75}[pose]; q=t*f+ph
        hips=[math.sin(q)*amp,-math.sin(q)*amp]; sh=[[-math.sin(q)*amp*0.9,-0.1,0],[math.sin(q)*amp*0.9,0.1,0]]; bob=abs(math.sin(q))*0.14*s; tw=math.sin(q)*0.06
        if pose in('run','jog'): lean=0.14
        if pose=='walkbat':
            if c.name in('C2','Dre'): sh[0]=[-2.6,-0.15,0]
            else: sh[1]=[-2.6,0.15,0]
    else:
        # alive idle: weight shift, sway, small arm life
        ws=noise(t,ph); hips=[0.04*ws,-0.04*ws]; tw=0.05*noise(t*0.7,ph+2); bob=0.02*math.sin(t*2.2+ph)
        sh=[[-0.08+0.08*noise(t,ph+4),-0.1,0],[-0.08+0.08*noise(t,ph+5),0.1,0]]
    if pose=='bat': sh[1]=[-2.6,0.12,0]
    if pose=='bat0': sh[0]=[-2.6,-0.12,0]
    if pose=='cross': sh=[[-1.25,0,-0.95],[-1.25,0,0.95]]
    if pose=='nah': sh[1]=[-1.45,0,0.35+math.sin(t*12)*0.45]; sh[0]=[-0.15,-0.1,0]
    if pose=='point_up': sh[1]=[-2.7+0.1*math.sin(t*6),0,0.1]
    if pose=='phone':
        k=t-4.64; sh[1]=[-1.25,0,-0.45]
        if 0.45<k<0.75: sh[0]=[-1.1,0,0.7]
        if k>0.95: sh[1]=[-1.25+min(1,(k-0.95)*5)*1.15,0,-0.45*(1-min(1,(k-0.95)*5))]
    if pose=='board': sh=[[-0.8,0,0.3],[-0.8,0,-0.3]]
    if pose=='sit': hips=[-1.55,-1.55]; sh=[[-0.4+0.3*math.sin(t*3+ph),-0.1,0],[-0.4,0.1,0]]; z=z-1.4
    if pose=='seated': hips=[-1.55,-1.55]; sh=[[-1.3,0,0.3],[-1.3,0,-0.3]]
    if pose=='wavekid': hips=[-1.55+0.3*math.sin(t*5),-1.55-0.3*math.sin(t*5)]; sh=[[-0.3,-0.1,0],[-2.8,0,0.3+0.4*math.sin(t*9)]]; z=z-1.45*s
    if pose=='snap': sh[1]=[-1.4,0,-0.3]
    r.location=(p[0],p[1],z+bob); r.rotation_euler=(lean,0,y+tw)
    c.hips[0].rotation_euler=(hips[0],-0.04,0); c.hips[1].rotation_euler=(hips[1],0.04,0)
    c.sh[0].rotation_euler=sh[0]; c.sh[1].rotation_euler=sh[1]
    nx=-0.03+0.04*noise(t*0.8,ph+7); nz=0.25*noise(t*0.6,ph+9)
    if look is not None:
        hp=Vector((p[0],p[1],z+4.7*s)); d=Vector(look)-hp; yaw_abs=math.atan2(d.x,-d.y); rel=(yaw_abs-y+math.pi)%(2*math.pi)-math.pi
        nz=max(-1.1,min(1.1,rel))+0.06*noise(t,ph); horiz=math.hypot(d.x,d.y); nx=-max(-0.7,min(0.5,math.atan2(d.z,horiz)))
    c.neck.rotation_euler=(nx,0,nz)
    if face and face in c.faces: setface(c,face)
# ---------------------------------------------------------------- shots (new narration timing)
CREW={'JV':(2.0,2.0),'Dre':(-1.6,2.8),'Tank':(5.2,1.4),'C1':(-5.2,3.6),'C2':(8.6,3.4)}
def ufo_at(t):
    if t<1.04: return Vector((-130,70,70)).lerp(Vector((-60,60,55)),t/1.04)
    if t<2.88: return Vector((-60,60,55)).lerp(Vector((10,34,36)),ez((t-1.04)/1.84))+Vector((0,0,math.sin(t*2)*0.5))
    if t<5.8: return Vector((10,34,36))+Vector((math.sin(t)*2,0,math.sin(t*2)*0.6))
    return Vector((44,-12,34))+Vector((math.sin(t)*2,0,math.sin(t*2)*0.6))
def pc_at(t):
    if t<2.6: return Vector((-80,-13.8,0))
    if t<4.64: return Vector((-38+16*(t-2.6),-13.8,0))
    return Vector((-38+16*2.04+40*(t-4.64),-13.8,0))
def form(t):
    x0=4.0-4.0*(t-5.8)
    return {'JV':(x0,-12.8),'Dre':(x0+2.6,-10.6),'Tank':(x0+1.8,-14.9),'C1':(x0+5.0,-8.9),'C2':(x0+5.2,-15.4)}
SH2=[(0.0,1.04),(1.04,2.88),(2.88,4.64),(4.64,5.8),(5.8,7.12),(7.12,8.5),(8.5,10.1)]
def cam2(t):
    i=[k for k,(a,b) in enumerate(SH2) if a<=t<b][0]; a,b=SH2[i]; k=(t-a)/(b-a); e=ez(k)
    if i==0: pos=Vector((-70,-120,80)).lerp(Vector((-34,-62,34)),e); tg=Vector((4,6,4)); lens=24; fs=11
    elif i==1:
        pos=Vector((4.4,-4.0,1.7)).lerp(Vector((14,-30,4.5)),e); tg=Vector((2.0,2.0,5.4)).lerp(Vector((6,18,20)),e); lens=22; fs=8
    elif i==2:
        pc=pc_at(t); pos=Vector((-32,-31,6.0)).lerp(Vector((-24,-30.5,5.8)),e); tg=pc.lerp(Vector((2,2,4.5)),0.55)+Vector((0,0,2.5)); lens=24; fs=8
    elif i==3: pos=Vector((7.6,-4.6,3.4)).lerp(Vector((6.8,-3.3,3.3)),e); tg=Vector((5.2,1.4,3.0)); lens=28; fs=3.2
    elif i==4:
        f=form(t); x0=f['JV'][0]; pos=Vector((x0-11.5,-14.5,1.8)); tg=Vector((x0+2.5,-13.8,4.4)); lens=24; fs=5
    elif i==5: pos=Vector((MX-1.9,-14.5,5.6)).lerp(Vector((MX-1.4,-11.5,5.2)),e); tg=Vector((MX+0.5,0.2,4.2)); lens=22; fs=5
    else: pos=Vector((CX+0.5,-6.8,3.6)).lerp(Vector((CX+0.3,-5.0,3.5)),e); tg=Vector((CX,0.6,3.6)); lens=36; fs=3.5
    cam.location=pos; d=tg-pos; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); CAMO.lens=lens; CAMO.dof.aperture_fstop=fs; CAMO.dof.focus_distance=max(0.5,d.length)
    return i
def frame2(t):
    i=cam2(t); u=ufo_at(t)
    UFO.location=u; UFO.scale=(2.6,2.6,2.6); UFO.rotation_euler=(0.05*math.sin(t),0.08,t*0.9)
    beam.hide_render=not(1.6<=t<5.8); ulo.data.energy=60000
    # crew
    ph=0
    for n in ('JV','Dre','Tank','C1','C2'):
        ph+=1.7; c=C[n]
        if t<5.8:
            p=CREW[n]; y=0.0; pose={'C1':'bat','C2':'bat0'}.get(n,'idle'); look=None; face=None
            if t<2.88:
                look=tuple(u); face={'JV':'jv_shock.png' if t<1.9 else 'jv_angry.png','Dre':'dre_scared.png' if t<1.9 else 'face_dre_nah.png','Tank':'tank_shock.png'}.get(n)
                if n=='JV' and t>2.1: pose='point_up'
            elif t<4.64:
                pc=pc_at(t); look=(pc.x,pc.y,4.0)
                face={'JV':'jv_dead.png','Dre':'face_dre_nah.png','Tank':'face_tank_ann.png'}.get(n)
                if n=='Dre': pose='nah'; look=(pc.x,pc.y,4)+Vector((math.sin(t*14)*6,0,0))
                if n=='JV': pose='cross'
            else:
                face={'JV':'jv_dead.png','Dre':'face_dre_nah.png','Tank':'face_tank_ann.png'}.get(n)
                if n=='Tank': pose='phone'; look=(5.6,-1.0,3.0);
                if n=='JV': pose='cross'; look=(5.2,1.4,4.2)
                if n=='Dre': look=(5.2,1.4,4.2)
        else:
            f=form(t); p=f[n]; y=math.pi/2; pose='walkbat' if n in('C1','C2','Dre') else 'walk'; look=None
            face={'JV':'jv_angry.png','Dre':'face_dre_nah.png','Tank':'tank_smug.png'}.get(n)
        pose2(c,p,y,pose,face,t,ph,look,(GZ if p[1]>-3.6 else 0.0))
    setvis(SCA,4.64<=t<5.25); setvis(SCB,5.25<=t<5.9); setvis(TPH,4.64<=t<5.9)
    setvis(DREBAT,t>=5.8)
    # NPCs: jogger north sidewalk, walker + dog south sidewalk, kid on porch
    pose2(C['N1'],(-40+8.5*t,5.6),-math.pi/2,'jog','npc_a.png',t,3.3,None,GZ)
    wx=-34+2.3*t; pose2(C['N2'],(wx,-33.0),-math.pi/2,'walk','npc_b.png',t,5.1,None,GZ)
    DOG.location=(wx+3.6,-32.0,GZ); DOG.rotation_euler=(0,0,-math.pi/2)
    for k,e in enumerate(DLEGS): e.rotation_euler=(math.sin(t*11+k*math.pi*(1 if k in(0,3) else 0))*0.5,0,0)
    DT.rotation_euler=(0.5,math.sin(t*16)*0.6,0); DH.rotation_euler=(0,0,math.sin(t*1.3)*0.3)
    a=Vector((wx+0.9,-33.2,2.6)); b=DH.matrix_world.translation if False else Vector((wx+2.4,-32.0,2.2)); d=b-a; LEASH.location=(a+b)/2; LEASH.scale=(1,1,d.length); LEASH.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    pose2(C['N3'],(-5.8,19.6),0.0,'wavekid','npc_c.png',t,2.2,None,0.72)
    # traffic
    CAR1.location=(60-11*t,-18.6,0); CAR1.rotation_euler=(0,0,math.pi)
    CAR2.location=(-90+12*t,-13.8,0) if t<5.6 else (0,0,-80)
    # police car + Pickles
    pc=pc_at(t); PC.location=pc; PC.rotation_euler=(0,0,0)
    on=int(t*6)%2==0; lr.energy=(6000 if on else 300); lb.energy=(300 if on else 6000)
    if t<5.8: pose2(C['Pk'],(pc.x+0.4,pc.y+1.0),math.pi/2,'seated','pk_nerv.png',t,1.0,(2,2,4.5),0.35); C['Pk'].root.scale=(0.9,0.9,0.9)
    else:
        C['Pk'].root.scale=(1,1,1); pose2(C['Pk'],(MX+1.9,-7.3),yaw_to((MX+1.9,-7.3),(MX+0.2,1.2)),'snap','pk_focus.png',t,1.0,None,0.0)
    setvis(STARS,False)
    # mugshot: grandmas
    flash=max(0,1-abs(t-7.55)*9)+max(0,1-abs(t-8.15)*9)+max(0,1-abs(t-9.05)*9)
    fl.energy=flash*90000; flo.location=(MX+1.4,-6.6,5.7) if t<8.5 else (CX+1.5,-5.5,4.5)
    FLM.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=flash*60
    turn=ez((t-7.8)/0.25)*(1-ez((t-8.3)/0.2))
    pose2(C['Nana'],(MX-2.0,1.2),-math.pi/2*turn,'board','nana_smirk.png' if t<7.9 else 'face_nana.png',t,4.0,None,0.0)
    pose2(C['Gran'],(MX+2.4,1.2),0.15*math.sin(t*3),'board','face_granny.png',t,6.0,None,0.0)
    # cat
    blink=(9.25<=t<9.4) or (8.75<=t<8.85)
    for k_,o in CATF.items(): o.hide_render=(k_=="face_cat_blink.png")!=blink
    CH.rotation_euler=(0.05*math.sin(t*2),0,(0.0 if t<9.45 else -0.5*ez((t-9.45)/0.2)))
    for k,e in enumerate(TAIL): e.rotation_euler=(0.35+0.1*k,math.sin(t*4-k*0.7)*0.45,0)
    if t>=5.8 and t<7.12: pass
    for n in ('Nana','Gran'):
        C[n].neck.rotation_euler=(C[n].neck.rotation_euler.x,0,C[n].neck.rotation_euler.z*0.3)
def handler2(scene,depsgraph=None): frame2((scene.frame_current-1)/30.0)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(handler2)
