import bpy, math, os
from mathutils import Vector
D=os.path.dirname(os.path.abspath(__file__))
sc=bpy.context.scene
def col(r,g,b): return (r/255)**2.2,(g/255)**2.2,(b/255)**2.2,1
MATS={}
def mat(name,c,rough=0.5,metal=0,emit=0,spec=0.5,coat=0):
    k=(name,c,rough,metal,emit)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=col(*c); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if coat: b.inputs["Coat Weight"].default_value=coat
    if emit: b.inputs["Emission Color"].default_value=col(*c); b.inputs["Emission Strength"].default_value=emit
    MATS[k]=m; return m
def obj_finish(o,m,bev,seg=5):
    o.data.materials.append(m)
    if bev>0:
        md=o.modifiers.new("b","BEVEL"); md.width=bev; md.segments=seg; md.limit_method='NONE'
    for p in o.data.polygons: p.use_smooth=True
    if bev>0:
        md2=o.modifiers.new("ws","WEIGHTED_NORMAL"); md2.keep_sharp=True
    return o
def rbox(size,loc,m,bev=0.12,rot=(0,0,0),parent=None,name="b"):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=size; bpy.ops.object.transform_apply(scale=True)
    obj_finish(o,m,min(bev,min(size)*0.45))
    if parent: o.parent=parent
    return o
def sphere(r,loc,m,scale=(1,1,1),parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=32,ring_count=16)
    o=bpy.context.object; o.scale=scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o
def cyl(r,d,loc,m,rot=(0,0,0),parent=None,v=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v)
    o=bpy.context.object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o
def torus(R,r,loc,m,rot=(0,0,0),parent=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,location=loc,rotation=rot,major_segments=48,minor_segments=12)
    o=bpy.context.object; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o
def empty(loc,parent=None):
    o=bpy.data.objects.new("e",None); o.location=loc; sc.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def facedecal(img,head_center,hw,parent):
    m=bpy.data.materials.new("face_"+img); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(D,img))
    nt.links.new(t.outputs["Color"],b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"],b.inputs["Alpha"])
    b.inputs["Roughness"].default_value=0.35
    m.blend_method='HASHED' if hasattr(m,'blend_method') else None
    bpy.ops.mesh.primitive_plane_add(size=1,location=head_center,rotation=(math.pi/2,0,0))
    o=bpy.context.object; o.scale=(hw,hw,1); o.data.materials.append(m)
    o.parent=parent; return o
def img_mat(file,emit=0,rough=0.4,alpha=False):
    m=bpy.data.materials.new(file); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(D,file))
    nt.links.new(t.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=rough
    if alpha: nt.links.new(t.outputs["Alpha"],b.inputs["Alpha"])
    if emit: nt.links.new(t.outputs["Color"],b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=emit
    return m
def plane(size,loc,m,rot=(math.pi/2,0,0),parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=(size[0],size[1],1); o.data.materials.append(m)
    if parent: o.parent=parent
    return o
class Char: pass
def character2(name,loc,yaw,skin,shirt,pants,shoe,sole,face,s=1.0,extra=None,shirtArms=None,headsize=(1.3,1.2,1.2),skirt=False):
    c=Char(); c.name=name
    root=empty(loc); root.rotation_euler=(0,0,yaw); root.scale=(s,s,s); c.root=root
    SK=mat("skin%s"%str(skin),skin,0.45); SH=mat("sh%s"%str(shirt),shirt,0.7); PA=mat("pa%s"%str(pants),pants,0.75)
    SO=mat("so%s"%str(shoe),shoe,0.4); SL=mat("sl%s"%str(sole),sole,0.5)
    c.hips=[]
    for sx in (-0.5,0.5):
        hp=empty((sx,0,2.05),root); c.hips.append(hp)
        rbox((0.98,0.98,2.0),(0,0,-1.0),PA,0.14,parent=hp)
        rbox((1.04,1.25,0.42),(0,-0.1,-1.76),SO,0.16,parent=hp); rbox((1.08,1.3,0.16),(0,-0.1,-1.98),SL,0.06,parent=hp)
        rbox((0.7,0.08,0.06),(0,-0.77,-1.63),mat("lace",(245,245,245),0.6),0.02,parent=hp)
    c.torso=rbox((2.0,1.0,2.0),(0,0,3.05),SH,0.16,parent=root)
    sa=mat("sa%s"%str(shirtArms or shirt),shirtArms or shirt,0.7)
    c.sh=[]
    for sx in (-1.5,1.5):
        sh=empty((sx,0,3.95),root); c.sh.append(sh)
        rbox((0.98,0.98,1.4),(0,0,-0.65),sa,0.14,parent=sh); c.hand=rbox((0.96,0.96,0.62),(0,0,-1.62),SK,0.16,parent=sh)
    c.neck=empty((0,0,4.15),root)
    rbox(headsize,(0,0,0.55),SK,0.22,parent=c.neck); rbox((0.7,0.6,0.25),(0,0,0.0),SK,0.08,parent=c.neck)
    m=bpy.data.materials.new("face_"+face+name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(D,face)); c.faceTex=t
    nt.links.new(t.outputs["Color"],b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"],b.inputs["Alpha"]); b.inputs["Roughness"].default_value=0.35
    c.face=plane((1.15,1.15),(0,-headsize[1]/2-0.006,0.53),m,parent=c.neck)
    c.SK=SK
    if extra: extra(c)
    return c
def key(o,path,val,f):
    setattr(o,path,val); o.keyframe_insert(path,frame=f)
