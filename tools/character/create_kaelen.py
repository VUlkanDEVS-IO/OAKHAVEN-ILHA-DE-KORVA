import bpy, math, os
from mathutils import Vector
from math import radians

# OAKHAVEN / KAELEN — procedural hero-character generator
# Runs in Blender background mode on GitHub Actions. No external assets required.

OUT = os.path.abspath("build/kaelen")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.armatures):
    pass

def mat(name, color, rough=.65, metallic=0.0, noise=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links
    p=n.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    if noise:
        tex=n.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value=165
        tex.inputs["Detail"].default_value=3.5; tex.inputs["Roughness"].default_value=.78
        bump=n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=noise
        bump.inputs["Distance"].default_value=.018
        l.new(tex.outputs["Fac"],bump.inputs["Height"]); l.new(bump.outputs["Normal"],p.inputs["Normal"])
    return m

skin=mat("Kaelen | sun-weathered skin",(0.42,.235,.145),.72,.0,.19)
skin_hi=mat("Skin | highlights",(0.53,.32,.22),.68,0,.12)
shirt=mat("Field shirt | faded olive canvas",(.16,.205,.12),.86,0,.28)
shirt_dark=mat("Canvas | shadow seams",(.075,.095,.058),.9,0,.18)
pants=mat("Cargo trousers | worn slate",(.19,.205,.18),.9,0,.25)
pants_dark=mat("Trousers | reinforced panels",(.105,.12,.105),.9,0,.2)
leather=mat("Boot leather | scuffed",(.105,.067,.042),.78,0,.18)
rubber=mat("Boot rubber",(.035,.038,.034),.95,0,.12)
metal=mat("Dark gunmetal",(.095,.11,.105),.34,.72,.08)
brass=mat("Aged brass",(.36,.235,.085),.42,.68,.06)
fabric=mat("Backpack | waxed canvas",(.12,.15,.105),.88,0,.24)
strap=mat("Webbing | olive",(.22,.235,.15),.82,0,.15)
hair=mat("Hair | dark brown",(.045,.027,.02),.78,0,.12)
beard=mat("Stubble",(.075,.047,.034),.88,0,.1)
eye=mat("Iris | hazel",(.22,.12,.045),.28)
white=mat("Eye whites",(.68,.61,.49),.34)
black=mat("Pupil",(.012,.009,.006),.18)
scar=mat("Old healed scar",(.30,.16,.12),.9)
cloth_light=mat("Thread | faded tan",(.43,.36,.23),.8)
radio_screen=mat("Radio display",(.035,.12,.095),.35,.1)

def smooth(o, material=None):
    if material: o.data.materials.append(material)
    if o.type=="MESH":
        for f in o.data.polygons: f.use_smooth=True
    return o

def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return smooth(o,material)

def cyl_between(name,a,b,r1,r2,material,verts=16):
    a,b=Vector(a),Vector(b); d=b-a
    mid=(a+b)/2
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode="QUATERNION"
    o.rotation_quaternion=d.to_track_quat("Z","Y")
    return smooth(o,material)

def box(name,loc,scale,material,bevel=.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        mod=o.modifiers.new("Soft worn edges","BEVEL"); mod.width=bevel; mod.segments=3
        o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return smooth(o,material)

def torus(name,loc,major,minor,material,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=32,minor_segments=10,location=loc,rotation=rot)
    return smooth(bpy.context.object,material)

def line(name, pts, radius, material):
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=radius; c.bevel_resolution=3
    s=c.splines.new("POLY"); s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts): p.co=(*co,1)
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o

# Feet, layered boots and articulated legs
for side,x in (("L",-.115),("R",.115)):
    uv("Boot sole "+side,(x,-.075,.075),(.145,.30,.055),rubber)
    uv("Boot upper "+side,(x,-.035,.19),(.135,.245,.145),leather)
    uv("Toe cap "+side,(x,-.205,.19),(.128,.105,.085),leather)
    for j in range(5):
        line("Boot lace "+side+str(j),[(x-.07,-.16+j*.045,.27),(x+.07,-.16+j*.045,.27)],.009,cloth_light)
    for j in range(3):
        box("Boot eyelet "+side+str(j),(x+(-.08 if j%2 else .08),-.16+j*.045,.275),(.018,.018,.018),metal,.006)
    cyl_between("Lower leg "+side,(x,0,.31),(x,0,.76),.105,.13,pants,24)
    uv("Knee articulation "+side,(x,-.012,.78),(.13,.12,.13),pants_dark)
    uv("Knee pad "+side,(x,-.104,.78),(.105,.035,.105),strap)
    cyl_between("Thigh "+side,(x,0,.78),(x,0,1.12),.145,.18,pants,24)
    # cargo pocket with flap, gusset and stitching
    box("Cargo pocket "+side,(x+(-.13 if side=="L" else .13),-.135,.94),(.16,.075,.22),pants_dark)
    box("Cargo flap "+side,(x+(-.13 if side=="L" else .13),-.18,1.055),(.17,.035,.055),strap,.012)
    box("Pocket button "+side,(x+(-.13 if side=="L" else .13),-.205,1.055),(.025,.014,.025),brass,.008)
    for z in (.86,1.01):
        line("Pocket stitch "+side+str(z),[(x-.19,-.177,z),(x-.07,-.177,z)],.003,cloth_light)
    # thigh seams and side utility loop
    line("Outer trouser seam "+side,[(x+(-.15 if side=="L" else .15),-.01,.38),(x+(-.17 if side=="L" else .17),-.01,1.12)],.004,cloth_light)

# Pelvis and layered upper body
uv("Pelvis | trouser waist",(0,0,1.12),(.255,.16,.19),pants)
uv("Belt",(0,-.004,1.19),(.275,.18,.055),leather)
box("Belt buckle",(0,-.19,1.19),(.09,.025,.065),metal,.012)
box("Buckle inset",(0,-.207,1.19),(.045,.009,.033),brass,.006)
for x in (-.22,.22):
    box("Belt pouch",(x,-.11,1.18),(.105,.09,.12),leather)
    box("Pouch flap",(x,-.16,1.23),(.11,.025,.045),strap)
uv("Torso | undershirt",(0,0,1.39),(.285,.16,.32),shirt_dark)
uv("Shirt body",(0,-.005,1.43),(.30,.18,.30),shirt)
# chest and shoulder shaping
for x in (-.205,.205):
    uv("Shoulder seam",(x,0,1.61),(.13,.17,.14),shirt)
    uv("Shoulder reinforcement",(x,-.012,1.65),(.125,.18,.065),shirt_dark)
# shirt collar, placket, buttons
uv("Collar left",(-.065,-.155,1.68),(.075,.035,.09),shirt_dark)
uv("Collar right",(.065,-.155,1.68),(.075,.035,.09),shirt_dark)
box("Button placket",(0,-.181,1.48),(.045,.018,.34),shirt_dark,.01)
for z in (1.57,1.49,1.41,1.33):
    uv("Shirt button",(0,-.197,z),(.012,.008,.012),brass,16,10)
# chest pockets, flaps, seams, radio pen
for x in (-.17,.17):
    box("Chest pocket",(x,-.177,1.51),(.115,.035,.13),shirt_dark,.012)
    box("Chest pocket flap",(x,-.201,1.58),(.12,.022,.045),strap,.008)
    uv("Pocket snap",(x,-.216,1.58),(.012,.008,.012),brass,12,8)
    line("Chest pocket stitching",[(x-.045,-.204,1.45),(x+.045,-.204,1.45)],.003,cloth_light)
# rolled sleeve cuffs and arms
for side,x in (("L",-.34),("R",.34)):
    sign=-1 if side=="L" else 1
    cyl_between("Upper arm "+side,(sign*.22,0,1.62),(sign*.39,-.005,1.39),.105,.09,shirt,24)
    torus("Rolled cuff "+side,(sign*.39,-.005,1.39),.09,.018,shirt_dark,(0,radians(35),0))
    cyl_between("Forearm "+side,(sign*.39,-.005,1.39),(sign*.47,-.045,1.16),.085,.07,skin,24)
    uv("Elbow pad "+side,(sign*.385,.035,1.39),(.09,.055,.085),shirt_dark)
    uv("Wrist wrap "+side,(sign*.47,-.045,1.16),(.075,.075,.045),strap)
    uv("Hand palm "+side,(sign*.48,-.06,1.09),(.075,.06,.095),skin)
    for k in range(4):
        xx=sign*(.43+k*.032)
        cyl_between("Finger "+side+str(k),(xx,-.075,1.075),(xx+sign*.004,-.095,.99),.018,.012,skin,12)
        uv("Finger tip "+side+str(k),(xx+sign*.004,-.095,.99),(.014,.014,.018),skin,12,8)
    cyl_between("Thumb "+side,(sign*.43,-.07,1.12),(sign*.39,-.12,1.055),.025,.016,skin,12)
# gloves fingerless panels and wrist details
for x in (-.48,.48):
    box("Glove back",(x,-.105,1.105),(.095,.025,.07),leather,.018)

# Neck, head, ears, facial anatomy
cyl_between("Neck",(0,0,1.63),(0,0,1.78),.085,.09,skin,24)
uv("Head | cranium",(0,-.005,1.86),(.145,.135,.205),skin,48,32)
uv("Jaw",(0,-.035,1.765),(.122,.12,.105),skin,40,24)
uv("Chin",(0,-.125,1.77),(.065,.025,.04),skin_hi)
for side,x in (("L",-.15),("R",.15)):
    uv("Ear "+side,(x,-.005,1.86),(.035,.045,.065),skin)
    uv("Ear inner "+side,(x*1.08,-.044,1.86),(.014,.012,.034),scar,20,12)
    # cheek planes
    uv("Cheek "+side,(x*.58,-.105,1.82),(.055,.035,.052),skin_hi)
    # eyes and lids facing forward (-Y)
    uv("Eye socket "+side,(x*.48,-.122,1.895),(.052,.025,.033),beard)
    uv("Eye white "+side,(x*.48,-.143,1.895),(.039,.018,.021),white)
    uv("Iris "+side,(x*.48,-.158,1.895),(.015,.009,.016),eye,20,12)
    uv("Pupil "+side,(x*.48,-.165,1.895),(.007,.005,.009),black,16,10)
    uv("Brow "+side,(x*.48,-.147,1.936),(.057,.018,.016),hair)
    # cheek beard/stubble patches
    uv("Stubble cheek "+side,(x*.58,-.13,1.79),(.052,.012,.035),beard)
uv("Nose bridge",(0,-.145,1.865),(.025,.035,.065),skin_hi)
uv("Nose tip",(0,-.18,1.835),(.032,.03,.024),skin)
for x in (-.018,.018): uv("Nostril",(x,-.199,1.825),(.009,.006,.006),beard,12,8)
uv("Upper lip",(0,-.151,1.79),(.045,.018,.012),beard)
uv("Lower lip",(0,-.153,1.775),(.035,.015,.01),skin_hi)
# Hair cap and layered locks
uv("Hair cap",(0,.005,2.005),(.15,.14,.085),hair,40,24)
for i in range(13):
    x=-.12+i*.02
    uv("Hair lock %02d"%i,(x,-.105,1.99+0.018*math.sin(i*.8)),(.018,.035,.055),hair,16,12)
# short textured beard along jawline
for i in range(11):
    x=-.09+i*.018
    uv("Beard texture %02d"%i,(x,-.132,1.755+abs(x)*.08),(.009,.008,.022),beard,12,8)
# subtle healed scar over right cheek
line("Cheek scar",[(.055,-.142,1.84),(.075,-.145,1.825),(.09,-.14,1.817)],.003,scar)

# Backpack with padded shell, frame, pockets, straps and buckles
box("Backpack main shell",(0,.205,1.43),(.36,.19,.43),fabric,.075)
box("Backpack top lid",(0,.205,1.67),(.34,.20,.10),strap,.045)
for x in (-.12,.12):
    box("Backpack side pouch",(x,.22,1.39),(.09,.15,.22),shirt_dark,.035)
    box("Side pouch flap",(x,.135,1.47),(.095,.025,.06),strap,.015)
    box("Backpack strap",(x*.8,-.13,1.48),(.055,.045,.42),strap,.018)
    box("Strap buckle",(x*.8,-.16,1.40),(.06,.025,.045),metal,.008)
    box("Strap keeper",(x*.8,-.16,1.53),(.06,.02,.018),cloth_light,.005)
box("Backpack front pocket",(0,.095,1.39),(.22,.05,.17),fabric,.025)
box("Front pocket flap",(0,.06,1.48),(.23,.025,.05),strap,.01)
for x in (-.075,.075):
    uv("Pack rivet",(x,.04,1.48),(.012,.008,.012),brass,12,8)
# radio clipped to left chest
box("Field radio",(-.205,-.205,1.48),(.075,.055,.14),metal,.012)
box("Radio screen",(-.205,-.237,1.51),(.045,.008,.035),radio_screen,.004)
for z in (1.46,1.44,1.42):
    uv("Radio key",(-.205,-.24,z),(.008,.006,.008),brass,12,8)
line("Radio antenna",[(-.22,-.20,1.55),(-.235,-.20,1.68)],.006,metal)
# Shoulder patch and small insignia
box("Shoulder patch",( -.34,-.165,1.60),(.095,.018,.075),fabric,.012)
line("Patch stitch",[(-.38,-.178,1.57),(-.30,-.178,1.57),(-.30,-.178,1.63),(-.38,-.178,1.63),(-.38,-.178,1.57)],.003,cloth_light)

# Utility knife sheath and carabiners
box("Knife sheath",(.25,-.12,1.25),(.055,.045,.20),leather,.012)
box("Sheath retention strap",(.25,-.15,1.31),(.06,.018,.035),strap,.006)
torus("Carabiner",(-.24,-.14,1.25),.035,.007,metal,(radians(90),0,0))
# Small fabric folds as raised curved seam details
for side,x in (("L",-.22),("R",.22)):
    for i in range(3):
        z=1.34+i*.055
        line("Shirt fold "+side+str(i),[(x*.65,-.16,z),(x*.85,-.17,z+.018),(x,-.15,z+.028)],.003,shirt_dark)

# Skeleton: named game-ready humanoid bones for subsequent weighted rig pass.
arm_data=bpy.data.armatures.new("Kaelen_Rig")
arm=bpy.data.objects.new("Kaelen_Rig",arm_data); bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones=[
("root",(0,0,0),(0,0,.95),None),("pelvis",(0,0,.95),(0,0,1.17),"root"),
("spine",(0,0,1.17),(0,0,1.55),"pelvis"),("chest",(0,0,1.55),(0,0,1.68),"spine"),
("neck",(0,0,1.68),(0,0,1.79),"chest"),("head",(0,0,1.79),(0,0,2.02),"neck")]
for side,s in (("L",-1),("R",1)):
    bones += [
    ("upper_arm."+side,(s*.22,0,1.62),(s*.39,0,1.39),"chest"),
    ("forearm."+side,(s*.39,0,1.39),(s*.47,-.03,1.16),"upper_arm."+side),
    ("hand."+side,(s*.47,-.03,1.16),(s*.48,-.06,1.04),"forearm."+side),
    ("thigh."+side,(s*.115,0,1.12),(s*.115,0,.78),"pelvis"),
    ("shin."+side,(s*.115,0,.78),(s*.115,0,.31),"thigh."+side),
    ("foot."+side,(s*.115,0,.31),(s*.115,-.2,.12),"shin."+side)]
for name,head,tail,parent in bones:
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT"); arm.show_in_front=True; arm.hide_render=True
arm["character"]="Kaelen"; arm["rig_status"]="skeleton authored; skin weighting pass is next"
# Organize scene
root=bpy.data.collections.new("OAKHAVEN | KAELEN"); bpy.context.scene.collection.children.link(root)
for o in list(bpy.context.scene.objects):
    if o.name not in root.objects:
        for c in list(o.users_collection): c.objects.unlink(o)
        root.objects.link(o)
# Set origin and useful metadata
for o in root.objects:
    if o.type=="MESH":
        o["asset"]="Kaelen"; o["project"]="OAKHAVEN: ILHA DE KORVA"
bpy.ops.object.select_all(action="DESELECT")
# Export all character objects as GLB
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=OUT+".glb", export_format="GLB", use_selection=True, export_apply=True)
# Save editable source
bpy.ops.wm.save_as_mainfile(filepath=OUT+".blend")
print("KAELEN_EXPORT_OK", OUT+".glb")
