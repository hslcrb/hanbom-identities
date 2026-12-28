"""Copper plate letterpress still life.

Run 'python art/seal.py' from the project. Requires Blender 4.3.2, CairoSVG,
Pillow and NumPy. Use --proof for a low-cost render, --scene-only for a
full-resolution scene without rendering, --work DIR to relocate the packed
scene and transient masks. No network or external textures.
"""

import io
import math
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / 'public/logos/habbom-kremblem.svg'
OUT = ROOT / 'public/images/seal.webp'
PLATE = 8.61                 # centimeters, includes native SVG margins
STOCK = 10.7
THICKNESS = .094
PROOF = '--proof' in sys.argv
CELLS = 760 if PROOF else 1520
WORK = (Path(sys.argv[sys.argv.index('--work') + 1]).resolve()
        if '--work' in sys.argv else ROOT.parent / 'scratch')


def prepare():
    import cairosvg
    from PIL import Image, ImageFilter
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # A white substrate leaves CSS classes, opacity and winding up to CairoSVG.
    pixels = 3104
    source = cairosvg.svg2png(url=str(SVG), output_width=pixels,
                              output_height=pixels, background_color='white')
    rgb = np.asarray(Image.open(io.BytesIO(source)).convert('RGB'), np.int16)
    # The red/green difference separates the spot ink from the neutral hatching.
    spot = np.clip((rgb[:, :, 0] - rgb[:, :, 1]) / (0xa6 - 0x20), 0, 1)
    hatch = np.clip((255 - rgb[:, :, 1]) / 255 - spot * (255 - 32) / 255, 0, 1)
    masks = np.stack((spot, hatch, np.zeros_like(spot)), axis=-1)
    Image.fromarray(np.rint(masks * 255).astype('uint8')).save(WORK / 'seal-plate.png')

    # A broad shoulder, a narrow pressed floor and a slight rim of displaced fibre.
    pressure = Image.fromarray(np.rint(255 * np.clip(spot + hatch * 1.8, 0, 1)).astype('uint8'))
    margins = round(pixels * (STOCK / PLATE - 1) / 2)
    blank = Image.new('L', (pixels + 2 * margins,) * 2)
    blank.paste(pressure, (margins, margins))

    def blur(sigma):
        press = blank.filter(ImageFilter.GaussianBlur(sigma))
        return np.asarray(press.resize((CELLS + 1,) * 2, Image.Resampling.LANCZOS),
                          dtype=np.float32)[::-1] / 255
    z = -.035 * blur(2.8) - .022 * blur(6.4) + .012 * blur(10.0)
    np.save(WORK / 'seal-press.npy', z)
    subprocess.run([
        os.environ.get('BLENDER', 'blender'), '-b', '--factory-startup', '-t', '2',
        '--python-exit-code', '1', '-P', str(Path(__file__).resolve()), '--',
        '--work', str(WORK), *(['--proof'] if PROOF else []),
        *(['--scene-only'] if '--scene-only' in sys.argv else [])
    ], check=True)


if __name__ == '__main__' and 'bpy' not in sys.modules:
    prepare()
    sys.exit(0)

import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8 if PROOF else 24
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.seed = 188
scene.render.resolution_x = 2160
scene.render.resolution_y = 900
scene.render.resolution_percentage = 50 if PROOF else 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'WEBP'
scene.render.image_settings.quality = 96
scene.view_settings.view_transform = 'Standard'
scene.world = bpy.data.worlds.new('North light')
scene.world.color = (.29, .30, .32)
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = .01
mask = bpy.data.images.load(str(WORK / 'seal-plate.png'))
mask.colorspace_settings.name = 'Non-Color'
mask.pack()


def colour(value):
    def convert(c):
        return ((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92
    return tuple(convert(int(value[i:i+2], 16) / 255) for i in (0, 2, 4)) + (1,)


def paper(name, base, shade, *, printed=False, ground=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()

    def create(kind, x, y, label):
        node = nodes.new('ShaderNode' + kind)
        node.location = (x, y)
        node.label = label
        return node

    def link(value, target):
        mat.node_tree.links.new(value, target)

    def mathnode(op, a, b, x, y, label):
        node = create('Math', x, y, label)
        node.operation = op
        link(a, node.inputs[0])
        node.inputs[1].default_value = b
        node.use_clamp = True
        return node.outputs[0]

    def blend(factor, a, b, x, y, label):
        node = create('MixRGB', x, y, label)
        link(factor, node.inputs[0])
        for idx, c in enumerate((a, b), 1):
            if isinstance(c, str):
                node.inputs[idx].default_value = colour(c)
            else:
                link(c, node.inputs[idx])
        return node.outputs[0]

    def noise(coordinates, scale, detail, x, y, label):
        node = create('TexNoise', x, y, label)
        link(coordinates, node.inputs['Vector'])
        node.inputs['Scale'].default_value = scale
        node.inputs['Detail'].default_value = detail
        node.inputs['Roughness'].default_value = .64
        return node.outputs['Fac']

    uv = create('TexCoord', -1500, 400, 'Stock space · cm').outputs['Object']
    fibre = create('VectorMath', -1280, -450, 'Longitudinal grain')
    fibre.operation = 'MULTIPLY'
    link(uv, fibre.inputs[0])
    fibre.inputs[1].default_value = (.32, 1.8, 1)
    coarse = noise(uv, 5.1, 4, -980, 100, 'Rag pulp')
    fine = noise(uv, 43, 2, -980, -200, 'Tooth')
    thread = noise(fibre.outputs[0], 25, 2, -980, -510, 'Cotton fibres')
    texture = blend(coarse, base, shade, -350, 230, 'Paper')
    if printed:
        plate = create('Mapping', -1280, 1100, 'Plate registration')
        plate.inputs['Scale'].default_value = (1 / PLATE,) * 3
        plate.inputs['Location'].default_value = (.5, .5, 0)
        link(uv, plate.inputs[0])
        press = create('TexImage', -1020, 1100, 'Two ink channels')
        press.image = mask
        press.extension = 'EXTEND'
        link(plate.outputs[0], press.inputs[0])
        inks = create('SeparateColor', -690, 1100, 'Spot / hatch')
        link(press.outputs[0], inks.inputs[0])
        lines = mathnode('MULTIPLY', inks.outputs[1], 2.0, -450, 810, 'Blind lines')
        grey = blend(lines, texture, '988977', -120, 540, 'Engraved field')
        ink = blend(fine, '840e39', 'bd325f', -120, 800, 'Burgundy ink · #A62052')
        texture = blend(inks.outputs[0], grey, ink, 180, 680, 'Letterpress colour')
    surface = create('BsdfPrincipled', 650, 360, name)
    surface.inputs['Roughness'].default_value = .84
    surface.inputs['Specular IOR Level'].default_value = .17
    link(texture, surface.inputs['Base Color'])
    last = None
    for idx, (height, strength, width) in enumerate([
        (coarse, .60, .032), (thread, .48, .013), (fine, .54, .014)
    ]):
        bump = create('Bump', -440 + idx * 250, -350 - idx * 55, 'Fibre relief')
        bump.inputs['Strength'].default_value = strength * (.55 if ground else 1)
        bump.inputs['Distance'].default_value = width
        link(height, bump.inputs['Height'])
        if last:
            link(last, bump.inputs['Normal'])
        last = bump.outputs[0]
    link(last, surface.inputs['Normal'])
    link(surface.outputs[0], create('OutputMaterial', 970, 360, 'Surface').inputs[0])
    return mat


def surface_grid(obj, relief, n):
    """Keep the full-resolution press in a lossless packed height field.

    A Geometry Nodes grid supplies the face connectivity when the scene opens.
    Its edge is welded to the four rings of the modeled paper cut.
    """
    depth = bpy.data.images.new('Cotton relief', width=n, height=n, alpha=False,
                                float_buffer=True, is_data=True)
    depth.colorspace_settings.name = 'Non-Color'
    pixels = np.zeros((n*n, 4), dtype='f4')
    pixels[:, 0] = relief
    pixels[:, 3] = 1
    depth.pixels.foreach_set(pixels.ravel())
    depth.update()
    depth.file_format = 'OPEN_EXR'
    depth.pack()

    graph = bpy.data.node_groups.new('Pressed face', 'GeometryNodeTree')
    graph.interface.new_socket(name='Cut edges', in_out='INPUT', socket_type='NodeSocketGeometry')
    graph.interface.new_socket(name='Sheet', in_out='OUTPUT', socket_type='NodeSocketGeometry')

    def node(kind, x, y):
        item = graph.nodes.new(kind)
        item.location = (x, y)
        return item

    link = graph.links.new
    outline = node('NodeGroupInput', 230, 500)
    grid = node('GeometryNodeMeshGrid', -520, 320)
    grid.inputs['Size X'].default_value = STOCK
    grid.inputs['Size Y'].default_value = STOCK
    grid.inputs['Vertices X'].default_value = n
    grid.inputs['Vertices Y'].default_value = n
    point = node('GeometryNodeInputPosition', -1450, -100)
    plate_uv = node('ShaderNodeVectorMath', -1240, -100)
    plate_uv.operation = 'MULTIPLY_ADD'
    plate_uv.inputs[1].default_value = ((n - 1) / (n * STOCK),) * 3
    plate_uv.inputs[2].default_value = (.5, .5, 0)
    link(point.outputs[0], plate_uv.inputs[0])
    sample = node('GeometryNodeImageTexture', -1010, -100)
    sample.interpolation = 'Closest'
    sample.extension = 'EXTEND'
    sample.inputs['Image'].default_value = depth
    link(plate_uv.outputs[0], sample.inputs['Vector'])
    channel = node('ShaderNodeSeparateXYZ', -780, -100)
    link(sample.outputs['Color'], channel.inputs[0])
    offset = node('ShaderNodeCombineXYZ', -520, -100)
    link(channel.outputs['X'], offset.inputs['Z'])
    move = node('GeometryNodeSetPosition', -280, 320)
    link(grid.outputs['Mesh'], move.inputs['Geometry'])
    link(offset.outputs[0], move.inputs['Offset'])
    ink = node('GeometryNodeSetMaterial', -60, 320)
    ink.inputs['Material'].default_value = obj.data.materials[0]
    link(move.outputs[0], ink.inputs['Geometry'])
    smooth = node('GeometryNodeSetShadeSmooth', 170, 320)
    link(ink.outputs[0], smooth.inputs['Geometry'])
    joined = node('GeometryNodeJoinGeometry', 450, 390)
    link(smooth.outputs[0], joined.inputs[0])
    link(outline.outputs[0], joined.inputs[0])
    absolute = node('ShaderNodeVectorMath', -280, -150)
    absolute.operation = 'ABSOLUTE'
    link(point.outputs[0], absolute.inputs[0])
    near = node('ShaderNodeVectorMath', -60, -150)
    near.operation = 'MAXIMUM'
    near.inputs[1].default_value = (STOCK / 2 - .001,) * 3
    link(absolute.outputs[0], near.inputs[0])
    measure = node('ShaderNodeVectorMath', 170, -150)
    measure.operation = 'DISTANCE'
    measure.inputs[1].default_value = (STOCK / 2 - .001,) * 3
    link(near.outputs[0], measure.inputs[0])
    boundary = node('ShaderNodeMath', 410, -150)
    boundary.operation = 'GREATER_THAN'
    boundary.inputs[1].default_value = .0005
    link(measure.outputs['Value'], boundary.inputs[0])
    weld = node('GeometryNodeMergeByDistance', 690, 390)
    weld.inputs['Distance'].default_value = .00005
    link(joined.outputs[0], weld.inputs[0])
    link(boundary.outputs[0], weld.inputs['Selection'])
    link(weld.outputs[0], node('NodeGroupOutput', 920, 390).inputs[0])
    obj.modifiers.new('Pressed face', 'NODES').node_group = graph


def card(name, x, y, z, angle, material, stamped=False):
    # Grid face and rounded sheet edge. Extra ring vertices allow a flat cut face.
    n = CELLS + 1 if stamped else 90
    half = STOCK / 2
    axis = np.linspace(-half, half, n, dtype=np.float32)
    u, v = np.meshgrid(axis, axis)
    lift = .063 * ((u / half) ** 4 + .35 * (v / half) ** 4) + .018 * u * v / half**2
    top = np.stack((u, v, lift), axis=-1).reshape(-1, 3)
    indices = np.arange(n*n, dtype='i4').reshape(n,n)
    boundary = np.concatenate((indices[0, :-1], indices[:-1, -1],
                               indices[-1, :0:-1], indices[:0:-1, 0]))
    if stamped:
        top[:,2] += 1.35 * np.load(WORK / 'seal-press.npy').reshape(-1)
        faces = []
        verts = [top[boundary]]
        prev = np.arange(len(boundary), dtype='i4')
    else:
        start = indices[:-1, :-1].flatten()
        faces = [np.stack((start, start+1, start+n+1, start+n), axis=-1)]
        verts = [top]
        prev = boundary
    for i, (out, down) in enumerate(((.009, .005), (.013, .014),
                                     (.013, THICKNESS - .008), (.004, THICKNESS))):
        rim = top[boundary].copy()
        rim[:, :2] *= (1 + out / half)
        rim[:, 2] -= down
        verts.append(rim)
        this = np.arange(len(rim), dtype='i4') + len(verts[0]) + i*len(rim)
        faces.append(np.stack((prev, this, np.roll(this, -1), np.roll(prev, -1)), axis=-1))
        prev = this
    verts = np.concatenate(verts)
    faces = np.concatenate(faces).astype('i4')
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set('co', verts.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set('vertex_index', faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4, dtype='i4'))
    mesh.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
    mesh.update(calc_edges=True)
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.location = (x, y, z)
    obj.rotation_euler[2] = math.radians(angle)
    mesh.materials.append(material)
    if stamped:
        surface_grid(obj, top[:,2], n)


bpy.ops.mesh.primitive_plane_add(size=80)
desk = bpy.context.object
desk.name = 'Ivory surface'
desk.data.materials.append(paper('Warm laid stock', 'eee0d0', 'f9f0e8', ground=True))
edge = paper('Book board', 'e4d0b5', 'f0e2d0')
warm = paper('Natural cotton', 'f0dfc8', 'fcf3e7')
top = paper('Press proof', 'f6e9d5', 'fffdf5', printed=True)
card('Sheet 1', 5.22, .14, .098, -6, edge)
card('Sheet 2', 5.31, .10, .255, -4.5, warm)
card('Sheet 3', 5.29, -.10, .414, 3, edge)
card('Sheet 4', 5.37, -.08, .575, 4.5, warm)
card('Impression', 5.52, -.15, .735, 11, top, stamped=True)


def light(name, location, aim, energy, size, tint):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.shape = 'DISK'
    data.size = size
    data.color = tint
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat('-Z', 'Y').to_euler()


light('Window', (21, 14, 11), (1, 0, 0), 4450, 7, (1, .97, .93))
light('Bounce', (-14, -5, 13), (0, 1, 0), 1470, 15, (.96, .98, 1))
bpy.ops.object.camera_add(location=(0, -10, 32))
scene.camera = cam = bpy.context.object
cam.name = 'Copy stand'
cam.rotation_euler = (Vector((0, 0, .31)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 24
scene.render.filepath = '//seal.webp'
if not PROOF:
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK / 'seal.blend'), compress=True, relative_remap=False)
if '--scene-only' not in sys.argv:
    scene.render.filepath = str((WORK / 'seal-proof.webp' if PROOF else OUT).resolve())
    bpy.ops.render.render(write_still=True)
