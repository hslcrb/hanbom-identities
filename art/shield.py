"""Build a macro studio shot of the stitched crest on draped, ivory twill.
blender -b --factory-startup -t 3 -P art/shield.py -- /path/to/crest.npz /path/to/output 2160 12
"""
from pathlib import Path
import sys, math
import bpy
import numpy as np
from mathutils import Vector

datafile, folder, width, spp = sys.argv[sys.argv.index('--')+1:]
folder = Path(folder).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = int(spp)
scene.cycles.max_bounces = 2
scene.cycles.sample_clamp_indirect = 1.25
scene.view_settings.exposure = .38
scene.cycles.use_denoising = False
scene.render.resolution_x = int(width)
scene.render.resolution_y = round(int(width)*5/12)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Cool studio bounce')
scene.world.color = (.42,.43,.46)
scene.render.filepath = str(folder/'shield.png')
def link(data, name):
    ob = bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    return ob
camera = link(bpy.data.cameras.new('Overhead'), 'Textile macro')
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 12
camera.location = (0,0,15)
scene.camera = camera
def area(name,pos,power,size,color):
    lamp = link(bpy.data.lights.new(name,'AREA'),name)
    lamp.data.energy, lamp.data.size, lamp.data.color = power, size, color
    lamp.location = pos
    lamp.rotation_euler = (Vector((1,0,0))-lamp.location).to_track_quat('-Z','Y').to_euler()
area('Window',(-4.5,5,4.4),1430,4.5,(1,.943,.844))
area('Silk edge',(6,1.5,2.6),190,3.0,(1,.96,.9))
def textile(name,rgb,gloss,sheen,base=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    node = tree.nodes.new
    wire = tree.links.new
    p = tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb,1)
    p.inputs['Roughness'].default_value = gloss
    p.inputs['Sheen Weight'].default_value = sheen
    p.inputs['Sheen Tint'].default_value = (*rgb,1)
    coords = node('ShaderNodeTexCoord')
    grain = node('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value = 175 if base else 225
    grain.inputs['Detail'].default_value = 2
    wire(coords.outputs['Object'], grain.inputs['Vector'])
    fac = grain.outputs[0]
    def blend(a,b,k):
        mix = node('ShaderNodeMixRGB')
        mix.inputs[0].default_value = k
        wire(a,mix.inputs[1])
        wire(b,mix.inputs[2])
        return mix.outputs[0]
    if base:
        bands = []
        for theta,scale in [(.25,12.5),(.25+math.pi/2,13),(-.64,6.3)]:
            wave = node('ShaderNodeTexWave')
            rot = node('ShaderNodeVectorRotate')
            rot.inputs['Angle'].default_value = theta
            wire(coords.outputs['Object'],rot.inputs['Vector'])
            wire(rot.outputs[0],wave.inputs['Vector'])
            wave.inputs['Scale'].default_value = scale
            wave.inputs['Distortion'].default_value = 1.25
            wave.inputs['Detail Scale'].default_value = 1.4
            bands.append(wave.outputs['Fac'])
        fac = blend(blend(blend(bands[0],bands[1],.5),bands[2],.5),fac,.37)
    bump = node('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .62 if base else .26
    bump.inputs['Distance'].default_value = .015 if base else .004
    wire(fac,bump.inputs['Height'])
    wire(bump.outputs[0],p.inputs['Normal'])
    if not base:
        p.inputs['Anisotropic'].default_value=.48
    return mat
cotton = textile('Ivory • woven twill',(.79,.752,.688),.82,.13,True)
floss = [textile('Satin stitch %02d'%i,(.23*v,.003*v,.046*v),.405,.18)
         for i,v in enumerate([.72,.82,.94,1.02,1.13])]
def drape(x,y):
    u = x - y * .85 + .36*np.sin(1.05*y+.75*x) + .09*y*y
    def ridge(t,w):
        return np.exp(-(t/w)**2)
    return (.22*np.sin(u*1.32+.6)+.106*np.cos(3.3*u+.1*x)
            +.29*ridge(u+2.45,.6) +.32*ridge(u-5.0,.51)
            -.17*ridge(u-4.24,.37) -.19*ridge(u+.9,.36)
            + .035*np.sin(5.4*u+2*y)) * (1-.80*ridge(x-2.6,1.8)*ridge(y,2.65))
def mount(v):
    x,y,z = v[...,0],v[...,1],v[...,2]
    c,s = math.cos(.19),math.sin(.19)
    xx,yy = 2.64+x*c+y*s, .025-x*s+y*c
    return np.stack([xx,yy,z+drape(xx,yy)],-1)
def mesh(name,v,f,material):
    data=bpy.data.meshes.new(name)
    data.from_pydata(v.tolist(),[],f.tolist())
    data.update()
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
    data.materials.append(material)
    return link(data,name)
y,x = np.mgrid[-4:4:260j,-7:7:440j]
ids = np.arange(x.size).reshape(x.shape)
faces = np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],-1)
mesh('Twill • draped across table',np.stack([x,y,drape(x,y)],-1).reshape(-1,3),faces.reshape(-1,4),cotton)
with np.load(datafile) as crest:
    mesh('Shield • underlay',mount(crest['verts']),crest['faces'],floss[0])
    threads = mount(crest['threads'])
curves = bpy.data.curves.new('Satin • individual stitches','CURVE')
curves.dimensions = '3D'
curves.resolution_u = 1
curves.bevel_depth = .00375
curves.bevel_resolution = 1
for mat in floss:
    curves.materials.append(mat)
rng = np.random.default_rng(1980)
for strand in threads:
    spline = curves.splines.new('POLY')
    spline.points.add(len(strand)-1)
    spline.points.foreach_set('co',np.column_stack([strand, np.ones(len(strand))]).astype('f').ravel())
    spline.material_index = int(rng.integers(1,5))
link(curves,'Crest • %d individual strands'%len(threads))
if int(width)>=2000:
    scene.render.filepath = '//shield.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'shield.blend'),compress=True)
bpy.ops.render.render(write_still=True)
