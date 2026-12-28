"""Cloth casebound notebook. Blender 4.3.2.
blender -b --factory-startup -t 2 -P art/book.py -- --proof
blender -b --factory-startup -t 2 -P art/book.py -- --blend ../scratch/book.blend
"""
import argparse
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--proof", action="store_true")
parser.add_argument("--blend", type=Path)
parser.add_argument("--out", type=Path)
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = .10  # one Blender unit equals ten centimetres
scene.render.engine = 'CYCLES'
scene.cycles.samples = 4 if args.proof else 20
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.adaptive_threshold = .015
scene.render.resolution_x, scene.render.resolution_y = 2160, 900
scene.render.resolution_percentage = 50 if args.proof else 100
scene.render.image_settings.file_format = 'WEBP'
scene.render.image_settings.quality = 95
scene.render.image_settings.color_mode = 'RGB'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Studio fill')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.87,.93,1.,1.)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = .32
random.seed(1980)
sin, cos, pi = math.sin, math.cos, math.pi
W, L, H, BOARD = 2.08, 2.90, .255, .035
view_width = 6.35


def link_to_scene(name, data, parent=None):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.parent = parent
    return obj


book = link_to_scene("Hanbom | clothbound notebook", None)
book.location = (view_width * .224, -.06, 0)
book.rotation_euler.z = math.radians(-14)


def linear(hexcode):
    u = [int(hexcode[i:i+2],16)/255. for i in (0,2,4)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in u)+(1,)


class Finish:
    def __init__(self, name, color, roughness, metal=0., sheen=0.):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.mat.diffuse_color = linear(color)
        self.nodes = self.mat.node_tree.nodes
        self.link = self.mat.node_tree.links.new
        self.surface = self.nodes['Principled BSDF']
        for key, val in [('Base Color',linear(color)),('Roughness',roughness),('Metallic',metal),('Sheen Weight',sheen)]:
            self.surface.inputs[key].default_value = val
        self.coord = self.node("TexCoord", -1300, 80).outputs['Object']

    def node(self, kind, x, y, **values):
        node = self.nodes.new('ShaderNode'+kind)
        node.location = (x,y)
        for key,value in values.items():
            node.inputs[key].default_value = value
        return node

    def tint(self, fac, c1, c2):
        mix = self.node('MixRGB',-440,340)
        mix.inputs[1].default_value = linear(c1)
        mix.inputs[2].default_value = linear(c2)
        self.link(fac, mix.inputs[0])
        self.link(mix.outputs[0],self.surface.inputs['Base Color'])

    def noise(self, scale, x=-1040, y=0, details=3.):
        node = self.node('TexNoise',x,y,Scale=scale, Detail=details, Roughness=.68)
        self.link(self.coord,node.inputs['Vector'])
        return node.outputs[0]

    def bump(self, height, distance, strength, x=-430, y=-180):
        node = self.node('Bump',x,y,Distance=distance,Strength=strength)
        self.link(height,node.inputs['Height'])
        self.link(node.outputs[0], self.surface.inputs['Normal'])
        return node

    def mix(self, a, b, mode, x,y, fac=1.):
        m = self.node("MixRGB",x,y)
        m.blend_type=mode
        m.inputs[0].default_value=fac
        self.link(a,m.inputs[1])
        self.link(b,m.inputs[2])
        return m.outputs[0]


cloth = Finish('Raspberry | linen bookcloth','8F1241',.62,sheen=.045)
cloth.surface.inputs['Specular IOR Level'].default_value=.21
warp = cloth.node('TexWave',-1080,-160,Scale=34.,Distortion=2.1,Detail=2.)
weft = cloth.node('TexWave',-1080,-560,Scale=42.,Distortion=1.95,Detail=2.)
for tex, axis in [(warp,'X'),(weft,'Y')]:
    tex.bands_direction=axis
    tex.inputs['Detail Scale'].default_value=1.3
    cloth.link(cloth.coord,tex.inputs['Vector'])
woven = cloth.mix(warp.outputs[0], weft.outputs[0], 'DIFFERENCE', -820,-180)
dye = cloth.mix(cloth.noise(235.,-1090,440),cloth.noise(7.,-1090,820),'MIX',-810,570,.26)
cloth.tint(cloth.mix(dye,woven,'MIX',-610,420,.40),'3E0524','85053B')
cloth.bump(cloth.mix(woven,dye,'MIX',-620,-130,.23),.0018,.80)
table = Finish('Warm matte stationery board','FFF3E0',.87)
ivory = Finish('Cotton paper','F1E3CE',.79)
ivory.bump(ivory.noise(190.),.0009,.35)
flyleaf = Finish('Dyed endpaper','690D31',.81)
silk = Finish('Tailband | claret','8E0B33',.58,sheen=.23)
linen = Finish('Tailband | ecru','F1E0C7',.68,sheen=.15)
foil = Finish('Pearl white | hot foil','FFF9ED',.29,metal=.15)
foil.bump(foil.noise(215.),.00032,.23)


def surface(name, verts, faces, finish, bevel=0., parent=book):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = link_to_scene(name, data, parent)
    obj.data.materials.append(finish.mat)
    if bevel:
        bevel_mod = obj.modifiers.new('Wrapped edges','BEVEL')
        bevel_mod.width=bevel
        bevel_mod.segments=4
        bevel_mod.limit_method='ANGLE'
        bevel_mod.angle_limit=math.radians(38)
        bevel_mod.harden_normals=True
        obj.modifiers.new('Board normals','WEIGHTED_NORMAL')
    return obj


surface('Tabletop', [(-14,-14,0),(14,-14,0),(14,14,0),(-14,14,0)],[(0,1,2,3)],table,parent=None)


def casing():
    # A single folded shell around both boards. The cloth dips at the joint.
    rx=.070
    cx=-W/2+rx
    def profile(right):
        stations = [right] + [cx+.18 - .18*i/52 for i in range(53)]
        def groove(x):
            return .014 * math.exp(-((x-cx-.080)/.023)**2)
        top = [(x,H-groove(x)) for x in stations]
        def arc(r,h):
            return [(cx-r*cos(t),H/2+h*sin(t)) for t in (pi/2-i*pi/40 for i in range(1,40))]
        outer = top + arc(rx,H/2) + [(x,H-z) for x,z in top[::-1]]
        inner = [(right,BOARD),(cx,BOARD)] + arc(rx-.018,H/2-BOARD) [::-1]
        inner += [(cx,H-BOARD),(right,H-BOARD)]
        return outer + inner
    # The fore-edge has rounded corners in plan, independent of edge roll.
    r=.066
    slices = [(L/2-r+r*sin(t),W/2-r+r*cos(t)) for t in (i*pi/32 for i in range(17))]
    slices = [(-y,x) for y,x in slices[::-1]] + slices
    vertices, faces = [], []
    for y,x_max in slices:
        ring = profile(x_max)
        stride=len(ring)
        start=len(vertices)
        vertices.extend((x,y,z) for x,z in ring)
        if start:
            for i in range(stride):
                a=start+i
                b=start+((i+1)%stride)
                faces.append((a-stride,a,b,b-stride))
    faces += [tuple(range(stride)),tuple(range(start+stride-1,start-1,-1))]
    obj = surface('Case | rounded spine and pressed hinge',vertices,faces,cloth,.0075)
    for face in obj.data.polygons:
        face.use_smooth=True
    return obj


cover = casing()


def leaf(name, z, thickness, finish, right, length, bevel):
    r=.04
    inset_l=-W/2+.054
    outline=[(inset_l,-length/2)]
    outline.extend((right-r+r*cos(i*pi/16),-length/2+r+r*sin(i*pi/16)) for i in range(-8,1))
    outline.extend((right-r+r*cos(i*pi/16),length/2-r+r*sin(i*pi/16)) for i in range(9))
    outline.append((inset_l,length/2))
    stride=len(outline)
    vertices=[(x,y,depth) for depth in [z,z+thickness] for x,y in outline]
    faces=[tuple(range(stride-1,-1,-1)),tuple(range(stride,2*stride))]
    for i in range(stride):
        j=(i+1)%stride
        faces.append((i,j,j+stride,i+stride))
    return surface(name,vertices,faces,finish,bevel)


leaf("Back endpaper",BOARD,.003,flyleaf,W/2-.024,L-.045,.0004)
leaf("Front endpaper",H-BOARD-.003,.003,flyleaf,W/2-.024,L-.045,.0004)
# Sixty-four two-leaf folds, gathered in groups of four.
step=(H-2*BOARD-.006)/64
for n in range(64):
    if n%4==0:
        spine_offset=random.uniform(-.002,.002)
    jitter=spine_offset+random.uniform(-.0009,.0009)
    leaf('Section %02d | fold %d'%(n//4+1,n%4+1), BOARD+.003+n*step, step*.995,
         ivory,W/2-.033+jitter,L-.068+2*jitter,.00033)

# Cotton thread loops on the foot of the spine.
for i in range(26):
    bpy.ops.mesh.primitive_torus_add(major_radius=.009, minor_radius=.004,
        major_segments=16,minor_segments=8,
        location=(-W/2+.054,-L/2+.032,BOARD+.009+i*.00665))
    loop=bpy.context.object
    loop.name='Tailband | loop %02d'%i
    loop.parent=book
    loop.scale.x=1.8
    loop.data.materials.append((linen if i%4<2 else silk).mat)

# Preserve the cubic SVG paths. Blender resolves the compound subpath counters.
svg = ROOT/'public/logos/hanbom-fulllogo.svg'
bpy.ops.import_curve.svg(filepath=str(svg))
curves=[obj for obj in scene.objects if obj.type=='CURVE']
corners = [obj.matrix_world @ Vector(c) for obj in curves for c in obj.bound_box]
midpoint = Vector([(min(c[i] for c in corners)+max(c[i] for c in corners))/2 for i in range(3)])
scale=1.26/(max(c.x for c in corners)-min(c.x for c in corners))
for n,obj in enumerate(curves):
    obj.parent=book
    obj.name='Foil | original path %d'%(n+1)
    obj.data.materials.clear()
    obj.data.materials.append(foil.mat)
    obj.data.resolution_u=10
    obj.data.extrude=.00052/scale
    obj.data.bevel_depth=.00024/scale
    obj.data.bevel_resolution=2
    obj.scale*=scale
    obj.location = (obj.location-midpoint)*scale + Vector((.052,.090,H+.00038))


def aim(obj,at):
    obj.rotation_euler=(Vector(at)-obj.location).to_track_quat('-Z','Y').to_euler()


def softbox(name, location, size, power, color):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='DISK'
    data.size=size
    data.energy=power
    data.color=color
    obj=link_to_scene(name,data)
    obj.location=location
    aim(obj,(.8,0,0))


softbox("Window",(3.8,3.7,5.4),3.8,960,(1.,.965,.93))
softbox("Bounce card",(-3.6,-1.7,4.1),4.1,490,(1.,.98,.95))
camera=link_to_scene("Stationery | orthographic",bpy.data.cameras.new('Book'))
camera.data.type='ORTHO'
camera.data.ortho_scale=view_width
camera.location=(0.,-6.55,9.)
aim(camera,(0,0,H))
scene.camera=camera
out = args.out or (ROOT.parent/'scratch/book-proof.webp' if args.proof else ROOT/'public/images/book.webp')
out.parent.mkdir(parents=True,exist_ok=True)
if args.blend:
    args.blend.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath = '//book.webp'
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend.resolve()),relative_remap=False)
scene.render.filepath = str(out.resolve())
bpy.ops.render.render(write_still=True)
